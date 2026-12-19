# Changelog

## 1.0.7 — 2026-12-19

### Added

- **The Great One card shows the species' icon.** The framed 52 px icon of the species
  currently selected in the card sits left of the streak number, follows the picker and
  hides gracefully when no icon is available.

### Fixed

- **Species icon mapping.** `RM Elk` showed the placeholder although a real icon exists:
  the scanner's own record maps Rocky Mountain Elk to the Roosevelt Elk icon
  (`Rooseveltelk_frame.png`); same miss fixed for Green-Winged Teal
  (`EurasianTeal_frame.png`) and Rock Ptarmigan (`WillowPtarmigan_frame.png`).
- **Ankole Watusi, Pere David's Deer and Scimitar Horned Oryx still use the placeholder:**
  no small medallion icon exists for them — not in the game archives (only large
  `textures/ui/wildlife/codex_<key>.ddsc` illustrations, 548–572 × 272 px), nor in
  KillFarm Lite 2.2, AnimalRadar or the post-Texas Population Scanner 0.1.9.
  `notes/texas.md` lists the codex asset paths and everything that was ruled out.

## 1.0.6 — 2026-12-19

### Fixed

- **Texas map framing.** Reserve 22 had no measured georeference (the scanner table it
  came from predates the Texas update), so the map fell back to a box fitted to the
  player's own need zones — the player's marker landed at the edge instead of where they
  really stand. The box is now measured: the in-game map screenshot was aligned to
  `MapTexas_bw.png` from the lake outlines, and ten static POIs (outposts, lookouts,
  combos; Population Scanner 0.1.9 `locations.json`, a post-Texas release) plus the
  player's HUD position were matched to their map icons (least-squares similarity, RMS
  2.4 px). Box: x −12175…−2981, z 4688…13552 — the player at (−4438, 7055) now sits at
  84 % from the left and 26 % from the top, matching the in-game map.
  `tools/import_map_geo.py` refuses to overwrite reserves beyond the table's range;
  `notes/texas-georef.md` documents the method.

## 1.0.5 — 2026-12-19

### Added

- **The Texas map image.** The reserve map is a tiled texture set in the game archives
  (`textures/ui/map_reserve_22/zoom2/0..63.ddsc`, AVTX 512×512 BC1 tiles in
  `game81.arc`); the 64 tiles were composed, cropped and converted to the same
  black-and-white look as the other maps → `web/assets/maps/MapTexas_bw.png`
  (1500×1446). `work/extract_avtx.py` does any reserve in one command and
  `notes/map-extract.md` documents the format (`.tab` index, lookup3 name hashes, AVTX
  header).
- **"Show all" pill** in the animal list header when the active filters/search hide at
  least half of the reserve; one click clears them.

### Fixed

- **Only diamonds in the list.** The filter persistence used to restore every facet
  (medals, furs, zone types, gender, hide toggles, search) from the previous session: a
  "Diamond only" ticked once silently hid the rest of the reserve on every later launch.
  Only the **species** filter is remembered now; the rest starts at "all".

### Changed

- **Great One card, KillFarm-style layout**: gold top rule, full-width species picker,
  gold-framed hero block with the big streak number, stacked totals, the six grade
  badges in one row (the top grade now uses the purple Great One glyph instead of the
  unmapped key), gold "It was a Great One" button, plus a "Great One detected" badge and
  an accent frame when the streak just reset.

## 1.0.4 — 2026-12-19

### Changed

- **Great One counter: only the species that can be a Great One on the reserve being
  viewed.** The picker is filled from `cotw/data/great_one_species.json` (reserve → Fabled
  species, taken from KillFarm Lite 2.2), intersected with the reserve's roster; the
  counter switches to a valid species automatically when the reserve changes. Example:
  Texas → Fallow Deer, Scimitar Horned Oryx, Whitetail Deer.
- The counter card got the KillFarm look: a badge row (Great One / Diamond / Gold /
  Silver / Bronze / None counts per harvest grade computed from the score), a "Great One
  detected" badge and an accent border when the streak just reset.
- `/api/greatone?reserve=N` returns `go_species` for that reserve.

## 1.0.3 — 2026-12-08

### Added

- **Texas Hunting Reserve (slot 22)** — the reserve file the game wrote on 8 December
  is recognised, with its 16 species: the three newcomers (Pere David's Deer, Ankole
  Watusi, Scimitar Horned Oryx) and three alternate species codes for animals already
  in the table (Feral Pig, Desert Bighorn Sheep, Whitetail Deer). Species were paired
  by their score and weight distributions; the new species' diamond thresholds and
  weights come from KillFarm Lite 2.2. The map image and the new species' icons are not
  available yet — the interface draws a schematic grid and a placeholder icon until
  they are.
- **Great One counter** — a widget above the animal list. Pick the species you are
  farming: every new harvest in your save is counted, the card shows the kills since
  the last Great One, the harvested total and the Great Ones total. A harvest whose
  score passes the species' diamond ceiling (`medal_thresholds.json` now carries that
  ceiling for 79 species) is detected automatically; "It was a Great One" marks it by
  hand when the score does not tell, "Undo" reverses the last action, and the state is
  kept in `%LOCALAPPDATA%\Waypoint\greatone.json`. Counters survive an update.
- `/api/greatone` (GET state, POST actions: start, increment, decrement, mark-go, undo,
  reset, sync).
