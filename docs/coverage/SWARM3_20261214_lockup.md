# SWARM3 — Palette two-line lockup implementation spec

Date: 2026-12-14 · Repo HEAD verified `93fc92e` at the junction
(`git rev-parse --short HEAD` → `93fc92e`, boss batch1). Scope: build-palette
piece buttons only — data audit of `data/game/base_pieces.json` +
`web/base.js` + palette DOM in `web/game.js`. No browser run, no code edits.
All diffs below are **NOT APPLIED**; re-grep anchors on live HEAD at apply time.

## Verdict: CONDITIONAL GO — ship only paired with the M1 strip (SWARM2 D4)

The data for a two-line lockup already reaches the palette builder and is
thrown away: `listTypes()` returns full records (`hp`, `w`, `d`, `h`, `cost`,
`label`) at `web/base.js:672`, but `buildPalette()` renders only
`label · cost` as a single text node (`web/game.js:5065,5071`). No
`base_pieces.json` change is needed. Affordability is opacity-only
(`web/game.js:5002`, set at `:5122`) and armed state is a background-color
swap (`:5124`) — neither survives at a glance, in sunlight, or for a
screen-reader user who doesn't get the `aria-pressed` transition announced.

Condition: the lockup must land **with or after** M1's strip geometry
(SWARM2 `docs/coverage/SWARM2_20261214_ux_m1.md:107,282-344`: strip h56,
grid h48, scroll-x). Into today's 216px two-column grid (`:5057-5058`,
≈99px/column) a nowrap two-line lockup truncates the long names
(§4). Standalone on the current grid: **NO-GO**.

## Glossary (≤6)

- **Lockup** — the two stacked lines inside one piece button:
  line1 name+cost, line2 `HP · size · tag`.
- **Armed** — piece type is the current ghost (`base.getGhostType()`),
  i.e. next placement tap places it.
- **Locked** — `canAfford(rec.cost)` is false at the last `refreshPalette()`.
- **Badge** — trailing glyph span in line1 (`✓` armed, `🔒` locked), `aria-hidden`.
- **Nominal footprint** — unrotated `w×d` from JSON; ghost rotation swaps it.
- **M1 strip** — SWARM2's planned bottom strip (h56, 48px piece buttons,
  scroll-x) replacing the left column palette.

## Current render audit (HEAD 93fc92e, file:line)

| Fact | Evidence |
|---|---|
| Data exists, unused by palette: `label,w,d,h,cost,hp` ×8 pieces | `data/game/base_pieces.json:4-11` |
| Full record (incl. `hp,w,d,h`) returned per type, cost shallow-copied | `web/base.js:672` (`listTypes`) |
| Records enter `pieceTypes` only if a builder exists | `web/base.js:616-618` |
| Palette button = icon span + **one** text node `label · costStr` | `web/game.js:5066-5071` (`costStr` built `:5065`) |
| Glyphs already per type, `aria-hidden`, text beside them (tofu-safe precedent) | `web/game.js:5034-5037,5067-5069` |
| Afford = **opacity only**: `#build-palette button[aria-disabled="true"]{opacity:.45}` | `web/game.js:5002`, flag set `:5122` |
| Armed = background swap `#7a5b24`/`#2b333b` + `aria-pressed` (color-only to sighted users) | `web/game.js:5120-5124` |
| Unaffordable tap → toast `"<label> needs <missingCost>"`, no ghost set | `web/game.js:5072-5075`; `missingCost` `:4392-4394` |
| `hp` **is** rendered — only for the *selected placed* piece, in Repair | `web/game.js:5111-5117` |
| `w/d/h`, purpose: rendered nowhere in any palette | grep over `web/game.js`, `web/base_test.html` |
| Dev harness mirrors the same gap: `` `${label} (${cost})` ``, cost-first, no afford/lockup | `web/base_test.html:154-155` |
| Current geometry: 216px panel, `bottom:104`, `max-height:48vh`, 2-col grid, btn `min-height:44` | `web/game.js:5009-5012,5058,5063-5064` |
| M1 planned geometry: strip h56/pad4 at `bottom:70`, grid h48 scroll-x, btn ≥104×48 | SWARM2 ux_m1 `:107,287-289,343-344` |

Consequence stated by the task, confirmed: dropping today's single string
into the 48px M1 button at `min-width:104px` either wraps (overflow past
48px) or clips under `overflow-x:auto` ancestors — and `hp`/size/purpose
would still never render.

### What each piece actually does (basis for desc strings — implemented only)

- Walk-through (no collider): campfire, bedroll, garden_plot —
  `BASE_WALKTHROUGH` `web/game.js:4474`, skipped at `:4537`.
