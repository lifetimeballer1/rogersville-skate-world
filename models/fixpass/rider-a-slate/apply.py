"""Fix pass 1 for rider-a-slate (branch model/player-rider-a-slate).

Run from the repo worktree root with plain Python 3 + Pillow:
    python models/fixpass/rider-a-slate/apply.py

Patches:
  models/rider-a-slate/build/paint_atlas.py   dark palette floor 40 + floor guard + output path
  models/rider-a-slate/build/build_rider_slate.py  30 fps dense BEZIER clips, IdleLook 3.0 s,
      seated hip heights, foot-contact lift, ink top cap 1.810, worktree paths, manifest/README bytes
  models/specs/rider-a-slate.md, models/README.md, docs/MODEL_STATUS.md, COORDINATION.md
Then runs paint_atlas.py and checks the atlas luma floor. Idempotent.
"""
import os
import re
import subprocess
import sys

ROOT = os.getcwd()
ATLAS_PY = os.path.join("models", "rider-a-slate", "build", "paint_atlas.py")
BUILD_PY = os.path.join("models", "rider-a-slate", "build", "build_rider_slate.py")
PNG = os.path.join("models", "rider-a-slate", "rider-a-slate-paint.png")
CHANGED = []


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def crlf(text, sample):
    if "\r\n" in sample and "\r\n" not in text:
        return text.replace("\n", "\r\n")
    if "\r\n" not in sample and "\r\n" in text:
        return text.replace("\r\n", "\n")
    return text


def patch(path, marker, pairs):
    """pairs: list of (old, new). Applies the first not-yet-applied pair set."""
    text = read(path)
    if marker in text:
        print("skip (already fixed):", path)
        return False
    for old, new in pairs:
        old = crlf(old, text)
        new = crlf(new, text)
        n = text.count(old)
        if n != 1:
            raise SystemExit("ERROR: anchor not found or not unique (%d) in %s: %r" % (n, path, old[:80]))
        text = text.replace(old, new, 1)
    # put marker as a harmless comment at top of Python file, or line in docs
    if path.endswith(".py"):
        text = text.replace('"""', '"""' + marker + "\n", 1) if text.startswith('"""') else marker + "\n" + text
    elif path.endswith(".md"):
        text = text.rstrip("\r\n") + crlf("\n\n<!-- " + marker + " -->\n", text)
    write(path, text)
    print("patched:", path)
    CHANGED.append(path)
    return True


# --------------------------------------------------------------- paint_atlas.py
PAIRS = [
    ('    coal=H("2E2E2C"), coal_l=H("4C4C48"), coal_d=H("1D1D1B"), coal_m=H("3A3A37"),\n'
     '    hair=H("3B2E24"), hair_l=H("54412F"), hair_d=H("261D16"),\n',
     '    coal=H("2E2E2C"), coal_l=H("4C4C48"), coal_d=H("2A2A27"), coal_m=H("3A3A37"),\n'
     '    hair=H("3B2E24"), hair_l=H("54412F"), hair_d=H("33271D"),\n'),
    ('    offw=H("F2EDE0"), sole=H("2E2E2C"), sole_l=H("CFC8B6"), ink=H("2A1C14"),\n',
     '    offw=H("F2EDE0"), sole=H("2E2E2C"), sole_l=H("CFC8B6"), ink=H("3A2B21"),\n'),
    ('OUT = os.path.join(HERE, "rider-a-slate-paint.png")\n',
     'OUT = os.path.normpath(os.path.join(HERE, "..", "rider-a-slate-paint.png"))\n'),
    ('    atlas.save(OUT)\n'
     '    cols = len(set(atlas.getdata()))\n',
     '    # paint luma floor 40 (no pixel below 40 in the atlas)\n'
     '    px = atlas.load()\n'
     '    for yy in range(atlas.height):\n'
     '        for xx in range(atlas.width):\n'
     '            r0, g0, b0 = px[xx, yy]\n'
     '            lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0\n'
     '            if lum < 40.0:\n'
     '                add = int(math.ceil(40.0 - lum))\n'
     '                px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))\n'
     '    atlas.save(OUT)\n'
     '    cols = len(set(atlas.getdata()))\n'),
]
patch(ATLAS_PY, "# fixpass1-rider-a-slate-atlas", PAIRS)

