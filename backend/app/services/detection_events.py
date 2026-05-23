from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AlarmDevice, AlarmLog, Detection, Notification, Sector, Violation
from app.schemas import DetectionIn
from app.core.config import get_settings
from app.services.alarm import build_alarm_payload, get_alarm_command_topic, publish_mqtt_payload
from app.services.notifications import build_violation_caption, create_whatsapp_notification
from app.vision.stabilizer import classify_apd


@dataclass
class DetectionEventResult:
    detection: Detection
    violation: Violation | None
    notification: Notification | None
    alarm_command_queued: bool


def persist_detection_event(db: Session, payload: DetectionIn) -> DetectionEventResult:
    settings = get_settings()
    sector = db.get(Sector, payload.sector_id)
    if not sector:
        raise ValueError("Sector not found")

    status_apd, violation_type, severity = classify_apd(payload.helmet_detected, payload.vest_detected)
    status_apd = payload.status_apd or status_apd
    detection = Detection(
        sector_id=payload.sector_id,
        camera_id=payload.camera_id,
        person_count=payload.person_count,
        helmet_detected=payload.helmet_detected,
        vest_detected=payload.vest_detected,
        status_apd=status_apd,
        confidence=payload.confidence,
        snapshot_path=payload.snapshot_path,
    )
    db.add(detection)
    db.flush()

    violation = None
    notification = None
    alarm_queued = False
    if violation_type and payload.confirmed_violation:
        caption = build_violation_caption(sector, violation_type, payload.confidence)
        violation = Violation(
            detection_id=detection.id,
            sector_id=sector.id,
            violation_type=violation_type,
            severity=severity or "medium",
            caption_text=caption,
        )
        db.add(violation)
        db.flush()

        notification = create_whatsapp_notification(
            db,
            violation_id=violation.id,
            sector=sector,
            caption=caption,
            media_path=payload.snapshot_path,
        )

        device = db.scalar(select(AlarmDevice).where(AlarmDevice.sector_id == sector.id, AlarmDevice.status != "disabled"))
        if device:
            alarm_payload = build_alarm_payload(sector_id=sector.id, event=violation_type)
            published = publish_mqtt_payload(
                host=settings.mqtt_host,
                port=settings.mqtt_port,
                username=settings.mqtt_username,
                password=settings.mqtt_password,
                use_tls=settings.mqtt_tls,
                topic=get_alarm_command_topic(device),
                payload=alarm_payload,
            )
            db.add(
                AlarmLog(
                    sector_id=sector.id,
                    alarm_device_id=device.id,
                    violation_id=violation.id,
                    state="published" if published else "queued",
                    duration_ms=5000,
                )
            )
            alarm_queued = True

    db.commit()
    db.refresh(detection)
    if violation:
        db.refresh(violation)
    if notification:
        db.refresh(notification)

    return DetectionEventResult(
        detection=detection,
        violation=violation,
        notification=notification,
        alarm_command_queued=alarm_queued,
    )
