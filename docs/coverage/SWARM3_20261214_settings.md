# SWARM3 2026-12-14 — User settings + quality architecture (proposal only)

Scope: design only, cloud/light. No browser, no GLB parse, no code edits.
Sources: `SWARM_20261214_perf.md`, `SWARM2_20261214_perf_spike.md` §4,
`SWARM2_20261214_visuals_s1.md` §1 governor trips, `web/game.js` /
`index.html` at HEAD `9a35bbd`. Labels: **[C]** code-evident today,
**[T]** proposed threshold/value awaiting boss ratification.

## Verdict: **CONCERNS — approve a small user-settings slice (Option B); do not add FOV/full-granular controls yet**

Today there is exactly one quality mechanism: a console-only auto-governor
that accepts 28–59 fps forever. That leaves the device that matters most
(Safari phone) with no agency when Auto's starting point is wrong, no way
to force shadows off, and no remedy at all for camera-feel complaints.
Recommended: **Auto stays the default; Low/Med/High become user-owned
presets with two independent overrides (shadows, pixel-ratio cap) and one
comfort control (camera sensitivity), persisted in `localStorage`.**
FOV offset is deferred to a later slice (three writers today, photo-mode
exemption). Governor *thresholds* do not change in this slice — settings
and retune land separately so phone reads stay attributable.

Options considered: **A** Auto-only retuned (simplest; no escape hatch on
a misclassified phone, sensitivity stays hardcoded) — rejected.
**B** Presets + shadow/PR overrides + sensitivity (recommended; bounded
surface, every control maps to a real runtime knob) — chosen.
**C** Full granular sliders for everything (AA, shadow size/type, fog,
instancing cells…) — rejected: invalid combinations, support burden,
several knobs are boot-time-only or unmeasured on phone.

## Glossary (6 terms)

- **Device tier** — boot-time class (phone / tablet-ish / desktop) used
  only to pick Auto's *starting* preset. Never a brand/model blocklist.
- **Capability detection** — reading honest signals (`pointer: coarse`,
  DPR, screen CSS size, cores, live fps) instead of sniffing UA strings;
  signals Safari withholds count as "unknown", never as "low".
- **Quality preset** — named bundle (Auto/Low/Med/High) mapping to
  pixel-ratio cap + shadow state; AA rides along at boot only.
- **Governor** — the existing runtime stepper (`tickGovernor`) that
  degrades Auto when fps stays low. In explicit presets it stands down.
- **Pixel-ratio cap** — ceiling on `renderer.setPixelRatio` vs device DPR;
  fill cost scales with its square, so it is the cheapest big lever.
- **Boot-time vs runtime knob** — AA is fixed at renderer creation;
  pixel ratio, shadows, sensitivity apply live. UI must say so.

## 1. Current governor audit [C]

| # | Fact | Evidence |
|---|---|---|
| 1 | Boot is one-size: AA on, PR cap 1.5 coarse / 2 fine (×DPR), PCFSoft shadows, sun map 1024² ±48 m | `game.js:258-261`, `:300-306` |
| 2 | Only capability signal in the game is `pointer: coarse`. No cores/memory/GPU/screen-tier reads exist (grep: zero `navigator.` queries) | `:259` |
| 3 | Governor: `fpsEma < 28` accumulated 4 s wall-clock → step PR `[init,1.5,1.25,1]`, shadows off only after the PR floor; ≥8 s to relief, 28–59 fps accepted indefinitely | `:2202-2223`, steps `:2181-2189` |
| 4 | Governor is invisible on phone: logs to console only (`:2215-2221`); HUD fps is a 0.95 EMA that hides hitches | `:2215-2221`, `:6909` |
| 5 | Restore path fights any future user pref: `resetGovernor()` unconditionally re-enables shadows + top PR step, and vehicles trigger it | `:2191-2200` (shadow `:2198`), called on `setVeh` `:3932` |
| 6 | Cached-step trap: `govPrSteps` is computed once from init PR (`:2182-2186`); a lowered user cap would be ignored until reload unless invalidated | `:2179-2189` |
| 7 | No user settings surface exists: pause panel is vehicles/emotes/extras/photo/credits only; zero `?quality=`/`?pr=` boot switch | `index.html:166-204` |
| 8 | Camera sensitivity is hardcoded (yaw 0.005, pitch 0.0032) | `:4126-4127`, state `:4083` |
| 9 | FOV is per-vehicle (`VEH` `:196-223`, init `:268`) plus speed bump +5/+10 (`:6660-6664`); overwritten on vehicle change (`:3959`); photo mode forces 75 (`:2813`) | as cited |
| 10 | Persistence house pattern exists and is private-mode-safe | `rsw.best` `:120-135`; `rsw.rider` `:934-942` |

Interaction with S1 (visuals lane): if GLB casters ship, governor trips
are the rollback signal (`SWARM2_…_visuals_s1.md` T1–T4). A user
shadow-off must read identically to a governor trip there — same
`sun.castShadow=false` end state, blob fallback if shipped — so the
settings layer must not invent a second shadow path.

## 2. Proposed settings surface [T]

**Placement:** new "Display & look" section in the existing pause panel
(`index.html:166-204`). It is already the phone-safe overlay (46 px+
buttons, `.panel button` `:91`); title screen stays clean. No new screen.