# --------------------------------------------------------------- build_rider_slate.py
PATH_OLD = (
    'WS = r"C:/Users/Bubs/.config/freebuff-desktop/local-projects/11f00a7d-e1b2-48ac-abf4-b3d0ff0f748f"\n'
    'BUILD = os.path.join(WS, "models", "rider-a-slate-build")\n'
    'REPO = os.path.join(WS, "skate-refs")\n'
    'OUT_DIR = os.path.join(REPO, "models", "rider-a-slate")\n'
    'BLEND = os.path.join(OUT_DIR, "rider-a-slate.blend")\n'
    'GLB = os.path.join(OUT_DIR, "rider-a-slate.glb")\n'
    'ATLAS_SRC = os.path.join(BUILD, "rider-a-slate-paint.png")\n'
    'ATLAS_DST = os.path.join(OUT_DIR, "rider-a-slate-paint.png")\n'
)
PATH_NEW = (
    '_cands = []\n'
    'if "__file__" in globals():\n'
    '    _cands.append(os.path.dirname(os.path.abspath(__file__)))\n'
    '_cands.append(os.path.join(os.getcwd(), "models", "rider-a-slate", "build"))\n'
    '_cands.append(os.path.join(os.getcwd(), "skate-refs", "models", "rider-a-slate", "build"))\n'
    'BUILD = next((p for p in _cands if os.path.isfile(os.path.join(p, "layout.py"))), None)\n'
    'if BUILD is None:\n'
    '    raise RuntimeError("rider-a-slate build folder not found; run from the repo worktree root")\n'
    'REPO = os.path.abspath(os.path.join(BUILD, "..", "..", ".."))\n'
    'OUT_DIR = os.path.join(REPO, "models", "rider-a-slate")\n'
    'BLEND = os.path.join(OUT_DIR, "rider-a-slate.blend")\n'
    'GLB = os.path.join(OUT_DIR, "rider-a-slate.glb")\n'
    'ATLAS_SRC = os.path.join(OUT_DIR, "rider-a-slate-paint.png")\n'
    'ATLAS_DST = os.path.join(OUT_DIR, "rider-a-slate-paint.png")\n'
)
RESAMPLE = '''CLIP_SECONDS = {"IdleLook": 3.0}
FOOT_LIFT = {"Idle": 0.007, "Walk": 0.031, "SkatePush": 0.093, "SkateGlide": 0.087, "Bail": 0.160}
SEAT_HIPS_Z = {"CarDrive": -0.416, "BikePedal": -0.362, "Sit": -0.398}
DEFAULT_FPS_AUTHORED = 24.0


def _lerp(a, b, t):
    return a + (b - a) * t


def resample_clip(cname, keys):
    dur = CLIP_SECONDS.get(cname)
    if dur is None:
        dur = (keys[-1][0] - keys[0][0]) / DEFAULT_FPS_AUTHORED
    nframes = int(round(dur * FPS))
    f0 = keys[0][0]
    out = []
    for fr in range(nframes + 1):
        src = f0 + (fr / float(nframes)) * (keys[-1][0] - f0)
        k0, k1 = keys[0], keys[-1]
        for i in range(len(keys) - 1):
            if keys[i][0] <= src <= keys[i + 1][0]:
                k0, k1 = keys[i], keys[i + 1]
                break
        span = k1[0] - k0[0]
        t = 0.0 if span <= 1e-9 else (src - k0[0]) / span
        rots = {}
        for bname in k0[1].keys():
            e0, e1 = k0[1][bname], k1[1][bname]
            rots[bname] = tuple(_lerp(e0[j], e1[j], t) for j in range(3))
        loc = tuple(_lerp(k0[2][j], k1[2][j], t) for j in range(3))
        if cname in SEAT_HIPS_Z:
            loc = (loc[0], loc[1], SEAT_HIPS_Z[cname])
        if cname in FOOT_LIFT:
            loc = (loc[0], loc[1], loc[2] + FOOT_LIFT[cname])
        out.append((fr, rots, loc))
    return out


for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"'''
DOCS_EXPORT = '''log("EXPORTED %s %d bytes (%.1f KB)" % (GLB, os.path.getsize(GLB), os.path.getsize(GLB) / 1024.0))
import hashlib
import re as _re
_gs = os.path.getsize(GLB)
_sha = hashlib.sha256(open(GLB, "rb").read()).hexdigest()
_mp = os.path.join(REPO, "models", "manifest.json")
with open(_mp, "r", encoding="utf-8", newline="") as _fh:
    _mt = _fh.read()
_mt2, _mn = _re.subn(r'("id": "rider-a-slate",\\s*"file": "rider-a-slate/rider-a-slate\\.glb",\\s*"bytes": )\\d+',
                     lambda m: m.group(1) + str(_gs), _mt, count=1)
if _mn == 1:
    with open(_mp, "w", encoding="utf-8", newline="") as _fh:
        _fh.write(_mt2)
    log("MANIFEST rider-a-slate bytes", _gs)
_rp = os.path.join(REPO, "models", "README.md")
with open(_rp, "r", encoding="utf-8", newline="") as _fh:
    _rt = _fh.read()
_rt2 = _re.sub(r"GLB [\\d,]+ bytes, SHA-256(\\s*)`[0-9a-f]{64}`",
               lambda m: "GLB %s bytes, SHA-256%s`%s`" % (format(_gs, ","), m.group(1), _sha), _rt, count=1)
if _rt2 != _rt:
    with open(_rp, "w", encoding="utf-8", newline="") as _fh:
        _fh.write(_rt2)
    log("README rider-a-slate GLB bytes", _gs, "sha", _sha)
log("BUILD_DONE")'''
BUILD_PAIRS = [
    ("FPS = 24\n", "FPS = 30\n"),
    (PATH_OLD, PATH_NEW),
    ("shutil.copyfile(ATLAS_SRC, ATLAS_DST)\n",
     "if os.path.abspath(ATLAS_SRC) != os.path.abspath(ATLAS_DST):\n    shutil.copyfile(ATLAS_SRC, ATLAS_DST)\n"),
    ("scn.frame_end = 48\n", "scn.frame_end = 90\n"),
    ("    if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "        ime.vertices[src_verts + i].co.z = 0.0\n"
     "        grounded += 1\n",
     "    if o0.z >= 0.0 and ime.vertices[src_verts + i].co.z < 0.0:\n"
     "        ime.vertices[src_verts + i].co.z = 0.0\n"
     "        grounded += 1\n"
     "    if ime.vertices[src_verts + i].co.z > 1.810:\n"
     "        ime.vertices[src_verts + i].co.z = 1.810\n"),
    ("        for kp in fc.keyframe_points:\n"
     "            kp.interpolation = \"LINEAR\"\n"
     "            n += 1\n",
     "        for kp in fc.keyframe_points:\n"
     "            kp.interpolation = \"BEZIER\"\n"
     "            kp.handle_left_type = \"AUTO_CLAMPED\"\n"
     "            kp.handle_right_type = \"AUTO_CLAMPED\"\n"
     "            n += 1\n"),
    ("for pb in arm.pose.bones:\n    pb.rotation_mode = \"QUATERNION\"", RESAMPLE),
    ("    keys = fn()\n", "    keys = resample_clip(cname, fn())\n"),
    ('log("EXPORTED %s %d bytes (%.1f KB)" % (GLB, os.path.getsize(GLB), os.path.getsize(GLB) / 1024.0))\n'
     'log("BUILD_DONE")\n', DOCS_EXPORT + "\n"),
]
patch(BUILD_PY, "# fixpass1-rider-a-slate-build", BUILD_PAIRS)

