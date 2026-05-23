from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import accessible_sector_ids, get_current_user, require_admin
from app.db.session import get_db
from app.models import Notification, User
from app.schemas import NotificationOut, NotificationReconcileOut
from app.services.notifications import reconcile_whatsapp_notification, retry_whatsapp_notification

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
def list_notifications(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[Notification]:
    sector_ids = accessible_sector_ids(db, user)
    stmt = select(Notification).order_by(Notification.id.desc())
    if sector_ids is not None:
        stmt = stmt.where(Notification.sector_id.in_(sector_ids))
    return list(db.scalars(stmt).all())


@router.post("/{notification_id}/retry", response_model=NotificationOut)
def retry_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> Notification:
    notification = db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    if notification.channel != "whatsapp":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only WhatsApp notifications can be retried")
    if notification.delivery_status == "sent":
        return notification

    retry_whatsapp_notification(notification)
    db.commit()
    db.refresh(notification)
    return notification


@router.post("/{notification_id}/reconcile", response_model=NotificationReconcileOut)
def reconcile_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> dict[str, object]:
    notification = db.get(Notification, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    if notification.channel != "whatsapp":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only WhatsApp notifications can be reconciled")

    registered, provider_status, detail = reconcile_whatsapp_notification(notification)
    db.commit()
    db.refresh(notification)
    return {
        "notification": notification,
        "recipient_registered": registered,
        "provider_status": provider_status,
        "detail": detail,
    }
