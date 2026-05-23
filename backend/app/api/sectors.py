from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import accessible_sector_ids, get_current_user, log_security_event, require_admin
from app.db.session import get_db
from app.models import Sector, User
from app.schemas import SectorCreate, SectorOut

router = APIRouter(prefix="/sectors", tags=["sectors"])


@router.get("", response_model=list[SectorOut])
def list_sectors(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[Sector]:
    sector_ids = accessible_sector_ids(db, user)
    stmt = select(Sector).order_by(Sector.id)
    if sector_ids is not None:
        stmt = stmt.where(Sector.id.in_(sector_ids))
    return list(db.scalars(stmt).all())


@router.post("", response_model=SectorOut, status_code=status.HTTP_201_CREATED)
def create_sector(
    payload: SectorCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> Sector:
    sector = Sector(**payload.model_dump())
    db.add(sector)
    db.flush()
    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="sector_config_change",
        description=f"Created sector {sector.name}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(sector)
    return sector


@router.put("/{sector_id}", response_model=SectorOut)
def update_sector(
    sector_id: int,
    payload: SectorCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> Sector:
    sector = db.get(Sector, sector_id)
    if not sector:
        raise HTTPException(status_code=404, detail="Sector not found")
    for key, value in payload.model_dump().items():
        setattr(sector, key, value)
    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="sector_config_change",
        description=f"Updated sector {sector.name}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(sector)
    return sector
