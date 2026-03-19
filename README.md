# null-device-bridge

`null-device-bridge` is the local-first hardware bridge for the Parad0x ecosystem. It exposes a typed API, adapter-based device providers, manual approval gates for risky actions, a lightweight local dashboard, and a simulator so the bridge can be tested without real hardware.

## Scope

This repo handles external device integration only:

- smart lights
- plugs
- thermostats
- cameras
- door sensors
- speakers
- microcontrollers
- Raspberry Pi nodes
- local network devices

It does not handle desktop process control, agent orchestration, payment routing, or memory storage.

## Features

- Device registry with capability mapping
- Adapter-based discovery and command execution
- Manual approval queue for risky hardware actions
- Offline-first local bridge mode
- Rules catalog for automation hooks
- Device health monitoring
- Audit log for all device actions
- Local browser UI for testing and demos
- Fake device simulator for development

## Repo Layout

```text
null-device-bridge/
├── bridge/
│   ├── adapters/
│   │   ├── base.py
│   │   ├── simulator.py
│   │   └── template.py
│   ├── api/
│   │   └── app.py
│   ├── web/static/
│   │   ├── app.js
│   │   ├── index.html
│   │   └── styles.css
│   ├── models.py
│   ├── registry.py
│   └── service.py
├── docs/
│   ├── ARCHITECTURE.md
│   └── SAMPLE_INTEGRATIONS.md
├── tests/
└── pyproject.toml
```

## Local Demo

### 1. Create a virtual environment

```powershell
cd null-device-bridge
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .[dev]
```

### 2. Run the API and local UI

```powershell
uvicorn bridge.api.app:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

### 3. Walk the demo flow

1. Click `Run discovery` to refresh the seeded simulator devices.
2. Inspect a device card to review its capabilities and metadata.
3. Run a low-risk command such as `light.set_brightness` on `Studio Light Bar`.
4. Trigger a high-risk command such as `camera.enable_stream` and approve it from the approval queue.
5. Review the audit log and health panels.

## API Summary

- `GET /api/devices` - list registered devices
- `POST /api/discovery` - run provider discovery
- `GET /api/health` - collect current health signals
- `GET /api/rules` - list seeded automation rules
- `GET /api/approvals` - list pending approvals
- `POST /api/devices/{device_id}/actions` - execute or queue a device action
- `POST /api/approvals/{approval_id}/approve` - approve and execute a risky action
- `GET /api/audit` - list device audit events

## Security Model

- Local-first bridge mode keeps execution on the operator machine or nearby node.
- Risky actions can require explicit human approval before execution.
- All commands emit audit events with actor, target device, summary, and metadata.
- Provider adapters are isolated behind a narrow interface: discover, execute, health check.

## Tests

Run:

```powershell
pytest
```

Coverage is focused on:

- registration and discovery
- immediate execution for low-risk actions
- approval-gated execution for risky actions
- failure handling for missing devices, capabilities, and approvals

## Next Extensions

- Add provider-specific adapters for MQTT, Home Assistant, Hue, Sonos, and vendor SDKs.
- Persist the registry, approvals, rules, and audit log in a local database.
- Add signed operator identities and richer policy controls per device capability.

## Docs

- [Architecture](./docs/ARCHITECTURE.md)
- [Sample integrations](./docs/SAMPLE_INTEGRATIONS.md)
