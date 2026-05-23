from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import accessible_sector_ids, get_current_user, log_security_event, require_admin
from app.core.config import get_settings
from app.core.security import hash_secret, verify_secret
from app.db.session import get_db
from app.models import AlarmDevice, AlarmLog, Sector, User
from app.schemas import AlarmDeviceCreate, AlarmDeviceOut, AlarmHeartbeatIn
from app.services.alarm import build_alarm_payload, get_alarm_command_topic, publish_mqtt_payload
from app.services.maintenance import mark_stale_alarm_devices_offline

router = APIRouter(prefix="/alarm-devices", tags=["alarm devices"])


def sweep_stale_devices(db: Session, *, request: Request | None = None) -> list[AlarmDevice]:
    settings = get_settings()
    ip_address = request.client.host if request and request.client else None
    return mark_stale_alarm_devices_offline(db, timeout_seconds=settings.device_stale_timeout_seconds, ip_address=ip_address)


@router.get("", response_model=list[AlarmDeviceOut])
def list_alarm_devices(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[AlarmDevice]:
    sector_ids = accessible_sector_ids(db, user)
    stmt = select(AlarmDevice).order_by(AlarmDevice.id)
    if sector_ids is not None:
        stmt = stmt.where(AlarmDevice.sector_id.in_(sector_ids))
    return list(db.scalars(stmt).all())


@router.post("", response_model=AlarmDeviceOut, status_code=status.HTTP_201_CREATED)
def create_alarm_device(
    payload: AlarmDeviceCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> AlarmDevice:
    if not db.get(Sector, payload.sector_id):
        raise HTTPException(status_code=404, detail="Sector not found")
    topic_cmd = payload.mqtt_topic_cmd or f"pbl/sectors/{payload.sector_id}/alarm/cmd"
    topic_status = payload.mqtt_topic_status or f"pbl/sectors/{payload.sector_id}/alarm/status"
    device = AlarmDevice(
        sector_id=payload.sector_id,
        device_uid=payload.device_uid,
        name=payload.name,
        mqtt_topic_cmd=topic_cmd,
        mqtt_topic_status=topic_status,
        credential_hash=hash_secret(payload.credential),
        status=payload.status,
    )
    db.add(device)
    db.flush()
    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="alarm_config_change",
        description=f"Created alarm device {device.device_uid}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(device)
    return device


@router.post("/{device_id}/test")
def test_alarm_device(
    device_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> dict[str, object]:
    settings = get_settings()
    device = db.get(AlarmDevice, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Alarm device not found")
    published = publish_mqtt_payload(
        host=settings.mqtt_host,
        port=settings.mqtt_port,
        username=settings.mqtt_username,
        password=settings.mqtt_password,
        use_tls=settings.mqtt_tls,
        topic=get_alarm_command_topic(device),
        payload=build_alarm_payload(sector_id=device.sector_id, event="test", duration_ms=3000),
    )
    log = AlarmLog(sector_id=device.sector_id, alarm_device_id=device.id, state="test_published" if published else "test_queued", duration_ms=3000)
    db.add(log)
    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="alarm_test",
        description=f"Test speaker {'published' if published else 'queued'} for {device.device_uid}",
        status_value="success" if published else "queued",
        request=request,
    )
    db.commit()
    return {"queued": True, "published": published, "topic": device.mqtt_topic_cmd, "duration_ms": 3000}


@router.post("/heartbeat")
def ingest_alarm_heartbeat(payload: AlarmHeartbeatIn, request: Request, db: Session = Depends(get_db)) -> dict[str, object]:
    device = db.scalar(select(AlarmDevice).where(AlarmDevice.device_uid == payload.device_uid))
    if not device:
        log_security_event(
            db,
            actor_type="device",
            actor_id=payload.device_uid,
            event_type="device_auth_failure",
            description="Heartbeat rejected for unknown device UID",
            status_value="failed",
            request=request,
        )
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid device credentials")

    if not device.credential_hash or not verify_secret(payload.credential, device.credential_hash):
        log_security_event(
            db,
            actor_type="device",
            actor_id=device.device_uid,
            event_type="device_auth_failure",
            description="Heartbeat rejected because credential verification failed",
            status_value="failed",
            request=request,
        )
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid device credentials")

    device.status = payload.status
    device.last_seen = datetime.now(timezone.utc)
    db.commit()
    return {"accepted": True, "device_uid": device.device_uid, "status": device.status}


@router.post("/sweep-stale")
def sweep_stale_alarm_devices(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> dict[str, object]:
    stale_devices = sweep_stale_devices(db, request=request)
    db.commit()
    return {"updated": len(stale_devices), "device_uids": [device.device_uid for device in stale_devices]}
