# SWARM3 — Forbidden-write grep test for the `showStationAt()` display-only contract

Date: 2026-12-14 · Junction `rogersville-world` only · Game HEAD `726782d`
(verified at authoring start: `git rev-parse HEAD` =
`726782d9a734a597b7b73607b2a7d6f44e28b7a4`). **Spec only — no browser,
no code edits; all snippets NOT applied.** Line citations below are at
`726782d` as briefed; during authoring HEAD advanced to `52dbde2`
(guard-census probe, +7 inert lines above `compareSpot()` — helper
still absent, guard-block content verified byte-present there too).
The specced test is content-based (extractor + `GUARD_BLOCK` literal),
so the shift does not affect it; only these citations drift.
Parent lane: `SWARM3_20261214_showstation.md` (helper contract + T1–T11),
`SWARM3_20261214_cmpadvance.md` (invariants I1–I9),
`SWARM3_20261214_cmpchrome.md` §3–4 (bar / `body.cmp-mode` / L caption).

## Verdict

**GO as a two-layer proof; NO-GO for grep alone, and NO-GO for landing
this test without the S extraction.** At HEAD `726782d` the helper does
not exist (`showStationAt` / `compareStep` / `cmp-mode`: **0 hits** in
`web/game.js`, verified by count), so the specced test correctly **fails
red today** with a `[missing]` message — it must land in the same slice
as the extraction, not before. Once S lands, proof of the display-only
contract = (1) static: Python test extracts `showStationAt` /
`compareSpot` bodies from `web/game.js`, asserts **zero** forbidden-write
patterns in the helper (comment-blanked scan view), asserts the entry
guard block is **byte-present** in `compareSpot()` before the helper
call, and asserts the call-site census funnels through guarded callers;
**plus** (2) runtime: the T1–T11 traverse (§Runtime proof) with mid-step
snapshots. Neither layer alone suffices: grep cannot see aliased or
dynamically-built writes (`const c = compare; c.saved = …`,
`compare['sav'+'ed']`), and the traverse cannot read `compare.saved` /
`compare.origin` mid-step (they are not exposed on `window.__rsw` at
HEAD — only `photoTour()` at `web/game.js:5389` is), so those two are
asserted indirectly at exit (pose restore + origin screen reopen).

## Glossary (6)

| Term | Meaning here |
|---|---|
| Helper body | `function showStationAt(pos) { … }` in `web/game.js` (S slice; absent at HEAD) — the only body scanned for forbidden writes |
| Guard block | `web/game.js:2799-2821` entry refusals + `!compare.active` save + force-paused + screens; must stay byte-present in `compareSpot()` |
| Scan view | Helper body with `//` and `/*…*/` comment text blanked (length/line-preserving) before regex matching — kills false positives from the contract header comment itself |
| Funnel | `leaveCompare()` (`:2771-2793`, sole `compare.active=false` at `:2773`) reached via `resumeGame()` `:6017-6035`, `startRun` `:5866`, `quitToTitle` `:6042` |
| Stamp state | `photoLife` (lifetime) + `photoRunVisited` (per-run) + persisted `rsw.photo.v1`; the helper may *read* `photoLife.visited.includes(spot.n)` (`:2838`) only |
| Census | Count of `showStationAt(` occurrences in `web/game.js`: 1 definition + 1 call in `compareSpot()` (+1 in `compareStep()` from M on) — any other caller bypasses the guards |

## Guard-site audit (HEAD `726782d`, grep/read-verified)

Every forbidden group below already has exactly one legitimate home.
The test asserts the helper contains none of them; the failure message
points back at these sites.

