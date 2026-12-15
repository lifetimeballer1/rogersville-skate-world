# SWARM3 — Offline / Installability / Update Safety (2026-12-14)

Scope: how the shipped game loads, caches, and updates on phone Safari —
GitHub Pages cache reality, repeat-load cost, stale-cache after deploy,
add-to-home-screen, service-worker presence, and version skew between
`game.js`, the world GLB, collision rects, and ground grid. Targeted audit
only (`index.html`, `.github/workflows/pages.yml`, loader/fetch code in
`web/game.js`); no browser run, no code edits. Line refs at junction HEAD
`85415a4` on `feat/rogersville-skate-world`. All sizes measured on disk.

## Verdict

**Online-only; update-safe by accident of atomic deploys, not by design.**
There is no service worker, no web app manifest, and no cache-busting
anywhere (grep for `serviceWorker|manifest|theme-color|?v=|cache:` over
`*.html/*.js/*.yml` = 0 hits). Freshness rests entirely on GitHub Pages'
fixed, unconfigurable `Cache-Control: max-age=600` and on the Pages
artifact being staged from a single commit. A cold load needs ~61 MB
before the full-fidelity world is in; an airplane-mode reload today cannot
boot (best case: cached HTML shows the title over a dead module graph).
The good news: the deploy itself is atomic and town data is regenerated
in CI from the same commit — so skew is a *browser-cache* window (≤10 min
in theory), not a *deploy* window. The pipeline skew (rects/ground/packed
GLB derived by hand, unbound by any hash) is the deeper risk.

## Glossary

- **Cache-busting** — putting a build hash in the URL (`game.js?v=abc123`)
  so a new deploy is a new URL the old cache entry can never satisfy.
- **Service worker (SW)** — a script the browser runs between page and
  network; the only way a web app controls its own cache and can boot
  offline. Absent here.
- **Precache vs runtime cache** — precache downloads assets at SW install
  (atomic: one failure/quota miss = nothing activates); runtime cache
  stores assets as the page successfully loads them.
- **Stale-while-revalidate** — serve the cached copy instantly, refresh it
  in the background for next time. Fast, but deliberately one version
  behind — wrong default for the GLB/rects pair.
- **Immutable asset** — a hashed URL that never changes content, so it can
  carry a year-long cache. GitHub Pages cannot grant this via headers;
  only the URL can imply it.
- **Version skew** — two halves of one release loaded from different
  releases (new `game.js` + old rects = invisible walls / walk-throughs).

## Current load / cache flow (file:line)

1. **Shell.** `index.html:248-255` importmap pins `three` →
   `./web/three.module.js` (1.36 MB) and addons → `./web/examples/jsm/`;
   `:285` loads `./web/game.js` (306 KB) as a module; `:256-284` imports
   `web/credits.js`. `game.js:16-27` imports GLTFLoader, the Meshopt
   decoder (29 KB, local), and 8 local modules. *No query strings, no
   hashes, anywhere.*
2. **Boot fetches (parallel, after module graph):**
   - `web/game.js:6933-6935` — `fetch('web/blender_buildings.json')` (193 KB, collision rects)
   - `web/game.js:6937-6948` — `fetch('web/ground.json')` → `fetch('web/'+params.file)` = `ground.bin` **12.13 MB whole-file `arrayBuffer()`**, swapped in whenever it lands (`:6941-6947`)
   - `web/game.js:6950-6955` — `fetch('town.json')` (2.01 MB), raced against a **4 s timeout** on rects: slow fetch ⇒ silently OSM-only collision (`:6954-6957`)
3. **Title-ready.** `buildWorld(data, rects)` `:6959`, `mergeBlenderCollision(rects)` `:6971`, `state.mode='title'` `:6982`. Reachable on the procedural town alone (~15.9 MB in).
4. **Async full-fidelity loads (after title):**
   - `loadCars()` `:6985`, `:1573-1585` — 7 parked-car GLBs, `assets/imported/*.glb` (~1.11 MB total), failures swallowed per car
   - `loadBlenderMap()` `:6995`, `:2338-2392` — **`assets/imported/rogersville_blender.glb` 41.26 MB**, Meshopt (`:2340`), progress only in the speed line (`:2386-2388`), error keeps the procedural town (`:2334-2337`, `:2389-2391`)
   - `initPlayerVehicles()` `:6996`, `:1114-1151` — 17 GLBs in parallel (5 riders ~1.58 MB + 12 vehicles ~1.06 MB), per-asset fallback to procedural rigs
   - Sign textures via `TextureLoader` (`:3241`, `:3248`) during `buildWorld`; `data/game/base_sites.json` at `:5215`
