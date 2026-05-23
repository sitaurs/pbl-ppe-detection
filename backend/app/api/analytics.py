from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import accessible_sector_ids, get_current_user
from app.db.session import get_db
from app.models import AlarmLog, Notification, Sector, User, Violation

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def analytics_summary(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict[str, object]:
    sector_ids = accessible_sector_ids(db, user)

    sector_stmt = select(func.count(Sector.id))
    violation_stmt = select(func.count(Violation.id))
    alarm_stmt = select(func.count(AlarmLog.id))
    notification_stmt = select(Notification.delivery_status, func.count(Notification.id)).group_by(Notification.delivery_status)

    if sector_ids is not None:
        sector_stmt = sector_stmt.where(Sector.id.in_(sector_ids))
        violation_stmt = violation_stmt.where(Violation.sector_id.in_(sector_ids))
        alarm_stmt = alarm_stmt.where(AlarmLog.sector_id.in_(sector_ids))
        notification_stmt = notification_stmt.where(Notification.sector_id.in_(sector_ids))

    by_type_stmt = select(Violation.violation_type, func.count(Violation.id)).group_by(Violation.violation_type)
    if sector_ids is not None:
        by_type_stmt = by_type_stmt.where(Violation.sector_id.in_(sector_ids))

    return {
        "total_sectors": db.scalar(sector_stmt) or 0,
        "total_violations": db.scalar(violation_stmt) or 0,
        "total_alarm_logs": db.scalar(alarm_stmt) or 0,
        "violations_by_type": dict(db.execute(by_type_stmt).all()),
        "notifications_by_status": dict(db.execute(notification_stmt).all()),
    }
