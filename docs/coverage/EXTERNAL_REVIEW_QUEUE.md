# External playtest review — queue (owner-pasted 2026-12-14)

Source: full-run playtest in another workspace (262 pts, 1 spot, best saved;
cloud browser ~2 fps software-rendered, so speed/phone feel unjudged there).
Boss mapping vs this repo's current HEAD — DONE / IN-LANE / QUEUED. Queue
only; lanes rotate onto QUEUED items as slots free (cap 3 agents).

## Bugs/risks from the review
| # | Item | Status |
|---|---|---|
| 1 | Map heavy: 7,413 draw calls/view, 2.6M tris, 28k meshes all at once | QUEUED (big): merge static meshes per material per tile + instance trees; chunked meshopt GLB already shipped (submitted tris measured ~1.35M at spawn forward), merging is the next perf step, not started |
| 2 | Clock slows below 20 fps (dt cap 0.05); HUD says 20 fps | FPS meter DONE `64401c6` (unclamped dt). Run TIMER still dt-based: QUEUED small fix (real elapsed for clock only) |
| 3 | Photo spots wrong: headings vs "face" text (2,3,5,8,9); spot 4 inside footprint/27m off road; spot 9 xy↔latlon 94m apart; spot 10 23m off Wheeler between walls; spot 2 empty field | IN LANE: spot-fix lane expanded 2026-12-14 to validate+fix all 10 (on-road, outside footprints, heading matches text, xy==latlon) |
| 4 | Storefront signs don't read; 6 missing sign PNGs, 17 business warnings in build_report | PARTLY IN LANE: MODELS slice 1 adds sign/awning boards (downtown). Missing sign PNG generation QUEUED (relates to known pytest bank_sign failure) |
| 5 | Riders D/E on disk, menu offers only A/B/C | IN LANE: wiring rider D/E + vehicle variants/types now |
| 6 | True 180 impossible on flat (max ~159°); scoring rounds >90° up to "180 ollie" | QUEUED gameplay tune (spin rate/air or honest thresholds) after wiring lane frees game.js |
| 7 | Compare teleports player; clock reportedly keeps going; README says `c` but no C key bound | QUEUED small: restore pre-compare position on exit, bind C, verify clock paused in compare |
| 8 | Trees on pavement (Wheeler, strip lot); web guard checks buildings not roads+8m | QUEUED: road guard ≥8m for trees/props in builder |
| 9 | "Start downtown" spawn ~500m south of Town Hall, no lane paint | QUEUED: spawn selection at storefront block; verify lane paint there |
| 10 | Bare yards/lots (driveways/trees/props unfilled in data/world) | QUEUED set-dressing (see Ideas 1) |

## Ideas, ranked (reviewer's order)
1. Town reads at skate speed — driveways, fences, mailboxes/bins/hydrants,
   poles+wires, lamps, curb cuts, parking stalls, bushes/foundation planting,
   legible shop boards, sidewalk/curb geometry, no bare black walls, road
   guard for all vegetation/props. QUEUED (downtown props/poles partially
   shipped already; rural yards are the gap). Set-dressing lane after MODELS.
2. Board feel — ollie charge meter UI, spin/air tune (bug 6), ramps/banks/
   stairs/drop-off set pieces near spawn, camera collision + pull-back at
   speed, 20s first-run tutorial. QUEUED; manuals/wheelies + challenges
   already DONE (`a6551d3`).