5. **Deploy.** `.github/workflows/pages.yml:4-6` triggers on push to
   `feat/rogersville-skate-world`/`main`; `:28` **regenerates `town.json` +
   `web/photo_spots.js` in CI** from that commit's data; `:31-45` stages
   `_site` (`cp -r web` incl. `ground.bin` and `*_test.html`, all
   `assets/imported/*.glb`, player GLBs, sign textures); `:71-85` upload +
   deploy; `:15` `cancel-in-progress: true`. No hashing, manifest, or SW
   staging step exists.
6. **Persistence is separate from HTTP cache:** best score, rider,
   challenges, survival, base layouts all live in `localStorage`
   (`game.js:122,936,1273,1289,4240,4330,4480,4498,5272`) — survives
   HTTP-cache eviction, but **not** the Safari-tab → home-screen-app
   storage partition move (see Risk 5).

**Cache-header reality (Pages):** GitHub Pages serves a fixed
`Cache-Control: max-age=600` (10 min) with ETag/Last-Modified and offers
**no per-path header configuration** — `_headers`/`.htaccess` are ignored
(corroborated in GitHub community reports; *not* re-measured live in
this audit — proof-bar step 0). Consequences: within 10 min a repeat load
is network-free; after 10 min every asset revalidates — unchanged ⇒ 304
(body saved), changed ⇒ full re-download (no delta). Pages is the only
host lever available: URL fingerprinting, or a service-worker cache layer
(§Slices). Three.js' own `Cache` is `enabled:false`
(`web/three.module.js:44092-44094`) — irrelevant to HTTP caching; it only
gates in-memory reuse, and every load re-parses anyway.

**Payload math (first load, full fidelity):** GLB 41.26 + `ground.bin`
12.13 + `town.json` 2.01 + rects 0.19 + three/game/modules ~1.8
+ player GLBs 2.64 + parked cars 1.11 + signs ~0.32 ≈ **61.5 MB**.
Title-playable (procedural) at ~15.9 MB because the GLB load is async
(`:6995`) — but the Blender map *replaces* the procedural meshes when it
lands (`:2383-2385`), so "playable" and "full fidelity" are different
bars. The GLB's own header declares buffers of 38.8 MB + **133.4 MB
Meshopt-compressed** (embedded images, no external fetches) — every load,
cached or not, pays decompressing ~172 MB of buffers plus the instancing
pass (`:2374`). A service worker saves the network, never this CPU.

## Top 5 risks

1. **No offline capability at all.** No SW/manifest (0 grep hits); cold
   airplane load: `index.html` itself fails, or cached HTML + dead module
   ⇒ the inline error handler (`index.html:232-247`) writes "Game error"
   into the HUD and the title sits over `Loading town…` forever. Warm
   *online* repeat loads are fine (HTTP cache/304); warm *offline* loads
   depend on Safari's evictable HTTP cache with no app-level fallback,
   version binding, or offline message beyond the town-fetch catch
   (`game.js:7000-7002`).
2. **Deploy-window skew inside the 10-min cache.** Every URL is
   unversioned and Pages forces the same 600 s freshness on shell, JS,
   `town.json`, rects, `ground.bin`, and the 41 MB GLB. A phone mid-window
   can pair old `game.js`/rects with the new GLB (or vice versa) →
   invisible walls, walk-through buildings, floating player — with **no
   version stamp anywhere to detect it**: `town.json` keys are
   `roads/water/buildings/focus_rect/source/clip/elevation`,
   `ground.json` is `{minx,miny,step,cols,rows,file}`,
   `blender_buildings.json` is `{rects}` — no hash/build field in any.
   Compounded by load-order nondeterminism: rects arriving after the 4 s
   race (`:6954`) silently drop Blender collision for that session, and
   the ground grid swaps height functions mid-session (`:6941-6947`).
   Mitigant already present: the Pages artifact is single-commit atomic
   and `town.json` is CI-regenerated (`pages.yml:28`), so skew cannot be
   *deployed*, only *cached*.
