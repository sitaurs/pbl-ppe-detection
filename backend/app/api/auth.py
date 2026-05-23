from fastapi import APIRouter, Depends, Request, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, log_security_event
from app.core.security import create_access_token, verify_secret
from app.db.session import get_db
from app.models import User
from app.schemas import LoginRequest, LoginResponse, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> LoginResponse:
    user = db.scalar(select(User).where(User.username == payload.username))
    if not user or not verify_secret(payload.password, user.password_hash) or user.status != "active":
        log_security_event(
            db,
            actor_type="user",
            actor_id=payload.username,
            event_type="login_failure",
            description="Invalid username/password or inactive user",
            status_value="failed",
            request=request,
        )
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    log_security_event(
        db,
        actor_type="user",
        actor_id=user.username,
        event_type="login_success",
        description="User logged in",
        status_value="success",
        request=request,
    )
    token = create_access_token(user.username, {"role": user.role})
    db.commit()
    return LoginResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> User:
    return user
