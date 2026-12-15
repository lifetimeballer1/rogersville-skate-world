# Reference notes

These notes record the public pages read on 2026-12-15 for model-sheet
conventions, post-apocalyptic visual language and Rogersville setting facts.
They were used for **ideas and conventions only**. No image from any of these
pages is stored, copied, traced or used as an image-to-image input. All
sheets are original AI-generated designs made from the prompts in
`PROMPT_PACK.md`.

Raw notes with the original bullet points: `_research/research_notes.md`.

## Model-sheet and turnaround conventions

| Idea used | Where it shows up | Source |
|---|---|---|
| Show front, side (90 degrees), back; add three-quarter and top where the form needs it | Five views per sheet; items get top-down; skateboards get top, bottom and side | creatuneagency.com/en/blog/character-turnaround-model-sheet; bake3d.ai/guides/character-turnaround-sheet |
| Neutral A-pose, arms clear of the torso; orthographic, no foreshortening; one shared ground line and equal scale | Characters in relaxed A-pose; all sheets share one ground line | krasskollektiv.com/blog/turnaround-and-model-sheets |
| Flat even neutral studio light, plain light-grey seamless backdrop, no rim light or dramatic shadows | Backdrop and lighting sentences in every prompt | cinemagiq.com/resources/character-turnaround-sheet; cv.cm/en/learn/ai/consistent-ai-characters |
| Material callouts and a "never change" list help a modeller | `visual_locks` in `asset_manifest.json`; materials in every brief | adobe.com/uk/products/firefly/discover/character-design-sheet.html; creatuneagency.com |
| Props, vehicles and buildings get the same front/side treatment plus an assembled view | Vehicle and building view orders; three-quarter aerial for buildings | krasskollektiv.com/blog/turnaround-and-model-sheets |
| Name every view and every asymmetric detail; copy the backdrop words verbatim; reject any drifted view | Prompt recipe and guard-rail wording in `STYLE_GUIDE.md`; QA checklist section 7 | aicartoongenerator.io/blog/character-turnaround-sheet; aikizi.com/learn/blog/turnaround-sheet-ai-character; learn.scenario.com/playbooks/character-reference-sheet/article; cinemagiq.com |
| State left and right explicitly because models mirror bags and patches | Left/right side written in the briefs (satchel on right hip, plate on left shoulder, wrench on left hip) | cinemagiq.com; krasskollektiv.com |

## Grounded post-apocalyptic rural look

- **Keep real colour range.** Do not desaturate everything; keep moss, rust
  and kudzu greens alive against damage
  (britishcinematographer.co.uk/creating-the-depleted-world-of-the-last-of-us-with-dnegs-stephen-james-and-nick-marshall/).
- **Overgrowth and decay:** ivy and kudzu, moss in seams, broken or boarded
  windows, facade grime, roof dirt, weeds
  (postmagazine.com; foundry.com/insights/film-tv/last-us-s2-texturing-post-apocalyptic-seattle).
- **Scavenged repairs:** cobbled-together scrap, recycled fabric, hand-built
  structures, repurposed everyday objects
  (architecturaldigest.com/story/in-fallout-midcentury-modern-aesthetics-survive-the-nuclear-apocalypse;
  setdecorators.org/articles/set-decor-features-the-walking-dead).
- **Asymmetry, abandoned buildings, broken vehicles, vines, large trees**
  (thundercloudstudio.artstation.com).
- These are general visual conventions. No character, faction, costume or
  vehicle from any game, film or show was copied; the briefs and prompts
  describe original designs.

## Rogersville, Alabama setting facts

- Rogersville is a small town in Lauderdale County, northwest Alabama, at
  the US-72 / AL-207 crossroads, with about 1,260 people
  (encyclopediaofalabama.org/article/rogersville).
- Wheeler Lake and Joe Wheeler State Park lie nearby; older white-frame
  churches and a brick main street; former cotton-gin economy on Lambs Ferry
  Road; frame houses, soybean and cotton fields
  (encyclopediaofalabama.org/article/rogersville;
  homesoftheshoals.com/rogersville; hmdb.org/m.asp?m=99972).
- The game's own design and data files (`docs/SURVIVAL_DESIGN.md`,
  `data/world/businesses.json`, `data/world/buildings.json`, `web/game.js`)
  are the primary source for every model name, size and brief. Real public
  place names are kept; business signs use original game names or stay blank.

## Palette

The palette in `STYLE_GUIDE.md` extends the game's own colours
(`web/game.js` MAT / WALLS). Suggestions from colour-palette pages were used
as a check only: rust `#B7410E`, oxidized brown `#7A4A34`, weathered wood
`#6A5040` / `#907060`, moss `#5A7830` / `#384820`, faded teal `#4F7C82`,
ochre `#CC7722`, sun-bleach cream `#D6C3A3`, near-black `#2B2A28`
(lospec.com/palette-list/dead-city-post-apocalyptic;
madegooddesigns.com/vintage-color-palette; figma.com/colors/rust;
media.io/color-palette/apocalyptic-color-palette.html).

## Tools and skill references

- `create-game-assets` skill (art direction brief, asset manifest, raster QA
  recipe, contact sheets, 3D pipeline gates, provenance) — the workflow
  followed in `README.md`, `asset_manifest.json`, `PROVENANCE.md`, and the
  two bundled scripts in `tools/`.
- `game-ui-ux` skill (readable text contrast, keyboard focus, visible focus
  states, not using colour alone) — used for `gallery.html`.
- Khronos glTF 2.0 and Blender import guidance from the skill's
  `three-d-pipeline.md` apply at the modelling step, not in this pack.
