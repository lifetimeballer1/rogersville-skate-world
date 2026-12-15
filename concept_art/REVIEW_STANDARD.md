# 3D Model Review Standard — Rogersville: After the Quiet

**Target look:** Telltale's *The Walking Dead* — hand-painted comic-book
survival. Heavy warm-black ink outlines, painted brush shading, muted warm
palette, slightly stylised proportions.

**Rule:** every numbered rule is scored 0–10. **8 is the pass mark. Anything
below 8 fails and must be fixed.** A model passes only when **every** rule is
8 or higher. The overall score is the **lowest** rule score (a chain is only as
strong as its weakest link). No rounding up: 7.5 is 7, and 7 fails.

**Style only.** Copy the look (ink, paint, palette, proportions). Never copy
characters, logos, scenes or assets from that game. Designs stay original, per
`STYLE_GUIDE.md`.

---

## 1. The Target look (what an 8 or higher looks like)

- **Comic-book painting, not 3D shading.** Hand-painted surfaces, not
  photoreal, not shiny 3D, not anime cel-shading.
- **Ink:** thick warm-black outer contour (`#1A1410`–`#2B2A28`), thinner
  interior lines, rough broken dry-brush edge, heavy black accents in eye
  sockets, under brows, in folds and between fingers.
- **Paint:** 2–3 flat-ish value steps per surface, visible brush strokes,
  hatched shadows, canvas/paper tooth. No smooth airbrush gradients.
- **Palette:** sun-bleached warm — bone `#E8E1CF`, cream `#D6C3A3`, ochre
  `#D9A441`, rust `#B7410E`, weathered wood `#6A5040`, olive `#5A7830`, faded
  teal `#1F6F73` / `#4F7C82`, denim `#3B4A5A`, brick `#984436`, charcoal
  `#2B2A28`. Shadows are sepia-brown, not grey-blue. No pure white, no pure
  black, no neon, no saturated primaries.
- **Proportions:** slightly stylised — about 7 heads tall, head, hands and feet
  a little larger than realistic, angular planes, simplified chunky forms. Not
  8-head realism, not chibi.
- **Wear with a reason:** red-clay dust low (hem, knees, boots, tyres, wheel
  arches), sun-bleach on top, rust in seams and bolts, wear on edges and
  handles.

---

## 2. Evidence required for every review

No render, no score. For each model send all of:

1. **Five renders in sheet order** — characters and vehicles: front, left
   side, back, right side, 3/4. Items and props: front, left, back, 3/4,
   top-down. Buildings: front, left, rear, right, 3/4 aerial. Same camera
   angle, scale and framing as the sheet; plain warm-grey backdrop; soft light
   from upper-left/front.
2. **One close-up** — face/chest for characters, hero surface for others.
3. **Wireframe + triangle count** taken from the exported GLB.
4. **In-game renders** on the real town ground, day light and night light.
5. **Side-by-side image** — sheet view beside the render at equal scale.

Test-scene renders with dramatic or rim lighting, a different backdrop, or
fancy materials are rejected. The reviewer opens the GLB too (extensions,
size, names, triangle count).

"Left" and "right" always mean the **model's own** left and right, never the
viewer's. "Left side" view = the side of the model's own left.

---

## 3. Scoring scale

| Score | Meaning |
|---|---|
| 10 | Exact match to sheet and Target look; no defect found. |
| 9 | One small cosmetic defect; reads correctly at gameplay distance. |
| **8** | **Pass.** Up to two small defects; the feature is correct and reads at gameplay distance. |
| 7 | **Fail.** Visible defect: soft silhouette, weak ink, plain or shiny surface, unclear detail. |
| 5 | **Fail.** Wrong or missing part, wrong side, plastic look, wrong colour family, over hard cap. |
| 0–3 | **Fail.** Wrong model, or the Target look is absent. |

Any **fatal defect** (section 5) caps the overall score at 5.

---

## 4. Checklist

### A. Silhouette

1. **Silhouette match.** Fill the renders solid black and compare with the
   sheet at equal scale. Front, left, back, right and 3/4 silhouettes match the
   sheet's hooks: cap brim, hair, hood, backpack/bedroll, satchel, vest hem,
   plate, knee pads, club, boot shape, antenna, roof rack, mirrors, etc. A
   missing hook or wrong outline fails.
2. **Far-read test.** At gameplay distance (character about 120 px tall,
   vehicle about 200 px wide), front, side and back are each identifiable by
   shape alone within 3 seconds. Blobby, capsule-like or generic fails.
