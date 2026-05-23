from __future__ import annotations

import subprocess
import shutil
import json
import signal
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from time import sleep, time

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.models import Camera, Sector, SecurityLog
from app.schemas import DetectionIn
from app.services.detection_events import persist_detection_event
from app.services.frame_store import FrameStore, frame_store
from app.services.maintenance import mark_stale_alarm_devices_offline
from app.services.notifications import process_due_whatsapp_notifications
from app.vision.stabilizer import DetectionStabilizer, classify_apd


@dataclass
class RawDetection:
    person_count: int
    helmet_detected: bool
    vest_detected: bool
    confidence: float | None = None


@dataclass
class WorkerAnalysis:
    person_count: int
    helmet_detected: bool
    vest_detected: bool
    status_apd: str
    confidence: float | None
    confirmed_violation: bool
    emit_event: bool


class RawAPDAnalyzer:
    def detect(self, camera: Camera, frame_bytes: bytes) -> RawDetection:
        raise NotImplementedError


class NoopRawAPDAnalyzer(RawAPDAnalyzer):
    def detect(self, camera: Camera, frame_bytes: bytes) -> RawDetection:
        return RawDetection(person_count=0, helmet_detected=True, vest_detected=True, confidence=None)


class YOLORawAPDAnalyzer(RawAPDAnalyzer):
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._model = None

    def _model_path(self) -> Path:
        model_path = Path(self._settings.ppe_model_path)
        if model_path.exists():
            return model_path

        archive_path = Path(self._settings.ppe_model_archive_path)
        if not archive_path.exists():
            raise RuntimeError(f"PPE model not found at {model_path} or {archive_path}")

        model_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(archive_path, model_path)
        return model_path

    def _load_model(self):
        model_path = self._model_path()
        if self._model is None:
            try:
                from ultralytics import YOLO
            except ImportError as exc:
                raise RuntimeError("ultralytics is required for YOLO APD inference") from exc
            self._model = YOLO(str(model_path))
        return self._model

    def _decode_frame(self, frame_bytes: bytes):
        try:
            import cv2
            import numpy as np
        except ImportError as exc:
            raise RuntimeError("opencv-python and numpy are required for YOLO APD inference") from exc

        buffer = np.frombuffer(frame_bytes, dtype=np.uint8)
        frame = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
        if frame is None:
            raise RuntimeError("Unable to decode camera frame for YOLO APD inference")
        return frame

    def detect(self, camera: Camera, frame_bytes: bytes) -> RawDetection:
        result = self._load_model()(self._decode_frame(frame_bytes), verbose=False, conf=self._settings.yolo_confidence_threshold)[0]
        names = getattr(result, "names", {}) or {}
        person_count = 0
        helmet_detected = False
        vest_detected = False
        no_helmet_detected = False
        no_vest_detected = False
        confidences: list[float] = []

        boxes = getattr(result, "boxes", None)
        if boxes is not None:
            for item in boxes:
                class_id = int(item.cls[0])
                confidence = float(item.conf[0])
                if confidence < self._settings.yolo_confidence_threshold:
                    continue
                label = str(names.get(class_id, class_id)).lower()
                confidences.append(confidence)
                if label in self._settings.yolo_person_label_set:
                    person_count += 1
                elif label in self._settings.yolo_helmet_label_set:
                    helmet_detected = True
                elif label in self._settings.yolo_vest_label_set:
                    vest_detected = True
                elif label in self._settings.yolo_no_helmet_label_set:
                    no_helmet_detected = True
                elif label in self._settings.yolo_no_vest_label_set:
                    no_vest_detected = True

        if person_count == 0:
            return RawDetection(person_count=0, helmet_detected=True, vest_detected=True, confidence=max(confidences, default=None))

        return RawDetection(
            person_count=person_count,
            helmet_detected=helmet_detected and not no_helmet_detected,
            vest_detected=vest_detected and not no_vest_detected,
            confidence=max(confidences, default=None),
        )


class FallbackRawAPDAnalyzer(RawAPDAnalyzer):
    def __init__(self, primary: RawAPDAnalyzer, fallback: RawAPDAnalyzer | None = None) -> None:
        self._primary = primary
        self._fallback = fallback or NoopRawAPDAnalyzer()

    def detect(self, camera: Camera, frame_bytes: bytes) -> RawDetection:
        try:
            return self._primary.detect(camera, frame_bytes)
        except RuntimeError:
            return self._fallback.detect(camera, frame_bytes)


