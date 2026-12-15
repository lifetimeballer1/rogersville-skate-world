# SWARM3 20261214 — Grind spot collider implementation spec (grindcollide)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified:
`git rev-parse HEAD` = `93fc92e5…`; grep finds no `extrasOn`/`canGrind`/
`endGrind`/`GRIND_KINDS`/`grindColliders` in `web/game.js` — grindfix is
specced, not landed). **Diffs below are spec only — NOT applied. No browser
run, no code edited (cloud/light).** Line refs `web/game.js` at `93fc92e`.
This doc owns only colliders + end/bail response + bench exclusion + snap
softening. Pricing, the extras gate, eligibility and cooldown are
`grindfix.md` D1–D5 and are *referenced, not duplicated*: this spec calls
`extrasOn`, `canGrind()`, `GRIND_KINDS[kind]` (D2: ledge lift 0.47/across
0.45, rail lift 0.79/across 0.30) and `endGrind(reason)` (D4) as inputs.
Inputs from `grindends.md`: no colliders today, bench overlap ≈5.4% of
eligible facades, end-drop instant 0.47→0.

## Verdict

**FAIL today; spec-ready.** Grind spots are paint-only triggers: ledge/rail
meshes (`:2998-3008`) register no collider, so every non-mounting approach
(side-on, slow, steep, airborne, any non-skate vehicle) ghosts through a
solid-looking box/posts, and the one legal mount teleports up to 0.9 m
sideways × 0.47 m up × ~80° heading in a single frame (`:6412-6415`) at the
post plane (rail posts at ±1.7 = mount-window edge). This spec adds per-kind
spot OBB colliders tested in a `pushOutExtra`-style pass with a
pre-collision *approach exemption* (the lawful rider is never pushed by the
spot they are about to mount), gentle end-stop response mirroring the
building/extra thresholds (bail v>4.2, else v×0.5), bench/ledge mutual
exclusion at placement with the seeded `rnd()` sequence preserved, a
0.12 s mount-snap blend, and an exit grace so the softened end-drop cannot
re-collide with its own spot. No new spots, meshes, pricing or gates.

Prerequisite order vs grindfix is §Slice order; the one hard dependency is
D2 (kind must exist before colliders are kind-shaped).

## Glossary (6)

- **Spot OBB:** axis-aligned box in spot-local frame, rebuilt at build time
  from the visual prop via `at()` (`:2858`): ledge one OBB (along ±2.02,
  across ±0.42); rail two post OBBs (centres along ±1.70, half 0.06).
- **Approach exemption:** per-frame index of the one spot the rider may
  lawfully mount (`grindApproachIndex()`); that spot's colliders are skipped
  this frame. Everything else collides normally.
- **End-stop:** a non-exempt hit on an OBB end face (ledge end / rail post):
  push-out + existing response (v>4.2 → `bail()`, else `v *= 0.5`,
  `:6355-6356`/`:6368-6370` pattern). No velocity reflection exists to add:
  speed is scalar `v` along heading (`:6327-6329`).
- **Snap blend:** 0.12 s smoothstep interpolation on lock from entry pose
  to the spot line (position, heading, lift), replacing the one-frame
  rewrite at `:6412-6415`.
- **Bench registry:** `benchSpots` records `{x,y,ang}` pushed beside
  `grindSpots` (`:2426`); test/future-collider input, no gameplay effect
  in this slice.
- **Exit grace:** after `endGrind('end'|'slow')`, the exited spot's
  colliders stay skipped while the rider is still inside its
  radius-expanded OBB; prevents the softened drop from being shoved out
  of its own prop on the next frame.

## Current approach audit (verified at 93fc92e)

