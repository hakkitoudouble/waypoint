"""Great One counter: harvested animals of a species, and how many since the last GO.

The source is ``hunting_log_adf`` — the same 20-entry harvest history ``cotw/harvest.py``
parses for the history and the fur lookup. Every new harvest of the species being
counted is one kill; a Great One ("Fabled" in game) is either

* **detected**: its score passes the species' ``diamond_max`` ceiling (the highest score a
  normal diamond can reach) — ``medal_thresholds.json`` carries it for 79 species, the
  three Texas newcomers included;
* **marked by the user**: the grade is not stored in the save, so the automatic rule is a
  heuristic (the same conclusion KillFarm Lite reached, which keeps a manual "my last kill
  was a Great One" action next to its automatic one).

The state lives in ``%LOCALAPPDATA%\\Waypoint\\greatone.json``: it survives a restart and
an update, and nothing in the save is ever written.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import harvest as harvest_module
from . import paths

STATE_FILE = "greatone.json"
THRESHOLDS_FILE = "medal_thresholds.json"
GO_SPECIES_FILE = "great_one_species.json"
#: the grades shown as badges under the counter (KillFarm shows the same six)
GRADES = ("none", "bronze", "silver", "gold", "diamond", "great")
#: how many harvest keys and undo events to remember per species
SEEN_LIMIT = 200
EVENT_LIMIT = 200


def _thresholds() -> dict[str, dict[str, Any]]:
    path = paths.resource_dir("cotw/data") / THRESHOLDS_FILE
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {name: entry for name, entry in raw.items()
            if isinstance(entry, dict) and "diamond" in entry}


def go_species(reserve: int | None) -> list[str]:
    """The species that can be a Great One (Fabled) on this reserve."""
    if reserve is None:
        return []
    path = paths.resource_dir("cotw/data") / GO_SPECIES_FILE
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    reserves = raw.get("reserves") if isinstance(raw, dict) else None
    if not isinstance(reserves, dict):
        return []
    names = reserves.get(str(int(reserve)))
    return [str(name) for name in names] if isinstance(names, list) else []


def grade_of(species: str, score: float | None) -> str:
    """The grade (badge) of a harvest, from the species' thresholds."""
    if score is None:
        return "none"
    entry = _thresholds().get(species) or {}
    ceiling = entry.get("diamond_max")
    if isinstance(ceiling, (int, float)) and float(score) > float(ceiling):
        return "great"
    for name in ("diamond", "gold", "silver", "bronze"):
        value = entry.get(name)
        if isinstance(value, (int, float)) and float(score) >= float(value):
            return name
    return "none"


def go_ceiling(species: str) -> float | None:
    """The score above which a harvest is a Great One for this species, if known."""
    entry = _thresholds().get(species) or {}
    ceiling = entry.get("diamond_max")
    return float(ceiling) if isinstance(ceiling, (int, float)) else None


def is_great(species: str, score: float | None) -> bool:
    ceiling = go_ceiling(species)
    if ceiling is None or score is None:
        return False
    return float(score) > ceiling


def harvest_key(entry: harvest_module.Harvest) -> str:
    score = "?" if entry.score is None else f"{entry.score:.2f}"
    return f"{entry.timestamp or 0}:{score}"


def _empty_entry() -> dict[str, Any]:
    return {"count": 0, "since_go": 0, "go_total": 0, "last_go": None,
            "grades": {name: 0 for name in GRADES},
            "seen": [], "events": []}


