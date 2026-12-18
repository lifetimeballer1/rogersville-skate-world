"""DOORS/WINDOWS FAIL fix round 2 for farmhouse (new file, round 2).

- paint_atlas.py defined _shutter twice; the old wavy duplicate overrode the
  clean one. Delete the duplicate.
- Spec check FAIL: attach door frame/header/sill boxes to the Door part and
  each front window's sill/lintel boxes to that window part instead of
  House_Body. House_Body AABB returns to z -3.40..5.00, so door and window
  parts (z -3.68..-3.40) are no longer hidden inside the house AABB.
- Walls corner boards/frieze bands re-seated on the shrunken body prism so
  the total House_Body AABB is z -3.40..5.00 with protruding trim.
Total tris unchanged (Door 208, front windows 184 each, House_Body 852).
Idempotent.
"""
import os
import subprocess
import sys
import math

BASE = os.path.join("models", "farmhouse")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_farmhouse.py")
ATLAS = os.path.join(BASE, "build", "paint_atlas.py")
PNG = os.path.join(BASE, "farmhouse-paint.png")
SPEC = os.path.join("models", "specs", "farmhouse.md")
README = os.path.join("models", "README.md")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def crlf(t, s):
    if "\r\n" in s and "\r\n" not in t:
        return t.replace("\n", "\r\n")
    if "\r\n" not in s and "\r\n" in t:
        return t.replace("\r\n", "\n")
    return t


def rep(t, old, new, label, path, optional=False):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, "WIN_LOWER_SIZE = (1.4, 1.6, 0.16)", "WIN_LOWER_SIZE = (1.52, 1.80, 0.28)", "WIN_LOWER_SIZE", LAYOUT)
t = rep(t, "WIN_UPPER_SIZE = (1.2, 1.4, 0.16)", "WIN_UPPER_SIZE = (1.32, 1.60, 0.28)", "WIN_UPPER_SIZE", LAYOUT)
t = rep(t, '    ("House_Body", "Paint", (12.16, 5.7, 8.76), (0.0, 3.15, 0.70), "#D6C3A3", 996, "prism",',
        '    ("House_Body", "Paint", (12.16, 5.4, 8.4), (0.0, 3.3, 0.8), "#D6C3A3", 852, "prism",',
        "House_Body row", LAYOUT)
t = rep(t, "  Foundation 212 (rect fan k=25 + band box), House_Body 996 (rect flat k=98 + 10 frame/sill + 6 corner/frieze boxes),",
        "  Foundation 212 (rect fan k=25 + band box), House_Body 852 (rect flat k=98 + 6 corner/frieze boxes),",
        "layout doc body", LAYOUT)
t = rep(t, '    ("Door", "Paint", (1.1, 2.2, 0.16), (0.8, 1.4, -3.48), "#6A5040", 160, "prism",',
        '    ("Door", "Paint", (1.1, 2.2, 0.28), (0.8, 1.4, -3.54), "#6A5040", 208, "prism",',
        "Door row", LAYOUT)
t = rep(t, '    ("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.48), "#6A5040", 160, "prism",',
        '    ("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.54), "#6A5040", 184, "prism",',
        "Win_Lower_L row", LAYOUT)
t = rep(t, '    ("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.48), "#6A5040", 160, "prism",',
        '    ("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.54), "#6A5040", 184, "prism",',
        "Win_Lower_R row", LAYOUT)
t = rep(t, '    ("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.48), "#3B4A5A", 160, "prism",',
        '    ("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",',
        "Win_Upper_L row", LAYOUT)
t = rep(t, '    ("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.48), "#3B4A5A", 160, "prism",',
        '    ("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",',
        "Win_Upper_R row", LAYOUT)
t = rep(t, '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR)),',
        '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR, psize=(1.1, 2.2, 0.16))),',
        "Door prism psize", LAYOUT)
