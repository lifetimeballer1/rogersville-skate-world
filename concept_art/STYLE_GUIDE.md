# Rogersville: After the Quiet — Concept Art Style Guide

This folder holds original concept art for **every model** in the game:
characters and threats, vehicles, items (base pieces, loot containers,
resources, entrance props), and buildings. Every model gets its own sheet.
Every sheet shows the same design from each angle so a 3D modeler can build
the real asset from it.

All art is generated for this project (AI image generation, original prompts).
No external images, game rips, brand art or copied designs are used. Web
research is used for ideas and conventions only; see
`concept_art/REFERENCE_NOTES.md`.

## 1. Theme

**Game:** Rogersville Skate World — survival mode, "Rogersville: After the
Quiet" (`docs/SURVIVAL_DESIGN.md`).

**Setting:** Rogersville, Lauderdale County, northwest Alabama, a few years
after a chemical fire upstream cut the highway and the power. The map is the
real small town: the US-72 strip (tyres, fuel, fast food, discount store),
downtown Market Square and Wheeler Street (Town Hall, library, bank,
billiards), Turner Lindsey Road farmsteads, Wheeler Lake and Weaver Branch,
pine and oak woods, soybean and cotton fields, red clay.

**Tone:** grounded post-apocalyptic survival with dry local humour — not
grimdark. The town is the main character. The scene is quiet, sun-bleached,
humid and overgrown, with lived-in scavenger modifications. Threats are
people, hunger, night and the dark — not monsters. The skateboard is still
the hero's quiet way through town.

**Style:** stylized-realistic hand-painted digital concept art. Clean,
readable silhouettes and clearly separated major parts, in the slightly
stylized proportions of the game (stylized-low-poly riders and vehicles,
rain-stained rural buildings). Rich material storytelling, not photoreal
noise. No cartoon/chibi proportions, no sci-fi tech, no fantasy.

**Original IP only.** Do not copy or imitate any existing game, film, show or
comic designs (no Fallout vault suits or mascots, no The Last of Us factions,
no The Walking Dead walkers, no existing vehicle or brand designs). Do not
reference real brands or real businesses in the art. The game uses original
business names; leave signs blank or use unreadable painted marks.

## 2. What "post-apocalyptic survival" looks like here

Show these motifs in the designs (specific ones are listed in each model's
`brief` in `models.json`):

- **Scavenged repairs:** corrugated sheet patches, pallet wood, plywood and
  2x4 braces, duct tape, rope lashings, wire ties, mismatched paint, welded
  scrap, reclaimed road-sign plates, tarp patches.
- **Survivor additions:** sandbags, chain-link, cinder blocks, jerrycans, rain
  barrels, tool belts, backpacks and bedrolls, duct-taped wiring, hand tools
  (never guns in this first cut), hand-painted hazard stripes and blank
  placards.
- **Decay:** peeling paint, rust blooms, water stains, cracked or boarded
  glass, sun-bleached plastic, dented panels, faded awnings, worn tyres.
- **Overgrowth:** kudzu and vines on walls and poles, moss in seams, weeds in
  asphalt cracks, leaf litter, overgrown lawn edges, rich greens against
  damage. Keep real colour range — do not make everything grey and brown.
- **Everyday life left behind:** blank sign panels, faded lettering strokes
  that are NOT readable, abandoned shelves, stacked tyres, crates, empty
  coolers.
- **Rural Alabama specifics:** red brick, white and grey clapboard, cinder
  block, corrugated tin roofs, red clay dust, loblolly pines, oaks, kudzu,
  gravel lots, chain-link, county-road shoulders.

## 3. Palette (use consistently across the whole set)

| Use | Colours |
|---|---|
| Signature accent teal | `#1F6F73`, `#4F7C82` |
| Rust / warning red-orange | `#B7410E`, `#C2452A`, `#A63C2E` |
| Sun-bleached cream / bone | `#D6C3A3`, `#E8E1CF` |
| Ochre / faded hazard yellow | `#C9AA56`, `#D9A441` |
| Weathered wood | `#6A5040`, `#907060` |
| Moss / overgrowth | `#5A7830`, `#5C6B3C`, `#384820` |
| Denim / slate blue | `#3B4A5A`, `#8D979E` |
| Brick / clay | `#984436`, `#C2A884`, `#8B5A3C` |
| Asphalt / charcoal / steel | `#5B5B58`, `#2B2A28`, `#8B939C` |

These extend the shipped game palette (`web/game.js` MAT / WALLS: teal
`#1f6f73`, deck red `#c2452a`, dash yellow `#c9aa56`, denim `#3b4a5a`, brick
`#984436` / tan `#c2a884`, cream `#e4e2dc`, steel `#8d979e`). Keep the values
soft and slightly desaturated. Keep kudzu and moss greens alive and saturated
enough to read as growth, not mud.

## 4. Sheet format (all 81 models)

- **One JPEG per model**, 3:2 landscape (generate at 3:2, 1248x832), saved at
  the exact path in `models.json` (`concept_art/<category>/<slug>.jpg`).
- **One model per sheet.** The exact same design repeats in every view: same
  silhouette, colours, materials, proportions and asymmetric details on the
  same side (e.g. left shoulder plate, right hip satchel).
