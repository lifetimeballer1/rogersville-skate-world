# SWARM3 2026-12-14 — Build palette piece readability (8 pieces)

> HEAD verified `93fc92e` (`git rev-parse --short HEAD` + `.git` grep; full
> `93fc92e5f54d…`). Cloud/light: static audit only — no browser, no code edits.
> Scope: palette rendering in `web/game.js` + piece data/builders in
> `web/base.js` / `data/game/base_pieces.json`. Prior flags carried in:
> afford-state dimming (`SWARM3_20261214_access.md:49-51`, still unfixed at
> this HEAD), UX M1 landing/strip spec (`SWARM2_20261214_ux_m1.md`, spec only,
> NOT applied — current palette is still the 216px column, `game.js:5007-5012`).

## Verdict: NEEDS REVISION for first-time phone builders — PASS on text presence, FAIL on comprehension

Mechanically complete: all 8 pieces render a text label + resource cost,
≥44px targets, screen-reader attrs present. But a first-time builder cannot
learn from the palette **what a piece does, how tough it is, or how big it
is**, and the two states they must judge at a glance are sighted-player
color/opacity-only (unaffordable = dimmed, armed = gold tint). That was
flagged before (`access.md:49-51`) and is unchanged at `93fc92e`. The M1
56px strip redesign as spec'd (`ux_m1.md:107,343-344`) makes the text fit
worse unless paired with the slices below — it inherits the current
`label · cost` string verbatim.

## Glossary (≤6)

- **Piece** — one of the 8 buildable types in `base_pieces.json:4-11`.
- **Armed** — piece type chosen as ghost (`setGhostType`); gold-tinted button.
- **Afford-state** — whether the wallet (`game.js:4226`) covers `rec.cost`.
- **Ghost** — the placement preview box in 3D (`base.js:255,566-568`), not the piece shape.
- **Walk-through / solid** — `BASE_WALKTHROUGH = {campfire,bedroll,garden_plot}` (`game.js:4474`); all other pieces block.
- **Strip** — the M1-spec 56px bottom piece bar (`ux_m1.md:107`), not yet in-tree.

## Per-piece display audit

Rendering (all rows identical code path): buttons built once in
`buildPalette()` (`game.js:5059-5079`) from `base.listTypes()`; text is
`icon + rec.label + ' · ' + costStr` (`:5065,5071`, 12.5px, `min-height:44px`,
`:5063-5064`); grid is 2-col in a 216px column (`:5009-5010,5058`), so each
cell ≈97px wide and long labels wrap to 2–3 lines. **No piece shows hp,
footprint (w×d×h), or a purpose description on its button** — `listTypes()`
returns the full record (`base.js:672`) but the loop discards everything
except `type/label/cost` (`game.js:5059-5071`). Seed wallet
wood10/cloth6/metal2 (`game.js:4226`) makes only Workbench unaffordable.

| Piece (label) | Icon glyph | Button text today (seed-wallet state) | hp / size in data — NOT on button | 3D builder (placed shape only) |
|---|---|---|---|---|
| Campfire `json:4` | `▲` `game.js:5035` | "▲ Campfire · 5 wood" — affordable | hp60, 1×1×0.5m | stone ring + cone `base.js:71-83`; walk-through |
| Bedroll `json:5` | `▬` `:5035` | "▬ Bedroll · 4 cloth" — affordable | hp40, 2×1×0.25m | cloth slab+pillow `:84-91`; walk-through |
| Stash `json:6` | `■` `:5035` | "■ Stash · 6 wood" — affordable | hp80, 1×1×0.8m | lidded chest `:92-102`; solid |
| Fence `json:7` | `▮` `:5035` | "▮ Fence · 4 wood" — affordable | hp80, 2×0.3×1.1m | posts+rails `:103-110`; solid |
| Gate `json:8` | `▯` `:5036` | "▯ Gate · 6 wood 2 metal" — affordable (exactly 2 metal) | hp120, 2×0.3×1.2m | posts only; shell draws leaf `:111-120`; solid, openable |
| Workbench `json:9` | `▭` `:5036` | "▭ Workbench · 8 wood 4 metal" — **dimmed .45, no text cue** (metal 2<4) | hp100, 2×1×0.95m | table+metal boxes `:121-132`; solid |
| Water Collector `json:10` | `●` `:5036` | "● Water Collector · 3 cloth 2 metal" — affordable, longest label (wraps hardest in 97px cell) | hp70, 1×1×1.1m | barrel+cone roof `:133-142`; solid |
| Garden Plot `json:11` | `▦` `:5036` | "▦ Garden Plot · 4 wood" — affordable | hp50, 2×2×0.35m (largest footprint) | soil bed+cones `:143-155`; walk-through |

