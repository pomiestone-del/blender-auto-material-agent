from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
import sys

from .models import LogEntry


class Logger:
    LOG_FORMAT = "[BlenderAutoMaterial] [{level}] {obj_name}: {message}"

    def __init__(self, log_file: str | None = None):
        self._entries: list[LogEntry] = []
        self._log_file = Path(log_file) if log_file else None

    def _emit(self, level: str, obj_name: str, message: str) -> None:
        entry = LogEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            level=level,  # type: ignore[arg-type]
            obj_name=obj_name,
            message=message,
        )
        self._entries.append(entry)
        line = self.LOG_FORMAT.format(level=level, obj_name=obj_name, message=message)
        stream = sys.stderr if level == "ERROR" else sys.stdout
        stream.write(line + "\n")
        stream.flush()
        if self._log_file:
            self._log_file.parent.mkdir(parents=True, exist_ok=True)
            with self._log_file.open("a", encoding="utf-8") as f:
                f.write(line + "\n")

    def info(self, obj_name: str, message: str) -> None:
        self._emit("INFO", obj_name, message)

    def warn(self, obj_name: str, message: str) -> None:
        self._emit("WARN", obj_name, message)

    def error(self, obj_name: str, message: str) -> None:
        self._emit("ERROR", obj_name, message)

    def export_to_file(self, path: str) -> None:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8") as f:
            for entry in self._entries:
                line = self.LOG_FORMAT.format(level=entry.level, obj_name=entry.obj_name, message=entry.message)
                f.write(line + "\n")

    def get_entries(self) -> list[LogEntry]:
        return [LogEntry(**asdict(e)) for e in self._entries]
