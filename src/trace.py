"""Execution trace / tool log. It records what the agent did.

Secrets are hidden: API keys are replaced with ***.
"""

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

KEY_PATTERN = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")


def redact(value):
    """Return a copy of value where secret keys are replaced with ***."""
    if isinstance(value, str):
        text = KEY_PATTERN.sub("***", value)
        secret = os.environ.get("LLM_API_KEY", "")
        if len(secret) >= 8:
            text = text.replace(secret, "***")
        return text
    if isinstance(value, dict):
        return {str(key): redact(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    return value


class Trace:
    """A list of events. Each event has a time, a type and some details."""

    def __init__(self, goal=None):
        self.goal = goal
        self.events = []

    def log_trace(self, event_type, **details):
        event = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "type": event_type}
        event.update(redact(details))
        self.events.append(event)
        return event

    def save(self, path):
        """Write the trace to a JSON file and return the path."""
        file_path = Path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(json.dumps({"goal": self.goal, "events": self.events}, indent=2), encoding="utf-8")
        return str(file_path)
