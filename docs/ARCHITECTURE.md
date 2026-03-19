# Architecture

## System Diagram

```mermaid
flowchart LR
    Operator["Operator UI<br/>Local browser dashboard"] --> API["FastAPI bridge API"]
    API --> Service["DeviceBridgeService"]
    Service --> Registry["DeviceRegistry"]
    Service --> Rules["Rules catalog"]
    Service --> Approvals["Approval queue"]
    Service --> Audit["Audit log"]
    Service --> Adapters["Adapter layer"]
    Adapters --> Sim["Simulator adapter"]
    Adapters --> Ext["Real provider adapters"]
    Ext --> Devices["Lights / Cameras / Sensors / Pi nodes / LAN devices"]
```

## Runtime Model

1. The UI or an external Parad0x service sends a request to the bridge API.
2. `DeviceBridgeService` resolves the target device and capability through the registry.
3. If a capability is marked risky, the service creates an approval request instead of executing it.
4. After approval, the provider adapter executes the action against the physical device.
5. The service records the outcome in the audit log and updates the UI through polling endpoints.

## Main Components

### `bridge/models.py`

Typed contracts for devices, capabilities, health checks, approvals, action receipts, rules, and audit events.

### `bridge/registry.py`

In-memory registry for adapters and discovered devices. This keeps the provider API narrow and easy to replace with persistent storage later.

### `bridge/service.py`

Bridge coordinator for:

- discovery
- capability lookup
- approval enforcement
- command execution
- health checks
- audit events
- rules exposure

### `bridge/adapters/`

- `simulator.py` is the working fake provider used by the demo and tests.
- `template.py` is the minimal shape for new providers.
- `base.py` defines the provider contract expected by the registry and service.

### `bridge/api/app.py`

FastAPI app exposing the bridge API and serving the local dashboard.

### `bridge/web/static/`

Small local UI for operators to inspect devices, trigger actions, approve risky commands, and review health and audit activity.

## Design Decisions

### Local-first

The bridge assumes hardware control should remain local whenever possible. That reduces latency, keeps devices reachable during WAN outages, and limits unnecessary remote dependencies.

### Narrow adapter interface

Each provider only needs to support:

- `discover()`
- `execute_action()`
- `health_check()`

That keeps new integrations simple and prevents the bridge from acquiring vendor-specific branching everywhere.

### Explicit capability mapping

Every device publishes a list of supported capabilities. The service executes only declared capabilities, which makes the action surface auditable and testable.

### Approval before risky actions

Capabilities such as `camera.enable_stream` or `node.restart_service` are tagged for manual approval. This is the minimum viable guardrail for hardware actions that have privacy or uptime impact.

## Suggested Production Upgrades

- Replace in-memory state with SQLite or Postgres
- Add signed operator identities and role-based approvals
- Add websocket or SSE streams for live updates
- Add provider-specific retries, timeouts, and circuit breakers
- Store immutable audit receipts with external verification
