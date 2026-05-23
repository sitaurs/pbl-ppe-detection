from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import accessible_sector_ids, get_current_user, log_security_event, user_can_access_sector
from app.core.roles import ROLE_AUDITOR
from app.db.session import get_db
from app.models import Notification, User, Violation
from app.schemas import NotificationOut, ViolationFollowupUpdate, ViolationOut

router = APIRouter(prefix="/violations", tags=["violations"])

FOLLOWUP_STATUSES = {"pending", "acknowledged", "resolved", "dismissed"}


@router.get("", response_model=list[ViolationOut])
def list_violations(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[Violation]:
    sector_ids = accessible_sector_ids(db, user)
    stmt = select(Violation).order_by(Violation.created_at.desc())
    if sector_ids is not None:
        stmt = stmt.where(Violation.sector_id.in_(sector_ids))
    return list(db.scalars(stmt).all())


@router.get("/{violation_id}", response_model=ViolationOut)
def get_violation(violation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Violation:
    violation = db.get(Violation, violation_id)
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    if not user_can_access_sector(db, user, violation.sector_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    return violation


@router.get("/{violation_id}/notifications", response_model=list[NotificationOut])
def list_violation_notifications(
    violation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Notification]:
    violation = db.get(Violation, violation_id)
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    if not user_can_access_sector(db, user, violation.sector_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    return list(db.scalars(select(Notification).where(Notification.violation_id == violation_id)).all())


@router.patch("/{violation_id}/followup", response_model=ViolationOut)
def update_violation_followup(
    violation_id: int,
    payload: ViolationFollowupUpdate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Violation:
    violation = db.get(Violation, violation_id)
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    if not user_can_access_sector(db, user, violation.sector_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    if user.role == ROLE_AUDITOR:
        raise HTTPException(status_code=403, detail="Auditor is read-only")
    if payload.status_followup not in FOLLOWUP_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid follow-up status")

    violation.status_followup = payload.status_followup
    log_security_event(
        db,
        actor_type="user",
        actor_id=str(user.id),
        event_type="violation_followup_update",
        description=f"Updated violation {violation.id} follow-up to {payload.status_followup}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(violation)
    return violation