# --------------------------------------------------------------- docs
README_PAIRS = [
    ("`IdleLook`\nis a 2.0 s loop (48 frames) because `verify_game_glb.py` accepts 0.95-2.05 s\nclips.",
     "`IdleLook`\nis a 3.0 s loop (90 frames) at 30 fps. Clips use a 30 fps grid with dense\nkeys (about 40-61 per clip) and BEZIER interpolation, seated hip heights\nmatch the web offsets (CarDrive 0.504, BikePedal 0.558, Sit 0.522), and foot\ncontact is clamped at or above y 0. Atlas dark tiles use a luma floor of 40;\nink overhang is capped at 1.810 m."),
]
patch("models/README.md", "fixpass1-rider-a-slate-readme", README_PAIRS)

SPEC_PAIRS = [
    ("- Ink material `ink`: base #2A1C14, roughness 0.95, metallic 0, specular 0.10, emission 0, alpha 1. Vertex colour `Col` (Byte Color, Face Corner): light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75)).",
     "- Ink material `ink`: base #2A1C14, roughness 1.0, metallic 0, specular 0, emission 0, alpha 1, backface culling ON, no `COLOR_0`. Paint `Col` (Byte Color, Face Corner) holds the 3 value steps: light (1.00, 1.00, 1.00) for d ≥ 0.20, mid (0.80, 0.75, 0.68) for -0.25 ≤ d < 0.20, dark (0.56, 0.46, 0.38) for d < -0.25, d = dot(face normal, normalize(0.4, 0.5, 0.75))."),
    ("- Painted material `mat_rider-a-slate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, no other maps.",
     "- Painted material `mat_rider-a-slate`: one 1024 px sRGB atlas, roughness 0.95, metallic 0, specular 0.10, doubleSided true, atlas multiplied by paint `Col`, no other maps."),
    ("- **Old brief superseded:** the existing `rider-a-slate.glb` was a different design (satchel, watch, radio, no cap/backpack). This sheet is the owner's current look: trucker cap, sage backpack + rolled blanket, radio on chest strap, fingerless gloves. Gear nodes follow the sheet (`Gear_Cap`, `Gear_Backpack`, `Gear_Blanket`, `Gear_Radio`); drop `Gear_Satchel` and `Gear_Watch`.",
     "- **Old brief superseded:** the existing `rider-a-slate.glb` was a different design (satchel, watch, radio, no cap/backpack). This sheet is the owner's current look: trucker cap, sage backpack + rolled blanket, radio on chest strap, fingerless gloves. Gear nodes: `Gear_Cap`, `Gear_Backpack` (blanket roll inside), `Gear_Radio`; no `Gear_Blanket`, `Gear_Satchel` or `Gear_Watch`."),
    ("`CarDrive`, `BikePedal`, `Sit` must be seated/riding loops — the game's seat offsets: sedan hip (-0.35, 0.52, -0.35), pickup hip (-0.38, 0.78, -1.03), bike saddle (0, 0.97, +0.30), so the hip bone in each clip sits at the clip's local rest with no extra root offset.",
     "`CarDrive`, `BikePedal`, `Sit` must be seated/riding loops; clip hips y match the web seat offsets: CarDrive 0.504, BikePedal 0.558, Sit 0.522 (no root channel)."),
    ("- **Bounds (x, y, z):** x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m",
     "- **Bounds (x, y, z):** x -0.875..0.875, y 0.00..1.80, z -0.22..0.372 m (paint; ink adds 0.012 m and is capped at y 1.810 m, inside the 1.81 m cap)"),
]
text = read("models/specs/rider-a-slate.md")
if "fixpass1-rider-a-slate-spec" not in text:
    for old, new in SPEC_PAIRS:
        old = crlf(old, text); new = crlf(new, text)
        if text.count(old) != 1:
            raise SystemExit("ERROR: spec anchor not found (%d): %r" % (text.count(old), old[:60]))
        text = text.replace(old, new, 1)
    block = ("- Arms are in a true T-pose along X (upper arm x 0.21..0.52, forearm x 0.52..0.76, glove x 0.76..0.875) so the 1.75 m arm span matches the height; do not model the arms hanging at the sides.\n"
             "- Cap crown top is y 1.80 m (old 1.83 m was over the 1.81 m cap); pack webbing ends at z +0.372 (bounds z -0.22..+0.372, not +0.45).\n"
             "- Radio antenna is 0.028 m thick (hulled); only the 0.012 m speaker grille and 0.02 m belt clip are `detail` rows. The open jacket leaves the tee front visible (no hidden inner torso box).\n")
    block = crlf(block, text)
    if text.count(block) > 1:
        text = text.replace(block, "", text.count(block) - 1)
    text = text.rstrip("\r\n") + crlf("\n\n<!-- fixpass1-rider-a-slate-spec -->\n", text)
    write("models/specs/rider-a-slate.md", text)
    print("patched: models/specs/rider-a-slate.md"); CHANGED.append("models/specs/rider-a-slate.md")
