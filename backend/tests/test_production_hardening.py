from datetime import datetime, timedelta, timezone

import json

import pytest
import httpx
from sqlalchemy import select

from app.core.config import DEFAULT_DATABASE_URL, Settings
from app.db.session import get_sessionmaker
from app.models import AlarmDevice, Camera, Notification
from app.services.frame_store import FrameStore
from app.services.worker_runtime import WorkerRuntime


class StaticFrameGrabber:
    def __init__(self, content: bytes = b"jpeg"):
        self.content = content

    def grab_jpeg(self, camera):
        return self.content


class FailingFrameGrabber:
    def grab_jpeg(self, camera):
        raise RuntimeError("rtsp unavailable")


class NoEventAnalyzer:
    def analyze(self, camera, frame_bytes):
        return type(
            "Analysis",
            (),
            {
                "emit_event": False,
                "person_count": 0,
                "helmet_detected": True,
                "vest_detected": True,
                "status_apd": "complete",
                "confidence": None,
                "confirmed_violation": False,
            },
        )()


def httpx_json_response(url: str, payload: dict) -> httpx.Response:
    return httpx.Response(200, json=payload, request=httpx.Request("POST", url))


def test_production_settings_reject_missing_runtime_dependencies(tmp_path):
    with pytest.raises(ValueError) as exc:
        Settings(
            app_env="production",
            secret_key="prod-secret",
            worker_api_key="prod-worker-key",
            database_url="postgresql+psycopg://user:pass@db/prod",
            cors_origins="https://dashboard.example.com",
            seed_demo_assets=False,
            bootstrap_admin_password="prod-admin",
            bootstrap_developer_password="prod-developer",
            bootstrap_pic_password="prod-pic",
            bootstrap_auditor_password="prod-auditor",
            bootstrap_device_credential="prod-device",
            go_whatsapp_base_url="",
            ppe_model_path=str(tmp_path / "missing.pt"),
            ppe_model_archive_path=str(tmp_path / "missing.zip"),
        )

    message = str(exc.value)
    assert "GO_WHATSAPP_BASE_URL" in message
    assert "PPE_MODEL_PATH or PPE_MODEL_ARCHIVE_PATH" in message


def test_production_settings_reject_missing_ffmpeg(tmp_path):
    model_path = tmp_path / "best.pt"
    model_path.write_bytes(b"model")

    with pytest.raises(ValueError) as exc:
        Settings(
            app_env="production",
            secret_key="prod-secret",
            worker_api_key="prod-worker-key",
            database_url="postgresql+psycopg://user:pass@db/prod",
            cors_origins="https://dashboard.example.com",
            seed_demo_assets=False,
            bootstrap_admin_password="prod-admin",
            bootstrap_developer_password="prod-developer",
            bootstrap_pic_password="prod-pic",
            bootstrap_auditor_password="prod-auditor",
            bootstrap_device_credential="prod-device",
            mqtt_host="broker.example.com",
            go_whatsapp_base_url="https://gowa.example.com",
            go_whatsapp_username="admin",
            go_whatsapp_password="secret",
            go_whatsapp_device_id="pbl-alarm",
            snapshot_storage_path=str(tmp_path / "snapshots"),
            ppe_model_path=str(model_path),
            worker_ffmpeg_path="definitely-missing-ffmpeg",
        )

    assert "WORKER_FFMPEG_PATH executable" in str(exc.value)


def test_production_settings_accept_explicit_runtime_contract(tmp_path):
    model_path = tmp_path / "best.pt"
    model_path.write_bytes(b"model")

    settings = Settings(
        app_env="production",
        secret_key="prod-secret",
        worker_api_key="prod-worker-key",
        database_url="postgresql+psycopg://user:pass@db/prod",
        cors_origins="https://dashboard.example.com",
        seed_demo_assets=False,
        bootstrap_admin_password="prod-admin",
        bootstrap_developer_password="prod-developer",
        bootstrap_pic_password="prod-pic",
        bootstrap_auditor_password="prod-auditor",
        bootstrap_device_credential="prod-device",
        mqtt_host="broker.example.com",
        go_whatsapp_base_url="https://gowa.example.com",
        go_whatsapp_username="admin",
        go_whatsapp_password="secret",
        go_whatsapp_device_id="pbl-alarm",
        snapshot_storage_path=str(tmp_path / "snapshots"),
        ppe_model_path=str(model_path),
    )

    assert settings.is_production_like is True
    assert settings.database_url != DEFAULT_DATABASE_URL


def test_readiness_endpoint_checks_database(client):
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["database"] == "ok"


