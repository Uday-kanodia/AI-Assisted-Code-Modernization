# analyze.py
# SUMMARY: Breakdowns are driven by km_since_service (strongest) and avg_daily_km: cars that broke down averaged 11.7k vs 7.3k km since service and 160 vs 131 km/day.
# Total mileage (odometer_km) and age_years do NOT separate the groups (identical means); load_factor only repeats avg_daily_km (r=0.88).
"""Rank the fleet by breakdown risk, using only columns that separate broken-down cars."""

import pandas as pd

HISTORY_FILE = "fleet_history.csv"
MIN_EFFECT = 0.5            # a column "separates" the groups if the gap is >= half a std. dev.
MAX_OVERLAP = 0.8           # drop a column that is this correlated with a stronger one


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Per column: mean for OK cars, mean for broken cars, and the gap in std. deviations."""
    broke = df["broke_down"] == 1
    rows = {}
    for col in df.columns.drop(["car_id", "broke_down"]):
        a, b = df.loc[broke, col], df.loc[~broke, col]
        pooled_sd = (((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(df) - 2)) ** 0.5
        rows[col] = {
            "mean_ok": b.mean(),
            "mean_broke": a.mean(),
            "effect": (a.mean() - b.mean()) / pooled_sd,
        }
    return pd.DataFrame(rows).T.sort_values("effect", key=abs, ascending=False)


def pick_factors(df: pd.DataFrame, table: pd.DataFrame) -> list[str]:
    """Strong separators only, skipping any that just repeat a stronger one."""
    chosen: list[str] = []
    for col in table.index:
        if abs(table.loc[col, "effect"]) < MIN_EFFECT:
            continue
        if any(abs(df[col].corr(df[kept])) >= MAX_OVERLAP for kept in chosen):
            continue
        chosen.append(col)
    return chosen


def risk_scores(df: pd.DataFrame, table: pd.DataFrame, factors: list[str]) -> pd.Series:
    """0-100 score: each factor ranked 0-100 across the fleet, weighted by its effect size."""
    weights = table.loc[factors, "effect"].abs()
    weights = weights / weights.sum()
    score = sum(df[col].rank(pct=True) * 100 * weights[col] for col in factors)
    return score.round(1)


def main() -> None:
    """Run the analysis and print the results."""
    df = pd.read_csv(HISTORY_FILE)
    print(f"{len(df)} cars, {int(df['broke_down'].sum())} broke down\n")

    table = compare_groups(df)
    print("Broken-down vs OK cars (effect = gap in standard deviations):")
    print(table.round(2).to_string(), "\n")

    factors = pick_factors(df, table)
    print(f"Factors used in the score: {factors}\n")

    df["risk"] = risk_scores(df, table, factors)
    top = df.sort_values("risk", ascending=False).head(10)
    print("Top 10 riskiest cars:")
    print(top[["car_id", "risk", *factors, "broke_down"]].to_string(index=False))


if __name__ == "__main__":
    main()
