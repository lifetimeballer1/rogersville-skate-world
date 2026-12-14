# CRITIC CHECKPOINT 2026-12-14 11:25 CT (boss critique, cap rule)

Method: 3 lanes running (MODELS slice 12/13, traffic avoidance, Pages
staging fix) → boss critiqued directly incl. diff + render review.
HEAD `0b21db2` == origin at start. Rebuild publish still HELD (now on
Tier2 builder pull + MODELS landing, then rebuild #2).

## Lane verdicts

### MODELS slice 12/13 — Tier2 pull code PASS, fronts re-scored 7
Boss viewed s7r1 proves (slice-13 round): 183 mass+overlay together at
the line (LAKESIDE NAILS band, no slot/ghost mass), 189 pulled front
grounded (PINEWOOD). Diff confirms the mirror: same `_sidewalk_pull`
helper in build_stage_tier2_instances + ranch-cap exemption for pulled
ids so Tier2 faces coincide with overlay faces (no double-shift).
Frontage holds **7**. Crepe diff targets the real root cause: clusters
were placed by height-fraction inside the lobe (buried); now spherical
elevation placement on the surface incl. road-facing flank. Church
windows taller + centre bay aligned. Boss re-scores crepe/church at
slice landing renders. Trend: roof 8 · oak 8 · church 7 · drive 7 ·
frontage 7 · kit houses 7 · crepe 6 (pending spherical-distribution prove).

### Traffic avoidance — code PASS, screenshot questioned
Braking-profile diff reviewed last checkpoint (sound). Lane's scenario
(a) screenshot (a_sedan_stopped.png) shows the traffic SUV stopped with
a visually near-zero gap behind the player sedan — tighter than the
1.2 m spec reads. Perspective may compress it; the lane's measured
min-gap encounter log is the adjudicator and is still owed (scenarios
b–d running). No commit until gap numbers land: if min gap <1.0 m on
vehicles, profile/gap constants get one correction round.

### Pages staging fix — PASS (pending lane report)
Diff reviewed: `data/game/base_sites.json + base_pieces.json` staged to
`_site/data/game/`, runbook synced incl. live-check curls. Matches the
module's module-relative fetch from /web/base_test.html. Takes effect
next deploy (any push).

## Buildings trend (boss, unchanged this round)
Roof 8 · Kit oak 8 · Church 7 · Drive 7 · Frontage 7 · Kit houses 7 ·
Crepe 6. Slice 12/13 targets: crepe front-face proof, church windows.

## Queue state
Landed since 10:54: collision tools (`9eaac89`), survival design +
staging fix in flight, kit integration (`c96cbdf`), Golden (`9e58288`).
Publish path: MODELS s13 lands → boss rebuild #2 (build → bake → chunk
→ prune → merge-or-unmerged decision stands: unmerged 29.6MB-class
unless hybrid evidence changes) → extract (union hulls) → verify
all-PASS → commit artifacts → live verify. Then set-dressing blender
pass. Interiors + animation polish PARKED. Storyboard updated.
