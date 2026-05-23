from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models import SystemSetting, User
from app.schemas import SystemSettingOut, SystemSettingUpsert

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=list[SystemSettingOut])
def list_settings(db: Session = Depends(get_db), user: User = Depends(require_admin)) -> list[SystemSetting]:
    return list(db.scalars(select(SystemSetting).order_by(SystemSetting.key)).all())


@router.put("/{key}", response_model=SystemSettingOut)
def upsert_setting(
    key: str,
    payload: SystemSettingUpsert,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> SystemSetting:
    setting = db.get(SystemSetting, key)
    if not setting:
        setting = SystemSetting(key=key, value=payload.value)
        db.add(setting)
    else:
        setting.value = payload.value
        setting.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(setting)
    return setting
