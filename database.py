import os
import sqlite3
from datetime import datetime

SCHEMA = [
    "CREATE TABLE IF NOT EXISTS towers ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT,"
    "name TEXT,"
    "mcc TEXT,"
    "mnc TEXT,"
    "lac TEXT,"
    "cell_id TEXT,"
    "signal_strength INTEGER,"
    "encryption TEXT,"
    "is_rogue INTEGER,"
    "is_active INTEGER,"
    "last_seen TEXT,"
    "risk_score INTEGER,"
    "status TEXT"
    ")",
    "CREATE TABLE IF NOT EXISTS devices ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT,"
    "name TEXT,"
    "connected_tower_id INTEGER,"
    "last_seen TEXT"
    ")",
    "CREATE TABLE IF NOT EXISTS events ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT,"
    "timestamp TEXT,"
    "event_type TEXT,"
    "description TEXT,"
    "tower_id INTEGER,"
    "device_id INTEGER,"
    "metadata TEXT"
    ")",
    "CREATE TABLE IF NOT EXISTS alerts ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT,"
    "timestamp TEXT,"
    "severity TEXT,"
    "rule TEXT,"
    "explanation TEXT,"
    "tower_id INTEGER,"
    "recommended_action TEXT"
    ")",
    "CREATE TABLE IF NOT EXISTS simulation_runs ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT,"
    "start_time TEXT,"
    "stop_time TEXT,"
    "status TEXT,"
    "scenario_step TEXT"
    ")",
]

SAMPLE_TOWERS = [
    {
        "name": "Downtown Macro Cell",
        "mcc": "310",
        "mnc": "260",
        "lac": "101",
        "cell_id": "5001",
        "signal_strength": -72,
        "encryption": "A5/1",
        "is_rogue": 0,
        "is_active": 1,
        "risk_score": 10,
        "status": "legitimate",
    },
    {
        "name": "Campus Micro Cell",
        "mcc": "310",
        "mnc": "260",
        "lac": "102",
        "cell_id": "5002",
        "signal_strength": -68,
        "encryption": "A5/1",
        "is_rogue": 0,
        "is_active": 1,
        "risk_score": 12,
        "status": "legitimate",
    },
    {
        "name": "Mall Coverage Cell",
        "mcc": "310",
        "mnc": "260",
        "lac": "103",
        "cell_id": "5003",
        "signal_strength": -75,
        "encryption": "A5/1",
        "is_rogue": 0,
        "is_active": 1,
        "risk_score": 8,
        "status": "legitimate",
    },
]

SAMPLE_DEVICES = [
    {"name": "Alice's Smartphone", "connected_tower_id": 1},
    {"name": "Bob's LTE Phone", "connected_tower_id": 2},
    {"name": "Car Tracker", "connected_tower_id": 3},
    {"name": "Field Tablet", "connected_tower_id": 1},
    {"name": "Visitor Phone", "connected_tower_id": 2},
]

class DatabaseManager:
    def __init__(self, path):
        self.path = path
        self._ensure_directory()
        self.connection = None

    def _ensure_directory(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

    def connect(self):
        self.connection = sqlite3.connect(self.path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        return self.connection

    def initialize(self):
        conn = self.connect()
        cursor = conn.cursor()
        for statement in SCHEMA:
            cursor.execute(statement)
        conn.commit()

    def seed_sample_data(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM towers")
        if cursor.fetchone()[0] == 0:
            for tower in SAMPLE_TOWERS:
                cursor.execute(
                    "INSERT INTO towers (name, mcc, mnc, lac, cell_id, signal_strength, encryption, is_rogue, is_active, last_seen, risk_score, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        tower["name"],
                        tower["mcc"],
                        tower["mnc"],
                        tower["lac"],
                        tower["cell_id"],
                        tower["signal_strength"],
                        tower["encryption"],
                        tower["is_rogue"],
                        tower["is_active"],
                        datetime.utcnow().isoformat(),
                        tower["risk_score"],
                        tower["status"],
                    ),
                )
        cursor.execute("SELECT COUNT(*) as count FROM devices")
        if cursor.fetchone()[0] == 0:
            for device in SAMPLE_DEVICES:
                cursor.execute(
                    "INSERT INTO devices (name, connected_tower_id, last_seen) VALUES (?, ?, ?)",
                    (device["name"], device["connected_tower_id"], datetime.utcnow().isoformat()),
                )
        conn.commit()

    def execute(self, query, params=None):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return cursor

    def query(self, query, params=None):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        return cursor.fetchall()

    def get_towers(self):
        rows = self.query("SELECT * FROM towers ORDER BY is_rogue DESC, id")
        return [dict(row) for row in rows]

    def get_devices(self):
        rows = self.query("SELECT * FROM devices ORDER BY id")
        return [dict(row) for row in rows]

    def get_recent_events(self, limit=50):
        rows = self.query("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(row) for row in rows]

    def get_recent_alerts(self, limit=50):
        rows = self.query("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(row) for row in rows]

    def count_alerts(self):
        row = self.query("SELECT COUNT(*) as count FROM alerts")[0]
        return row["count"]

    def create_event(self, event_type, description, tower_id=None, device_id=None, metadata=""):
        self.execute(
            "INSERT INTO events (timestamp, event_type, description, tower_id, device_id, metadata) VALUES (?, ?, ?, ?, ?, ?)",
            (datetime.utcnow().isoformat(), event_type, description, tower_id, device_id, metadata),
        )

    def create_alert(self, severity, rule, explanation, tower_id=None, recommended_action=""):
        self.execute(
            "INSERT INTO alerts (timestamp, severity, rule, explanation, tower_id, recommended_action) VALUES (?, ?, ?, ?, ?, ?)",
            (datetime.utcnow().isoformat(), severity, rule, explanation, tower_id, recommended_action),
        )

    def reset_simulation(self):
        self.execute("DELETE FROM events")
        self.execute("DELETE FROM alerts")
        self.execute("DELETE FROM simulation_runs")
        self.execute("UPDATE towers SET is_active=1, signal_strength=-80, encryption='A5/1', is_rogue=0, risk_score=10, status='legitimate', last_seen=?", (datetime.utcnow().isoformat(),))
        self.execute("UPDATE devices SET connected_tower_id=1, last_seen=?", (datetime.utcnow().isoformat(),))
        self.seed_sample_data()

    def update_tower(self, tower_id, **updates):
        keys = ", ".join(f"{k} = ?" for k in updates.keys())
        params = list(updates.values()) + [tower_id]
        self.execute(f"UPDATE towers SET {keys} WHERE id = ?", params)

    def update_device(self, device_id, **updates):
        keys = ", ".join(f"{k} = ?" for k in updates.keys())
        params = list(updates.values()) + [device_id]
        self.execute(f"UPDATE devices SET {keys} WHERE id = ?", params)