| Fact | Evidence |
|---|---|
| Props are paint only. `ledgeProp` box 4.0×0.80×0.43 + coping (0.43–0.46, span 4.04×0.84); `handrailProp` posts 0.07² at along ±1.70 (`len/2−0.3`, `:3004`) to 0.72, bar 0.72–0.78 across ±0.03. Neither registers any collider/footprint | `:2998-3008` (`lbox` frame `:2863-2866`, `at` `:2858-2860`) |
| `pushOut` (`:3802`) tests `town.buildings` only. `pushOutExtra` (`:3836`) tests `extraColliders` (`:2409`), populated solely by survival-entrance pieces (`{pts}` 4-point footprints, `web/entrance.js:153-160`, pushed `:6908`). Grind spots appear in neither | `:3802-3872`; grep call sites `:3496-3498,3662-3664` |
| Collision pass runs *before* detection, after the move: move `:6328-6329` → buildings `:6346-6357` → extras `:6360-6372` → detection `:6375-6393` → hold `:6394-6421`. Any spot collider must therefore decide exemption *pre-collision*, from the post-move pose it already has | `:6327-6421` |
| Player circle: `r = max(0.3, V.w/2)` (`:6343`); sample offsets front/mid/rear when `len > 2r` (`:6344`) — skate (len 0.88, w 0.26, `:198-199`) gets 3 samples at ±0.14/0, cars r≈0.93–1.03 (`:202-207`). Worst step 8 m/s × 0.05 s clamp (`:6915`) = 0.4 m (skate cap 8, `:198`) | `:6342-6344` |
| Mount gates today: skate category, `trick.air ≤ 0.0001`, `v > 2.0`, `\|across\| ≤ 0.9`, `\|along\| ≤ len/2−0.3` (1.70), `\|alongV\| ≥ 1.4` (`:6375-6384`); D2 shrinks across to 0.45/0.30 before this spec lands | `:6375-6385` |
| Snap is instant and total: position onto centreline, heading to axis, `lift = spot.lift` every hold frame; the earlier same-frame push-out is simply overwritten (`:6412-6415` after `:6346-6372`) | `:6394-6421` |
| Exit is instant: `\|along\| > len/2−0.25` (1.75) or `v < 1.4` → lump, `grind=null`, `player.lift=0` same frame (`:6398-6410`); the soft decay `lift −= 4·dt` (`:6422`) is bypassed on exit. Visual runs to 2.0/2.02, so the drop happens 0.25 m inside the prop | `:6398-6422` |
| Bench and spot rolls are independent at the same facade midpoint: bench 0.34 at normal×2.3 (`:3655-3657`), spot 0.16 at normal×2.6 (`:3659-3664`), no shared guard, no `clearOfBuildings` on the facade path (spawn cluster has one, centre-only `:3495`). P(both) ≈ 0.34×0.16 ≈ 5.4% (grindends §bench) | `:3655-3669` |
| Response idiom to reuse: extras block pushes out, then `v>4.2 → bail()` (grindfix routes it to `endGrind('bail')`), `v *= 0.5`; bail is suppressed while grinding (`:6369`), grinding also suppresses building bail (`:6355`) | `:6354-6372`, `bail()` `:5407-5418` |
| Rebuild clears spots at `:3340` (`grindSpots.length = 0`); `extraColliders` is never cleared (entrance pushed once `:6908`). New lists must follow the spots lifecycle, not the entrance one | `:3340,6908` |

Two traps this design must avoid, both quantified: (1) a full ledge OBB
influences a skate centre (r=0.3) from `|along| = 2.02+0.3 = 2.32`, but the
mount window only opens at 1.70 — a naive always-on collider walls the
legal rider off 0.62 m before they can lock. Hence the exemption band
below extends to `len/2 + r + v·dt + 0.05` (2.75 m at v=8, dt=0.05; 2.48 m
at dt=1/60). (2) A slow exit (`v<1.4`) fires mid-OBB; without grace the
next frame's inside-polygon push (`bd+r`, `:3866`) teleports the rider
≈0.72 m sideways out of the ledge. Hence exit grace.

