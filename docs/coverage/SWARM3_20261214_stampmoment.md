# SWARM3 2026-12-14 — Stamp-Earning Moment Design

> Cloud/light audit only: no browser, code, or Blender edits. Tree: junction
> HEAD `80d325f` + boss batch1 uncommitted in `web/game.js` (symbols re-grep
> verified at the lines cited; re-grep before implementing — this file drifts).
> Lanes consumed, not repeated: `SWARM3_20261214_photomode.md` G4/G5 (silent
> 25 m radius, keyboard toast, hidden progress, photo-mode hides `#toast`/
> `#spot-hint`), `SWARM3_20261214_album.md` (no viewer of the banked set;
> slug migration, totals deriving from `PHOTO_SPOTS.length`), audio lane
> premise (stamp is the silent knob: no `sound()` call exists in the stamp
> function). Base spec: `docs/PHOTO_CHALLENGE_SPEC.md` §1–2.

## Verdict: CONCERNS — mechanics PASS, the moment does not exist

The earn path works and is cheese-proof: play-mode, non-survival,
non-compare proximity ≤25 m banks immediately (`web/game.js:1309-1321`).
But the player is never told a moment is coming, barely told it happened,
and told it differently depending on accidents of ordering:

- **Approach is invisible as a radius.** The only en-route cue is the
  nearest-unvisited-this-run arrow/distance (`:5512-5518`); nothing changes
  state at any threshold, so 26 m is a silent miss and 24 m is a surprise.
- **Earn is a single toast slot with a precedence bug-by-design.** Normal
  stamp: `Photo spot n ✓ (run/10) — press C to compare` for 3 s (`:1333`) —
  keyboard vocabulary on the touch-primary phone, spot number not name
  (names exist, `web/photo_spots.js:6`). Run-completing stamp: the stamp
  toast is suppressed and `award()`'s toast wins (`:1329-1332` →
  `:5397`). Lifetime-new and run-repeat stamps are indistinguishable.
- **Sound exists only by accident.** There is no `sound()` call in
  `photoTourStampCheck`; the only stamp-adjacent sound is `award()`'s
  `sound('point')` (`:5398`) on run completion. The synth already supports
  a distinct kind trivially (`notes` table `:5765-5777`, guarded `:5736`).
- **The toast is hideable at the exact framing moment.** Photo mode's CSS
  hides `#toast`/`#spot-hint` (`:4186-4188`) while play (and stamping)
  continues — ride in while framing, earn invisibly.
- **No viewer of the moment** (album lane): Pause row (`:1342-1344`) and
  the results fragment (`:77-78`) are the only progress surfaces; the ★
  appears only as a Pause-row prefix.

Design below adds a three-beat moment (approach → earn → complete) reusing
`#spot-hint`, `#toast`, the synth `notes` table, `award()`, and the Victory
emote hook — no new DOM in S, no new assets, gate byte-identical.

## Glossary (6)

- **Stamp** — one banked visit: lifetime `photoLife.visited` +
  per-run `photoRunVisited`, written the frame it is earned (`:1314-1321`).
- **Approach zone** — outside the 25 m radius (`PHOTO_TOUR_RADIUS`, `:1285`),
  inside a design threshold (proposed ≤75 m): the pre-stamp cue state. The
  inside of the radius is never a visible approach state — the stamp fires
  the same frame (`:1313`).
- **Earn beat** — the ceremony at the stamp site (`:1331-1333` today): banner,
  sound, progress. Must fire once, from inside the existing stamp branch,
  after `savePhotoTour()` (`:1321`).
- **Run-complete / lifetime-complete** — 10/10 this run (500-pt challenge,
  `:1266`, `chalDone` once/run `:1355-1357`) vs lifetime set full (★ latch
  `cosmeticUnlocked`, `:1316-1318`, once ever). Independent events; both can
  coincide on one stamp.
- **Lifetime-new vs run-repeat** — a stamp new to `photoLife.visited` vs a
  spot already banked lifetime, stamped again this run. Today identical;
  the moment must distinguish them.
- **Anti-cheese gate** — `state.mode==='play' && !state.survival &&
  !compare.active` (`:1310`), called from the play update (`:6477`).
  Everything in this design is downstream of it; nothing new may stamp.

## Current stamp-flow audit (`web/game.js` @ `80d325f` + batch1)

