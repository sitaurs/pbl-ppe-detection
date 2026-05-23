from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import log_security_event, require_admin
from app.core.roles import ROLE_ADMIN, ROLE_AUDITOR, ROLE_PIC, ROLE_SUPERUSER
from app.core.security import hash_secret
from app.db.session import get_db
from app.models import Sector, User, UserSector
from app.schemas import UserCreate, UserListOut, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])

ALLOWED_ROLES = {ROLE_SUPERUSER, ROLE_ADMIN, ROLE_PIC, ROLE_AUDITOR}
ALLOWED_STATUSES = {"active", "inactive"}


def user_to_list_out(user: User) -> UserListOut:
    sectors = [link.sector.name for link in user.sectors if link.sector]
    return UserListOut(
        id=user.id,
        name=user.name,
        username=user.username,
        role=user.role,
        status=user.status,
        sector_scope=", ".join(sectors) if sectors else "All sectors",
    )


def validate_role_and_status(role: str, status_value: str) -> None:
    if role not in ALLOWED_ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")
    if status_value not in ALLOWED_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid user status")


def apply_sector_assignments(db: Session, user: User, sector_ids: list[int]) -> None:
    user.sectors.clear()
    if user.role != ROLE_PIC:
        return
    if not sector_ids:
        raise HTTPException(status_code=400, detail="PIC user requires at least one sector")

    sectors = list(db.scalars(select(Sector).where(Sector.id.in_(sector_ids))).all())
    found_ids = {sector.id for sector in sectors}
    missing = sorted(set(sector_ids) - found_ids)
    if missing:
        raise HTTPException(status_code=404, detail=f"Sector not found: {missing[0]}")
    user.sectors.extend(UserSector(sector_id=sector.id) for sector in sectors)


@router.get("", response_model=list[UserListOut])
def list_users(db: Session = Depends(get_db), user: User = Depends(require_admin)) -> list[UserListOut]:
    users = list(
        db.scalars(
            select(User)
            .options(selectinload(User.sectors).selectinload(UserSector.sector))
            .order_by(User.id)
        ).all()
    )
    return [user_to_list_out(item) for item in users]


@router.post("", response_model=UserListOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin),
) -> UserListOut:
    validate_role_and_status(payload.role, payload.status)
    if db.scalar(select(User).where(User.username == payload.username)):
        raise HTTPException(status_code=409, detail="Username already exists")

    user = User(
        name=payload.name,
        username=payload.username,
        password_hash=hash_secret(payload.password),
        role=payload.role,
        status=payload.status,
    )
    db.add(user)
    db.flush()
    apply_sector_assignments(db, user, payload.sector_ids)
    log_security_event(
        db,
        actor_type="user",
        actor_id=str(actor.id),
        event_type="user_create",
        description=f"Created user {user.username} with role {user.role}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(user)
    user.sectors
    return user_to_list_out(user)


@router.patch("/{user_id}", response_model=UserListOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin),
) -> UserListOut:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_role = payload.role if payload.role is not None else user.role
    new_status = payload.status if payload.status is not None else user.status
    validate_role_and_status(new_role, new_status)
    if user.id == actor.id and new_status != "active":
        raise HTTPException(status_code=400, detail="Cannot deactivate current user")

    if payload.name is not None:
        user.name = payload.name
    if payload.password is not None:
        user.password_hash = hash_secret(payload.password)
    user.role = new_role
    user.status = new_status
    if payload.sector_ids is not None:
        apply_sector_assignments(db, user, payload.sector_ids)
    elif payload.role is not None and user.role != ROLE_PIC:
        user.sectors.clear()

    log_security_event(
        db,
        actor_type="user",
        actor_id=str(actor.id),
        event_type="user_update",
        description=f"Updated user {user.username}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(user)
    user.sectors
    return user_to_list_out(user)


@router.post("/{user_id}/deactivate", response_model=UserListOut)
def deactivate_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_admin),
) -> UserListOut:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == actor.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate current user")
    user.status = "inactive"
    log_security_event(
        db,
        actor_type="user",
        actor_id=str(actor.id),
        event_type="user_deactivate",
        description=f"Deactivated user {user.username}",
        status_value="success",
        request=request,
    )
    db.commit()
    db.refresh(user)
    user.sectors
    return user_to_list_out(user)
