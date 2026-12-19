# Texas (reserve 22) georeference

`cotw/data/map_geo.json` entry for slot 22, applied to `web/assets/maps/MapTexas_bw.png`
(1500 x 1446):

```json
"22": {
  "min_x": -12175.16, "max_x": -2980.55,
  "min_z": 4688.08, "max_z": 13551.69,
  "flip_z": false,
  "pixel_size": [1500, 1446],
  "source": "calibrated: in-game map screenshot (2730x1536) aligned to MapTexas_bw.png; 10 static POIs (outposts/lookouts/combos, Population Scanner 0.1.9 locations.json) + player HUD (-4438.398, 7055.098) matched to their map icons; least-squares similarity, RMS 2.4 px",
  "confidence": "measured"
}
```

Span 9194.61 x 8863.61 m; **0.163139 px/m** on the 1500 px map (scanner-equivalent
`scale = 800/span_x = 0.087007`).  `flip_z` is false: z grows downward on the map, like
the other measured reserves.

## Why not the scanner table

`tools/import_map_geo.py` reads the 1.2.15.1 `AnimalPopulationScanner.exe` (recovered from
the Recycle Bin; the old Downloads path is gone).  Its unchanged table at 0xAE240 has
valid entries only for 0..21; row 22 is `(0, 0, 2.15)`, i.e. a placeholder, and rows 23+
are zero.  The importer now refuses indices > 21 so it cannot overwrite this entry.

A Texas-aware **Animal Population Scanner 1.2.16.0-beta** (updated 2026-12-17) exists
(Nexus mod 41, mirrored on mod.3dmgame.com/mod/262924), but the mirror's 7z download
returned 404 and Nexus is behind Cloudflare, so its table could not be read.  If a copy
shows up, re-check its table offset before trusting it.

## How the box was measured

The in-game map (2730x1536 screenshot) draws the same reserve map art as our
`MapTexas_bw.png`.  Matching the terrain lakes gives the art transform:

```
screen_x = 558.33 + 0.81810 * u        screen_y = 238.67 + 0.81624 * v
```

`u,v` are `MapTexas_bw.png` pixels.  The three lake centroids fit this to ~1 px.

The anchor points are the **static POI world coordinates** for reserve 22 in the
Population Scanner 0.1.9 data (`popscan/data/locations.json`, shipped in
`PopulationScannerSetup-0.1.9.exe`, GitHub
`benbushman98/cotw-pop-scanner-releases`, 2026-12-15 — the update is post-Texas).  That
file lists for 22: 3 outposts, 3 lookouts and 6 combos with world `(x, z)`.  Ten of those
POIs appear in the screenshot as the white discovered icons and the green binocular
undiscovered icons:

| POI | world (x, z) | map px (u, v) | residual |
|---|---|---|---|
| combo J | -6180.5, 6875.5 | 976.8, 355.7 | 1.6 px |
| outpost C | -5500.5, 8125.0 | 1084.5, 563.7 | 5.3 px |
| lookout E | -6265.5, 9230.0 | 964.1, 741.0 | 0.0 px |
| outpost B | -7124.0, 11049.0 | 824.1, 1038.0 | 0.3 px |
| lookout D | -7158.0, 11329.5 | 818.3, 1083.5 | 0.2 px |
| combo H | -9657.0, 8652.0 | 411.9, 647.3 | 1.3 px |
| combo G | -10566.5, 11627.0 | 263.2, 1132.2 | 0.8 px |
| combo I | -9903.5, 5379.5 | 371.5, 112.1 | 1.1 px |
| combo K | -4132.0, 9391.5 | 1311.7, 767.8 | 0.7 px |
| lookout F | -5211.5, 11083.0 | 1134.9, 1042.9 | 1.2 px |
| player | -4438.398, 7055.098 | 1266.7, 383.7 | 5.2 px |

A least-squares similarity with **one** scale and one translation (`u = a + s*x`,
`v = b + s*z`, no rotation, `flip_z=false`) over the 10 POIs + the player gives
`s = 0.16313890 px/m`, origin `(-12175.16, 4688.08)` and RMS 2.40 px.  The values in
`map_geo.json` are rounded to 2 decimals.

The POI check is what fixed the scale: a 5-POI fit and the 10-POI fit agree to 0.1 % and
the player alone (one point) cannot determine a scale.

### Which icon is the player?

The **white circle with the direction triangle** at screenshot (1594.9, 551.9) is the
player location marker.  Under the fitted box the HUD position `(-4438.398, 7055.098)`
lands at map (1262.2, 386.2), i.e. normalised (0.841, 0.267): right side, 27 % from the
top — 5 px from that white marker.

The **orange teardrop pin** at (1672.5, 553.0) is *not* the player; it is a waypoint.
It maps to about world (-3827, 7049), next to combo L (-3877.0, 7003.0) in the POI
file, and the orange pin sits on top of an icon there.  Do not calibrate against the
orange pin.

## Checks

The save (root `found_need_zones_adf`, reads live and changed while this was being
measured: 16 zones when the task was written, 19 now) has all 19 reserve-22 zones inside:

* `u` 560.7 .. 1255.1 px -> normalised 0.374 .. 0.837
* `v` 366.1 .. 1235.3 px -> normalised 0.253 .. 0.854
* player map px (1262.2, 386.2) -> normalised (0.841, 0.267)

The overlay used to check this is `work/texas_georef_check.png` (cyan = all 12 POIs
projected, coloured rings = the 19 save zones, red = player, orange = waypoint).

The green `?` circles in the screenshot are **not** the save's need zones: registering
the save's zone list to them (similarity, arbitrary rotation/reflection) matches at most
4 of 10 icons, and no subset of the 19 fits.  They are probably game-side undiscovered
hint zones, not the discovered zones in `found_need_zones_adf`.  They were therefore not
used as anchors.

## Files

* `cotw/data/map_geo.json` — new `"22"` entry (only that entry changed)
* `tools/import_map_geo.py` — finds the recovered 1.2.15.1 binary (or `--exe`/`APS_EXE`),
  refuses the placeholder rows 22+, documents the Texas exception
* `work/fit_texas_allpois.py` — the 10-POI + player least-squares fit and residuals
* `work/texas_georef_report.py` — final numbers, zone check, overlay
* `work/texas_georef_check.png` — visual check
* `work/texas_pois.json` — the reserve-22 POI rows copied from the Population Scanner 0.1.9 data
