# SWARM3 2026-12-14 — Player-facing update communication (code audit)

Scope: `index.html` title/pause/credits/HUD surfaces, `web/game.js` storage,
`.github/workflows/pages.yml` + `town-data.yml`, `README.md` status, at HEAD
a2ffe75 (audited surfaces byte-identical since 85415a4; the one commit between
them touched only a critic-checkpoint doc and `storyboard.html`'s header).
Code-only audit (CLOUD/LIGHT: no browser run) — every
phone/cache claim is marked **inferred** until the proof steps below run on
the owner's phone (390×844 Safari, the primary test device).

## Verdict: FAIL (absent, not broken) — deploys land silently and unlabelled

There is no player-facing update communication at all. A tester who opens the
Pages build after a push cannot tell (a) whether they are on the new build,
(b) what changed, or (c) what to try / report. Nothing in the title, footer,
pause, results or credits panels carries a version, build id, date or
"what's new" entry (`index.html:149-230`); there is no changelog/whatsnew
file anywhere in the repo (grep: zero hits); and the deploy pipeline injects
nothing — `pages.yml` stages files verbatim with no `github.sha`/version
step (`pages.yml:29-45`). Deploys fire on **every** push
(`pages.yml:3-6`, branches `feat/rogersville-skate-world` + `main`), including
the `town-data.yml` bot's generated-data commits (`town-data.yml:59-73`), so
"just pushed" routinely means "nothing player-visible changed" — yet the
tester has no signal either way. The only update channel today is out-of-band
chat, and the only in-game failure surface is the HUD error line
(`index.html:232-246`).

The fix is cheap because the pattern already exists twice over: a generated
player-facing data file rendered by an inline module
(`scripts/generate_credits.py` → `web/credits.js:1-3`, rendered at
`index.html:256-284`) and the `rsw.*` localStorage convention with
private-mode try/catch (`web/game.js:120-135,936-941`). What's missing is
the file, the stamp, and the seen-version logic.

## Glossary (6)

- **Build stamp** — the short version/build code shown on the title screen so
  the tester can answer "which build am I on?" and quote it in a bug report.
  Absent today (no stamp anywhere, above).
- **What's-new card** — a dismissible entry on the title panel ("new in this
  build: … please try: …"), shown once per new version. Absent today.
- **Seen version (`rsw.whatsnew.seen`, proposed)** — the last version id the
  player dismissed, one scalar storage key. Mirrors `rsw.best`
  (`web/game.js:122,131`). Does not exist yet.
- **Release id (proposed)** — a human, manually bumped, sortable id for a
  player-visible change (recommended: date-based `YYYY.MM.DD[.N]`). Distinct
  from the git sha, which changes on every push including invisible ones.
- **Silent deploy** — a Pages deploy triggered by any branch push
  (`pages.yml:3-6`) or bot data commit (`town-data.yml:69-73`) with no
  in-game trace. The normal case today.
- **Stale-cache risk (inferred)** — no cache-busting query, service worker
  or manifest in `index.html` (imports at `:251,258,285` are bare paths);
  Safari may serve the previous `game.js`/`index.html` after a deploy, so
  the tester can test old code while believing it is new.

## Current communication inventory (audited surfaces)

| Surface | What the player sees | Update/version signal |
|---|---|---|
| Title panel (`index.html:149-164`) | Name, one intro sentence, Best score, Survival / 2:00 run / Free skate, Photo spots, Credits, controls+provenance footnote | **None.** No version, date, badge or newness cue. Best line (`:153`) is the only returning-player signal. |
| Footer credit line (`index.html:44-51,147`) | "Rogersville, Alabama · OSM (ODbL) · USGS lidar · Census · Credits" at 10px | None — and the natural home for a build stamp is occupied by licensing text. |
| Pause panel (`index.html:166-204`) | Resume/restart/quit, ride + emote pickers, Extras, Photo spots, Credits | None. No reopen point for any future notes. |
| Credits/"Sources" overlay (`index.html:220-230,256-284`) | Generated licence list + rules from `web/credits.js` | None, but this is the **reusable pattern**: generated data file + inline render module + `.overlay/.panel` CSS (`:73-97`). |
| Results panel (`index.html:206-218`) | Score/Best/spots/target, again/free/quit | None. |
| HUD error line (`index.html:130,232-246`; `web/game.js:7000-7002`) | "Game error: …" / "Could not load the town map: …" in `#hud-veh` | The only failure channel on a phone — but carries **no build id**, so a report can't be matched to a deploy. |
| In-run hints/toasts (`#hint` `:138`, `#toast` `:35-38`) | Controls line, spot/trick messages | Transient coaching only; nothing persisted, nothing about updates. |
| `storyboard.html` (staged `pages.yml:32`) | Dev storyboard, linked from nowhere in-game (`index.html`/`game.js`: zero hits) | The **only existing stamp precedent** — and it's dev-only: a hand-updated `HEAD <code>` + date header (`storyboard.html:87`), itself one commit stale at a2ffe75 (says `85415a4`). Proves hand-stamping drifts; the player stamp must be CI-generated (M slice). |
| `README.md` Status (`:31-53`) | Dev-facing status dated 2026-12-12 ("the first play test is yours", `:36-37`) | Stale-by-design dev log; the tester never sees it in-game. Already lags HEAD. |
| Deploy (`pages.yml:1-85`) | Every branch push deploys; `cancel-in-progress` concurrency (`:13-15`) | **Silent.** No sha/date/version stamped into `_site`; Pages-enabled check is the only gate (`:48-68`). |
| Data regen (`town-data.yml:9-26,57-73`) | Bot commits generated `town.json`/`credits.js`/etc. on source changes | Each bot push **re-triggers Pages** (`pages.yml:5`) — deploys with zero player-visible change are routine. |
| Storage keys in use | `rsw.best` (`game.js:122`), `rsw.rider` (`:936`), `rsw.challenges` (`:1273`), `rsw.photo.v1` (`:1289`), `rsw.inventory.v1`/`rsw.survival.v1`/`rsw.base.*.v1` (`:4224,4256,4473`) | Scalar keys plain (`rsw.best`), structured keys `.v1`-suffixed, all writes try/caught for private mode. **No seen/version key exists.** |
| Tests | No title/version/whatsnew coverage (cf. SWARM3 title audit: no `title-best/play-btn` in `tests/`) | Nothing guards a future stamp/card from regressing. |

**Cache note (inferred, needs proof step 6):** `index.html` loads
`./web/three.module.js`, `./web/credits.js`, `./web/game.js` with no `?v=`
query (`:251,258,285`) and there is no service worker. Until Pages' response
headers for this repo are checked on the phone, assume Safari *may* hand the
tester yesterday's `game.js` after a deploy — the worst failure mode for a
one-tester loop, because the bug report then describes code that no longer
exists.

## Proposed what's-new system

### Decisions for the owner (recommendations marked ★)

1. **Placement:** ★ in-panel card on the title (below the Best line, above
   the mode buttons) + persistent "What's new" button that reopens it.
   Alternatives: (a) auto-opening modal over title — rejected: title buttons
   are already live-while-loading (`game.js:5796` returns silently) and a
   modal adds a second dead-tap trap on the first screen; (b) badge-only on
   a button, no auto-show — quieter but the one phone tester may never tap
   it. The in-panel card is visible without blocking Play.
2. **Version id:** ★ date-based `YYYY.MM.DD` (`.2` suffix for a second
   release same day) — sortable by string compare, no semver promises.
   Alternative semver `0.4.0` implies stability contracts this pre-1.0
   tester build doesn't make. Git sha is shown in the stamp for bug reports
   but **never** drives seen-logic (it changes on invisible pushes).
3. **First-ever visit:** ★ if no saves exist at all, seed
   `seen = current` silently (no card) but leave the button — a brand-new
   player shouldn't meet patch notes before controls. If saves exist
   (`rsw.best > 0` or any survival/inventory key), show the card once.
4. **Dismissal writes the key; opening doesn't.** "Got it" (≥46px, existing
   panel-button style `index.html:91-94`) is the only writer in normal flow,
   so an accidental Play tap doesn't consume the note.

