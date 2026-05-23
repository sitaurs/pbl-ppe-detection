from app.vision.stabilizer import DetectionStabilizer, classify_apd


def login(client, username: str = "admin", password: str = "admin123") -> str:
    response = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_classify_apd():
    assert classify_apd(True, True) == ("complete", None, None)
    assert classify_apd(False, True) == ("no_helmet", "no_helmet", "medium")
    assert classify_apd(True, False) == ("no_vest", "no_vest", "medium")
    assert classify_apd(False, False) == ("missing_both", "missing_both", "high")


def test_detection_stabilizer_requires_consecutive_frames():
    stabilizer = DetectionStabilizer(violation_frames=3, safe_frames=2, cooldown_seconds=30)
    assert not stabilizer.update("no_helmet", now=1).confirmed_violation
    assert not stabilizer.update("no_helmet", now=2).confirmed_violation
    third = stabilizer.update("no_helmet", now=3)
    assert third.confirmed_violation
    assert third.alarm_allowed
    assert stabilizer.update("complete", now=4).state == "violation"
    assert stabilizer.update("complete", now=5).state == "safe"


def test_detection_event_creates_violation_notification_and_alarm_log(client):
    response = client.post(
        "/api/v1/events/detections",
        headers={"X-Worker-Key": "test-worker-key"},
        json={
            "sector_id": 1,
            "camera_id": 1,
            "person_count": 1,
            "helmet_detected": False,
            "vest_detected": True,
            "status_apd": "no_helmet",
            "confidence": 0.86,
            "snapshot_path": "snapshots/test.jpg",
            "confirmed_violation": True,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["violation"]["violation_type"] == "no_helmet"
    assert body["notification"]["delivery_status"] == "queued"
    assert body["alarm_command_queued"] is True


def test_violation_followup_can_be_updated_by_pic_but_not_auditor(client):
    response = client.post(
        "/api/v1/events/detections",
        headers={"X-Worker-Key": "test-worker-key"},
        json={
            "sector_id": 1,
            "camera_id": 1,
            "person_count": 1,
            "helmet_detected": False,
            "vest_detected": True,
            "status_apd": "no_helmet",
            "confidence": 0.86,
            "snapshot_path": "snapshots/test.jpg",
            "confirmed_violation": True,
        },
    )
    assert response.status_code == 200
    violation_id = response.json()["violation"]["id"]

    pic_token = login(client, "pic", "pic123")
    updated = client.patch(
        f"/api/v1/violations/{violation_id}/followup",
        headers={"Authorization": f"Bearer {pic_token}"},
        json={"status_followup": "acknowledged"},
    )
    assert updated.status_code == 200
    assert updated.json()["status_followup"] == "acknowledged"

    invalid = client.patch(
        f"/api/v1/violations/{violation_id}/followup",
        headers={"Authorization": f"Bearer {pic_token}"},
        json={"status_followup": "unknown"},
    )
    assert invalid.status_code == 400

    auditor_token = login(client, "auditor", "auditor123")
    auditor_update = client.patch(
        f"/api/v1/violations/{violation_id}/followup",
        headers={"Authorization": f"Bearer {auditor_token}"},
        json={"status_followup": "resolved"},
    )
    assert auditor_update.status_code == 403


def test_detection_event_without_confirmation_does_not_create_violation(client):
    response = client.post(
        "/api/v1/events/detections",
        headers={"X-Worker-Key": "test-worker-key"},
        json={
            "sector_id": 1,
            "camera_id": 1,
            "person_count": 1,
            "helmet_detected": False,
            "vest_detected": True,
            "status_apd": "no_helmet",
            "confidence": 0.86,
            "snapshot_path": "snapshots/test.jpg",
            "confirmed_violation": False,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["detection"]["status_apd"] == "no_helmet"
    assert body["violation"] is None
    assert body["notification"] is None
    assert body["alarm_command_queued"] is False


def test_detection_event_requires_worker_key_or_bearer_token(client):
    response = client.post(
        "/api/v1/events/detections",
        json={
            "sector_id": 1,
            "camera_id": 1,
            "person_count": 1,
            "helmet_detected": False,
            "vest_detected": True,
            "status_apd": "no_helmet",
        },
    )
    assert response.status_code == 401


def test_camera_response_does_not_expose_rtsp(client):
    token = login(client)
    response = client.get("/api/v1/cameras", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert "rtsp_url" not in response.json()[0]
    assert response.json()[0]["stream_endpoint"].startswith("/api/v1/streams/")


def test_stream_endpoint_returns_503_when_no_frame_available(client):
    token = login(client)
    response = client.get("/api/v1/streams/cameras/1/mjpeg", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 503


def test_stream_endpoint_returns_503_when_frame_is_stale(client, monkeypatch):
    from app.api import streams

    token = login(client)
    streams.frame_store.publish(1, b"jpeg")
    frame = streams.frame_store.get(1)
    frame.published_at = 0

    response = client.get("/api/v1/streams/cameras/1/mjpeg", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 503
    assert response.json()["detail"] == "Latest frame is stale"


def test_alarm_heartbeat_flow_and_stale_sweep(client):
    response = client.post(
        "/api/v1/alarm-devices/heartbeat",
        json={
            "device_uid": "esp32-prototype-001",
            "credential": "esp32-prototype-token",
            "status": "online",
        },
    )
    assert response.status_code == 200
    assert response.json()["accepted"] is True

    admin_token = login(client)
    devices = client.get("/api/v1/alarm-devices", headers={"Authorization": f"Bearer {admin_token}"})
    assert devices.status_code == 200
    assert devices.json()[0]["status"] == "online"
    assert devices.json()[0]["last_seen"] is not None

    sweep = client.post("/api/v1/alarm-devices/sweep-stale", headers={"Authorization": f"Bearer {admin_token}"})
    assert sweep.status_code == 200
    assert sweep.json()["updated"] == 0


def test_alarm_heartbeat_invalid_credential_creates_security_log(client):
    response = client.post(
        "/api/v1/alarm-devices/heartbeat",
        json={
            "device_uid": "esp32-prototype-001",
            "credential": "wrong-secret",
            "status": "online",
        },
    )
    assert response.status_code == 401

    admin_token = login(client)
    logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {admin_token}"})
    assert logs.status_code == 200
    assert any(item["event_type"] == "device_auth_failure" for item in logs.json())