## Collider spec (diff-ready, NOT applied)

### C1 — Registry + OBB builder (next to `grindSpots`, `:2426`)

```js
const grindSpots = [];      // existing :2426 (gains kind/cooldown via grindfix D2/D5)
const grindColliders = [];  // {spot, pts:[[x,y]x4], bb:[minx,maxx,miny,maxy]}
const benchSpots = [];      // {x,y,ang} — C4 registry/proof input
function obbPts(x, y, ang, hx, hy) { // corner order follows lbox (:2865)
  return [at(x,y,ang,-hx,-hy), at(x,y,ang,hx,-hy), at(x,y,ang,hx,hy), at(x,y,ang,-hx,hy)];
}
function registerGrindColliders(spot, idx) {
  const add = (cx, hx, hy) => {
    const pts = obbPts(spot.x + spot.dx * cx, spot.y + spot.dy * cx, spot.ang, hx, hy);
    const bb = [Math.min(...pts.map(p=>p[0])), Math.max(...pts.map(p=>p[0])),
                Math.min(...pts.map(p=>p[1])), Math.max(...pts.map(p=>p[1]))];
    grindColliders.push({ spot: idx, pts, bb });
  };
  if (spot.kind === 'rail') {           // posts only, see table: bar excluded
    add(-(spot.len / 2 - 0.3), 0.06, 0.06);
    add( (spot.len / 2 - 0.3), 0.06, 0.06);
  } else {                              // ledge: coping span (:3000)
    add(0, spot.len / 2 + 0.02, 0.42);
  }
}
```

Call `registerGrindColliders(spot, grindSpots.length - 1)` immediately
after each push site (grindfix D2 forms `:3498-3502`, `:3664-3668`), and
`grindColliders.length = 0; benchSpots.length = 0;` beside
`grindSpots.length = 0` at `:3340`. Expose for the proof harness by adding
`grindColliders, benchSpots` to the late probe assign at `:5353`
(`__rsw` is built earlier at `:2419-2422`, before these exist).

| Kind | Colliders per spot | Local geometry | z rule |
|---|---|---|---|
| ledge | 1 | centre 0, half-along `len/2+0.02` = 2.02 (coping 4.04 long, `:3000`), half-across 0.42 (coping 0.84 wide) | full 0–0.46 solid |
| rail | 2 (posts) | centres along ±1.70 (`len/2−0.3`), half 0.06 (visual 0.035 + 0.025 slack), z 0–0.72 | bar (0.72–0.78) gets **no** ground collider in this slice: a ground rider passes under/between posts as today; bar collision is the airborne/z-aware future slice (grindends L1), not smuggled here |

At the grindplace ceiling (≤18 spots) worst case is 18 ledge / 36 post
polys ≤ 54 tests × ≤3 samples — trivial next to the all-buildings loop
(`:3804`), and `bb` precomputed at build avoids `pushOutExtra`'s
per-call min/max recompute (`:3841-3847`).

### C2 — `pushOutGrind` + approach exemption (collision pass, after `:6372`)

