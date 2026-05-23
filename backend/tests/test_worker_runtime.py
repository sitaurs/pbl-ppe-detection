import base64
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.config import Settings
from app.db.session import get_sessionmaker
from app.models import AlarmDevice, Camera, Detection, Notification, Violation
from app.services.frame_store import FrameStore
from app.services.worker_runtime import (
    FallbackRawAPDAnalyzer,
    RawAPDAnalyzer,
    RawDetection,
    StabilizedAPDAnalyzer,
    WorkerRuntime,
    YOLORawAPDAnalyzer,
)


SAMPLE_JPEG = base64.b64decode(
    b"/9j/4AAQSkZJRgABAQAAAQABAAD/2wCEAAkGBxAQEBAQEBAVFRUVFRUVFRUVFRUVFRUQFRUWFhUVFRUYHSggGBolHRUVITEhJSkrLi4uFx8zODMsNygtLisBCgoKDg0OGhAQGy0lICYtLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLf/AABEIAAEAAgMBIgACEQEDEQH/xAAXAAADAQAAAAAAAAAAAAAAAAAAAQMC/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEAMQAAAB6A//xAAVEAEBAAAAAAAAAAAAAAAAAAAAIf/aAAgBAQABBQJf/8QAFBEBAAAAAAAAAAAAAAAAAAAAEP/aAAgBAwEBPwF//8QAFBEBAAAAAAAAAAAAAAAAAAAAEP/aAAgBAgEBPwF//8QAFBABAAAAAAAAAAAAAAAAAAAAEP/aAAgBAQAGPwJf/8QAFBABAAAAAAAAAAAAAAAAAAAAEP/aAAgBAQABPyF//9k="
)


class ScriptedAnalyzer(RawAPDAnalyzer):
    def __init__(self, outputs):
        self._outputs = list(outputs)

    def detect(self, camera, frame_bytes):
        return self._outputs.pop(0)


class StaticFrameGrabber:
    def __init__(self, content: bytes):
        self._content = content

    def grab_jpeg(self, camera):
        return self._content


class FailingAnalyzer(RawAPDAnalyzer):
    def detect(self, camera, frame_bytes):
        raise RuntimeError("model unavailable")


class FakeBox:
    def __init__(self, class_id: int, confidence: float):
        self.cls = [class_id]
        self.conf = [confidence]


class FakeResult:
    names = {0: "person", 1: "helmet", 2: "vest", 3: "no_helmet", 4: "no_vest"}

    def __init__(self):
        self.boxes = [FakeBox(0, 0.91), FakeBox(1, 0.82), FakeBox(4, 0.77)]


class FakeModel:
    def __call__(self, frame_bytes, verbose=False, conf=0.25):
        assert getattr(frame_bytes, "shape", None) is not None
        assert verbose is False
        assert conf == 0.25
        return [FakeResult()]


def test_worker_runtime_creates_confirmed_violation_after_consecutive_frames(client):
    sessionmaker = get_sessionmaker()
    frames = FrameStore()
    analyzer = StabilizedAPDAnalyzer(
        ScriptedAnalyzer(
            [
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
            ]
        )
    )
    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=StaticFrameGrabber(SAMPLE_JPEG),
        analyzer=analyzer,
        frames=frames,
    )

    runtime.run_cycle()
    runtime.run_cycle()
    runtime.run_cycle()

    with sessionmaker() as db:
        detections = list(db.scalars(select(Detection).order_by(Detection.id)).all())
        violations = list(db.scalars(select(Violation).order_by(Violation.id)).all())
        camera = db.get(Camera, 1)

    assert camera is not None
    assert camera.status == "online"
    assert camera.last_seen is not None
    assert len(detections) == 1
    assert detections[0].status_apd == "no_helmet"
    assert len(violations) == 1
    assert violations[0].violation_type == "no_helmet"
    assert frames.get(1) is not None


def test_worker_runtime_emits_recovery_detection_after_safe_frames(client):
    sessionmaker = get_sessionmaker()
    analyzer = StabilizedAPDAnalyzer(
        ScriptedAnalyzer(
            [
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=True, vest_detected=True, confidence=0.9),
                RawDetection(person_count=1, helmet_detected=True, vest_detected=True, confidence=0.9),
                RawDetection(person_count=1, helmet_detected=True, vest_detected=True, confidence=0.9),
            ]
        )
    )
    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=StaticFrameGrabber(SAMPLE_JPEG),
        analyzer=analyzer,
        frames=FrameStore(),
    )

    for _ in range(6):
        runtime.run_cycle()

    with sessionmaker() as db:
        detections = list(db.scalars(select(Detection).order_by(Detection.id)).all())

    assert [item.status_apd for item in detections] == ["no_helmet", "complete"]


