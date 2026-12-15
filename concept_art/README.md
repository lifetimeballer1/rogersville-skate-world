# Rogersville: After the Quiet — Concept Art Pack

Original concept art for **every model** in the game's survival mode:
characters and threats, vehicles, items and props, and buildings. Each model
has its own sheet that shows the same design from several angles so a 3D
artist can build the real model from it.

The work follows the `create-game-assets` skill: an art direction brief, an
asset manifest, deterministic checks, contact sheets for review, a provenance
record, and a clear line between "inspected" and "production-ready".

## Start here

| File | What it is |
|---|---|
| `gallery.html` | Self-contained viewer: filter by category, search, open a sheet large |
| `models.json` | Source of truth: 81 models with id, name, category, file, size, views, brief, game source |
| `STYLE_GUIDE.md` | Art direction, palette, sheet format, prompt recipe, QA checklist |
| `asset_manifest.json` | One record per asset: status, technical facts, SHA-256, source, verification |
| `MODEL_LIST.md` | Readable roster (generated from `models.json`) |
| `PROMPT_PACK.md` | Ready prompt for every model (generated from `models.json`) |
| `PROVENANCE.md` | Rights, tool, dates, AI disclosure and rules |
| `REFERENCE_NOTES.md` | Web research and conventions used for ideas only |
| `COVERAGE.md` | Game source file to model sheet mapping |
| `validate.py` | Checks every sheet exists and meets the spec (standard library only) |
| `characters/`, `vehicles/`, `items/`, `buildings/` | The sheets: 3:2 JPEG, 1248x832 |
| `_contact/` | Contact pages (`contact-<category>-<n>.jpg`) and `index.json` |
| `_reports/` | Per-reviewer QA reports (JSON) |
| `_research/`, `tools/` | Raw research notes and helper scripts |

## How a modeller uses a sheet

1. Open the sheet for the model (path in `models.json` or `gallery.html`) and
   read the model's `brief`, `size` and `views` in `models.json`.
2. Read the views left to right in the listed order (for buildings: front,
   left side, rear, right side, three-quarter aerial; characters: front, left
   side, back, right side, three-quarter; vehicles: front, left side, rear,
   right side, three-quarter; skateboard/longboard: top, bottom, side profile,
   three-quarter top, front end; items: front, left side, back,
   three-quarter, top-down).
3. Some sheets use a tidy 2-row grid of 5-6 views instead of one row. All
   views still belong to one design; the order is the same, read row by row.
4. Keep asymmetric details (bag on right hip, patch on left sleeve, kudzu on
   one corner) on the same side as the sheet shows.
5. A few sheets show 4 distinct views instead of 5. Use the brief for the
   missing angle. If a sheet is not good enough to model from, regenerate it
   (see "Finish or redo a sheet").
6. The sheet is a reference, not a mesh. Check scale from `size`, then build
   geometry, UVs, collision and LODs in Blender and check them in the engine
   (see the skill's `references/three-d-pipeline.md`).

## Sheet spec

- One JPEG per model at the path in `models.json`:
  `concept_art/<category>/<slug>.jpg`.
- 3:2 landscape, 1248x832, RGB, quality 90, 40 KB or more.
- Plain warm light-grey studio backdrop, soft light from the upper left,
  thin red-clay ground strip for buildings and outdoor props, light contact
  shadow for vehicles and items.
- No readable text, labels, letters, logos, brands, watermarks, UI or
  borders. No people in building sheets.
- 66 of 81 sheets are complete. 15 buildings are still planned:
  farmhouse, town-hall, sports-complex-fieldhouse, hometown-fuel,
  bluebird-fuel-and-mart, route-72-grill, hearthstone-pizza, casa-rosita,
  corner-pocket-billiards, shoals-family-dental, creekbank-winery,
  auto-parts-store, broken-span-bridge, north-gate-checkpoint, cemetery-gate.

## Checks

```bash
python3 concept_art/validate.py                 # spec + manifest + contact index; exit 1 on failure
python3 concept_art/validate.py --allow-missing # same, but pass while sheets are still planned
PYTHONPATH=/tmp/rsw_pylibs python3 concept_art/tools/make_contact_sheets.py   # rebuild _contact pages + index.json
PYTHONPATH=/tmp/rsw_pylibs python3 concept_art/tools/asset_report.py --expect-size 1248x832 concept_art/items/*.jpg --json
python3 concept_art/tools/build_manifest.py     # rebuild asset_manifest.json after changes
python3 concept_art/build_prompt_pack.py        # rebuild MODEL_LIST.md + PROMPT_PACK.md after models.json edits
```

`tools/asset_report.py` and `tools/build_preview_sheet.py` come from the
`create-game-assets` skill (Pillow 10+; install with
`python3 -m pip install --quiet --target /tmp/rsw_pylibs pillow`).
`--require-alpha` is not used: sheets are opaque by design, so a baked
transparency checkerboard would be a fault, not a pass.

## Finish or redo a sheet

1. Take the exact prompt for the id from `PROMPT_PACK.md` (search `### \`<id>\``).
2. Generate at aspect ratio 3:2 with the image tool. Keep the opening, sheet,
   backdrop and guard-rail sentences in the prompt unchanged; keep the prompt
   under 1950 characters.
3. Save it:
   `python3 concept_art/save_sheet.py "<url>" concept_art/buildings/<id>.jpg`
   The helper converts the PNG bytes from the service to a 1248x832 RGB JPEG.
4. Look at the saved file. Accept only if: one model only; at least 4 clearly
   different views of the same design (5 in one row is ideal; a tidy 2-row
   grid of 5-6 distinct views is acceptable); full model in frame; plain
   backdrop; no readable text, logos, brands or watermarks; no people or
   vehicles in building sheets; matches the brief. Redo if a view drifts,
   duplicates, collapses or is cropped. Max 3 attempts; keep the best.
5. Record the result in `_reports/<name>.json` (`id`, `file`, `status`,
   `attempts`, `views_seen`, `note`).
6. Run `make_contact_sheets.py`, `validate.py`, `build_manifest.py`, then
   commit and push the sheet with its report and updated contact index.

## QA state and known limits

- **Technical checks:** every existing sheet passes `validate.py` and
  `tools/asset_report.py --expect-size 1248x832`. Re-run after any change.
- **Visual review:** recorded per sheet in `_reports/*.json` and copied to
  `asset_manifest.json` (`verification.qa_status`, `qa_note`). Sheets
  without a report are `unreviewed` in the manifest: they pass the file
  checks but no reviewer note exists yet.
- **Accepted minor issues:** some sheets show 6 views in a 2-row grid instead
  of 5 in one row; some show 4 distinct views; `mobile-home` reads more like
  a small house than a long single-wide; `fire-station` hose tower reads as
  a pole; `deli-mile` shows small readable sign text ("DELI MILE");
  `prop-town-sign` shows the readable game title "Rogersville / After the
  Quiet" in 4 views. These are usable for modelling; redo only if the user
  asks for strict 5-view, text-free sheets.
- **Not done / not checked:** no Blender mesh, UV, collision or LOD has been
  made or checked from these sheets in this repo; no engine import check;
  no human approval recorded (`verification.approved_by` is empty).

## Rights

See `PROVENANCE.md`. Original AI-generated artwork for this repository. No
real brands, no copied art, no third-party images. Prompts and records are
kept so the Steam and store AI disclosures can be answered from the manifest.