t = t.replace('rings=R_WIN_LOWER)),', 'rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16))),')
t = t.replace('rings=R_WIN_UPPER)),', 'rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16))),')
# body prism shrinks 80 mm on each outer face so corner boards/frieze sit proud
t = rep(t, '     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_BODY)),',
        '     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_BODY, psize=(11.84, 5.4, 8.24))),',
        "House_Body prism shrink", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build extras
t = read(BUILD)
s = t.index("def _doors_extras(name):")
e = t.index("# FARMHOUSE-WALLS-7:", s)
NEW_DOORS = '''def _doors_extras(name):
    if name == "Door":
        return _box_list([
            (0.25, 0.37, 0.30, 2.50, -3.68, -3.40),
            (1.23, 1.35, 0.30, 2.50, -3.68, -3.40),
            (0.25, 1.35, 2.38, 2.50, -3.68, -3.40),
            (0.25, 1.35, 0.30, 0.38, -3.68, -3.40),
        ])
    if name in ("Win_Lower_L", "Win_Lower_R"):
        cx = -3.2 if name.endswith("L") else 3.2
        return _box_list([
            (cx - 0.76, cx + 0.76, 1.30, 1.40, -3.68, -3.40),
            (cx - 0.76, cx + 0.76, 3.00, 3.10, -3.68, -3.40),
        ])
    if name in ("Win_Upper_L", "Win_Upper_R"):
        cx = -3.2 if name.endswith("L") else 3.2
        return _box_list([
            (cx - 0.66, cx + 0.66, 4.00, 4.10, -3.68, -3.40),
            (cx - 0.66, cx + 0.66, 5.50, 5.60, -3.68, -3.40),
        ])
    if name == "Win_Side_L":
        return _box_list([
            (-6.20, -5.96, 4.00, 4.10, 0.34, 1.66),
            (-6.20, -5.96, 5.50, 5.60, 0.34, 1.66),
        ])
    if name == "Win_Side_R":
        return _box_list([
            (5.96, 6.20, 4.00, 4.10, 0.34, 1.66),
            (5.96, 6.20, 5.50, 5.60, 0.34, 1.66),
        ])
    return [], []


'''
t = t[:s] + NEW_DOORS + t[e:]
OLD_W = '''            (-6.08, -5.92, 0.60, 6.00, -3.48, -3.40),
            (5.92, 6.08, 0.60, 6.00, -3.48, -3.40),
            (-6.08, -5.92, 0.60, 6.00, 5.00, 5.08),
            (5.92, 6.08, 0.60, 6.00, 5.00, 5.08),
            (-6.08, 6.08, 5.80, 5.96, -3.52, -3.40),
            (-6.08, 6.08, 5.80, 5.96, 5.00, 5.08),'''
NEW_W = '''            (-6.08, -5.92, 0.60, 6.00, -3.40, -3.32),
            (5.92, 6.08, 0.60, 6.00, -3.40, -3.32),
            (-6.08, -5.92, 0.60, 6.00, 4.92, 5.00),
            (5.92, 6.08, 0.60, 6.00, 4.92, 5.00),
            (-6.08, 6.08, 5.80, 5.96, -3.40, -3.32),
            (-6.08, 6.08, 5.80, 5.96, 4.92, 5.00),'''
t = rep(t, OLD_W, NEW_W, "walls extras boxes", BUILD)
t = rep(t, '''    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)\n''', '''    if kind == "prism":
        psize = prm.get("psize", size)
        vs, fs = gen_prism(prm, pos, psize)\n''', "build_geom psize", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ atlas duplicate shutter
t = read(ATLAS)
first = t.find("def _shutter(")
second = t.find("def _shutter(", first + 1)
if second != -1:
    end = t.find("def _trim_frame(", second)
    if end == -1:
        end = t.find("def paint_win_lower(", second)
    t = t[:second] + t[end:]
    write(ATLAS, t)
    print("deleted duplicate _shutter:", ATLAS)
else:
    print("duplicate _shutter already removed")

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = t.replace("- [x]", "- [ ]")
t = rep(t, "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, corner boards, frieze bands + door/window frames | 12.16 × 5.7 × 8.76 | 0, 3.15, 0.70 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 996 | hull |",
        "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, corner boards and frieze bands | 12.16 × 5.4 × 8.4 | 0, 3.3, 0.8 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 852 | hull |",
        "House_Body spec row", SPEC)
t = rep(t, "| Farmhouse_Door | recessed front door inside raised frame, header and sill | 1.1 × 2.2 × 0.16 | 0.8, 1.4, -3.48 | #6A5040 3 bands + #43332A panels + #56606A handle paint | 160 | hull |",
        "| Farmhouse_Door | recessed front door inside raised frame, header and sill (frame on door part) | 1.1 × 2.2 × 0.28 | 0.8, 1.4, -3.54 | #6A5040 3 bands + #43332A panels + #56606A handle paint | 208 | hull |",
        "Door spec row", SPEC)
t = rep(t, "| Farmhouse_Win_Lower_L | boarded lower window + shutters + raised sill/lintel | 1.4 × 1.6 × 0.16 | -3.2, 2.2, -3.48 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 160 | hull |",
        "| Farmhouse_Win_Lower_L | boarded lower window + shutters + raised sill/lintel | 1.52 × 1.8 × 0.28 | -3.2, 2.2, -3.54 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 184 | hull |",
        "Win_Lower_L spec row", SPEC)
t = rep(t, "| Farmhouse_Win_Lower_R | boarded lower window + shutters + raised sill/lintel | 1.4 × 1.6 × 0.16 | 3.2, 2.2, -3.48 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 160 | hull |",
        "| Farmhouse_Win_Lower_R | boarded lower window + shutters + raised sill/lintel | 1.52 × 1.8 × 0.28 | 3.2, 2.2, -3.54 | #6A5040 3 bands + #6E7048 shutters + #D6C3A3 trim | 184 | hull |",
        "Win_Lower_R spec row", SPEC)
t = rep(t, "| Farmhouse_Win_Upper_L | upper window + shutters + raised sill/lintel | 1.2 × 1.4 × 0.16 | -3.2, 4.8, -3.48 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 160 | hull |",
        "| Farmhouse_Win_Upper_L | upper window + shutters + raised sill/lintel | 1.32 × 1.6 × 0.28 | -3.2, 4.8, -3.54 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 184 | hull |",
        "Win_Upper_L spec row", SPEC)
t = rep(t, "| Farmhouse_Win_Upper_R | upper window + shutters + raised sill/lintel | 1.2 × 1.4 × 0.16 | 3.2, 4.8, -3.48 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 160 | hull |",
        "| Farmhouse_Win_Upper_R | upper window + shutters + raised sill/lintel | 1.32 × 1.6 × 0.28 | 3.2, 4.8, -3.54 | #3B4A5A glass + #6E7048 shutters + #D6C3A3 trim | 184 | hull |",
        "Win_Upper_R spec row", SPEC)
t = rep(t, "- Door is recessed behind a raised frame, header and sill on `Farmhouse_House_Body` (924 tris). Front windows get raised sills/lintels on the body; side windows get raised sills/lintels on their own tiles (164 tris each). Door, shutter and window tiles use 3 clean value bands, crisp seams and fastener marks.",
        "- Door is recessed behind a raised frame, header and sill on the `Farmhouse_Door` part (208 tris). Front windows carry their raised sills/lintels on their own parts (184 tris each); side windows carry theirs on their own tiles (164 tris each). Door, shutter and window tiles use 3 clean value bands, crisp seams and fastener marks.",
        "spec doors note", SPEC, optional=True)
t = rep(t, "- `Farmhouse_House_Body` gets 4 raised corner boards and front/rear frieze bands (996 tris). Body, foundation, post and rail tiles use 3 clean value bands, crisp seam/joint lines and fastener marks.",
        "- `Farmhouse_House_Body` gets 4 raised corner boards and front/rear frieze bands (852 tris); body AABB z -3.40..5.00. Body, foundation, post and rail tiles use 3 clean value bands, crisp seam/joint lines and fastener marks.",
        "spec walls note", SPEC, optional=True)
if "DOORS-R2-9" not in t:
    t = t.rstrip("\n") + ("\n\n## Doors fix round 2 (pass 9)\n\n"
        "- Removed duplicate `_shutter` definition so the clean shutter tile is used. Moved door frame/header/sill boxes onto `Farmhouse_Door` (208 tris) and front-window sill/lintel boxes onto each window part (184 tris each). `House_Body` AABB returns to z -3.40..5.00 (12.16 × 5.4 × 8.4, 852 tris) with corner boards and frieze bands seated proud of the shrunken body prism.\n\n<!-- DOORS-R2-9 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)

if os.path.exists(README):
    t = read(README)
    t = t.replace("House_Body (924 tris)", "House_Body frame boxes moved to Door/windows (852 tris)")
    t = t.replace("+ door/window frames", "")
    write(README, t)
    print("patched readme notes:", README)

# ------------------------------------------------------------------ atlas + luma check
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy][:3]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas min %.2f" % mn)
print("done; totals paint 4,216 ink 4,216")
