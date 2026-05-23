from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AlarmDevice, SecurityLog


def mark_stale_alarm_devices_offline(db: Session, *, timeout_seconds: int, ip_address: str | None = None) -> list[AlarmDevice]:
    threshold = datetime.now(timezone.utc) - timedelta(seconds=timeout_seconds)
    stale_devices = list(
        db.scalars(
            select(AlarmDevice)
            .where(AlarmDevice.last_seen.is_not(None))
            .where(AlarmDevice.last_seen < threshold)
            .where(AlarmDevice.status != "offline")
            .order_by(AlarmDevice.id)
        ).all()
    )

    for device in stale_devices:
        device.status = "offline"
        db.add(
            SecurityLog(
                actor_type="device",
                actor_id=device.device_uid,
                event_type="heartbeat_timeout",
                description=f"Device marked offline after {timeout_seconds}s without heartbeat",
                ip_address=ip_address,
                status="failed",
            )
        )

    return stale_devices
