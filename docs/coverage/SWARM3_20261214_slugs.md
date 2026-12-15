# SWARM3 2026-12-14 — Station Slug List: Ratification Proposal

> CLOUD/LIGHT, proposal only: no slug added, no code/data edits. Source: junction
> HEAD `93fc92e` (verified `git rev-parse --short` this session; `data/photo_spots.json`,
> `web/photo_spots.js`, `web/game.js` clean). Consumes slugfix lane
> (`SWARM3_20261214_slugfix.md:94-100,295-298` proposed list, unratified) and the
> stations audit (`SWARM3_20261214_stations.md` re-aim slices S/M, which will move
> yaws/`face`/`shoot` at #3, #6, #7, #8, #9, #10). This doc turns that proposal
> into a sign-off decision: once S1 ships, a slug is permanent player identity
> in `rsw.photo.v1` stamps forever (slugfix risk 4).

## Verdict: RATIFY AS-IS — the slugfix list, verbatim, no amendments recommended

The proposed 10 slugs (`slugfix.md:96-100`, identical in `album.md:195-200`)
survive every test this lane ran: all match `^[a-z0-9]+(-[a-z0-9]+)*$` (hence
also the brief's `^[a-z0-9-]+$`), are unique, max length 33 ≤ 64, contain no
ordinal, and — the decisive property — are all derived from the station's
**name/place/address**, never from `yaw`/`face`/`shoot`. That is exactly the
split the stations audit's re-aim slices cut along: S/M edits yaw/`face`/`shoot`
(#3 yaw→197°, #8 yaw→30° or shoot rewrite, #10 yaw→120° at Town Hall, #9
relocate ≤20 m from centreline, #6/#7 verify-then-aim) and touches no `name`.
Every proposed slug reads true before *and* after those re-aims. Two tokens
deserve the boss's explicit eye before signing, not because they fail, but
because amending them is free now and impossible later: `s1` (#4, only opaque
token) and the closed form `us72` (#8/#9, vs `us-72`). Both are kept below with
rejected alternatives; if the boss dislikes either, strike it in the checklist
— that is the last cheap moment.

Verified this session (read-only python over the list in §3): per-slug
lengths 24/28/33/27/29/27/31/16/19/26, 10/10 unique, 10/10 pass both regexes.

## Glossary (6)

| Term | Meaning here |
|---|---|
| Slug | Permanent kebab station identity added per record in `data/photo_spots.json`, exported verbatim to `web/photo_spots.js` (`export_web_town.py:182`, slugfix §2); the key player stamps are stored under after migration |
| Ordinal `n` | Record's 1–10 display order. Display only after ratification; never again an identity key (today's bug surface: stamp store, banner, hint, probe, landmark) |
| Derivation rule | Slug = kebab of the record's `name` (place/address tokens), trimmed. Never `face`/`shoot`/compass/coordinate tokens — those are what re-aim edits |
| Re-aim | Stations-audit S/M class of change: yaw/`face`/`shoot`/small move with station identity unchanged. A ratified slug must survive it unchanged |
| Vintage | Stamp whose slug no longer exists: preserved, shown retired, never deleted/transferred (slugfix loader). The permanent cost of a post-ship rename or typo |
| Frozen list | The ratified 10 slugs pinned in a Python test (slugfix §Tests): changing one thereafter requires a deliberate, reviewed test edit — the only mechanical guard against silent rename |

## Station inventory (from records, `data/photo_spots.json:7-16` = `web/photo_spots.js:4-114`)

| # | `name` (verbatim) | yaw / `face` | `shoot` gist |
|---|---|---|---|
| 1 | Turner Lindsey south end (Turner Lane) | 0° north up Turner Lindsey | church, first houses, road width/shoulder, Turner Lane junction |
| 2 | Turner Lindsey 1205 frontage | 214° south-west at the 1205 house and garage | driveway, porch, garage doors, mailbox, bins, poles |
| 3 | Turner Lindsey 1295 at Coleman Drive | 216° south-west at the 1295 houses and shared drive | white/grey houses, shared concrete drive, big oak |
| 4 | Turner Lindsey S1 west yard | 200° south-south-west at S1 | shed, fence, garden plot, tractor, field edge |
| 5 | Turner Lindsey mid-south bend | 278° west into the bend | ditch lines, poles/wires, canopy over road |
| 6 | Turner Lindsey east cluster | 90° east at the four wooded lots | U-drive, the 323 house, woods wall |
| 7 | Turner Lindsey north settlement | 180° south toward town | north terminus, County 92 junction, last houses |
| 8 | US-72 strip, 16060 AL-2 | 108° east along the strip | north strip fronts, signage, lots, poles, treelines |
| 9 | US-72 strip, fuel station forecourt | 180° south into the forecourt | canopy, pumps, fascia colours, price pylon |
| 10 | Downtown Wheeler Street at Town Hall | 270° west along Wheeler | Town Hall entrance, storefront strip, lamps, flags, sidewalks |

## Proposed slug table (ratify verbatim) + rationale + rejected alternatives

Global rejects, all stations: `spot-<n>`/`photo-<n>` ordinals (break on any
renumber — the defect this lane exists to kill); coordinate slugs
(`x1109-y899`, break on the #9-class relocate); `face`-derived slugs
(`southwest-at-1205-house`, break on the #3-class yaw fix); `tl-…` road
abbreviations (unpronounceable, and the data/UI name is spelled out:
`Turner Lindsey Road`, `game.js:2081`). Address digits (`1205`, `1295`,
`16060`) are **not** ordinals: they are locator tokens in the record `name`,
stable under re-aim, and are the only thing distinguishing the #2/#3 pair
(143 m apart on one stretch) — keep them.

| # | Proposed slug | Rationale (derivation + re-aim survival) | Rejected alternatives |
|---|---|---|---|
| 1 | `turner-lindsey-south-end` | Kebab of `name` minus parenthetical. "South end" is the road-position fact (Turner Lane junction), true whatever yaw/facing a re-aim picks; road prefix matches the spells-out UI token | `turner-lane-junction` — from `shoot`, a subject not the place; `tl-south-end` — abbrev, unpronounceable |
| 2 | `turner-lindsey-1205-frontage` | Address + `frontage` = the record's own word for *where the station stands* (on the road, facing the lot). Survives yaw 214°→any house-centred fix | `turner-lindsey-1205-house` — names the building, not the station position; `1205-frontage` alone — collides if any other road grows a 1205 |
| 3 | `turner-lindsey-1295-coleman-drive` | Address + cross-street are both `name` tokens and both junction facts. Survives the planned yaw 216°→197° house-centring re-aim (`stations.md` S3) word for word | `turner-lindsey-coleman-drive` — drops 1295, ambiguous along Coleman; `turner-lindsey-1295-oak` — `shoot` vegetation, labile and unaudited |
| 4 | `turner-lindsey-s1-west-yard` | Full kebab of `name`. `s1` is the litter's weakest token (appears only in this record's `name`/`face`; said "ess-one", pronounceable) but it is the **only** token separating #4 from the #2/#3 frontages on the same 143 m stretch, and `west-yard` is positional, not content | `turner-lindsey-west-yard` — deletes the only distinguisher, confusable with #2/#3 in every log; `turner-lindsey-s1-garden` — `shoot` dressing (shed/tractor/plot) is exactly what rebuilds restyle |
| 5 | `turner-lindsey-mid-south-bend` | `mid-south` = position along the template road, `bend` = the geographic feature the station exists to frame. Both survive any west-facing re-aim; no building subject is claimed (none within 181 m) | `turner-lindsey-the-bend` — article + generic noun, a 3.9 km road has many bends; `turner-lindsey-ditch-line` — `shoot` dressing, labile |
| 6 | `turner-lindsey-east-cluster` | Verbatim `name`. Deliberately claims nothing more specific: the stations audit marks #6's named subjects **UNVERIFIED** (nearest building 48 m *behind* the yaw). A vague-but-true slug beats a precise slug anchored to an unverified subject — and survives the verify-then-aim slice either way | `turner-lindsey-323-house` — `shoot`-only token for a house the audit could not corroborate in frame; `turner-lindsey-east-woods` — vegetation wall, restylable every rebuild |
| 7 | `turner-lindsey-north-settlement` | Verbatim `name`; "settlement" (the house group at the north end) stays true under *both* pending readings — houses-behind-camera north or road-south vista — which is precisely the undecided #7 re-aim question | `turner-lindsey-north-terminus` — strongest rival, but a `shoot` token, and "terminus" goes false if the road is ever extended past County 92 while "settlement" stays true; `turner-lindsey-county-92-junction` — over-long, and #1 is also a junction |
| 8 | `us72-strip-16060` | `name` tokens `strip`+`16060`; the address anchors it. Survives *both* planned #8 fixes (yaw→30° north-east fronts, or keep yaw and rewrite `shoot` to south fronts) because it claims a frontage, not a facing. Closed `us72` matches the HUD landmark label family (`US-72 strip`, `game.js:2087`) as one searchable token | `us-72-strip-16060-al-2` — fullest kebab of `name`, but `al-2` adds a second unexplained highway numeral (ordinal bait in logs) for zero extra distinction; `us72-strip` — drops the anchor and collides conceptually with the unrelated AI site id `us72-strip-placeholder` (see Risks) |
| 9 | `us72-fuel-forecourt` | `fuel-forecourt` is the place; survives the planned #9 relocate into the forecourt drive aisle (still the forecourt, ≤20 m from centreline). Omits the word `station` on purpose — "station" already means photo station in every log/UI string | `us72-fuel-station` — `grep station` becomes useless across photo-station/AI-site/fuel records; `us72-strip-fuel` — `strip` prefix shared with #8 muddies the #8/#9 distinction the suffix exists to make |
| 10 | `downtown-wheeler-town-hall` | District + street + landmark, all `name` tokens. The planned re-aim (yaw 270°→~120° onto the Town Hall entrance, currently 150° behind camera) makes this slug *more* true, and it never depended on facing | `wheeler-street-town-hall` — drops the `downtown` district token the game itself uses (`findDowntown`, `game.js:2833`); `downtown-wheeler-street` — drops the Town Hall anchor, the one subject certain to survive re-aim |

## Consumers found (all must flip in slugfix S3; slug alone fixes none of them)

| Consumer | Today (@93fc92e) | Ratified replacement |
|---|---|---|
| Compare banner `game.js:2821` | `photoLife.visited.includes(spot.n)` → `✓ stamped` | `lifeHas(spot)` via derived `spotBySlug` map (slugfix §4). Display text `Photo spot <n>` at `:2818` stays `n` — ordinal as display is fine, as identity is not |
| **Landmark `game.js:2086`** | `PHOTO_SPOTS.find(s => s.n === 8)` → pushes `US-72 strip` label at the strip's x/y | `PHOTO_SPOTS.find(s => s.slug === 'us72-strip-16060')`, or the derived-map form `spotBySlug.get('us72-strip-16060')` (slugfix `:229`). The existing `if (strip)` guard (`:2087`) already degrades safely against slug-less stale JS — missing label, no crash — which is why this consumer may flip in S3 with the rest, not earlier |
| Hint arrow `game.js:5514` | `photoRunVisited.has(s.n)` skip; label `Photo spot n · run/10` (`:5518`, literal `10` also to derive) | `photoRunVisited.has(s.slug)`; display may keep `near.n`, totals derive from `PHOTO_SPOTS.length` |
| Probe `game.js:5361` | `__rsw.photoTour()` returns `{run:[…n], life:{…}}` | No probe *code* change needed if the run-set holds slugs after S3 — output shape changes `[1]`→`[slug…]` automatically. Every QA script asserting `run:[1]` must be updated in the same commit or it false-fails (slugfix risk 6) |
| Stamp store (context) `game.js:1294,1312-1315,1317` | lifetime `visited` = integers, unknown `n` silently dropped+persisted away | Dual-read/dual-write transition per slugfix §4 (numeric mirror one release, `.bak-pre-v2` backup). `n`-freeze (below) is what makes today's integers mappable at all |

## Risks

1. **Permanence is the whole risk.** Once S1's JS ships and players carry v2
   stamps, a rename/typo doesn't error — it orphans stamps to vintage,
   silently, forever (slugfix risk 4). Mitigations are procedural, not code:
   this ratification, a char-by-char read-back of the S1 regen diff, and the
   frozen-list pytest. There is no undo lane after ship.
2. **`us72-strip-16060` vs `us72-strip-placeholder`.** The latter is an
   unrelated AI-site/building id (SWARM level lanes), not a station slug —
   no collision (suffixes differ, namespaces differ), but `grep us72-strip`
   already returns two domains. Never abbreviate the station slug to
   `us72-strip`; support tickets must quote the full slug.
3. **`s1` opacity (#4).** The only token a player could not guess, and the
   only one with no existence outside this record. Kept because deleting it
   merges #4 into #2/#3 in logs. If the boss finds it unacceptable, the
   amendment is `turner-lindsey-west-yard` — viable **only** if struck pre-S1.
4. **Lexicographic ≠ station order.** Sorting stamps by slug scrambles tour
   order (`…-1205…` < `…-1295…` < `…-east…`). Any album/results display sorts
   by `n` (display ordinal) and shows slugs only as keys/envelope fields.
5. **Ship-order inversion.** If S3's slug-keyed loader ever shipped ahead of
   slugs in JS, every v1 stamp maps to nothing (slugfix risk 1). The
   ratified list does not change this — S1 (data+regen) → S2 (guards) → S3
   (store) order stays mandatory, and `n` stays frozen 1–10 until S3 lands,
   because the n→slug map is only truthful while `n` means what it means today.
6. **Slug ≠ display name drift.** Banner/hint keep showing `n` + `name`;
   if a station is ever renamed for display, its slug intentionally does
   **not** follow. Support/QA must answer "which slug is spot 4?" from this
   table — until the frozen-list test is the machine-readable copy.

## Ratification checklist (boss sign-off — S1 must not start until 1–3 are ticked)

- [ ] **1. List approved verbatim** (10 slugs, §3), **or** named amendments
      struck here before S1: #4 `s1` token ☐ keep ☐ amend to ______________ ·
      #8/#9 `us72` closed form ☐ keep ☐ amend to ______________
- [ ] **2. Derivation rule accepted:** slug follows record `name`/place/address;
      future re-aims (yaw/`face`/`shoot`/small moves) and even future display
      renames never rename the slug — a renamed station retires its slug to
      vintage and takes a new one, by boss decision only
- [ ] **3. `n` frozen at current 1–10** from S1 until slugfix S3 ships
      (renumber/delete/insert in that window silently re-points every stamp)
- [ ] **4. S1 commit proof:** regen diff = exactly +10 `slug` lines in
      `web/photo_spots.js`, each read back char-by-char against §3
      (lengths 24/28/33/27/29/27/31/16/19/26 as a checksum)
- [ ] **5. Guards land with the slugs** (slugfix S2, same commit): exporter
      rejects non-`^[a-z0-9]+(-[a-z0-9]+)*$`, >64 chars, duplicates; Python
      test pins the frozen set == this table (a rename must edit the test)
- [ ] **6. S3 consumer flips in one commit:** banner `:2821`, landmark
      `:2086` → `spotBySlug.get('us72-strip-16060')`, hint `:5514`, probe
      expectations `:5361`; then `grep "s\.n ==="` returns only the
      transition loader, and the literal `10`s derive from `PHOTO_SPOTS.length`
- [ ] **7. Permanence rule minuted:** no post-ship slug rename, ever — fixes
      are retire-to-vintage + new slug, with the dual-read loader carrying
      old stamps. A typo found after ship is corrected by retirement, not edit

Signed: ______________________  Date: ____________

*Skipped (per brief CLOUD/LIGHT): no browser, exporter, or code run — slug
validity was checked by read-only regex/length/uniqueness script over the
proposed list against `data/photo_spots.json` names. Risk the user must know:
`game.js` line numbers drift fast — re-grep `s.n === 8`, `photoLife.visited`,
`photoRunVisited`, `__rsw.photoTour` immediately before implementing S3.*
