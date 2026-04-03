from __future__ import annotations

import json
from pathlib import Path

from .errors import RuleFormatError
from .models import MaterialRule


def load_rule(path: str) -> MaterialRule:
    file = Path(path)
    if not file.exists():
        raise RuleFormatError(f"Rule file does not exist: {path}")
    with file.open("r", encoding="utf-8") as f:
        data = json.load(f)
    try:
        return MaterialRule.from_dict(data)
    except KeyError as exc:
        raise RuleFormatError(f"Invalid rule JSON, missing field: {exc}") from exc


def save_rule(rule: MaterialRule, path: str) -> None:
    file = Path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open("w", encoding="utf-8") as f:
        json.dump(rule.to_dict(), f, ensure_ascii=False, indent=2)
