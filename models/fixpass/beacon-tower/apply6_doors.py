"""DOORS / ACCESS pass for beacon-tower (branch model/beacon-tower).

Run after apply5_roof from the repo root:
    python models/fixpass/beacon-tower/apply6_doors.py

DOORS/ACCESS only: Generator service door and Battery_Bank cabinet door get
raised frames (30 mm proud) with recessed leaves (45 mm behind frame face),
handles and hinges; clean paint for generator, battery, ladder rails and rungs
(3 value bands, crisp seams, small fastener marks; no hatch, blobs or wear).
Sync all tri counts 3484 -> 3628, spec rows and README counts.
Idempotent marker DOORS-PASS-6-beacon-tower.
"""
import ast, importlib.util, math, os, re, subprocess, sys

LAYOUT = os.path.join("models", "beacon-tower", "build", "layout.py")
BUILD = os.path.join("models", "beacon-tower", "build", "build_beacon_tower.py")
ATLAS = os.path.join("models", "beacon-tower", "build", "paint_atlas.py")
PRECHECK = os.path.join("models", "beacon-tower", "build", "precheck_layout.py")
SPEC = os.path.join("models", "specs", "beacon-tower.md")
README = os.path.join("models", "README.md")
PNG = os.path.join("models", "beacon-tower", "beacon-tower-paint.png")
MARKER = "# DOORS-PASS-6-beacon-tower"
OLD_T = 3484
NEW_T = 3628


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


# ---------------- layout: rows + door_extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = [
        ('    ("Generator", "Paint", (1.1, 0.8, 0.6), (0.6, 0.4, -1.8), "#C97A3F", 200, "prism",',
         '    ("Generator", "Paint", (1.13, 0.8, 0.6), (0.615, 0.4, -1.8), "#C97A3F", 272, "prism",'),
        ('    ("Battery_Bank", "Paint", (0.9, 0.6, 0.7), (0.75, 0.3, 1.75), "#56606A", 120, "prism",',
         '    ("Battery_Bank", "Paint", (0.9, 0.6, 0.74), (0.75, 0.3, 1.73), "#56606A", 192, "prism",'),
    ]
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:45])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# DOORS-PASS-6-beacon-tower: generator service door and battery cabinet door.
def door_extras(name):
    if name == "Generator":
        boxes = [
            (1.15, 1.17, 0.12, 0.68, -2.02, -1.96),   # left post
            (1.15, 1.17, 0.12, 0.68, -1.64, -1.58),   # right post
            (1.15, 1.17, 0.62, 0.68, -1.96, -1.64),   # top rail
            (1.15, 1.17, 0.12, 0.18, -1.96, -1.64),   # bottom rail
            (1.15, 1.16, 0.18, 0.62, -1.96, -1.64),   # recessed leaf
            (1.16, 1.18, 0.34, 0.44, -1.74, -1.68),   # handle
        ]
    elif name == "Battery_Bank":
        boxes = [
            (0.42, 0.48, 0.08, 0.52, 1.37, 1.40),     # left post
            (1.02, 1.08, 0.08, 0.52, 1.37, 1.40),     # right post
            (0.48, 1.02, 0.46, 0.52, 1.37, 1.40),     # top rail
            (0.48, 1.02, 0.08, 0.14, 1.37, 1.40),     # bottom rail
            (0.48, 1.02, 0.14, 0.46, 1.385, 1.40),    # recessed leaf
            (0.90, 0.96, 0.26, 0.34, 1.36, 1.385),    # handle
        ]
    else:
        return [], []
    vs, fs = [], []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        p = dict(axis="x", prof="rect", c=0.0, cap="flat",
                 rings=[(x0, 0.0), (x1, 0.0)])
        v, f = gen_prism(p, ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5),
                         (x1 - x0, y1 - y0, z1 - z0))
        off = len(vs)
        vs.extend(v)
        fs.extend([tuple(off + i for i in face) for face in f])
    return vs, fs