Cross-cutting rendering facts:

- **Icons** are unicode geometric shapes in an `aria-hidden` span
  (`game.js:5066-5069`), deliberately no emoji/assets (`:5031-5033`); missing
  glyphs fall back to `■` (`:5067`) — i.e. to Stash's own icon. No per-piece color.
- **Afford-state**: `refreshPalette()` sets `aria-disabled` (`:5122`) →
  CSS `opacity:.45` on the whole button incl. cost text (`:5002`,
  `:5011-5012` area). Button is NOT `disabled` — tap still toasts
  "`<label>` needs `<missingCost>`" (`:5073`; full cost, not the shortfall delta).
- **Armed-state**: `aria-pressed` (`:5123`) + inline bg `#7a5b24` vs `#2b333b`
  (`:5124`) — tint-only for sighted players.
- **hp surfaces elsewhere, never pre-placement**: selected-piece Repair label
  `hp x/max` + repair cost (`:5115-5117`), repair toast (`:4686`), raid banner
  (`:4934`). Player learns durability only after building and selecting.
- **Ghost ≠ shape**: armed piece previews as a plain scaled box
  (`base.js:255-259,566-568`, green/red only) — footprint+height readable
  there, silhouette/glyph meaning only after committing.
- **Wallet line** above grid (`:5100`, 12.5px): "Wood N · Cloth N · Metal N" —
  capitalised names, no low-stock tint, no per-piece "you have/need" delta.

## Top 5 comprehension gaps (first-time builder)

1. **No role/purpose text exists anywhere.** `base_pieces.json:4-11` has only
   label/size/cost/hp (no `desc` field — grep: no hits); no station consumer
   reads campfire/bedroll/stash/workbench/water/garden as function (only
   walk-through set `game.js:4474` and raid-damage priorities `:4711,4891-4894`).
   "Stash does what? Workbench crafts what? Gate vs Fence besides cost?"
   unanswerable from the palette; cost is deducted on placement (`:4411`).
2. **Afford-state is opacity-only and self-defeating.** Dimming to .45 dims
   the cost text needed to plan the shortfall (prior flag,
   `access.md:49-51`, unfixed); the shortfall amount ("need 2 more metal")
   appears only as a transient tap-toast quoting full cost (`:5073,4392-4394`).
3. **Glyphs are confusable at 12.5px.** Stash `■` / Gate `▯` / Workbench `▭` /
   Bedroll `▬` are all horizontal rectangles differing by fill/width;
   `▲` reads tent, `●` reads ball. Screen readers get nothing extra (icon is
   `aria-hidden`, `:5068`) — sighted gets the weakest channel.
4. **hp + footprint are invisible pre-placement.** Gate (hp120) vs Fence (80)
   vs Bedroll (40) durability — the raid-survival axis (`:4711`) — cannot be
   compared; Garden's 2×2m footprint surprises after arming. Data is already
   in the loop (`base.js:672` → `game.js:5059`), just not rendered.
5. **M1 strip redesign regresses text fit if applied as spec'd.** Current
   ~97px cells wrap label+cost over 2–3 lines in an auto-height column; the
   spec's 56px strip with ≥104×48 scroll-x buttons (`ux_m1.md:107,343-344`)
   cannot hold "Water Collector · 3 cloth 2 metal" (~30 chars) in one line —
   it will clip/wrap unreadably or hide Garden Plot past a horizontal scroll
   with no affordance, and moves the wallet into a closed "Site ▸" panel
   (`ux_m1.md:338`), hiding the very numbers needed to interpret dimming.

## Slices

### S — single-file text/state fixes (`web/game.js`, no data change)
- **Afford-state**: keep cost text at full opacity; add a text cue —
  append `· need N more <res>` (shortfall delta from `missingCost` logic,
  `:4392-4394`, computed against wallet) or a `✗` prefix span. Dim only
  the icon/border. Tap-toast (`:5073`) stays as confirmation.
