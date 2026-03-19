from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class DeviceCategory(str, Enum):
    smart_light = "smart_light"
    smart_plug = "smart_plug"
    thermostat = "thermostat"
    camera = "camera"
    door_sensor = "door_sensor"
    speaker = "speaker"
    microcontroller = "microcontroller"
    raspberry_pi = "raspberry_pi"
    network_device = "network_device"


class HealthStatus(str, Enum):
    healthy = "healthy"
    watch = "watch"
    offline = "offline"
    degraded = "degraded"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Capability(BaseModel):
    key: str
    label: str
    risk_level: RiskLevel = RiskLevel.low
    requires_approval: bool = False


class DeviceRecord(BaseModel):
    device_id: str
    name: str
    category: DeviceCategory
    provider: str
    location: str
    bridge_mode: str = "local-first"
    online: bool = True
    health_status: HealthStatus = HealthStatus.healthy
    capabilities: list[Capability]
    ip_address: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    last_seen_at: datetime


class DiscoveryResult(BaseModel):
    provider: str
    discovered_at: datetime
    devices: list[DeviceRecord]


class ActionRequest(BaseModel):
    capability_key: str
    payload: dict[str, Any] = Field(default_factory=dict)
    requested_by: str = "Local Operator"


class ApprovalRequest(BaseModel):
    approval_id: str
    device_id: str
    capability_key: str
    requested_by: str
    reason: str
    created_at: datetime
    approved: bool = False


class ActionReceipt(BaseModel):
    action_id: str
    device_id: str
    capability_key: str
    provider: str
    status: str
    result_summary: str
    requested_by: str
    happened_at: datetime


class RuleRecord(BaseModel):
    rule_id: str
    name: str
    trigger: str
    condition: str
    action_device_id: str
    action_capability_key: str
    enabled: bool = True


class HealthRecord(BaseModel):
    device_id: str
    health_status: HealthStatus
    battery: str | None = None
    signal_strength: str | None = None
    note: str
    checked_at: datetime


class AuditLogRecord(BaseModel):
    event_id: str
    event_type: str
    device_id: str
    summary: str
    actor: str
    created_at: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
