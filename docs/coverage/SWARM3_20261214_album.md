# SWARM3 2026-12-14 — Photo Album / Stamp Collection Viewer Design

> Cloud/light audit only: no browser, code, or Blender edits. Scope: the stamp
> collection the game already banks but never shows, and the `saveShot` PNG
> that exists beside it but is joined to nothing. Source: junction HEAD
> `80d325f`, `web/game.js`, `web/photo_spots.js`, `data/photo_spots.json`,
> `scripts/export_web_town.py`, `index.html`. Siblings:
> `SWARM3_20261214_archive.md` (retention/migration risks 1–2, slices 1,2,4,6,11
> — this doc is the viewer those slices need) and
> `SWARM3_20261214_photomode.md` (G4 discoverability, G5 unjoined `saveShot`,
> slices S3/M6 — this doc consumes, not repeats, them). Re-grep before fixing.

## Verdict: CONCERNS — the collection exists, the album does not

Stamps already work and bank forever: own-motion, play-mode, non-survival,
non-compare proximity within 25 m writes `rsw.photo.v1` on the spot
(`web/game.js:1308-1333`), the lifetime ★ latches at a full set (`:1316-1318`),
and per-run resets explicitly never touch it (`:1371`). What is missing is
every player-facing surface over that data: no screen lists the 10 spots,
their names, or which are stamped — the only lifetime readouts are a ✓ suffix
inside the Compare banner (`:2819-2820`), a ★ prefix on the Pause challenge
row (`:1342-1344`), and an n/10 fragment in the results trick log (`:77-78`).
Beside it, `saveShot` downloads a bare canvas PNG (`:5327-5339`) with no spot
identity, no stamp link, and no way back into the game — filing it *as* the
album would be a category error, and shipping any reference photo as a
thumbnail would break the hard privacy rule (below). Both gaps close with one
screen: a collection viewer whose thumbnails are generated from game state
(locator + live-render pose), whose identity migrates from ordinal `n` to
slug, and whose share/export carries only album fields the player chooses.

## Glossary (6)

- **Stamp** — one banked visit in `photoLife.visited` (`web/game.js:1314`);
  lifetime, written the frame it is earned (`:1320`). The album is the set of
  stamps over `PHOTO_SPOTS`, not a count.
- **Run set vs lifetime set** — `photoRunVisited` (per-run `Set`, feeds the
  500-pt `photoTour` challenge, `web/game.js:1265,1322`) vs `photoLife.visited`
  (persists in `rsw.photo.v1`, `:1285-1304`). A viewer must label which it shows.
- **Tour record** — the lifetime completion history beside the set:
  `tourRuns` (single-run full tours only, `:1324-1326`) and
  `cosmeticUnlocked` (the ★, latched once the lifetime set filled, `:1316-1318`).
- **Spot identity** — today the ordinal `n` 1–10 (`web/photo_spots.js:5-113`,
  generated from `data/photo_spots.json:7-16`); proposed: a permanent `slug`
  beside `n`, with `n` demoted to display order.
- **Locator thumbnail** — a tile image drawn from game state at runtime
  (normalised spot coordinates + yaw wedge over shipped spot data). No
  photograph, no shipped imagery, nothing fetched.
- **Shot** — a `saveShot` PNG (`web/game.js:5327-5339`): a keepsake render,
  **not** a stamp trigger (stamps are visit-only, `:1306-1312`) and not album
  evidence unless joined by filename/metadata (design §Viewer states).

## Current stamp-state audit (`web/game.js` @ `80d325f` unless noted)