| Stage | Behaviour | Lines |
|---|---|---|
| Stations | `PHOTO_SPOTS` imported; `{n,name,x,y,yaw,face,shoot}`, no slug/radius per spot | `:19`; `web/photo_spots.js:3-14` |
| Gate + distance | Play-only, non-survival, non-compare; `hypot(player−s) ≤ 25`; one stamp/frame (`break`) | `:1285`, `:1309-1313`, `:1334`; caller `:6477` |
| Bank | Per-run add, lifetime push-if-new, ★ latch check, `savePhotoTour()` immediately (crash-safe), then `chalSet` | `:1314-1323` |
| Completion side-effects | `award(500,…)` once/run (toast + `sound('point')` + combo/log), Victory emote or `pendingVictory` queued for first clean grounded frame | `:1355-1364`, `:5390-5399` |
| Earn feedback today | Cross-run ★ toast 3.5 s; else stamp toast 3 s (`press C`); run-complete: stamp toast suppressed, award toast wins. **No sound call in the stamp function** | `:1329-1333` |
| Approach cue today | `#spot-hint` arrow + `NNN m · Photo spot k · run/10` for nearest spot **unvisited this run** (lifetime state ignored — a lifetime-banked spot still pulls the arrow next run); hidden in photo mode; 12 px | `:5512-5533`; `index.html:26-30`; hide `:4186` |
| Toast mechanics | Single `#toast` element, overwrite-on-call, `messageTimer` fade; centre-screen at `top:26%`, 17 px; hidden in photo mode | `:5371-5375`, `:5564-5568`; `index.html:35-38`; hide `:4188` |
| Compare teaching | `#cmp-info` suffix `✓ stamped` / `not stamped — ride here to stamp` (lifetime); compare teleports + pauses, so never stamps | `:2819-2821` |
| Progress surfaces | Pause challenge row `★ ✓ n/10 · best` (`:1342-1344`); results `Photo Tour n/10` fragment when unfinished (`:77-78`); probe `__rsw.photoTour()` (`:5361`) | as cited |
| Hardcoded totals | `10` literal in challenge label/target (`:1266`) and stamp toast (`:1333`); ★ latch derives from `PHOTO_SPOTS.length` (`:1317`) | album lane S3 owns the fix |

## Moment design spec

### Principles

1. **Save first, celebrate second.** Keep the bank ordering (`:1321` before
   any feedback): a crash mid-ceremony loses the banner, never the stamp.
2. **One banner, explicit precedence.** Replace the overlapping toasts at
   `:1331-1333` + `award()`'s (`:5397`) implicit race with a single choice
   at the stamp site, highest applicable wins:
   lifetime-★ + run-complete > run-complete > lifetime-★ (cross-run) >
   lifetime-new > run-repeat. Duration scales with tier (2.5 s → 4.5 s).
3. **Visual always, sound bonus.** Banner carries the moment alone;
   `sound()` is already guarded (`!audio` return `:5736`, try/catch
   `:5794-5796`, M-mute master) — muted/silent devices degrade silently,
   per the game-wide rule that audio is always optional.
4. **No new stamp sources.** Approach cues, rings, banners, sounds, and the
   album's Ride-here (compare) are render/feedback only. The gate at
   `:1310` does not move, gain conditions, or gain callers.

### Beat 1 — Approach (detection-radius feedback)

Reuse the computed nearest-unvisited-this-run spot in `updateHud`
(`:5512-5518`); add threshold states to `#spot-hint` only:

| Distance to target spot | Hint state | Copy (touch-first, ≤390 px) |
|---|---|---|
| >75 m | today: arrow + distance (unchanged) | `NNN m · Photo spot k · run n/10` |
| 25–75 m (**approach zone**) | accent colour + arrow stops pulsing distance-only; name appears | `NN m · <short name> · ride in to stamp` |
| ≤25 m | never rendered — stamp fires same frame (`:1313`); the earn banner is the inside-state | — |

- Edge-trigger, don't per-frame: style/copy change on zone entry only
  (compare `near` spot id + zone vs previous frame — two locals beside
  `updateHud`'s existing computation). No approach sound in S (a tick on
  zone entry is an M knob — spam risk at car speed, see Risks).
