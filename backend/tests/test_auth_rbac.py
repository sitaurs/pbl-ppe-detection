def login(client, username: str, password: str) -> str:
    response = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_login_and_me(client):
    token = login(client, "admin", "admin123")
    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["role"] == "superuser"


def test_invalid_login_creates_security_log(client):
    response = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
    assert response.status_code == 401
    token = login(client, "admin", "admin123")
    logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {token}"})
    assert logs.status_code == 200
    assert any(item["event_type"] == "login_failure" for item in logs.json())


def test_auditor_cannot_create_sector(client):
    token = login(client, "auditor", "auditor123")
    response = client.post(
        "/api/v1/sectors",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Forbidden Sector"},
    )
    assert response.status_code == 403


def test_pic_sees_assigned_sector_only(client):
    token = login(client, "pic", "pic123")
    response = client.get("/api/v1/sectors", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert [sector["name"] for sector in response.json()] == ["Sektor Prototype"]


def test_role_matrix_access_rules(client):
    admin_token = login(client, "admin", "admin123")
    developer_token = login(client, "developer", "developer123")
    pic_token = login(client, "pic", "pic123")
    auditor_token = login(client, "auditor", "auditor123")

    admin_users = client.get("/api/v1/users", headers={"Authorization": f"Bearer {admin_token}"})
    developer_users = client.get("/api/v1/users", headers={"Authorization": f"Bearer {developer_token}"})
    pic_users = client.get("/api/v1/users", headers={"Authorization": f"Bearer {pic_token}"})
    auditor_users = client.get("/api/v1/users", headers={"Authorization": f"Bearer {auditor_token}"})

    assert admin_users.status_code == 200
    assert developer_users.status_code == 200
    assert pic_users.status_code == 403
    assert auditor_users.status_code == 403

    admin_logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {admin_token}"})
    developer_logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {developer_token}"})
    pic_logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {pic_token}"})
    auditor_logs = client.get("/api/v1/security-logs", headers={"Authorization": f"Bearer {auditor_token}"})

    assert admin_logs.status_code == 200
    assert developer_logs.status_code == 200
    assert pic_logs.status_code == 403
    assert auditor_logs.status_code == 403

    admin_settings = client.get("/api/v1/settings", headers={"Authorization": f"Bearer {admin_token}"})
    developer_settings = client.get("/api/v1/settings", headers={"Authorization": f"Bearer {developer_token}"})
    pic_settings = client.get("/api/v1/settings", headers={"Authorization": f"Bearer {pic_token}"})
    auditor_settings = client.get("/api/v1/settings", headers={"Authorization": f"Bearer {auditor_token}"})

    assert admin_settings.status_code == 200
    assert developer_settings.status_code == 200
    assert pic_settings.status_code == 403
    assert auditor_settings.status_code == 403


def test_admin_can_manage_user_lifecycle_and_sector_assignment(client):
    admin_token = login(client, "admin", "admin123")

    created = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "PIC Baru",
            "username": "pic-baru",
            "password": "picbaru123",
            "role": "pic",
            "sector_ids": [1],
        },
    )
    assert created.status_code == 201
    created_body = created.json()
    assert created_body["username"] == "pic-baru"
    assert created_body["sector_scope"] == "Sektor Prototype"

    new_token = login(client, "pic-baru", "picbaru123")
    sectors = client.get("/api/v1/sectors", headers={"Authorization": f"Bearer {new_token}"})
    assert sectors.status_code == 200
    assert [sector["name"] for sector in sectors.json()] == ["Sektor Prototype"]

    updated = client.patch(
        f"/api/v1/users/{created_body['id']}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "PIC Shift Baru", "password": "updated123"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "PIC Shift Baru"
    assert login(client, "pic-baru", "updated123")

    deactivated = client.post(
        f"/api/v1/users/{created_body['id']}/deactivate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["status"] == "inactive"

    login_after_deactivate = client.post(
        "/api/v1/auth/login",
        json={"username": "pic-baru", "password": "updated123"},
    )
    assert login_after_deactivate.status_code == 401


def test_non_admin_cannot_manage_users(client):
    pic_token = login(client, "pic", "pic123")
    response = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {pic_token}"},
        json={
            "name": "Forbidden",
            "username": "forbidden",
            "password": "forbidden123",
            "role": "pic",
            "sector_ids": [1],
        },
    )
    assert response.status_code == 403