| Group | Legitimate home (must stay OUT of helper) | Evidence |
|---|---|---|
| `saved` | Written once, first entry only, under `if (!compare.active)`; cleared only in funnel | Init `:2766`; write `compare.saved = {x,y,h}` `:2804` under guard `:2803`; clear `:2781`; reads `:2775-2778` |
| `origin` | Same guard; cleared in funnel; read by `resumeGame` **before** funnel | Write `compare.origin = state.mode` `:2807`; clear `:2774`; capture `const cmpOrigin = compare.active ? compare.origin : null` `:6022` before `leaveCompare()` `:6023` |
| `state.mode` | Force-paused at entry only; exit routing in `resumeGame` | `:2809-2816` (play/title/over → `paused`); exits `:6025`, `:6032`. Helper/step must never write it (a `mode='play'` write wakes the dead `update()` exit `:6220`, cmpadvance I5) |
| screens | Entry block, every entry (idempotent on advance) | `overScreen.classList.remove('open')` `:2815`; `pauseBtn.hidden = false` `:2819`; `titleScreen…remove` `:2820`; `pauseScreen…remove` `:2821`. IDs: `pause-btn`/`title`/`pause`/`over` (`web/game.js:35-38`) |
| body-class | `document.body.classList` toggles live in mode owners, never in compare display | `build-mode` add `:5180` / remove `:5191`; `photo-mode` toggle `:5344`; `survival-mode` toggle `:5833` / remove `:6046`. **`cmp-mode` (L spec) has 0 hits at HEAD** — cmpchrome §3 puts add in entry block, remove only in `leaveCompare()` |
| stamp | Own-motion proximity in play only; triple gate, one per frame | Gate `mode==='play' && !survival && !compare.active` `:1310`; writes `photoRunVisited.add` `:1314`, `photoLife.visited.push` `:1315`, `cosmeticUnlocked = true` `:1318`, `tourRuns += 1` `:1326`, `savePhotoTour()` `:1321,1327` → `localStorage.setItem('rsw.photo.v1',…)` `:1303-1305`; per-run reset `:1372`; load rebind `:1296`. Helper's only stamp contact is the read at `:2838` |
| funnel | Exit only via `resumeGame()` (bar ✕ / II / `P` / `Esc`); never via helper/step | `leaveCompare()` def `:2771-2793`; sole `active=false` `:2773`; callers `resumeGame` `:6023`, `startRun` `:5866`, `quitToTitle` `:6042`. Helper sets `active = true` only |

Also verified: entry refusals precede **any** mutation — `loading`
return `:2799`, `buildMode` toast+return `:2800`, both before the save
block `:2803-2808`. State init `:2766`:
`const compare = {active:false, index:0, spot:PHOTO_SPOTS[0], saved:null, origin:null}`.
`web/game.js` is uniformly CRLF at HEAD (7063 CRLF, 0 LF-only lines,
count-verified) — the test normalises before the byte-present check.

## Test spec (diff-ready, NOT applied)

### Where it lives

New file **`tests/test_showstation_forbidwrite.py`**, landing **with the
S slice** (extraction + test in one commit; test-alone turns the suite
red by design). Conventions followed: plain `test_*` functions and
`@pytest.mark.parametrize` as in `tests/test_player_transport.py:36`;
repo root via `Path(__file__).resolve().parents[1]` as in
`tests/test_data_files.py:4`; no Blender, no new deps (`re`, `pathlib`,
`pytest` only — `pyproject.toml:6-8` already wires `testpaths`).
Run: `python -m pytest tests/test_showstation_forbidwrite.py -q`, then
full `python -m pytest tests -q` at slice end.

### Extraction rules (the part that must not be hand-waved)

1. **Locate** `^function NAME\s*\([^)]*\)\s*\{` (functions are column-0
   in `game.js`: `compareSpot` `:2798`, `leaveCompare` `:2771`). Missing
   ⇒ hard assert failure, never skip — a skip would pass vacuously
   before S. An arrow-function refactor (`const showStationAt = pos =>`)
   fails `[missing]` on purpose: update the extractor in that diff.
2. **Brace-match** from the opening brace with a scanner that skips
   string literals (`'…'`, `"…"`, `` `…` ``, backslash escapes) and
   comments. Known limit (documented, runtime is the backstop): a regex
   literal containing `{`/`}`/`//` inside the helper would break the
   match — the proposed helper (showstation §S) contains none.
3. **Scan view** = body with comment characters replaced by spaces
   (newlines and length preserved, so offsets/line numbers stay true).
   Strings stay intact: patterns below are write/call-shaped, so caption
   prose (`'not stamped — ride here to stamp'`) cannot match them, while
   bracket writes (`state['mode'] = …`) still can. This is what makes
   the spec's own header comment (`// NEVER writes compare.saved/origin…`)
   harmless — a raw hand-grep would false-positive on it.