3. **Shape hierarchy.** Big, medium and small shapes read in that order; forms
   are built from clean planes (angular jaw, blocky shoulders, cloth folds,
   boxy truck bed), not a smooth balloon or a stack of plain boxes/cylinders.
   Visible raw primitives fail — they look like placeholders.
4. **Pose and separation.** Characters in the sheet's relaxed A-pose; vehicles
   and items in the sheet's neutral stance. Arms clear of the torso, legs
   clear of each other, gear clear of the body, so every shape reads. Action
   poses or parts merged into the body fail.
5. **No floaters, spikes or holes.** Every part attaches to the model. No
   floating parts, no stray spikes or triangles, no open holes showing the
   inside, no zero-area faces.

### B. Match to the sheet

6. **Part inventory, one by one.** Tick every part named in the sheet and in
   the `models.json` brief. Example, Rider A: teal cap, mustard tee, olive
   vest and pockets, radio and antenna on the left chest, satchel and strap,
   knee patches, watch, fingerless gloves, repaired white sneakers. One
   missing part is fatal.
7. **Colours.** Each part's hue and value match the sheet and the palette.
   Every signature colour is unmistakable (teal cap / mustard tee / white
   sneakers; red bandanna; faded indigo hoodie; orange sneakers; etc.). No
   swap, no added colour, no washed-out or oversaturated cast.
8. **Patterns and colour blocks.** Plaid, stripes, hi-vis bands, hazard
   stripes, checker band, patches and cuffs follow the sheet in scale, count
   and placement, and wrap cleanly — no smear, no stretch, no pattern on the
   wrong side.
9. **Wear and story marks.** Every wear cue on the sheet is on the model in
   the same place: rust blooms, red clay, patches, tape, tears, tarp repairs,
   dents, peeling paint, kudzu, stains. Generic noise instead of the sheet's
   marks fails.
10. **Face and head (characters).** Same person as the sheet: skin tone,
    hair/cap/hat, glasses/goggles, mask/bandanna, facial hair, brow and
    expression. Eyes, brows, nose, mouth and ears are real geometry or a
    placed decal, readable in 3/4 and profile. Anime faces, mannequin faces
    or floating features fail.
11. **Clothing construction.** Collars, cuffs, hood, pockets, hem, seams,
    rolled sleeves, belts, laces, drawstrings and tears are real cloth forms
    (modelled or painted with volume), not flat lines on a tube.
12. **Gear is 3D.** Anything that breaks the silhouette or stands off the
    body on the sheet is modelled: satchel, backpack, bedroll, canteen, radio,
    shoulder plate, tool belt, goggles, wrench or club, straps, wheels, trucks,
    grille, mirrors, handles, roof racks. Gear painted flat where it should
    stand out fails.
13. **Nothing added, nothing held, no text.** No extra props or creative
    additions. Hands empty unless the brief says otherwise; holstered items
    stay holstered. No letters, numbers, logos, real brands, badges or
    protected marks on any model or texture; labels stay blank or unreadable
    painted marks.

### C. Symmetry and part count

14. **Left/right lock.** Every asymmetric part sits on the side given by the
    approved sheet and brief in model coordinates: satchel, radio, sleeve
    patch, shoulder plate, hip club, wrench, canteen, pouch, watch, flashlight,
    mismatched door, missing hubcap, taped crack, etc. Wrong side is fatal.
15. **180° flip test.** Render front and back. An asymmetric part that shows
    on the **same** side of the image in both views is on the wrong side in
    one of them. Fix that before scoring anything else.
16. **Pairs complete.** Arms, legs, hands, feet, ears, eyes, shoulders,
    wheels, headlights, mirrors, doors, pockets, knee pads, boots and gloves
    exist in exactly two, matched in shape, size, colour and position — unless
    the sheet says mismatched, in which case the mismatch is on the correct
    side.
17. **No duplicates.** No doubled geometry: no two necks, doubled belts,
    stacked faces, satchels on both hips, duplicated limbs, or mirrored copies
    of a one-sided item.
18. **No missing parts in any view.** Nothing disappears between views. Small
    named parts (antenna, drawstrings, laces, buckles, straps, cable, zip, cup,
    ring) exist in 3D wherever the sheet shows them.