`pushOutGrind(x, y, r, exemptIdx)` is `pushOutExtra` (`:3836-3872`) copied
with two changes: iterate `grindColliders` using the stored `bb` for the
early-out (replacing `:3848-3849`'s computed bounds), and
`if (c.spot === exemptIdx) continue;`. Return shape `[dx, dy, hit]`
unchanged, so the pass mirrors the extras block:

```js
// game.js, after the extraColliders block (:6372), before detection (:6374)
if (!grind) {
  const exempt = graceSpot >= 0 ? graceSpot : grindApproachIndex(fx, fy, r);
  let hitGrind = false;
  for (const o of offs) {
    const push = pushOutGrind(player.x + fx * o, player.y + fy * o, r, exempt);
    if (!push[2]) continue;
    player.x += push[0]; player.y += push[1]; hitGrind = true;
  }
  if (hitGrind) {
    if (player.v > 4.2) bail();          // grindfix D4: bail() calls endGrind('bail')
    player.v *= 0.5;
  }
}
```

**End-stop behaviour (the response table):**

| Hit | Condition | Result |
|---|---|---|
| Any spot OBB, `v > 4.2` | head-on end face or post, non-exempt | `bail()` (combo lost, −25, `v=0`, `:5407-5418`) — mirrors buildings/extras (`:6355`, `:6369`) |
| Any spot OBB, `v ≤ 4.2` | end face, post, or ledge side (steep/slow approach) | push-out + `v *= 0.5`; repeated gas re-contact re-halves (same arcade rule as buildings — no new reflection code) |
| Approach-exempt spot | lawful rising mount (below) | no push from that spot this frame |
| Grinding / grace spot | `grind != null` or exit grace | spot skipped entirely (own-spot case); other spots are not tested while grinding — the hold snap overwrites position anyway (`:6412`), matching today's bail suppression |

Deliberately *not* in this slice: velocity reflection/deflection (scalar
`v` model has no vector to reflect, §Glossary), z-aware bar collision,
ollie-on-top locking. Airborne riders simply collide with ledge/posts
while `trick.air > 0` — the approach exemption below includes an airborne
aligned case so an ollie *onto* the line is not shoved off before landing,
but no lock happens until touchdown passes the existing grounded gate
(`:6375`), exactly as grindends row F describes today.

```js
// Pure query on the post-move pose; detection (:6375) re-runs its own
// (grindfix-gated) test unchanged. Returns spot index or -1.
function grindApproachIndex(fx, fy, r) {
  if (!extrasOn || !canGrind()) return -1;              // grindfix D1/D3 inputs
  for (let i = 0; i < grindSpots.length; i++) {
    const spot = grindSpots[i];
    if (spot.cooldownUntil && grindClock < spot.cooldownUntil) continue; // D5
    const relx = player.x - spot.x, rely = player.y - spot.y;
    const along = relx * spot.dx + rely * spot.dy;
    const across = -relx * spot.dy + rely * spot.dx;
    if (Math.abs(across) > GRIND_KINDS[spot.kind].across) continue;      // D2: 0.45 / 0.30
    if (Math.abs(along) > spot.len / 2 + r + Math.abs(player.v) * dt + 0.05) continue;
    const alongV = player.v * (fx * spot.dx + fy * spot.dy);
    if (Math.abs(alongV) < 1.4) continue;
    if (trick.air <= 0.0001 && player.v <= 2.0) continue; // grounded lock needs v>2 (:6375)
    return i;
  }
  return -1;
}
```

Design notes, each load-bearing: (a) the band
`len/2 + r + v·dt + 0.05` is the trap-1 fix — exemption must begin at
least one max-step before first contact, while the *lock* window
(`len/2−0.3`) is untouched, so grindfix D4 pricing calibration (traverse
≈3.45 m) does not move in this slice. (b) First match wins, same as
detection's `break` (`:6391`); overlapping spots are a placement concern
(grindplace), not a collider one. (c) Cooling spots (D5) are *not*
exempt: a cooling ledge is a solid box again — correct physicality, and
the rider learns the cooldown by bumping, not by ghost-locking.
(d) `dt` is the update-local frame dt in scope at `:6342` (clamped
0.05, `:6915`); the query must live inside `update()` or take `dt` as a
parameter — spec it as a parameter to avoid a hidden global.

### C3 — Exit softening + grace (modifies grindfix D4's `endGrind`/hold)

Coordinate, don't fork: grindfix D4's `endGrind` sets `player.lift = 0`
and its hold exits at `len/2−0.25`. This slice changes exactly those two
numbers plus index bookkeeping:

- Exit threshold: `Math.abs(grind.along) > spot.len / 2 + 0.05` for the
  `'end'` reason (2.05 m — 0.03 m past the coping end face at 2.02,
  `:3000`); `'slow'` (`v < 1.4`) unchanged as a trigger.
  Traverse per full pass becomes entry-window 1.70 → exit 2.05 =
  3.75 m min (was 3.45): grindfix P2's `chal ∈ [3.3, 3.45+v·dt]` becomes
  `[3.7, 3.75+v·dt]`, total payout +0.3 m × 6 ≈ +1.8 pts/pass at ×1 —
  grindfix's own rule ("update the proof formulas in the same commit",
  grindfix §Non-goals) applies; per-metre pricing absorbs it untouched.
  Micro-pass (enter 1.6 outward): chal ≈0.45 m, score ≈2.7 pts, still no
  completion (< 2.5 m, D4) — P4 updated likewise.