class StabilizedAPDAnalyzer:
    def __init__(self, raw_analyzer: RawAPDAnalyzer, settings: Settings | None = None) -> None:
        self._raw_analyzer = raw_analyzer
        self._settings = settings or get_settings()
        self._stabilizers: dict[int, DetectionStabilizer] = {}
        self._last_emitted_state: dict[int, str] = {}

    def _get_stabilizer(self, camera_id: int) -> DetectionStabilizer:
        stabilizer = self._stabilizers.get(camera_id)
        if stabilizer is None:
            stabilizer = DetectionStabilizer(
                violation_frames=self._settings.detection_confirmation_frames,
                safe_frames=self._settings.detection_safe_frames,
                cooldown_seconds=self._settings.detection_cooldown_seconds,
            )
            self._stabilizers[camera_id] = stabilizer
        return stabilizer

    def analyze(self, camera: Camera, frame_bytes: bytes) -> WorkerAnalysis:
        raw = self._raw_analyzer.detect(camera, frame_bytes)
        status_apd, _, _ = classify_apd(raw.helmet_detected, raw.vest_detected)
        stabilizer = self._get_stabilizer(camera.id)
        decision = stabilizer.update(status_apd, now=time())

        emit_event = False
        last_state = self._last_emitted_state.get(camera.id)
        if raw.person_count > 0 and decision.confirmed_violation:
            emit_event = True
            self._last_emitted_state[camera.id] = "violation"
        elif raw.person_count > 0 and decision.state == "safe" and last_state == "violation":
            emit_event = True
            self._last_emitted_state[camera.id] = "safe"

        return WorkerAnalysis(
            person_count=raw.person_count,
            helmet_detected=raw.helmet_detected,
            vest_detected=raw.vest_detected,
            status_apd=status_apd,
            confidence=raw.confidence,
            confirmed_violation=decision.confirmed_violation,
            emit_event=emit_event,
        )


class FFmpegFrameGrabber:
    def __init__(self, ffmpeg_path: str, timeout_seconds: float) -> None:
        self._ffmpeg_path = ffmpeg_path
        self._timeout_seconds = timeout_seconds

    def grab_jpeg(self, camera: Camera) -> bytes:
        command = [
            self._ffmpeg_path,
            "-loglevel",
            "error",
            "-rtsp_transport",
            "tcp",
            "-i",
            camera.rtsp_url,
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "mjpeg",
            "pipe:1",
        ]
        result = subprocess.run(command, capture_output=True, timeout=self._timeout_seconds, check=False)
        if result.returncode != 0 or not result.stdout:
            message = result.stderr.decode("utf-8", errors="ignore") or "ffmpeg failed"
            raise RuntimeError(message)
        return result.stdout


