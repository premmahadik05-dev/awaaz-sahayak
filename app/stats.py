"""Anonymous, in-memory usage counters for the impact dashboard.

No text, IP address or personal detail is stored: only counts. Counters reset when
the server restarts; set STATS_FILE to persist them to a JSON file.
"""
from __future__ import annotations

import json
import os
import threading
import time
from collections import Counter
from pathlib import Path

_LOCK = threading.Lock()
_FILE = os.getenv("STATS_FILE")


def _blank() -> dict:
    return {"started": time.time(), "queries": 0, "matched": 0, "no_match": 0, "follow_ups": 0,
            "by_lang": {}, "by_scheme": {}, "by_need": {}, "feedback": {"up": 0, "down": 0}}


def _load() -> dict:
    if _FILE and Path(_FILE).exists():
        try:
            return json.loads(Path(_FILE).read_text())
        except Exception:
            pass
    return _blank()


_S = _load()


def _save() -> None:
    if _FILE:
        try:
            Path(_FILE).write_text(json.dumps(_S))
        except Exception:
            pass


def _inc(d: dict, k: str, n: int = 1) -> None:
    d[k] = d.get(k, 0) + n


def record_query(lang: str, result: dict) -> None:
    with _LOCK:
        _S["queries"] += 1
        _inc(_S["by_lang"], lang)
        ids = [s["id"] for s in result["schemes"]]
        if ids:
            _S["matched"] += 1
        else:
            _S["no_match"] += 1
        if result.get("follow_up"):
            _S["follow_ups"] += 1
        for i in ids:
            _inc(_S["by_scheme"], i)
        p = result["profile"]
        for need in ("farmer", "senior", "pregnant", "artisan", "girl_child", "poor"):
            if p.get(need):
                _inc(_S["by_need"], need)
        _save()


def record_feedback(helpful: bool) -> None:
    with _LOCK:
        _S["feedback"]["up" if helpful else "down"] += 1
        _save()


def snapshot() -> dict:
    with _LOCK:
        s = json.loads(json.dumps(_S))
    q = s["queries"] or 1
    fb = s["feedback"]["up"] + s["feedback"]["down"]
    s["match_rate"] = round(100 * s["matched"] / q, 1) if s["queries"] else None
    s["helpful_rate"] = round(100 * s["feedback"]["up"] / fb, 1) if fb else None
    s["top_schemes"] = Counter(s["by_scheme"]).most_common(6)
    s["uptime_hours"] = round((time.time() - s["started"]) / 3600, 1)
    return s
