from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.roles import ADMIN_ROLES, ROLE_AUDITOR, ROLE_PIC
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import SecurityLog, User, UserSector

bearer_scheme = HTTPBearer(auto_error=False)


def log_security_event(
    db: Session,
    *,
    actor_type: str,
    actor_id: str | None,
    event_type: str,
    description: str,
    status_value: str,
    request: Request | None = None,
) -> None:
    ip_address = request.client.host if request and request.client else None
    db.add(
        SecurityLog(
            actor_type=actor_type,
            actor_id=actor_id,
            event_type=event_type,
            description=description,
            ip_address=ip_address,
            status=status_value,
        )
    )


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")

    user = db.scalar(select(User).where(User.username == username))
    if not user or user.status != "active":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or unknown user")
    return user


def get_optional_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")

    user = db.scalar(select(User).where(User.username == username))
    if not user or user.status != "active":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or unknown user")
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role not in ADMIN_ROLES:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


def require_readonly_or_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role not in {*ADMIN_ROLES, ROLE_PIC, ROLE_AUDITOR}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Read access required")
    return user


def user_can_access_sector(db: Session, user: User, sector_id: int) -> bool:
    if user.role in ADMIN_ROLES or user.role == ROLE_AUDITOR:
        return True
    if user.role == ROLE_PIC:
        return bool(db.scalar(select(UserSector).where(UserSector.user_id == user.id, UserSector.sector_id == sector_id)))
    return False


def accessible_sector_ids(db: Session, user: User) -> list[int] | None:
    if user.role in ADMIN_ROLES or user.role == ROLE_AUDITOR:
        return None
    if user.role == ROLE_PIC:
        return list(db.scalars(select(UserSector.sector_id).where(UserSector.user_id == user.id)).all())
    return []