- **Armed-state**: non-color cue beside tint — `✓` prefix or 2px outline
  keyed off existing `aria-pressed` (`:5123`); one CSS rule in `buildStyle`
  (`:4999-5003`) + refresh toggle (`:5124`).
- **Text**: two-line button lockup — line 1 icon+label, line 2
  `cost · hp <max>` (hp from `rec.hp`, already in loop `:5059`). Fixes gap 4
  for durability comparison at zero data cost.

### M — data + detail line (json + `game.js`)
- **Text/role**: add `desc` (one honest line, matched to implemented
  behaviour only: walk-through vs solid, gate openable, relative sturdiness)
  and render it in a detail line under the grid for the armed **or** selected
  piece — not on all 8 buttons. `base_pieces.json` + `:5059-5071` region.
- **Icon**: replace/strengthen glyphs — either 2-char mnemonics or small
  inline SVG silhouettes echoing `BUILDERS` shapes (`base.js:70-156`);
  must read at 12.5px and degrade to text (keep `:5031-5033` rule: text
  always alongside). Re-test `■/▯/▭/▬` confusables specifically.
- **Afford-state**: detail line shows `have X / need Y` per resource for the
  armed piece, reusing wallet (`:5100`) — kills tap-to-learn-shortfall.

### L — strip redesign + true preview (follow `ux_m1.md` D4/D5, amended)
- **Strip**: apply M1 geometry (56px strip + Place bar + Site▸ panel) only
  with the two-line lockup designed for 48px: line 1 icon + short label
  ("Water", "Garden"), line 2 abbreviated cost (`5W`, `3C 2M` + legend in
  wallet line) + `✗` when unaffordable; full name/cost/hp/desc in the Place
  bar label ("Place Gate — 6 wood 2 metal · hp120"). Scroll-x affordance
  (edge fade) so Garden Plot's existence is discoverable; Repair not buried
  at scroll-end (spec already routes it to strip end — re-check on device).
- **Icon/ghost**: render the actual `BUILDERS` mesh as the ghost instead of
  the scaled box (`base.js:255,566-568`), so arming shows the silhouette the
  glyph only hints at; palette thumbnails from the same builders are the
  expensive variant — deferred unless ghost-shape alone fails proof.
- **First-build guidance**: one-line objective hint naming the suggested
  first piece + why (from new `desc`), dismissed after first placement.

## 390×844 proof steps (real iPhone Safari; desktop = supporting only)

Baseline: fresh wallet (wood10/cloth6/metal2, `game.js:4226`), enter build
mode at a site; screenshot palette open before touching canvas.

1. **Read-aloud inventory**: tester reads each button's name+cost; record any
   piece they cannot find/parse (expect: Water Collector wrap, last-row
   Garden Plot in strip). Note hp/size/role absent = current FAIL on gaps 1,4.
2. **Afford-state without tapping**: find the one unaffordable piece
   (Workbench, metal 2<4) by sight alone. Pass = identified + shortfall known
   without a tap. Today: dim-only → FAIL. Then tap it: toast must quote the
   delta, wallet unchanged.
3. **Armed-state without colour**: arm Fence; screenshot at low brightness /
   grayscale. Pass = armed piece identifiable by shape/text, not gold tint.
4. **Comprehension probes** (naive tester, no coaching): "Which piece stops
   raiders longest? Which can I walk through? What does Stash do? Biggest
   piece?" Pass bar set by boss before run; code predicts Gate/walk-through
   set unanswerable today.
5. **Strip interplay (after M1 lands)**: expander closed — all 8 pieces
   discoverable (scroll affordance visible), no label clipped at 48px,
   wallet readable without opening Site▸ (or accepted-hidden recorded),
   Garden Plot reachable one-thumb.
6. **Screen reader pass**: VoiceOver button list reads name+cost (+state);
   icon silence confirmed (`aria-hidden` `:5068`).

## Skipped / not checked

No browser/device run (per brief) — wraps/heights estimated from CSS at
390px, not measured; `survival_hud.js` wallet-duplication not re-audited
(see `SWARM3_20261214_haulux.md:56`); raid-damage table (`game.js:4711`)
treated as internal tuning, not a promised player-facing stat. Risk: a
future `desc` field must be validated against real station behaviour before
shipping — none is implemented for most pieces today.
