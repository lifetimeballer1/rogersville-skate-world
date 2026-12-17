"""Update README.md, manifest.json and COORDINATION.md for raider-night-b (idempotent)."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "skate-refs"))

glb = os.path.join(REPO, "models", "raider-night-b", "raider-night-b.glb")
data = open(glb, "rb").read()
SIZE = len(data)
SHA = hashlib.sha256(data).hexdigest()
SIZE_C = "{:,}".format(SIZE)

README_PARA = """`raider-night-b` was rebuilt in the ink-and-paint style
(`models/specs/raider-night-b.md`; the night raid sheet `night_raid_sheet.webp`
is not in the repo tree, so the build follows the spec part table): night
raider B, hooded masked scavenger in a dark jacket with a large kit pack and a
flashlight in the right hand. New variant id, not wired in `web/model_pack.js`
yet; shares the skeleton, clip names, height and budgets of `raider-night`.
33 parts (32 hull, 1 detail): 12 body parts (`RaiderNightB_Body`), 6 jacket
parts (`RaiderNightB_Gear_Jacket`: jacket body, hem, 2 upper sleeves, 2 fore
sleeves), 5 head parts (`RaiderNightB_Gear_Head`: hood crown, collar, mask, 2
straps), 10 pack parts (`RaiderNightB_Gear_Pack`: pack body, flap, bedroll,
2 shoulder straps, 2 buckles, flashlight body, head, lens). 3524 paint tris +
3500 ink tris = 7024, 5 draws, 2 materials (`mat_raider-night-b`, `ink`), one
1024 px hand-painted atlas (`models/raider-night-b/raider-night-b-paint.png`,
33 tiles, 3 value bands + hatching). Nodes: `RaiderNightB_Root`,
`RaiderNightB_Armature` (skin, 19 bones), `RaiderNightB_Body`,
`RaiderNightB_Gear_Jacket`, `RaiderNightB_Gear_Head`, `RaiderNightB_Gear_Pack`,
`RaiderNightB_ink` (one merged shell over the 32 hull parts at 0.012 m;
`Flash_Lens` is the only detail row, painted only). 1.86 m to the hood top,
0.74 m wide, feet at y 0, front -Z; the kit pack reaches z +0.43 and the
flashlight points forward -Z from the right mitt. 17 clips with the exact
names: `Idle` (3 s loop, flashlight held low and scanning), `Walk` (0.8 s
steady approach loop, about 1.1 m/s), `Point` (shove / light-in-face one-shot,
no jump) and 14 low-key Idle/Walk-derived fill clips (`SkatePush`,
`SkateCruise`, `Ollie`, `Brake`, `Fall`, `BikePedal`, `Sit`, `CarDrive`,
`SkateGlide`, `SkateOllie`, `Bail`, `IdleLook`, `EmoteWave`, `Victory`; the
legacy aliases are `SkateCruise`<-`SkateGlide`, `Ollie`<-`SkateOllie`,
`Fall`<-`Bail`); all clips loop-clean except `Point`. The ink material follows
the style/verifier rule (roughness 1.0, specular 0, backface cull, no
`COLOR_0`) instead of the 0.95 / 0.10 / `Col` text in the spec; `Col` 3-step
vertex colour is on the painted mesh only. Builder scripts:
`models/raider-night-b/build/`. Editable source
`models/raider-night-b/raider-night-b.blend` (packed atlas); GLB {SIZE_C}
bytes, SHA-256 `{SHA}`.
""".format(SIZE_C=SIZE_C, SHA=SHA)

COORD_LINE = (
    "- Raider-night-b rebuild (branch `model/raider-night-b`, PR ready for review): "
    "`models/raider-night-b/raider-night-b.glb` {SIZE_C} B, SHA-256 `{SHA}`, new variant "
    "id, 33 parts (32 hull, 1 detail: Flash_Lens), 3524 paint + 3500 ink = 7024 tris, "
    "5 draws, 2 materials (`mat_raider-night-b`, `ink`), 1024 px atlas (33 tiles), ink "
    "0.012 m, 19 bones, 17 clips (Idle 3 s loop flashlight scanning at 30 fps, Walk "
    "steady approach loop ~1.1 m/s, Point shove / light-in-face one-shot, 14 low-key "
    "fill clips, aliases SkateCruise/Ollie/Fall), 1.86 m to hood top / 0.74 m wide / "
    "feet at y 0 / front -Z, bounds z -0.19..0.43 (straps front -0.19, pack flap "
    "back +0.43, flashlight lens forward to -0.167), nodes RaiderNightB_Body + "
    "Gear_Jacket + Gear_Head (hood + "
    "mask) + Gear_Pack (pack + roll + straps + buckles + flashlight) + ink; built live "
    "in the open Blender window on Air12_Lite (MCP); no checks run in the build chat "
    "(verifier chat runs them); ink material follows the style rule (roughness 1.0, "
    "specular 0, no COLOR_0) not the spec 0.95/0.10/Col text; night raid sheet "
    "`night_raid_sheet.webp` not in the repo tree, built from the spec part table; "
    "flashlight lens is matte paint (no emission); README Characters table gets a new "
    "`raider-night-b` row and the manifest gets a new `raider-night-b` entry; verifier "
    "needs the rider waiver/gear-node note (5 draws) and a raider-night-b entry."
).format(SIZE_C=SIZE_C, SHA=SHA)

# ---- README.md (CRLF) ----
rp = os.path.join(REPO, "models", "README.md")
d = open(rp, "rb").read()
changed = False
old_row = ("| `raider-night` | `Gear_Pack` (backpack, straps, sign, flashlight), `Gear_Belt` (belt + club), "
           "`Gear_Head` (bandanna + goggles) | 6610 + 1516 = 8126 | 5 |\r\n")
new_row = old_row + ("| Raider B — Night | `raider-night-b` | ~1.86 m tall | Night raid variant B "
                     "(flashlight + pack); rigged with the same 19 bones and 17 clips |\r\n")
if b"| `raider-night-b` |" not in d:
    if old_row.encode("utf-8") in d:
        d = d.replace(old_row.encode("utf-8"), new_row.encode("utf-8"))
        changed = True
    else:
        # base README already carries the rebuilt raider-night row from PR #91
        alt_row = ("| `raider-night` | `Gear_Coat` (coat, skirts, sleeves), `Gear_Head` (hood + mask), "
                   "`Gear_Bat` (bat) | 3224 + 3224 = 6448 | 5 |\r\n")
        assert alt_row.encode("utf-8") in d, "README raider-night row not found"
        alt_new = alt_row + ("| Raider B — Night | `raider-night-b` | ~1.86 m tall | Night raid variant B "
                             "(flashlight + pack); rigged with the same 19 bones and 17 clips |\r\n")
        d = d.replace(alt_row.encode("utf-8"), alt_new.encode("utf-8"))
        changed = True
if b"`raider-night-b` was rebuilt" in d:
    print("README already has raider-night-b note")
else:
    anchor = "into those folders is listed in the manifest but not drawn.\r\n\r\n## Buildings".encode("utf-8")
    if d.count(anchor) == 1:
        para = README_PARA.replace("\n", "\r\n").encode("utf-8")
        d = d.replace(anchor, ("into those folders is listed in the manifest but not drawn.\r\n\r\n").encode("utf-8")
                      + para + b"\r\n## Buildings")
        changed = True
    else:
        # base README already has paragraphs before ## Buildings (raider-night PR #91)
        anchor2 = "`raider-night` was rebuilt in the ink-and-paint style".encode("utf-8")
        assert d.count(anchor2) == 1, "README paragraph anchor count %d" % d.count(anchor2)
        para = README_PARA.replace("\n", "\r\n").encode("utf-8")
        d = d.replace(anchor2, para + b"\r\n" + anchor2)
        changed = True
if changed:
    open(rp, "wb").write(d)
    print("README updated, bytes", len(d))
else:
    print("README already up to date")

# ---- manifest.json (CRLF) ----
mp = os.path.join(REPO, "models", "manifest.json")
d = open(mp, "rb").read()
if b'"id": "raider-night-b"' in d:
    print("manifest already has raider-night-b")
else:
    old_entry = b'"file": "raider-night/raider-night.glb",\r\n      "bytes": 1036208\r\n    },'
    if old_entry not in d:
        old_entry = b'"file": "raider-night/raider-night.glb",\r\n      "bytes": 593880\r\n    },'
    assert d.count(old_entry) == 1, "manifest anchor count %d" % d.count(old_entry)
    new_entry = (old_entry + b'\r\n    {\r\n      "id": "raider-night-b",\r\n'
                 b'      "file": "raider-night-b/raider-night-b.glb",\r\n'
                 b'      "bytes": %d\r\n    },' % SIZE)
    d = d.replace(old_entry, new_entry)
    open(mp, "wb").write(d)
    print("manifest updated, bytes", len(d), "new size", SIZE)

# ---- COORDINATION.md (CRLF, one line) ----
cp = os.path.join(REPO, "COORDINATION.md")
d = open(cp, "rb").read()
if b"Raider-night-b rebuild (branch `model/raider-night-b`" in d:
    print("COORD already has raider-night-b line")
else:
    if not d.endswith(b"\r\n"):
        d += b"\r\n" if d.endswith(b"\n") else b"\r\n"
    d += COORD_LINE.encode("utf-8") + b"\r\n"
    open(cp, "wb").write(d)
    print("COORD appended, bytes", len(d))
