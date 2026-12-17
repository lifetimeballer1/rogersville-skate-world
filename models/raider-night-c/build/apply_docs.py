"""Update README.md, manifest.json and COORDINATION.md for raider-night-c (idempotent)."""
import hashlib
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "raider-night-c", "raider-night-c.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_ROW = ("| Raider C \u2014 Night | `raider-night-c` | ~1.86 m tall | Night raid variant C "
              "(scoped bolt-action rifle + pack); rigged with the same 19 bones and 17 clips |")

README_PARA = """`raider-night-c` was rebuilt in the ink-and-paint style
(`models/specs/raider-night-c.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): night
raider C, hooded masked scavenger in a tan field jacket with a small olive pack
and an old scoped bolt-action rifle held low across the body (the owner allows
guns for raider C). New variant id, not wired in `web/model_pack.js` yet;
shares the skeleton, clip names, height and budgets of `raider-night`. 34
parts, all hull, 0 detail: 18 body parts (`RaiderNightC_Body`: body + field
jacket), 5 hood parts (`RaiderNightC_Gear_Hood`: hood crown, collar, mask, 2
straps), 3 pack parts (`RaiderNightC_Gear_Pack`: pack body, 2 shoulder straps),
8 rifle parts (`RaiderNightC_Gear_Rifle`: butt stock, stock wrist, receiver,
fore-end, barrel, muzzle, magazine, scope). 3564 paint tris + 3564 ink tris =
7128, 5 draws, 2 materials (`mat_raider-night-c`, `ink`), one 1024 px
hand-painted atlas (`models/raider-night-c/raider-night-c-paint.png`, 34 tiles,
3 value bands + hatching). Nodes: `RaiderNightC_Root`, `RaiderNightC_Armature`
(skin, 19 bones), `RaiderNightC_Body`, `RaiderNightC_Gear_Hood`,
`RaiderNightC_Gear_Pack`, `RaiderNightC_Gear_Rifle`, `RaiderNightC_ink` (one
merged shell over the 34 hull parts at 0.012 m; no detail rows). 1.86 m to the
hood top, 0.74 m wide, 1.115 m deep with the rifle (muzzle forward to z -0.785,
butt near the right hip at z +0.33), feet at y 0, front -Z. 17 clips with the
exact names: `Idle` (3 s loop, rifle held low, muzzle down-forward), `Walk`
(0.8 s cautious approach loop, about 1.0 m/s), `Point` (aim / fire one-shot,
44 f, no jump) and 14 low-key Idle/Walk-derived fill clips (`SkatePush`,
`SkateCruise`, `Ollie`, `Brake`, `Fall`, `BikePedal`, `Sit`, `CarDrive`,
`SkateGlide`, `SkateOllie`, `Bail`, `IdleLook`, `EmoteWave`, `Victory`; aliases
`SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`, `Fall`<-`Bail`); all clips
loop-clean except `Point`. Arm swing stays small so the skinned rifle stays
coherent. The rifle has no text, serials or brand marks. The ink material
follows the style/verifier rule (roughness 1.0, specular 0, backface cull, no
`COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col` 3-step
vertex colour is on the painted mesh only. Builder scripts:
`models/raider-night-c/build/`. Editable source
`models/raider-night-c/raider-night-c.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA).rstrip("\n")

COORD_LINE = (
    "- Raider-night-c rebuild (branch `model/raider-night-c`, PR ready for review): "
    "`models/raider-night-c/raider-night-c.glb` {SIZE_C} B, SHA-256 `{SHA}`, new variant "
    "id, 34 parts (34 hull, 0 detail), 3564 paint + 3564 ink = 7128 tris, 5 draws, "
    "2 materials (`mat_raider-night-c`, `ink`), 1024 px atlas (34 tiles), ink 0.012 m, "
    "19 bones, 17 clips (Idle 3 s loop rifle held low at 30 fps, Walk cautious approach "
    "loop ~1.0 m/s, Point aim / fire one-shot, 14 low-key fill clips, aliases "
    "SkateCruise/Ollie/Fall), 1.86 m to hood top / 0.74 m wide / 1.115 m deep with the "
    "rifle (muzzle z -0.785, butt z +0.33) / feet at y 0 / front -Z, nodes "
    "RaiderNightC_Body + Gear_Hood (hood + mask) + Gear_Pack + Gear_Rifle (8-part "
    "scoped bolt-action rifle, no text) + ink; guns allowed for raider C per the owner; "
    "built live in the open Blender window on Air12_Lite (MCP); no checks run in the "
    "build chat (verifier chat runs them); ink material follows the style rule "
    "(roughness 1.0, specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; night "
    "raid sheet `night_raid_sheet.webp` not in the repo tree, built from the spec part "
    "table; arm swing kept small so the skinned rifle stays coherent; README Characters "
    "table gets a new `raider-night-c` row and the manifest gets a new `raider-night-c` "
    "entry; verifier needs the rider waiver (5 draws = 4 painted meshes + ink) and a "
    "raider-night-c entry."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
if b"| `raider-night-c` |" not in d:
    pos = None
    for cand in (b"| Raider B \xe2\x80\x94 Night | `raider-night-b` |",
                 b"| `raider-night` | `Gear_Pack` (backpack,"):
        if cand in d:
            start = d.index(cand)
            pos = d.index(b"\r\n", start) + 2
            break
    assert pos, "README Characters row anchor not found"
    d = d[:pos] + README_ROW.encode("utf-8") + b"\r\n" + d[pos:]
    changed = True
if "`raider-night-c` was rebuilt".encode("utf-8") not in d:
    idx = d.index(b"\r\n## Buildings")
    head = d[:idx].rstrip(b"\r\n")
    para = README_PARA.replace("\n", "\r\n").encode("utf-8")
    d = head + b"\r\n\r\n" + para + b"\r\n" + d[idx + 2:]
    changed = True
if changed:
    open(rp, "wb").write(d)
    print("README updated, bytes", len(d))
else:
    print("README already up to date")

# ---- manifest.json (CRLF) ----
mp = os.path.join(REPO, "models", "manifest.json")
d = open(mp, "rb").read()
if b'"id": "raider-night-c"' in d:
    print("manifest already has raider-night-c")
else:
    m = None
    if b'"id": "raider-night-b"' in d:
        m = re.search(rb'"file": "raider-night-b/raider-night-b\.glb",\r\n      "bytes": \d+\r\n    },', d)
    if m is None:
        m = re.search(rb'"file": "raider-night/raider-night\.glb",\r\n      "bytes": \d+\r\n    },', d)
    assert m, "manifest anchor not found"
    old_entry = m.group(0)
    new_entry = (old_entry + b'\r\n    {\r\n      "id": "raider-night-c",\r\n'
                 b'      "file": "raider-night-c/raider-night-c.glb",\r\n'
                 b'      "bytes": %d\r\n    },' % SIZE)
    d = d.replace(old_entry, new_entry)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Raider-night-c rebuild (branch `model/raider-night-c`" in d:
    print("COORD already has raider-night-c line")
else:
    if not d.endswith(b"\r\n"):
        d = d.rstrip(b"\r\n") + b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
