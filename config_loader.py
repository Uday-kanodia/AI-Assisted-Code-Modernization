# config_loader.py
"""Reads settings.cfg (hand-rolled key = value format)."""

import warnings

SETTINGS_FILE = "settings.cfg"

KNOWN_KEYS = [
    "service_interval_km",
    "warn_at_percent",
    "report_title",
    "history_file",
    "log_file",
    "mileage_unit",
]


def load_settings(path: str | None = None) -> dict[str, str]:
    """Load settings from path (default settings.cfg); all values stay strings."""
    if path is None:
        path = SETTINGS_FILE
    settings = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line == "" or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)     # split once: values may contain "="
            key = key.strip()
            if key in KNOWN_KEYS:
                settings[key] = value.strip()
            else:
                warnings.warn(f"{path}: unknown setting '{key}' ignored (typo?)")
    return settings


def get_int(settings: dict[str, str], key: str, fallback: int) -> int:
    """Return settings[key] as int; fallback if missing, ValueError if not a number."""
    if key not in settings:
        return fallback
    try:
        return int(settings[key])
    except ValueError:
        raise ValueError(f"setting '{key}' must be a whole number, got '{settings[key]}'") from None


def get_setting(settings: dict[str, str], key: str, fallback: str = "") -> str:
    """Return settings[key], or fallback if it is missing."""
    return settings.get(key, fallback)
