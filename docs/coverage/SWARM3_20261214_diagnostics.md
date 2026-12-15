# SWARM3 2026-12-14 — Diagnostics export / feedback loop (proposal only)

Scope: design only, cloud/light. No browser run, no code edits, no network.
Code read: `web/game.js` / `index.html` at game HEAD `85415a4` (junction HEAD
`a2ffe75` adds only a critic-checkpoint doc + storyboard; `game.js`/`index.html`
diff `85415a4..HEAD` is empty). Prior evidence: `SWARM3_20261214_fpsmeter.md`
(meter bias), `SWARM3_20261214_settings.md` (no settings surface),
`SWARM3_20261214_saves.md` (store inventory). Labels: **[C]** code-evident,
**[P]** proposed awaiting boss ratification.

## Verdict: GO for an S-slice, local-only "Copy diagnostics" in the pause panel — CONCERNS about today: the owner's phone has exactly one live reading (the biased HUD fps) and every other signal is console-only, transient, or silently absent

Approve: a user-tapped button that builds a ≤4 KB plain-text snapshot on tap,
puts it on the clipboard (with textarea/download fallbacks), and shows/keeps it
visible for manual copy. Nothing is collected, stored beyond in-memory ring
buffers already implied by the governor/errors, or transmitted anywhere. Reject
any variant with auto-copy on load, periodic sampling uploads, beacons, or a
client ID — none is needed when the owner is the sole tester and pastes by hand.

Two honesty constraints shape the payload:

1. **fps must carry its caveat.** `fpsEma` is an EMA of reciprocals with a
   2 fps floor and a per-frame (not per-second) time constant
   (`SWARM3_…_fpsmeter.md`); the payload labels it `fps_ema (smoothed,
   optimistic at low fps)` and adds frame-count/windowed truth only if/when
   the fpsmeter M-slice lands. Diagnostics must not launder the HUD number
   into evidence.
2. **There is no build stamp to report today.** No version string exists in
   `game.js`/`index.html` (grep: zero). S reports runtime fingerprints
   (loaded counts, flags, dims) and `build: unknown`; the real stamp is an
   M-slice generated at export time. Inventing one from file mtimes is worse
   than `unknown` — the phone's cached copy is exactly what is in doubt.

## Glossary (6 terms)

- **Diagnostics snapshot** — the flat `key: value` text built only at tap
  time; exists in memory/clipboard only, never persisted or sent by the game.
- **Governor state** — `tickGovernor`'s current step, pixel-ratio ladder,
  shadow-off flag and accumulated low-fps seconds (`game.js:2179-2223`).
- **Store integrity summary** — per `rsw.*` key: present/absent, byte length,
  parses yes/no, known version, capped counts. Raw save content never appears.
- **Raw peek** — reading `localStorage.getItem` strings directly and parsing
  in memory, **without** calling the load/save functions (which can overwrite
  corrupt stores at boot; see §2).
- **Asset fingerprint** — runtime-decidable identity of what actually loaded:
  town/rect/ground counts and dims, GLB loaded-or-fallback, instancing mode.
- **Fallback world** — the procedural town shown when the Blender GLB fails
  (`game.js:2335-2337`): today indistinguishable on the phone from the real
  map. Telling these apart is the payload's main job.

## 1. Current observability inventory [C] — what the owner's phone can show today

