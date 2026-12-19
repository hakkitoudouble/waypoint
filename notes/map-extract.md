# Reserve map extraction — Texas (Goodnight Ranch)

Short how-to for taking a reserve map out of theHunter: Call of the Wild. Script:
`work/extract_avtx.py` (stdlib + Pillow). Result: `web/assets/maps/MapTexas_bw.png`.

## The one-line answer

The reserve top-down map is a **tiled texture set**, not a single image:

```
textures/ui/map_reserve_<N>/zoom1/<i>.ddsc     16 tiles  4x4  -> 2048x2048 px
textures/ui/map_reserve_<N>/zoom2/<i>.ddsc     64 tiles  8x8  -> 4096x4096 px
textures/ui/map_reserve_<N>/zoom3/<i>.ddsc    256 tiles 16x16 -> 8192x8192 px
```

`<N>` is the save-slot / reserve index (0 Hirschfelden, 21 Peru, 22 Texas). Tile index `i`
is row-major (`col = i % side`, `row = i // side`). The composed canvas is a square with
the reserve drawn as a vignetted shape on opaque black.

`textures/ui/select_reserve_image/select_reserve_image_texas.ddsc` is **cover art**, not
the map: 500x320 BC1, 80128 bytes, `game81.arc` @ 838709248 (0x31FDB000). It reads
"GOODNIGHT RANCH / TEXAS HUNTING RESERVE" (extract it with the script, `extract` command).

Texas map tiles (all in **game81.arc**):

| tiles | count | first tile offset | offset range |
|---|---|---|---|
| zoom1 | 16 | 244776960 (0xE970000) | 0xE970000..0xEBF5000 |
| zoom2 | 64 | 247595008 (0xEC20000) | 0xEC20000..0xF6B5000 |
| zoom3 | 256 | 258867200 (0xF6E0000) | 0xF6E0000..0x121B5000 |

The zoom2 tile 0 is `textures/ui/map_reserve_22/zoom2/0.ddsc`
-> game81.arc @ 247595008, size 174904.

20 of the 32 slots have tilesets: 0,1,2,3,4,6,8,9,10,11,12,13,14,16,17,18,19,20,21,22
(the same set the shipped `*_bw.png` maps cover; holes 5 and 7 absent; slot 18 has 335
tiles instead of 336).

## Archive container (`.tab` + `.arc`)

`archives_win64/game<NN>.tab` is the directory for `game<NN>.arc` (151 pairs).

```
0x00  char[4]  "TAB\0"
0x04  u16      version (= 2)
0x06  u16      1
0x08  u32      4096
0x0c  u32      per-archive id/hash
0x10  u32      0
0x14  u32      unknown
0x18  entry[]  12 bytes each to EOF: u32 hashname, u32 offset, u32 size
```

Entry count = `(len(tab) - 0x18) / 12`; no count field. Offsets point into the matching
`.arc`; sizes are raw (COTW does not compress stored assets).

Names are not stored. `hashname` is Jenkins lookup3 `hashlittle2(name, 0, 0)[0]`
(primary/`c`) of the full lowercase virtual path with forward slashes, e.g.
`textures/ui/map_reserve_22/zoom2/0.ddsc`. Reference vectors: `""` -> 0xdeadbeef,
`"Four score and seven years ago"` -> 0x17770551. This is how the tile set is found
without scanning 132 GB (it is also how the `select_reserve_image_texas` path maps to
game81 @ 838709248: hash 0x105e7f51).

Asset *name strings* live in unrelated ADF blobs (e.g. the Texas name text sits in
game75.arc @ 0x112A749C inside a location definition, hash 0xadea7dc0, offset
0x112A4000/38516 bytes); they reference the asset but are not a directory.

## AVTX (`.ddsc`) header, 128 bytes LE, then mips

