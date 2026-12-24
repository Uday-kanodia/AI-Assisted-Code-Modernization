# radar.py
# Breakdown Radar: a one-page web app on top of KM-Waechter.
# Run:  python radar.py   then open http://127.0.0.1:8000
# Uses only the repo's own code (km_wachter + analyze) plus pandas. No extra installs.

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import analyze
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent

HERE = Path(__file__).parent
HOST, PORT = "127.0.0.1", 8000


def build_payload() -> dict:
    """Rank every car by breakdown risk and compare the ranking with the 80% rule."""
    df = analyze.load_history(HERE / "fleet_history.csv")
    comparison = analyze.compare_groups(df)
    df["risk"] = analyze.risk_scores(df, comparison)

    cars = []
    for row in df.sort_values("risk", ascending=False).itertuples():
        # Ask the real KM-Waechter rule, the same code the nightly report uses.
        car = {"id": row.car_id, "odometer": row.odometer_km,
               "last_service_km": row.odometer_km - row.km_since_service}
        cars.append({
            "id": row.car_id,
            "risk": float(row.risk),
            "km_since_service": int(row.km_since_service),
            "avg_daily_km": int(row.avg_daily_km),
            "load_factor": float(row.load_factor),
            "wear_percent": round(wear_percent(row.km_since_service, SERVICE_INTERVAL_KM), 1),
            "rule_flag": bool(needs_service(car)),
            "broke_down": bool(row.broke_down),
        })
    for rank, car in enumerate(cars, start=1):
        car["rank"] = rank

    flagged = [c for c in cars if c["rule_flag"]]
    broke = [c for c in cars if c["broke_down"]]
    top = cars[:len(flagged)]
    missed = [c for c in broke if not c["rule_flag"]]
    scorecard = {
        "interval_km": SERVICE_INTERVAL_KM,
        "warn_percent": WARN_AT_PERCENT,
        "cars": len(cars),
        "breakdowns": len(broke),
        "rule_flagged": len(flagged),
        "rule_caught": sum(c["broke_down"] for c in flagged),
        "radar_caught": sum(c["broke_down"] for c in top),
        "missed_by_rule": len(missed),
        "missed_caught_by_radar": sum(1 for c in missed if c["rank"] <= len(top)),
    }
    factors = [
        {"name": name, "ok_avg": float(row["ok_avg"]), "broke_avg": float(row["broke_avg"]),
         "correlation": float(row["correlation"]),
         "used": bool(row["correlation"] > analyze.MIN_CORRELATION)}
        for name, row in comparison.iterrows()
    ]
    return {"cars": cars, "factors": factors, "scorecard": scorecard}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/api/cars":
            self._send(200, "application/json", json.dumps(build_payload()).encode())
        elif self.path in ("/", "/index.html") and (HERE / "radar.html").exists():
            self._send(200, "text/html; charset=utf-8", (HERE / "radar.html").read_bytes())
        else:
            self._send(404, "text/plain", b"Not found")

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        pass                                    # keep the console quiet for the demo


if __name__ == "__main__":
    print(f"Breakdown Radar running: http://{HOST}:{PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