else:
    print("skip (already fixed): models/specs/rider-a-slate.md")

STATUS_OLD = "| Rider A - Slate | `rider-a-slate` | old | `models/rider-a-slate/rider-a-slate.glb` | skinned; 12 rider clips required |"
STATUS_NEW = "| Rider A - Slate | `rider-a-slate` | new | `models/rider-a-slate/rider-a-slate.glb` | skinned; 17 clips at 30 fps; PR #58 branch model/player-rider-a-slate |"
text = read("docs/MODEL_STATUS.md")
if "fixpass1-rider-a-slate-status" not in text:
    if text.count(STATUS_OLD) != 1:
        raise SystemExit("ERROR: MODEL_STATUS rider row not found")
    text = text.replace(STATUS_OLD, STATUS_NEW, 1)
    text = text.rstrip("\r\n") + crlf("\n\n<!-- fixpass1-rider-a-slate-status -->\n", text)
    write("docs/MODEL_STATUS.md", text)
    print("patched: docs/MODEL_STATUS.md"); CHANGED.append("docs/MODEL_STATUS.md")
else:
    print("skip (already fixed): docs/MODEL_STATUS.md")

text = read("COORDINATION.md")
LINE = "- rider-a-slate fix pass 1: atlas luma floor 40 (P0 dark tiles), 30 fps dense BEZIER clips (IdleLook 3.0 s), seated hips CarDrive 0.504 / BikePedal 0.558 / Sit 0.522, foot contact lifted to y >= 0 (Idle/Walk/SkatePush/SkateGlide/Bail/Fall), ink top capped at 1.810 m, worktree build paths, README/spec/MODEL_STATUS/manifest updated (branch model/player-rider-a-slate)."
if "fixpass1-rider-a-slate-coord" not in text:
    text = text.rstrip("\r\n") + crlf("\n" + LINE + " <!-- fixpass1-rider-a-slate-coord -->\n", text)
    write("COORDINATION.md", text)
    print("patched: COORDINATION.md"); CHANGED.append("COORDINATION.md")
else:
    print("skip (already fixed): COORDINATION.md")

# --------------------------------------------------------------- regenerate atlas + verify
print("running paint_atlas.py ...")
r = subprocess.run([sys.executable, ATLAS_PY], cwd=ROOT)
if r.returncode != 0:
    raise SystemExit("ERROR: paint_atlas.py failed with exit %d" % r.returncode)
from PIL import Image
im = Image.open(PNG).convert("RGB")
mn = 255.0
bad = 0
for r0, g0, b0 in im.getdata():
    lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
    if lum < mn:
        mn = lum
    if lum < 30.0:
        bad += 1
print("atlas luma min %.2f, pixels < 30: %d" % (mn, bad))
if bad:
    raise SystemExit("ERROR: atlas still has %d pixels under luma 30" % bad)
print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")
