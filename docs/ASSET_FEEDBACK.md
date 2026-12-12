# Asset Feedback Loop (boss rule, 2026-12-11)

The critic (judge) never just scores. Every FAIL verdict MUST emit asset
work orders in this ledger. The asset-maker agent consumes OPEN items
smallest-action-first. Rebuild slot renders the affected views; critic
re-verdicts; boss closes items only on pass (or user override).

## Action types (cheapest first)

1. **RECOLOR** — same geometry, new/flattened material color. Roofs,
   siding, cars (when car phase opens), poles, signs. Edit material
   tuple or add overlay slab/panel; no new meshes.
2. **RESCALE / REPOSE** — same asset, different scale/rotation/count.
   Tree scale, building stretch, fence length. Placement params only.
3. **REDESIGN** — modify the maker function (porch added, roof pitch,
   window size) and regenerate all placements from it.
4. **NEW** — only when no existing asset can be recolored/rescaled/
   redesigned into the SV evidence. Check packs first
   (`assets/imported/`: Kenney, Quaternius) then procedural draft
   (`tools/asset_variants_draft.py`).

## Ledger item format

```
### AF-### <spot/view> — <one-line defect>
- Evidence: bl_<view>.png vs sv_<view>.png (critic round N, score X/10)
- Action: RECOLOR|RESCALE|REDESIGN|NEW <asset + target stage/function>
- SV fact: <what the imagery actually shows>
- Status: OPEN|CODED|RENDERED|PASS|FAIL|CLOSED-BY-USER
- After: <rebuild/render that adjudicates it>
```

## OPEN items seeded 2026-12-11 (critic round 15/16 + boss inspection)

### AF-001 NEcorr yaw90 — white house wrong colors/glazing
- Evidence: bl_necorr_yaw90 vs sv_necorr_yaw90 (round 15, 4/10)
- Action: RECOLOR+REDESIGN overlay on 649587209 in necorr props:
  roof slabs to SV green-grey, shrink blue window glazing (smaller
  dark window panels over facade), keep hedge (already aligned)
- SV fact: small dark windows, green/grey gable roof, hedge row
- Status: CODED, registered s16d (2026-12-11) — awaiting render slot after diag-fix

### AF-002 NEcorr yaw0 — NW ranch reads warehouse
- Evidence: bl_necorr_yaw0 (salmon wall, blue-grey ribbed roof)
- Action: REDESIGN existing overlay (diag-fix slot): raise brown
  roof slabs above atlas roof, deepen brickred, corner trees
- SV fact: low brick ranch, brown roof, tree-obscured
- Status: IN-PROGRESS (diag-fix agent owns Blender slot)

### AF-003 SWwest yaw270 — lake plane leaks between bank trees
- Evidence: bl_swwest_yaw270 centre-frame white strip
- Action: RESCALE/REPOSE denser brush screen (diag-fix slot) +
  tree prototypes interspersed; spheres = underbrush only
- SV fact: continuous kudzu/woods wall, no visible water
- Status: IN-PROGRESS (diag-fix agent)

### AF-004 TLmids yaw0/180 — grey terrain band + slab (unidentified)
- Evidence: bl_tlmids_yaw0 grey band; bl_tlmids_yaw180 black slab
- Action: REDESIGN at source stage after raycast ID (diag-fix slot);
  if stage1-wide, boss decision — do not destabilize passed TL/downtown
- SV fact: open pasture N, close woods S, no slab/pole/fence at pano
- Status: IN-PROGRESS (diag-fix agent, steered 2026-12-11)

### AF-006 Global — sphere/dome understory balls (r16: 7/8 frames)
- Action: REDESIGN vegetation stage: sphere prototype → Quaternius
  bush clusters sunk/clumped under canopy. Conversion slice running.
- Status: OPEN (critic r16, most valuable next fix)

### AF-007 NEcorr+TLmids — sparse lollipop canopy, sky gaps (r16, 3/10)
- Action: RESCALE/REPOSE denser taller overlapping rear rows,
  vary rotation/scale, hide trunks.
- Status: OPEN

### AF-008 NEcorr yaw90 — whitehouse still long box/black roof/big glazing
- Action: RECOLOR slabs lighter green-grey + facade overlay panel
  with small windows; REDESIGN proportions within OSM footprint.
- Status: OPEN (AF-001 reopened FAIL)

### AF-009 NEcorr yaw0 — ranch flat slab roofline unreadable
- Action: REDESIGN overlay pitched slabs (~18deg) above full-height
  brick walls; trees partly obscure but roofline reads.
- Status: OPEN (AF-002 reopened FAIL)

### AF-010 NEcorr yaw180/270 — Kenney mint roofs misplaced look
- Action: RECOLOR via loader material tint (warm muted multiplier);
  keep OSM parcels (they are real houses, set back in trees).
