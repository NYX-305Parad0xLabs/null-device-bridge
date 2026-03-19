from __future__ import annotations

from bridge.adapters.base import DeviceAdapter
from bridge.models import DeviceRecord


class DeviceRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, DeviceAdapter] = {}
        self._devices: dict[str, DeviceRecord] = {}

    def register_adapter(self, adapter: DeviceAdapter) -> None:
        self._adapters[adapter.provider_name] = adapter

    def adapters(self) -> dict[str, DeviceAdapter]:
        return dict(self._adapters)

    def upsert_devices(self, devices: list[DeviceRecord]) -> None:
        for device in devices:
            self._devices[device.device_id] = device

    def list_devices(self) -> list[DeviceRecord]:
        return list(self._devices.values())

    def get_device(self, device_id: str) -> DeviceRecord:
        return self._devices[device_id]