- Solid/blocking when `hp>0`: stash, fence, workbench, water_collector,
  gate-when-closed `:4538-4539` (open gate passes).
- Gate: closed intact gate absorbs the raid (45) and nothing interior is
  hit `:4873-4875`; toggle via Gate button `:4625-4628`, `:5095`.
- Fence: first intact fence takes the breach share (30) `:4877-4882`;
  each intact gate/fence cuts interior raid damage 25% `:4884-4885`.
- Stash: breach overflow spills to it `:4887`; steal is eligible only
  if a stash stands (else-branch, no closed gate) `:4895,4899`.
- All pieces: raid-damageable interior targets `:4889-4894`, repairable
  at half build cost (ceil/resource) `:4650-4653`.
- **Not implemented anywhere** (grep, `web/game.js` + `web/base.js`):
  campfire cook/heal/warm/light, bedroll sleep/rest, stash player
  storage, workbench crafting, water_collector drinking/collecting,
  garden growing/harvest. Desc strings must not claim any of these.

## Lockup spec

### Structure (per piece button)

```
[icon][line1: Label · cost][badge]
      [line2: HP · w×d m · tag]
```

- line1: existing glyph span (`:5066-5069`, unchanged) + name span
  `"{label} · {costStr}"` (`costStr` format unchanged from `:5065`:
  `"5 wood"`, multi `"6 wood 2 metal"`) + badge span (§3).
- line2: new span, `"{hp} HP · {w}×{d}m · {tag}"` from the `listTypes()`
  record. `{tag}` is a new `PALETTE_TAGS` map beside `PALETTE_ICONS`
  (`:5034-5037`) — the only new strings in code, listed in §2.
- `aria-label` (set in `refreshPalette`, §3) carries the sentence form;
  spans stay plain text so the tofu precedent (`:5031-5033`) still holds.

### §2 Exact strings per piece

| Type | Line 1 | Line 2 | Desc sentence (aria-label / armed detail) |
|---|---|---|---|
| campfire | `▲ Campfire · 5 wood` | `60 HP · 1×1m · walk-through` | `Walk-through piece; takes interior raid damage.` |
| bedroll | `▬ Bedroll · 4 cloth` | `40 HP · 2×1m · walk-through` | `Walk-through piece; takes interior raid damage.` |
| stash | `■ Stash · 6 wood` | `80 HP · 1×1m · blocks path` | `Solid piece; breach overflow can spill to it, and raids can steal only if it stands and no gate is closed.` |
| fence | `▮ Fence · 4 wood` | `80 HP · 2×0.3m · raid barrier` | `Solid barrier; fences take the breach hit before interior pieces.` |
| gate | `▯ Gate · 6 wood 2 metal` | `120 HP · 2×0.3m · open/close` | `Solid when closed and passable when open; toggle it with the Gate button.` |
| workbench | `▭ Workbench · 8 wood 4 metal` | `100 HP · 2×1m · blocks path` | `Solid piece; takes interior raid damage.` |
| water_collector | `● Water Collector · 3 cloth 2 metal` | `70 HP · 1×1m · blocks path` | `Solid piece; takes interior raid damage.` |
| garden_plot | `▦ Garden Plot · 4 wood` | `50 HP · 2×2m · walk-through` | `Walk-through piece; takes interior raid damage.` |

Sources: label/cost/hp/w/d from `base_pieces.json:4-11`; glyphs from
`PALETTE_ICONS :5035-5036`; tags/descs paraphrase only the audited
behaviors above. `h` (height, e.g. gate 1.2) is deliberately **not**
shown — no placement decision uses it (ghost shows it in 3D), and it
costs a third field the line doesn't have room for.

### §3 Non-color afford + armed cues (all in `refreshPalette`, `:5120-5125`)

One badge span per button, `aria-hidden="true"`, text set per refresh:

| State | Badge (line1 end) | Other cues (kept/added) |
|---|---|---|
| Affordable, unarmed | *(empty)* | full opacity |
| Locked | `🔒` | existing `opacity:.45` (`:5002`) + `aria-disabled` (`:5122`) |
| Armed | `✓` | existing bg swap + `aria-pressed` (`:5123-5124`) **plus** `box-shadow: inset 0 0 0 2px #f6f3ec` ring |
| Armed + locked | `✓ 🔒` | both badges + ring + opacity |

`aria-label` recomputed in the same loop:
`"{label}, {costStr}, {hp} HP, {w} by {d} metres, {desc}"` +
locked suffix `". Locked, needs {missingCost(rec.cost)}"` (reuses
`:4392-4394` verbatim — note it reports the full shortfall resource
amounts, not the deficit; existing toast behavior, out of scope here) +
armed suffix `". Armed for placement"`. Meaning never depends on the
badge glyphs: lock/arm state is in the label, the pressed/disabled
attributes, and the ring/opacity. Locked buttons stay clickable
(`aria-disabled`, not `disabled`) so the `:5073` toast still fires.

