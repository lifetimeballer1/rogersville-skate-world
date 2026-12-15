# Critic report — item, vehicle and building concept sheets

Date: 2026-12-15. Critic: Art Director. Standard:
[REVIEW_STANDARD.md](../REVIEW_STANDARD.md) — Telltale's *The Walking Dead* target
look (warm-black ink contours, painted value shapes, muted warm palette, slightly
stylised comic forms). Pass mark is **8/10**; **anything below 8 fails**.

**Scope:** 24 of 24 item sheets (`concept_art/items/`), 12 of 12 vehicle sheets
(`concept_art/vehicles/`), 23 of 35 building sheets (`concept_art/buildings/`).
**Result: 0 of 59 sheets pass.** Scores run from 2 to 6. The scores are for the
concept sheets (design + Target look + same-design-in-every-view), not for a 3D
model.

**Building sheets not reviewed (not made yet, 15):** farmhouse, town-hall,
sports-complex-fieldhouse, hometown-fuel, bluebird-fuel-and-mart, route-72-grill,
hearthstone-pizza, casa-rosita, corner-pocket-billiards, shoals-family-dental,
creekbank-winery, auto-parts-store, broken-span-bridge, north-gate-checkpoint,
cemetery-gate.

---

## Fix these seven things on every sheet first

1. **Ink pass.** All 59 sheets have thin, soft or missing line work. Draw a bold
   warm-black outer contour (`#1A1410`–`#2B2A28`), thinner interior lines and
   heavy black accents in eye sockets, recesses, under eaves and in folds.
   Hatching in shadows. No smooth 3D-render look.
2. **Paint pass.** Replace smooth airbrush gradients and PBR sheen with painted
   value shapes: 2–3 flat steps per surface, visible brush strokes, dry-brush
   edges, chipped paint with painted highlights. Matte only.
3. **Palette pass.** Mute saturated accents: red jerrycans and plates, bright
   blue barrels/jugs, pure-white labels/badges/plates, bright orange fire, brass
   parts. No pure white or pure black. Shadows warm sepia, not grey.
4. **Layout pass.** Five views in **one horizontal row**, equal scale, one
   shared ground line, full model in frame, in the order listed in
   `models.json` (`views`). No 2×3 grids, no 6- or 7-panel sheets, no collages,
   no duplicate angles, no empty canvas with the model in a small corner, no
   toppled or floating views. "3/4 aerial" is required for buildings; "top-down"
   is required for items; characters/vehicles use both side views.
5. **No-text pass.** Zero readable words, numbers, plates, branded badges or
   gibberish lettering. Blank signs, blank labels, blank plates.
6. **One-design pass.** Pick one setting per part (door open or shut, cargo set,
   roof sign, awning side, railings, sign board, pipes, caps) and keep it in
   **all five views**. Every part that shows in one view must show in the
   others where it would be visible.
7. **Brief pass.** Check the `models.json` brief line by line. Many sheets are
   missing named parts or show the wrong object (pier, bays, crew cab, cans,
   parts cluster, hose tower).

**Banned text / badges found (remove before redo):**
- Readable words: `prop-town-sign` ("ROGERSVILLE / AFTER THE QUIET"),
  `prop-bridge-out-board` ("ROGERSVILLE"), `deli-mile` ("ROGERSVILLE",
  "DELI MILE"), `cypress-savings-bank` ("CYPRESS SAVINGS BANK" carved),
  `police-cruiser` (trunk and fender badges + gibberish band), `farm-pickup`
  (letters/digits on the licence plate).
- Brand-like badges or tiny lettering: `sedan`, `suv`, `pickup`,
  `prop-burned-car`, `loot-fridge`, `atv`, `ebike`, `high-school` (plaque),
  `pinewood-outlet` (awning / door header), `deli-mile` (menu board).

---

## Ranked list — worst first

### 2/10 — rebuild the sheet