4. **Non-vacuity**: assert exactly one definition and that the body does
   display work (`PHOTO_SPOTS[`, `compare.spot =`, `compare.active = true`).
   Grep-zero on an empty/renamed body proves nothing.

### Forbidden patterns (zero matches in helper scan view)

| Group | Patterns (regex, applied to scan view) | Allowed read that must NOT trip it |
|---|---|---|
| `saved/origin` | `\bcompare\s*\.\s*(?:saved\|origin)\b` (any mention — reads included, alias risk); `\.\s*(?:saved\|origin)\s*(?:\.\s*\w+\|\[[^\]]*\])*\s*(?:[+\-*/]?=\|\+\+\|--)` (any object's write) | none in helper |
| `state.mode` | `\bstate\s*(?:\.\s*mode\|\[\s*['\"]mode['\"]\s*\])\s*(?:[+\-*/]?=\|\+\+\|--)`; `\.\s*mode\s*(?:[+\-*/]?=\|\+\+\|--)` | `state.survival` read (`:2837`) — different property, never matches |
| `screens` | `\b(?:titleScreen\|pauseScreen\|overScreen\|pauseBtn)\b`; `\.classList\s*\.\s*(?:add\|remove\|toggle\|replace)\s*\(`; `\.\s*hidden\s*(?:[+\-*/]?=\|\+\+|--)` | `info.style.display = 'block'` (`:2839`) — style, not class/hidden |
| `body-class` | `\bdocument\s*\.\s*body\b` (any mention) | `document.getElementById('cmp-info')`, `document.createElement('span')` (L caption) |
| `stamp` | `photoLife` writes: `\bphotoLife\s*\.\s*\w+\s*(?:[+\-*/]?=\|\+\+\|--)`; visited mutators `\bphotoLife\.visited\s*\.\s*(?:push\|pop\|shift\|unshift\|splice\|sort\|reverse\|fill\|copyWithin)\s*\(`; index write `\bphotoLife\.visited\s*\[[^\]]*\]\s*=`; rebind `\bphotoLife\s*=(?![=>])`; `Object.assign\s*\(\s*photoLife\b`; `photoRunVisited` mutators `\bphotoRunVisited\s*\.\s*(?:add\|delete\|clear)\s*\(` + `\bphotoRunVisited\s*=(?![=>])`; calls `\b(?:photoTourStampCheck\|savePhotoTour)\s*\(`; storage `\blocalStorage\s*\.\s*(?:setItem\|removeItem)\s*\(` | `photoLife.visited.includes(spot.n)` (`:2838`, cmpchrome `:219`) — read-only, no `=`/mutator follows the property name |
| `funnel` | `\b(?:leaveCompare\|resumeGame\|startRun\|quitToTitle\|finishRun)\s*\(`; `\bcompare\s*\.\s*active\s*=(?![=>])\s*false\b` | `compare.active = true` (the one legal active write) |
| `extend` (showstation contract `:114`, cheap hardening) | `\bcamReady\s*(?:[+\-*/]?=\|\+\+|--)`; `\bcamLook\s*\.\s*(?:pitch\|zoom)\s*(?:[+\-*/]?=\|\+\+|--)`; `\brigs\s*\[`; `\b(?:eval\|Function)\s*\(` | `camLook.yaw = 0`, `camera.fov = 75` |

Residual blind spots (state them in the test docstring; runtime covers):
aliased writes (`const c = compare`), string-concatenated keys
(`compare['sav'+'ed']` — note `state['mode']` literal IS caught above),
destructuring assignment. The `extend` row covers the obvious dynamic
escape hatches.

### Example test (NOT applied)

```python
import re
from pathlib import Path

import pytest

GAME_JS = Path(__file__).resolve().parents[1] / "web" / "game.js"  # cf. tests/test_data_files.py:4

# web/game.js:2799-2821 at HEAD 726782d, CRLF-normalised. L slice extends
# this literal atomically with its entry-block lines (see Slice order).
GUARD_BLOCK = """  if (state.mode === 'loading') return;
  if (buildMode) { toast('Exit build mode for photo spots', 1.7); return; }
  // Save the ride pose on FIRST entry only — advancing stations while already
  // comparing must not overwrite it with a station pose.
  if (!compare.active) {
    compare.saved = { x: player.x, y: player.y, h: player.h };
    // Bug-sweep F2/F3: remember where compare was entered from. resumeGame
    // returns there instead of always entering play.
    compare.origin = state.mode;
  }
  if (state.mode === 'play') {
    state.mode = 'paused';
  } else if (state.mode === 'title') {
    state.mode = 'paused';
  } else if (state.mode === 'over') {
    state.mode = 'paused';
    overScreen.classList.remove('open');
  }
  // The pause button is the touch exit from compare; show it on every entry
  // path (entering from pause left it hidden - playthrough QA audit).
  pauseBtn.hidden = false;
  titleScreen.classList.remove('open');
  pauseScreen.classList.remove('open');"""

FORBIDDEN = {
    "saved/origin": [r"\bcompare\s*\.\s*(?:saved|origin)\b",
                     r"\.\s*(?:saved|origin)\s*(?:\.\s*\w+|\[[^\]]*\])*\s*(?:[+\-*/]?=|\+\+|--)"],
    "state.mode": [r"\bstate\s*(?:\.\s*mode|\[\s*['\"]mode['\"]\s*\])\s*(?:[+\-*/]?=|\+\+|--)",
                   r"\.\s*mode\s*(?:[+\-*/]?=|\+\+|--)"],
    "screens": [r"\b(?:titleScreen|pauseScreen|overScreen|pauseBtn)\b",
                r"\.classList\s*\.\s*(?:add|remove|toggle|replace)\s*\(",
                r"\.\s*hidden\s*(?:[+\-*/]?=|\+\+|--)"],
    "body-class": [r"\bdocument\s*\.\s*body\b"],
    "stamp": [r"\bphotoLife\s*\.\s*\w+\s*(?:[+\-*/]?=|\+\+|--)",
              r"\bphotoLife\.visited\s*\.\s*(?:push|pop|shift|unshift|splice|sort|reverse|fill|copyWithin)\s*\(",
              r"\bphotoLife\.visited\s*\[[^\]]*\]\s*=",
              r"\bphotoLife\s*=(?![=>])",
              r"\bObject\.assign\s*\(\s*photoLife\b",
              r"\bphotoRunVisited\s*\.\s*(?:add|delete|clear)\s*\(",
              r"\bphotoRunVisited\s*=(?![=>])",
              r"\b(?:photoTourStampCheck|savePhotoTour)\s*\(",
              r"\blocalStorage\s*\.\s*(?:setItem|removeItem)\s*\("],
    "funnel": [r"\b(?:leaveCompare|resumeGame|startRun|quitToTitle|finishRun)\s*\(",
               r"\bcompare\s*\.\s*active\s*=(?![=>])\s*false\b"],
    "extend": [r"\bcamReady\s*(?:[+\-*/]?=|\+\+|--)",
               r"\bcamLook\s*\.\s*(?:pitch|zoom)\s*(?:[+\-*/]?=|\+\+|--)",
               r"\brigs\s*\[", r"\b(?:eval|Function)\s*\("],
}
HOME = {  # failure-message pointer back to the legitimate site
    "saved/origin": "entry guard web/game.js:2803-2808 (writes), funnel :2774,:2781 (clears)",
    "state.mode": "entry block :2809-2816; exit routing resumeGame :6025,:6032",
    "screens": "entry block :2815,:2819-2821 (ids :35-38); II swap belongs in funnel (L)",
    "body-class": "build :5180/:5191, photo :5344, survival :5833/:6046; cmp-mode (L) entry-add/funnel-remove only",
    "stamp": "reads via photoLife.visited.includes (:2838) allowed; writes photoTourStampCheck :1314-1327, persist :1303-1305",
    "funnel": "leaveCompare :2771 (sole active=false :2773); exits via resumeGame :6017, origin captured :6022 before :6023",
    "extend": "showstation contract: rig/camReady/camLook.pitch|zoom are funnel/camera-branch business (:2782-2790, :6620-6632)",
}


def _src():
    return GAME_JS.read_text(encoding="utf-8").replace("\r\n", "\n")


def _blank_comments(s):
    """Blank // and /* */ comment chars to spaces (keep \n and length)."""
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in "'\"`":
            j = i + 1
            while j < n:
                if s[j] == "\\":
                    j += 2
                    continue
                if s[j] == c:
                    break
                j += 1
            out.append(s[i:j + 1])
            i = j + 1
        elif c == "/" and s[i + 1:i + 2] == "/":
            j = s.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and s[i + 1:i + 2] == "*":
            j = s.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join("\n" if ch == "\n" else " " for ch in s[i:j]))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _body(src, name):
    """Return (raw body incl. braces, 1-based line of `function`)."""
    m = re.search(rf"^function {name}\s*\([^)]*\)\s*\{{", src, re.M)
    assert m, (f"FORBIDWRITE[missing] function {name}(...) not found in web/game.js — "
               "extraction not applied (at HEAD 726782d showStationAt does not exist)")
    code = _blank_comments(src)
    depth, i = 0, m.end() - 1
    while i < len(code):
        c = code[i]
        if c in "'\"`":
            i += 1
            while i < len(code):
                if code[i] == "\\":
                    i += 2
                    continue
                if code[i] == c:
                    break
                i += 1
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[m.end() - 1:i + 1], src.count("\n", 0, m.start()) + 1
        i += 1
    raise AssertionError(f"FORBIDWRITE[missing] unbalanced braces in function {name}()")


