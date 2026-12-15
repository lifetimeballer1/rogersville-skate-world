# SWARM3 2026-12-14 — Entrance 2-way split + `setEntranceGate` implementation spec (entsplit)

Scope: junction `rogersville-world` only, game HEAD `726782d` (verified this
pass: `git rev-parse --short HEAD` = `726782d`). Cloud/light — no code edits,
no browser. Diff snippets below are **NOT applied**; this is the diff-ready
spec for the patcher. Parents: `SWARM3_20261214_entgate.md` (gate mechanics,
§2/§4.3), `SWARM3_20261214_entsign.md` (option B decision), geometry sibling
`SWARM3_20261214_barricade.md`, actors `SWARM3_20261214_hollowextra.md`.
`setEntranceGate` does not exist yet (grep `web/`: 0 hits).

## Verdict: SPEC READY — ratified B, one atomic patch, two files

Boss-side ratified (brief): **entsign option B** — signage is always visible,
including the QUARANTINE ghost board in skate/title; the barricade subgroup
is survival-only, coupled to its 4 colliders through entgate's single
`setEntranceGate(on)` helper with in-place `extraColliders.length = 0`.
This spec freezes the two choices entsign left to patch time:

1. **Nested subgroup form** (not a flat mesh array): `createEntrance`
   returns `{group, barricade, colliders, spawn, drawCalls}`; the helper
   toggles `barricade.visible` in one line. `drawCalls` becomes a recursive
   mesh count (still 10 built; rendered 10 survival / 6 skate, §3).
2. **Slot recommendation carried: CLOSE** (§4 E3) — bundle in this patch
   only on boss confirm; widen/leave rejected with prices (§5).

Patch size: `entrance.js` ~15 lines (E1+E2), `game.js` ~12 lines (G1–G4),
optional `entrance.js` slot hunk ~6 lines (E3). `entrance_test.html` needs
**no** change (subgroup defaults visible inside `createEntrance`; game.js
init hides it — the entsign §4 note, frozen here).

## Glossary (6)

- **Signage set** — always-visible meshes: 3 text planes + wood backings +
  green posts/feet + ground skirt (6 children). Zero colliders in every mode.
- **Barricade subgroup** — the nested `rogersville-barricade` group inside
  the outer `rogersville-entrance` group: concrete/burnt/steel/rust batches
  (4 children) + exactly 4 colliders. The only gated set.
- **Mode gate / coupling invariant** — `barricade.visible ⇔
  extraColliders.length === 4 ⇔ survival`, written only by
  `setEntranceGate`. Signage visibility is constant, so it cannot diverge.
- **Ghost prop** — visible mesh whose referent is gated away (QUARANTINE
  board in skate/title). Ratified-accepted in B (§2); cosmetic.
- **XOR divergence** — barricade visible-without-collider or
  collider-without-visible. Impossible for signage (no colliders ever).
- **Slot** — 0.5 m collider gap, jersey-3 south face y −2417.2 to car north
  face y −2417.7; US-72 centreline y −2417.5 threads it. Survival-only
  question (§4 E3); gated away entirely in skate either way.

## 1. Batch audit — material segregation is the split (HEAD `726782d`)

`web/entrance.js` `createEntrance` (`:162-288`): one flat group
`rogersville-entrance` (`:163-164`, added to scene `:280`; hide-loop
exclusion by that name at `game.js:7027` — frozen invariant). `Batch`
(`:112-146`) merges per colour (`build()` `:134-145`); merge loop `:269-272`.
Children today: **10** (3 planes + 6 batches + skirt).