### §4 M1-strip compatibility at 390×844 (heights hold; widths scroll)

- Strip (M1): h56, padding 4, `bottom:70`+safe-area → y718–774 at 844;
  grid h48 → y722–770. Lockup does not change this footprint (SWARM2
  occlusion math untouched).
- Button budget inside h48: `box-sizing:border-box; padding:4px 8px;
  display:flex; flex-direction:column; justify-content:center` →
  content = line1 12.5px×1.2 (15px) + 1px gap + line2 10.5px×1.2
  (12.6px) = **28.6px**, +8px padding = 36.6px < 48px. Slack centers;
  nothing clips unless fonts scale up (risk R2).
- Width: M1's `min-width:104px` **cannot** hold line1 nowrap —
  `Water Collector · 3 cloth 2 metal` ≈33 chars ≈230px at 12.5px bold,
  `Workbench · 8 wood 4 metal` ≈25 chars ≈175px (estimates; proof
  measures). Spec: `flex:0 0 auto; width:max-content; min-width:104px`,
  both lines `white-space:nowrap`. The strip's `overflow-x:auto`
  (SWARM2 `:343`) is the intended carrier — same mechanism that puts
  Repair at the strip end. Ellipsis is rejected: truncating cost
  (`…3 cloth`) hides exactly the info the lockup exists to show.
- Interim (if lockup lands before M1 despite §Verdict): current grid
  goes 1-column and buttons `min-height:52px` — panel scrolls at
  `48vh` (`:5010`). Not recommended; listed so the slice isn't blocked.

### §5 Diff snippets — NOT APPLIED (`web/game.js` only)

D1 — CSS, appended to `buildStyle` (`:5000-5002`):

```diff
  '#build-palette button[aria-disabled="true"] { opacity: .45; }' +
+ '#build-palette .pal-line1{display:block;white-space:nowrap;font-size:12.5px;font-weight:700;line-height:1.2;text-align:left;}' +
+ '#build-palette .pal-line2{display:block;white-space:nowrap;font-size:10.5px;line-height:1.2;color:#b9c4ce;text-align:left;margin-top:1px;}' +
+ '#build-palette button[aria-pressed="true"]{box-shadow:inset 0 0 0 2px #f6f3ec;}';
```

D2 — strings + two-line construction in `buildPalette()` (`:5034-5071`):

```diff
+const PALETTE_TAGS = {
+  campfire: 'walk-through', bedroll: 'walk-through', stash: 'blocks path',
+  fence: 'raid barrier', gate: 'open/close', workbench: 'blocks path',
+  water_collector: 'blocks path', garden_plot: 'walk-through',
+};
+const PALETTE_DESC = { /* §2 sentences, verbatim */ };
    bt.style.cssText = 'min-height:44px;padding:6px;…' →
+   bt.style.cssText = 'flex:0 0 auto;width:max-content;min-width:104px;min-height:48px;' +
+     'box-sizing:border-box;padding:4px 8px;display:flex;flex-direction:column;justify-content:center;…rest same…';
    bt.appendChild(icon);
-   bt.appendChild(document.createTextNode(rec.label + ' · ' + costStr));
+   const nameEl = document.createElement('span'); nameEl.className = 'pal-line1';
+   nameEl.appendChild(document.createTextNode(rec.label + ' · ' + costStr));
+   const badgeEl = document.createElement('span'); badgeEl.className = 'pal-badge';
+   badgeEl.setAttribute('aria-hidden', 'true'); nameEl.appendChild(badgeEl);
+   const metaEl = document.createElement('span'); metaEl.className = 'pal-line2';
+   metaEl.textContent = (rec.hp || 100) + ' HP · ' + rec.w + '×' + rec.d + 'm · ' +
+     (PALETTE_TAGS[rec.type] || 'piece');
+   bt.append(nameEl, metaEl); bt._badge = badgeEl; // badge span ref for refresh
```
(Icon span stays first inside line1 — move `nameEl` append order so the
glyph leads line1; `palBtns` map `:5030,5077` gains the badge ref or the
badge is re-found via `bt.querySelector('.pal-badge')` in refresh.)

D3 — badges + aria-label in `refreshPalette()` loop (`:5120-5125`):