- **buildings/redrock-fuel.jpg — 2/10.** The 5 panels show separate pieces, not
  one station: kiosk alone (2 views), canopy + pumps with no kiosk (2 views),
  one combined view; everything is tiny in an empty canvas. **Fix:** one row of
  5 views (front, left, back, right, 3/4 aerial) of the whole station — canopy
  with blank brick-red fascia, kiosk with charred roof edge, 2 pump islands,
  fill caps, blank price pylon, sandbags — together in every view; fill the
  frame; keep red-clay ground.

### 3/10 — fail hard

- **buildings/fishing-pier.jpg — 3/10.** Wrong object: a small stilt shack
  (~4 m) instead of an ~18 m timber pier; no lake water, reeds or mossy edge
  (red dirt instead); no boat cleat, fish crates or missing/replaced planks;
  props come and go. **Fix:** long timber pier on crooked pilings over green
  water with reeds, missing and replaced planks, pitched-roof fish-cleaning
  shelter at the far end, stacked crates, rope cleat, lantern post and blank
  sign board; 5 equal views.
- **items/prop-town-sign.jpg — 3/10.** Board reads "ROGERSVILLE / AFTER THE
  QUIET" (banned text); only 4 panels, no top-down; the 3/4 panel shows the
  sign toppled while the others stand upright; vines switch posts. **Fix:**
  unreadable fading paint strokes only; 5 upright views in one row; same vines
  on the same post; keep sagging corner, scrap braces, blank emblem.
- **items/prop-bridge-out-board.jpg — 3/10.** Board reads "ROGERSVILLE"
  (banned text, and wrong for a bridge-out board); 6 panels in 2 rows, no
  top-down; sandbag count and plank layout change each view. **Fix:** 5 views
  in one row (front, left, back, 3/4, top-down); unreadable dark paint strokes
  only; lock 2 posts, wide board, reflective orange stripes and 2 sandbags
  per foot.
- **buildings/deli-mile.jpg — 3/10.** Sign reads "ROGERSVILLE" in one view and
  "DELI MILE" in another; menu board has script lines; the sign board vanishes
  or blanks between views; bench and sandwich-board counts change; 6 panels, no
  side or back. **Fix:** 5 elevations in one row; blank sign and blank menu
  board; one bench + one sandwich board on the same side; keep striped awning,
  tile base, roof vent.
- **buildings/cypress-savings-bank.jpg — 3/10.** Carved "CYPRESS SAVINGS BANK"
  lettering on the pediment in one panel (banned text); the drive-through
  canopy (right side) is missing from every front view; 4 near-identical fronts
  + 2 three-quarters; barricades, tarp and sandbags change every view. **Fix:**
  5 views; blank pediment; show the canopy on the right wherever it would be
  visible; lock one barricade/tarp/sandbag group; keep round vault door, 4
  columns, tall tinted windows.
- **buildings/high-school.jpg — 3/10.** Two different buildings are mixed: a
  2-storey gable-front schoolhouse (4 views) and a long 1-storey flat-roof
  school (2 views); no gymnasium block; roof mast changes shape; letter-like
  plaque above the door. **Fix:** one long low red-brick school — 2-storey
  central entrance bay, flat roofs, gym block with high gable roof, improvised
  roof mast with guy wires; 5 views; blank plaque, no mascot.
- **items/prop-quarantine-barricade.jpg — 3/10.** 6 panels; only 1 striped
  sawhorse (brief: 3); no open skateboard gap; tarp coverage and cone count
  change in every panel; jersey barriers turn into sandbag piles; red dirt
  instead of the asphalt strip. **Fix:** 5 views in one row — 2 jersey
  barriers + 3 orange-white sawhorses + sandbags + tarp-wrapped chain-link +
  2 cones + one clear gap, identical in all views; dusty asphalt strip.