- **All views in one horizontal row**, left to right, in the order given by
  the model's `views` in `models.json`. Even spacing, equal scale, full model
  in frame, one shared ground line, no cropping.
- **Standard view orders:**
  - Characters and creatures (5): `front`, `left side`, `back`, `right side`,
    `three-quarter`.
  - Vehicles (5): `front`, `left side`, `rear`, `right side`,
    `three-quarter`. Skateboard and longboard: `top`, `bottom`,
    `side profile`, `three-quarter top`, `front end`.
  - Items and props (5): `front`, `left side`, `back`, `three-quarter`,
    `top-down`.
  - Buildings and structures (5): `front elevation`, `left side elevation`,
    `rear elevation`, `right side elevation`, `three-quarter aerial`.
- **Backdrop:** plain warm light-grey seamless studio backdrop (lighter than
  the model; no scenery). Buildings and large outdoor props get a thin strip
  of red-clay/dirt ground under each view. Characters and creatures get the
  backdrop only. Vehicles and items get a light soft contact shadow.
- **Lighting:** soft, even studio light from the upper left/front; gentle
  shading that shows form and materials; no dramatic rim light, no coloured
  gels, no night scenes, no heavy vignette.
- **Pose:** neutral and readable. Characters and creatures in a relaxed
  A-pose: standing, feet shoulder-width, arms slightly away from the body, no
  action pose, nothing held in the hands unless the brief says it is holstered
  or worn. Vehicles and items clean, upright. Buildings straight-on
  elevations, no surrounding town.
- **No text or marks on the sheet:** no labels, letters, numbers, logos,
  watermarks, borders, UI or palette swatches. Signs in the art are blank,
  faded or carry non-readable paint strokes. View order lives in the docs.

## 5. Prompt recipe

`PROMPT_PACK.md` has a ready prompt for every model, built from the same
formula. Keep the formula when editing a prompt:

1. **Opening:** "Original concept art model sheet for 'Rogersville: After the
   Quiet', a grounded post-apocalyptic survival game set in a small rural
   Alabama town. Stylized-realistic hand-painted digital design, readable
   silhouette, lived-in scavenged details, slightly stylized game
   proportions."
2. **Design brief:** the model's `brief` from `models.json` (materials,
   colours, motifs, dimensions, asymmetric details).
3. **Sheet instruction:** "Five separate views of the exact same design in one
   horizontal row, equal scale, full model in frame, sharing one ground line,
   evenly spaced, left to right: <views>."
4. **Backdrop + light:** "Plain warm light-grey seamless studio backdrop, soft
   even studio lighting, light contact shadow, no scenery, no people, no
   surrounding town."
5. **Guard rails:** "Orthographic-style views; same colours, proportions and
   asymmetric details on the same side in every view. No text, no labels, no
   letters, no numbers, no logos, no real brands, no watermark, no UI, no
   border. Original design, not based on any existing game or show."

Extra detail sentences may be added if a model needs them, but keep the
wording of the sheet, backdrop and guard-rail sentences unchanged so the whole
set stays visually consistent. Do not name existing IP or real brands in the
prompt.

## 6. Files and folders

```
concept_art/
  STYLE_GUIDE.md        this file
  REFERENCE_NOTES.md    research notes and useful references (ideas only)
  MODEL_LIST.md         readable roster (generated from models.json)
  PROMPT_PACK.md        ready prompts per model (generated)
  models.json           single source of truth for all models
  README.md             how to use this pack for modelling
  COVERAGE.md           game source -> model mapping (every model covered)
  gallery.html          self-contained viewer for all sheets
  validate.py           checks every sheet exists and meets the spec
  characters/           rider + threat sheets
  vehicles/             vehicle sheets
  items/                base piece, loot, resource and entrance prop sheets
  buildings/            building and structure sheets
  _reports/             per-agent production and QA reports
  _research/            raw research notes
```

Naming: lowercase kebab-case slugs; `models.json` is the source of truth.
Every sheet is `3:2` landscape JPEG, at least 1200 px wide and 40 KB or
larger.

## 7. QA checklist (per sheet)

- [ ] File exists at the path in `models.json`, decodes as JPEG, 3:2
      landscape, at least 1200 px wide, 40 KB+.
- [ ] One model only; all 5 listed views present in the listed left-to-right
      order; no single-view image; no cut-off parts.
- [ ] Same design in every view: silhouette, colours, materials, proportions,
      asymmetric details stay on the same side.
- [ ] Post-apocalyptic survival cues present and on-theme (section 2) and
      palette consistent (section 3); matches the model's brief and relative
      dimensions.
- [ ] No readable text, letters, numbers, logos, real brands, watermarks, UI
      or borders. No protected emblems (e.g. Red Cross emblem). No existing
      game/show designs. No people/vehicles in building sheets.
- [ ] Large forms and materials read clearly; a modeler could build the front,
      side, back, 3/4 and top from the sheet; exposure is even; backdrop is
      plain.

## 8. Rights and credits

All 81 sheets are original AI-generated artwork created for this repository.
Research notes cite public web pages for conventions and inspiration only; no
images from those pages are stored or traced. The game's business names and
game names are original (see `data/world/businesses.json`); real public place
names come from the game design. Signs in the art stay blank or unreadable.