def _assert_clean(body, who):
    scan = _blank_comments(body)
    for group, pats in FORBIDDEN.items():
        for pat in pats:
            m = re.search(pat, scan)
            assert not m, (f"FORBIDWRITE[{group}] {who} body matches {pat!r} near "
                           f"{scan[max(0, m.start()-30):m.end()+30]!r} — helper must be "
                           f"display-only. Legitimate home: {HOME[group]}. "
                           "See docs/coverage/SWARM3_20261214_forbidwrite.md")


@pytest.mark.parametrize("group,pats", list(FORBIDDEN.items()))
def test_helper_has_no_forbidden_writes(group, pats):
    body, _ = _body(_src(), "showStationAt")
    _assert_clean(body, "showStationAt()")  # group asserted individually below for the message
    scan = _blank_comments(body)
    for pat in pats:
        assert not re.search(pat, scan)


def test_helper_exists_and_compareSpot_keeps_guard_block():
    src = _src()
    assert src.count("function showStationAt(") == 1, \
        "FORBIDWRITE[missing] exactly one showStationAt definition required"
    body, _ = _body(src, "showStationAt")
    for needle in ("PHOTO_SPOTS[", "compare.spot =", "compare.active = true"):
        assert needle in _blank_comments(body), \
            f"FORBIDWRITE[vacuous] helper lacks {needle!r} — grep-zero on an empty body proves nothing"
    cmp_body, _ = _body(src, "compareSpot")
    assert "compare.index += 1" not in _blank_comments(cmp_body), \
        "FORBIDWRITE[guard-block] display tail still in compareSpot() (index += 1) — extraction incomplete/duplicated"
    assert GUARD_BLOCK in cmp_body, \
        "FORBIDWRITE[guard-block] entry block web/game.js:2799-2821 not byte-present in compareSpot() — " \
        "guard migrated or edited; revert, or update GUARD_BLOCK in this same diff with the reviewed entry change"
    assert cmp_body.index(GUARD_BLOCK) < cmp_body.index("showStationAt(compare.index)"), \
        "FORBIDWRITE[guard-block] showStationAt(compare.index) must follow the guard block"