'''
    anchor = "DETAIL_PARTS = []\n"
    if crlf(anchor, t) not in t:
        raise SystemExit("ERROR layout DETAIL_PARTS anchor missing")
    t = t.replace(crlf(anchor, t), crlf(HELPER + "\n" + anchor, t), 1)
    t = t.replace(str(OLD_T), str(NEW_T))
    t = t.replace("6968", "7256")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-case + door extras ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''        if name == "Tarp_Canopy":
            vs, fs = L.gen_prism(prm, (pos[0], 4.25, pos[2]), (2.0, 0.1, 1.8))
        else:
'''
    new_base = '''        if name == "Tarp_Canopy":
            vs, fs = L.gen_prism(prm, (pos[0], 4.25, pos[2]), (2.0, 0.1, 1.8))
        elif name == "Generator":
            vs, fs = L.gen_prism(prm, (0.6, 0.4, -1.8), (1.1, 0.8, 0.6))
        elif name == "Battery_Bank":
            vs, fs = L.gen_prism(prm, (0.75, 0.3, 1.75), (0.9, 0.6, 0.7))
        else:
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    old_tail = '''        ev, ef = L.roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = L.roof_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.door_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    if crlf(old_tail, t) not in t:
        raise SystemExit("ERROR build extras tail anchor missing")
    t = t.replace(crlf(old_tail, t), crlf(new_tail, t), 1)
    t = MARKER + "\n" + t
    write(BUILD, t)
    print("patched:", BUILD)

# ---------------- paint: clean generator, battery, ladder rail, rung --------
NEW_GEN = '''def paint_generator(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp grille, door seams, fasteners.
    light = mix(col, (246, 186, 128), 0.42)
    dark = mix(col, RUST, 0.55)
    deep = mix(RUST, (40, 20, 10), 0.50)
    grille = SEAM
    grille_l = mix(SEAM, (200, 208, 214), 0.35)
    cap = DARK
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.rect(0.0, 0.12, 1.0, 0.68, col)
    t.rect(0.0, 0.68, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.09, cap)
    t.rect(0.0, 0.0, 1.0, 0.025, mix(cap, SEAM, 0.40))
    t.rect(0.0, 0.09, 1.0, 0.115, deep)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(dark, deep, 0.40))
    # steel grille: crisp horizontal slats on the right half
    gx0, gx1, gy0, gy1 = 0.56, 0.92, 0.18, 0.80
    t.rect(gx0 - 0.02, gy0 - 0.02, gx1 + 0.02, gy1 + 0.02, deep)
    t.rect(gx0, gy0, gx1, gy1, mix(grille, deep, 0.30))
    for k in range(9):
        v = gy0 + (gy1 - gy0) * k / 8.0
        t.rect(gx0, v - 0.022, gx1, v + 0.022, grille)
        t.rect(gx0, v - 0.022, gx1, v - 0.010, grille_l)
        t.line([(gx0, v + 0.026), (gx1, v + 0.026)], deep, 1.4)
    # blank label plate on the left half (no lettering)
    lx0, lx1, ly0, ly1 = 0.08, 0.44, 0.24, 0.52
    t.rect(lx0 - 0.018, ly0 - 0.018, lx1 + 0.018, ly1 + 0.018, deep)
    t.rect(lx0, ly0, lx1, ly1, mix(CREAM, col, 0.35))
    t.rect(lx0, ly0, lx1, ly0 + (ly1 - ly0) * 0.25, mix(CREAM, (255, 250, 235), 0.40))
    t.line([(lx0 + 0.04, ly0 + 0.075), (lx1 - 0.06, ly0 + 0.075)], mix(SAND, deep, 0.25), 1.4)
    t.line([(lx0 + 0.04, ly0 + 0.040), (lx1 - 0.12, ly0 + 0.040)], mix(SAND, deep, 0.20), 1.2)
    # recoil handle, filler cap and switch paint
    t.ell(0.26, 0.68, 0.075, 0.050, deep)
    t.ell(0.26, 0.68, 0.050, 0.032, cap)
    t.ell(0.24, 0.66, 0.018, 0.012, mix(cap, grille_l, 0.40))
    t.rect(0.10, 0.76, 0.20, 0.86, deep)
    t.rect(0.115, 0.775, 0.185, 0.845, RUST)
    t.rect(0.115, 0.775, 0.185, 0.795, mix(RUST, (240, 190, 150), 0.35))
    # service door seams and small fasteners
    t.rect(0.22, 0.10, 0.24, 0.70, deep)
    t.rect(0.86, 0.10, 0.88, 0.70, deep)
    t.rect(0.24, 0.68, 0.86, 0.70, deep)
    t.rect(0.24, 0.10, 0.86, 0.12, deep)
    for (fu, fv) in ((0.06, 0.16), (0.06, 0.50), (0.06, 0.84), (0.94, 0.16),
                     (0.94, 0.50), (0.94, 0.84), (0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)
        t.rect(fu - 0.006, fv - 0.006, fu + 0.003, fv + 0.003, grille_l)


'''