| Control | Values | Applies | Notes |
|---|---|---|---|
| Quality | **Auto** (default) / Low / Med / High | PR + shadows live; AA next load | Segmented row; Auto = tier start + governor |
| Shadows | On / Off (toggle) | Live | Overrides preset + governor; sticky across vehicle change (fixes audit #5 for manual) |
| Pixel-ratio cap | 1.0 / 1.25 / 1.5 / Device | Live | Independent override; effective PR = min(preset, cap, DPR) |
| Camera sensitivity | 0.5× / 0.75× / 1× / 1.5× | Live | Multiplier on `:4126-4127` constants; pinch zoom untouched (`:4109`) |
| *(deferred)* FOV offset | −6° / 0 / +6° | Live | M-slice: must-thread `setVeh` `:3959` + speed FOV `:6660`, exempt photo 75 `:2813` |

Preset bundles [T] (anchored to prior lanes' phone preset):

| Preset | PR cap | Shadows | AA (boot) | Shadow map |
|---|---|---|---|---|
| Low | 1.0 | Off | off | — |
| Med | 1.25 | On (512² PCF) | off on coarse, on fine | 512 |
| High | min(DPR,2) | On (1024² PCFSoft) | on | 1024 |
| Auto | tier start (phone→Med, desktop→High), governor steps down only | tier/governor | tier | tier |

**Precedence (the architecture in one paragraph):** stored settings are
read *before* renderer creation (`:258`) so AA/tier are boot-correct;
runtime effective state resolves as user-override > explicit preset >
Auto tier/governor. Explicit Low/Med/High disable `tickGovernor`
entirely (user owns the consequence — no surprise stepping, no
"#5 resurrects my shadows" bug); Auto keeps today's stepper and restore
semantics. Any settings change that lowers PR must invalidate cached
`govPrSteps` (audit #6) and re-run `resize()` (`:314-322`) so canvas
size follows. Governor trigger stays `<28 fps / 4 s` in this slice [T];
the `<50 fps / 3 s` retune proposed in prior lanes is its own slice
after the phone discriminator, per `SWARM2_…_perf_spike.md` §5.

**Device tiers for Auto's start [T]** — signals in order, all
UA-free: (1) `pointer:coarse` + small CSS screen (≤480 px wide) →
phone → start Med; (2) coarse + larger → start Med (conservative:
Safari tab-kill risk on the 41 MB GLB outweighs); (3) fine pointer →
High. `navigator.hardwareConcurrency`/`deviceMemory` are advisory
only — Safari/iOS omits or caps them, so absence never demotes a tier;
the live governor is the real capability detector. Tier decides the
*starting point only*; every tier can override in the panel, which is
what makes a wrong guess cheap and reversible.

**Persistence:** one key, house pattern — `localStorage['rsw.settings.v1']`
= JSON `{quality, shadowsOff, prCap, camSens}` (version suffix matches
`rsw.photo.v1` `:1289`). Load/save wrapped in try/catch exactly like
`rsw.rider` (`:934-942`): private-mode Safari falls back to in-memory
defaults for the session, never throws. Every field validated/clamped
on load (unknown quality → Auto, sens clamped 0.5–1.5, PR cap ∈
{1,1.25,1.5,2}) — a corrupt/hand-edited value degrades to defaults, not
a broken boot. Changing AA-affecting quality shows "applies next load"
on the panel row (honest boot-time-knob labelling, glossary above).

**Effective-state readout:** one read-only line in the panel —
`Auto → Med · PR 1.25 · shadows on` — because today governor state is
console-only (audit #4). This doubles as the owner's phone diagnostic
until the persisted HUD diagnostics from prior lanes land.

## 3. Slices

| Slice | Work | Owner |
|---|---|---|
| **S — settings surface + wiring** | Load/save `rsw.settings.v1`; read before `:258`; pause-panel controls (Quality/Shadows/PR cap/Sensitivity); preset application (PR/shadow live, AA at boot); governor stands down in explicit presets, respects sticky shadows-off, `govPrSteps` invalidated on change; panel effective-state line. Thresholds unchanged | engine-programmer |
| **M — tier polish + FOV** | Auto tier from capability signals (§2); FOV offset threaded through `:3959`+`:6660`, photo exempt; one-time "was slow — try Low?" toast after a governor trip in Auto | engine-programmer (+boss ratifies tier edges) |
| **L — asset-side quality** | Per-preset shadow-map resize at runtime, LOD tiers, KTX2/streaming — sequenced by the merge spike (`SWARM2_…_perf_spike.md` §2–3), *not* by this doc | technical-artist |

## 4. Phone proof bar (unchanged bar, new checks) [T]

Owner's real phone, Safari, portrait ~390×844, cold load, fixed downtown
route; HUD fps at 10 s/30 s/60 s; pass = median ≥50 fps, no downward
trend in last 30 s (bar from `SWARM_20261214_perf.md:102-107`).
Settings-specific additions, each preset (Low/Med/High/Auto):

1. Crowded route at each preset; Auto must show a governor step in the
   panel readout on a slow stretch, explicit presets must not step.
2. Shadows Off → change vehicle → shadows stay off (audit #5 regression).
3. PR cap 1.0 on High → canvas visibly softer, fps step recorded;
   reload → all four settings persist (and in private mode: session-only,
   no throw, defaults next visit).
4. Sensitivity 0.5×/1.5× drag feels: yaw/pitch scale, pinch zoom unchanged.
5. AA: High→Low quality change does not alter AA until reload — panel
   says so, reload proves it.

Headless/software fps is never acceptance. If Med-on-phone still misses
the bar, that is the discriminator result (CPU/draw-bound) routing work
to the merge/LOD lane — settings cannot fix submission cost, and this
slice must not be judged as if it could.

Skipped / not checked: no browser, no GLB parse, no phone measurement,
no read of `web/daynight.js` apply paths beyond prior-lane citations —
so tier signal values (512² PCF legibility, PR-cap visual cost) remain
[T] until the §4 phone runs. This is your call — you understand your
vision best; the slice above is the smallest surface that gives the
phone an escape hatch without destabilising Auto.
