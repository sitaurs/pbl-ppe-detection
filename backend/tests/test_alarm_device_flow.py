from datetime import datetime, timedelta, timezone

from app.db.session import get_sessionmaker
import pytest

from app.models import AlarmDevice, SecurityLog
from app.services.alarm_bridge import AlarmBridgeError, process_mqtt_alarm_status, process_mqtt_heartbeat


def login(client, username: str, password: str) -> str:
    response = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_alarm_heartbeat_invalid_credentials_creates_security_log(client):
    response = client.post(
        "/api/v1/alarm-devices/heartbeat",
        json={"device_uid": "esp32-prototype-001", "credential": "wrong-secret", "status": "online"},
    )
    assert response.status_code == 401

    token = login(client, "admin", "admin123")
    logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {token}"})
    assert logs.status_code == 200
    assert any(item["event_type"] == "device_auth_failure" for item in logs.json())


def test_sweep_stale_alarm_devices_marks_device_offline_and_logs(client):
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        device = db.query(AlarmDevice).filter(AlarmDevice.device_uid == "esp32-prototype-001").one()
        device.status = "online"
        device.last_seen = datetime.now(timezone.utc) - timedelta(seconds=300)
        db.commit()

    token = login(client, "admin", "admin123")
    response = client.post("/api/v1/alarm-devices/sweep-stale", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["updated"] == 1

    with sessionmaker() as db:
        device = db.query(AlarmDevice).filter(AlarmDevice.device_uid == "esp32-prototype-001").one()
        assert device.status == "offline"
        logs = db.query(SecurityLog).filter(SecurityLog.event_type == "heartbeat_timeout").all()
        assert logs


def test_mqtt_heartbeat_updates_alarm_device_status(client):
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        device = process_mqtt_heartbeat(
            db,
            {
                "device_uid": "esp32-prototype-001",
                "credential": "esp32-prototype-token",
                "status": "online",
            },
        )
        db.commit()
        assert device.status == "online"
        assert device.last_seen is not None


def test_mqtt_heartbeat_rejects_invalid_credential(client):
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        with pytest.raises(AlarmBridgeError):
            process_mqtt_heartbeat(
                db,
                {
                    "device_uid": "esp32-prototype-001",
                    "credential": "wrong",
                    "status": "online",
                },
            )
        db.commit()
        logs = db.query(SecurityLog).filter(SecurityLog.event_type == "device_auth_failure").all()
        assert logs


def test_mqtt_alarm_status_updates_device_by_topic(client):
    sessionmaker = get_sessionmaker()
    with sessionmaker() as db:
        device = db.query(AlarmDevice).filter(AlarmDevice.device_uid == "esp32-prototype-001").one()
        updated = process_mqtt_alarm_status(
            db,
            topic=device.mqtt_topic_status,
            payload={"status": "alarm_on"},
        )
        db.commit()
        assert updated.status == "alarm_on"
        logs = db.query(SecurityLog).filter(SecurityLog.event_type == "alarm_status_update").all()
        assert logs
