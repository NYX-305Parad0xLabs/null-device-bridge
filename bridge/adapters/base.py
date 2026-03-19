from __future__ import annotations

from typing import Protocol

from bridge.models import ActionReceipt, ActionRequest, DeviceRecord, HealthRecord


class DeviceAdapter(Protocol):
    provider_name: str

    def discover(self) -> list[DeviceRecord]:
        ...

    def execute_action(self, device: DeviceRecord, request: ActionRequest) -> ActionReceipt:
        ...

    def health_check(self, device: DeviceRecord) -> HealthRecord:
        ...
