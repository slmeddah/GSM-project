from datetime import datetime, timedelta
from collections import Counter

class DetectionEngine:
    def __init__(self, db_manager):
        self.db = db_manager
        self.last_evaluation = None

    def clear_alerts(self):
        self.db.execute("DELETE FROM alerts")

    def get_risk_summary(self):
        towers = self.db.get_towers()
        summary = {tower["name"]: tower["risk_score"] for tower in towers}
        return summary

    def evaluate_network(self):
        self.clear_alerts()
        towers = self.db.get_towers()
        events = self.db.get_recent_events(limit=200)
        event_scores = self._score_events(events)
        top_signal = max((tower["signal_strength"] for tower in towers if tower["is_active"]), default=-120)
        known_ids = {(tower["mcc"], tower["mnc"], tower["cell_id"]) for tower in towers if not tower["is_rogue"]}

        for tower in towers:
            score = 10
            reasons = []
            if tower["encryption"] in ["A5/0", "unknown"]:
                score += 25
                reasons.append("Weak or missing encryption")
            if tower["signal_strength"] >= top_signal - 5 and tower["is_rogue"]:
                score += 20
                reasons.append("Rogue tower has unusually strong signal")
            if tower["is_rogue"] and tower["status"] != "suspicious":
                reasons.append("Rogue tower detected by configuration")
            if (tower["mcc"], tower["mnc"], tower["cell_id"]) not in known_ids and tower["is_rogue"]:
                score += 15
                reasons.append("Unknown Cell ID detected")

            identity_rate = event_scores.get((tower["id"], "identity_request"), 0)
            if identity_rate >= 2:
                score += 20
                reasons.append("Repeated identity requests")
            downgrade_count = event_scores.get((tower["id"], "downgrade_attempt"), 0)
            if downgrade_count >= 1:
                score += 25
                reasons.append("Downgrade attempt observed")
            device_switches = event_scores.get((tower["id"], "device_switch"), 0)
            if device_switches >= 3:
                score += 15
                reasons.append("Multiple devices switched to this tower")

            if score >= 60:
                status = "critical"
            elif score >= 45:
                status = "high"
            elif score >= 30:
                status = "medium"
            else:
                status = "low"

            self.db.update_tower(tower["id"], risk_score=score, status=status)
            if reasons:
                self._raise_alerts_for_tower(tower, reasons, score)
        self.last_evaluation = datetime.utcnow()

    def _score_events(self, events):
        scores = Counter()
        for event in events:
            tower_id = event["tower_id"] or 0
            if event["event_type"] == "identity_request":
                scores[(tower_id, "identity_request")] += 1
            if event["event_type"] == "downgrade_attempt":
                scores[(tower_id, "downgrade_attempt")] += 1
            if event["event_type"] == "device_switch":
                scores[(tower_id, "device_switch")] += 1
        return scores

    def _raise_alerts_for_tower(self, tower, reasons, score):
        severity = "LOW"
        if score >= 60:
            severity = "CRITICAL"
        elif score >= 45:
            severity = "HIGH"
        elif score >= 30:
            severity = "MEDIUM"
        explanation = "; ".join(reasons)
        recommendation = self._recommendation_for_tower(tower)
        self.db.create_alert(
            severity,
            "Suspicious tower behavior",
            explanation,
            tower_id=tower["id"],
            recommended_action=recommendation,
        )

    def _recommendation_for_tower(self, tower):
        if tower["encryption"] in ["A5/0", "unknown"]:
            return "Monitor baseband logs and avoid 2G where possible."
        if tower["status"] == "critical":
            return "Block the tower if possible and notify network operations."
        return "Investigate the tower identity and review signal coverage."
