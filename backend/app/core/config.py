from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path
from shutil import which

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PRODUCTION_ENVS = {"staging", "production"}
DEFAULT_SECRET_KEY = "change-this-secret-before-demo"
DEFAULT_WORKER_API_KEY = "change-this-worker-key-before-demo"
DEFAULT_DATABASE_URL = "postgresql+psycopg://pbl:pbl@localhost:5432/pbl_apd"
DEFAULT_CORS_ORIGINS = "http://localhost:3000"
DEFAULT_BOOTSTRAP_ADMIN_PASSWORD = "change-local-admin-password"
DEFAULT_BOOTSTRAP_DEVELOPER_PASSWORD = "change-local-developer-password"
DEFAULT_BOOTSTRAP_PIC_PASSWORD = "change-local-pic-password"
DEFAULT_BOOTSTRAP_AUDITOR_PASSWORD = "change-local-auditor-password"
DEFAULT_BOOTSTRAP_PASSWORDS = {
    DEFAULT_BOOTSTRAP_ADMIN_PASSWORD,
    DEFAULT_BOOTSTRAP_DEVELOPER_PASSWORD,
    DEFAULT_BOOTSTRAP_PIC_PASSWORD,
    DEFAULT_BOOTSTRAP_AUDITOR_PASSWORD,
}
DEFAULT_BOOTSTRAP_DEVICE_CREDENTIAL = "change-local-device-credential"


