from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from time import time

from app.api.deps import get_current_user, user_can_access_sector
from app.core.config import get_settings
from app.db.session import get_db
from app.models import Camera, User
from app.services.frame_store import frame_store

router = APIRouter(prefix="/streams", tags=["streams"])


@router.get("/cameras/{camera_id}/mjpeg")
def camera_mjpeg(camera_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> StreamingResponse:
    camera = db.get(Camera, camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    if not user_can_access_sector(db, user, camera.sector_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    frame = frame_store.get(camera_id)
    if frame is None:
        raise HTTPException(status_code=503, detail="No frame available yet")
    if time() - frame.published_at > get_settings().frame_stale_seconds:
        raise HTTPException(status_code=503, detail="Latest frame is stale")
    return StreamingResponse(
        frame_store.mjpeg_stream(camera_id),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