def test_helper_callsites_funnel_through_guarded_callers():
    src = _src()
    has_step = "function compareStep(" in src
    sites = [m.start() for m in re.finditer(r"\bshowStationAt\s*\(", _blank_comments(src))]
    expected = 3 if has_step else 2  # definition + compareSpot (+ compareStep from M)
    lines = [src.count("\n", 0, s) + 1 for s in sites]
    assert len(sites) == expected, (
        f"FORBIDWRITE[census] showStationAt( occurs {len(sites)}x at web/game.js lines {lines}, "
        f"expected {expected} (1 def + compareSpot" + (" + compareStep" if has_step else "") +
        ") — a new direct caller bypasses loading/buildMode refusals; route it via compareSpot/compareStep")


def test_comparestep_guards_when_present():
    src = _src()
    if "function compareStep(" not in src:
        return  # S slice: no step entry exists yet; M activates this test
    body, _ = _body(src, "compareStep")
    code = _blank_comments(body)
    _assert_clean(body, "compareStep()")
    for needle in ("compare.active", "buildMode", "loading"):
        assert needle in code, f"FORBIDWRITE[step-guard] compareStep() lacks {needle!r} refusal"
        assert code.index(needle) < code.index("showStationAt("), \
            f"FORBIDWRITE[step-guard] {needle!r} check must precede the showStationAt() call"