| Surface | Behaviour | Lines |
|---|---|---|
| Lifetime store | `rsw.photo.v1 = {visited:number[], tourRuns, cosmeticUnlocked}`; the only versioned lifetime key, and the version lives only in its name | `:1285`, `:1302-1304` |
| Load | Dedupe + filter to *currently existing* `n` (`:1292-1294`); clamps `tourRuns`, coerces flag; reconstruction **drops unknown fields** (`:1295-1299`) — a future field dies on any downgrade→save round-trip. Corrupt/absent → empty, silently | `:1287-1301` |
| Stamp rule | `state.mode==='play' && !survival && !compare.active`, own-motion ≤25 m (`PHOTO_TOUR_RADIUS :1284`); one per frame (`:1333`) | `:1308-1314` |
| Bank | Push to lifetime set (if new) + `savePhotoTour()` immediately — crash-safe. Private-mode/quota failure is a silent catch (`:1303`); the toast still claims the stamp | `:1314-1320` |
| Lifetime ★ | `cosmeticUnlocked` latches when `visited.length >= PHOTO_SPOTS.length` (derived — good); trusted forever after, even if `visited` later shrinks (:1298). A cross-run completer gets ★ with `tourRuns: 0` | `:1316-1318`, `:1324-1326` |
| Per-run layer | `photoRunVisited` reset in `resetChallenges` (`:1371`); feeds `chalSet('photoTour', …)` whose label/target hardcode "all 10 spots"/10 (`:1265`) | `:1322`, `:1368-1374` |
| Feedback | Toast `Photo spot n ✓ (runSet/10) — press C to compare` (keyboard vocabulary on touch); award toast wins on completion, ★ toast on cross-run completion | `:1328-1332` |
| En-route cue | Nearest unvisited-this-run spot drives `#spot-hint` arrow + distance + `runSet/10`; hidden in photo mode | `:5510-5516`; `index.html:26-29` |
| Compare banner | `Photo spot n · name · yaw — face · ✓ stamped / not stamped — ride here to stamp`; survival reads "inspection only". Compare itself never stamps (teleport + paused) | `:2817-2823` |
| Pause/results | Pause row `★ ✓ n/10 · best …` (`:1342-1344`); results trick-log `Photo Tour n/10` only when unfinished (`:77-78`) | `:1342-1344`, `:77-78` |
| Probe (not UI) | `__rsw.photoTour()` returns `{run, life}` deep copy — the ready-made read model for a viewer and its tests | `:5359` |
| `saveShot` | Photo-mode-only 44 px button (`:4210-4216`, shown only under `body.photo-mode` `:4193-4194`); renders, `toDataURL('image/png')`, downloads `rogersville-<timeOfDay>.png` — **no spot, slug, timestamp, or stamp state**; no try/catch; feedback is the button text for 1.5 s | `:5327-5339`; learning lane: photomode G5 |
| Spot data | 10 stations `{n,name,x,y,lat,lon,yaw,face,shoot}`; exported verbatim, no slug (`scripts/export_web_town.py:177-186`); `data/photo_spots.json:2` schema 1 | `web/photo_spots.js:3-115` |

Totals hardcode `10` at `:1265` (challenge label/target) and `:1332` (toast);
only the ★ latch (`:1316`) and loop bounds (`:5510`) derive from
`PHOTO_SPOTS.length` — the first divergence any new viewer must not copy.

**Privacy constraints already in force (the viewer inherits them):** no
Google Maps/Street View/Earth imagery or derived textures may be shipped
(`web/credits.js:108-113`; AGENTS.md hard rules — Street View is local
reference only, never displayed). Compare already honours this: local list,
nothing fetched (`web/game.js:2744-2747`). Spot `lat/lon` are already shipped
as public-road coordinates (`web/photo_spots.js:9-10` etc.), so they are not
new exposure — but the viewer adds nothing beyond them: no player GPS, no
device photos, no EXIF, no network upload anywhere in this design.

## Viewer design spec

**One new overlay, reusing the shipped pattern — nothing else moves.**
`#album` as a `.overlay`/`.panel` (`index.html:73-100`: max-width 460 px,
46 px buttons, scrollable, safe-area padded), built from JS like the
challenges menu (`web/game.js:1378-1399`) so `index.html` keeps only the
entry buttons. Entry points: a third button in the existing title row
(`index.html:158-161`, beside Photo spots/Credits → row becomes Album /
Photo spots / Credits) and in the Pause Extras row (`index.html:197-200`),
plus a results-screen line under the trick log when `photoRunVisited` moved.
Opening pauses nothing new: it is reachable only where a panel already is
(title/pause/over), which also keeps it stamp-safe — no teleport, no play
frames, so the anti-cheese rule (`:1309`) is untouched by construction.

### Layout at 390×844 (panel width 358 px after overlay padding)

- **Header (sticky inside the scrolling panel):** `Photo album` ·
  lifetime count big: `7 / 10 stamped` where the denominator is
  `PHOTO_SPOTS.length`, never a literal. Under it, a 10-segment pips bar
  (filled = stamped) and the tour-record line, always both layers labelled:
  `This run 2/10 · Lifetime ★ · Full tours in one run: 1`. The ★ renders only
  from `cosmeticUnlocked`; `tourRuns` may legitimately read 0 under a ★
  (cross-run completion, `:1324-1326`) — show both numbers, invent neither.
  A one-line explainer in plain words: "Ride within the ring at a spot to
  stamp it. Compare visits don't stamp; a saved photo doesn't stamp either."
  (kills the predictable "I photographed it, why no stamp?" — photomode G5).
