import random
import threading
import time
from datetime import datetime
from database import SAMPLE_TOWERS, SAMPLE_DEVICES

class SimulationEngine:
    def __init__(self, db_manager):
        self.db = db_manager
        self.running = False
        self.thread = None
        self.lock = threading.Lock()
        self.current_scenario_step = "Idle"
        self.config = {
            "num_legit_towers": 3,
            "num_devices": 5,
            "rogue_enabled": True,
            "rogue_signal_strength": -45,
            "rogue_encryption_mode": "A5/0",
            "rogue_mcc_mnc": "310/260",
            "rogue_lac": "666",
            "rogue_cell_id": "9999",
            "identity_request_freq": 3,
            "downgrade_attempt": True,
            "broadcast_interval": 2,
        }
        self.scenario_actions = []

    def load_initial_state(self):
        self.db.initialize()
        self.db.seed_sample_data()
        self.current_scenario_step = "Idle"

    def start_background_loop(self):
        if not self.thread or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._run_loop, daemon=True)
            self.thread.start()

    def start(self):
        self.running = True
        self.current_scenario_step = "Running simulation"
        self.start_background_loop()

    def stop(self):
        self.running = False
        self.current_scenario_step = "Stopped"

    def update_config(self, config):
        with self.lock:
            for key, value in config.items():
                if key in self.config:
                    if key in ["rogue_enabled", "downgrade_attempt"]:
                        self.config[key] = bool(value)
                    elif key in ["num_legit_towers", "num_devices", "identity_request_freq", "broadcast_interval"]:
                        self.config[key] = int(value)
                    else:
                        self.config[key] = value

    def trigger_scenario(self):
        self.current_scenario_step = "Scenario: Normal network"
        self.scenario_actions = [
            ("Normal network behavior", 6, self._scenario_step_normal),
            ("Rogue tower appears with stronger signal", 6, self._scenario_step_rogue_appears),
            ("Devices switch to rogue tower", 6, self._scenario_step_device_switch),
            ("Rogue tower repeats identity requests", 6, self._scenario_step_identity_requests),
            ("Encryption weakens to A5/0", 6, self._scenario_step_encryption_weakens),
            ("Detection raises high/critical alerts", 6, self._scenario_step_detection_alerts),
            ("Mitigation recommendations displayed", 6, self._scenario_step_mitigation),
        ]

    def _run_loop(self):
        while True:
            if self.running:
                self._ensure_towers_and_devices()
                self._simulate_events()
            if self.scenario_actions:
                step_name, duration, action = self.scenario_actions.pop(0)
                self.current_scenario_step = step_name
                action()
                time.sleep(duration)
                continue
            time.sleep(1)

    def _ensure_towers_and_devices(self):
        towers = self.db.get_towers()
        current_legit = [t for t in towers if not t["is_rogue"]]
        if len(current_legit) < self.config["num_legit_towers"]:
            base_index = len(current_legit) + 1
            for idx in range(len(current_legit), self.config["num_legit_towers"]):
                name = f"Legit Cell {base_index + idx}"
                mcc, mnc = "310", "260"
                lac = str(100 + idx)
                cell_id = str(6000 + idx)
                self.db.execute(
                    "INSERT INTO towers (name, mcc, mnc, lac, cell_id, signal_strength, encryption, is_rogue, is_active, last_seen, risk_score, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (name, mcc, mnc, lac, cell_id, -75 + random.randint(-5, 5), "A5/1", 0, 1, datetime.utcnow().isoformat(), 10, "legitimate"),
                )
        devices = self.db.get_devices()
        if len(devices) < self.config["num_devices"]:
            for idx in range(len(devices), self.config["num_devices"]):
                self.db.execute(
                    "INSERT INTO devices (name, connected_tower_id, last_seen) VALUES (?, ?, ?)",
                    (f"Demo Device {idx + 1}", 1, datetime.utcnow().isoformat()),
                )

    def _simulate_events(self):
        towers = self.db.get_towers()
        devices = self.db.get_devices()
        self._update_tower_signals(towers)
        self._apply_rogue_tower_config(towers)
        towers = self.db.get_towers()
        connection_targets = self._recommend_tower_for_devices(devices, towers)
        self._process_device_connections(devices, connection_targets)
        self._generate_tower_events(towers)
        time.sleep(max(1, self.config["broadcast_interval"]))

    def _update_tower_signals(self, towers):
        for tower in towers:
            if tower["is_active"]:
                change = random.randint(-3, 3)
                target = tower["signal_strength"] + change
                if tower["is_rogue"]:
                    target = self.config["rogue_signal_strength"]
                target = max(-110, min(-40, target))
                self.db.update_tower(tower["id"], signal_strength=target, last_seen=datetime.utcnow().isoformat())

    def _apply_rogue_tower_config(self, towers):
        rogue_towers = [t for t in towers if t["is_rogue"]]
        if self.config["rogue_enabled"]:
            if not rogue_towers:
                self.db.execute(
                    "INSERT INTO towers (name, mcc, mnc, lac, cell_id, signal_strength, encryption, is_rogue, is_active, last_seen, risk_score, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        "Simulated Rogue Cell",
                        self.config["rogue_mcc_mnc"].split("/")[0],
                        self.config["rogue_mcc_mnc"].split("/")[1],
                        self.config["rogue_lac"],
                        self.config["rogue_cell_id"],
                        self.config["rogue_signal_strength"],
                        self.config["rogue_encryption_mode"],
                        1,
                        1,
                        datetime.utcnow().isoformat(),
                        50,
                        "suspicious",
                    ),
                )
            else:
                tower = rogue_towers[0]
                self.db.update_tower(
                    tower["id"],
                    mcc=self.config["rogue_mcc_mnc"].split("/")[0],
                    mnc=self.config["rogue_mcc_mnc"].split("/")[1],
                    lac=self.config["rogue_lac"],
                    cell_id=self.config["rogue_cell_id"],
                    signal_strength=self.config["rogue_signal_strength"],
                    encryption=self.config["rogue_encryption_mode"],
                    last_seen=datetime.utcnow().isoformat(),
                    status="suspicious",
                )
        else:
            for tower in rogue_towers:
                self.db.execute("DELETE FROM towers WHERE id = ?", (tower["id"],))

    def _recommend_tower_for_devices(self, devices, towers):
        targets = {}
        active_towers = [t for t in towers if t["is_active"]]
        for device in devices:
            ranking = sorted(active_towers, key=lambda t: (t["signal_strength"], -t["is_rogue"]), reverse=True)
            chosen = ranking[0] if ranking else None
            if chosen:
                targets[device["id"]] = chosen["id"]
        return targets

    def _process_device_connections(self, devices, connection_targets):
        for device in devices:
            target_id = connection_targets.get(device["id"])
            if target_id and target_id != device["connected_tower_id"]:
                self.db.update_device(device["id"], connected_tower_id=target_id, last_seen=datetime.utcnow().isoformat())
                self.db.create_event(
                    "device_switch",
                    f"{device['name']} switched to tower {target_id}",
                    tower_id=target_id,
                    device_id=device["id"],
                )

    def _generate_tower_events(self, towers):
        for tower in towers:
            if tower["is_rogue"] and tower["is_active"]:
                if random.randint(1, max(2, 10 - self.config["identity_request_freq"])) == 1:
                    self.db.create_event(
                        "identity_request",
                        "Rogue tower requested IMSI/identity from nearby device.",
                        tower_id=tower["id"],
                    )
                if self.config["downgrade_attempt"] and random.choice([True, False]):
                    self.db.create_event(
                        "downgrade_attempt",
                        "Rogue tower attempted to force a downgrade to GSM.",
                        tower_id=tower["id"],
                    )
                if random.randint(1, 8) == 1:
                    self.db.create_event(
                        "encryption_disabled",
                        "The tower announced weak or absent encryption.",
                        tower_id=tower["id"],
                    )

    def _scenario_step_normal(self):
        self.update_config({
            "rogue_enabled": False,
            "rogue_encryption_mode": "A5/1",
            "rogue_signal_strength": -80,
            "downgrade_attempt": False,
            "identity_request_freq": 0,
        })

    def _scenario_step_rogue_appears(self):
        self.update_config({"rogue_enabled": True, "rogue_signal_strength": -50, "rogue_encryption_mode": "A5/1"})
        self.db.create_event(
            "tower_appearance",
            "A new unknown tower appeared nearby with strong signal.",
            tower_id=self._get_rogue_tower_id(),
        )

    def _scenario_step_device_switch(self):
        self.update_config({"rogue_signal_strength": -45, "identity_request_freq": 1})
        self.db.create_event(
            "device_switch",
            "Several devices started switching to the rogue tower.",
            tower_id=self._get_rogue_tower_id(),
        )

    def _scenario_step_identity_requests(self):
        self.update_config({"identity_request_freq": 4})
        self.db.create_event(
            "identity_request",
            "The rogue tower sent repeated IMSI identity requests.",
            tower_id=self._get_rogue_tower_id(),
        )

    def _scenario_step_encryption_weakens(self):
        self.update_config({"rogue_encryption_mode": "A5/0", "downgrade_attempt": True})
        self.db.create_event(
            "encryption_disabled",
            "Encryption was downgraded to A5/0 by the rogue tower.",
            tower_id=self._get_rogue_tower_id(),
        )

    def _scenario_step_detection_alerts(self):
        self.db.create_event(
            "alert_triggered",
            "The detection system began raising high and critical alerts.",
            tower_id=self._get_rogue_tower_id(),
        )

    def _scenario_step_mitigation(self):
        self.db.create_event(
            "mitigation",
            "Presentation mode: explain defensive recommendations and ethical limits.",
            tower_id=self._get_rogue_tower_id(),
        )

    def _get_rogue_tower_id(self):
        towers = self.db.get_towers()
        for tower in towers:
            if tower["is_rogue"]:
                return tower["id"]
        return None