```

Failure-message catalogue (one per group, asserted above): `[missing]`,
`[vacuous]`, `[saved/origin]`, `[state.mode]`, `[screens]`,
`[body-class]`, `[stamp]`, `[funnel]`, `[extend]`, `[guard-block]`,
`[census]`, `[step-guard]` — each names the pattern, the offending
loca­tion, and the legitimate home site from the audit table.

## Runtime proof (T1–T11 traverse asserts)

Static grep is necessary, not sufficient (alias/dynamic blind spots
above). The patcher runs the showstation T1–T11 traverse per slice and,
**after every step while compare is active**, asserts the mid-step
snapshot is unchanged except allowed display state:

```js
const snap = () => ({
  mode: window.__rsw.state.mode,                    // exposed :5381
  body: document.body.className,
  screens: ['title', 'pause', 'over']
    .map(id => document.getElementById(id).classList.contains('open')),
  pauseHidden: document.getElementById('pause-btn').hidden,
  photo: window.__rsw.photoTour(),                  // deep copy :5389
  stored: localStorage.getItem('rsw.photo.v1'),     // byte-compare
  build: window.__rsw.buildMode(),                  // :5261
});
```

Per-step assert: `mode === 'paused'` (post-entry value, unchanged by
advance), and `body/screens/pauseHidden/photo/stored/build` deep-equal
to the post-entry snapshot. `saved`/`origin` have no probe at HEAD —
asserted at exit: pose restored to pre-compare (dx,dy,dh < 0.01) and
origin screen reopens. Sequences/exits inherited verbatim from
`SWARM3_20261214_showstation.md:224-236`; the forbidden-group focus:

| # | Steps (short) | Groups proved dynamically | Exit assert |
|---|---|---|---|
| T1 | title entry, Next×9, wrap, Prev wrap (pos-0 crash), Prev | origin, mode, screens, body mid-step; saved at exit | title reopens, pause-btn hidden, pose = pre-compare |
| T2 | play `C`×3, `Shift+C`×1 | saved (pose exact at exit), mode stays `paused` | play resumes at original pose |
| T3 | paused entry, Next×2 | origin=`paused` → default branch, screens stay closed | play, screens closed |
| T4 | over entry, Prev×1 | origin=`over`, no stealth play | over reopens |
| T5 | play, Next×3, `R` restart | funnel: `leaveCompare` via `startRun` `:5866` only | respawn, not station pose |
| T6 | exit after n=10, re-enter | (allowed-set) `index` write only | fresh entry shows n=1 |
| T7 | exit after Prev-to-n=10, re-enter | (allowed-set) `index` normalised | fresh entry shows n=1 |
| T8 | loading/buildMode: `C`, `Shift+C`, bar (L) | refusals: zero snapshot delta, pose/index untouched | still refused |
| T9 | fresh profile: traverse 10; ride-in stamp n=1 (own-motion); re-enter | stamp: `photo`+`stored` frozen across steps; positive control — own-motion stamp DOES change them, `✓ stamped` thereafter | suffix read-only confirmed |
| T10 | survival traverse + Prev wrap | stamp frozen, `rsw.photo.v1` byte-unchanged | `inspection only`, exit → play (survival) |
| T11 | desktop: `C`, `Shift+C`, CapsLock `C`, held keys | mode/screens per step; M: exactly one step per press | `Esc`×2 → origin |

## Top risks

1. **Vacuous pass.** Helper missing/renamed/emptied, or the extractor's
   `function NAME(` anchor defeated by an arrow-function refactor ⇒
   grep-zero proves nothing. Mitigated by `[missing]`/`[vacuous]`/
   `[census]` asserts — never "fix" a red by skipping.
2. **Guard-block brittleness (by design).** Byte-present includes the
   `:2801-2802`/`:2805-2806`/`:2817-2818` comments and is CRLF-sensitive
   (normalised in `_src()`). L legitimately edits inside the block
   (pause-btn swap + `cmp-mode` add after `:2819`, cmpchrome §3) — the
   L diff must extend `GUARD_BLOCK` atomically; a standalone
   `[guard-block]` failure in L usually means the constant wasn't
   updated, in S/M it means the guard was touched (stop).
3. **Alias/dynamic writes escape grep.** `const c = compare; c.saved…`
   (partially caught by the any-object `.saved =` pattern),
   `compare['sav'+'ed']`, `Object.assign(compare, …)`. Runtime snapshot
   + exit asserts are the backstop; adding a probe exposure for
   `compare` would be a separate slice decision, not assumed here.
4. **Stamp read/write confusion.** A bare `photoLife` ban would
   false-positive the legal `includes` read; a too-narrow write list
   misses `visited[i] =`, `Object.assign(photoLife, …)`, rebinds. The
   pattern set above is write-shaped on purpose; T9's positive control
   (ride-in stamp must change the snapshot) proves test sensitivity
   end-to-end.
5. **Extractor fragility.** Regex literals or template-literal `${…}`
   with backticks inside a future helper caption break brace-matching
   or the string skipper. Proposed S/M/L helper forms contain none;
   L's two-span caption (`createElement`/`className`/`replaceChildren`)
   stays within the scanner's assumptions — re-run the mutation check
   (§Proof bar) at L, not just S.

## Slice order

| Slice | Static test state | Runtime state |
|---|---|---|
| **S** | Extract helper (showstation §S) **+ land this test file together**. Helper scan clean; guard block byte-present (HEAD literal above); census = 2; step test dormant (no `compareStep`). One-time mutation check: temporarily add `compare.saved = null;` to helper ⇒ `[saved/origin]` red; revert | T1/T2/T6 C-only subset |
| **M** | `compareStep` + nested `Shift+C`/repeat (showstation §M). Census = 3; `[step-guard]` activates; helper scan unchanged | T1–T5, T7, T8, T11 |
| **L** | Bar/caption/`cmp-mode` (cmpchrome remainder). **Extend `GUARD_BLOCK`** with the entry lines after `:2819` in the same diff; re-run full scan (caption spans must not trip `screens`/`body-class`/`stamp` — `stamp.className = …` and `createElement` are allowed, `document.body` is not); census stays 3 (bar calls `compareStep`, never helper) | Full T1–T11 incl. bar rows, `cmp-mode` present mid-compare / absent after every funnel exit (resume, restart, quit) |

## Proof bar

1. **Static:** `python -m pytest tests/test_showstation_forbidwrite.py -q`
   green, then full `python -m pytest tests -q` green (no Blender). The
   one-time mutation check in S (inject `compare.saved = null;` → red
   `[saved/origin]` → revert) is done locally by the patcher, not
   committed.
2. **Runtime:** T1–T11 per slice subset above (S: T1/T2/T6; M: +T3/T4/T5/
   T7/T8/T11; L: full) on phone 390×844 headless Chromium, fresh context
   (`localStorage` incl. `rsw.photo.v1` cleared), zero console/page
   errors, mid-step snapshot assert after every step, screenshot each
   station ≥3.5 s after last tap. Desktop is supporting evidence only.
3. Fail any row or any static assert ⇒ slice stops; fix only what the
   failure shows. Diff hygiene: S/M = `web/game.js` + test file only;
   L adds `index.html`; F3 capture order (`:6022-6023`), stamp gate
   (`:1310`), `startRun` order (`:5866-5867`) unchanged.

Skipped this lane (by brief): browser captures, any code edit, on-device
verification. Risk the boss must know: at HEAD the helper does not exist,
so this spec's test is red-by-design until S lands with it — and grep
alone never proves the contract (alias/dynamic writes); the verdict
becomes unconditional only when the S diff passes the static gate, the
mutation check bites, and the slice's traverse rows pass.
