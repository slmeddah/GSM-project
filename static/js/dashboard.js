const DASHBOARD_POLL_INTERVAL = 2500;
let charts = {};

async function updateDashboard() {
  const [stats, towers, alerts, events] = await Promise.all([
    fetch("/api/stats").then((r) => r.json()),
    fetch("/api/towers").then((r) => r.json()),
    fetch("/api/alerts").then((r) => r.json()),
    fetch("/api/events").then((r) => r.json()),
  ]);

  document.getElementById("card-towers").textContent = stats.tower_count;
  document.getElementById("card-devices").textContent = stats.device_count;
  document.getElementById("card-alerts").textContent = stats.total_alerts;
  document.getElementById("card-events").textContent = stats.recent_events;
  document.getElementById("dashboard-step").textContent =
    stats.scenario_step || "Idle";

  renderAlertTable(alerts);
  renderEventTable(events);
  updateCharts(towers, events);
}

function renderAlertTable(alerts) {
  const tbody = document.querySelector("#alerts-table tbody");
  tbody.innerHTML = "";
  alerts.forEach((alert) => {
    const row = document.createElement("tr");
    const severityClass = alert.severity.toLowerCase();
    row.innerHTML = `
            <td>${new Date(alert.timestamp).toLocaleTimeString()}</td>
            <td><span class="badge ${severityClass}">${alert.severity}</span></td>
            <td>${alert.rule}</td>
            <td>${alert.explanation}</td>
            <td>${alert.recommended_action}</td>
        `;
    tbody.appendChild(row);
  });
}

function renderEventTable(events) {
  const tbody = document.querySelector("#dashboard-events-table tbody");
  tbody.innerHTML = "";
  events.slice(0, 20).forEach((event) => {
    const row = document.createElement("tr");
    row.innerHTML = `
            <td>${new Date(event.timestamp).toLocaleTimeString()}</td>
            <td>${event.event_type}</td>
            <td>${event.description}</td>
            <td>${event.tower_id || "N/A"}</td>
        `;
    tbody.appendChild(row);
  });
}

function createChart(context, config) {
  return new Chart(context, config);
}

function updateCharts(towers, events) {
  const labels = towers.map((t) => t.name);
  const signalData = towers.map((t) => t.signal_strength);
  const riskData = towers.map((t) => t.risk_score);
  const deviceCounts = towers.map(
    (t) =>
      events.filter(
        (e) => e.tower_id === t.id && e.event_type === "device_switch",
      ).length + 1,
  );
  const identityCounts = towers.map(
    (t) =>
      events.filter(
        (e) => e.tower_id === t.id && e.event_type === "identity_request",
      ).length,
  );

  if (!charts.signal) {
    charts.signal = createChart(document.getElementById("signal-chart"), {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Signal Strength (dBm)",
            data: signalData,
            borderColor: "#38bdf8",
            backgroundColor: "rgba(56,189,248,0.18)",
            tension: 0.35,
          },
        ],
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: false, suggestedMin: -110, suggestedMax: -40 },
        },
      },
    });
  } else {
    charts.signal.data.labels = labels;
    charts.signal.data.datasets[0].data = signalData;
    charts.signal.update();
  }

  if (!charts.risk) {
    charts.risk = createChart(document.getElementById("risk-chart"), {
      type: "bar",
      data: {
        labels,
        datasets: [
          { label: "Risk Score", data: riskData, backgroundColor: "#f97316" },
        ],
      },
      options: {
        responsive: true,
        scales: { y: { beginAtZero: true, suggestedMax: 80 } },
      },
    });
  } else {
    charts.risk.data.labels = labels;
    charts.risk.data.datasets[0].data = riskData;
    charts.risk.update();
  }

  if (!charts.identity) {
    charts.identity = createChart(document.getElementById("identity-chart"), {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Identity Requests",
            data: identityCounts,
            backgroundColor: "#facc15",
          },
        ],
      },
      options: { responsive: true, scales: { y: { beginAtZero: true } } },
    });
  } else {
    charts.identity.data.labels = labels;
    charts.identity.data.datasets[0].data = identityCounts;
    charts.identity.update();
  }

  if (!charts.connections) {
    charts.connections = createChart(
      document.getElementById("connections-chart"),
      {
        type: "doughnut",
        data: {
          labels,
          datasets: [
            {
              label: "Device Connections",
              data: deviceCounts,
              backgroundColor: [
                "#38bdf8",
                "#60a5fa",
                "#a78bfa",
                "#f472b6",
                "#34d399",
              ],
            },
          ],
        },
        options: { responsive: true },
      },
    );
  } else {
    charts.connections.data.labels = labels;
    charts.connections.data.datasets[0].data = deviceCounts;
    charts.connections.update();
  }
}

window.addEventListener("DOMContentLoaded", () => {
  updateDashboard();
  setInterval(updateDashboard, DASHBOARD_POLL_INTERVAL);
});