3. **Pipeline skew (committed-pair staleness).** The shipped set is three
   manual derivations from the root source GLB with no binding hash and
   no CI re-derivation or verification: packed GLB
   (`assets/imported/rogersville_blender.glb`, gltfpack, per comment
   `game.js:2409-2412`), rects extracted by
   `tools/extract_blender_buildings.py`, ground grid baked by
   `tools/bake_blender_ground.py`. `pages.yml` ships whatever pair is
   committed. Git history shows the files routinely land in different
   commits (e.g. GLB+rects `544f7b1`, `game.js` `ee5a3ee`,
   `ground.bin` `d18bd64`, `index.html` `bb95113`) — a GLB rebuild whose
   rects/ground re-export was forgotten deploys a silently mismatched
   world. Nothing fails; collision just lies.
4. **First-load and repeat-load cost on the phone.** ~61.5 MB cold
   (Risk-math above); after the 10-min freshness window, a changed GLB
   re-downloads all 41.26 MB (no delta/range strategy in the loader).
   Even a fully cached repeat load re-pays JS parse/execute (~1.8 MB),
   Meshopt decompression of the 133 MB buffer, geometry upload, and the
   instancing pass — unmeasured on device here. Safari may also evict
   the HTTP cache under storage pressure at any time, silently turning a
   "repeat" load back into a 41 MB one.
5. **Installability is an accident.** Only icon present is a `data:` SVG
   favicon (`index.html:7`); no `apple-touch-icon`, `theme-color`,
   `mobile-web-app-capable`, or manifest ⇒ Add-to-Home-Screen gets a
   generic screenshot icon and default chrome. Worse, iOS keeps a
   home-screen app's storage **separate** from the Safari tab's: best
   score / survival / base saves (`localStorage`, §flow 6) do not carry
   over, and any future SW cache warms per-context — the cache the user
   built in Safari does not exist in the installed app. WebKit may also
   evict script-writable storage under pressure/inactivity, so even a
   future SW must treat its 53 MB (GLB+ground) cache as perishable.

## Slices

### S — stamp the URLs, dress the install (hours, no architecture change)

- **S1 Build-hash stamps.** In `pages.yml` staging, compute a short hash
  of the staged payload (or use `github.sha`) and rewrite the four data
  fetches (`game.js:6933,6937-6939,6950`) + the GLB URL (`:2341`) in the
  staged `_site` copies to `?v=<hash>` (or a hashed GLB filename), and
  stamp `window.__rsw.build` from the same value in staged `index.html`.
  Skew window collapses from "≤10 min, undetectable" to "old HTML (≤10
  min) carrying the old stamp ⇒ old set, still internally consistent."
  Player/car GLBs (small, fallback-tolerant) can stay unstamped.
- **S2 Installability dressing.** Generate a 180 px `apple-touch-icon`
  (+192/512 PNGs) from the existing SVG mark (`index.html:7`), add
  `theme-color`, `apple-mobile-web-app-capable`/status-bar metas (title
  already exists, `:6`), and a minimal `manifest.webmanifest`
  (`display: standalone`). iOS largely ignores the manifest but A2HS icon
  and standalone launch are fixed by the metas/icon alone. Stage the
  files in `pages.yml:31-45`.
- **S3 Honest offline failure.** The town-fetch catch (`game.js:7000-7002`)
  already names the failure in the HUD; add a ≥44 px "Tap to retry"
  reload button there so an airplane-mode cold load is a dead-end with a
  way out, not a stuck title.

### M — service worker, runtime-cache design (a day + device QA)