| Child | Built where | Geometry fed in | Set |
|---|---|---|---|
| town-sign plane "ROGERSVILLE" | `:179-184` (tex `:173-177`) | — | Signage |
| quarantine plane | `:242-246` (tex `:237-240`) | — | Signage |
| bridge plane "BRIDGE OUT" | `:259-263` (tex `:255-257`) | — | Signage |
| wood batch (`MAT.board` `:27`) | `:186`, built `:269` | **all 3 backings**: `:187,247,264` | Signage (shared) |
| green batch (`MAT.post` `:26`) | `:189` | **all 3 post sets**: `:190-194,248-249,265-266` | Signage (shared) |
| skirt batch | `:274-278` (built outside loop) | town-sign feet only `:275-276` | Signage |
| concrete batch (`:28`) | `:200` | 3 jerseys `:209-211` only | **Barricade** |
| burnt batch (`:29`) | `:201` | burned car `:219-225` only | **Barricade** |
| steel batch (`:30`) | `:202` | hood rail `:228` only | **Barricade** |
| rust batch (`:31`) | `:203` | car trim `:229` only | **Barricade** |

Findings (carried from entsign §2, re-verified at `726782d`):

1. **Clean alignment.** Concrete/burnt/steel/rust instances receive only
   barricade boxes — subgrouping is a partition of the `:269-272` loop
   targets, zero geometry rework.
2. **Wood/green cross all three signs** — never split (that was option C,
   rejected: +4 draws forever to cure one cosmetic board).
3. **Skirt is loop-orphaned** (`:274-278`, explicit `group.add`). It stays
   signage on the outer group; name it in the patch or a later clean-up
   misfiles it by loop membership (§6 risk 4).
4. **Colliders already split by set.** Pushes only at `:212` (3 jerseys,
   hx 0.4 hy 1.5, y −2409.5/−2412.6/−2415.7) and `:230` (car, hx 0.95
   hy 2.3, y −2420). Sign posts/backings/skirt push nothing.

Current game-side anchors (`726782d`): `extraColliders` decl
`game.js:2426` (const, never reassigned); `pushOutExtra` `:3853-3889`
(loop `:3855`, exposed `window.__rsw` `:2436-2437`); player pass behind
length gate `:6389-6401`; dispatch `startRun` `:5827` (`isSurvival`
`:5831`, `state.survival` set `:5832`, toggle `:5878`); loot-toggle
precedent — hidden at init `:6932`, shown `startSurvivalMode` `:5905`,
hidden `stopSurvivalMode` `:5986-5990`; unconditional push
`initSurvival` `:6919` create / `:6955-6959` assign+push, never cleared;
`quitToTitle` `:6037-6055` delegates to `stopSurvivalMode` `:6043-6044`
(no own write); hide-loop exclusion `:7025-7028`; title parks player at
entrance spawn `:7034-7040`.

## 2. Mode matrix under ratified B

| Screen/mode | Signage (6) | Barricade (4) | `extraColliders` |
|---|---|---|---|
| Title (fresh load, init default-off) | **on** | off | 0 |
| Timed 2:00 / free skate | **on** | off | 0 |
| Survival play | on | **on** | 4 |
| Paused / over (`finishSurvival*` `:6095/:6134`) | frozen as left | frozen as left | as left (inert; resynced by next `startRun` `:5878`) |

Ghost price (ratified, not re-litigated): QUARANTINE reads "TOWN CLOSED"
over a visibly open road in skate/title — medium/cosmetic, no collider
either way (entsign §3). Revisit trigger for option C: a tester reads the
board as a blockage. Phone-title caveat stands (title lane Gap 3: panel +
dim hide most of the backdrop at 390×844); B is justified on desktop title
+ in-world west-limit landmark, not as a phone title fix.

## 3. Draw counts

Renderer skips invisible subtrees incl. shadow pass.

| State | Built meshes (`drawCalls` field, static) | Rendered entrance meshes |
|---|---|---|
| Survival | 10 | **10** (3 planes + wood + green + skirt + 4 barricade) |
| Skate / title | 10 | **6** (saves the 4 barricade batches) |

Rejected comparators: A whole-group = 10/0 (loses sign + title subject);
C 3-way = 14/4 (permanent +4 in survival).

## 4. Spec per file (diff snippets NOT applied; re-grep symbols at apply time)

### 4.1 `web/entrance.js` — subgroup partition (E1, E2) + optional slot close (E3)