19. **Attachment and normals.** Straps connect shoulder to bag; belt wraps
    the waist; both backpack straps cross both shoulders; antenna grows from
    the radio; every wheel touches the ground at the same height; handles
    attach to the fork. No detached parts, no interpenetration deeper than
    1 cm, no inside-out faces or flipped normals.

### D. Painted, hand-drawn look

20. **Hand-painted surface.** Every visible surface has deliberate painted
    brushwork: visible strokes, 2–3 value steps, dry-brush edges, canvas or
    paper tooth. Flat colour fills, raw material colours, photo textures,
    smooth default PBR shading or filter noise fail.
21. **Painted value shapes.** Light, mid and shadow are designed shapes with
    brush edges where the sheet has them: under the cap brim, jaw, hood, chest,
    cloth folds, hem, under gear, wheel wells. Airbrushed gradient-only shading
    fails.
22. **Painted ink detail.** Folds, seams, stitching, scratches, cracks, rust
    runs, dirt and wear are drawn with ink lines and hatching, not soft
    smudges. Marks look hand-made: uneven, dry, directional.
23. **Matte, never plastic.** Cloth, canvas, wood, skin, painted surfaces:
    roughness 0.85–1.0, metalness 0. Metal (steel, buckles, mirror, grille):
    painted highlights, roughness 0.7–0.9, no mirror reflections. No clearcoat,
    no specular hot spots, no env-map sheen, no wet or toy-plastic look in day
    or night light.
24. **Palette discipline.** Colours stay in the muted warm palette of
    section 1. No pure white (`#FFFFFF`) or pure black (`#000000`) fills; no
    neon, no saturated primaries; whites are bone/cream; darks are warm
    sepia/charcoal; shadows shift warm, not grey-blue. Large bright flat areas
    (a clean white plate or badge) fail; small accents keep the sheet colour.
25. **Materials read differently.** Skin, cloth, canvas, leather, rubber,
    painted metal, bare metal, wood and glass each read by painted surface
    (weave, grain, chips, rust, dent, crack). One shared noise or one material
    on everything fails.
26. **Wear logic.** Red clay and mud low (hem, knees, boots, tyres, wheel
    arches), sun-bleach high, rust in seams and bolts, wear at edges and
    handles. Random dirt stamps in the wrong place fail.
27. **Close-up quality.** The close-up render shows clean brush strokes,
    crisp painted lines, no pixel mush, no blur, no smeared or stretched UVs.

### E. Ink outline treatment

28. **Ink outline present.** A strong, continuous warm-black ink outline
    (about `#1A1410`–`#2B2A28`) around the outer silhouette in all five
    renders, delivered with the model (inverted-hull shell or painted into the
    texture). An outline that exists only as an engine post-effect does not
    count. No outline, grey/faint outline or harsh pure-black outline fails.
29. **Line weight hierarchy.** Outer contour is the heaviest line; interior
    lines (seams, panel gaps, folds) are thinner; face features (eyes, brows,
    mouth, wrinkles) are fine and sharp. Uniform hairlines or uniform thick
    lines everywhere fail.
30. **Line quality.** Lines feel hand-inked: small width changes, slightly
    broken dry-brush edges, confident strokes. No smooth vector/CAD line, no
    gaps in the contour, no wobbly or double lines.
31. **Outline stays clean.** No z-fighting or flicker. The outline never
    swallows eyes, laces, fingers, buckles or emblems. No outline around
    transparency. Consistent thickness at joints. No stray lines across forms
    that should merge (neck and collar, arm and sleeve, tyre and rim).
32. **Interior dark accents.** Ink-black shapes and hatching fill the deep
    places: eye sockets, under cap brim, under chin, hood interior, armpits,
    between gear and body, wheel wells, grille, exhaust, window recesses. The
    model reads as inked even with the engine outline off.
33. **No doubling.** If the engine adds its own outline, the model's outline
    must not stack into a fat blur. The in-game render is checked with the
    game's outline setting on and off.

### F. Polygon budget and web-game weight

Triangle count comes from the exported GLB (quads count as 2). **The budget
includes the outline shell and every part.**

| Class | Target triangles | Hard cap (fail above) |
|---|---|---|
| Hero rider (Rider A, player) | 6,000–12,000 | 16,000 |
| Other riders, Hollow, Raider | 4,000–9,000 | 12,000 |
| Skateboard, longboard | 800–2,000 | 3,000 |
| Bicycle, e-bike, ATV | 3,000–6,000 | 8,000 |
| Sedan, taxi, cruiser, SUV, pickups | 4,000–9,000 | 12,000 |
| Small items, loot, base pieces | 300–2,000 | 3,000 |
| Entrance props (sign, barricade, burned car, board) | 1,500–6,000 | 8,000 |
| Ordinary buildings | 2,000–10,000 | 15,000 |
| Large/landmark buildings (school, town hall, bank, church, storage rows) | 6,000–20,000 | 30,000 |