- **Grid:** 2 columns × 5 rows, vertical scroll. Card = locator thumbnail
  (aspect 16:10, see below) + spot name (≤2 lines, full `spot.name`) +
  state line. Minimum card tap target 44 px; whole card is the button.
- **Detail (tap card → replaces grid in-panel, Back returns):** large
  thumbnail, `n` + name, `face` and `shoot` briefs (data already shipped,
  `web/photo_spots.js:12-13` pattern), lifetime state + date when known,
  this-run state, and two actions: **Ride here** (close album → existing
  Compare flow at that station; stamp still requires riding there in play)
  and **Take this shot** (M slice: enter Compare at the station, then photo
  mode, so `saveShot` joins to this spot — §Shot join below).
- **Footer actions:** `Share album` and `Export album (.json)`
  (§Share/export), plus the retention line from archive slice S5:
  "Stamps never expire and are never auto-deleted — export to keep them
  forever." Close button ≥46 px, labelled Close (voice-accessible, no
  "press Esc" vocabulary).

### Thumbnails from game state (no shipped imagery — two tiers, S then M)

- **S — locator tile (ship first, zero cost, works offline/file://):**
  a small canvas/SVG per card, drawn at runtime from `PHOTO_SPOTS` only:
  normalised x/y over the 10-spot bounding box, all 10 dots faint, this spot
  highlighted as a ring, a yaw wedge rotated to `spot.yaw`, stamped = accent
  colour + ✓ badge, unstamped = muted + `?`. It looks like a stamp-book map,
  claims to be nothing else, and updates for free after any town rebuild
  because it reads the same exported data the game plays from. Redrawing 10
  tiny canvases on open is negligible; no images enter the repo.
- **M — live-render detail thumb (detail view only, never the grid):**
  on opening a detail, park the camera at the station pose exactly as
  Compare does (`player.x/y = spot.x/y`, heading from `spot.yaw`, FOV 75 —
  `web/game.js:2808-2813`), render one frame downscaled to the detail
  canvas, then restore the saved pose via the existing
  save-on-entry/restore pattern (`:2785-2790`, `:2753-2775`). One render per
  detail open, in-memory only (no `localStorage`, no quota, no staleness
  after a rebuild), and only from title/pause/over — never during play, so
  it can neither stamp nor disturb a run. If the render throws, the locator
  tile remains; the detail must never depend on it.

### States (each must be screenshot-able at 390×844)

| State | Trigger | Viewer shows |
|---|---|---|
| Empty | `visited: []`, first launch or cleared store | `0 / 10`, all locator tiles muted/`?`, header explainer + "nearest spot" hint line; footer Share disabled-with-reason ("No stamps yet"), Export still available (empty album is a valid archive) |
| Partial | `0 < visited < total` | Pips + per-card ✓/—; unstamped cards show `face` as the ride-here hint ("west into the bend — ride there to stamp") |
| Complete | lifetime set full | `10 / 10`, ★ in header, stamp badges; unstamped-this-run state can still differ per card (below) |
| Run vs lifetime | card stamped in a previous run only | State line reads `Stamped (lifetime) · not this run`; stamped this run reads `Stamped · this run ✓`. Header carries both counts so the two sets can never be conflated (today only the run count appears in toasts, `:1332`) |
| Vintage/retired | slug in store, absent from `PHOTO_SPOTS` (post-migration, §Migration) | Greyed card in a trailing "Retired spots" section: original number + slug, "stamped in an earlier tour — retired", never reassigned to a new spot |
| No-persist | storage write failed (private mode/quota; today silent, `:1303`) | Session-only banner: "This browser won't keep stamps this session — export to keep them." Viewer reflects in-memory `photoLife`; opening it must not itself write |
| Corrupt/legacy | unparseable or pre-slug `rsw.photo.v1` | Viewer shows whatever the loader admits (`:1287-1301` semantics); unknown ordinals surface as vintage (below), never silently dropped from display |
| Share/export result | action taken | Transient footer line `Copied ✓` / `Downloaded rogersville-album.json` / `Share isn't available here — downloaded instead`; failure never leaves the button silently dead |

### Shot join (closing photomode G5, album-side only)

`saveShot` stays a clean-capture PNG; the join is metadata, not pixels:
(1) filename carries identity when a station context exists —
`rogersville-spot<N>-<slug>-<timeOfDay>-<timestamp>.png` in Compare, today's
name otherwise; (2) the detail view's **Take this shot** enters Compare at
that station (pose saved/restored by existing code), so the shot the player
takes there is spot-tagged by construction; (3) a stamped card may show
"Shot this spot ✓" for the in-memory session only if the player just saved
there (track `{slug, tod, ts}` in a variable — never persisted, never
uploaded; the downloaded file on the player's device *is* the keepsake).
Stamps remain visit-only; the album says so wherever a shot action appears.

### Share / export (privacy rules for both paths)

- **Share (text, default):** `Rogersville Skate World — Photo Tourist ★ 7/10
  spots stamped: <stamped spot names>` via `navigator.share` when present,
  else clipboard copy, else download. Names only — no coordinates, no dates,
  no best score, no challenge history (those belong to the archive envelope,
  archive slices 1/11, and are a separate explicit action).
- **Export (.json):** `rogersville-album.json` =
  `{app:"rsw", kind:"album", version:2, exportedAt: <day granularity>,
  total, stamped:[{slug, n, name, at?}], tourRuns, cosmeticUnlocked}` —
  day-granularity date only when the migration's per-stamp dates exist (§ below),
  and `at` omitted entirely on pre-migration archives rather than invented.
  No lat/lon (already-public data, still not the player's to broadcast from
  this screen), no storage keys, no device/browser metadata.
- **Share card PNG (L only):** a canvas-composed card (locator tiles + names
  + counts, drawn from state) — never a Street View/reference image, never a
  raw `saveShot` muster-roll. If it cannot be composed, text share stands alone.
- Nothing auto-uploads, nothing is fetched; a blocked download/share surfaces
  the failure toast (state table) instead of today's silent button relabel.

## Migration notes (ordinal → slug, additive and reversible)

1. **Add `slug` to the source data.** In `data/photo_spots.json` stations add
   a permanent slug per spot (proposed: `turner-lindsey-south-end`,
   `turner-lindsey-1205-frontage`, `turner-lindsey-1295-coleman-drive`,
   `turner-lindsey-s1-west-yard`, `turner-lindsey-mid-south-bend`,
   `turner-lindsey-east-cluster`, `turner-lindsey-north-settlement`,
   `us72-strip-16060`, `us72-fuel-forecourt`,
   `downtown-wheeler-town-hall`); the exporter passes stations verbatim
   (`scripts/export_web_town.py:182`), so `slug` reaches `web/photo_spots.js`
   with zero exporter change. `n` stays as display order only.
2. **Write v2 beside v1, read v2 first.** New shape under `rsw.photo.v1`
   (key unchanged — it is the only versioned lifetime key and renaming it
   strands existing players): `{v:2, visited:[slug…], stamps:{slug:ISO},
   vintage:[{slug,n,at?}…], tourRuns, cosmeticUnlocked}`. On load, map any
   legacy numeric `visited` through the current `n→slug` table **once**,
   persist v2, and leave numeric entries that match no current spot in
   `vintage` — fixing today's filter (`:1293`) which deletes them from
   display and, on the next save (`:1303`), from existence. Preserve unknown
   top-level fields explicitly (the `:1295-1299` reconstruction must stop
   dropping them) so a downgrade→upgrade cycle is lossless.
3. **Stamp writes switch to slug** the same release (`:1314` pushes
   `s.slug`); `photoRunVisited` may stay ordinal internally but the viewer
   and `chalSet` read through the slug set — one conversion at the boundary,
   not two stores. Derive every total/label from `PHOTO_SPOTS.length`
   (`:1265` label/target and `:1332` toast lose their literal `10`).
4. **★ semantics:** `cosmeticUnlocked` stays a one-way latch (`:1316-1318`);
   the viewer labels it "completed an album" and, post-migration, records the
   era (`completedAt` day) so an 11th spot starts a visible new vintage
   instead of silently un-completing anyone (archive risk 2d).
5. **Rollback:** old builds read only numeric `visited` — a v2-only archive
   would load empty there. Mitigation is dual-write for one release
   (v2 shape + legacy numeric `visited` mirroring current spots) or accept
   forward-only with the export as the bridge; pick dual-write, drop it once
   v2 has shipped a full cycle. Rollback never touches the v1 backup written
   before first migration.

## Slices

### S — read-only viewer + slug groundwork (shippable alone, no store break)

1. **Album overlay (grid + detail, locator tiles).** Entry buttons title +
   pause; header with lifetime/run counts, pips, tour record; per-card
   stamped/run state; detail with `face`/`shoot` and **Ride here** via the
   existing Compare entry. Reads `photoLife`/`photoRunVisited` through the
   `__rsw.photoTour()` shape (`:5359`); writes nothing.
2. **Slug in data + exporter passthrough.** `slug` per station in
   `data/photo_spots.json`, regenerated `web/photo_spots.js`; viewer keys
   cards by `slug ?? n` so it renders correctly before and after.
3. **Named totals.** Challenge label/toast/viewer totals derive from
   `PHOTO_SPOTS.length`; spot name (not number) in the stamp toast.
4. **Export album JSON + text share** (§Share/export) with every fallback
   state; no-persist banner when the boot write-probe fails (shares the
   saves-lane probe — implement once).

### M — identity migration + live thumbnails + shot join

5. **Photo v2 migration** (§Migration 2–5): slug-keyed `visited`/`stamps`
   dates, vintage list, unknown-field preservation, dual-write one release;
   viewer gains the Retired section and per-stamp dates.
6. **Live-render detail thumbnail** (§Thumbnails M) with pose save/restore
   and locator fallback; grid stays locator-only (one render per detail open).
7. **Shot join:** spot-tagged `saveShot` filenames in Compare, **Take this
   shot** from detail, in-memory "shot this spot" session marker; failure
   toasts on download errors (photomode S4 lands the try/catch once).

### L — only if players ask

8. **Share-card PNG** composed from state (§Share card) and/or **import**
   of an album export envelope with merge-never-shrink (union stamps, max
   `tourRuns`, pre-import quarantine — archive slice 9's pattern, album-only
   envelope). No backend, no account, no photo persistence in storage:
   a saved-shot gallery in `localStorage` is explicitly out of scope
   (quota + staleness + it duplicates the device Photos app).

## Proof bar

No slice is done on code inspection alone; all browser evidence at 390×844,
touch-only, zero console errors (HUD error line, `index.html:232-246`):

1. **Seeded-store states.** Fake storage per state-table row — empty,
   partial (e.g. `visited:[1,3,10], tourRuns:2, cosmeticUnlocked:false`),
   complete+★ with `tourRuns:0`, corrupt JSON, unknown ordinal `99`,
   pre-migration numeric v1. Viewer screenshots assert counts, pips, ★,
   run-vs-lifetime lines, and (post-M5) the vintage card for `99` — displayed
   album, not just the stored array. Load→save→reload ×2 idempotent.
2. **Earn → view → reload (touch only).** Free skate: ride to ≤25 m of a
   spot (stamp toast names the spot), open Album from Pause — lifetime 1/10,
   card ✓ `this run`; reload page — still stamped. Compare-teleport there —
   no stamp (anti-cheese intact). 26 m pass — no stamp, card hint shows `face`.
3. **Layout.** 390×844 screenshots: header counts not clipped, grid scrolls
   inside the panel with Close reachable, detail actions ≥44 px, no
   hover-only affordance, VoiceOver/TalkBack announces card state + Share/
   Export results; safe-area respected top/bottom.
4. **Migration round-trips.** v1 numeric → v2 slug (stamps follow identity
   when two fixtures swap `n`; deleted spot → vintage, never transferred);
   v2 → downgrade build reads via dual-write → re-upgrade lossless (unknown
   fields survive). Export from seeded v2 → wipe → import (L8) deep-equal.
5. **Shot join (M7).** Take this shot from detail → Compare station posed →
   photo mode → Save: filename carries spot/slug/tod/timestamp, PNG opens,
   session marker shows on the card; forced download failure toasts instead
   of relabelling silently. Stamp counter unchanged by the shot itself.
6. **Share/export privacy.** Share text contains names+counts only (assert
   no `lat`, no ISO timestamp, no `rsw.` key strings in the payload);
   `navigator.share`-absent fallback (copy → download) exercised; exported
   JSON opens and re-imports (L) without shrinking a fuller live archive.
7. **Device lane (boss):** real Safari on the phone build — earn a stamp,
   open Album, export, confirm the file downloads and the album survives
   reload. Desktop/headless evidence does not substitute.

Skipped / risk: no browser run (CLOUD/LIGHT) — every runtime claim above is
code-traced at `80d325f`; line numbers in `web/game.js` drift fast, re-grep
the cited symbols before implementing. Slug list is proposed, not ratified —
once shipped it is permanent, so the boss ratifies names before S2.
