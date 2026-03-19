from __future__ import annotations

from collections import deque
from typing import Any

from bridge.adapters.simulator import SimulatorAdapter
from bridge.models import ApprovalRequest, AuditLogRecord, DeviceRecord, HealthRecord, RuleRecord, utc_now
from bridge.registry import DeviceRegistry
from bridge.models import ActionReceipt, ActionRequest


class BridgeLookupError(KeyError):
    pass


class DeviceBridgeService:
    def __init__(self) -> None:
        self.registry = DeviceRegistry()
        self._adapter_simulator = SimulatorAdapter()
        self.registry.register_adapter(self._adapter_simulator)
        self._rules: list[RuleRecord] = [
            RuleRecord(
                rule_id="rule-001",
                name="Night mode lights",
                trigger="22:00 local time",
                condition="office occupied",
                action_device_id="dev-light-01",
                action_capability_key="light.set_brightness",
            )
        ]
        self.reset_runtime_state()

    def reset_runtime_state(self) -> None:
        self._approvals: dict[str, ApprovalRequest] = {}
        self._audit: deque[AuditLogRecord] = deque(maxlen=200)
        self.discover_all()

    def discover_all(self) -> list[DeviceRecord]:
        devices: list[DeviceRecord] = []
        for adapter in self.registry.adapters().values():
            devices.extend(adapter.discover())
        self.registry.upsert_devices(devices)
        for device in devices:
            self._log("device_discovered", device.device_id, f"Discovered {device.name}", "bridge")
        return self.registry.list_devices()

    def devices(self) -> list[DeviceRecord]:
        return self.registry.list_devices()

    def health(self) -> list[HealthRecord]:
        records: list[HealthRecord] = []
        for device in self.registry.list_devices():
            adapter = self.registry.adapters()[device.provider]
            records.append(adapter.health_check(device))
        return records

    def rules(self) -> list[RuleRecord]:
        return list(self._rules)

    def approvals(self) -> list[ApprovalRequest]:
        return list(self._approvals.values())

    def audit_log(self) -> list[AuditLogRecord]:
        return list(reversed(self._audit))

    def execute(self, device_id: str, request: ActionRequest, *, approved: bool = False) -> ActionReceipt | ApprovalRequest:
        try:
            device = self.registry.get_device(device_id)
        except KeyError as exc:
            raise BridgeLookupError(f"Unknown device: {device_id}") from exc
        capability = next((cap for cap in device.capabilities if cap.key == request.capability_key), None)
        if capability is None:
            raise BridgeLookupError(f"Unknown capability for {device_id}: {request.capability_key}")
        if capability.requires_approval and not approved:
            approval = ApprovalRequest(
                approval_id=f"approval-{device_id}-{request.capability_key.replace('.', '-')}",
                device_id=device_id,
                capability_key=request.capability_key,
                requested_by=request.requested_by,
                reason=f"{capability.label} is marked as a risky hardware action.",
                created_at=utc_now(),
            )
            self._approvals[approval.approval_id] = approval
            self._log("approval_required", device_id, approval.reason, request.requested_by, {"capability_key": request.capability_key})
            return approval
        adapter = self.registry.adapters()[device.provider]
        receipt = adapter.execute_action(device, request)
        self._log("action_executed", device_id, receipt.result_summary, request.requested_by, {"capability_key": request.capability_key})
        return receipt

    def approve_and_execute(self, approval_id: str, payload: dict[str, Any] | None = None) -> ActionReceipt:
        try:
            approval = self._approvals.pop(approval_id)
        except KeyError as exc:
            raise BridgeLookupError(f"Unknown approval: {approval_id}") from exc
        request = ActionRequest(capability_key=approval.capability_key, payload=payload or {}, requested_by=approval.requested_by)
        result = self.execute(approval.device_id, request, approved=True)
        assert isinstance(result, ActionReceipt)
        return result

    def _log(self, event_type: str, device_id: str, summary: str, actor: str, metadata: dict[str, Any] | None = None) -> None:
        self._audit.append(
            AuditLogRecord(
                event_id=f"log-{len(self._audit) + 1:04d}",
                event_type=event_type,
                device_id=device_id,
                summary=summary,
                actor=actor,
                created_at=utc_now(),
                metadata=metadata or {},
            )
        )


service = DeviceBridgeService()