### Data + generation (mirror the credits pipeline)

- **Source of truth (hand-authored, per release):** `data/whatsnew.json` —
  entries newest-first: `{id, headline, bullets[], tryIt, knownIssues[]}`.
  Authored from `git log <last-released-id>..HEAD` subjects, translated to
  player language (below), **approved by the owner before the id is bumped**.
  Internal-only commits (docs, tests, data regen) ⇒ no bump, no card.
- **Generated player file:** `scripts/generate_whatsnew.py` →
  `web/whatsnew.js` exporting `WHATNEW` (latest entry + stamp fields),
  exactly as `generate_credits.py` → `web/credits.js`. S-slice may hand-write
  `web/whatsnew.js` for one entry to prove the UX first; the generator is
  the M-slice (ponytail: don't build the pipeline before the card is proven).
- **Stamp:** title footer line, small (`.small`, `index.html:90`):
  `Build 2026.12.14 · a2ffe75` — release id for humans, short sha for bug
  reports. Sha can be CI-stamped into the staged `_site/web/whatsnew.js`
  copy in `pages.yml` (never committed), so no manual sha bookkeeping.
- **Render:** extend the existing inline-module pattern (`index.html:256-284`)
  — a second small module (or same script) reads `WHATNEW`, fills the title
  card + stamp, wires Got-it/reopen. In the S-slice `web/game.js` is
  untouched; the card renders before town load (title ships `open`,
  `index.html:149`) and Got-it works regardless of load state. M-slice adds
  a pause-panel reopen button (wiring beside `credits-btn-pause`,
  `index.html:201,278-281`).

### Storage + seen-version logic

One new key, following house convention — scalar, try/caught like
`rsw.rider` (`web/game.js:936-941`):

```
rsw.whatsnew.seen   ->  string release id last dismissed, e.g. "2026.12.14"
```

| State on title open | Card | Badge/button | Key write |
|---|---|---|---|
| Key missing, no saves anywhere | Hidden | Button present, no badge | Seed `seen = current` silently |
| Key missing, saves exist (`rsw.best>0` etc.) | **Shown** | Badge "New" | Only on Got-it |
| `seen < current` (string compare; ids are zero-padded sortable) | **Shown** | Badge "New" | Only on Got-it |
| `seen == current` | Hidden | Button reopens latest entry | — |
| `seen > current` (rollback/downgrade) | Hidden | Button shows latest shipped | **Leave untouched** (never downgrade the key) |
| Storage throws (Safari private mode) | Shown, non-blocking | Button present | Swallow; re-evaluated next load; mode buttons unaffected |

### Copy style (the translation rules)

- **Headline = player benefit**, never a commit subject: "Downtown rides
  better at night" not "fix: reconcile trim stage".
- ≤3 bullets, ≤~16 words each, each says **where to find it** ("In Survival,
  try charging the new gate…"). Numbers only when verified in the build
  ("combo now climbs to x8" — only if true on the phone build).
- Exactly one **"Please try:"** beta instruction per release: mode + place +
  action + observable pass/fail ("Photo spots → station 3: the bank sign
  should read Cypress Savings Bank").
- **Known issues:** max 2 honest lines, or omit the section. Never claim a
  fix/feature that isn't verified playable on the deployed build — an
  unverifiable claim is omitted, not hedged. Player anger about a bug is a
  reason to respond, never evidence it was fixed.
- No hashes, file names, class/function names, AF/work-order ids, or jargon
  (GLB, UTM, occlusion…) in player copy. Match the existing title voice:
  plain, concrete, one idea per sentence (`index.html:152,162`).
- Footer tester line under the stamp: "Something look wrong? Screenshot it
  and tell me the build code above." — gives the report a return address
  without inventing a feedback backend.

**Worked example — commits → player copy** (from the last player-visible
range, `git log` at a2ffe75; each bullet must survive the proof bar's
traceability check, so internal-only commits drop out):

| Commit subject (never shown to players) | Player bullet / verdict |
|---|---|
| `9a35bbd economy fix (crate pick[0] scrap->wood): first-5 clears pay wood` | "In Survival, your first five cleared spots now pay wood you can build with." |
| `544f7b1 rebuild #5 world: pine anti-blocky template (524 tris/tree)` | "Trees look less blocky — darker pines with rounder tops. Numbers stay out." |
| `ee5a3ee photo challenge (visit-to-stamp 10/10, rsw.photo.v1 lifetime)` | "New: photo tour stamps stick forever — revisit stations to finish the tour." + tryIt: "Photo spots → visit station 1; reload and the stamp should still be there." |
| `14d591a cloud swarm reports… (docs only)`, `a2ffe75 critic checkpoint…` | **Dropped** — no bump, no bullet. This is the normal case the release-id (not sha) rules exist for. |

## Slices

### S — stamp + card, hand-written data file (index.html + web/whatsnew.js, no CI change)

1. `web/whatsnew.js`: one hand-written `WHATNEW` export (current entry:
  `id`, `headline`, ≤3 `bullets`, `tryIt`, `knownIssues`, plus display
  `sha` placeholder updated per release).
2. `index.html`: hidden card section in the title panel (below Best, above
   mode buttons) with Got-it button; "What's new" reopen button in the
   Photo-spots/Credits row (`:158-161`) with badge span; stamp `<p class="small">`
   under Best. Inline module renders from `WHATNEW`, applies the seen-table
   above against `rsw.whatsnew.seen`. No `game.js` change.
3. Exit condition: proof steps 1–4 pass on the phone.

### M — generated pipeline + history + pause reopen (generator, CI stamp, tests)

1. `data/whatsnew.json` + `scripts/generate_whatsnew.py` → `web/whatsnew.js`
   (keep last ~5 entries); `town-data.yml`-style regen isn't needed — the
   file changes only when a human bumps the id, so commit the generated
   output with the entry, like `web/credits.js` is committed today.
2. `pages.yml`: stage-time step stamps the short `github.sha` into the
   `_site` copy so the footer always names the exact deploy; seen-logic
   still keys on the release id only.
3. Reopenable history: separate `.overlay/.panel` (reuse `#credits` shape,
   `index.html:220-230`) listing recent entries; openers on title **and**
   pause (`index.html:201` pattern). Pure seen-compare + generator schema
   get unit tests under `tests/` (first version-surface tests in the repo).

### L — cache-proofing + archive (needs a design/feedback decision first)

1. Cache-busting: append `?v=<release-id>` to `game.js`/`whatsnew.js`/
   `credits.js` imports at Pages staging time — **only after** proof step 6
   shows whether Safari/Pages caching actually strands the tester; if
   headers already revalidate, L1 is skipped entirely.
2. Full archive view: every entry ever shipped, with a screenshot/GIF slot
   per entry (assets committed under the same rules as signs).
3. In-game feedback affordance (button → screenshot + build stamp attached):
   needs an owner-chosen destination (no backend exists today); the stamp
   from S is the prerequisite that makes any such report actionable.

## 390×844 phone proof bar (run before calling any slice done)

1. **First-visit seed:** clear site storage, fresh load → no card, button
   present with no badge, stamp visible, `rsw.whatsnew.seen` == current id.
   Seed `rsw.best=1750`, reload → card shown once; Got-it hides it; reload
   → still hidden, button reopens the same entry.
2. **Upgrade once-only:** seed `rsw.whatsnew.seen` to the previous id,
   deploy a bumped id → card + "New" badge on next load; dismiss; reload →
   card stays gone. Seed a **future** id (`9999.99.99`) → no card, no crash,
   key unchanged after a reload.
3. **Non-blocking:** with the card shown, tap through to each mode — each
   starts normally and the card does not reappear over gameplay; quit to
   title → card state follows the key, badge cleared only if dismissed.
   Also tap Got-it *during* town load (before Play enables): dismissal
   persists and nothing errors.
4. **Private mode:** Safari Private tab (storage throws) → card renders,
   Got-it appears to work for the session, all three mode buttons still
   start a run, zero console-breakage; a reload re-shows the card (accepted
   behaviour, documented here so it isn't filed as a bug).
5. **5-second test:** fresh phone user, 5s on title → can say what is new
   and what to try ("Please try…") without scrolling; panel fits 390×844
   without the card pushing mode buttons off-screen (`.panel` scrolls,
   `index.html:80-82` — confirm the primary buttons are reachable ≤1 flick).
6. **Cache/deploy truth:** note the stamp, push a trivial title change,
   wait for the Pages run, hard-reload the *same tab* → stamp must match
   the new sha. If it doesn't, record Safari's behaviour and the exact
   workaround shown to the tester; that result decides the L1 cache-bust.
   Cross-check the stamp against the `pages.yml` run's commit.
7. **Copy audit:** every bullet traceable to a commit in
   `<last-id>..HEAD` **and** playable on the deployed build; no hashes/
   filenames/jargon in card copy; known-issues lines verified still true.

Skipped: live browser/phone run, Pages response-header inspection, other
SWARM3 surfaces (title composition, pause, saves — sibling lanes); `git log`
was inspected (read-only) for the copy example. Risk: line numbers drift if
HEAD moves past a2ffe75; the stale-cache claim is inferred from bare import
paths, not observed — proof step 6 settles it; if Pages already sends
revalidating headers, L1 should not be built.