class Settings(BaseSettings):
    app_env: str = "development"
    secret_key: str = DEFAULT_SECRET_KEY
    access_token_expire_minutes: int = 60 * 12
    database_url: str = DEFAULT_DATABASE_URL
    cors_origins: str = DEFAULT_CORS_ORIGINS

    ppe_model_path: str = "models/ppe/best.pt"
    ppe_model_archive_path: str = "../best.pt.zip"
    person_model_path: str = "yolov8n.pt"
    yolo_confidence_threshold: float = 0.25
    yolo_person_labels: str = "person,worker,human"
    yolo_helmet_labels: str = "helmet,hardhat"
    yolo_vest_labels: str = "vest,safety_vest,reflective_vest"
    yolo_no_helmet_labels: str = "no_helmet,without_helmet"
    yolo_no_vest_labels: str = "no_vest,without_vest"
    detection_confirmation_frames: int = 3
    detection_safe_frames: int = 3
    detection_cooldown_seconds: int = 30
    worker_api_key: str = DEFAULT_WORKER_API_KEY

    bootstrap_admin_password: str = DEFAULT_BOOTSTRAP_ADMIN_PASSWORD
    bootstrap_developer_password: str = DEFAULT_BOOTSTRAP_DEVELOPER_PASSWORD
    bootstrap_pic_password: str = DEFAULT_BOOTSTRAP_PIC_PASSWORD
    bootstrap_auditor_password: str = DEFAULT_BOOTSTRAP_AUDITOR_PASSWORD
    bootstrap_device_credential: str = DEFAULT_BOOTSTRAP_DEVICE_CREDENTIAL
    seed_demo_assets: bool = True

    mqtt_host: str = "localhost"
    mqtt_port: int = 1883
    mqtt_username: str = ""
    mqtt_password: str = ""
    mqtt_tls: bool = False
    device_stale_timeout_seconds: int = 90
    maintenance_sweep_interval_seconds: int = 30

    go_whatsapp_base_url: str = ""
    go_whatsapp_send_path: str = "/send/message"
    go_whatsapp_image_path: str = "/send/image"
    go_whatsapp_token: str = ""
    go_whatsapp_username: str = ""
    go_whatsapp_password: str = ""
    go_whatsapp_device_id: str = ""
    go_whatsapp_max_attempts: int = 3
    go_whatsapp_retry_backoff_seconds: int = 60
    go_whatsapp_check_path: str = "/user/check"

    worker_poll_interval_seconds: float = 1.0
    worker_frame_timeout_seconds: float = 10.0
    worker_camera_failure_threshold: int = 3
    worker_ffmpeg_path: str = "ffmpeg"
    snapshot_storage_path: str = "snapshots"
    worker_health_path: str = "worker-health.json"
    snapshot_retention_count: int = 20
    frame_stale_seconds: float = 5.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production_like(self) -> bool:
        return self.app_env.lower() in PRODUCTION_ENVS

    @staticmethod
    def _split_labels(value: str) -> set[str]:
        return {item.strip().lower() for item in value.split(",") if item.strip()}

    @property
    def yolo_person_label_set(self) -> set[str]:
        return self._split_labels(self.yolo_person_labels)

    @property
    def yolo_helmet_label_set(self) -> set[str]:
        return self._split_labels(self.yolo_helmet_labels)

    @property
    def yolo_vest_label_set(self) -> set[str]:
        return self._split_labels(self.yolo_vest_labels)

    @property
    def yolo_no_helmet_label_set(self) -> set[str]:
        return self._split_labels(self.yolo_no_helmet_labels)

    @property
    def yolo_no_vest_label_set(self) -> set[str]:
        return self._split_labels(self.yolo_no_vest_labels)

    @model_validator(mode="after")
    def validate_production_runtime(self) -> "Settings":
        if not self.is_production_like:
            return self

        insecure = []
        if self.secret_key == DEFAULT_SECRET_KEY:
            insecure.append("SECRET_KEY")
        if self.worker_api_key == DEFAULT_WORKER_API_KEY:
            insecure.append("WORKER_API_KEY")
        if self.database_url == DEFAULT_DATABASE_URL:
            insecure.append("DATABASE_URL")
        if self.cors_origins == DEFAULT_CORS_ORIGINS:
            insecure.append("CORS_ORIGINS")
        if self.database_url.startswith("sqlite"):
            insecure.append("DATABASE_URL must not use SQLite")
        if self.seed_demo_assets:
            insecure.append("SEED_DEMO_ASSETS=false")
        if self.bootstrap_admin_password in DEFAULT_BOOTSTRAP_PASSWORDS:
            insecure.append("BOOTSTRAP_ADMIN_PASSWORD")
        if self.bootstrap_developer_password in DEFAULT_BOOTSTRAP_PASSWORDS:
            insecure.append("BOOTSTRAP_DEVELOPER_PASSWORD")
        if self.bootstrap_pic_password in DEFAULT_BOOTSTRAP_PASSWORDS:
            insecure.append("BOOTSTRAP_PIC_PASSWORD")
        if self.bootstrap_auditor_password in DEFAULT_BOOTSTRAP_PASSWORDS:
            insecure.append("BOOTSTRAP_AUDITOR_PASSWORD")
        if self.bootstrap_device_credential == DEFAULT_BOOTSTRAP_DEVICE_CREDENTIAL:
            insecure.append("BOOTSTRAP_DEVICE_CREDENTIAL")
        if not self.mqtt_host.strip():
            insecure.append("MQTT_HOST")
        if not self.go_whatsapp_base_url.strip():
            insecure.append("GO_WHATSAPP_BASE_URL")
        if not self.go_whatsapp_send_path.strip():
            insecure.append("GO_WHATSAPP_SEND_PATH")
        if not self.go_whatsapp_device_id.strip():
            insecure.append("GO_WHATSAPP_DEVICE_ID")
        if not self.go_whatsapp_token.strip() and not (
            self.go_whatsapp_username.strip() and self.go_whatsapp_password.strip()
        ):
            insecure.append("GO_WHATSAPP_TOKEN or GO_WHATSAPP_USERNAME/GO_WHATSAPP_PASSWORD")
        if not self.worker_ffmpeg_path.strip():
            insecure.append("WORKER_FFMPEG_PATH")
        elif which(self.worker_ffmpeg_path) is None and not Path(self.worker_ffmpeg_path).exists():
            insecure.append("WORKER_FFMPEG_PATH executable")
        if not self.snapshot_storage_path.strip():
            insecure.append("SNAPSHOT_STORAGE_PATH")
        if not self.worker_health_path.strip():
            insecure.append("WORKER_HEALTH_PATH")
        if not Path(self.ppe_model_path).exists() and not Path(self.ppe_model_archive_path).exists():
            insecure.append("PPE_MODEL_PATH or PPE_MODEL_ARCHIVE_PATH")
        if find_spec("ultralytics") is None:
            insecure.append("ultralytics dependency")
        if find_spec("torch") is None:
            insecure.append("torch dependency")
        if insecure:
            raise ValueError(
                "Production/staging settings must override insecure defaults: " + ", ".join(insecure)
            )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