- **items/prop-burned-car.jpg — 3/10.** 6 panels, none of the listed views (no
  top-down, no true side); hood open in 2 views and shut in others; tyres are
  round and inflated (not melted on bare rims); salvage tarp/wood patch sits in
  a different window each view; white plates + oval badge. **Fix:** 5 views in
  one row; hood warped open in all; melted tyres on bare rims; one fixed tarp +
  wood patch on the same window; remove badges and plates; charcoal + rust only.
- **items/item-parts.jpg — 3/10.** Wrong object: an assembled brass/copper
  motor-gearbox machine with spool and stand, not a loose pile of parts; flat
  layout in one panel vs assembled machine in the rest; shiny brass instead of
  greasy dark steel. **Fix:** one loose cluster — 2 rusted gears, pulley,
  V-belt coil, bearing, bolts, small electric motor with cut wires; dark greasy
  steel with small brass and teal accents; same cluster in all 5 views.
- **items/item-food.jpg — 3/10.** One tin can only (brief: 3 cans + ration
  pack); bright red fresh apple appears only in 2 views; dried orange slice
  added; pulled-back lid only in the top view. **Fix:** all 3 dented cans (one
  with lid pulled back) + cloth ration pack tied with string + jerky in wax
  paper + dried apple, same layout in all 5 views; muted apple brown-red, no
  orange slice.
- **items/base-bedroll.jpg — 3/10.** No front, back or 3/4 elevations: the row
  is top, side, top, side, top; lantern missing in one top view. **Fix:** 5
  views in the listed order (front, left side, back, 3/4, top-down); lantern at
  the head in every view; keep olive blanket, tarp pillow, wooden frame, 2
  leather straps.
- **items/base-garden-plot.jpg — 3/10.** 6 panels with two near-identical 3/4s
  and two top-downs; no side/back/front elevations; watering can and trowel
  come and go; trellis in 2 views only; marigold and bed layout changes.
  **Fix:** 5 views in one row; lock one layout — 4 rows + staked beans, same
  marigold spots, trowel + watering can at the same corner, trellis at the
  same end.
- **vehicles/longboard.jpg — 3/10.** Only 4 panels: two top views (one
  duplicate) + two 3/4 top; no bottom, side profile or front end; tarp roll +
  bottle missing in the top views (empty net); wheel tape changes. **Fix:** 5
  views in listed order; cargo net with tarp roll + bottle in all views; lock
  wheel tape and mismatched wheels; show cloth-wrapped front truck.
- **vehicles/taxi.jpg — 3/10.** 4 panels only (front, rear-3/4, rear, side);
  roof sign only in the first 2 views, roof cargo only in the other 2; no
  primer-grey rear door in any view. **Fix:** 5 views (front, left, rear,
  right, 3/4); blank roof sign + roof rack with duffel + tool box together in
  all views; add the primer-grey rear door on one fixed side; checker band
  stays level.
- **vehicles/pickup.jpg — 3/10.** All panels are 3/4 or rear (no straight
  front, side pair); single cab, brief says crew cab; bed cargo changes every
  view (empty / crate+rope / barrel+spare / crate+spare / empty); snorkel pipe
  only in panel 1; oval badges. **Fix:** crew cab (4 doors); 5 views in one
  row; bed always holds crate + blue barrel + rope coil + spare tyre in the
  same spots; remove snorkel and badges.
- **vehicles/farm-pickup.jpg — 3/10.** 6 panels with two right-side views (one
  empty bed, one loaded); no left side or straight front; shovel/hoe move from
  front fender to hanging off the rear to the bed and change count; spare tyre
  appears only in the rear view, stuck outside the bed; readable plate
  letters/digits. **Fix:** 5 views; shovel + hoe lashed to the left bed side in
  all; hay bale + burlap sacks always in the bed; remove the spare tyre; blank
  plate.
- **buildings/fire-station.jpg — 3/10.** No hose drying tower in any view; 6
  panels (4 fronts + 2 three-quarters), no side or back; bays change (open /
  boarded / closed); shield plaque missing in one front; bay door drawn as a
  broken wooden door. **Fix:** 5 elevations; add the slender hose tower; two
  roll-up bays (left one dented, stuck half open) identical in all views; blank
  shield plaque above.