| Surface | Where | Phone-visible? | Limit |
|---|---|---|---|
| HUD fps in speed line | `updateHud game.js:5486-5487`, EMA `:6909` | Yes, every frame | Biased/lagging (fpsmeter doc); no window, no percentile, no mode label |
| Governor trips | `console.log :2215-2222`, reset `:2199` | **No** — Safari phone has no console | Step/PR/shadow state unknowable after the fact |
| Load errors (script/rejection) | inline handler `index.html:232-247` | One line, then overwritten | Writes `hud-veh`; next `updateHud` (`:5485`) erases it; no retention |
| Transient load status | `hudSpeed/hudVeh` writes: Blender % `:2387-2391`, instancing `:2376-2380`, cars error `:6993` | Briefly | Same overwrite fate; final state (GLB in? instancing on?) not readable |
| Toast | `#toast index.html:35-38` | Yes | In-game messages only; not a log |
| Save indicator | `noteSaveOutcome :4232-4238`, `lastSaveOk :4230` | Survival build UI only | `null` until a verified outcome; other stores swallow failures silently (saves doc §1) |
| Probe surface `window.__rsw` | `:270`, `:2418-2421`, `:5236-5264` etc. | Desktop/headless only | `renderer.info` noted `:269` but no perf/diagnostics surface; owner can't use it |
| Pause panel | `index.html:166-204` + JS Rider `:1217-1247`, Challenges `:1378-1406` | Yes | Vehicles/emotes/extras/photo/credits only. **No settings, no diagnostics, no readout of any kind** |
| Title screen | `index.html:149-164` | Yes | Best score only |
| Build/version identity | — | **None** | No SHA/version anywhere; stale-cache vs new-build is undecidable from the phone |
| Clipboard/share/diagnostics export | — | **None** | Grep: zero `clipboard`/`share`/`execCommand` in `game.js`. Photo PNG download (`saveShot :5327-5339`) is the only export pattern |

Silent fallbacks the phone cannot distinguish today [C]:

- **Blender GLB** (`assets/imported/rogersville_blender.glb`, ~41 MB): error →
  procedural town stays (`:2389-2391`, message transient). Loaded → town
  meshes hidden (`:2383-2385`).
- **Blender rects** (`web/blender_buildings.json`, 2,439 rects today):
  fetch fail → `null` → OSM-only collision (`:6933-6935`, `:6957`); slow
  (>4 s race, `:6954-6955`) → also `null`. Fail vs timeout indistinguishable.
- **Ground grid** (`web/ground.json` + `ground.bin`): fail → DEM sampler
  silently in charge (`:6948`).

Store surface (saves doc §1, for the allowlist in §3): `rsw.best`,
`rsw.rider`, `rsw.challenges`, `rsw.photo.v1`, `rsw.inventory.v1`,
`rsw.survival.v1`, `rsw.base.v1`, `rsw.base.sites.v1`, `rsw.base.gates.v1`
(+ test-only `rsw.base.test.expect`, excluded).

## 2. The raw-peek rule [C]

Diagnostics must **read raw strings and parse copies**, never call the
loaders. Reason: boot loaders are destructive on corrupt data —
`loadInventory` falls through to `saveInventory()` (starter-kit overwrite,
`:4254`); `loadSurvivalStore` defaults then get overwritten by the next
merge-write (`:4311`, `:4316-4333`); base load failure leaves `pieces=[]`
then the next save overwrites (`:5279`). A diagnostics tap that invoked a
loader could destroy the evidence (and the save) it was meant to report.
The payload says so honestly: `stores_read: raw-at-tap (post-boot-loads)`.

## 3. Proposed payload schema v1 [P]

Format: header line + grouped `key: value` lines, ≤~60 lines, hard cap 4 KB
(truncate with `truncated: true`). Boss-readable at a glance, greppable.

```
RSW-DIAG rsw-diag/1 2026-12-14 21:40 local
build: unknown            # M: short SHA + date; S: honest unknown
query: inst=default       # whitelisted keys only (see privacy §4)
mode: paused survival=no vehicle=skate rider=A tod=day photo=no build=no
session_s: 412 fps_ema: 31   # smoothed EMA-of-reciprocals, optimistic <10fps
pos: x=2306 y=-2541 hdg=88   # in-world metres, rounded 1 m
viewport: 390x844 dpr=3.00 orient=portrait coarse=1 touch=5
screen: 390x844 ua: Mozilla/5.0 (iPhone; CPU iPhone OS …) Safari/…  (≤120ch)
cores: unknown deviceMemory: unknown    # Safari withholds; never guessed
renderer:.gl: webgl2? pixelRatio=1.25 canvas=488x1055 shadows=on tone=aces
governor: step=2/3 prSteps=1.5,1.25,1 pr=1.25 shadowOff=no lowT=1.2s trips=n/a(S)
render.info: calls=… tris=… geoms=… tex=…   # last completed frame, labelled
world: town=buildings:2557 roads:… water:… focus_rect=… source=data/world clip=town_corridor
world: rects=2439 merged=yes   # or rects=absent (fail/timeout merged in S)
world: glb=loaded instancing=150:100 before=… after=… calls   # or glb=fallback err=…
world: ground=loaded file=ground.bin cols=2271 rows=2671 step=3  # or dem-fallback
stores: rsw.best present len=3 parses=int
stores: rsw.survival.v1 present len=… parses=yes version=1 day=3 emptied=12 obj=1 lastSaveOk=true
… (one line per allowlisted key; counts only, §2)
errors: none                # M: last ≤5 one-line messages, 120ch cap
note: fps_ema caveat + raw-peek caveat (one line each)
```