- `endGrind` must not zero lift on `'end'`/`'slow'`: delete that write;
  the existing else-branch decay (`lift −= 4·dt`, `:6422`) then runs:
  ledge 0→0.47→0 in ≈0.12 s, rail 0.79 in ≈0.20 s. At v=2.2 the decay
  completes ≈0.26–0.44 m past the end face (ground level, no clip); at
  v=8 in ≈0.9–1.6 m of gentle descent. Void reasons (`'bail'`,
  `'vehicle'`, `'extras-off'`, `'mode'`) keep instant `lift=0` — a bail
  is a fall, not a roll-off.
- Grace: `endGrind('end'|'slow')` sets `graceSpot = index of g.spot`;
  each frame in the C2 pass, clear it when the centre exits the spot's
  expanded OBB (`|along| > len/2+0.02+r+0.1` **and**
  `|across| > 0.42+r+0.1` for ledge; rail: outside both post OBBs
  expanded), or when a new grind locks. While graced *and inside*, clamp
  `player.v = Math.min(player.v, 2.0)` — a slow-exit rider cannot
  accelerate through their own ledge at speed, and dropping grace at
  v>2 mid-footprint would trigger the 0.72 m inside-push (trap 2).
  Grace has no timeout: a `v<1.4` exit mid-ledge rolls out at ≤1.4 m/s
  and must stay graced the ≈1.8 s it takes to clear.

### C4 — Bench/ledge mutual exclusion + registry (placement, `:3655-3669`)

Bench wins; the seeded sequence is preserved exactly (both rolls and the
kind roll are always consumed, prop calls conditional — downstream
`rnd()` draws town-wide are byte-identical, unlike a naive guard that
skips the grind roll):

```js
const hasBench = rnd() < 0.34;
const hasGrind = rnd() < 0.16;
const gKind = hasGrind ? (rnd() < 0.5 ? 'rail' : 'ledge') : null;
if (hasBench) {
  const bx = mid[0] + street.nx * 2.3, by = mid[1] + street.ny * 2.3;
  const bang = Math.atan2(street.uy, street.ux) + (sgn > 0 ? 0 : Math.PI);
  benchProp(props, bx, by, bang);
  benchSpots.push({ x: bx, y: by, ang: bang });
} else if (hasGrind) {
  const sx = mid[0] + street.nx * 2.6, sy = mid[1] + street.ny * 2.6;
  const ang = Math.atan2(street.uy, street.ux);
  if (gKind === 'rail') handrailProp(extras, sx, sy, ang, 4.0);
  else ledgeProp(extras, sx, sy, ang, 4.0);
  grindSpots.push({ x: sx, y: sy, ang, dx: Math.cos(ang), dy: Math.sin(ang),
    len: 4.0, kind: gKind, lift: GRIND_KINDS[gKind].lift, cooldownUntil: 0 });
  registerGrindColliders(grindSpots[grindSpots.length - 1], grindSpots.length - 1);
}
```

