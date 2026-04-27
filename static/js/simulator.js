const SIMULATOR_POLL_INTERVAL = 2000;
let simulatorInterval = null;

async function updateSimulatorStatus() {
  const [stats, towers, devices, events] = await Promise.all([
    fetch("/api/stats").then((r) => r.json()),
    fetch("/api/towers").then((r) => r.json()),
    fetch("/api/devices").then((r) => r.json()),
    fetch("/api/events").then((r) => r.json()),
  ]);

  document.getElementById("tower-count").textContent = stats.tower_count;
  document.getElementById("device-count").textContent = stats.device_count;
  document.getElementById("alert-count").textContent = stats.total_alerts;
  document.getElementById("event-count").textContent = stats.recent_events;
  document.getElementById("scenario-step").textContent =
    stats.scenario_step || "Idle";
  document.getElementById("simulation-status").textContent =
    stats.simulation_running ? "Running" : "Stopped";

  renderTowersTable(towers);
  renderDevicesTable(devices);
  renderEventLog(events);
}

function renderTowersTable(towers) {
  const tbody = document.querySelector("#towers-table tbody");
  tbody.innerHTML = "";
  towers.forEach((tower) => {
    const row = document.createElement("tr");
    row.innerHTML = `
            <td>${tower.name}</td>
            <td>${tower.mcc}/${tower.mnc}</td>
            <td>${tower.lac}</td>
            <td>${tower.cell_id}</td>
            <td>${tower.signal_strength}</td>
            <td>${tower.encryption}</td>
            <td>${tower.is_rogue ? "Rogue" : "Legit"}</td>
            <td>${tower.status.toUpperCase()}</td>
        `;
    tbody.appendChild(row);
  });
}

function renderDevicesTable(devices) {
  const tbody = document.querySelector("#devices-table tbody");
  tbody.innerHTML = "";
  devices.forEach((device) => {
    const row = document.createElement("tr");
    row.innerHTML = `
            <td>${device.name}</td>
            <td>${device.connected_tower_id || "None"}</td>
            <td>${new Date(device.last_seen).toLocaleTimeString()}</td>
        `;
    tbody.appendChild(row);
  });
}

function renderEventLog(events) {
  const container = document.getElementById("event-log");
  container.innerHTML = "";
  events.slice(0, 20).forEach((event) => {
    const line = document.createElement("p");
    line.innerHTML = `<strong>[${new Date(event.timestamp).toLocaleTimeString()}]</strong> ${event.event_type.replace("_", " ")} - ${event.description}`;
    container.appendChild(line);
  });
}

async function sendSimulationAction(endpoint, payload = {}) {
  await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  updateSimulatorStatus();
}

function gatherConfig() {
  return {
    num_legit_towers: parseInt(
      document.getElementById("num-legit-towers").value,
      10,
    ),
    num_devices: parseInt(document.getElementById("num-devices").value, 10),
    rogue_enabled: document.getElementById("rogue-enabled").checked,
    rogue_signal_strength: parseInt(
      document.getElementById("rogue-signal-strength").value,
      10,
    ),
    rogue_encryption_mode: document.getElementById("rogue-encryption-mode")
      .value,
    rogue_mcc_mnc: document.getElementById("rogue-mcc-mnc").value,
    rogue_lac: document.getElementById("rogue-lac").value,
    rogue_cell_id: document.getElementById("rogue-cell-id").value,
    identity_request_freq: parseInt(
      document.getElementById("identity-request-freq").value,
      10,
    ),
    downgrade_attempt: document.getElementById("downgrade-attempt").checked,
    broadcast_interval: parseInt(
      document.getElementById("broadcast-interval").value,
      10,
    ),
  };
}

function initSimulatorControls() {
  document.getElementById("start-button").addEventListener("click", () => {
    sendSimulationAction("/api/simulation/start", gatherConfig());
    if (!simulatorInterval) {
      simulatorInterval = setInterval(
        updateSimulatorStatus,
        SIMULATOR_POLL_INTERVAL,
      );
    }
  });
  document.getElementById("stop-button").addEventListener("click", () => {
    sendSimulationAction("/api/simulation/stop");
  });
  document.getElementById("reset-button").addEventListener("click", () => {
    sendSimulationAction("/api/simulation/reset");
  });
  document.getElementById("scenario-button").addEventListener("click", () => {
    sendSimulationAction("/api/scenario/run");
  });
  updateSimulatorStatus();
}

window.addEventListener("DOMContentLoaded", initSimulatorControls);