| Group | Fields | Why (decision it informs) |
|---|---|---|
| Header/build | `rsw-diag/1`, minute timestamp + tz offset, `build`, whitelisted query (`inst`) | "Which build/assets is the phone actually running?" — the stale-cache question no surface answers today |
| Session | `mode`, `survival`, `vehicle`, `rider`, `tod`, `photo/build` bools, `session_s`, rounded in-world `pos+heading` | Repro context (where/when it was slow or broke) without any geo-location |
| Perf | `fps_ema` (labelled), `renderer.info` calls/tris/geoms/tex | Draw-bound vs fill-bound discriminator; fps alone can't route the fix |
| Governor | `step`, ladder, current PR, `shadowOff`, `lowT` | Was relief applied? Is the phone at PR floor with shadows off already? (settings doc audit #4) |
| Device/viewport | CSS viewport, DPR, orientation, `pointer:coarse`, touch points, screen CSS size, capped UA, `cores/deviceMemory: unknown` | Phone-vs-desktop and Safari-version truth from signals, not guesses; withheld values stay `unknown` |
| Renderer | GL version where cheaply readable, `getPixelRatio()`, canvas backing size, shadow state | Canvas backing = viewport×PR — verifies governor/settings actually applied |
| World fingerprint | town counts + `focus_rect/source/clip`, rects count + merged?, GLB loaded/fallback + instancing stats, ground params or DEM-fallback | The three silent fallbacks (§1) become explicit; counts double as the S-slice build fingerprint |
| Stores | per-key present/len/parses/version + capped counts (day, emptied n, objIndex, wallet counts, piece counts); `lastSaveOk` | Corrupt/private-mode/quota diagnosis (saves doc) with zero save content |
| Errors (M) | last ≤5 captured messages, first line ≤120 ch | Phone failures currently vanish (`index.html:236-245` overwrite) |

Placement [P]: JS-built "Diagnostics" section in the pause panel, following
the `buildRiderMenu` pattern (`:1214-1247`: h2 + full-width 46 px button,
`index.html` untouched in S) inserted after the Challenges section. Pause is
the right home: it's the phone-safe overlay (46 px targets,
`index.html:91-92`), reachable mid-play, and the tap can snapshot play-state
values (`mode` at capture is recorded honestly). Copy chain, all inside the
tap handler: (1) `navigator.clipboard.writeText` → toast `Diagnostics copied
(~2 KB) — paste to boss`; (2) on reject (private mode/non-secure/Safari
quirks) → show the text in a readonly selectable `<textarea>` in the panel
for long-press copy; (3) a `Download .txt` fallback reusing the `saveShot`
anchor pattern (`:5327-5339`). Also expose `window.__rsw.diagnostics()`
returning the same text for headless QA (build-only, never auto-run).

## 4. Privacy rules (non-negotiable) [P]

1. **Local-only, user-tapped.** Built only inside the tap handler; written
   only to clipboard / local download / on-screen textarea in that same tap.
   No fetch, XHR, beacon, analytics, or socket anywhere in the feature; no
   automatic copy on load; no periodic sampling for diagnostics.
2. **Allowlist, hardcoded.** Fixed schema + fixed store-key list (§1).
   Never enumerate `localStorage`, cookies, or storage contents beyond the
   summaries in §3. Query string reduced to known keys (`inst`); the rest
   is dropped, never echoed.
3. **No raw saves, no identifiers.** No store JSON, base layouts, report
   lines, or free text. No client UUID/install ID (repeated pastes must not
   become correlatable tracking). Timestamp to the minute. Coordinates are
   in-world metres — the game has no GPS and none is requested.