```diff
    bt.setAttribute('aria-disabled', String(!canAfford(baseCostOf(type))));
    bt.setAttribute('aria-pressed', String(armed === type));
    bt.style.background = armed === type ? '#7a5b24' : '#2b333b';
+   const rec = base.listTypes().find(r => r.type === type); // precedent :5111
+   const locked = !canAfford(baseCostOf(type));
+   bt._badge.textContent = (armed === type ? '✓' : '') + (locked ? ' 🔒' : '');
+   bt.setAttribute('aria-label', rec.label + ', ' + costStrOf(rec) + ', ' + rec.hp +
+     ' HP, ' + rec.w + ' by ' + rec.d + ' metres, ' + PALETTE_DESC[type] +
+     (locked ? '. Locked, needs ' + missingCost(rec.cost) : '') +
+     (armed === type ? '. Armed for placement' : ''));
```
(`costStrOf` = the `:5065` one-liner, hoisted; M1 D4's disarm-on-retap
at SWARM2 `:346` composes unchanged.)

## Top risks

1. **Clipping long line1** — mitigated by `max-content`+scroll-x (§4);
   proof must measure `scrollWidth ≤ clientWidth` per button, esp.
   Water Collector / Workbench + badges.
2. **48px height overflow** under font scaling/text-zoom — budget has
   ~11px slack; no scaling setting exists in-app today. If OS text
   scaling ever ships, line2 (not line1) is the sacrifice candidate.
3. **Truth creep** — the obvious next edit ("Campfire: cook food",
   "Bedroll: sleep") describes unimplemented behavior (§ audit). Any
   future functional wiring must update desc in the same slice; review
   gate on `PALETTE_DESC`/`PALETTE_TAGS` diffs.
4. **Glyph variance** — `🔒` renders as color emoji on some platforms,
   `▯▭▦` may tofu (precedent `:5031-5033`). Acceptable: meaning is in
   aria-label/attributes, glyphs are redundant cues only.
5. **Nominal vs rotated footprint** — line2 shows `w×d`; a rotated
   ghost swaps them (`footprintDims`, `web/base.js:342-344`). Fence/
   gate read `2×0.3m` even at `0.3×2m`. Low impact (ghost preview is
   authoritative); updating line2 on rotate is a follow-up, not here.
6. **Max HP vs current HP** — line2 is max (`rec.hp`); a damaged placed
   piece shows current hp only in Repair (`:5116`). Wording `"{hp} HP"`
   matches the Repair string's denominator; keep consistent.
7. **Armed piece scrolled off-strip** — `✓`/ring invisible offscreen in
   scroll-x; M1's Place bar names the armed piece (SWARM2 `:431`).
   Lockup must not be the only armed indicator after M1.
8. **`missingCost` ≠ deficit** — aria suffix reuses `:4392-4394`
   (full cost of each shortfall resource), matching the existing
   toast. Fixing to true deficit is a separate slice.

## Slice order (all `web/game.js` unless noted; each step verify §Proof)

1. **S1 — strings only**: add `PALETTE_TAGS`/`PALETTE_DESC` (§2 verbatim)
   beside `PALETTE_ICONS`. No render change. Review against §audit.
2. **S2 — geometry prerequisite**: M1 D4 strip (SWARM2) *or* explicit
   decision to take the §4 interim. Lockup does not land before this.
3. **S3 — lockup DOM + CSS**: D1+D2, button `max-content` width, h48 budget.
4. **S4 — badges + aria-label**: D3 in `refreshPalette`; hoist `costStrOf`.
5. **S5 — harness mirror (optional, same PR)**: `web/base_test.html:155`
   two-line rendering, no badges (no inventory/hp-refresh there).

## Proof bar

- Re-grep every anchor on live HEAD before applying (lines drift; this
  spec is at `93fc92e`).
- **390×844 device/viewport capture** (real phone per studio rule):
  strip y718–774, placebar unobscured; all 8 buttons reachable by
  scroll-x; no line1 clipped (measure per-button
  `scrollWidth ≤ clientWidth`, `scrollHeight ≤ 48`); line2 fully
  inside button rect for Water Collector (longest line1+line2).
- **State trio screenshots**: affordable (no badge) / locked (inventory
  fixture short on metal → `🔒`, opacity, aria-label ends
  `. Locked, needs 2 metal`) / armed (`✓`+ring+`aria-pressed`, ghost
  set) / armed+locked (`✓ 🔒`).
- **Live flip**: spend/deplete a resource → lock badge appears without
  reload (`refreshPalette` path); earn it back → badge clears.
- **Truth check**: each desc sentence traced to its audit line in §1;
  no cook/sleep/craft/farm/store/collect claims anywhere in strings.
- **No regressions**: existing palette flows still work — arm/disarm,
  unaffordable toast (`:5073`), Rotate/Remove/Gate row, Repair label
  (`:5115-5117`) unchanged; desktop width strip renders identically
  (full-width at ≥390px, scroll-x).
- `base_test.html` (S5 only): two-line buttons render, click arms ghost.
