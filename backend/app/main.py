from fastapi import FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select, text

from app.api import alarm_devices, analytics, auth, cameras, events, logs, notifications, sectors, settings, streams, users, violations
from app.core.config import get_settings
from app.db.session import get_engine
from app.models import AlarmDevice, Camera, Notification, Violation


def create_app() -> FastAPI:
    settings_obj = get_settings()
    app = FastAPI(title="PBL APD Monitoring API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings_obj.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(sectors.router, prefix="/api/v1")
    app.include_router(cameras.router, prefix="/api/v1")
    app.include_router(alarm_devices.router, prefix="/api/v1")
    app.include_router(events.router, prefix="/api/v1")
    app.include_router(violations.router, prefix="/api/v1")
    app.include_router(analytics.router, prefix="/api/v1")
    app.include_router(logs.router, prefix="/api/v1")
    app.include_router(notifications.router, prefix="/api/v1")
    app.include_router(settings.router, prefix="/api/v1")
    app.include_router(streams.router, prefix="/api/v1")
    app.include_router(users.router, prefix="/api/v1")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/health/ready")
    def readiness(response: Response) -> dict[str, str]:
        try:
            with get_engine().connect() as connection:
                connection.execute(text("select 1"))
        except Exception as exc:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            return {"status": "unhealthy", "database": "error", "detail": str(exc)}
        return {"status": "ok", "database": "ok", "environment": settings_obj.app_env}

    @app.get("/metrics", response_class=Response)
    def metrics(response: Response) -> str:
        lines = [
            "# HELP pbl_api_ready API database readiness status",
            "# TYPE pbl_api_ready gauge",
        ]
        try:
            with get_engine().connect() as connection:
                connection.execute(text("select 1"))
                total_violations = connection.scalar(select(func.count(Violation.id))) or 0
                total_notifications = connection.scalar(select(func.count(Notification.id))) or 0
                dead_letters = connection.scalar(select(func.count(Notification.id)).where(Notification.delivery_status == "dead_letter")) or 0
                offline_alarm_devices = connection.scalar(select(func.count(AlarmDevice.id)).where(AlarmDevice.status == "offline")) or 0
                offline_cameras = connection.scalar(select(func.count(Camera.id)).where(Camera.status == "offline")) or 0
        except Exception:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            lines.append("pbl_api_ready 0")
            return "\n".join(lines) + "\n"

        lines.extend(
            [
                "pbl_api_ready 1",
                "# HELP pbl_violations_total Total persisted violations",
                "# TYPE pbl_violations_total gauge",
                f"pbl_violations_total {total_violations}",
                "# HELP pbl_notifications_total Total notification records",
                "# TYPE pbl_notifications_total gauge",
                f"pbl_notifications_total {total_notifications}",
                "# HELP pbl_notifications_dead_letter_total Total WhatsApp notifications in dead-letter state",
                "# TYPE pbl_notifications_dead_letter_total gauge",
                f"pbl_notifications_dead_letter_total {dead_letters}",
                "# HELP pbl_alarm_devices_offline Total alarm devices currently offline",
                "# TYPE pbl_alarm_devices_offline gauge",
                f"pbl_alarm_devices_offline {offline_alarm_devices}",
                "# HELP pbl_cameras_offline Total cameras currently offline",
                "# TYPE pbl_cameras_offline gauge",
                f"pbl_cameras_offline {offline_cameras}",
            ]
        )
        return "\n".join(lines) + "\n"

    return app


app = create_app()
