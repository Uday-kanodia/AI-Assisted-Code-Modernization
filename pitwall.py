# pitwall.py
"""PitWall: fleet dashboard data layer. Uses the real KM-Waechter rules and the RiskRadar score."""

import pandas as pd

import analyze
from fleet_report import car_wear
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service

HIDDEN_RISK_SCORE = 70      # a car below the wear limit but at or above this risk is "hidden risk"


class PitWall:
    """Holds the fleet history and scores any car, real or what-if."""

    def __init__(self, path: str = analyze.HISTORY_FILE) -> None:
        self.df = pd.read_csv(path)
        table = analyze.compare_groups(self.df)
        self.factors = analyze.pick_factors(self.df, table)
        weights = table.loc[self.factors, "effect"].abs()
        self.weights = weights / weights.sum()

    def risk(self, values: dict[str, float]) -> float:
        """RiskRadar score 0-100 for one car, ranked against the whole fleet (same as analyze.py)."""
        score = 0.0
        for col in self.factors:
            ref = self.df[col]
            rank = ((ref < values[col]).sum() + ((ref == values[col]).sum() + 1) / 2) / len(ref)
            score += rank * 100 * self.weights[col]
        return round(float(score), 1)

    def evaluate(self, car: dict) -> dict:
        """Run the real wear and service rules plus RiskRadar on one car dict."""
        wear = car_wear(car)
        due = needs_service(car)
        risk = self.risk(car)
        if wear is None:
            status = "unknown"
        elif wear >= 100:
            status = "overdue"
        elif due:
            status = "due"
        else:
            status = "ok"
        return {
            "id": car["id"],
            "odometer": car["odometer"],
            "km_since_service": car["km_since_service"],
            "avg_daily_km": car["avg_daily_km"],
            "wear": round(wear, 1),
            "due": due,
            "status": status,
            "risk": risk,
            "hidden_risk": (not due) and risk >= HIDDEN_RISK_SCORE,
            "broke_down": bool(car.get("broke_down", 0)),
        }

    def _car(self, rec: dict, km_since_service: int | None = None) -> dict:
        """Build a car dict (the shape km_wachter expects) from a CSV record."""
        odometer = int(rec["odometer_km"])
        km = int(rec["km_since_service"] if km_since_service is None else km_since_service)
        return {
            "id": rec["car_id"],
            "odometer": odometer,
            "last_service_km": odometer - km,
            "km_since_service": km,
            "avg_daily_km": int(rec["avg_daily_km"]),
            "broke_down": int(rec["broke_down"]),
        }

    def cars(self) -> list[dict]:
        """Every car in the fleet, evaluated, riskiest first."""
        rows = [self.evaluate(self._car(rec)) for rec in self.df.to_dict("records")]
        return sorted(rows, key=lambda r: r["risk"], reverse=True)

    def what_if(self, car_id: str, km_since_service: int) -> dict:
        """Re-evaluate one car as if it had driven km_since_service km since its last service."""
        rec = self.df[self.df["car_id"] == car_id].iloc[0].to_dict()
        return self.evaluate(self._car(rec, km_since_service))

    def summary(self, rows: list[dict]) -> dict:
        """Headline numbers for the top of the dashboard."""
        hidden = [r for r in rows if r["hidden_risk"]]
        return {
            "cars": len(rows),
            "due": sum(r["due"] for r in rows),
            "overdue": sum(r["status"] == "overdue" for r in rows),
            "hidden_risk": len(hidden),
            "hidden_risk_broke_down": sum(r["broke_down"] for r in hidden),
            "interval_km": SERVICE_INTERVAL_KM,
            "warn_percent": WARN_AT_PERCENT,
        }


def main() -> None:
    """Print a text version of the dashboard."""
    wall = PitWall()
    rows = wall.cars()
    s = wall.summary(rows)
    print(f"PitWall: {s['cars']} cars | due {s['due']} (overdue {s['overdue']}) | "
          f"hidden risk {s['hidden_risk']} ({s['hidden_risk_broke_down']} of them broke down)\n")
    print(f"{'car':10s} {'status':8s} {'wear%':>6s} {'risk':>5s}  note")
    for r in rows[:15]:
        note = "HIDDEN RISK: under the 80% rule, still risky" if r["hidden_risk"] else ""
        print(f"{r['id']:10s} {r['status']:8s} {r['wear']:6.1f} {r['risk']:5.1f}  {note}")


if __name__ == "__main__":
    main()
