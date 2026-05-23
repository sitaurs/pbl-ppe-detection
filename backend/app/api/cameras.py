from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import accessible_sector_ids, get_current_user, log_security_event, require_admin, user_can_access_sector
from app.core.config import get_settings
from app.db.session import get_db
from app.models import Camera, Sector, User
from app.schemas import CameraCreate, CameraOut
from app.services.worker_runtime import FFmpegFrameGrabber

router = APIRouter(prefix="/cameras", tags=["cameras"])


def camera_to_out(camera: Camera) -> CameraOut:
    return CameraOut(
        id=camera.id,
        sector_id=camera.sector_id,
        name=camera.name,
        ip_address=camera.ip_address,
        status=camera.status,
        last_seen=camera.last_seen,
        created_at=camera.created_at,
        stream_endpoint=f"/api/v1/streams/cameras/{camera.id}/mjpeg",
    )


@router.get("", response_model=list[CameraOut])
def list_cameras(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[CameraOut]:
    sector_ids = accessible_sector_ids(db, user)
    stmt = select(Camera).order_by(Camera.id)
    if sector_ids is not None:
        stmt = stmt.where(Camera.sector_id.in_(sector_ids))
    return [camera_to_out(camera) for camera in db.scalars(stmt).all()]


@router.post("", response_model=CameraOut, status_code=status.HTTP_201_CREATED)
def create_camera(
    payload: CameraCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> CameraOut:
    if not db.get(Sector, payload.sector_id):
        raise HTTPException(status_code=404, detail="Sector not found")
    camera = Camera(**payload.model_dump())
    db.add(camera)
    db.flush()
    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="camera_config_change",
        description=f"Created camera {camera.name}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(camera)
    return camera_to_out(camera)


@router.post("/{camera_id}/test", response_model=CameraOut)
def test_camera(
    camera_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> CameraOut:
    camera = db.get(Camera, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    settings = get_settings()
    try:
        FFmpegFrameGrabber(settings.worker_ffmpeg_path, settings.worker_frame_timeout_seconds).grab_jpeg(camera)
    except Exception as exc:
        camera.status = "offline"
        log_security_event(
            db,
            actor_type="user",
            actor_id=user.username,
            event_type="stream_test_failure",
            description=f"RTSP probe failed for camera {camera.name}: {exc}",
            status_value="failed",
            request=request,
        )
        db.commit()
        raise HTTPException(status_code=503, detail="RTSP probe failed") from exc

    camera.status = "online"
    camera.last_seen = datetime.now(timezone.utc)
    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="stream_test",
        description=f"RTSP probe succeeded for camera {camera.name}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(camera)
    return camera_to_out(camera)


@router.get("/{camera_id}", response_model=CameraOut)
def get_camera(camera_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> CameraOut:
    camera = db.get(Camera, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    if not user_can_access_sector(db, user, camera.sector_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    return camera_to_out(camera)