- **buildings/pinewood-outlet.jpg — 3/10.** 5 panels: four near-identical
  fronts + one 3/4 (no side or back); building tiny in the bottom third of a
  blank canvas; flatbed cart missing in one view; window breakage changes;
  lettering-like marks on awning and door header. **Fix:** fill the frame; 5
  views (front, left, back, right, 3/4 aerial); one fixed broken-window set +
  boarded patches; 2 flatbed carts; remove all marks.
- **buildings/self-storage.jpg — 3/10.** Six 3/4 panels of small 3–5 door
  sheds; brief wants two long rows (~40 m each); massing changes each panel; no
  elevations; sign board and gate come and go. **Fix:** 5 views of two long
  single-storey rows with repeating roll-up doors, flat corrugated roofs,
  blue-grey walls + rust-red trim; perimeter chain-link + sliding gate + blank
  sign board in every view.
- **buildings/sunshine-car-wash.jpg — 3/10.** One bay instead of three; side
  and rear views drop the blank sign band and the equipment room; brushes, coin
  boxes and drain grates change; tiny in a blank canvas. **Fix:** fill the
  frame; 5 views of a 3-bay wash; 3 soap arches + brush curtains + coin posts +
  equipment room with roof vent + blank sign band in all views; fixed puddles
  and grates.
- **vehicles/police-cruiser.jpg — 3/10.** 7 panels (4 + 3), duplicates; brand
  badges/text on trunk and fenders + gibberish lettering across the rear of one
  view (banned text); light bar only in front/rear views and all-red in one
  front; roof rack only in side views; spotlight shows on both the left and the
  right side. **Fix:** 5 views in one row; blank hood, trunk and doors; no
  text; one red + one broken blue beacon; roof rack + crate + spotlight on the
  driver's (left) side only; push bar in all front views.

### 4/10 — fail

- **items/base-campfire.jpg — 4/10.** 6 panels; tin pot and tripod missing in
  the raised and top-down views (pot sits on the grate or vanishes); grill
  grate missing in 4 views; live orange fire added (brief: charred logs + grey
  ash). **Fix:** 5 views in one row; same stone ring, grate on stones, tin pot
  on rebar tripod, charred logs + grey ash; no flames.
- **items/base-stash.jpg — 4/10.** Padlock and chain missing in 2 panels
  (replaced by rope); repeated front views; no side, back or top-down. **Fix:**
  5 views in order; chain + padlock on the front in every view; rope handles on
  both sides; blank stencil mark; olive tarp half over the lid stays put.
- **items/base-gate.jpg — 4/10.** 4 panels only; padlock missing in 3; no 3/4
  or top-down; hazard paint switches posts. **Fix:** 5 views; chain latch +
  padlock on the latch side in all; orange-white hazard paint on the same post
  edges.
- **items/base-water-collector.jpg — 4/10.** 4 panels, no top-down; the "back"
  view shows the spigot and cup again (duplicate front); no cloth filter
  visible; barrel blue too bright. **Fix:** 5 views; spigot + cup + cloth
  filter on the front only; mute barrel blue to sun-faded.
- **items/loot-fridge.jpg — 4/10.** Door closed in front/side/rear views but
  open (with towel) in the 3/4 and bottom view; brand badge top-right and tiny
  printed label inside; top view is the fridge lying on its back. **Fix:** door
  open a crack with shelves + slumped towel in every view; remove badge and
  printed label; true top-down view.
- **items/loot-duffel.jpg — 4/10.** 4 of 5 panels are end-on views (duplicates);
  no proper side or back; shoulder strap + buckles only in 2 views; red clay
  blotches read as red paint. **Fix:** 5 views (front, left, back, right, 3/4,
  top-down); shoulder strap + grab handles in all; dust in muted tan-red.
