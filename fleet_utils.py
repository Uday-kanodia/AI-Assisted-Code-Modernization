# fleet_utils.py
"""Small formatting and conversion helpers for the fleet report."""

MILES_PER_KM = 0.621371


def km_to_miles(km: float) -> float:
    """Convert kilometres to miles (used by the nightly UK partner report)."""
    return km * MILES_PER_KM


def format_number(value: float) -> str:
    """Format a number with one decimal place."""
    return f"{value:.1f}"


def format_percent(value: float) -> str:
    """Format a percentage with one decimal place, e.g. 99.7 -> '99.7%'."""
    return f"{value:.1f}%"


def mean(values: list[float]) -> float:
    """Return the average of values; raise ValueError if there are none."""
    if not values:
        raise ValueError("mean() of an empty list")
    return sum(values) / len(values)
