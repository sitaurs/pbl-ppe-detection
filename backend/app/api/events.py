from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_current_user, user_can_access_sector
from app.core.config import get_settings
from app.db.session import get_db
from app.models import Sector, User
from app.schemas import DetectionIn, DetectionOut, NotificationOut, ViolationOut, WorkerDetectionResponse
from app.services.detection_events import persist_detection_event

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/detections", response_model=WorkerDetectionResponse)
def create_detection_event(
    payload: DetectionIn,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_current_user),
    x_worker_key: str | None = Header(default=None),
) -> WorkerDetectionResponse:
    settings = get_settings()
    worker_authenticated = x_worker_key is not None and x_worker_key == settings.worker_api_key
    if user is None and not worker_authenticated:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing worker key or bearer token")
    if user is not None and not worker_authenticated and not user_can_access_sector(db, user, payload.sector_id):
        raise HTTPException(status_code=403, detail="Forbidden")

    sector = db.get(Sector, payload.sector_id)
    if not sector:
        raise HTTPException(status_code=404, detail="Sector not found")

    result = persist_detection_event(db, payload)

    return WorkerDetectionResponse(
        detection=DetectionOut.model_validate(result.detection),
        violation=ViolationOut.model_validate(result.violation) if result.violation else None,
        notification=NotificationOut.model_validate(result.notification) if result.notification else None,
        alarm_command_queued=result.alarm_command_queued,
    )