- **items/loot-fuelcan.jpg — 4/10.** Cap changes (screw cap / pour spout / cap
  with handle); blank label changes size and moves (front, back, side, top);
  embossed rectangle in one view; red too bright. **Fix:** one screw cap + taped
  spout + 3-bar handle; one torn blank label on the front; fade red toward
  brick; correct all 5 views.
- **vehicles/skateboard.jpg — 4/10.** Collage of 7 images, not 5 views in a
  row; no 3/4 top or front end; wheel colours/positions change; tool roll sits
  on top of the deck in some views; orange stripe on top and underside. **Fix:**
  5-panel row (top, bottom, side profile, 3/4 top, front end); teal underside
  only; grip + orange stripe on top only; cream + orange wheels in fixed
  corners; tool roll + cord under the deck.
- **vehicles/bicycle.jpg — 4/10.** Two different builds: basket + bottles + big
  olive duffel + white-rag saddle + headlight in some panels; plain saddle,
  small brown roll, no basket in others; 5 panels in 2 rows; no front or rear;
  step-through city bike. **Fix:** one mountain-bike build with every listed
  part in 5 views in one row; same basket contents, saddle rag, light and
  duffel in all.
- **vehicles/ebike.jpg — 4/10.** Tall grey battery box on the rear rack only in
  2 of 5 views (gone or swapped for a brown bag in the rest); no headlight in
  any view; basket contents change; plain brown seat (not duct-taped); sticker
  on the battery box. **Fix:** battery box + duct tape + wiring + hub motor +
  taped headlight in all 5 views; remove sticker; same crate contents; tape the
  seat; 5 views in listed order.
- **vehicles/atv.jpg — 4/10.** Only 4 panels (empty 5th cell), no rear view;
  front rack empty in front view, bag in side views, bag + bundle in 3/4;
  jerrycan never shown; rear rack empty in left-side view, loaded in
  right-side/3/4; white decals on fenders; seat tape only in 2 views. **Fix:**
  5 views; front rack with jerrycan + tool box, rear rack with rope bundle,
  duct-taped seat, cracked headlight in all views; remove decals.
- **vehicles/sedan.jpg — 4/10.** 6 panels, left-side view duplicated, no rear
  view; roof cargo changes every view (1 jug / jerrycan + jug / brown + red /
  red); all 4 wheels bare steel so the missing front-left hubcap is not
  visible; oval grille badge + grille text plate. **Fix:** 5 views; tarp + 2
  blue water jugs + 1 jerrycan in all; hubcaps on 3 wheels, bare steel rim on
  front-left; blank grille.
- **vehicles/suv.jpg — 4/10.** 6 panels in 2 rows; no right-side view (4
  left-side shots); roof load changes (1 jug / tarp + jug / tarp + 2 jugs +
  jerrycan); one panel loses the brush guard and spare and grows a grey flap at
  the rear; grille badge + fender badge. **Fix:** 5 views with both sides;
  brush guard, tarp bundle, 2 water jugs, spare on rear door, tinted rear glass
  + tape crack in all; remove badges and the grey flap.
- **vehicles/trail-suv.jpg — 4/10.** Layout is right (5 in a row) but views are
  front, front, rear, rear, 3/4 (no sides); roof basket load changes (5 cans /
  empty / 2 + spare / 2 / 2); no raised air intake; plates straight, not bent;
  body is a near copy of a Land Rover Defender. **Fix:** 5 views with left and
  right sides; 2 jerrycans + spare in the basket in all; add the raised intake;
  bend the blank front plate; restyle the body.
- **buildings/apartment-block.jpg — 4/10.** 6 panels, 5 near-identical fronts
  of a small 2-storey house; deck/stairs missing in one panel, railing missing
  in another; AC units move and vanish; only 1 door per level (brief: 4),
  wooden stair (brief: metal landing); reads as a duplex, not an 18 m block.
  **Fix:** one 4-door-per-level block, metal stair and landing, fixed AC units
  and shutters, 5 views.