34. **Triangle cap.** The model is inside its class target (at most the hard
    cap, which scores 8). The count is reported from the GLB, not estimated.
    Above the hard cap is fatal.
35. **No placeholder density.** Curves are round enough at gameplay distance
    (8–10+ sides where the curve shows, round wheels, smooth heads/helmets,
    straps with thickness). Visible faceting or a "box person" / box car fails.
36. **Material and draw-call economy.** Target: one opaque atlas and one
    material per model; maximum 2–3 materials (the outline shell counts as one,
    optional glass as one). No per-part materials, no unused materials. Target:
    3 draw calls or fewer per model.
37. **Texture budget.** One atlas: 512 px max for small items; 1024 px standard
    for characters, vehicles, props and buildings; 2048 px only for the hero
    rider and the largest landmark buildings. No stretched UVs, no big empty
    atlas space, nothing over 2048 px.
38. **File weight and plain GLB.** Plain GLB only — no Draco, no meshopt, no
    external files. Exported size: hero, riders and vehicles ≤ 1.5 MB; small
    items and base pieces ≤ 400 KB; entrance props ≤ 1 MB; buildings ≤ 2.5 MB.
39. **Clean export.** Transforms applied (scale 1, rotation 0); modifiers
    applied; one joined mesh per material where possible; no hidden junk, no
    leftover construction objects, no n-gons, no loose vertices, no duplicate
    shells except the intentional outline shell; faces point outward.
40. **Runs in the game.** Loads in the web build with no console errors,
    renders with the right materials (alpha = 1, no black or pink parts), and
    passes the performance check in the in-game render: no visible frame drop
    on the target device, draw calls and triangles inside the budget.

### G. Size, scale, pivot and proportions

41. **Real-world scale.** 1 unit = 1 metre. Height, length and width within
    ±3% of the size in `models.json`. Character height, top of head including
    cap/hair to ground: A 1.75 m, B 1.80 m, C 1.72 m, D 1.78 m, E 1.70 m,
    Hollow 1.95 m, Raider 1.80 m. Off by more than ±5% is fatal.
42. **Relative size.** The seven characters keep their relative heights and
    builds (E shortest and leanest, Hollow tallest and thinnest, B and D
    broad/stocky). Vehicles and props keep their brief footprints and widths.
43. **Pivot, ground and facing.** Origin at the centre of the ground
    footprint. Feet, tyres, wheels and bases rest exactly on y = 0 (glTF):
    nothing sinks, nothing floats. Characters face the same way as the current
    riders (Blender +Y, glTF −Z); vehicles face front along the same axis.
44. **Sheet overlay.** Lay the render at 50% over the sheet view. Landmarks
    line up within 5% of model height: characters — top of head, chin, shoulder
    line, belt/waist, hip, knees, ground; vehicles — roof, beltline, wheel
    centres, wheelbase, bumpers; buildings — eaves, ridge, door and window
    rows. Off by more than 10% fails.
45. **Proportion lock.** Head-to-body ratio (slightly stylised), shoulder
    width, torso-to-leg ratio, hand and foot size (slightly generous), garment
    lengths, hat/hair volume, wheel diameter, cabin-to-body ratio, door and
    window sizes match the sheet within ±5%.
46. **Depth and thickness.** Depth matches the side views: no paper-thin
    straps, plates or pockets (straps 1–2 cm, satchel and backpack with real
    depth, tyres with real width, real bumper and roof-rack depth). Inflated
    or flattened parts fail.

### H. Game fit, rig and set consistency

47. **Rig and deformation (characters).** Rigged to the game's skeleton with
    clean weights. Idle, walk and skate poses do not tear shoulders, hips,
    knees or the hood. Gear follows the right bone (satchel with hip, backpack
    with chest, antenna with radio). Hands and feet keep their shape. No
    exploding vertices or weight cracks. Vehicles keep wheels at the axle
    positions the game animates.
48. **In-game readability.** In the real game renders (day and night, town
    ground) the model still reads: silhouette clear, signature colours
    identifiable, ink outline visible, painted surfaces visible, nothing blown
    out by the sun or lost in night shade.