Effect: the ≈5.4% coincident facades lose the spot (≈2.7% of eligible
facades were ledges, ≈2.7% rails — grindends §bench); no spot moves, no
count guarantee changes elsewhere. Bench colliders are **out of scope**
(benches remain paint-only; the registry is for the proof invariant and
a future slice). The spawn cluster (`:3486-3506`) has no benches and is
untouched except gaining `registerGrindColliders` after its push.
Centre+ends building clearance for facade spots stays grindplace L2 —
not added here because its spot-count effect is unquantified [unknown].

### C5 — Mount snap softening (hold block, `:6411-6420` as rewritten by D4)

On lock (in the detection block, `grind = {...}` at `:6385`), record:
`entryX/entryY = player.x/y`, `entryAlong = along`,
`entryH = player.h`. In the hold else-branch, replace the three instant
writes (`:6412-6415`) with:

```js
const w0 = Math.min(1, grind.timer / 0.12);
const w = w0 * w0 * (3 - 2 * w0);                       // smoothstep
const travel = grind.along - grind.entryAlong;
const lx = spot.x + spot.dx * grind.along, ly = spot.y + spot.dy * grind.along;
player.x = (grind.entryX + spot.dx * travel) * (1 - w) + lx * w;
player.y = (grind.entryY + spot.dy * travel) * (1 - w) + ly * w;
const lineH = Math.atan2(spot.dx * grind.alongV, spot.dy * grind.alongV);
let dh = lineH - grind.entryH;
while (dh > Math.PI) dh -= 2 * Math.PI;
while (dh < -Math.PI) dh += 2 * Math.PI;
player.h = grind.entryH + dh * w;
const lw0 = Math.min(1, Math.max(0, (grind.timer - 0.03) / 0.09));
player.lift = spot.lift * lw0 * lw0 * (3 - 2 * lw0);
```

At `timer ≥ 0.12` this is exactly today's snap — no steady-state drift.
Distance/score accounting is untouched: `grind.along`/`grind.dist`
advance by `alongV·v·dt` (D4) regardless of rendered pose. Per-frame
lateral correction bounds (proof-bar numbers): entry across ≤0.45 ledge /
≤0.30 rail (D2) ⇒ worst lateral pull 0.45 m over 0.12 s; smoothstep peak
rate 1.5×mean ⇒ ≤0.10 m/frame at dt=1/60, ≤0.28 m at dt=1/20. Heading
worst case ≈82° (v=10 gate table, grindends) ⇒ ≤13°/frame at 1/60.
Residual known clip: during the 0.03–0.12 s lift ramp the board crosses
the ledge side/end face diagonally (≤0.45 m lateral travel) — 7 frames
at 60 fps instead of today's permanent end-face clip-in, and only on
legal mounts (illegal approaches now collide).

## Top risks

1. **Exemption band mis-tuned = legal mounts wall off or ghost.** Too
   narrow (`len/2+r` without `v·dt`): at v=8, dt=0.05 the rider steps
   0.4 m, contacts the OBB before the query ever fires, gets bail-halved
   and can never reach `|along|≤1.7`. Too wide: steep approaches get a
   free pass through the end face that reads as ghosting. The formula
   above is the smallest band that is step-proof; the grid proof (§Proof
   C2) exists to pin both edges.
2. **Slow-exit pop-out.** Without grace + v-clamp, the first post-exit
   frame inside the OBB triggers the inside-polygon push (`bd+r` ≈
   0.72 m sideways for skate, `:3866`) or a bail at v>4.2 — worse than
   today's ghost roll. Grace is not optional garnish; it is half of C3.
3. **Extras-off regression if sequenced wrong.** Colliders live on spots,
   not on the mesh. Landed before grindfix D1, Extras-off gains invisible
   *walls* on top of today's invisible mounts. C2 must land after D1
   (or gate on `extrasMesh.visible` as a stopgap nobody should ship).