- **buildings/char-and-grill.jpg — 4/10.** 4 views only + a loose dirt strip
  across the top row; pylon sign huge in one view, small in another, gone in
  the 3/4; umbrellas change count and colour. **Fix:** 5 views; one pylon with
  flame-burger emblem at fixed size and place; 3 fixed umbrellas; remove the
  dirt strip.
- **buildings/commercial-storefront.jpg — 4/10.** 6 panels (4 fronts + 2
  three-quarters); no side or back elevations; boarded/broken windows change;
  blank sign board missing in one view; extra side door appears in one view.
  **Fix:** 5 views; one fixed window set (left smashed + plywood, right glass),
  one alley door, blank signboard in all.
- **buildings/country-church.jpg — 4/10.** 5 panels in a row, but 3 are
  gable-front views (no true side elevations); steeple missing in 4 of 5; roof
  colour switches brown/grey; some windows amber, some boarded. **Fix:** real
  side elevations (long nave wall); steeple at the front in every view; one
  roof tone; fixed windows; blank sign board.
- **buildings/garage-shed.jpg — 4/10.** 6 panels; garage door has 3 designs
  (peeling roll-up, panelled wood with windows, plain double door); tyres and
  hose change place and count; roof patch in 2 views only. **Fix:** 5 views;
  peeling dented roll-up door every time; hose coil left, 2 tyre stacks right;
  one scrap patch on the roof.
- **buildings/lakeside-cabin.jpg — 4/10.** 6 panels (5 fronts + 1
  three-quarter); door closed/open changes; paddle, rain barrel, chimney and
  woodpile come and go; porch roof differs. **Fix:** 5 views (front, left,
  back, right, 3/4 aerial); sagging screen door, paddle by the door, barrel
  right, firewood left, tin chimney in all.
- **buildings/metal-barn.jpg — 4/10.** 6 panels (5 fronts + 1 three-quarter);
  no side or back; hayloft vent open (black hole) in one panel; bale count
  changes (2–4); hose coil switches sides; door slit width changes. **Fix:** 5
  views; louvered vent, sliding door open the same crack, 3 bales left, hose
  coil right in all.
- **buildings/mobile-home.jpg — 4/10.** Panels 1–5 show a short cottage; panel
  6 shows a long single-wide; steps, awning and skirting differ. **Fix:** one
  long single-wide (~16 m) with fixed awning, cinder-block steps, skirting +
  scrap patch, rain barrel, in 5 views.
- **buildings/orchard-coop-stand.jpg — 4/10.** 6 panels (5 fronts + 1
  three-quarter); roof switches between shallow lean-to and steep gable; hand
  pump only in 2 views; spoon chime moves and vanishes; crates, bins and seed
  packets change; no side or back. **Fix:** 5 views; sagging lean-to
  corrugated roof; pump on right pad, stacked sacks, 1 crate, chime and blank
  sign in all.
- **buildings/park-pavilion.jpg — 4/10.** 6 panels; roof is brown shingle in 5
  views and corrugated tin in the 3/4; grill only in 2 views; park sign missing
  in one; kudzu corner moves. **Fix:** 5 views; weathered tin roof, 2 tables +
  charcoal grill, blank sign, kudzu on the left-front corner in all.
- **buildings/public-library.jpg — 4/10.** 6 panels, all 3/4 views; walls
  switch from all-stone to red brick between panels; book-drop box only in 3
  views; vines and boarding move. **Fix:** 5 views (front, left, back, right,
  3/4 aerial); one material scheme (stone front + brick sides, or all stone);
  book drop right of the steps in all.
- **buildings/ranch-house.jpg — 4/10.** 6 panels (5 fronts + 1 three-quarter);
  front mirrors between panels (door and boarded window swap sides); porch and
  tarped woodpile in some views only; carport absent. **Fix:** 5 views; one
  front with attached corrugated carport, boarded picture window, cinder-block
  stoop, tarped woodpile on the same side.