- **M1 Runtime-cache SW, never precache-all.** Precache only the shell
  (~1.9 MB: `index.html`, modules, three) at install. Runtime-cache the
  GLB + `ground.bin` + `town.json` + rects **as they successfully load**
  under a versioned cache name (`rsw-<build>`), so the 53 MB lands only
  after a real load proved quota. Network-first for `index.html` (and
  S1's stamp), cache-first for stamped assets, **no
  stale-while-revalidate on the GLB/rects pair** (that is Risk 2 by
  design). Activate: delete old caches, but no `skipWaiting` ambush —
  show "update ready — reload" and swap on user tap. Guard with
  `navigator.storage.estimate()` + quota try/catch degrading to plain
  HTTP cache. Register from `index.html` behind a feature check; a
  failed registration must never break boot (same fail-soft rule as
  `index.html:232-247`).
- **M2 Provenance manifest in CI.** `pages.yml` emits hashes of the
  staged GLB/rects/ground/town into `_site/version.json` (and S1 reuses
  them). Deploy doesn't verify pairing yet, but every mismatch becomes
  *detectable* on device instead of silent (Risk 3 → telemetry).

### L — remove the manual joints (days, only if the proof bar fails)

- **L1 CI re-derivation.** Rebuild packed GLB + rects + ground grid in
  the workflow from the committed source GLB, so the shipped set is
  co-generated by construction (kills Risk 3 structurally). Cost: CI
  minutes + gltfpack/Blender-adjacent tooling in Actions.
- **L2 Leave Pages for immutable caching.** A host that allows hashed
  assets with `max-age=31536000, immutable` (e.g. Cloudflare Pages/R2)
  makes S1 permanent and SW mostly a fallback story. Only worth it if
  repeat-load bytes still miss the bar after M1.
- **L3 Stream/chunk the world.** The root `*_chunked.glb` experiments are
  a different weight class (508 MB); a real chunked/streamed GLB is a
  project, justified only if time-to-full-fidelity on the test phone
  fails the bar below even with a warm cache.

## Proof bar (what "done" evidence looks like — none of this was run here)

0. **Live headers, 2 min.** `curl -I` the deployed `index.html`,
   `web/game.js`, `town.json`, and the GLB: record actual
   `Cache-Control`/ETag/Age. Confirms or corrects the `max-age=600`
   assumption every risk above leans on.
1. **Phone cold/warm timings (iPhone Safari, the acceptance device).**
   Cold (private window): time-to-title and time-to-Blender-map-complete
   (HUD % hits 100 / horror ends), bytes transferred. Repeat immediately
   (<10 min) and again after >10 min: network bytes should be ~0 then
   304s-only unless something changed; **parse-bound floor** (time to
   full fidelity with network ~0) recorded as the SW-proof baseline —
   SW can never beat it.
2. **Airplane-mode reload.** After M1: enable airplane mode, kill and
   relaunch from the home-screen icon ⇒ title from SW shell, playable on
   the cached Blender map, saves intact. Today this fails by
   construction (Risk 1) — record the failure mode once for the baseline.
3. **Skew drill.** Deploy a GLB+rects-only change; reload the phone
   repeatedly inside the freshness window. Pass = `window.__rsw.build`
   (S1) and GLB/rects hashes (M2) always agree within a session — no
   mixed pair ever rendered. Pre-S1 baseline: demonstrate the mixed pair
   is at least *possible* to observe (stamp mismatch in two tabs).
4. **Quota headroom.** `navigator.storage.estimate()` before/after first
   load on device: usage vs quota must leave room for the 53 MB runtime
   cache with margin; if not, M1's quota guard (not hope) is the design.
5. **A2HS matrix.** Icon renders (not a screenshot), launches
   standalone/full-screen, and the storage-partition behaviour is
   documented for the player: Safari-tab saves vs installed-app saves are
   separate stores (Risk 5) — either accepted in patch notes or migrated
   deliberately, never discovered by losing a survival save.

Suggested pass thresholds (to ratify before building): warm reload
(>10 min, unchanged deploy) transfers <2 MB and reaches full fidelity in
<10 s on the test phone; airplane reload from icon works after >=1
online session; skew drill shows zero mixed pairs.

## Limits of this audit

No browser, network, or device measurement was performed (per brief):
the `max-age=600` Pages behaviour is corroborated from GitHub community
reports, not a live `curl -I`; all timings/CPU costs are structural
estimates from file sizes and loader code; Safari storage-eviction and
home-screen partition behaviour are stated as WebKit generally behaves
and must be confirmed by proof-bar steps 1/4/5 on the actual phone.
`storyboard.html` (staged at `pages.yml:32`) and the `*_test.html` pages
ride along in `cp -r web` but are not on the critical path and were not
audited.
