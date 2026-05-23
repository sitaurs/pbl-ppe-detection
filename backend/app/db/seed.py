from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.roles import ROLE_ADMIN, ROLE_AUDITOR, ROLE_PIC, ROLE_SUPERUSER
from app.core.security import hash_secret
from app.db.session import get_sessionmaker
from app.models import AlarmDevice, Camera, Sector, SystemSetting, User, UserSector


def get_or_create_user(db: Session, username: str, name: str, role: str, password: str) -> User:
    user = db.scalar(select(User).where(User.username == username))
    if user:
        return user
    user = User(name=name, username=username, role=role, password_hash=hash_secret(password), status="active")
    db.add(user)
    db.flush()
    return user


def seed_database(db: Session) -> None:
    settings = get_settings()

    admin = get_or_create_user(db, "admin", "Super Admin", ROLE_SUPERUSER, settings.bootstrap_admin_password)
    get_or_create_user(db, "developer", "Admin Developer", ROLE_ADMIN, settings.bootstrap_developer_password)
    pic = get_or_create_user(db, "pic", "PIC Sektor", ROLE_PIC, settings.bootstrap_pic_password)
    get_or_create_user(db, "auditor", "Auditor", ROLE_AUDITOR, settings.bootstrap_auditor_password)

    if not settings.seed_demo_assets:
        defaults = {
            "detection_confirmation_frames": str(settings.detection_confirmation_frames),
            "detection_safe_frames": str(settings.detection_safe_frames),
            "alarm_cooldown_seconds": str(settings.detection_cooldown_seconds),
            "notification_cooldown_seconds": "60",
        }
        for key, value in defaults.items():
            if not db.get(SystemSetting, key):
                db.add(SystemSetting(key=key, value=value))
        db.commit()
        return

    sector = db.scalar(select(Sector).where(Sector.name == "Sektor Prototype"))
    if not sector:
        sector = Sector(
            name="Sektor Prototype",
            location="Area Demo",
            pic_name="PIC Sektor",
            pic_phone="6280000000000",
            status="active",
        )
        db.add(sector)
        db.flush()

    if not db.scalar(select(UserSector).where(UserSector.user_id == pic.id, UserSector.sector_id == sector.id)):
        db.add(UserSector(user_id=pic.id, sector_id=sector.id))

    if not db.scalar(select(UserSector).where(UserSector.user_id == admin.id, UserSector.sector_id == sector.id)):
        db.add(UserSector(user_id=admin.id, sector_id=sector.id))

    if not db.scalar(select(Camera).where(Camera.name == "CCTV Prototype")):
        db.add(
            Camera(
                sector_id=sector.id,
                name="CCTV Prototype",
                ip_address="192.168.1.10",
                rtsp_url="rtsp://username:password@192.168.1.10:554/stream1",
                username="username",
                password_secret="set-in-env-or-db",
                status="offline",
            )
        )

    if not db.scalar(select(AlarmDevice).where(AlarmDevice.device_uid == "esp32-prototype-001")):
        db.add(
            AlarmDevice(
                sector_id=sector.id,
                device_uid="esp32-prototype-001",
                name="ESP32 Alarm Prototype",
                mqtt_topic_cmd=f"pbl/sectors/{sector.id}/alarm/cmd",
                mqtt_topic_status=f"pbl/sectors/{sector.id}/alarm/status",
                credential_hash=hash_secret(settings.bootstrap_device_credential),
                status="offline",
            )
        )

    defaults = {
        "detection_confirmation_frames": str(settings.detection_confirmation_frames),
        "detection_safe_frames": str(settings.detection_safe_frames),
        "alarm_cooldown_seconds": str(settings.detection_cooldown_seconds),
        "notification_cooldown_seconds": "60",
    }
    for key, value in defaults.items():
        if not db.get(SystemSetting, key):
            db.add(SystemSetting(key=key, value=value))

    db.commit()


def main() -> None:
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        seed_database(db)


if __name__ == "__main__":
    main()