- Status: OPEN

### AF-011 SWwest yaw270 — lake leaks, willow absent (AF-003 persists)
- Action: RESCALE/REPOSE brush screen + willows moved into sightline
  foreground at bank (scale up, az250-262).
- Status: OPEN

### AF-012 TLmids yaw180/270 — TL concrete sidewalk/parapets (AF-004)
- Action: REDESIGN stage1 rural TL shoulder curb_concrete →
  asphalt_plain (remove turner exception); re-verify TL688/1205.
- Status: CODED (stage1 rural branch only; downtown/trunk untouched) —
  awaiting boss TL688 pano re-render to confirm no regression vs user pass

### AF-013 TLmids yaw0/NE90 — tiered-pine toy cones foreground
- Action: RESCALE/REPOSE pines to back rows only, scale ≥3; no
  foreground specimen pines.
- Status: OPEN

### AF-017 TLmids yaw0 — foreground tiered pine still centre-frame
- Action: raycast-ID placement in Blender slot, delete/replace broadleaf.
- Status: OPEN (r18)

### AF-018 NEcorr yaw0 — ranch slab floats, black atlas band (AF-009)
- Action: REPOSE slabs flush on wall top + brown frieze band box
  covering atlas band perimeter.
- Status: OPEN (r18)

### AF-019 NEcorr yaw0 — verge plates across asphalt, trench uncovered (AF-016)
- Action: raycast-ID trench faces from NE0 camera; lay plates exactly
  over trench, remove wrong centre strips.
- Status: OPEN (r18)

### AF-020 SWwest yaw270 — water leak left of screen az<240 (AF-011)
- Action: RESCALE screen extension az226-242 bushes+willow.
- Status: OPEN (r18)

### AF-021 NEcorr yaw90 — whitehouse long facade/blue side grid (AF-008/014)
- Action: REDESIGN side siding panels + front small windows;
  raycast-ID duplicate black-roof house far-left (recolor slabs),
  ridge blob tree.
- Status: OPEN (r18, AF-008/014 partial-pass noted)

### AF-022 NE270/TL180 — dome bush lines read as spaced domes
- Action: REPOSE sink bushes 0.8, spacing 4m scale 2.4-2.8 overlap.
- Status: OPEN (r18)

### AF-023 NE0 ranch black band between brick and slab (AF-018)
- Action: slabs offset 0.04 + overhang, frieze h0.95 flush.
- Status: OPEN (r19, code slice dispatched)

### AF-024 NE0 trench plates stepped/wrong, slit uncovered (AF-019)
- Action: raycast trench grid in integration slot; single flush
  ribbon over hits, no stepped boxes.
- Status: OPEN (r19)

### AF-025 NE90 dup house blue grid + whitehouse blank side (AF-021)
- Action: dup west siding panel + small windows; whitehouse south windows.
- Status: OPEN (r19, code slice dispatched)

### AF-026 TL0/NE tiered pines remain in rows (AF-013/017)
- Action: replace all pine_2/dark_cypress <250m of TL/NE panos with broadleaf.
- Status: OPEN (r19, code slice dispatched)

### AF-027 SW270 left leak az<228 + ground-line gaps (AF-020)
- Action: screen az218-242 extension + ground-line knit row.
- Status: OPEN (r19, code slice dispatched)

### AF-028 Jimmy/McLean concrete sidewalks + stray slab/dashes/pine
- Action: rural reclass (Jimmy slice running) + pull-off verify.
- Status: OPEN (r19)

### AF-029 Jimmy lakefront slabs/dam ribbon over water
- Action: path bridge-deck skip (Jimmy slice) + vegetation screen;
  re-judge after tunnel rebuild.
- Status: OPEN (r19)

### AF-010 Kenney bake — PASS r18 (closed). AF-012 parapets TL270 — PASS r18 (closed).

### AF-005 Global — tree/building monotony
- Evidence: critic rounds 15-16 "lollipop/sparse/samey"
- Action: NEW via packs (Quaternius nature templates + Kenney
  suburban archetypes, CC0) + procedural variants draft;
  rotate ≥6 tree silhouettes / ≥4 house archetypes in placements
- Status: CODED-PENDING downloads + integration slot after diag-fix

## Rules

- Critic prompt must end with: ledger items (AF-###, action type,
  smallest fix) for every view <7. No score without work orders.
- Asset-maker never invents beyond SV evidence; recolor requires an
  SV-observed color, rescale an SV proportion.
- Cars/traffic stay deferred (parked vehicles only where SV shows).
- User verdicts override critic scores and close items as
  CLOSED-BY-USER.
- SCOPE (user, 2026-12-11): Rogersville skate world ONLY. Do NOT
  touch/copy/integrate into Midnight Manor 2 until user says so.
