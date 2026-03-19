from __future__ import annotations


def test_missing_device_returns_not_found(client):
    response = client.post(
        "/api/devices/dev-missing/actions",
        json={"capability_key": "power.toggle", "payload": {}, "requested_by": "Test Operator"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "device or capability not found"


def test_missing_capability_returns_not_found(client):
    response = client.post(
        "/api/devices/dev-light-01/actions",
        json={"capability_key": "camera.enable_stream", "payload": {}, "requested_by": "Test Operator"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "device or capability not found"


def test_missing_approval_returns_not_found(client):
    response = client.post("/api/approvals/approval-missing/approve", json={"enabled": True})

    assert response.status_code == 404
    assert response.json()["detail"] == "approval not found"