class GreatOneCounter:
    """Per-species counters, persisted in the writable state directory."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path is not None else paths.data_file(STATE_FILE)
        self.data: dict[str, Any] = {"active": None, "species": {}}
        self.load()

    # -- persistence --------------------------------------------------------------
    def load(self) -> None:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if not isinstance(raw, dict):
            return
        species = raw.get("species")
        self.data = {
            "active": raw.get("active") if isinstance(raw.get("active"), str) else None,
            "species": species if isinstance(species, dict) else {},
        }

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False),
                                 encoding="utf-8")
        except OSError:
            pass

    # -- state --------------------------------------------------------------------
    def entry(self, species: str | None = None) -> dict[str, Any]:
        name = species or self.data.get("active")
        if not name:
            return _empty_entry()
        bucket = self.data["species"].setdefault(name, _empty_entry())
        for key, value in _empty_entry().items():
            bucket.setdefault(key, value)
        return bucket

    def active(self) -> str | None:
        return self.data.get("active")

    def state(self) -> dict[str, Any]:
        active = self.active()
        species = {}
        for name, bucket in self.data["species"].items():
            row = _empty_entry()
            row.update(bucket)
            # the event log is internal history; the UI only needs the numbers
            row.pop("events", None)
            row.pop("seen", None)
            row["go_ceiling"] = go_ceiling(name)
            species[name] = row
        return {
            "active": active,
            "species": species,
            "counters": self.entry(active) if active else _empty_entry(),
            "go_ceiling": go_ceiling(active) if active else None,
        }

    # -- actions ------------------------------------------------------------------
    def set_active(self, species: str) -> dict[str, Any]:
        self.data["active"] = species
        self.entry(species)
        self.save()
        return self.state()

    def add_kill(self, species: str | None = None, score: float | None = None,
                 key: str | None = None) -> dict[str, Any]:
        name = species or self.active()
        if not name:
            return self.state()
        bucket = self.entry(name)
        bucket["count"] += 1
        bucket["since_go"] += 1
        grade = grade_of(name, score)
        bucket["grades"][grade] = bucket["grades"].get(grade, 0) + 1
        if key and key not in bucket["seen"]:
            bucket["seen"].append(key)
        if score is not None and is_great(name, score):
            event = self._apply_go(bucket, key, bucket["since_go"] - 1)
        else:
            event = {"kind": "kill", "key": key, "grade": grade}
        bucket["events"].append(event)
        del bucket["events"][:-EVENT_LIMIT]
        del bucket["seen"][:-SEEN_LIMIT]
        self.save()
        return self.state()

    def _apply_go(self, bucket: dict[str, Any], key: str | None,
                  prev_since: int, manual: bool = False) -> dict[str, Any]:
        """A Great One: reset the streak and remember what it replaced.

        ``manual`` marks "the last kill was a GO": that kill was already counted, so
        undoing it must restore the streak without removing a kill.
        """
        event = {"kind": "great", "key": key, "manual": manual,
                 "prev_since": prev_since, "prev_last_go": bucket["last_go"]}
        bucket["go_total"] += 1
        bucket["since_go"] = 0
        bucket["last_go"] = bucket["count"]
        return event

    def mark_go(self, species: str | None = None) -> dict[str, Any]:
        name = species or self.active()
        if not name:
            return self.state()
        bucket = self.entry(name)
        bucket["events"].append(self._apply_go(bucket, None, bucket["since_go"], manual=True))
        del bucket["events"][:-EVENT_LIMIT]
        self.save()
        return self.state()

    def decrement(self, species: str | None = None) -> dict[str, Any]:
        name = species or self.active()
        if not name:
            return self.state()
        bucket = self.entry(name)
        if bucket["count"] > 0:
            bucket["count"] -= 1
            if bucket["since_go"] > 0:
                bucket["since_go"] -= 1
            if bucket["events"]:
                bucket["events"].pop()
        self.save()
        return self.state()

    def undo(self, species: str | None = None) -> dict[str, Any]:
        """Reverse the last event: a kill, or a Great One (with the streak it reset)."""
        name = species or self.active()
        if not name:
            return self.state()
        bucket = self.entry(name)
        if not bucket["events"]:
            return self.state()
        event = bucket["events"].pop()
        grade = event.get("grade")
        if grade and bucket.get("grades", {}).get(grade):
            bucket["grades"][grade] = max(0, bucket["grades"][grade] - 1)
        if event.get("kind") == "great":
            bucket["go_total"] = max(0, bucket["go_total"] - 1)
            bucket["since_go"] = max(0, int(event.get("prev_since", bucket["since_go"])))
            bucket["last_go"] = event.get("prev_last_go")
            if not event.get("manual"):
                bucket["count"] = max(0, bucket["count"] - 1)
        else:
            bucket["count"] = max(0, bucket["count"] - 1)
            bucket["since_go"] = max(0, bucket["since_go"] - 1)
        self.save()
        return self.state()

    def reset(self, species: str | None = None) -> dict[str, Any]:
        name = species or self.active()
        if not name:
            return self.state()
        bucket = self.entry(name)
        bucket.update(count=0, since_go=0, go_total=0, last_go=None, events=[])
        self.save()
        return self.state()

    # -- harvest sync -------------------------------------------------------------
    def sync(self, save_dir: str | Path) -> dict[str, Any]:
        """Count the harvests of the active species that appeared since the last call."""
        name = self.active()
        if not name:
            return self.state()
        try:
            entries = harvest_module.read_harvests(save_dir)
        except Exception:  # noqa: BLE001 - a bad save must not break the widget
            return self.state()
        bucket = self.entry(name)
        changed = False
        for entry in sorted(entries, key=lambda item: item.timestamp or 0):
            if entry.species != name:
                continue
            key = harvest_key(entry)
            if key in bucket["seen"]:
                continue
            bucket["seen"].append(key)
            bucket["count"] += 1
            bucket["since_go"] += 1
            grade = grade_of(name, entry.score)
            bucket["grades"][grade] = bucket["grades"].get(grade, 0) + 1
            if is_great(name, entry.score):
                bucket["events"].append(self._apply_go(bucket, key, bucket["since_go"] - 1))
            else:
                bucket["events"].append({"kind": "kill", "key": key, "grade": grade})
            changed = True
        if changed:
            del bucket["events"][:-EVENT_LIMIT]
            del bucket["seen"][:-SEEN_LIMIT]
            self.save()
        return self.state()
