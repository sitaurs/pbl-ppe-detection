from __future__ import annotations

import json
import signal
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.core.security import verify_secret
from app.models import AlarmDevice, SecurityLog


class AlarmBridgeError(RuntimeError):
    pass


def _log_device_event(
    db: Session,
    *,
    device_uid: str,
    event_type: str,
    description: str,
    status_value: str,
) -> None:
    db.add(
        SecurityLog(
            actor_type="device",
            actor_id=device_uid,
            event_type=event_type,
            description=description,
            status=status_value,
        )
    )


def _payload_from_bytes(payload: bytes) -> dict[str, Any]:
    try:
        value = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AlarmBridgeError("Invalid MQTT JSON payload") from exc
    if not isinstance(value, dict):
        raise AlarmBridgeError("MQTT payload must be a JSON object")
    return value


def process_mqtt_heartbeat(db: Session, payload: dict[str, Any]) -> AlarmDevice:
    device_uid = str(payload.get("device_uid") or "").strip()
    credential = str(payload.get("credential") or "")
    status_value = str(payload.get("status") or "online")
    if not device_uid:
        raise AlarmBridgeError("Heartbeat payload missing device_uid")

    device = db.scalar(select(AlarmDevice).where(AlarmDevice.device_uid == device_uid))
    if not device:
        _log_device_event(
            db,
            device_uid=device_uid,
            event_type="device_auth_failure",
            description="MQTT heartbeat rejected for unknown device UID",
            status_value="failed",
        )
        raise AlarmBridgeError("Invalid device credentials")

    if not device.credential_hash or not verify_secret(credential, device.credential_hash):
        _log_device_event(
            db,
            device_uid=device.device_uid,
            event_type="device_auth_failure",
            description="MQTT heartbeat rejected because credential verification failed",
            status_value="failed",
        )
        raise AlarmBridgeError("Invalid device credentials")

    device.status = status_value
    device.last_seen = datetime.now(timezone.utc)
    return device


def process_mqtt_alarm_status(db: Session, *, topic: str, payload: dict[str, Any]) -> AlarmDevice:
    device_uid = str(payload.get("device_uid") or "").strip()
    status_value = str(payload.get("status") or "online")
    stmt = select(AlarmDevice).where(AlarmDevice.device_uid == device_uid) if device_uid else select(AlarmDevice).where(AlarmDevice.mqtt_topic_status == topic)
    device = db.scalar(stmt)
    if not device:
        actor_id = device_uid or topic
        _log_device_event(
            db,
            device_uid=actor_id,
            event_type="alarm_status_unknown_device",
            description="MQTT alarm status ignored because device could not be matched",
            status_value="failed",
        )
        raise AlarmBridgeError("Alarm status device not found")

    previous_status = device.status
    device.status = status_value
    device.last_seen = datetime.now(timezone.utc)
    if previous_status != status_value:
        _log_device_event(
            db,
            device_uid=device.device_uid,
            event_type="alarm_status_update",
            description=f"MQTT alarm status changed from {previous_status} to {status_value}",
            status_value="success",
        )
    return device


class MqttAlarmBridge:
    def __init__(self, sessionmaker_factory: sessionmaker[Session], *, settings: Settings | None = None) -> None:
        self._sessionmaker = sessionmaker_factory
        self._settings = settings or get_settings()
        self._should_stop = False

    def request_stop(self, signum=None, frame=None) -> None:
        self._should_stop = True

    def _handle_payload(self, *, topic: str, payload: bytes) -> None:
        data = _payload_from_bytes(payload)
        with self._sessionmaker() as db:
            if topic.startswith("pbl/devices/") and topic.endswith("/heartbeat"):
                process_mqtt_heartbeat(db, data)
            elif topic.startswith("pbl/sectors/") and topic.endswith("/alarm/status"):
                process_mqtt_alarm_status(db, topic=topic, payload=data)
            else:
                raise AlarmBridgeError(f"Unhandled MQTT topic: {topic}")
            db.commit()

    def serve_forever(self) -> None:
        try:
            import paho.mqtt.client as mqtt
        except ImportError as exc:
            raise RuntimeError("paho-mqtt is required for MQTT alarm bridge") from exc

        signal.signal(signal.SIGTERM, self.request_stop)
        signal.signal(signal.SIGINT, self.request_stop)

        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if self._settings.mqtt_username:
            client.username_pw_set(self._settings.mqtt_username, self._settings.mqtt_password or None)
        if self._settings.mqtt_tls:
            client.tls_set()

        def on_connect(client, userdata, flags, reason_code, properties=None):
            if reason_code == 0:
                client.subscribe("pbl/devices/+/heartbeat", qos=1)
                client.subscribe("pbl/sectors/+/alarm/status", qos=1)

        def on_message(client, userdata, message):
            try:
                self._handle_payload(topic=message.topic, payload=message.payload)
            except AlarmBridgeError:
                # Bad device payloads are logged by processors when possible; keep bridge alive.
                return

        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(self._settings.mqtt_host, self._settings.mqtt_port, keepalive=30)
        client.loop_start()
        try:
            while not self._should_stop:
                signal.pause()
        finally:
            client.loop_stop()
            client.disconnect()
