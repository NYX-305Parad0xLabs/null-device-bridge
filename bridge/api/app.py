from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from bridge.models import ActionRequest
from bridge.service import BridgeLookupError, service

BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "web" / "static"

app = FastAPI(title="null-device-bridge", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/devices")
def list_devices():
    return {"items": service.devices()}


@app.post("/api/discovery")
def discover_devices():
    return {"items": service.discover_all()}


@app.get("/api/health")
def list_health():
    return {"items": service.health()}


@app.get("/api/rules")
def list_rules():
    return {"items": service.rules()}


@app.get("/api/approvals")
def list_approvals():
    return {"items": service.approvals()}


@app.post("/api/devices/{device_id}/actions")
def execute_action(device_id: str, request: ActionRequest):
    try:
        result = service.execute(device_id, request)
    except BridgeLookupError as exc:
        raise HTTPException(status_code=404, detail="device or capability not found") from exc
    if hasattr(result, "approval_id"):
        return {"status": "approval_required", "approval": result}
    return {"status": "completed", "receipt": result}


@app.post("/api/approvals/{approval_id}/approve")
def approve_action(approval_id: str, payload: dict | None = None):
    try:
        receipt = service.approve_and_execute(approval_id, payload=payload)
    except BridgeLookupError as exc:
        raise HTTPException(status_code=404, detail="approval not found") from exc
    return {"status": "completed", "receipt": receipt}


@app.get("/api/audit")
def list_audit():
    return {"items": service.audit_log()}