49. **No overlap errors.** No z-fighting: patches, badges, pockets, decals,
    stripes, glass, plates and the outline shell are offset at least 2 mm from
    the surface below. No gaps at joins; nothing pokes through cloth that
    should cover it.
50. **Clean scene data.** Sensible object names; no debug empties, cameras or
    lights in the GLB; no animation data in static models; no unused embedded
    textures; small JSON overhead.
51. **Set consistency.** Put all seven characters (then each category) in one
    contact sheet. Same ink weight, same brush treatment, same palette
    saturation, same value range, same wear level. Any model that looks like it
    comes from a different game fails this rule.

---

## 5. Fatal defects (overall score capped at 5)

- Any briefed or sheet part missing, or a part that exists only in some views.
- Any asymmetric part on the wrong side (rules 14–15).
- A one-sided item duplicated on both sides, or an invented extra item.
- No ink outline, or an outline that comes only from an engine effect (rule 28).
- Shiny, glossy, plastic or bare-PBR look (rule 23).
- Flat colour or photo-noise surfaces instead of hand-painted work (rule 20).
- Wrong colour family on a signature part.
- Over the hard triangle cap, or placeholder density.
- Height off by more than ±5%, or the model does not rest on the ground.
- Text, letters, numbers, logos, real brands or protected marks.
- Not a plain GLB (Draco or meshopt).

---

## 6. Review sheet (copy for each model)

```
Model: ____________   Reviewer: ____________   Date: ____________
GLB / render set: ____________   Sheet version: ____________
```

| A (1–5) | B (6–13) | C (14–19) | D (20–27) | E (28–33) | F (34–40) | G (41–46) | H (47–51) | Overall = lowest | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | PASS / FAIL |

```
Rule | Score | View | Defect seen in the render | Required fix
-----|-------|------|---------------------------|-------------
     |       |      |                           |
```

**Verdict:** PASS only when all 51 rules are 8 or higher and there is no
fatal defect. Any rule at 7 or lower, or any fatal defect, is a FAIL and
gives one work order per failed rule. Fatal defects are fixed first.

---

## 7. Review loop

1. The modeler sends the evidence pack (section 2) for one model.
2. The critic checks fatal defects first, then scores rules 1–51 from the
   renders and the opened GLB.
3. Every rule below 8 becomes a work order: rule number, view, defect, fix.
4. The modeler fixes and re-sends all five views (one view changed = all five
   re-rendered).
5. The critic re-scores the failed rules and every rule the fix could touch.
   Repeat until every rule is 8 or higher.
6. Only then mark the model PASS. Save the score table in
   `concept_art/_reports/`. The local user's score overrides the critic's.

---

## 8. Concept-sheet review — 7 characters vs the Target look (15 Dec 2026)

Scope: the seven sheets in `concept_art/characters/`, scored against the
Target look above (not the 3D models). The sheets pass layout: 5 views in the
listed order, plain backdrop, empty hands, no text. They do **not** pass the
Target look. All seven read as polished semi-realistic studio illustration
(thin even brown lineart, smooth airbrush shading, clean neutral light), not
hand-painted ink comics.

| Sheet | Target-look score | Verdict |
|---|---|---|
| `rider-a-slate.jpg` | **6/10** | Closest of the set. Passes the character read; style and one side error still fail. |
| `rider-b-flannel.jpg` | **5/10** | Fail. |
| `rider-c-hoodie.jpg` | **5/10** | Fail. |
| `rider-d-workwear.jpg` | **5/10** | Fail. |
| `rider-e-summer.jpg` | **4/10** | Fail. |
| `hollow-swarm.jpg` | **4/10** | Fail. |
| `raider-night.jpg` | **4/10** | Fail. |

### What all seven sheets need to look more like the game

1. **Ink pass.** Replace the thin, even brown lineart with bold, variable-width
   warm-black ink: heavy outer contour, thinner interior lines, dry-brush
   breaks, heavy dark accents in eye sockets, under brows, under the cap brim,
   under the chin, in folds and around fingers.
2. **Paint pass.** Replace smooth airbrush blending with hand-painted value
   shapes: 2–3 steps per surface, visible brush strokes, hatched shadows,
   canvas/paper tooth. Painted wear (chips, scratches, torn seams) must look
   brushed, not airbrushed.
