from __future__ import annotations

from bridge.models import (
    ActionReceipt,
    ActionRequest,
    Capability,
    DeviceCategory,
    DeviceRecord,
    HealthRecord,
    HealthStatus,
    RiskLevel,
    utc_now,
)


class SimulatorAdapter:
    provider_name = "simulator"

    def __init__(self) -> None:
        self._devices = [
            DeviceRecord(
                device_id="dev-light-01",
                name="Studio Light Bar",
                category=DeviceCategory.smart_light,
                provider=self.provider_name,
                location="Studio",
                capabilities=[
                    Capability(key="power.toggle", label="Toggle power"),
                    Capability(key="light.set_brightness", label="Set brightness"),
                ],
                ip_address="192.168.1.44",
                metadata={"brightness": 72},
                last_seen_at=utc_now(),
            ),
            DeviceRecord(
                device_id="dev-cam-01",
                name="Entry Camera",
                category=DeviceCategory.camera,
                provider=self.provider_name,
                location="Front Door",
                capabilities=[
                    Capability(key="camera.snapshot", label="Capture snapshot", risk_level=RiskLevel.medium),
                    Capability(key="camera.enable_stream", label="Enable stream", risk_level=RiskLevel.high, requires_approval=True),
                ],
                ip_address="192.168.1.58",
                metadata={"stream_enabled": False},
                last_seen_at=utc_now(),
            ),
            DeviceRecord(
                device_id="dev-door-01",
                name="Lab Door Sensor",
                category=DeviceCategory.door_sensor,
                provider=self.provider_name,
                location="Lab",
                capabilities=[
                    Capability(key="sensor.read_state", label="Read state"),
                ],
                metadata={"state": "closed"},
                last_seen_at=utc_now(),
            ),
            DeviceRecord(
                device_id="dev-pi-01",
                name="Pi Node Alpha",
                category=DeviceCategory.raspberry_pi,
                provider=self.provider_name,
                location="Rack A",
                capabilities=[
                    Capability(key="node.restart_service", label="Restart service", risk_level=RiskLevel.high, requires_approval=True),
                    Capability(key="node.read_metrics", label="Read metrics"),
                ],
                ip_address="192.168.1.91",
                metadata={"service": "bridge-worker", "cpu": "18%"},
                last_seen_at=utc_now(),
            ),
        ]

    def discover(self) -> list[DeviceRecord]:
        return [device.model_copy(deep=True) for device in self._devices]

    def execute_action(self, device: DeviceRecord, request: ActionRequest) -> ActionReceipt:
        summary = f"Executed {request.capability_key} on {device.name}"
        if request.capability_key == "camera.enable_stream":
            device.metadata["stream_enabled"] = bool(request.payload.get("enabled", True))
            summary = f"Camera stream enabled={device.metadata['stream_enabled']}"
        elif request.capability_key == "light.set_brightness":
            brightness = int(request.payload.get("brightness", 50))
            device.metadata["brightness"] = brightness
            summary = f"Brightness set to {brightness}%"
        elif request.capability_key == "node.restart_service":
            summary = f"Restart request accepted for {device.metadata.get('service', 'service')}"
        elif request.capability_key == "sensor.read_state":
            summary = f"Door sensor state is {device.metadata.get('state', 'unknown')}"
        return ActionReceipt(
            action_id=f"act-{device.device_id}-{request.capability_key.replace('.', '-')}",
            device_id=device.device_id,
            capability_key=request.capability_key,
            provider=self.provider_name,
            status="completed",
            result_summary=summary,
            requested_by=request.requested_by,
            happened_at=utc_now(),
        )

    def health_check(self, device: DeviceRecord) -> HealthRecord:
        note = "Device healthy and reachable on local bridge."
        if device.category == DeviceCategory.camera:
            note = "Camera bridge responsive with recent frame health."
        return HealthRecord(
            device_id=device.device_id,
            health_status=HealthStatus.healthy if device.online else HealthStatus.offline,
            battery="N/A" if device.category in {DeviceCategory.camera, DeviceCategory.raspberry_pi} else "93%",
            signal_strength="-51 dBm" if device.ip_address else None,
            note=note,
            checked_at=utc_now(),
        )