def test_metrics_endpoint_exposes_basic_operational_gauges(client):
    response = client.get("/metrics")

    assert response.status_code == 200
    body = response.text
    assert "pbl_api_ready 1" in body
    assert "pbl_violations_total" in body
    assert "pbl_notifications_dead_letter_total" in body
    assert "pbl_alarm_devices_offline" in body
    assert "pbl_cameras_offline" in body


def test_gowa_text_contract_uses_basic_auth_device_header_and_jid(monkeypatch):
    from app.core import config
    from app.services import notifications

    config.get_settings.cache_clear()
    settings = Settings(
        go_whatsapp_base_url="https://gowa.example.com",
        go_whatsapp_username="admin",
        go_whatsapp_password="secret",
        go_whatsapp_device_id="pbl-alarm",
    )
    monkeypatch.setattr(notifications, "get_settings", lambda: settings)
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return httpx_json_response(url, {"results": {"message_id": "msg-1"}})

    monkeypatch.setattr(notifications.httpx, "post", fake_post)

    status, provider_id, error = notifications.send_whatsapp_message("08123456789", "halo")

    assert status == "sent"
    assert provider_id == "msg-1"
    assert error is None
    assert captured["url"] == "https://gowa.example.com/send/message"
    assert captured["json"] == {"phone": "628123456789@s.whatsapp.net", "message": "halo"}
    assert captured["headers"]["X-Device-Id"] == "pbl-alarm"
    assert isinstance(captured["auth"], httpx.BasicAuth)


def test_gowa_retry_passes_idempotency_key(monkeypatch):
    from app.services import notifications

    settings = Settings(
        go_whatsapp_base_url="https://gowa.example.com",
        go_whatsapp_username="admin",
        go_whatsapp_password="secret",
        go_whatsapp_device_id="pbl-alarm",
    )
    monkeypatch.setattr(notifications, "get_settings", lambda: settings)
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return httpx_json_response(url, {"id": "msg-1"})

    monkeypatch.setattr(notifications.httpx, "post", fake_post)

    status, _, _ = notifications.send_whatsapp_message("628123", "halo", idempotency_key="notification-1")

    assert status == "sent"
    assert captured["headers"]["Idempotency-Key"] == "notification-1"
    assert captured["headers"]["X-Idempotency-Key"] == "notification-1"


def test_gowa_image_contract_uses_multipart(monkeypatch, tmp_path):
    from app.services import notifications

    image_path = tmp_path / "snapshot.jpg"
    image_path.write_bytes(b"jpeg")
    settings = Settings(
        go_whatsapp_base_url="https://gowa.example.com",
        go_whatsapp_username="admin",
        go_whatsapp_password="secret",
        go_whatsapp_device_id="pbl-alarm",
    )
    monkeypatch.setattr(notifications, "get_settings", lambda: settings)
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return httpx_json_response(url, {"id": "img-1"})

    monkeypatch.setattr(notifications.httpx, "post", fake_post)

    status, provider_id, error = notifications.send_whatsapp_message("628123@s.whatsapp.net", "caption", str(image_path))

    assert status == "sent"
    assert provider_id == "img-1"
    assert error is None
    assert captured["url"] == "https://gowa.example.com/send/image"
    assert captured["data"] == {"phone": "628123@s.whatsapp.net", "caption": "caption"}
    assert "image" in captured["files"]


