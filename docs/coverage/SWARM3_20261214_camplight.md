# SWARM3 camplight — campfire / site lighting design (2026-12-14)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified
`git rev-parse --short` + grep this pass). Read-only audit of `web/game.js`,
`web/base.js`, `web/daynight.js`; no browser, no code edits. Builds on
`SWARM3_20261214_nightloop.md` M1 (beacon campfire, decision pending there).

## Verdict

**Ship S: one pooled, shadowless `PointLight` parked on the active site's
intact campfire, survival-only, night-ramped, flickering — lighting only,
no safety mechanic.** This closes the nightloop Gap 4 visibility hole
(unlit campfire, `base.js:71`) for build/defense at a measured cost of
+1 light in the shader and 0 draws. Reject per-campfire lights and
point-light shadows on the phone budget. Whether light also repels/slows
Hollow (nightloop M1) is a boss gameplay decision — explicitly out of S/M.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Point light | `THREE.PointLight(color, intensity, distance, decay)` — omni light at a position; three r169 physical falloff when `decay=2`. |
| Falloff | Brightness vs distance: `intensity / d^decay`, smoothed to 0 at `distance` cutoff (three's `getDistanceAttenuation`). |
| Pooled light | One pre-created light object reused for whichever campfire is "the" lit one; moved/`intensity=0`, never added/removed at runtime (light *count* changes force shader recompiles). |
| Night factor | 0 by day → 1 at night, derived from day-cycle progress `p` (`daynight.js`); scales campfire intensity. |
| Flicker synth | Procedural sum-of-sines brightness wobble computed in JS (no asset, no audio dependency); same phase may later drive a crackle synth gain. |
| Governor step | One rung of the auto-quality ladder (`game.js:2177+`); proposed new rung dims/kills the lamp before sun shadows are sacrificed. |

## 1. Current lighting audit (HEAD `93fc92e`)

| Fact | Evidence |
|---|---|
| Shipped scene has exactly 2 lights: `HemisphereLight(0xd6e6f4,0x6b7050,0.5)` and `DirectionalLight(0xfff2dc,3.1)`, `castShadow`, 1024² map, ±48 m ortho, far 240 | `game.js:296-311` |
| Shadows on, PCFSoft, ACES exposure 0.95 | `game.js:261-264` |
| **Zero `PointLight` (or Spot/RectArea) constructions in game code** — grep hits only in vendored `three.module.js` and `examples/jsm/loaders/GLTFLoader.js:577` (loader capability, unused by campfire) | grep `web/` this pass |
| Test pages (`daynight_test.html:71-74`, etc.) each build their own hemi+sun — not the shipped scene | `web/*_test.html` |
| Night preset is readable, not black: sunI 0.7 (cool), hemiI 0.9 (dark blue/grey), exposure 0.84, fog 110–750 m | `daynight.js:43-46` |
| Survival owns the sun via `createDayNight` + `night.update`; free mode sets position directly | `game.js:6871, 6471, 6680` |
| Campfire = 6 stone boxes + 3 wood cylinders + 1 **cloth** cone (flame-shaped, unlit beige) + soil disc; no light, no emissive, no radius | `base.js:71-83` |
| Base materials are flat `MeshLambertMaterial` by palette name (`base.js:248-251`), merged per material into intact/rubble meshes (`base.js:252-254`) — **no per-piece emissive hook exists**; one shared material drives every campfire | `base.js:248-254` |
| No lamp/banner buildable pieces: `BUILDERS` has 8 kinds (campfire…garden_plot) | `base.js:70-156` |
| Town street lights are geometry only: pole + `COL.lamp` head box (`#f3e2b0`), merged into town paint, positions not retained in any registry | `game.js:2593, 2984-2989, 3728` |
| "Banner" in game is the DOM raid banner, not a world piece | `game.js:4735-4740` |
| Dynamic shell-drawn piece precedent exists: gate visuals in their own group, positioned via `footprint()` + `sampleGroundGrid()`, `hp>0` only, Lambert with emissive | `game.js:4562-4611` (footprint `4583-4586`, gate mat `4568`) |
| Campfire is walkthrough (D3) and raid-destructible (dmg 10) | `game.js:4474, 4711, 4892` |
| Governor: `fpsEma <28` for 4 s → pixelRatio steps down, then `sun.castShadow=false`; restored only by `resetGovernor()` on vehicle change. **No lamp rung.** | `game.js:2177-2224, 2192-2200` |
| Audio is a synth (`sound()` notes table) with `if(!audio) return` + try/catch; there is **no fire/crackle sound** today | `game.js:5730-5797` (guard `5736`) |
| Piece enumeration for placement: `base.listPieces()` (`base.js:673`, copies with `index`), `base.footprint(type,cell,rot)` (`base.js:345`), active site via `base.getSite()` | `base.js:345,673`; `game.js:4532` |

Net: night visibility at a base today is whatever the moon/hemi preset
gives everywhere — the campfire, the design's own upgrade point
(`SURVIVAL_DESIGN.md:288-297`), is visually indistinguishable from rubble.

## 2. Spec (S baseline numbers)

### 2.1 The pooled light

Create **once**, in `initSurvival()` beside the night object
(`game.js:6871`), before survival play renders; add to `scene`; never
remove, never toggle `visible`:

```js
new THREE.PointLight(0xff9a3c, 0, 16, 2)   // color, intensity, distance, decay
light.castShadow = false                    // forever — see §4 risks
```

Fixed color/distance/decay after construction (uniforms stay constant →
no recompiles from tuning intensity alone).

Per-frame (survival play only), no allocations, no scans:

```
nightFactor = clamp01((p - 0.70) / 0.20)          // p = survival.night.getProgress()
flicker     = clamp(0.94 + 0.10*sin(t*11.3) + 0.05*sin(t*23.7+1.7)
                        + 0.04*sin(t*5.1), 0.85, 1.13)   // sum-of-sines, ~0.3–4 Hz, no strobe
intensity   = 12 * nightFactor * flicker * lampScale    // lampScale: governor, §3 (1 normally)
```

- **Survival-only:** `intensity = 0` whenever `!state.survival` (free
  skate/timed). The object stays in-scene at intensity 0: shader light
  count stays 1 after load, no per-switch recompile. Accepted cost,
  measured in §5 proof bar; if free-mode fps drops materially, the
  fallback is lazy-create on first survival entry (one compile hitch at
  run start) — boss picks after numbers, not before.
- Frozen while paused (t from the survival clock, not wall clock) —
  same discipline as the day cycle caller (`daynight.js:8-11`).

### 2.2 Falloff numbers (intensity 12, decay 2, distance 16)

| d (m) | 1 | 2 | 3 | 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|
| irradiance | 12.0 | 3.0 | 1.33 | 0.75 | 0.33 | 0.19 | 0.09 | 0.04 |

(cutoff smoothing `pow2(1-(d/16)^4)` included ≥10 m.) Reference points:
night moon directional is 0.7 everywhere (`daynight.js:44`), hemi 0.9 on
dark colors (`:45`). So: campfire dominates inside ~3.5 m, readable
ground/fence pool to ~6–8 m, moon takes over beyond — correct hierarchy
for a 1×1 piece + its fence line. Effective pool ≈ 6 m radius, beacon
glow to ~10 m. Directly-under-flame texels (d≈0.55 m → ~40) will clip
to a hot core under ACES — intended, the flame cone mesh (§2.4) sits in
it; if screenshots show a white disc >1 m wide, drop base to 9 (tuning
range 9–14, re-shoot per §5).

### 2.3 Parking (which campfire, where)

- Candidates: `base.listPieces()` filtered `type==='campfire' && hp>0`
  (rubble never lights — gate precedent `game.js:4582`). `listPieces`
  already scopes to the active site (`rebuildBaseColliders` iterates it
  directly, `game.js:4535`).
- Choose nearest to player; compute **only on rebuild events**
  (`rebuildBaseColliders` call sites: place/remove/repair/raid/site
  switch), never per frame.
- Position: `fp = base.footprint(p.type,p.cell,p.rot)`;
  `light.position.set(fp.cx, sampleGroundGrid(fp.cx,fp.cy)+0.55, -fp.cy)`
  — map-Y→−Z exactly as gates (`game.js:4585-4598`) and sun
  (`daynight.js:140`). No candidate → intensity 0 (object stays).
- Multiple campfires at one site: S lights the nearest only. Others are
  dark stone — pool slot 2 is M (§3), not per-piece lights.

### 2.4 Flame visual (S: optional, 1 draw)

Lambert materials are shared/merged (`base.js:248-254`), so per-piece
emissive would need a palette split and would still glow through
rubble. Instead: **one pooled flame cone** (r 0.13, h 0.38, base at
campfire +0.16 y — inside the existing cloth cone `base.js:80`),
`MeshBasicMaterial(0xffa63d)`, parked with the light, hidden when
unlit. S may ship light-only and add this after screenshot review;
never split `PALETTE` for it.

### 2.5 Lamp / banner pieces

None exist (§1). Town street-light heads (`game.js:2988`) are merged
paint with no position registry — lighting them needs a registry built
where `streetLight()` is called (`game.js:3728`) plus pool slots.
That is M/L below, not S. A buildable lamp piece is a new `BUILDERS`
kind + economy/defense decisions — L only, boss-owned.

## 3. Slices

### S — pooled campfire light (hours, no assets)

1. Create pool light (§2.1) in `initSurvival()`; `castShadow=false`.
2. `parkCampfireLight()` on `rebuildBaseColliders` (§2.3) + pooled
   flame cone (§2.4, droppable if screenshots pass without it).
3. Per-frame intensity (§2.1) in the survival update near
   `night.update` (`game.js:6471`); forced 0 outside survival/paused-menu.
4. Lamp scale in governor (§4) — at minimum `lampScale` variable wired
   to the new rung, default 1.

### M — second slot, governor rung, polish (days)

1. **Pool slot 2** (created same way, intensity 0 until used): second
   campfire at the site *or* nearest town street-light head within
   30 m of camera (needs the `streetLight` position registry). Light
   count becomes 2 permanently — ship only if §5 fps proof shows
   headroom with 1.
2. **Governor rung** (§4) + flame-cone emissive flicker sync (same
   `flicker` value drives cone color multiplier) + distance fade
   (intensity × clamp01(1 − (camD−40)/30)) so far sites don't glow
   through fog.
3. Optional crackle: reuse the existing synth (`sound()` noise path,
   `game.js:5741`-style bursts) with gain ∝ `flicker` phase, proximity-
   gated — only if audio budget allows; light must not depend on it
   (`game.js:5736` guard pattern).

### L — network / gameplay (boss decisions, not lighting)

1. Beacon network: pool → 4, all sites' campfires + streetlights by
   camera distance (registry + priority queue).
2. Buildable lamp piece (new kind, cost, raid target?) — economy call.
3. **Light-as-safety** (Hollow spawn/seek radius, nightloop M1):
   gameplay, needs its own spec; S/M deliberately give no protection.
4. Point-light shadows: cube-map render per frame on phone — reject
   unless a future device proof overturns it.

## 4. Cost vs the shadows-off night budget + risks

**Where the money goes today:** the sun's 1024² shadow map over a
96 m ortho box (`game.js:301-307`) is rendered every frame even at
night (moon 0.7). The governor only sacrifices it as the *last* rung
(`game.js:2218-2222`). A shadowless point light costs: +1 `NUM_POINT_LIGHTS`
in every Lambert/Standard program (one extra direct-light term per
fragment) + 0 draws, 0 shadow passes. That is strictly cheaper than
the sun shadow map it should protect.

**Proposed governor order:** pixelRatio steps → **lamp rung**
(`lampScale 1 → 0.5 → 0`, intensity-only, zero recompiles) → sun
shadows off. Also restore `lampScale=1` in `resetGovernor()`
(`game.js:2192-2200`) or a vehicle change mid-survival leaves the
campfire permanently dark. Optional tuning (needs fps proof, not S):
at night (`p≥0.75`) the moon shadow is visually faint — governor may
skip to shadows-off one rung earlier at night only.

| # | Risk | Mitigation in spec |
|---|---|---|
| 1 | Shader recompile hitch if light count changes 0→1 (or 1→2 in M) mid-session | Create pool at load (`initSurvival`), constant count forever; never `visible`-toggle. Measure compile time once in proof bar. |
| 2 | Hot white disc directly under flame (d≈0.55 m) | Accept <1 m core; tuning range 9–14 (§2.2); judge by screenshot, not theory. |
| 3 | Rubble/stale campfire stays lit after raid damage | `hp>0` filter + re-park inside `rebuildBaseColliders` (raid path already rebuilds, `game.js:4892→4788-4804` region). |
| 4 | Coordinate sign error (map Y vs −Z) parking light mirrored | Copy gate precedent verbatim (`game.js:4585-4598`); proof screenshot from two headings catches it. |
| 5 | Free-skate pays +1 light forever (pool created at load) | Intensity 0 there; measured in proof bar; lazy-create fallback named in §2.1. |
| 6 | Flicker reads as strobe / photosensitivity | Bounds 0.85–1.13, components ≤3.8 Hz (§2.1). No audio-clock dependence, works muted (`game.js:5736`). |
| 7 | Governor leaves lamp dead after vehicle-change reset | Restore `lampScale` in `resetGovernor()` (§4). |
| 8 | Scope creep into Hollow safety (nightloop M1) | S/M are visibility-only; safety radius is L3 boss decision. |

## 5. Proof bar (all required before "done")

**Screenshots** (survival, active site, portrait phone viewport +
desktop; night forced via `survival.night.apply('Night')`,
`daynight.js:150-155`):

1. Night p=1.0, lit campfire: camera at ~3 m, ~8 m, ~20 m — pool,
   fence line, and beacon glow read as §2.2 table; no white disc >1 m.
2. Dusk p≈0.8 mid-ramp (half intensity) and dawn p≈0 (dark).
3. Campfire destroyed (raid dmg to hp=0): flame/light off, rubble dark.
4. Site with no campfire: intensity 0, frame matches pre-change night.
5. Free skate daytime: unchanged (intensity 0).

**fps / cost** (60 s at lit site, night, phone-class viewport):

6. `fpsEma` steady-state ≥ baseline−2 fps with light on vs intensity 0;
   governor does not step pixelRatio or shadows-off because of the
   light alone; `renderer.info` render calls unchanged (light = 0 draws).
7. One-time program-compile hitch at survival entry measured and
   reported (not per flicker, not per toggle — toggle test: enter/leave
   survival 3×, zero recompiles after the first).

**Functional:**

8. Place 2nd campfire → nearest-to-player wins; destroy nearest →
   light moves to the survivor or off; remove → off; switch site →
   follows or off. Each within one rebuild, no per-frame scan.
9. Flicker log (sampled intensity): within 10.2–13.6 at full night,
   0.85–1.13 ratio bounds, frozen while paused.

> Skipped: browser run (brief: cloud/light lane, no browser/code edits)
> — all numbers above are spec targets from `93fc92e` code, unproven on
> device. Risk: three r169 physical-light scaling for Lambert may need
> the §2.2 tuning range exercised against real screenshots before M.