E1 — merge partition at `:268-272` (skirt `:274-278` untouched, stays on
outer group; subgroup defaults `visible=true` so `entrance_test.html:114`
still renders the full set piece):

```js
   // ---- merge and add -------------------------------------------------------
-  for (const batch of [green, wood, concrete, burnt, steel, rust]) {
-    const mesh = batch.build();
-    if (mesh) group.add(mesh);
-  }
+  // 2-way split (entsplit B): signage batches stay on the outer group in
+  // every mode; barricade batches go in the survival-only subgroup that
+  // game.js setEntranceGate toggles. Default visible here; game.js init
+  // hides it (mirrors loot). Skirt below stays signage — do not move it.
+  const barricade = new THREE.Group();
+  barricade.name = 'rogersville-barricade';
+  group.add(barricade);
+  for (const batch of [green, wood]) {
+    const mesh = batch.build();
+    if (mesh) group.add(mesh);
+  }
+  for (const batch of [concrete, burnt, steel, rust]) {
+    const mesh = batch.build();
+    if (mesh) barricade.add(mesh);
+  }
```

E2 — return shape + recursive count at `:280-287` (direct children become
7: 3 planes + wood/green + subgroup + skirt; recursive count keeps the
field at its current meaning, 10):

```js
   scene.add(group);

+  let drawCalls = 0;
+  group.traverse(o => { if (o.isMesh) drawCalls++; });
   return {
     group,
+    barricade,
     colliders,
     spawn: { x: ENTRANCE.x, y: ENTRANCE.y, h: ENTRANCE.h },
-    drawCalls: group.children.length,
+    drawCalls,
   };
```