4. **`rnd()` sequence break reshuffles the town.** A naive bench guard
   (`if (!bench && rnd() < 0.16)`) skips the grind roll on bench facades
   and shifts every downstream seeded draw — different town, different
   counts, uninterpretable diffs. C4's always-roll form avoids it; the
   proof includes a town-diff check (C6).
5. **Cars/bikes now collide with props they ghosted through.** Only the
   player pass calls `pushOut*` (`:6346-6372`); traffic is unaffected.
   But a player car (r≈0.93, influence to ±2.95 along) approaching a
   facade ledge from the street now end-stops where it previously
   drove through. Spots sit at facade normal×2.6 / spawn ±11 m lateral
   (`:3493`, `:3660`) — mostly off-carriageway — yet a car clipping a
   sidewalk ledge at v>4.2 now bails, where today it passed. Intended
   physicality, but it is a behaviour change players will feel; flag in
   the slice commit, tune threshold only with boss sign-off.
6. **Rail end-on bail on legal mounts (regression attractor).** Posts sit
   exactly at `|along|=1.70`, the mount-window edge (`:3004` vs `:6382`).
   Any exemption miss (across 0.30<|across|≤0.45 after D2, cooling spot,
   airborne frame) turns a rail mount into a post hit + bail. The proof
   grid includes the exact-boundary cells (C2) so this cannot ship silent.

## Slice order (merged with grindfix, NOT applied)

| # | Slice | Depends on | Gate |
|---|---|---|---|
| 0 | grindfix step 1 (D2 kind/lift/across/labels) | — | grindfix P2 lift sub-asserts |
| 1 | grindfix step 2 (`endGrind` extraction, behaviour-preserving) | 0 | grindfix P2/P7 pins |
| 2 | **C4 bench exclusion + registry** (independent; anywhere in this table) | 0 for the `kind` field in its push | Proof C6 (zero overlaps, town-diff clean beyond removals) |
| 3 | grindfix step 3 (D1 extras gate: `extrasOn`/`setExtras`) | 1 | grindfix P5 |
| 4 | grindfix steps 4–5 (D4 pricing, D5 cooldown) | 3 | grindfix P2–P4, P6 with updated ranges (see C3) |
| 5 | **C1+C2 colliders + exemption + end-stop** | 0, 3, 4 (reads `extrasOn`, `canGrind`, `cooldownUntil`, D2 across) | Proof C1–C3, C7 |
| 6 | **C3 exit threshold/grace + C5 snap blend** | 5 (grace needs the pass), 1 (edits `endGrind`) | Proof C4–C5, C7 |

Rationale: C4 early because it is placement-only and de-risks every later
visual check; C1/C2 after grindfix 4–5 so the detection loop (`:6375`)
and cooldown field are touched exactly once — landing colliders between
grindfix steps would force three edits to the same 20 lines. C3+C5 last
because they edit D4's freshly-landed `endGrind`/hold and their proof
ranges must be written against final pricing. Nothing here duplicates
D1–D5 pricing/gate logic; if grindfix constants move, only the proof
ranges in C3/C5 move.

## Proof bar (angle × speed grid — acceptance for C1–C5)

No browser was run this pass [unknown runtime]. Harness: existing probes
`__rsw.player/input/state/grindSpots` (`:2419-2422,5353`), live
`__rsw.grind` getter (`:5355`), plus C1's `grindColliders`/`benchSpots`
at `:5353`. Teleport-spawn at spot-relative poses (one spawn-cluster and
one facade spot per kind), fixed dt = 1/60 and dt = 1/20 (0.05 clamp,
`:6915`), record per frame: `along, across, grind!=null, lift, x/y, v`,
centre-inside-expanded-OBB flag per collider.

**Grid:** θ ∈ {0°, 15°, 30°, 45°, 60°, 75°, 82°, 88°, 90°, 180°} ×
v ∈ {1.5, 2.1, 3, 5, 8, 10} m/s × across-offset ∈ {0, 0.30, 0.45, 0.90,
1.20} m × kind ∈ {ledge, rail} × vehicle ∈ {skate, longboard, bike, car}
(full grid skate; {0°,45°,90°}×{3,8} for the rest) × extras ∈ {on, off}
(off cells after grindfix D1). θ_max(v) recomputed from D2 gates
(`acos(1.4/v)`, grindends §approach).

