#!/usr/bin/env python3
"""The Great One counter: counting, auto detection, manual mark, undo, persistence.

Run:  python tools/verify_greatone.py

Hermetic: the harvest list is injected, the state file lives in a temporary directory.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cotw import greatone, harvest  # noqa: E402

RESULTS: list[bool] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + name + (("   " + str(detail)) if detail else ""))


def main() -> int:
    species = "Whitetail Deer"          # diamond_max 275.5
    ceiling = greatone.go_ceiling(species)
    check("the species has a diamond ceiling", ceiling is not None, str(ceiling))
    check("a score under the ceiling is not a Great One", not greatone.is_great(species, 250.0))
    check("a score above it is", greatone.is_great(species, (ceiling or 0) + 1.0))
    check("a species without a ceiling never auto-detects", not greatone.is_great("???", 9999.0))

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "greatone.json"

        counter = greatone.GreatOneCounter(path)
        check("a fresh counter has no active species", counter.active() is None)
        counter.set_active(species)
        counter.add_kill()
        counter.add_kill()
        state = counter.state()
        check("two kills are counted", state["counters"]["count"] == 2, str(state["counters"]))
        check("the streak follows", state["counters"]["since_go"] == 2)

        counter.mark_go()
        state = counter.state()
        check("a manual Great One resets the streak", state["counters"]["since_go"] == 0)
        check("and adds one Great One", state["counters"]["go_total"] == 1)
        check("and remembers where it fell", state["counters"]["last_go"] == 2)

        counter.undo()
        state = counter.state()
        check("undo restores the streak", state["counters"]["since_go"] == 2)
        check("undo removes the Great One", state["counters"]["go_total"] == 0)
        check("undo forgets the mark", state["counters"]["last_go"] is None)

        counter.add_kill(score=(ceiling or 0) + 5.0)
        state = counter.state()
        check("a harvest above the ceiling is a Great One by itself",
              state["counters"]["go_total"] == 1 and state["counters"]["since_go"] == 0)
        check("it is counted as a kill too", state["counters"]["count"] == 3)

        counter.add_kill()
        counter.decrement()
        check("decrement removes one kill", counter.state()["counters"]["count"] == 3)
        check("decrement never drops below zero",
              (counter.decrement(), counter.decrement(), counter.state()["counters"]["count"] >= 0)[-1])

        counter.reset()
        state = counter.state()
        check("reset clears the counters",
              state["counters"]["count"] == 0 and state["counters"]["go_total"] == 0)

        # persistence across a restart
        counter.add_kill()
        reloaded = greatone.GreatOneCounter(path)
        check("the state survives a reload",
              reloaded.state()["counters"]["count"] == 1
              and reloaded.active() == species)

        # harvest sync: injected list, idempotent
        fake = [
            harvest.Harvest(species_hash=1, species=species, score=200.0, variation_hash=0,
                            fur=None, timestamp=100),
            harvest.Harvest(species_hash=1, species=species, score=200.0, variation_hash=0,
                            fur=None, timestamp=200),
            harvest.Harvest(species_hash=2, species="Red Deer", score=300.0, variation_hash=0,
                            fur=None, timestamp=150),
            harvest.Harvest(species_hash=1, species=species, score=(ceiling or 0) + 10.0,
                            variation_hash=0, fur=None, timestamp=300),
        ]
        original = harvest.read_harvests
        harvest.read_harvests = lambda _save_dir: fake
        try:
            reloaded.reset()
            reloaded.sync(Path(tmp))
            state = reloaded.state()["counters"]
            check("sync counts only the active species", state["count"] == 3, str(state))
            check("sync detects the harvest above the ceiling",
                  state["go_total"] == 1 and state["since_go"] == 0, str(state))
            reloaded.sync(Path(tmp))
            check("a second sync does not double count",
                  reloaded.state()["counters"]["count"] == 3)
        finally:
            harvest.read_harvests = original

    print()
    if all(RESULTS):
        print("RESULT: PASS  (%d checks)" % len(RESULTS))
        return 0
    print("RESULT: FAIL  (%d of %d checks failed)"
          % (sum(1 for ok in RESULTS if not ok), len(RESULTS)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