Untouched in `entrance.js`: `Batch` `:112-146`, `MAT` `:25-32`, all plane
geometry, every wood/green box site (`:187,190-194,247-249,264-266`), both
collider pushes (`:212,230`), header comment (its "single-digit" claim
`:8-9` is already stale at 10 — not this patch's churn).

E3 — **slot CLOSE (carried recommendation; bundle only on boss confirm)**.
Jersey-3 mesh+collider extended +1.0 m together (collider hy 1.5→2.0 ⇒
spans y −2417.7…−2413.7, touching the car north face −2417.7 at `:230`;
north overlap with jersey-2 is harmless — the chain already overlaps):

```js
-  for (const my of [-2409.5, -2412.6, -2415.7]) {
+  // Jersey 3 extended +1.0 m (mesh + collider together) to close the
+  // 0.5 m slot to the car — entsplit carried rec: CLOSE (§5).
+  for (const [my, extra] of [[-2409.5, 0], [-2412.6, 0], [-2415.7, 1]]) {
     const wz = -my;
-    concrete.box(bx, base + 0.18, wz, 0.78, 0.36, 3.0);
-    concrete.box(bx, base + 0.62, wz, 0.52, 0.52, 2.9);
-    concrete.box(bx, base + 0.9, wz, 0.3, 0.06, 2.8);
-    colliders.push(boxCollider(bx, my, 0.4, 1.5));
+    concrete.box(bx, base + 0.18, wz, 0.78, 0.36, 3.0 + extra);
+    concrete.box(bx, base + 0.62, wz, 0.52, 0.52, 2.9 + extra);
+    concrete.box(bx, base + 0.9, wz, 0.3, 0.06, 2.8 + extra);
+    colliders.push(boxCollider(bx, my, 0.4, 1.5 + extra / 2));
   }
```

Never collider-only (0.5 m invisible lip) or mesh-only (walk-through lip).

### 4.2 `web/game.js` — helper (G1) + three call sites (G2–G4)

G1 — helper immediately after `pushOutExtra` (`:3889`, before the
`playing` banner `:3891`). In-place clear-then-push: `startSurvivalMode`
fires on every survival `startRun` incl. `R`/again restarts (`:4023`,
`:4086-4087`); push-alone would duplicate 4→8→12 and double-push. The
`e.barricade` guard makes a partial patch (game.js without entrance.js)
no-op instead of toggling the whole group back to option A:

```js
+// Entrance gate (entsplit B / entgate §2): barricade subgroup visibility
+// and extraColliders move together, survival only. Signage on the outer
+// group stays visible in every mode (incl. the QUARANTINE ghost board).
+// extraColliders is const (:2426) — clear in place, never reassign;
+// consumers read the live array (:3855 loop, :6389 length gate).
+function setEntranceGate(on) {
+  const e = survival && survival.entrance;
+  if (!e || !e.barricade) return;
+  e.barricade.visible = on;
+  extraColliders.length = 0;
+  if (on) extraColliders.push(...e.colliders);
+}
```

G2 — init default-off, replacing the unconditional push at `:6959`
(`survival` is assigned `:6955` before this line, so the helper resolves;
mirrors `loot.group.visible = false` `:6932`):

```js
   survival = { hud, entrance, night, loot, objectives, spawn: entrance.spawn,
     lastObjective: -1, cycle: 0, banked: 0, swarm };
   campLight = new THREE.PointLight(0xff9a3c, 0, 16, 2);
   scene.add(campLight);
-  extraColliders.push(...entrance.colliders);
+  setEntranceGate(false); // init default OFF; first survival start turns it on
```

G3 — start, beside loot-show `:5905`:

```js
   survival.loot.group.visible = true;
+  setEntranceGate(true);
```

G4 — stop, beside loot-hide `:5990`, inside the `if (survival)` block.
Unconditional-off, **never keyed on `state.survival`**: `startRun` clears
it before the call (`:5832`→`:5878`) while `quitToTitle` calls stop while
still true then clears (`:6043-6045`) — a keyed write diverges by path:

```js
     survival.loot.group.visible = false;
+    setEntranceGate(false);
```

Explicitly **no writes** in: `quitToTitle` (delegates `:6043-6044`),
`finishSurvival*` (inert in `over`, resynced by next `startRun`),
pause/resume. No change to: decl `:2426`, `pushOutExtra`, player pass
`:6389` (length gate already no-ops on empty), hide-loop exclusion
`:7025-7028` (outer name frozen; subgroup is not a scene child, so it is
never captured), title spawn park `:7034-7040`.

## 5. Slot: close vs widen (recommendation carried — CLOSE)

| Option | Effect | Verdict |
|---|---|---|
| **Close** (E3 above) | Continuous survival wall y −2408.0…−2422.3; pin-pocket grind gone; skate unaffected (gated off) | **Recommended** (entgate §4.3, hollowextra default) |
| Widen to deliberate 2nd gap | Needs ≥1.2–1.4 m (Hollow Ø0.9 + margin), ≥2.2 m for traffic-width bodies; mid-road breach + Hollow gap-steering must be priced | Rejected — no design ask for a second breach |
| Leave 0.5 m | Passes nothing (skate Ø0.6 > 0.5); survival pin-pocket at slot mouth remains | Rejected — accident of centreline placement, not a decision |

## 6. Top risks

1. **XOR divergence / partial patch.** A second writer to
   `barricade.visible`/`extraColliders`, or E1/E2 without G1–G4 (or vice
   versa), recreates invisible/ghost walls. Single helper + proof P1 grep;
   the `e.barricade` guard fails safe to walk-through, which P2 catches.
2. **Restart duplication if `length = 0` is dropped** in editing G1 —
   `R`/again restarts double-push (§4.2). Load-bearing line; P5 counts it.
3. **Ghost QUARANTINE flagged in review** despite ratification — captures
   show "TOWN CLOSED" over open road in timed mode. Accepted in B;
   revisit trigger is a tester reading it as a blockage (entsign §6).
4. **Accounting drift:** dropping the E2 traverse reports `drawCalls` 7
   (direct children) and blinds `entrance_test.html:115,160-167`; filing
   the skirt (`:274-278`) into the subgroup hides town-sign feet in skate.
   P1/P6 grep both.
5. **Survival ped residual survives the gate.** Peds update in all modes
   (`game.js:6537`); US-72 offsets land inside jersey-3/car footprints
   (entgate §3.2). Skate rendered incursion → 0; survival clip unchanged —
   separate ped-masking slice, counted separately in P4, never laundered.
6. **Anchor rot.** `game.js` churns (entgate was written at `93fc92e`,
   re-anchored here at `726782d`); re-grep by symbol before patching.

## 7. Slice order

1. **Entsplit M+B, one atomic patch:** `entrance.js` E1+E2 + `game.js`
   G1–G4. E3 bundled iff boss confirms CLOSE in the same patch.
2. **Slot (if not bundled):** `entrance.js`-only E3, before Hollow S1.
3. **Hollowextra S1/S2 after the gate** (chase/spawn `pushOutExtra`) —
   never before, so Hollow can't wire into skate colliders.
4. **Ped masking (L)** — independent, not bundled.

## 8. Proof bar — mode-matrix asserts (binding; assertions to run, not results)

Pre-patch prediction at `726782d`: P2–P4 FAIL by construction (barricade
always visible, `extraColliders.length === 4` from init, in every mode).
This lane ran no browser.

- **P1 Static audit.** Grep `setEntranceGate|barricade|extraColliders` in
  `web/`: writers = helper (G1) + calls G2/G3/G4 only; no writes in
  `quitToTitle`/`finishSurvival*`; wood/green box sites
  (`entrance.js:187,190-194,247-249,264-266`) untargeted; skirt mesh
  parent = outer group; hide-loop exclusion (`game.js:7027`) intact.
- **P2 Mode matrix.** Fresh load: signage visible ×6,
  `barricade.visible === false`, `extraColliders.length === 0`,
  `pushOutExtra(1540,-2412.6,0.45)[2] === false` and
  `pushOutExtra(1540,-2420,0.45)[2] === false`. Survive start: all flip
  (visible, length 4, both probes hit). Timed/free start: flip back.
  Quit-to-title: flip back. **XOR assert every transition:
  `barricade.visible === (probe hit at either centre) ===
  (extraColliders.length === 4)`**; signage visible in *every* state,
  asserted separately so a whole-group (A) regression fails loud.
- **P3 Restart idempotency.** Survive → `R` ×3 → again: length stays 4
  (not 8/12/16); push-out delta at a jersey face equals the
  single-collider value each time; gate matches mode after each.
- **P4 Behaviour.** Scripted US-72 x=1540 crossings, skate: ≥20 traffic
  crossings, rendered incursion (body ∩ footprint **and** visible) = 0;
  player crosses the former line — no bail, no `hitAny` slow. Survival:
  head-on jersey/car outcomes identical to pre-change (bail/halve
  `:6397-6400`); ped counters reported separately per mode (survival
  residual expected >0 possible, §6 risk 5).
- **P5 Draw counts.** Rendered visible entrance meshes: survival 10,
  skate/title 6. `entrance_test.html`: full set piece rendered,
  `__entranceTest.entranceCalls === 10`, `colliders.length === 4`, spawn
  `{x:1500, y:-2405, h:1.885}` unchanged.
- **P6 Slot (only if E3 lands).** Survival probes along y −2417.2…−2417.7
  at x=1540 hit continuously (no slot); mesh face and collider face
  coincide at −2417.7 (no invisible lip — probe at the mesh edge).
- **P7 Acceptance views.** Before/after at the entrance in title, timed
  and survival (desktop counters supporting); 390×844 phone spot-check
  title → free skate → survive crossing x=1540 each way, screenshot per
  mode — phone is acceptance per repo rules; desktop alone never closes M.

---
Skipped: no browser/device run (lane), so P2–P7 are code-traced asserts
from `entrance.js` + `game.js:2426,3853,4023,4086-4087,5827-5878,5896-5905,
5986-5990,6037-6045,6389,6917-6959,7025-7040` at `726782d`; traffic GLB
widths and US-72 width at the south gap not re-measured (entgate §3 stands);
BRIDGE OUT passability pre-existing, not adjudicated. Unresolved: only the
E3 bundle-vs-separate timing (boss confirm) — CLOSE itself is the carried
recommendation. Risk: anchors rot with `game.js` churn — re-grep by symbol.
