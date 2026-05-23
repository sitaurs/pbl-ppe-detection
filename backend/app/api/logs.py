from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models import SecurityLog, User
from app.schemas import SecurityLogOut

router = APIRouter(prefix="/security-logs", tags=["security logs"])


@router.get("", response_model=list[SecurityLogOut])
def list_security_logs(db: Session = Depends(get_db), user: User = Depends(require_admin)) -> list[SecurityLog]:
    return list(db.scalars(select(SecurityLog).order_by(SecurityLog.created_at.desc()).limit(200)).all())