3. **Palette pass.** Pull everything into the muted, sun-bleached warm palette
   with sepia-brown shadows. Thin out the saturated colours: the bright yellow
   hi-vis vest, red-orange skin, vivid red plaid and neon-red eyes. Remove
   pure-white flat areas (road-sign plate, ID badge).
4. **Shape pass.** Move from idealised realism (symmetrical pretty faces,
   bodybuilder anatomy, smooth silhouettes) to slightly stylised comic
   proportions: about 7 heads, angular faces with strong brows and cheek
   planes, slightly oversized hands, feet and gear, simpler chunkier forms.
5. **Drift fix pass.** Correct the side errors below. Until a restyled sheet is
   approved, modelers follow the `models.json` brief for every left/right
   choice.

### Per-sheet fixes

- **Rider A — Slate (6/10).** Good palette scripting (teal cap, mustard tee,
   olive vest, denim). Needs: heavier ink, brushier paint, slightly more
   stylised face planes. Side error: the satchel sits on his **left** hip in
   the front, 3/4 and left-side views, on his **right** hip in the back view,
   and the brief says right hip. Pick one side (brief: right hip) and keep it
   in all five views.
- **Rider B — Flannel (5/10).** Reads as a clean, handsome catalogue model:
   bright red plaid, pale clean jeans, realistic face and anatomy. Needs: muted
   brick-red-and-sepia plaid, dirt and wear on the jeans, angular inked face,
   bolder brushwork. Drift: the **bedroll on top of the backpack is missing in
   the back view**; the leather glove is worn on one hand only in the 3/4 view
   and the gloves in the back pocket are never shown.
- **Rider C — Hoodie (5/10).** Good hood and headphones. Needs: hoodie is
   slate-blue, not faded indigo; pants are flat near-black (no painted values);
   face is realistic and smooth; almost no ink; brush texture missing. Drift:
   the **left-sleeve patch is on his left arm in the front/3-4 views but on
   his right arm in the back view**; the crossbody bag sits on his **left**
   hip (brief: right hip); the right-side view adds a large radio/keypad device
   inside the bag that no other view shows.
- **Rider D — Workwear (5/10).** Good gear layout (wrench and tape measure on
   the left hip in every view). Needs: hi-vis vest is too bright yellow — make
   it sun-faded ochre with scuffed, painted reflective stripes; the brown
   stains read as airbrushed splatter — draw them as ink/hatched wear; face is
   photographic — give it angular comic planes and heavier ink; add brushy
   value shapes on the tan trousers.
- **Rider E — Summer (4/10).** Needs: the body is muscular and sinewy (veins,
   defined legs) — redraw as **lanky** and slightly stylised; skin is
   saturated red-orange — pull to weathered warm tan; ink and brush texture
   missing. Drift: the **teal bandana is on both wrists** (brief: left wrist
   only); the **canteen is on his right hip in the front view but on his left
   hip in the back view**.
- **Hollow — swarm (4/10).** Needs: it reads as a classic neon-eyed zombie
   (bright glowing red dots, smooth even grey-green skin, clean intact plaid
   shirt, big clean white badge). Redraw in the Target look: sunken dark ink
   eye sockets with dull, dim ember eyes, mottled desaturated grey-green skin
   with painted chemical-burn blotches and heavy black hatching, truly ragged
   shirt and trousers, bone-toned grimy badge. Keep it original — not a copy of
   a *Walking Dead* walker. Drift: **both boots in four views, one boot and
   one bare foot in the 3/4 view**; the plaid shirt reads solid rust-brown in
   the 3/4 view; the waist wraps change between views.
- **Raider — night (4/10).** Needs: the whole figure is one flat tan-brown
   value (jacket, pants, boots, backpack) — separate values: dark tyre-tread
   vest and charcoal gloves against a faded brown jacket and lighter canvas
   trousers; muted rust-red bandanna; the shoulder plate is a clean bright
   white rectangle — make it a bent, scratched road-sign plate in weathered
   cream/rust; bolder ink and painted wear. Drift: the plate is clear on his
   left shoulder in the front view but **absent in the left-side view** (where
   it must be most visible) and not readable in the 3/4 view; the **pipe club
   hangs at his right hip in the front view but on his left side in the back
   view**.

**Decision:** 0 of 7 character sheets pass the 8/10 Target-look mark (range
4–6). Run a restyle pass on the seven character sheets before final models are
built from them. Modelers can start blockouts from the current sheets now,
but the side locks come from the `models.json` brief, and no model gets a PASS
until its restyled, approved sheet exists.