4. **Minimized device facts.** UA capped at 120 chars (its job is "which
   Safari", and iOS UAs carry no model); absent signals read `unknown`.
   No IP (not client-visible anyway), no account data (none exists).
5. **Owner inspects before sharing.** Button copies *and* leaves the text
   visible/selectable in the panel; the paste destination is the owner's
   choice. `clipboard.readText` is never called.
6. **Failure is a toast, never a throw** — the game's standing invariant
   (AGENTS.md: "every failure goes to the HUD, audio always optional");
   private-mode Safari must still yield the textarea path.

## 5. Slices

| Slice | Work | Owner |
|---|---|---|
| **S — snapshot + copy (recommended)** | Pause-panel JS section + button; snapshot builder from *existing* state (`fpsEma`, governor vars `:2179`, `renderer.getPixelRatio()/info`, `__rsw` counts/`instancing`/`collisionDropped`, loaded town/rect/ground vars); raw-peek store summaries (§2); device/viewport facts; clipboard→textarea→download chain; `__rsw.diagnostics()`; no new retention (current-state only, `trips=n/a`, `errors` from a game-side `window` error listener added in `game.js` — same moment, no `index.html` change); `build: unknown` | engine-programmer |
| **M — truth + stamps** | Build stamp generated at export (short SHA/date + short hashes of GLB/rects/town/ground, e.g. in the `export_web_town.py` output the page already fetches); governor trip ring + error ring captured at source (≤20 trips / ≤5 errors, in-memory); rects outcome distinguished loaded/fail/timeout; GLB load progress bytes→final; windowed true-fps + p50/p95 fields *if* fpsmeter M lands (same payload keys, labelled source); same button on title screen so load-fail states reachable | engine-programmer (+boss ratifies stamp contents) |
| **L — sharing polish (only if wanted)** | `navigator.share` text path where available; "copy again" without re-snapshot; snapshot-vs-snapshot diff lines in-panel. Explicitly *not* L: any upload endpoint, auto-send, or raw-save export (raw export/import is the separate saves-doc item 12 — diagnostics stays summary-only even then) | engine-programmer |

Option rejected: **title-screen-only button** — misses play-state governor
context and can't snapshot mid-run slowness. **Always-on HUD diagnostics
line** — spends the scarce phone HUD budget on data nobody reads while
playing; the tap exists precisely because the owner is the tester.

## 6. Proof bar

Headless/desktop (necessary, not sufficient):

1. `window.__rsw.diagnostics()` returns schema-v1 text; every allowlist key
   present exactly once; total ≤4 KB against a maxed-fixture store set.
2. **No-leak test:** canary strings seeded into a store's raw value (e.g.
   inside `lastReport.lines`) must not appear in the output; only counts do.
3. **No-destruction test:** corrupt-store fixture → `parses=no`, and the raw
   `localStorage` string is byte-identical before/after the call (raw-peek
   rule, §2).
4. **No-network test:** builder runs with network disabled / request log
   empty; grep shows no fetch/XHR/beacon/`readText` in the new code.
5. Existing suites unaffected; pause panel still scrolls/opens cleanly at
   390×844; the tap changes no `state.mode`, resets no governor.

Owner's iPhone Safari (the acceptance that counts):

6. Cold load → play 60 s downtown → pause → tap Copy → paste to boss arrives
   intact; boss can answer from the paste alone: which world is drawn
   (GLB vs fallback), rects merged?, ground vs DEM, governor step/PR/shadow,
   DPR/viewport, browser class, and per-store present/parses/version.
7. Clipboard-denied path (e.g. private tab): textarea appears, one-handed
   long-press copy works in portrait; button ≥44 px; toast/diagnostic text
   never throws.
8. fps figure in the paste is labelled EMA and is **not** cited as a perf
   pass/fail — that judgment stays with the fpsmeter bar on a real device.

Skipped / not checked: no browser, no phone, no GLB parse (per brief) —
Safari clipboard behaviour in the tap handler and `renderer.info` snapshot
timing mid-frame are flagged expectations for the §6 phone run, not verified
facts. Risk to know: until M lands, "which build is the phone on?" gets
fingerprint-grade answers (counts/flags), not SHA-grade — if a paste ever
shows counts matching no known export, treat the payload as evidence of a
stale/mixed cache, not as a new variant.