| offset | type | value in a Texas map tile |
|---|---|---|
| 0x00 | char[4] | `AVTX` |
| 0x04 | u16 | version 1 |
| 0x06 | u8 | 4 |
| 0x07 | u8 | 2 (dim = 2D) |
| 0x08 | u32 | pixel format: **71 = DXGI BC1_UNORM (DXT1)** |
| 0x0c | u16 | nx0 = **512** |
| 0x0e | u16 | ny0 = **512** |
| 0x10 | u16 | depth 1 |
| 0x12 | u16 | flags 0 |
| 0x14 | u8 | full_mip_count 10 |
| 0x15 | u8 | mip_count 10 |
| 0x16 | u16 | 0 |
| 0x20 | u32 | header size 0x80 |
| 0x24 | u32 | payload size 174776 (= file size - 128) |
| 0x28 | u32 | 0x10 |

Example header of `textures/ui/map_reserve_22/zoom2/0.ddsc`:

```
41 56 54 58 01 00 04 02 47 00 00 00 00 02 00 02
01 00 00 00 0a 0a 00 00 00 00 00 00 00 00 00 00
80 00 00 00 b8 aa 02 00 10 00 00 00 ...
```

Mips follow the header back to back (mip 0 first). A BC mip is
`ceil(w/4)*ceil(h/4)*blocksize` bytes (BC1 8, BC3/BC5 16); BC1 mip 0 of a 512 tile is
131072 bytes, the 10 mips total 174776. **No RNC / zlib / LZMA** in COTW `.ddsc`. For
decoding, the script wraps mip 0 in a 128-byte DDS header (`DXT1`/`DXT3`/`DXT5` fourCC)
and lets Pillow decode it.

## How `*_bw.png` is produced

The shipped maps are RGB PNGs with **R == G == B** — plain ITU-R BT.601 luminance
(0.299 R + 0.587 G + 0.114 B) of the coloured tiles, **not inverted, not thresholded**.
Water reads bright or dark purely because the game colours it that way (Peru/Peru water
light, Askiy Ridge water dark). Measured against the shipped files there is no single
tone gain to reproduce: median ratio raw-luma -> shipped ranges 0.71–1.61 across
reserves and the aspect ratios differ slightly, so the shipped images were probably
rendered from a neighbouring game version. Plain luma is therefore what we apply.

Pipeline in `extract_avtx.py map`:

1. compose all `zoom2` tiles of `map_reserve_22` (8x8, row-major, 512 px) -> 4096x4096
2. crop to content: bbox of luma > 8 -> (1039,1159)-(3335,3372) = **2296x2213**
3. downscale LANCZOS to **1500 x 1446** (shipped maps are 954–1500 px wide)
4. Pillow `convert("L")` -> save as RGB (R == G == B)

Result stats: luma p1=0 p25=73 p50=133 p95=159 p99=165 max=189; extrema 0..189
(shipped medians 57–139, so 133 sits in range). Mode RGB, 1500x1446, 1,497,301 bytes.

## 5-minute recipe for a future reserve

```powershell
$py = "C:\Users\Maelo\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
cd cotw-pop
& $py work\extract_avtx.py map 22 --zoom 2 --width 1500 -o web\assets\maps\MapTexas_bw.png
# any other slot:  exchange 22 for N,  e.g. 21 -> MapPeru / 20 -> MapScotland
& $py work\extract_avtx.py extract textures/ui/select_reserve_image/select_reserve_image_texas.ddsc -o cover.png
```

`--zoom 1` (2048 px) is faster/smaller; `--zoom 3` (8192 px) gives the most detail before
downscaling. The script prints the tile offsets, header fields, content bbox and the
RESULT summary. It only reads from the game folder.

## Files

- `work/extract_avtx.py` — lookup3 hash, TAB reader, AVTX decoder, tileset composer, CLI
- `web/assets/maps/MapTexas_bw.png` — 1500x1446 RGB grayscale, from zoom2 tiles
- `work/texas_reserve.png` — the cover art (not the map), 500x320