- The console now prints the address to open and "keep this window open" — three users
  read the black window as "the app only shows words".

### Fixed

- The source archive no longer carries a DLL (it was flagged by the host's scanner), and
  the executable can be Authenticode-signed with `build.py --sign-pfx` (see
  `SIGNING.md`; the plumbing is there, no certificate is included).

## 1.0.2 — 2026-11-06

### Fixed

- **"Sample data" and "no reserve found" on a machine that has saves.** The app searched
  `%USERPROFILE%\Documents\Avalanche Studios\COTW\Saves` and nothing else, so it found
  nothing wherever Windows redirects Documents (OneDrive, another drive) — the most
  common first-run problem. The folder is now resolved through the Windows shell
  (`SHGetKnownFolderPath`), with `OneDrive\Documents`, `OneDriveCommercial\Documents` and
  other drives as fallbacks.
- With several accounts in `Saves` (family sharing, an old account), the first one
  alphabetically used to win — it could be an account that was never played. The folder
  whose population files were written most recently is used instead.

### Added

- **A "where are my saves?" panel in the interface.** When no usable save folder is
  found, the map area shows one field, one button, the folders that were searched and a
  short "where is it" help. The path is validated (it must contain
  `animal_population_*`, or a folder that does), remembered in
  `%LOCALAPPDATA%\Waypoint\settings.json`, and survives restarts. No more command line,
  no more shortcut with an argument.
- `/api/ping` now reports the save folder, where it came from (`argument`, `saved`,
  `auto`, `none`) and the folders searched, so a report can be diagnosed from one URL.
- `/api/save-dir` (POST) applies a folder, or resets to the automatic search.

### Changed

- Error messages name the folders that were searched instead of a fixed sentence.

## 1.0.1 — 2026-11-02

### Fixed

- **The live layer died after a reserve change.** The radar kept the entity addresses it
  had discovered in the previous reserve, and the background sweep derived the "entity
  pool" region sizes from those same addresses: with none valid, it swept nothing at all,
  silently. Nothing invalidated the cache either, so the radar stayed empty until the
  server was restarted — it looked like it "only worked on Silver Ridge Peaks".
  - the sweep now falls back to the observed pool size (16 MiB) when no address is known,
    so a cold start re-discovers the whole reserve in ~10 s;
  - two consecutive scans that validate no address drop the stale set, and the cache now
    stores the game's PID, so a cache from another process is ignored;
  - discovery applies the same physical plausibility test as the live refresh
    (altitude 200–3000 m, |x| and |z| ≥ 300 m) instead of a loose one that adopted ~116
    false positives per scan.

  Measured after the fix: stale addresses noticed at t+20 s, 90 entities back at t+30 s.
- Tests no longer pin live save data: the ADF layout anchors and the population count use
  a frozen fixture (`tools/fixtures/animal_population_16`), and the UI boot takes the zone
  count from the API instead of a hard-coded number. The game rewrites that file while
  playing (4004 animals on 2026-10-30, 4006 on 2026-11-01).

## 1.0.0 — 2026-10-30

First public release. Clean-room replacement for the *Animal Population Scanner*,
built from the save format up, with a real map instead of a fixed-size window.

### Population

- Every animal in `animal_population_<N>`: species, sex, weight, trophy score,
  predicted medal (per-species thresholds) and computed fur variant + rarity.
- Filters: species (searchable), sex, medal tier, fur rarity, hide scripted animals,
  hide Great Ones. Counts follow the other filters, so a "0" always means empty.
- Virtualised list (4 000+ rows), sortable by species, weight, score, rating, medal.
- CSV export of the filtered list.

### Map

- Need zones (feed / drink / rest) placed in world metres, with their active hours and
  species, dimmed when inactive at the selected hour.
- In-game clock: the hour slider follows `playerinformation_adf` and can be taken over
  manually.
- Zoom / pan / fit, hover tooltip, legend, altitude, cursor coordinates.
- Hunting-pressure overlay (calibrated on Silver Ridge Peaks).
- Observation trails, tour planner (nearest neighbour + 2-opt), distance/bearing
  measure, per-reserve comparison for one species.

### Live layer

- Read-only memory scan: the animals currently simulated around you, with their
  distance, on the map and in a list. 500 m radius (beyond it the game freezes their
  position), phantom filter, continuous discovery.
- The page follows the reserve the game is running (`live_reserve`); opening another
  reserve explains the mismatch and links to the right one.

### Watchers and history

- Diamond / Great One alerts as soon as a new animal appears, plus a background-tab
  title flash.
- Delta: what appeared and what disappeared since the previous scan, keyed on
  `VisualVariationSeed`.
- The **5 most recent spawns per reserve** are highlighted in green in the list, and
  persisted so a restart does not lose them.
- Daily population history per reserve (total, diamonds, golds).
- Proximity alert (120 m, five-minute cooldown per animal).

### Interface

- French (reference) and English, switchable, with the whole table in `web/i18n.js`.
- Dark/light theme, responsive layout (three columns down to a phone-sized single map
  with bottom sheets), keyboard shortcuts (`+`/`-`/`0`/`f`), reduced-motion support.

### Packaging

- Portable Windows build (`Waypoint.exe`, no Python required), PyInstaller onedir.
- State (history, recent spawns, radar cache) in `%LOCALAPPDATA%\Waypoint`.