NEW_BATT = '''def paint_battery(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp cabinet door seams, fasteners.
    light = mix(col, STEEL_L, 0.55)
    dark = mix(col, (18, 22, 28), 0.50)
    deep = mix(col, (10, 12, 16), 0.60)
    warn = BRASS
    warn_l = mix(BRASS, (255, 240, 180), 0.40)
    cable = RUST
    cable_l = mix(RUST, (240, 170, 130), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.rect(0.0, 0.12, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, dark)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.40))
    t.rect(0.0, 0.10, 1.0, 0.125, deep)
    t.rect(0.0, 0.92, 1.0, 1.0, mix(dark, deep, 0.35))
    for u in (0.0, 0.94):
        t.rect(u, 0.10, u + 0.06, 0.92, mix(col, dark, 0.35))
    for (u, v) in ((0.04, 0.05), (0.96, 0.05), (0.04, 0.95), (0.96, 0.95)):
        t.ell(u, v, 0.030, 0.028, mix(col, (220, 226, 232), 0.45))
        t.ell(u, v, 0.014, 0.013, deep)
    # dark vent panel with crisp slots on the left
    t.rect(0.10, 0.22, 0.40, 0.60, deep)
    t.rect(0.115, 0.235, 0.385, 0.585, DARK)
    for k in range(5):
        v = 0.27 + k * 0.065
        t.rect(0.14, v, 0.36, v + 0.028, deep)
        t.rect(0.14, v, 0.36, v + 0.009, mix(SEAM, (200, 208, 214), 0.30))
    # blank warning strip paint: two blank bands only, no text
    t.rect(0.10, 0.70, 0.62, 0.86, deep)
    t.rect(0.112, 0.712, 0.608, 0.848, warn)
    t.rect(0.112, 0.712, 0.608, 0.752, warn_l)
    for k in range(4):
        u = 0.16 + k * 0.11
        t.poly([(u, 0.712), (u + 0.05, 0.712), (u + 0.03, 0.848), (u - 0.02, 0.848)], mix(DARK, col, 0.40))
    t.rect(0.112, 0.712, 0.608, 0.722, mix(warn, (255, 255, 255), 0.30))
    # cables paint: two thick cables looping from the terminals
    for (u0, v0) in ((0.54, 0.14), (0.68, 0.14)):
        pts = [(u0, v0), (u0 + 0.03, v0 + 0.22), (u0 + 0.12, v0 + 0.40), (u0 + 0.10, v0 + 0.60)]
        t.line(pts, deep, 6.5)
        t.line(pts, cable, 4.4)
        t.line([(p[0] - 0.018, p[1]) for p in pts], cable_l, 1.2)
        t.ell(u0, v0, 0.045, 0.035, deep)
        t.ell(u0, v0, 0.032, 0.024, mix(SEAM, (220, 226, 232), 0.45))
    # cabinet door seams and small fasteners
    t.rect(0.44, 0.12, 0.46, 0.88, deep)
    t.rect(0.88, 0.12, 0.90, 0.88, deep)
    t.rect(0.46, 0.86, 0.88, 0.88, deep)
    t.rect(0.46, 0.12, 0.88, 0.14, deep)
    for (fu, fv) in ((0.06, 0.16), (0.06, 0.50), (0.06, 0.84), (0.94, 0.16),
                     (0.94, 0.50), (0.94, 0.84), (0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.010, fv - 0.010, fu + 0.010, fv + 0.010, deep)
        t.rect(fu - 0.006, fv - 0.006, fu + 0.003, fv + 0.003, mix(SEAM, (200, 208, 214), 0.35))


'''