- **buildings/shoals-tire-and-wheel.jpg — 4/10.** 6 panels (5 fronts + 1
  three-quarter); one bay only (brief: two bays); wheel emblem on the sign
  redrawn differently in one panel; fence side and tyre-stack counts change;
  door open state varies. **Fix:** 5 views; two bays (left open showing dark
  service bay, right closed); same 4-spoke tyre silhouette on the blank sign;
  fixed fence and stack counts.
- **buildings/sombrero-express.jpg — 4/10.** 6 panels (2 fronts + 4
  three-quarters); tarp awning moves sides and multiplies; boarded/open windows
  change every view; tower openings change. **Fix:** 5 views; tarp awning over
  the right front window, one boarded side window, fixed tower arches and hat
  emblem.

### 5/10 — fail

- **items/base-fence.jpg — 5/10.** No top-down; hazard stripe moves from the
  rails to the posts and the corrugated sheet grows in the 3/4 view; two side
  profiles. **Fix:** 5 views; hazard stripe on the same rails; sheet and
  chain-link strip same size; add top-down.
- **items/base-workbench.jpg — 5/10.** 4 panels, duplicate front views, no
  back or 3/4; a stray crank sticks out sideways in one view; tool layout
  changes. **Fix:** 5 views; remove the stray crank; lock pegboard tools, vise,
  lantern and shelf contents.
- **items/loot-crate.jpg — 5/10.** No top-down; the 3/4 panel is tipped on a
  corner and floating; tarp and rope shift. **Fix:** 5 views; crate upright in
  all; tarp corner + rope handle on the same side; add top-down.
- **items/item-water.jpg — 5/10.** Top fitting changes (tap vs plain cap in
  the back view); rope belt only in 2 views; cup moves sides; crack moves.
  **Fix:** 5 views; tap, rope carry handle + rope belt, cup with carabiner on
  the same side, crack at the same spot.
- **items/item-meds.jpg — 5/10.** Two front views, no top-down; scissors,
  bandages and blister pack only in panel 1; white patch with green stripe only
  in 2 views. **Fix:** 5 views; fixed set — pouch + green-stripe patch + gauze
  + bottle + scissors + bandages + folded cloth; no blister pack; top-down
  view.
- **items/item-fuel.jpg — 5/10.** Rag missing in 2 views; cream stencil
  wanders (front, back, side) and wraps the top; can wider in back view.
  **Fix:** 5 views; one rag in the handle, one blank rectangle on the front,
  same proportions.

### 6/10 — closest to passing, still fail

- **items/item-scrap.jpg — 6/10.** Best ink and muted paint in the items.
  Drift: teal can only in 1 view (peeks in 1, becomes a white can in another,
  absent in the first); hinge in 3 of 5; pipe count/colour changes. **Fix:** one
  fixed bundle in all 5 views — same 2 copper pipes, 1 teal crumpled can,
  hinge, coil, wire, bolts; top-down view.
- **items/item-wood.jpg — 6/10.** Side view shows 3 rope loops (others 2);
  bent nail in 2 views only (second nail added in one); no top-down. **Fix:** 5
  views; 2 rope loops, 1 bent nail, same 3 logs + 1 split plank.
- **items/loot-toolbox.jpg — 6/10.** Five views in one row. Label stickers
  shift slightly between views; faded red still a bit bright; needs the ink
  pass. **Fix:** lock sticker placement, mute red toward brick-oxide, bold ink
  contour + hatch wear.

---

## Next step

Redo in this order: **2/10 and 3/10 sheets first** (wrong object, banned text,
wrong view set), then 4/10 (part drift), then 5/10 and 6/10 (small drifts + ink
and paint pass on everything). Every sheet needs the ink, paint, palette and
layout pass even where the design is sound. Re-submit with the 5-view sheet and
the sheet artist's change list; the critic re-scores only the failed rules.