3. Data into play — 10-spot photo challenge, business missions ("deliver
   to Route 72 Grill"), landmark time trials, spot-of-the-day/per-run
   stars/share card/local leaderboard. QUEUED later (8-challenge base done).
4. Progression/sharing — unlock riders D/E/decks by score/spots, best-run
   ghost/replay, 5-10s clip or trick photo share. QUEUED later (photo-mode
   PNG save already in).
5. Performance/mobile — merge/instance/stream tiles+load screen (bug 1),
   quality presets with Low as phone default, analog/tilt steering.
   QUEUED; auto-quality governor already in, explicit presets not.
6. Presentation — title flyover, music/bird ambience, trick log on results,
   minimap zoom + landmark names, Dawn/Golden/Dusk balance (Golden dark).
   QUEUED; quit-to-menu DONE `64401c6`, synthesized SFX in.

## Order
Quick wins first (reviewer): timer fix, spot table (in lane), D/E (in lane),
sign legibility (MODELS lane) — then map merge (makes phone testing honest),
then set-dressing / board-feel queues above. Interiors entry: PARKED by
owner 2026-12-14 (geometry stays in builders; collision/entry lane later).

## Owner additions 2026-12-14
- **Reverse shared with brake** (QUEUED, game.js lane after emotes): the
  brake input (↓/S + touch Brake pad — already one shared `input.brake`)
  doubles as reverse at standstill. Spec for lane: cars/pickup/suv/atv +
  variants — brake held while v < ~0.4 m/s ramps reverse to maxRev ≈
  3.5 m/s (bike/ebike ≈ 1.5 m/s pedal-back); at speed brake still brakes
  (skate/longboard unchanged: brake/manual only, no reverse). Hysteresis
  so it doesn't jitter around 0. HUD shows signed speed already — add a
  small R indicator while reversing. Steering in reverse follows v sign.
- **UI pass — PHONE-FIRST** (owner 2026-12-14: "very phone friendly";
  QUEUED after emote lane frees game.js/index.html): primary target is
  phone Safari portrait ~390x844, single-thumb use. Bar: ≥44px touch
  targets (aim 48), no hover-only affordances, safe-area insets
  (notch/home-bar), every panel reachable without page scroll (pause
  panel currently overflows — challenges rows fall off the bottom at
  390x844 — needs max-height + internal scroll or compaction), HUD
  legible at arm's length, no minimap/pad/toast overlap, bottom pads
  thumb-reachable. Desktop secondary but must not break. Verify with
  390x844 + 1280 screenshots of title/HUD/pause/over/results.

## Beta priority (owner override 2026-12-14)
Animations/polish (victory/emote refinement) PARKED — shipped emotes are
good enough; revisit after beta. Beta bar: hand it to someone and it
feels like a finished playable game on their phone. Order:
1. Looks: MODELS slices shipped via boss world rebuild (+signs, interiors
   geometry, merge step) — downtown frontage/signs/readability first.
2. Phone playability: UI pass (above), reverse-on-brake, perf merge
   shipped in the rebuild, run-timer real-elapsed fix.
3. Core-loop correctness: compare restore-position + C key, spin/air
   180 tune/honest scoring, spawn-at-downtown check, tree road-guard.
4. Baseline set-dressing pass (driveways/fences/mailboxes/poles/curb
   cuts near spawn+downtown) — enough that yards don't read bare.
Post-beta: photo challenge, business missions, time trials, unlocks,
ghost/clips, minimap zoom/names, flyover/ambience, animation polish.

## Map-wide rebalance (owner 2026-12-14)
Downtown frontage is good-enough at boss 7 (pulled, readable signs,
collision honest) — stop micro-polishing that one stop. MODELS effort
shifts map-wide: kit-house coverage audit + extension to every stage,
then the dressing pass (Phase A downtown/lot1205, Phase B town-wide
derived driveways per DRESSING_PASS_SPEC.md), proven at spread
locations (downtown, lot1205, rural tail, LeeMid) — not one stop.

## Cloud swarm rule (owner, 2026-12-14 PM)
Mass-swarm anything cloud-side: design/analysis/code-writing/spec lanes
can run many in parallel. Local-heavy work (Blender builds/renders,
headless-Chromium proofs, big GLB parses, test servers) stays
boss-serialized, max 1 at a time, until owner raises it. When in doubt
whether a task is heavy, treat it as heavy.

## PC load rule (owner, 2026-12-14 PM — overrides speed pressure)
Never overrun the user's PC: at most 2 heavy local processes at once
(Blender builds/renders, big GLB parses, headless Chromium proof runs).
Boss serializes rebuilds/renders; lanes stagger heavy proofs; cloud
analysis/design lanes don't count. If in doubt, queue the heavy proof.

## Agent session policy (boss, 2026-12-14)
Default: FRESH sub-agent per bounded assignment (self-contained prompt +
repo docs as memory — briefs/logs/checkpoints carry state, transcripts
don't need to). Reuse a session only for tight iterative loops (same
lane, next slice, ≤3 assignments) where accumulated context demonstrably
pays (MODELS render/score rounds). Retire long sessions with a written
handoff into the lane's log/brief. Rationale: context-window cost grows
per round on continued sessions; fresh lanes here have repeatedly
performed equal-or-better on bounded briefs (spawn fix, Phase A).

## Post-apocalyptic art direction + skill use (owner 2026-12-14 PM)
Buildings should LOOK post-apocalyptic (survival backdrop): weathered
faded tints, boarded windows on a subset, overgrown foundations, decayed
storefronts (some boarded bays, signs kept). Applies to kit houses,
pulled storefronts, and dressing. Boss standing rule: run owner prompts
through the pstack skills where they fit — sharpen (deeper-not-bigger
lane prompts), reframe (expert vocabulary for the build), blast-radius
before integration changes, prove-it-works before any "done" claim,
interrogate for audits — invoke by name / load the SKILL.md when a new
session doesn't have it registered yet.

## SURVIVAL IS THE PRODUCT (owner override 2026-12-14 PM)
Exact buildings no longer matter much; turning this into a survival game
is the priority. Building/world work now serves survival readability
(navigation, scatter/loot landmarks, claimable sites), not likeness.
The other workspace's survival shell (entrance/Day1, scavenge, haul HUD,
objectives, daynight) is LIVE in the merged build. Next survival work:
integrate web/base.js into that shell per SURVIVAL_SHELL_DESIGN.md
(phases A–D), reconcile overlaps (scavenge/objectives vs base economy).
Proposed defaults for the design's open owner decisions (boss proposal,
owner may override): D1 gate toggleable (open/closed), D2 base persists
across death/run-end, D3 campfire/bedroll/garden walk-through, stash/
fence/gate/workbench/collector collide, D4 start with small kit
(bedroll+campfire affordable), D5 full refund on remove, D6 never charge
for a placement that failed to save. Dressing pass continues (it aids
survival navigation/looting readability) but no longer outranks shell
integration; map-completeness audit stays (loot/navigation coverage).