- Target selection stays per-run (matches today's arrow); the earn banner
  is where lifetime state gets named. (Lifetime-aware targeting — prefer
  lifetime-unstamped spots — is an album-lane decision, out of scope here;
  changing the target would change the moment's meaning mid-tour.)
- Photo mode: `#spot-hint` is hidden there (`:4186`). In S, accept and
  document it (approach cue is a riding cue); the earn banner exemption
  below is what protects the framing moment.

### Beat 2 — Earn (stamp ceremony)

Fired from inside the existing stamp branch, after `savePhotoTour()`
(`:1321`) and after `chalSet` (`:1323`, so `justCompleted` at `:1324` is
known). One banner + one sound + progress, tiered:

| Tier | Condition (all already computed `:1314-1324`) | Banner copy | Sound (existing synth) | Duration |
|---|---|---|---|---|
| Run-repeat | spot already in lifetime `visited` before this stamp | `✓ <short name> · this run n/10` | `sound('stamp')` | 2.5 s |
| Lifetime-new | first lifetime bank for this spot | `✓ <short name> stamped! · Lifetime x/10 · this run n/10` | `sound('stamp')` | 3 s |
| Lifetime-★ (cross-run) | `starJustEarned && !justCompleted` (`:1331`) | `★ Photo Tourist — all 10 lifetime stamps!` (total derived, post-album-S3) | `sound('fanfare')` | 4.5 s |
| Run-complete | `justCompleted` (`:1324`) | award toast stands (`Challenge ✓ Photo Tour… +500×mult`, `:5397`) — banner adds progress line only if not overwritten (see Risks 1) | `award`'s `sound('point')` (`:5398`) + Victory emote (`:1361-1364`, unchanged) | award default |
| Both completes | `justCompleted && starJustEarned` | `★ Photo Tour complete! · Lifetime 10/10 + run 10/10` prepended to award line | `sound('stamp')` then award's `point` — a deliberate two-step cascade, documented here so it isn't "fixed" as a double-fire | longest |

- **Sound kinds are table entries, nothing more.** Add to `notes`
  (`:5765-5777`): `stamp: [[587,0.08],[880,0.10]]` (triangle path —
  non-`saw` kinds already route there, `:5764,5783`; pitches distinct from
  `point`'s 880/1320 so earn ≠ award by ear) and
  `fanfare: [[523,0.09],[659,0.09],[784,0.09],[1046,0.16]]` (cf. `start`
  arpeggio `:5769`). One `sound('stamp')` call at the stamp site closes
  the audio lane's silent knob; respect existing M-mute — no new toggle.
- **Progress is in the banner, both layers labelled** (`Lifetime x/10 ·
  this run n/10`, denominator `PHOTO_SPOTS.length`) — kills today's
  run-only count (`:1333`) and the lifetime/run conflation the album
  lane flags. Pips (10-segment) live in M (below), not S.
- **Copy drops the keyboard.** No `press C` (`:1333`): touch instruction
  is either absent (compare/album entry points teach it — photomode S2/S3,
  album S1) or context-aware (`Tap II → Photo spots`). Spot **name**, not
  number, leads; numbers stay as the disambiguator (`✓ Spot 7 · US-72…`)
  because `face`/`shoot` briefs are long (`web/photo_spots.js:12-13`).
  A short-name field is an M/data question — S uses `name` truncated by
  CSS `max-width:80vw` already on `#toast` (`index.html:36`).
- **Photo-mode visibility (M, required for the framing case):** give the
  ceremony its own element (below) or exempt the stamp toast from the
  photo hide-list (`:4188`). Until then, S's accepted limit — stated in
  the slice — is that a photo-mode ride-in earns silently-but-banked.
  Do not stamp-block photo mode to fix this; that changes the gate.

### Beat 3 — Complete (escalation)

- **Run-complete** already has a ceremony: `award` 500×combo into the
  trick log + Victory emote queued (`:1355-1364`). The moment design adds
  only: precedence (award line wins, stamp toast suppressed — as today,
  but now by explicit tier above, not overwrite accident) and the
  cascade sound when ★ coincides. Victory must stay completion-only —
  firing it per stamp would fight manual/grind/air frames (`:1358-1360`
  comment) and cheapen the beat.
- **Lifetime-★** is the escalation ceiling: longest banner, unique
  `fanfare`, ★ copy. It fires once ever (`cosmeticUnlocked` latch
  `:1317-1319`) — the banner says so (`all 10 lifetime stamps`), so a
  second run completing 10/10 correctly gets the smaller run-complete
  beat only.
- **Results/pause echo (no new work):** the moment's numbers already land
  on the Pause row (`:1342-1344`) and results fragment (`:77-78`). Album
  header (album lane) is the retrospective surface; this design's banner
  is the live one. Do not duplicate a viewer here.

### Anti-cheese preservation (explicit)

Gate (`:1310`), caller (`:6477`), radius (`:1285`), one-per-frame
(`:1334`), and bank-before-feedback ordering unchanged. Compare still
teleports+pauses and stamps nothing (banner suffix `:2821` teaches it);
`saveShot` still stamps nothing (album lane shot-join keeps this);
survival still excluded. Approach hint is computed in `updateHud` for
display — it must never call the stamp path, write `photoLife`, or be
cited as earn evidence. Headless probe-teleports inside `play` still
stamp (known test affordance, base spec §6) — proofs below therefore end
with a real ride-in leg on device.

## Top risks

1. **Single-slot toast races.** `#toast` overwrites on every call
   (`:5371-5375`): a grind/manual/bail toast (`:5419`, `:6271`, `:6389`)
   within the banner window clobbers the ceremony; `award()` already
   overwrites same-frame (`:1323` before `:1333`). S mitigates by tier
   precedence + ordering; a true queue is M-and-only-if-needed. Watch:
   completing-stamp cascade reads as two toasts flickering if `award`
   fires after the stamp banner call — call order at the stamp site must
   emit exactly one banner string.
2. **Photo-mode hide vs framing earn.** `#toast`/`#spot-hint` hidden in
   photo mode (`:4186-4188`) while stamping continues — the player most
   likely to ride in deliberately (framing the shot) gets no beat.
   Exempting `#toast` reintroduces HUD text into "clean" shots
   (photomode lane's contract question); a separate exempt banner
   element is the M answer. S ships with the limit documented.
3. **Approach-zone timing at speed.** 75→25 m is <1 s in a car, ~5 s on
   skate. A fixed threshold that reads well skating may flash unreadably
   driving. Mitigation: zone entry is a persistent style state (not a
   transient toast), and copy stays short; speed-scaled thresholds are
   explicitly out of S.
4. **Silent/muted/private-mode degradation.** Sound must never be the
   only carrier (`:5736` guard, M-mute, iOS audio unlock on Play tap).
   Symmetrically, `savePhotoTour()` silently no-ops in private mode
   (`:1303-1305`) while the banner claims a banked stamp — pre-existing
   (album lane no-persist banner owns the honest copy); the ceremony
   must not promise persistence the store didn't confirm. Flagged, not
   fixed here.
5. **Lifetime/run conflation under banner pressure.** Two counts + ★ in
   one line at 390 px invites misreading; keep both labels explicit
   (`Lifetime`, `this run`) and derive totals (today's literal `10`,
   `:1266/:1333` — album S3). A pumped-up run-repeat banner that claims
   lifetime progress would be a lie the data already contradicts
   (`photoLife.visited` unchanged on repeat, `:1315`).
6. **Name length.** Spot names are sentences (`web/photo_spots.js:6,17`);
   banner-leading with full `name` overflows/truncates at 390×844.
   Lead with `Spot n · <name>` and let CSS clamp, or wait for a short
   field (album slug work) — decide in S review, don't invent names here.
7. **Probe-shaped proof.** `__rsw.photoTour()` (`:5361`) + in-play
   teleports make headless ceremonies easy to fake; every acceptance
   below ends in an unaided ride-in, and compare-teleport must produce
   *no* beat (the anti-cheese proof is the absence).

## Slices

### S — ceremony in the stamp branch (one file, shippable alone)

1. **Tiered banner + sound at `:1329-1333`:** compute `lifetimeNew`
   (spot ∉ lifetime set before `:1315` push — capture before push),
   pick the precedence tier, emit one toast with both labelled counts
   (denominator `PHOTO_SPOTS.length`), name-led, no `press C`.
   Add `sound('stamp')` (and `fanfare` on ★ tier) — two `notes` entries
   (`:5765-5777`) + calls. Run-complete keeps today's award-wins outcome
   via the tier table, not overwrite luck.
2. **Approach state in `updateHud` (`:5512-5533`):** ≤75 m zone class on
   `#spot-hint` (accent + `ride in to stamp` copy), edge-triggered by
   previous-frame spot/zone locals. Visual only; no new stamp path.
3. **CSS:** `.near` style for `#spot-hint` (`index.html:26-30` block);
   raise `#spot-hint` floor toward 13 px if the photomode copy slice
   hasn't (coordinate, don't duplicate).

Acceptance: ride-in (final ≥30 m unaided) earns tier-correct banner +
sound; 26 m pass earns nothing; compare/survival earn nothing; muted
earns visually; reload keeps the bank (existing behaviour, re-proven).

### M — visible in photo mode + progress you can see

4. **Dedicated ceremony banner element** exempt from `body.photo-mode`
   hide-list (`:4186-4188`, photomode lane coordination): stamp tier
   banners render there in photo mode, `#toast` elsewhere — or the
   element replaces `#toast` for stamps entirely. Includes the
   10-segment pips strip (lifetime filled/accent, this-run outline)
   inside the banner.
5. **World ring at lifetime-unstamped stations** (ground ring mesh,
   radius = `PHOTO_TOUR_RADIUS`): diegetic approach cue that survives
   photo mode; removes itself per-station as lifetime banks fill.
   Render-only — the gate still decides the stamp.
6. **Context-aware compare hint** in the lifetime-new tier only, touch
   vocabulary (`Tap II → Photo spots to compare`), gated on
   `(pointer: coarse)` if the photomode copy slice hasn't centralized it.

Acceptance: photo-mode ride-in shows banner+pips (canvas PNG stays
clean — DOM never enters `saveShot`); ring visible at 26 m, gone after
stamp+lifetime bank; approach zone readable at skate and car speed.

### L — only if players ask

7. **Album moment link:** banner gains a ≥44 px `View album` action once
   the album viewer ships (album lane) — the retrospective surface for
   the live beat. No viewer is built in this lane.
8. **Haptics:** guarded `navigator.vibrate(20)` on lifetime-new/★ tiers
   (phone-only, feature-detect, never load-bearing).
9. **Per-spot shoot brief in the banner** (`face`/`shoot`,
   `web/photo_spots.js:12-13`) on lifetime-new — turns the earn into
   "now frame it", joining the moment to `saveShot` without making the
   shot a stamp condition.

## Phone proof steps (390×844, touch-only; device Safari is acceptance)

Pre-seed: clear `rsw.photo.v1` + `rsw.challenges`. Screenshots per step;
zero console errors (HUD error line) throughout.

1. **Approach:** Free skate, ride toward spot 1 unaided. >75 m: plain
   arrow. ≤75 m: approach state (accent + `ride in to stamp`). Stop at
   26 m: **no stamp, no banner, no sound** (silent-miss fixed = visible
   non-miss). Screenshot both states.
2. **Earn (lifetime-new):** ride ≤25 m unaided → banner
   `Lifetime 1/10 · this run 1/10` naming the spot + `stamp` chime
   (device sound on) → Pause row `1/10` → reload page → bank intact
   (`rsw.photo.v1.visited=[1]`, album/pause agree).
3. **Run-repeat quiet:** new run, ride to spot 1 again → banner tier is
   run-repeat (`this run 1/10`, no Lifetime claim), chime present,
   lifetime count unchanged at 1/10.
4. **Anti-cheese:** from play, open Photo spots (compare) at spot 2 →
   teleport there → exit compare → **no banner, no sound, no stamp**;
   `#cmp-info` said `not stamped — ride here to stamp`. Survival:
   ride to a spot → nothing (no approach state either).
5. **Photo-mode framing (M4):** enter photo mode, ride into an
   unstamped spot while framing → ceremony banner/pips visible despite
   photo hide; `saveShot` PNG contains neither banner nor hint.
6. **Run-complete:** seed run state 9/10 this run (probe ok for seeding,
   final stamp unaided ride-in) → award line + `point` + Victory emote,
   exactly once; re-crossing stamped spots pays nothing.
7. **Lifetime-★ cross-run:** seed lifetime 9/10, `tourRuns:0` → ride
   the last spot in a fresh run → ★ tier banner (4.5 s) + `fanfare`
   wins over the plain stamp tier; next run's same-spot stamp is
   run-repeat tier (★ never re-fires).
8. **Muted/degraded:** M-mute (or autoplay-blocked fresh load) → repeat
   step 2 visually: banner identical, no error, no console noise.
9. **Labels:** VoiceOver/TalkBack announces banner text incl. both
   counts and ★; no `(C)`/`press C` vocabulary anywhere in the moment.

Skipped: live-device/browser proof (CLOUD/LIGHT) — all runtime claims
code-traced; line numbers will drift, re-grep `photoTourStampCheck`,
`PHOTO_TOUR_RADIUS`, `notes` before implementing S.
