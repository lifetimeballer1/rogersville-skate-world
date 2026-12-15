# Prompt template — concept sheet in the Target look

Copy this block for every sheet, replace the `[SLOTS]`, keep the rest of the
wording unchanged. One prompt = one sheet. Output **3:2 landscape, 1248 x 832
px JPEG** at the path in `models.json` (`concept_art/<category>/<slug>.jpg`).

## The template

```text
Hand-painted comic-book concept art model sheet, Telltale's The Walking Dead look: [MODEL NAME], [one line: what it is and the post-apocalyptic rural Alabama setting] — [real size from models.json]. Parts: [4–8 named parts, materials, colours, wear]. [SIDE LOCK: where each asymmetric part sits, e.g. "the satchel is on the model's left side in every view".]

Ink: thick warm-black outlines (dark brown-black, not pure black) with changing width around the silhouette, heavy dark ink shadow shapes and cross-hatching in folds, gaps and under edges, thinner inner ink lines, dry-brush strokes. Paint: flat painted shading in 2–3 brush-stroke value steps with hard edges, strong warm sepia-brown shadows, matte, no gloss, no smooth airbrush, no 3D-render shine. Palette: muted sun-bleached warm — bone, cream, weathered brown, rust, faded ochre, olive, faded teal, slate blue, brick, warm charcoal; no pure white, no pure black, no neon, no bright saturated colours.

One design in all five views: the exact same object, same parts, same colours, same wear and same left/right placement in every view; nothing appears, disappears or changes between views. [REPEAT THE SIDE LOCK HERE.]

Five separate views of the exact same object in one horizontal row, left to right: [VIEW SET]. Equal scale, evenly spaced, full object in frame, one shared ground line, nothing cropped, nothing floating. [BACKDROP]. 3:2 landscape image, 1248 x 832 px.

No text, no words, no numbers, no panel borders, no labels or titles, no logos, no watermark, no people, no palette swatches.
```

## View sets (use the one for the sheet class, in this order)

| Class | Views, left to right |
|---|---|
| Items, loot, base pieces, entrance props | front view, left side view, back view, three-quarter view, top-down view |
| Vehicles (cars, bikes, ATV) | front view, left side view, rear view, right side view, three-quarter view |
| Skateboard, longboard | top view, bottom view, side profile view, three-quarter top view, front end view |
| Buildings, structures | front elevation, left side elevation, rear elevation, right side elevation, three-quarter aerial view |

## Slot guides

| Slot | What to write |
|---|---|
| `[MODEL NAME]` + one line | The name from `models.json` and what it is in one short phrase (e.g. "a scavenged scrap bundle", "a rural brick ranch house"). |
| `[real size from models.json]` | The exact size text: e.g. "0.88 m long x 0.26 m wide", "about 16 m x 12 m footprint", "~1.4 m tall". Always give the size. |
| `[4–8 named parts…]` | Every named part in the `models.json` brief: materials, colours, patches, cargo, damage. Put the signature colours here. |
| `[SIDE LOCK]` | One short sentence that fixes left/right (model's own left/right) and the open/shut state: e.g. "the teal can, hinge and both copper pipes show in every view". |
| `[VIEW SET]` | Copy one row from the table above. |
| `[BACKDROP]` | Items and vehicles: "Plain warm light-grey paper-textured studio backdrop, soft even light from upper left/front, small soft contact shadow under each view." Buildings: "Plain warm light-grey studio backdrop, thin strip of red-clay dirt under each view, soft even light from upper left/front." (Water or bridge sheets: use a strip of green water, asphalt or dirt as the brief says.) |

## Filled example

```text
Hand-painted comic-book concept art model sheet, Telltale's The Walking Dead look: Loot toolbox, a scavenged steel toolbox in a post-apocalyptic rural Alabama town — 0.56 m wide x 0.34 m deep x 0.30 m tall. Parts: faded red steel box, dented lid, worn chrome latch and handle, one blank cream sticker patch, rust at corners, grime and scratches, no badge.

Ink: thick warm-black outlines (dark brown-black, not pure black) with changing width around the silhouette, heavy dark ink shadow shapes and cross-hatching under the lid, handle and edges, thinner inner ink lines, dry-brush strokes. Paint: flat painted shading in 2–3 brush-stroke value steps with hard edges, strong warm sepia-brown shadows, matte, no gloss, no smooth airbrush, no 3D-render shine. Palette: muted sun-bleached warm — bone, cream, dried brick-red, rust, warm charcoal, weathered steel; no pure white, no pure black, no neon, no bright saturated red.

One design in all five views: the exact same toolbox, same latch position, same dent, same blank sticker and same colours in every view; the latch faces front and the sticker sits on the lid top in all views. Nothing appears, disappears or changes.

Five separate views of the exact same object in one horizontal row, left to right: front view, left side view, back view, three-quarter view, top-down view. Equal scale, evenly spaced, full box in frame, one shared ground line, nothing cropped, nothing floating. Plain warm light-grey paper-textured studio backdrop, soft even light from upper left/front, small soft contact shadow under each view. 3:2 landscape image, 1248 x 832 px.

No text, no words, no numbers, no panel borders, no labels or titles, no logos, no watermark, no people, no palette swatches.
```

## Before you save a sheet

- Five views, one row, in the class order; same design in all five; nothing cut off.
- No readable words, numbers, plates, badges or letter-like marks.
- Save as JPEG at `concept_art/<category>/<slug>.jpg` (1248 x 832).
- The ink, paint and palette words above are the look. The look also goes onto
  the 3D models (`models/STYLE_BLENDER.md`), so a sheet mainly needs the
  design to be right and the same in every view.
