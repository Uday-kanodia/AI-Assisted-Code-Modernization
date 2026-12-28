# log_util.py
"""A tiny in-memory logger that is flushed to a file at the end of a run."""

import time

LOG_LINES: list[str] = []               # global state, shared by everyone who imports this


def log(message: str) -> None:
    """Print a timestamped line and keep it for the next flush_log()."""
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{stamp}] {message}"
    LOG_LINES.append(line)
    print(line)


def flush_log(path: str) -> None:
    """Append all collected lines to the file at path, then clear them."""
    with open(path, "a") as f:
        for line in LOG_LINES:
            f.write(line + "\n")
    LOG_LINES.clear()