NEW_LRAIL = '''def paint_ladder_rail(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp grain lines, bolt marks.
    light = mix(col, (214, 184, 160), 0.40)
    dark = mix(col, WOOD, 0.55)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    bolt = SEAM
    bolt_l = mix(SEAM, (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.12, light)
    t.rect(0.0, 0.12, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(6):
        u = 0.12 + k * 0.14
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(WOOD, deep, 0.30), 1.2)
    for k in range(8):
        v = 0.12 + k * (0.76 / 7.0)
        t.ell(0.50, v, 0.16, 0.020, bolt)
        t.ell(0.48, v - 0.004, 0.07, 0.009, bolt_l)
        t.rect(0.12, v - 0.008, 0.34, v + 0.008, mix(bolt, deep, 0.30))
    for (fu, fv) in ((0.08, 0.06), (0.92, 0.06), (0.08, 0.94), (0.92, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, bolt_l)


'''

NEW_RUNG = '''def paint_rung(t, col, rng):
    # DOORS-PASS-6: 3 clean value bands, crisp tread marks, fasteners.
    light = mix(col, WOOD_W, 0.55)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.20, mix(col, light, 0.40))
    t.rect(0.0, 0.20, 1.0, 0.24, deep)
    t.rect(0.0, 0.24, 1.0, 0.72, col)
    t.rect(0.0, 0.72, 1.0, 1.0, mix(dark, deep, 0.35))
    for k in range(4):
        u = 0.16 + k * 0.22
        t.rect(u, 0.04, u + 0.10, 0.16, mix(light, (255, 250, 235), 0.25))
        t.rect(u, 0.04, u + 0.10, 0.07, mix(col, dark, 0.30))
    for k in range(3):
        v = 0.36 + k * 0.12
        t.line([(0.08, v), (0.92, v)], mix(WOOD, deep, 0.35), 1.2)
    for (fu, fv) in ((0.06, 0.10), (0.94, 0.10), (0.06, 0.90), (0.94, 0.90)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(SEAM, (200, 208, 214), 0.35))


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_generator", NEW_GEN), ("paint_battery", NEW_BATT),
                         ("paint_ladder_rail", NEW_LRAIL), ("paint_rung", NEW_RUNG)):
        s = t.index("def " + fname + "(")
        e = t.find("\ndef ", s + 5)
        if e == -1:
            raise SystemExit("ERROR next def missing after " + fname)
        t = t[:s] + newfn + t[e + 1:]
    t = MARKER + "\n" + t
    write(ATLAS, t)
    print("patched:", ATLAS)

# ---------------- spec rows + budget ----------------------------------------
t = read(SPEC)
if "DOORS-PASS-6-beacon-tower" not in t:
    reps = [
        ("| Generator | portable generator | 1.1 × 0.8 × 0.6 | 0.6, 0.4, -1.8 | #C97A3F + #A6512A + #56606A grille + #43332A cap | 200 | hull |",
         "| Generator | portable generator with recessed service door in raised frame | 1.13 × 0.8 × 0.6 | 0.615, 0.4, -1.8 | #C97A3F + #A6512A + #56606A grille + #43332A cap | 272 | hull |"),
        ("| Battery_Bank | battery bank case with cables paint | 0.9 × 0.6 × 0.7 | 0.75, 0.3, 1.75 | #56606A + #43332A + #C9AA56 warning strip paint + #A6512A cables paint | 120 | hull |",
         "| Battery_Bank | battery bank case with recessed cabinet door in raised frame and cables paint | 0.9 × 0.6 × 0.74 | 0.75, 0.3, 1.73 | #56606A + #43332A + #C9AA56 warning strip paint + #A6512A cables paint | 192 | hull |"),
        ("paint tris 3484 / cap 6000; ink tris 3484; total 6968 / cap 20000",
         "paint tris 3628 / cap 6000; ink tris 3628; total 7256 / cap 20000"),
    ]
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-beacon-tower -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "DOORS-PASS-6-beacon-tower" not in t:
    reps = [
        ("paint 3,484 tris (spec budget 3,484, every row exact; cap 6,000), ink 3,484 tris, total 6,968 (cap 20,000)",
         "paint 3,628 tris (spec budget 3,628, every row exact; cap 6,000), ink 3,628 tris, total 7,256 (cap 20,000)"),
        ("`source_tris=3484`", "`source_tris=3628`"),
        ("summing 3,484", "summing 3,628"),
        ("src 1,848 verts / 3,484 tris", "src 1,944 verts / 3,628 tris"),
        ("Generator x 0.05..1.15, y 0..0.8, z -2.1..-1.3 on the ground",
         "Generator x 0.05..1.18, y 0..0.8, z -2.1..-1.5 on the ground (service door on +X side, frame x 1.15..1.17, recessed leaf x 1.15..1.16)"),
        ("Battery_Bank x 0.3..1.2, y 0..0.6, z 1.4..2.1 on the ground",
         "Battery_Bank x 0.3..1.2, y 0..0.6, z 1.36..2.1 on the ground (cabinet door frame front z 1.37, recessed leaf z 1.385)"),
        ("Generator rect fan k=25 = 200", "Generator rect fan k=25 = 200 + 6 door boxes = 272"),
        ("Battery_Bank rect fan k=15 = 120", "Battery_Bank rect fan k=15 = 120 + 6 door boxes = 192"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- DOORS-PASS-6-beacon-tower -->\n"
    write(README, t)
    print("patched:", README)

# ---------------- atlas rebuild + luma lift ---------------------------------
r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        l601 = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
        l709 = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if l601 < 42.0 or l709 < 42.0:
            k = int(math.ceil(max(42.0 - l601, 42.0 - l709)))
            px[xx, yy] = (min(255, r0 + k), min(255, g0 + k), min(255, b0 + k))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR atlas luma %.2f" % mn)

# ---------------- validate geometry / AABB / tris ---------------------------
spec_l = importlib.util.spec_from_file_location("beacon_layout", LAYOUT)
L = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(L)
src_build = read(BUILD)
fn = {n.name: n for n in ast.parse(src_build).body if isinstance(n, ast.FunctionDef)}
mod = ast.Module(body=[fn["build_geom"]], type_ignores=[])
ns = {"L": L}
exec(compile(mod, BUILD, "exec"), ns)
for nm in ("Generator", "Battery_Bank"):
    p = L.PART_BY_NAME[nm]
    size, pos = p[2], p[3]
    allv, allf = ns["build_geom"](p)
    got = sum(len(f) - 2 for f in allf)
    if got != p[5]:
        raise SystemExit("ERROR %s tris %d != %d" % (nm, got, p[5]))
    for k in range(3):
        lo = min(v[k] for v in allv); hi = max(v[k] for v in allv)
        wlo = pos[k] - size[k] * 0.5; whi = pos[k] + size[k] * 0.5
        if abs(lo - wlo) > 1e-6 or abs(hi - whi) > 1e-6:
            raise SystemExit("ERROR %s axis %d AABB %.5f..%.5f != %.5f..%.5f"
                             % (nm, k, lo, hi, wlo, whi))
verts = 0; total = 0
for pp in L.PARTS:
    vs, fs = ns["build_geom"](pp)
    verts += len(vs); total += sum(len(f) - 2 for f in fs)
print("OK total paint tris", total, "src verts", verts)
if total != NEW_T:
    raise SystemExit("ERROR total paint tris %d != %d" % (total, NEW_T))
print("done")
