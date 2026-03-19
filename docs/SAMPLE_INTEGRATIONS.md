# Sample Integrations

This repo ships with a simulator so the bridge is runnable without any vendor accounts or hardware. The adapter model is intentionally small so real integrations can be added without refactoring the service layer.

## Included Development Adapter

### Simulator

File: `bridge/adapters/simulator.py`

Seeded devices:

- `dev-light-01` - smart light
- `dev-cam-01` - camera
- `dev-door-01` - door sensor
- `dev-pi-01` - Raspberry Pi node

It supports:

- low-risk actions for normal control paths
- risky actions that require approval
- health checks for the local dashboard

## Adapter Template

File: `bridge/adapters/template.py`

Use this when adding a real provider. The required methods are:

```python
def discover(self) -> list[DeviceRecord]: ...
def execute_action(self, device: DeviceRecord, request: ActionRequest) -> ActionReceipt: ...
def health_check(self, device: DeviceRecord) -> HealthRecord: ...
```

## Recommended Real Providers

### Home Assistant bridge

Good first production integration because it normalizes a large range of smart home devices behind one local control plane.

Suggested capability mapping:

- `power.toggle`
- `light.set_brightness`
- `thermostat.set_target`
- `camera.snapshot`
- `speaker.play_media`

### MQTT / local broker

Good fit for microcontrollers, Raspberry Pi nodes, and custom sensors.

Suggested actions:

- publish device commands to a control topic
- subscribe to heartbeat and state topics
- map health checks from retained state or heartbeat freshness

### Raspberry Pi SSH agent

Use for node-level commands such as:

- `node.restart_service`
- `node.read_metrics`
- `node.deploy_config`

Keep risky actions approval-gated.

### ONVIF / IP camera

Good fit for local network cameras.

Suggested capabilities:

- `camera.snapshot`
- `camera.pan_tilt`
- `camera.enable_stream`

Treat live stream enablement and PTZ control as medium or high risk based on deployment.

## Provider Addition Checklist

1. Create a provider file under `bridge/adapters/`.
2. Implement the adapter contract.
3. Register the adapter in `DeviceBridgeService`.
4. Add seeded test fixtures or a provider simulator if the real API is not available in CI.
5. Add API tests for discovery, action execution, and failure paths.
