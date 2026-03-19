const state = {
  devices: [],
  selectedDeviceId: null,
};

async function fetchJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

function renderRules(items) {
  document.getElementById("rulesList").innerHTML = items.map((item) => `
    <article class="stack-item">
      <h3>${item.name}</h3>
      <p>${item.trigger}</p>
      <small>${item.condition} -> ${item.action_capability_key}</small>
    </article>
  `).join("");
}

function renderApprovals(items) {
  document.getElementById("approvalList").innerHTML = items.length ? items.map((item) => `
    <article class="stack-item">
      <h3>${item.capability_key}</h3>
      <p>${item.reason}</p>
      <button data-approval="${item.approval_id}">Approve now</button>
    </article>
  `).join("") : "<p>No pending approvals.</p>";
  document.querySelectorAll("[data-approval]").forEach((button) => {
    button.addEventListener("click", async () => {
      await fetchJson(`/api/approvals/${button.dataset.approval}/approve`, { method: "POST", body: JSON.stringify({ enabled: true }) });
      await hydrate();
    });
  });
}

function renderDevices(items) {
  document.getElementById("deviceCount").textContent = `${items.length} devices`;
  const grid = document.getElementById("deviceGrid");
  grid.innerHTML = items.map((device) => `
    <button class="device-card ${state.selectedDeviceId === device.device_id ? "selected" : ""}" data-device="${device.device_id}">
      <div class="device-card__head">
        <h3>${device.name}</h3>
        <span>${device.category.replaceAll("_", " ")}</span>
      </div>
      <p>${device.location} · ${device.provider}</p>
      <small>${device.bridge_mode} · ${device.health_status}</small>
    </button>
  `).join("");
  grid.querySelectorAll("[data-device]").forEach((button) => {
    button.addEventListener("click", () => {
      state.selectedDeviceId = button.dataset.device;
      renderDevices(state.devices);
      renderActionConsole();
    });
  });
}

function renderActionConsole() {
  const root = document.getElementById("actionConsole");
  const device = state.devices.find((item) => item.device_id === state.selectedDeviceId);
  if (!device) {
    root.innerHTML = "<p>Select a device to test a capability.</p>";
    return;
  }
  root.innerHTML = `
    <h3>${device.name}</h3>
    <p>${device.location} · ${device.provider}</p>
    <div class="capability-list">
      ${device.capabilities.map((capability) => `
        <button class="capability-button" data-capability="${capability.key}">
          <span>${capability.label}</span>
          <small>${capability.risk_level}${capability.requires_approval ? " · approval" : ""}</small>
        </button>
      `).join("")}
    </div>
    <div id="actionResult" class="result-box"></div>
  `;
  root.querySelectorAll("[data-capability]").forEach((button) => {
    button.addEventListener("click", async () => {
      const payload = button.dataset.capability === "light.set_brightness" ? { brightness: 55 } : { enabled: true };
      const response = await fetchJson(`/api/devices/${device.device_id}/actions`, {
        method: "POST",
        body: JSON.stringify({
          capability_key: button.dataset.capability,
          payload,
          requested_by: "Local Operator",
        }),
      });
      document.getElementById("actionResult").innerHTML = response.status === "approval_required"
        ? `<p>Approval required: ${response.approval.reason}</p>`
        : `<p>${response.receipt.result_summary}</p>`;
      await hydrate();
    });
  });
}

function renderHealth(items) {
  document.getElementById("healthCount").textContent = `${items.length} monitored`;
  document.getElementById("healthList").innerHTML = items.map((item) => `
    <article class="stack-item">
      <h3>${item.device_id}</h3>
      <p>${item.note}</p>
      <small>${item.health_status} · ${item.signal_strength || "no radio"}</small>
    </article>
  `).join("");
}

function renderAudit(items) {
  document.getElementById("auditCount").textContent = `${items.length} events`;
  document.getElementById("auditList").innerHTML = items.map((item) => `
    <article class="stack-item">
      <h3>${item.event_type}</h3>
      <p>${item.summary}</p>
      <small>${item.actor} · ${new Date(item.created_at).toLocaleTimeString()}</small>
    </article>
  `).join("");
}

async function hydrate() {
  const [devices, rules, approvals, health, audit] = await Promise.all([
    fetchJson("/api/devices"),
    fetchJson("/api/rules"),
    fetchJson("/api/approvals"),
    fetchJson("/api/health"),
    fetchJson("/api/audit"),
  ]);
  state.devices = devices.items;
  if (!state.selectedDeviceId && state.devices.length) {
    state.selectedDeviceId = state.devices[0].device_id;
  }
  renderDevices(state.devices);
  renderActionConsole();
  renderRules(rules.items);
  renderApprovals(approvals.items);
  renderHealth(health.items);
  renderAudit(audit.items);
}

document.getElementById("discoverButton").addEventListener("click", async () => {
  await fetchJson("/api/discovery", { method: "POST" });
  await hydrate();
});

hydrate();
