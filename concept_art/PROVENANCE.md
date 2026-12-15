# Provenance and rights record

This file records where the concept art came from, how it was made and what
rules apply to it. It follows the provenance checklist from the
`create-game-assets` skill. The per-asset record (path, SHA-256, prompt
record, QA state) is in `asset_manifest.json`.

## Summary

- **Assets:** 81 concept sheets (7 characters, 12 vehicles, 24 items,
  38 buildings) plus 9 contact pages. One sheet per model. 66 of 81 sheets
  exist at the time of writing; the rest are listed as `planned` in
  `asset_manifest.json`.
- **Kind:** AI-generated original artwork, pre-generated during development
  on 2026-12-15. Nothing is generated live while the game runs.
- **Tool:** the Freebuff `generate_image` image tool (AI image model, 1248x832
  PNG output). Each result was downloaded and re-encoded to a 1248x832 RGB
  JPEG (quality 90) by `concept_art/save_sheet.py`.
- **Inputs:** one text prompt per model, built by `build_prompt_pack.py` from
  `models.json` and saved in `PROMPT_PACK.md`. Prompts describe original
  designs only. No third-party images were used as image-to-image inputs,
  edited, traced or stored in this folder.
- **Creator / owner:** Rogersville Skate World project. Created for this
  repository. Attribution: Rogersville Skate World project.
- **Licence:** original project asset. No licence from a third party applies
  because no third-party artwork was used. AI output ownership rules vary by
  country; do a human rights review before a commercial release if needed.
- **AI disclosure:** for storefront surveys such as the Steam Content Survey,
  answer that the game contains **pre-generated AI-generated content**
  (concept sheets, and any game art later derived from them). The game does
  not generate AI content live at run time. Track which final game files are
  built from these sheets in `asset_manifest.json` (`source.kind`).

## Rules followed (from `AGENTS.md` and `STYLE_GUIDE.md`)

- No real brand logos, no real business marks, no school mascots or team
  names, no copied murals, no ripped assets from other games.
- Businesses in the art carry original names or blank/unreadable signs.
  Public place names from the game design are allowed. One prop
  (`prop-town-sign`) carries the readable town name "Rogersville / After the
  Quiet"; it is the game's own title.
- No protected emblems (for example the Red Cross emblem). The meds kit uses
  a plain bandage-stripe mark.
- No real people, living artists' names, or existing game/film/show designs
  were requested in any prompt.
- Web research (see `REFERENCE_NOTES.md`) was read for conventions and
  inspiration only. No image from those pages is stored, traced or described
  as a pixel source. Only text notes in `_research/research_notes.md` remain.
- All 81 model briefs come from the game's own design and data files listed
  in the `source` field of each entry in `models.json`.

## Edit and generation history

- Every prompt is kept in `PROMPT_PACK.md` (regenerate with
  `python3 concept_art/build_prompt_pack.py`).
- Failed or rejected generations were overwritten and not kept in the repo.
  Where a reviewer logged attempts and flaws, the note is in
  `concept_art/_reports/*.json` and copied into `asset_manifest.json`
  under `verification`.
- Post-processing is deterministic: download, decode, convert to RGB, JPEG
  quality 90, no cropping or retouching. Contact pages are nearest-neighbour
  thumbnails made by `tools/build_preview_sheet.py` (from the
  `create-game-assets` skill).
- Content credentials/C2PA metadata are not preserved by the JPEG re-encode;
  this file and `asset_manifest.json` are the provenance record.

## What is NOT claimed

- A sheet is a **reference for modelling**, not a production-ready 3D asset.
  Geometry, topology, UVs, collision and LODs must be checked in Blender and
  the engine (`references/three-d-pipeline.md` of the skill).
- Generated images are not guaranteed to be free of every third-party right
  in every jurisdiction. The project rules (no brands, no existing IP, no
  copied art) lower the risk; they do not replace a legal review.
- QA status in the manifest records what a reviewer actually saw. Sheets
  marked `unreviewed` have passed the file/format checks only.