## Likeness rule REMOVED (owner override 2026-12-14, supersedes 8/10 loop)
The "loop until buildings look like the real ones, 8/10" gate is deleted
from the plan. Buildings no longer need to match their real counterparts:
place generic category assets (CC0 kit, procedural fallback) on the real
footprints viewed from above — correct location/shape/orientation is the
requirement; close-up likeness nitpicks come later, after a better-looking
whole-game build is playable. Roads stay procedurally ribboned from the
real road graph (placement-exact by construction; free road tiles would
break alignment) — road looks improve via markings/curbs/dressing passes.
MODELS lane works placement-completeness + anti-blocky only; boss
critic scores are advisory context, not gates, until owner reinstates one.

## PLAN CHANGE (owner override 2026-12-14): generic archetype buildings
Speed over per-building sculpting. Buildings become category-generic
(CC0 kits: church / house variants / store / barn + oak trees), placed
by OSM kind+footprint with scale caps and procedural fallback. Stays:
pulled-to-line positions, sign textures, bake/extract pipeline.
MODELS loop re-scoped: per-category adoption proven by boss-scored
renders vs current procedural (adopt only winners). The CC0 scout
below is now the MODELS lane's main path, not a side quest.

## Free-asset scout (owner suggestion 2026-12-14)
Boss assessment: CC0 assets cannot match SPECIFIC Rogersville buildings
(no free model of that church/storefronts exists) — generic houses would
regress likeness vs the procedural loop. Where free assets may win:
canopy trees (anti-blocky), dressing props, possibly a hero church.
Scout lane at next rotation (CC0 only per AGENTS.md allowed sources:
Kenney/Quaternius/ambientCG/Poly Haven + verified CC0 packs; licences
recorded in data/sources.json + credits regen if adopted): candidates
for (1) hero church, (2) downtown storefront archetypes, (3) oak canopy
trees, (4) fence/mailbox/hydrant/lamp props — each with licence proof,
poly/texture budget, and ONE hero swap proven by boss-scored render
side-by-side vs current procedural (adopt only if it out-scores).
Integration cost (decimation, material fit, merged-buffer placement)
counts against the asset, not just its looks.
