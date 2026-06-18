from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from .json_tools import dumps_pretty


class LogBook:
    def __init__(self, run_dir: Path):
        self.run_dir = run_dir
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.events_path = self.run_dir / "log_events.jsonl"
        self.readable_path = self.run_dir / "log_readable.md"
        self.state_path = self.run_dir / "state.json"

    def event(self, phase: str, payload: Dict[str, Any]) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "phase": phase,
            "payload": payload,
        }
        with self.events_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        with self.readable_path.open("a", encoding="utf-8") as handle:
            handle.write(f"\n## {entry['timestamp']} - {phase}\n\n")
            handle.write("```json\n")
            handle.write(dumps_pretty(payload))
            handle.write("\n```\n")

    def state(self, payload: Dict[str, Any]) -> None:
        self.state_path.write_text(dumps_pretty(payload), encoding="utf-8")
