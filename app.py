import os
import threading
import time
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from database import DatabaseManager
from simulator import SimulationEngine
from detection_engine import DetectionEngine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "gsm_simulation.db")

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Initialize database, simulation engine, and detection engine
db = DatabaseManager(DB_PATH)
engine = SimulationEngine(db)
detector = DetectionEngine(db)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/simulator")
def simulator_page():
    return render_template("simulator.html")

@app.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")

@app.route("/vulnerabilities")
def vulnerabilities_page():
    return render_template("vulnerabilities.html")

@app.route("/api/simulation/start", methods=["POST"])
def api_start_simulation():
    config = request.json or {}
    engine.update_config(config)
    engine.start()
    return jsonify({"status": "running"})

@app.route("/api/simulation/stop", methods=["POST"])
def api_stop_simulation():
    engine.stop()
    return jsonify({"status": "stopped"})

@app.route("/api/simulation/reset", methods=["POST"])
def api_reset_simulation():
    engine.stop()
    db.reset_simulation()
    detector.clear_alerts()
    engine.load_initial_state()
    return jsonify({"status": "reset"})

@app.route("/api/scenario/run", methods=["POST"])
def api_run_scenario():
    engine.start()
    engine.trigger_scenario()
    return jsonify({"status": "scenario_started"})

@app.route("/api/towers")
def api_towers():
    towers = db.get_towers()
    return jsonify(towers)

@app.route("/api/devices")
def api_devices():
    devices = db.get_devices()
    return jsonify(devices)

@app.route("/api/events")
def api_events():
    events = db.get_recent_events()
    return jsonify(events)

@app.route("/api/alerts")
def api_alerts():
    alerts = db.get_recent_alerts()
    return jsonify(alerts)

@app.route("/api/stats")
def api_stats():
    detector.evaluate_network()
    stats = {
        "tower_count": len(db.get_towers()),
        "device_count": len(db.get_devices()),
        "total_alerts": db.count_alerts(),
        "recent_events": len(db.get_recent_events(limit=50)),
        "risk_summary": detector.get_risk_summary(),
        "scenario_step": engine.current_scenario_step,
        "simulation_running": engine.running,
    }
    return jsonify(stats)

if __name__ == "__main__":
    # Create database and seed sample data if needed
    db.initialize()
    db.seed_sample_data()
    engine.start_background_loop()
    app.run(debug=True)
