# analyze.py
# SUMMARY: Breakdown risk is driven by km since the last service (breakdown cars average ~11,700 km vs ~7,300),
# then by heavy daily use (160 vs 131 km/day) and load factor (0.60 vs 0.51). Total mileage and age do NOT
# separate the groups (odometer 53,448 vs 53,302 km; age 5.88 vs 5.89 yrs), so they get no weight in the score.
#
# Make KM-Waechter smarter. The 80% rule only warns you once a car is nearly worn. Here we find which
# cars are most likely to break down SOON, from their history, and rank them by risk, so the fleet team
# fixes the risky ones first.
#
# fleet_history.csv has one row per car (120 of them) and a "broke_down" column (1 = it later broke down).
# Caveat: 120 cars and 26 breakdowns is a small sample. This is a signal, not proof.

from pathlib import Path

import pandas as pd

from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT

FEATURES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
MIN_CORRELATION = 0.15          # a column needs at least this link to breakdowns to count
RULE_KM = SERVICE_INTERVAL_KM * WARN_AT_PERCENT / 100   # km since service at which the 80% rule flags a car


def load_history(path: str | Path = "fleet_history.csv") -> pd.DataFrame:
    """Load the labelled fleet history (one row per car)."""
    return pd.read_csv(Path(path))


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Per column: average for cars that did / did not break down, and the correlation."""
    means = df.groupby("broke_down")[FEATURES].mean().T
    means.columns = ["ok_avg", "broke_avg"]
    means["difference_%"] = (means["broke_avg"] / means["ok_avg"] - 1) * 100
    means["correlation"] = df[FEATURES].corrwith(df["broke_down"])
    return means.round(3)


def risk_scores(df: pd.DataFrame, comparison: pd.DataFrame) -> pd.Series:
    """Risk 0-100: columns that separate the groups, ranked 0-1 and weighted by their correlation."""
    useful = comparison[comparison["correlation"] > MIN_CORRELATION]["correlation"]
    ranks = df[useful.index].rank(pct=True)
    raw = (ranks * (useful / useful.sum())).sum(axis=1)
    return ((raw - raw.min()) / (raw.max() - raw.min()) * 100).round(1)


def main() -> None:
    df = load_history()
    comparison = compare_groups(df)
    print("Cars that broke down vs cars that did not (does the column separate them?)")
    print(comparison.to_string())

    useful = comparison[comparison["correlation"] > MIN_CORRELATION]
    print(f"\nColumns used in the score: {', '.join(useful.index)}")
    print(f"Ignored (no link to breakdowns): {', '.join(comparison.index.difference(useful.index))}")

    df["risk"] = risk_scores(df, comparison)
    df["rule_flags"] = df["km_since_service"] >= RULE_KM
    ranked = df.sort_values("risk", ascending=False)

    # Honest check: how does the risk ranking compare with the plain 80% rule?
    broke = df[df["broke_down"] == 1]
    missed = broke[~broke["rule_flags"]]
    top = ranked.head(len(df[df["rule_flags"]]))
    print(f"\n80% rule: flags {df['rule_flags'].sum()} cars, catches {int(broke['rule_flags'].sum())} of {len(broke)} breakdowns")
    print(f"Risk top {len(top)}: catches {int(top['broke_down'].sum())} of {len(broke)} breakdowns")
    print(f"Breakdowns the 80% rule would NOT flag: {len(missed)}; "
          f"{int(top.loc[missed.index.intersection(top.index), 'broke_down'].sum())} of them are in the risk top {len(top)}")

    print("\nCars ranked by breakdown risk, highest first (top 20)")
    columns = ["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor", "rule_flags", "broke_down"]
    print(ranked[columns].head(20).to_string(index=False))


if __name__ == "__main__":
    main()
