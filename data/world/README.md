# The world data (`data/world/`)

The map is data first. Everything the game draws comes from a record in this
folder; nothing is hand-placed in stage code any more. One generator
(`scripts/build_world_data.py`) writes these files from the allowed sources, and
one loader (`src/rogersville_world/world_data.py`) feeds both the Blender world
and the web build, so the two cannot disagree.

## Frame

- `crs`: **EPSG:26916** — NAD83 / UTM zone 16N, 1 unit = 1 metre.
- Coordinates are **relative to the project origin**
  (E 470790.79, N 3856267.63, i.e. the OSM snapshot origin point). A record's
  `geom` is therefore UTM minus that origin; add it back for absolute
  coordinates.
- Elevation is metres above the project datum (see
  `data/rogersville_elevation.json` for the grid and its origin).
- A file whose records carry `"crs": "EPSG:4326"` is an exception and says so:
  point features taken straight from a lat/lon source (businesses) keep their
  source coordinates, and the loader projects them with `geo.utm16n`.

## Every record carries evidence

```json
{
  "id": "osm/way/7774667",
  "kind": "road",
  "src": ["osm", "naip", "lidar"],
  "conf": "measured"
}
```

- `src`: ids from `data/sources.json`. No record may cite a source that is not
  listed there.
- `conf`: exactly one of
  - `measured` — a number read from a source, reproducible: an OSM node, a
    lidar ground height, a NAIP trace, a Census line.
  - `seen` — seen in one of the author's photos: a colour, a door, a sign, a
    driveway material. Cites the photo file.
  - `estimated` — a model's best guess from a lower-confidence source (roof
    shape from lidar returns that are weak, tree species from NAIP tone), or a
    plausible completion. Never promoted to `measured` by repetition.
  - `unknown` — no allowed source shows it. The record says what is missing and
    `docs/LANDMARK_CHECKLIST.md` or `docs/PHOTO_LIST.md` asks the local.
- A record with no `src` or `conf` is invalid and the loader refuses the file.

## Files

| File | Holds | Typical `conf` |
|---|---|---|
| `town.json` | Census town-limit polygon + the corridor rule that replaces the old hand-drawn `FOCUS_RECT` | measured |
| `roads.json` | centrelines, class, width, lanes, surface, shoulders | measured |
| `driveways.json` | entrance point, path, material, destination | measured / seen / unknown |
| `buildings.json` | footprint, levels, kind, roof shape, wall/roof material | measured footprint, estimated roof |
| `businesses.json` | every store, gas station, restaurant, bank, church, school, town building: real name (fact) + original game name and sign | measured position |
| `water.json` | lake, creeks, ponds | measured |
| `trees.json` | single trees (height, crown), bushes (0.5-2.5 m), merged woods | measured / estimated |
| `props.json` | fences, poles + wires, mailboxes, culverts, signs, bins, lights | measured / seen |
| `lots.json` | parking lots, stall rows, pads, ball fields | measured |

The generator writes them all; do not edit them by hand.

## Hand fixes

`data/world/overrides.json` is the only hand-edited file. One item per fix:

```json
{
  "target": "buildings/osm/way/642669449",
  "field": "wall_tile",
  "value": "concrete_wall",
  "src": ["user_photos"],
  "conf": "seen",
  "photo": "reference/photos/2026-12-20/wheeler-01.jpg",
  "why": "the west unit is concrete, not brick"
}
```

The generator applies overrides last, so a rebuild never loses a hand fix. An
override that names a record which no longer exists is reported, not ignored.
Temporary, unflagged edits to a generated file are the bug this folder exists to
kill.