def test_notification_reconcile_checks_gowa_recipient(client, monkeypatch):
    from app.services import notifications

    settings = Settings(
        go_whatsapp_base_url="https://gowa.example.com",
        go_whatsapp_username="admin",
        go_whatsapp_password="secret",
        go_whatsapp_device_id="pbl-alarm",
    )
    monkeypatch.setattr(notifications, "get_settings", lambda: settings)
    captured = {}

    def fake_get(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return httpx.Response(
            200,
            json={"results": {"is_registered": True}},
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(notifications.httpx, "get", fake_get)
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        notification = Notification(
            violation_id=1,
            sector_id=1,
            recipient_phone="08123456789",
            channel="whatsapp",
            message_caption="test",
            delivery_status="sent",
        )
        db.add(notification)
        db.commit()
        notification_id = notification.id

    token = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"}).json()["access_token"]
    response = client.post(f"/api/v1/notifications/{notification_id}/reconcile", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["recipient_registered"] is True
    assert response.json()["provider_status"] == "checked"
    assert captured["url"] == "https://gowa.example.com/user/check"
    assert captured["params"] == {"phone": "628123456789@s.whatsapp.net"}


def test_camera_test_runs_real_rtsp_probe_success(client, monkeypatch):
    from app.api import cameras

    class Probe:
        def __init__(self, ffmpeg_path, timeout_seconds):
            pass

        def grab_jpeg(self, camera):
            return b"jpeg"

    monkeypatch.setattr(cameras, "FFmpegFrameGrabber", Probe)
    token = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"}).json()["access_token"]

    response = client.post("/api/v1/cameras/1/test", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_camera_test_runs_real_rtsp_probe_failure(client, monkeypatch):
    from app.api import cameras

    class Probe:
        def __init__(self, ffmpeg_path, timeout_seconds):
            pass

        def grab_jpeg(self, camera):
            raise RuntimeError("cannot connect")

    monkeypatch.setattr(cameras, "FFmpegFrameGrabber", Probe)
    token = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"}).json()["access_token"]

    response = client.post("/api/v1/cameras/1/test", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 503
    with get_sessionmaker()() as db:
        camera = db.get(Camera, 1)
        assert camera.status == "offline"


def test_worker_cycle_automatically_sweeps_stale_alarm_devices(client):
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        device = db.get(AlarmDevice, 1)
        assert device is not None
        device.status = "online"
        device.last_seen = datetime.now(timezone.utc) - timedelta(seconds=300)
        db.commit()

    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=FailingFrameGrabber(),
        analyzer=NoEventAnalyzer(),
        frames=FrameStore(),
    )
    runtime.run_cycle()

    with sessionmaker() as db:
        device = db.get(AlarmDevice, 1)
        assert device.status == "offline"


def test_worker_cycle_writes_health_file(client, tmp_path):
    sessionmaker = get_sessionmaker()
    settings = Settings(worker_health_path=str(tmp_path / "worker-health.json"))
    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=FailingFrameGrabber(),
        analyzer=NoEventAnalyzer(),
        frames=FrameStore(),
        settings=settings,
    )

    runtime.run_cycle()

    health = json.loads((tmp_path / "worker-health.json").read_text(encoding="utf-8"))
    assert health["status"] == "ok"
    assert health["cameras_checked"] == 1
    assert health["camera_failures"] == 1
    assert health["failure_counts"] == {"1": 1}


def test_worker_cycle_writes_rotated_snapshots_and_prunes(client, tmp_path):
    sessionmaker = get_sessionmaker()
    settings = Settings(snapshot_storage_path=str(tmp_path), snapshot_retention_count=1)
    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=StaticFrameGrabber(b"jpeg"),
        analyzer=NoEventAnalyzer(),
        frames=FrameStore(),
        settings=settings,
    )

    runtime.run_cycle()
    runtime.run_cycle()

    assert (tmp_path / "camera_1_latest.jpg").exists()
    rotated = [path for path in tmp_path.glob("camera_1_*.jpg") if not path.name.endswith("_latest.jpg")]
    assert len(rotated) == 1


def test_notification_retry_endpoint_moves_failure_to_dead_letter(client, monkeypatch):
    from app.services import notifications

    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        notification = Notification(
            violation_id=1,
            sector_id=1,
            recipient_phone="628123",
            channel="whatsapp",
            message_caption="test",
            delivery_status="failed",
            attempt_count=2,
        )
        db.add(notification)
        db.commit()
        notification_id = notification.id

    monkeypatch.setattr(
        notifications,
        "send_whatsapp_message",
        lambda phone, message, media_path=None, idempotency_key=None: ("failed", None, "boom"),
    )
    token = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"}).json()["access_token"]

    response = client.post(f"/api/v1/notifications/{notification_id}/retry", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["delivery_status"] == "dead_letter"
    assert response.json()["attempt_count"] == 3
    assert response.json()["last_error"] == "boom"


def test_due_whatsapp_notifications_are_retried_by_worker_maintenance(client, monkeypatch):
    from app.services import notifications

    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        notification = Notification(
            violation_id=1,
            sector_id=1,
            recipient_phone="628123",
            channel="whatsapp",
            message_caption="test",
            delivery_status="retrying",
            next_attempt_at=datetime.now(timezone.utc) - timedelta(seconds=1),
        )
        db.add(notification)
        db.commit()
        notification_id = notification.id

    monkeypatch.setattr(
        notifications,
        "send_whatsapp_message",
        lambda phone, message, media_path=None, idempotency_key=None: ("sent", "msg-1", None),
    )
    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=FailingFrameGrabber(),
        analyzer=NoEventAnalyzer(),
        frames=FrameStore(),
    )
    runtime.run_cycle()

    with sessionmaker() as db:
        notification = db.get(Notification, notification_id)
        assert notification.delivery_status == "sent"
        assert notification.provider_message_id == "msg-1"