def test_worker_runtime_creates_notification_and_alarm_log_flow(client):
    sessionmaker = get_sessionmaker()
    frames = FrameStore()
    analyzer = StabilizedAPDAnalyzer(
        ScriptedAnalyzer(
            [
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
                RawDetection(person_count=1, helmet_detected=False, vest_detected=True, confidence=0.8),
            ]
        )
    )
    runtime = WorkerRuntime(
        sessionmaker,
        frame_grabber=StaticFrameGrabber(SAMPLE_JPEG),
        analyzer=analyzer,
        frames=frames,
    )

    runtime.run_cycle()
    runtime.run_cycle()
    runtime.run_cycle()

    with sessionmaker() as db:
        notifications = list(db.scalars(select(Notification).order_by(Notification.id)).all())
        devices = list(db.scalars(select(AlarmDevice).order_by(AlarmDevice.id)).all())

    assert len(devices) == 1
    assert len(notifications) == 1
    assert notifications[0].delivery_status == "queued"
    assert notifications[0].channel == "whatsapp"


def test_worker_runtime_default_analyzer_is_yolo_with_noop_fallback(client):
    sessionmaker = get_sessionmaker()
    runtime = WorkerRuntime(sessionmaker, frame_grabber=StaticFrameGrabber(SAMPLE_JPEG), frames=FrameStore())

    assert isinstance(runtime._analyzer._raw_analyzer, FallbackRawAPDAnalyzer)
    assert isinstance(runtime._analyzer._raw_analyzer._primary, YOLORawAPDAnalyzer)


def test_worker_runtime_production_default_analyzer_has_no_noop_fallback(client, tmp_path):
    sessionmaker = get_sessionmaker()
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

    runtime = WorkerRuntime(sessionmaker, frame_grabber=StaticFrameGrabber(SAMPLE_JPEG), frames=FrameStore(), settings=settings)

    assert isinstance(runtime._analyzer._raw_analyzer, YOLORawAPDAnalyzer)


def test_yolo_raw_analyzer_copies_model_archive_and_maps_labels(tmp_path):
    archive_path = tmp_path / "best.pt.zip"
    archive_path.write_bytes(b"fake-model")
    model_path = tmp_path / "models" / "ppe" / "best.pt"
    settings = Settings(ppe_model_path=str(model_path), ppe_model_archive_path=str(archive_path))
    analyzer = YOLORawAPDAnalyzer(settings)
    assert analyzer._model_path().read_bytes() == b"fake-model"
    analyzer._model = FakeModel()
    analyzer._decode_frame = lambda frame_bytes: type("Frame", (), {"shape": (1, 1, 3)})()
    camera = Camera(id=1, sector_id=1, name="Cam", rtsp_url="rtsp://example.test/stream")

    detection = analyzer.detect(camera, SAMPLE_JPEG)

    assert detection.person_count == 1
    assert detection.helmet_detected is True
    assert detection.vest_detected is False
    assert detection.confidence == 0.91


def test_yolo_fallback_returns_safe_detection_when_model_unavailable():
    analyzer = FallbackRawAPDAnalyzer(FailingAnalyzer())
    camera = Camera(id=1, sector_id=1, name="Cam", rtsp_url="rtsp://example.test/stream")

    detection = analyzer.detect(camera, SAMPLE_JPEG)

    assert detection == RawDetection(person_count=0, helmet_detected=True, vest_detected=True, confidence=None)


def test_sweep_stale_marks_device_offline_and_logs_timeout(client):
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        device = db.get(AlarmDevice, 1)
        assert device is not None
        device.status = "online"
        device.last_seen = datetime.now(timezone.utc) - timedelta(seconds=300)
        db.commit()

    from fastapi.testclient import TestClient

    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    token = response.json()["access_token"]

    sweep = client.post("/api/v1/alarm-devices/sweep-stale", headers={"Authorization": f"Bearer {token}"})
    assert sweep.status_code == 200
    assert sweep.json()["updated"] == 1
    assert sweep.json()["device_uids"] == ["esp32-prototype-001"]
