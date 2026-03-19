from __future__ import annotations


def test_discovery_registers_seeded_devices(client):
    response = client.post("/api/discovery")

    assert response.status_code == 200
    payload = response.json()
    device_ids = {item["device_id"] for item in payload["items"]}

    assert len(payload["items"]) >= 4
    assert {"dev-light-01", "dev-cam-01", "dev-door-01", "dev-pi-01"} <= device_ids


def test_health_endpoint_reports_each_device(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.json()

    assert len(payload["items"]) >= 4
    assert all(item["health_status"] == "healthy" for item in payload["items"])
