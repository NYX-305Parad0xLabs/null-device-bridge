from __future__ import annotations

from bridge.models import ActionReceipt, ActionRequest, DeviceRecord, HealthRecord, HealthStatus, utc_now


class TemplateAdapter:
    provider_name = "template-provider"

    def discover(self) -> list[DeviceRecord]:
        return []

    def execute_action(self, device: DeviceRecord, request: ActionRequest) -> ActionReceipt:
        raise NotImplementedError("Provider adapters must implement execute_action().")

    def health_check(self, device: DeviceRecord) -> HealthRecord:
        return HealthRecord(
            device_id=device.device_id,
            health_status=HealthStatus.degraded,
            note="Template adapter does not perform live checks.",
            checked_at=utc_now(),
        )
