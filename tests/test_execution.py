from __future__ import annotations


def test_low_risk_action_executes_immediately(client):
    response = client.post(
        "/api/devices/dev-light-01/actions",
        json={
            "capability_key": "light.set_brightness",
            "payload": {"brightness": 41},
            "requested_by": "Test Operator",
        },
    )

    assert response.status_code == 200
    payload = response.json()

    assert payload["status"] == "completed"
    assert payload["receipt"]["device_id"] == "dev-light-01"
    assert payload["receipt"]["result_summary"] == "Brightness set to 41%"


def test_risky_action_requires_approval_then_executes(client):
    approval_response = client.post(
        "/api/devices/dev-cam-01/actions",
        json={
            "capability_key": "camera.enable_stream",
            "payload": {"enabled": True},
            "requested_by": "Security Lead",
        },
    )

    assert approval_response.status_code == 200
    approval_payload = approval_response.json()
    approval_id = approval_payload["approval"]["approval_id"]

    assert approval_payload["status"] == "approval_required"
    assert approval_payload["approval"]["device_id"] == "dev-cam-01"

    execute_response = client.post(
        f"/api/approvals/{approval_id}/approve",
        json={"enabled": True},
    )

    assert execute_response.status_code == 200
    execute_payload = execute_response.json()

    assert execute_payload["status"] == "completed"
    assert execute_payload["receipt"]["capability_key"] == "camera.enable_stream"
    assert execute_payload["receipt"]["result_summary"] == "Camera stream enabled=True"
