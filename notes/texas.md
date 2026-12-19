# Texas Hunting Reserve (slot 22) and KillFarm Lite 2.2

## What the game wrote

`animal_population_22` appeared on 2026-12-08 with 16 populations. Ten of them were
already in `species_hashes.json`. Six codes were new:

| NameHashId | animals | score min / median / max | weight kg min / max | resolved as |
|---|---|---|---|---|
| `0x4788FA31` | 211 | 0.0 / 0.0 / 455.9 | 113.2 / 214.0 | **Pere David's Deer** (new) |
| `0xB1EDAE05` | 182 | 281.3 / 349.3 / 441.8 | 433.2 / 661.4 | **Ankole Watusi** (new) |
| `0xBB3667F2` | 168 | 96.3 / 120.7 / 157.0 | 100.1 / 205.1 | **Scimitar Horned Oryx** (new) |
| `0x515D01C1` | 171 | 9.4 / 56.1 / 156.5 | 36.2 / 205.0 | **Feral Pig** (alternate code) |
| `0xBE4B71CC` | 312 | 55.2 / 74.5 / 195.2 | 38.0 / 116.1 | **Desert Bighorn Sheep** (alternate code) |
| `0xFC491917` | 179 | 0.0 / 0.0 / 236.8 | 42.5 / 92.4 | **Whitetail Deer** (alternate code) |

How the pairing was established (`work/pair_texas_species.py`): the save stores `Score`
and `Weight` per animal. Compared with the species records of the APS binary
(`cotw/data/species_stats.json`, `triple_0x1C` = silver/gold/diamond):

* Whitetail Deer triple `[112, 193.7, 255]`, weight series max 94.9 → the population
  scoring up to 236.8 with weights 42–92 kg is Whitetail Deer.
* Desert Bighorn Sheep triple `[84.1, 148.6, 196.9]`, weight series max 117 → the
  population scoring up to 195.2 with weights 38–116 kg is Desert Bighorn Sheep.
* Feral Pig triple `[37.5, 98.5, 144.2]`, weight series max 188 → scores up to 156.5,
  weights up to 205 kg.
* The three new species: their diamond thresholds and max weights come from
  KillFarm Lite 2.2 (`data/especes.json`), which read them from the 08/12/2026 game
  files (`Oryx: silver 108.36 / gold 134.77 / diamond 154.58 / max 161.18 / 210 kg`;
  `Watusi: 328.45 / 409.89 / 470.98 / 491.34 / 730 kg`; `Pere David: 169.2 / 315.49 /
  425.21 / 461.79 / 214 kg`). The observed populations match those ranges almost exactly
  (214 kg vs 214 declared, 205 vs 210, 157 vs 154.58).

The three "alternate" codes are the known Avalanche pattern: one species can carry
several `NameHashId`s (Red Deer already had two). Attached to the existing records in
`species_stats.json` (`hashes` + `hashesSeenInSaves`).

Still missing for a complete Texas entry: the map image (`MapTexas_bw.png`), the species
icons (Placeholder until they exist), the bronze thresholds (not published), and the
world bounds (fitted from the player's own need zones, like every other reserve).

## KillFarm Lite 2.2 (PyInstaller, Python 3.14) — how it counts Great Ones

Extracted with `pyinstxtractor` run under Python 3.14 (`work/tools/pyinstxtractor.py`),
then inspected with `dis` (`work/inspect_killfarm_bytecode.py`). Modules of interest in
the PYZ:

* `kill_detector.pyc` — polls `hunting_log_adf` every 0.5 s (`poll_seconds`), calls
  `read_harvests` (the same 20-entry `HarvestHistory` list Waypoint already parses in
  `cotw/harvest.py`), keys new entries by `Timestamp`, merges shot details from
  `trophy_lodges_adf` (`LastHarvest`) via `_last_harvest`, and emits `{"type": "kill"}`.
  It also reads `thp_player_profile_adf` for the weapon kill totals (to show "beasts
  killed but not picked up" = profile kills − harvested).
* `farms.pyc` — the counter state. Per species (actually per farm = species + reserve):
  `count`, `since_go`, `go_total`, `grades`, `last_go`, `total`. `add_kill`,
  `mark_go` (`since_go = 0`, `go_total += 1`, `last_go = count`), `undo` (pops the last
  event, including a `mark_go`), `remove_one`, `set_numbers`. Persisted in a JSON file
  next to the app's farms (`save`, `sync`).
* `gamedata.pyc` — species thresholds + `medal(sp, score, reserve)` and
  `level_from_weight(en, weight, great)` ("niveau 1..9, Great One = 10"), `badge(grade)`
  with `badge_great_one.png`.
* `referentiel.pyc` — species lookup. **The species code in `hunting_log_adf` is the
  Jenkins lookup3 hash of `animal_<key>_name`** (`hashlittle`, e.g. `roedeer` →
  `animal_roedeer_name`); it builds every known code from the species names plus an
  alias table, and can learn an unknown code from the user (`especes_apprenties.json`).
  I verified the function against the lookup3 reference vectors
  (`"" → 0xdeadbeef`, `"Four score and seven years ago" → 0x17770551`); it does **not**
  reproduce Waypoint's `NameHashId` table, which is a different Avalanche hash family.
* `main.pyc` (`killfarm_lite.pyc`) — Tk window, mini menu, OBS/TikTok bar (small HTTP
  server on 127.0.0.1), auto label "🏆 GREAT ONE ! Compteur remis à 0." when
  `journal_to_grade` returns the `great` grade, plus the manual "Mon dernier kill était
  un Great One" action (the auto-grade is not always right).

Adaptation for Waypoint: reuse `cotw/harvest.py` (same source), keep the per-species
state in `%LOCALAPPDATA%\Waypoint\greatone.json`, expose it through a small endpoint and
a sidebar widget ("kills", "since last GO", "GO total", +1 / undo / "was a Great One"),
and detect a Great One either automatically when the score exceeds the species' diamond
max / GO level, or by the user's mark.