- **C1 No ghosting (non-mounters).** Every cell with θ>θ_max(v), or
  v≤2.0 grounded, or non-skate, or extras-off, or cooling spot: zero
  frames with centre inside any expanded OBB (minus grace allowance,
  C4-cell); first contact frame shows push-out and (`v>4.2` → bail
  toast/−25, else v halved ±1 frame). On HEAD this fails everywhere
  (no colliders) — that failure is the regression baseline.
- **C2 Legal mounts unimpeded (exemption edges).** Eligible cells lock
  by `|along|=1.70` with no bail and no v-halving attributable to the
  own spot, including boundary cells: rail end-on at across 0.30,
  v=8, dt=1/20 (band edge: exemption active before contact distance
  2.02+0.3); rail at across 0.45 → no lock, post collision instead
  (D2). Ledge across 0.45 locks; 0.90 never locks (was: locks at 0.9).
- **C3 End-stop.** Head-on ineligible ledge approach (across 1.20,
  θ=0°, v=8): centre never crosses `|along| = 2.02` (influence stop at
  ≈2.32 skate); end-on rail approach between posts at across 0.9:
  passes between posts without touching bar collider (none exists —
  pins the C1 exclusion), posts at ±1.70 (expanded by r) deflect it.
- **C4 Exit continuity + grace.** Aligned passes: exit frame centre
  `|along| ≥ 2.0`; `|Δlift|` per frame ≤0.09 m at dt=1/60 (decay 4/s =
  0.067) and ≤0.21 at dt=1/20; no instant 0.47→0 frame (HEAD fails);
  post-exit along monotonic (no pushback from own OBB) for 1 s.
  Slow-exit cell (brake to v<1.4 mid-grind): no sideways OBB pop
  (>0.3 m single-frame lateral), no bail, rider rolls out graced with
  v clamped ≤2.0 until footprint clear.
- **C5 Snap softening.** Worst eligible cells (across = kind max,
  θ = θ_max(v)): max per-frame lateral displacement ≤0.15 m at dt=1/60,
  ≤0.30 m at dt=1/20; heading Δ ≤15°/frame at 1/60; lift reaches spot
  lift by 0.12 s ±1 frame; from timer ≥0.12 s pose equals the legacy
  snap formula exactly (probe `player.x/y/h/lift` vs `:6412-6415`).
  On HEAD: single-frame 0.45 m / ~80° / 0.47 m jumps — baseline fail.
- **C6 Placement invariant + town diff.** Generated town scan: zero
  grind OBBs intersecting any `benchSpots` OBB (bench half 0.9×0.25,
  `:2992-2994`) — HEAD finds ≈5.4% of eligible facades and fails.
  Spot list diff vs HEAD: only bench-coincident spots removed; total
  count drop equals bench-coincident count (±0); every other spot's
  `{x,y,ang,kind}` byte-identical (proves the `rnd()` sequence held).
- **C7 Frame invariance + regression pins.** Mount/no-mount/bail
  decisions identical at dt=1/60 and dt=1/20 for every cell. grindfix
  P1–P9 still pass with C3's updated ranges (P2 chal `[3.7, 3.75+v·dt]`,
  P4 micro-pass ≈0.45 m / ≈2.7 pts): colliders must not change scores
  on aligned passes. Survival pin (grindfix P9) unchanged.

**Pass bar:** C1–C7 green on the full skate grid + vehicle subset at
both dt values before C1–C5 are called done. Desktop/headless evidence
only — phone-browser feel (snap legibility, end-stop harshness at
390 px) remains [unknown] until the user's device, per studio rules.