class WorkerRuntime:
    def __init__(
        self,
        sessionmaker_factory: sessionmaker[Session],
        *,
        frame_grabber: FFmpegFrameGrabber | None = None,
        analyzer: StabilizedAPDAnalyzer | None = None,
        frames: FrameStore | None = None,
        snapshots_dir: str | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._sessionmaker = sessionmaker_factory
        self._frame_grabber = frame_grabber or FFmpegFrameGrabber(self._settings.worker_ffmpeg_path, self._settings.worker_frame_timeout_seconds)
        self._analyzer = analyzer or self._default_analyzer()
        self._frames = frames or frame_store
        self._snapshots_dir = Path(snapshots_dir or self._settings.snapshot_storage_path)
        self._health_path = Path(self._settings.worker_health_path)
        self._last_maintenance_at = 0.0
        self._camera_failures: dict[int, int] = {}
        self._should_stop = False

    def _default_analyzer(self) -> StabilizedAPDAnalyzer:
        yolo = YOLORawAPDAnalyzer(self._settings)
        if self._settings.is_production_like:
            return StabilizedAPDAnalyzer(yolo, self._settings)
        return StabilizedAPDAnalyzer(FallbackRawAPDAnalyzer(yolo), self._settings)

    def _active_cameras(self, db: Session) -> list[Camera]:
        stmt = (
            select(Camera)
            .join(Sector, Sector.id == Camera.sector_id)
            .where(Sector.status == "active")
            .where(Camera.status != "disabled")
            .order_by(Camera.id)
        )
        return list(db.scalars(stmt).all())

    def _log_camera_event(self, db: Session, camera: Camera, event_type: str, description: str, status_value: str) -> None:
        db.add(
            SecurityLog(
                actor_type="camera",
                actor_id=str(camera.id),
                event_type=event_type,
                description=description,
                status=status_value,
            )
        )

    def _snapshot_path(self, camera_id: int) -> Path:
        self._snapshots_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        return self._snapshots_dir / f"camera_{camera_id}_{timestamp}.jpg"

    def _latest_snapshot_path(self, camera_id: int) -> Path:
        self._snapshots_dir.mkdir(parents=True, exist_ok=True)
        return self._snapshots_dir / f"camera_{camera_id}_latest.jpg"

    def _prune_snapshots(self, camera_id: int) -> None:
        retention_count = max(self._settings.snapshot_retention_count, 1)
        pattern = f"camera_{camera_id}_*.jpg"
        snapshots = sorted(
            [path for path in self._snapshots_dir.glob(pattern) if not path.name.endswith("_latest.jpg")],
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
        for stale_path in snapshots[retention_count:]:
            stale_path.unlink(missing_ok=True)

    def _process_camera(self, db: Session, camera: Camera) -> bool:
        previous_status = camera.status
        try:
            frame_bytes = self._frame_grabber.grab_jpeg(camera)
        except Exception as exc:
            self._camera_failures[camera.id] = self._camera_failures.get(camera.id, 0) + 1
            camera.status = "offline"
            if previous_status != "offline" or self._camera_failures[camera.id] == self._settings.worker_camera_failure_threshold:
                self._log_camera_event(db, camera, "stream_test_failure", f"Frame grab failed: {exc}", "failed")
            db.commit()
            return False

        self._camera_failures[camera.id] = 0
        snapshot_path = self._snapshot_path(camera.id)
        snapshot_path.write_bytes(frame_bytes)
        self._latest_snapshot_path(camera.id).write_bytes(frame_bytes)
        self._prune_snapshots(camera.id)
        self._frames.publish(camera.id, frame_bytes)

        camera.status = "online"
        camera.last_seen = datetime.now(timezone.utc)
        if previous_status != "online":
            self._log_camera_event(db, camera, "stream_test", f"Frame capture succeeded for {camera.name}", "success")

        analysis = self._analyzer.analyze(camera, frame_bytes)
        db.commit()

        if not analysis.emit_event:
            return True

        payload = DetectionIn(
            sector_id=camera.sector_id,
            camera_id=camera.id,
            person_count=analysis.person_count,
            helmet_detected=analysis.helmet_detected,
            vest_detected=analysis.vest_detected,
            status_apd=analysis.status_apd,
            confidence=analysis.confidence,
            snapshot_path=str(snapshot_path),
            confirmed_violation=analysis.confirmed_violation,
        )
        persist_detection_event(db, payload)
        return True

    def _run_maintenance_if_due(self, db: Session) -> None:
        now = time()
        if now - self._last_maintenance_at < self._settings.maintenance_sweep_interval_seconds:
            return
        stale_devices = mark_stale_alarm_devices_offline(db, timeout_seconds=self._settings.device_stale_timeout_seconds)
        notifications = process_due_whatsapp_notifications(db)
        if stale_devices or notifications:
            db.commit()
        self._last_maintenance_at = now

    def _write_health(self, *, status_value: str, cameras_checked: int, camera_failures: int, error: str | None = None) -> None:
        payload = {
            "status": status_value,
            "last_cycle_at": datetime.now(timezone.utc).isoformat(),
            "cameras_checked": cameras_checked,
            "camera_failures": camera_failures,
            "failure_counts": self._camera_failures,
        }
        if error:
            payload["error"] = error
        self._health_path.parent.mkdir(parents=True, exist_ok=True)
        self._health_path.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")

    def run_cycle(self) -> None:
        cameras_checked = 0
        camera_failures = 0
        try:
            with self._sessionmaker() as db:
                self._run_maintenance_if_due(db)
                cameras = self._active_cameras(db)
                cameras_checked = len(cameras)
                for camera in cameras:
                    if not self._process_camera(db, camera):
                        camera_failures += 1
            self._write_health(status_value="ok", cameras_checked=cameras_checked, camera_failures=camera_failures)
        except Exception as exc:
            self._write_health(
                status_value="unhealthy",
                cameras_checked=cameras_checked,
                camera_failures=camera_failures,
                error=str(exc),
            )
            raise

    def serve_forever(self) -> None:
        signal.signal(signal.SIGTERM, self.request_stop)
        signal.signal(signal.SIGINT, self.request_stop)
        while not self._should_stop:
            self.run_cycle()
            sleep(self._settings.worker_poll_interval_seconds)
        self._write_health(status_value="stopped", cameras_checked=0, camera_failures=0)

    def request_stop(self, signum=None, frame=None) -> None:
        self._should_stop = True
