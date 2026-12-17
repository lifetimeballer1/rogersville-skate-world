"""WALLS / TRIM pass for beacon-tower (branch model/beacon-tower).

Run after apply5_roof and apply6_doors from the repo root:
    python models/fixpass/beacon-tower/apply7_walls.py

WALLS/TRIM only: Legs get raised base/cap collars, Braces get a raised centre
rail, Deck gets a raised perimeter fascia band, Rail_Posts get raised caps.
Clean paint for leg, brace, deck, post and rail tiles (3 value bands, crisp
seams, small fastener marks; no hatch, blobs or wear).
Sync all tri counts 3628 -> 3868, spec rows and README counts.
Idempotent marker WALLS-PASS-7-beacon-tower.
"""
import ast, importlib.util, math, os, re, subprocess, sys

LAYOUT = os.path.join("models", "beacon-tower", "build", "layout.py")
BUILD = os.path.join("models", "beacon-tower", "build", "build_beacon_tower.py")
ATLAS = os.path.join("models", "beacon-tower", "build", "paint_atlas.py")
SPEC = os.path.join("models", "specs", "beacon-tower.md")
README = os.path.join("models", "README.md")
PNG = os.path.join("models", "beacon-tower", "beacon-tower-paint.png")
MARKER = "# WALLS-PASS-7-beacon-tower"
OLD_T = 3628
NEW_T = 3868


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


# ---------------- layout: rows + wall_extras helper + totals ----------------
t = read(LAYOUT)
if MARKER in t:
    print("skip (already fixed):", LAYOUT)
else:
    reps = []
    for nm, x, z in (("Leg_FL", -1.2, -1.2), ("Leg_FR", 1.2, -1.2),
                     ("Leg_BL", -1.2, 1.2), ("Leg_BR", 1.2, 1.2)):
        reps.append((f'    ("{nm}", "Paint", (0.22, 2.8, 0.22), ({x}, 1.65, {z}), "#907060", 70, "prism",',
                     f'    ("{nm}", "Paint", (0.26, 2.8, 0.26), ({x}, 1.65, {z}), "#907060", 94, "prism",'))
    reps += [
        ('    ("Brace_Front", "Paint", (2.3, 1.6, 0.1), (0.0, 1.6, -1.2), "#907060", 70, "prism",',
         '    ("Brace_Front", "Paint", (2.3, 1.6, 0.12), (0.0, 1.6, -1.2), "#907060", 82, "prism",'),
        ('    ("Brace_Back", "Paint", (2.3, 1.6, 0.1), (0.0, 1.6, 1.2), "#907060", 70, "prism",',
         '    ("Brace_Back", "Paint", (2.3, 1.6, 0.12), (0.0, 1.6, 1.2), "#907060", 82, "prism",'),
        ('    ("Brace_Left", "Paint", (0.1, 1.6, 2.3), (-1.2, 1.6, 0.0), "#907060", 70, "prism",',
         '    ("Brace_Left", "Paint", (0.12, 1.6, 2.3), (-1.2, 1.6, 0.0), "#907060", 82, "prism",'),
        ('    ("Brace_Right", "Paint", (0.1, 1.6, 2.3), (1.2, 1.6, 0.0), "#907060", 70, "prism",',
         '    ("Brace_Right", "Paint", (0.12, 1.6, 2.3), (1.2, 1.6, 0.0), "#907060", 82, "prism",'),
        ('    ("Deck", "Paint", (2.8, 0.2, 2.8), (0.0, 3.15, 0.0), "#8C7A64", 280, "prism",',
         '    ("Deck", "Paint", (2.84, 0.2, 2.84), (0.0, 3.15, 0.0), "#8C7A64", 328, "prism",'),
    ]
    for nm, x, z in (("Rail_Post_FL", -1.35, -1.35), ("Rail_Post_FR", 1.35, -1.35),
                     ("Rail_Post_BL", -1.35, 1.35), ("Rail_Post_BR", 1.35, 1.35)):
        reps.append((f'    ("{nm}", "Paint", (0.1, 1.0, 0.1), ({x}, 3.75, {z}), "#6A5040", 48, "prism",',
                     f'    ("{nm}", "Paint", (0.12, 1.04, 0.12), ({x}, 3.77, {z}), "#6A5040", 60, "prism",'))
    for old, new in reps:
        if crlf(old, t) not in t:
            raise SystemExit("ERROR layout row anchor missing: " + old[:50])
        t = t.replace(crlf(old, t), crlf(new, t), 1)
    HELPER = '''

# WALLS-PASS-7-beacon-tower: raised collars, brace rail, deck fascia, post caps.
def wall_extras(name):
    boxes = []
    if name in ("Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR"):
        cx = -1.2 if name.endswith("L") else 1.2
        cz = -1.2 if name[-2] == "F" else 1.2
        boxes = [
            (cx - 0.13, cx + 0.13, 0.25, 0.35, cz - 0.13, cz + 0.13),   # base collar
            (cx - 0.13, cx + 0.13, 2.95, 3.05, cz - 0.13, cz + 0.13),   # cap collar
        ]
    elif name == "Brace_Front":
        boxes = [(-1.15, 1.15, 1.52, 1.68, -1.26, -1.14)]
    elif name == "Brace_Back":
        boxes = [(-1.15, 1.15, 1.52, 1.68, 1.14, 1.26)]
    elif name == "Brace_Left":
        boxes = [(-1.26, -1.14, 1.52, 1.68, -1.15, 1.15)]
    elif name == "Brace_Right":
        boxes = [(1.14, 1.26, 1.52, 1.68, -1.15, 1.15)]
    elif name == "Deck":
        boxes = [
            (-1.42, 1.42, 3.05, 3.15, -1.42, -1.40),   # front fascia
            (-1.42, 1.42, 3.05, 3.15, 1.40, 1.42),     # back fascia
            (-1.42, -1.40, 3.05, 3.15, -1.40, 1.40),   # left fascia
            (1.40, 1.42, 3.05, 3.15, -1.40, 1.40),     # right fascia
        ]
    elif name in ("Rail_Post_FL", "Rail_Post_FR", "Rail_Post_BL", "Rail_Post_BR"):
        cx = -1.35 if name.endswith("L") else 1.35
        cz = -1.35 if name[-2] == "F" else 1.35
        boxes = [(cx - 0.06, cx + 0.06, 4.25, 4.29, cz - 0.06, cz + 0.06)]
    if not boxes:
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
    t = t.replace("7256", "7736")
    t = MARKER + "\n" + t
    write(LAYOUT, t)
    print("patched:", LAYOUT)

# ---------------- build: base special-cases + wall extras ----------------
t = read(BUILD)
if MARKER in t:
    print("skip (already fixed):", BUILD)
else:
    old_base = '''        elif name == "Battery_Bank":
            vs, fs = L.gen_prism(prm, (0.75, 0.3, 1.75), (0.9, 0.6, 0.7))
        else:
'''
    new_base = '''        elif name == "Battery_Bank":
            vs, fs = L.gen_prism(prm, (0.75, 0.3, 1.75), (0.9, 0.6, 0.7))
        elif name in ("Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR"):
            vs, fs = L.gen_prism(prm, pos, (0.22, 2.8, 0.22))
        elif name in ("Brace_Front", "Brace_Back"):
            vs, fs = L.gen_prism(prm, pos, (2.3, 1.6, 0.1))
        elif name in ("Brace_Left", "Brace_Right"):
            vs, fs = L.gen_prism(prm, pos, (0.1, 1.6, 2.3))
        elif name == "Deck":
            vs, fs = L.gen_prism(prm, pos, (2.8, 0.2, 2.8))
        elif name in ("Rail_Post_FL", "Rail_Post_FR", "Rail_Post_BL", "Rail_Post_BR"):
            vs, fs = L.gen_prism(prm, pos, (0.1, 1.0, 0.1))
        else:
'''
    if crlf(old_base, t) not in t:
        raise SystemExit("ERROR build base anchor missing")
    t = t.replace(crlf(old_base, t), crlf(new_base, t), 1)
    old_tail = '''        ev, ef = L.door_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        return vs, fs
'''
    new_tail = '''        ev, ef = L.door_extras(name)
        if ev:
            off = len(vs)
            vs = list(vs) + list(ev)
            fs = list(fs) + [tuple(off + i for i in face) for face in ef]
        ev, ef = L.wall_extras(name)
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

# ---------------- paint: clean leg, brace, deck, post, rail ----------------
NEW_LEG = '''def paint_leg(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp grain lines, bolt bands.
    light = mix(col, (214, 184, 160), 0.40)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    bolt = SEAM
    bolt_l = mix(SEAM, (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(6):
        u = 0.12 + k * 0.15
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(WOOD, deep, 0.30), 1.2)
    for v in (0.14, 0.50, 0.86):
        t.rect(0.0, v - 0.035, 1.0, v + 0.035, mix(SEAM, deep, 0.30))
        t.rect(0.0, v - 0.035, 1.0, v - 0.018, bolt_l)
        t.rect(0.0, v + 0.018, 1.0, v + 0.035, mix(SEAM, (16, 18, 22), 0.35))
        for u in (0.28, 0.72):
            t.ell(u, v, 0.075, 0.030, bolt)
            t.ell(u - 0.015, v - 0.008, 0.035, 0.014, bolt_l)


'''

NEW_BRACE = '''def paint_brace(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp frame and X-brace, bolts.
    light = mix(col, (214, 184, 160), 0.40)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    xc = mix(WOOD, (40, 28, 18), 0.45)
    xc_l = mix(col, light, 0.30)
    bolt = SEAM
    bolt_l = mix(SEAM, (200, 208, 214), 0.35)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for (u0, v0, u1, v1) in ((0.0, 0.0, 1.0, 0.10), (0.0, 0.90, 1.0, 1.0),
                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0)):
        t.rect(u0, v0, u1, v1, mix(col, dark, 0.35))
    t.rect(0.0, 0.0, 1.0, 0.03, light)
    t.rect(0.0, 0.0, 0.03, 1.0, light)
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.8)
    t.line([(0.08, 0.0), (0.08, 1.0)], deep, 1.8)
    t.line([(0.92, 0.0), (0.92, 1.0)], deep, 1.8)
    for (a, b) in (((0.10, 0.12), (0.90, 0.88)), ((0.90, 0.12), (0.10, 0.88))):
        t.line([a, b], deep, 7.5)
        t.line([a, b], xc, 5.6)
        t.line([(a[0] + 0.02, a[1] + 0.02), (b[0] + 0.02, b[1] + 0.02)], xc_l, 1.4)
    for (u, v) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94), (0.50, 0.50)):
        t.ell(u, v, 0.055, 0.055, bolt)
        t.ell(u - 0.012, v - 0.012, 0.028, 0.028, bolt_l)
        t.ell(u, v, 0.03, 0.03, mix(SEAM, deep, 0.35))


'''

NEW_DECK = '''def paint_deck(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp plank seams, small fasteners.
    light = mix(col, WOOD_W, 0.60)
    dark = mix(col, WOOD, 0.60)
    deep = mix(WOOD, (24, 16, 10), 0.50)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    n = 9
    for k in range(1, n):
        v = k / float(n)
        t.line([(0.0, v), (1.0, v)], deep, 2.2)
        t.line([(0.0, v - 0.010), (1.0, v - 0.010)], mix(col, light, 0.45), 1.0)
        t.line([(0.0, v + 0.012), (1.0, v + 0.012)], mix(col, dark, 0.40), 1.0)
    for k in range(n):
        v0 = k / float(n); v1 = (k + 1) / float(n)
        off = 0.5 if k % 2 == 0 else 0.0
        for j in range(3):
            u = (j + 0.5 + off) / 3.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.6)
    for (fu, fv) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94),
                     (0.50, 0.06), (0.50, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(SEAM, (200, 208, 214), 0.35))


'''

NEW_POST = '''def paint_post(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp grain lines, cap band.
    light = mix(col, TAN_D, 0.45)
    dark = mix(col, DARK, 0.55)
    deep = mix(DARK, (10, 8, 6), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(4):
        u = 0.16 + k * 0.22
        t.line([(u, 0.04), (u + 0.02, 0.96)], mix(col, deep, 0.30), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.07, DARK)
    t.rect(0.0, 0.0, 1.0, 0.02, mix(DARK, SEAM, 0.40))
    t.rect(0.0, 0.07, 1.0, 0.09, deep)
    t.rect(0.0, 0.93, 1.0, 1.0, mix(DARK, col, 0.35))
    for (fu, fv) in ((0.50, 0.04), (0.50, 0.96)):
        t.rect(fu - 0.05, fv - 0.012, fu + 0.05, fv + 0.012, deep)
        t.rect(fu - 0.03, fv - 0.006, fu + 0.03, fv + 0.006, mix(SEAM, (200, 208, 214), 0.35))


'''

NEW_RAIL = '''def paint_rail(t, col, rng):
    # WALLS-PASS-7: 3 clean value bands, crisp grain lines, fasteners.
    light = mix(col, TAN_D, 0.55)
    dark = mix(col, DARK, 0.50)
    deep = mix(DARK, (10, 8, 6), 0.45)
    t.fill(col)
    t.rect(0.0, 0.0, 1.0, 0.14, light)
    t.rect(0.0, 0.14, 1.0, 0.70, col)
    t.rect(0.0, 0.70, 1.0, 1.0, dark)
    for k in range(5):
        v = 0.20 + k * 0.14
        t.line([(0.04, v), (0.96, v)], mix(col, deep, 0.30), 1.2)
    t.rect(0.0, 0.0, 1.0, 0.14, mix(col, light, 0.35))
    t.rect(0.0, 0.14, 1.0, 0.17, deep)
    t.rect(0.0, 0.88, 1.0, 1.0, mix(dark, deep, 0.35))
    for (fu, fv) in ((0.06, 0.07), (0.94, 0.07), (0.06, 0.94), (0.94, 0.94)):
        t.rect(fu - 0.012, fv - 0.012, fu + 0.012, fv + 0.012, deep)
        t.rect(fu - 0.007, fv - 0.007, fu + 0.004, fv + 0.004, mix(SEAM, (200, 208, 214), 0.35))


'''

t = read(ATLAS)
if MARKER in t:
    print("skip (already fixed):", ATLAS)
else:
    for fname, newfn in (("paint_leg", NEW_LEG), ("paint_brace", NEW_BRACE),
                         ("paint_deck", NEW_DECK), ("paint_post", NEW_POST),
                         ("paint_rail", NEW_RAIL)):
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
if "WALLS-PASS-7-beacon-tower" not in t:
    reps = [
        ("| Leg_FL | timber scaffold leg | 0.22 × 2.8 × 0.22 | -1.2, 1.65, -1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 70 | hull |",
         "| Leg_FL | timber scaffold leg with raised base and cap collars | 0.26 × 2.8 × 0.26 | -1.2, 1.65, -1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |"),
        ("| Leg_FR | timber scaffold leg | 0.22 × 2.8 × 0.22 | 1.2, 1.65, -1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 70 | hull |",
         "| Leg_FR | timber scaffold leg with raised base and cap collars | 0.26 × 2.8 × 0.26 | 1.2, 1.65, -1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |"),
        ("| Leg_BL | timber scaffold leg | 0.22 × 2.8 × 0.22 | -1.2, 1.65, 1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 70 | hull |",
         "| Leg_BL | timber scaffold leg with raised base and cap collars | 0.26 × 2.8 × 0.26 | -1.2, 1.65, 1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |"),
        ("| Leg_BR | timber scaffold leg | 0.22 × 2.8 × 0.22 | 1.2, 1.65, 1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 70 | hull |",
         "| Leg_BR | timber scaffold leg with raised base and cap collars | 0.26 × 2.8 × 0.26 | 1.2, 1.65, 1.2 | #907060 + #6A5040 grain + #56606A bolt paint | 94 | hull |"),
        ("| Brace_Front | X-braced front scaffold panel | 2.3 × 1.6 × 0.1 | 0, 1.6, -1.2 | #907060 + #6A5040 X-brace paint + #56606A bolts | 70 | hull |",
         "| Brace_Front | X-braced front scaffold panel with raised centre rail | 2.3 × 1.6 × 0.12 | 0, 1.6, -1.2 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |"),
        ("| Brace_Back | X-braced back scaffold panel | 2.3 × 1.6 × 0.1 | 0, 1.6, 1.2 | #907060 + #6A5040 X-brace paint + #56606A bolts | 70 | hull |",
         "| Brace_Back | X-braced back scaffold panel with raised centre rail | 2.3 × 1.6 × 0.12 | 0, 1.6, 1.2 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |"),
        ("| Brace_Left | X-braced side scaffold panel | 0.1 × 1.6 × 2.3 | -1.2, 1.6, 0 | #907060 + #6A5040 X-brace paint + #56606A bolts | 70 | hull |",
         "| Brace_Left | X-braced side scaffold panel with raised centre rail | 0.12 × 1.6 × 2.3 | -1.2, 1.6, 0 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |"),
        ("| Brace_Right | X-braced side scaffold panel | 0.1 × 1.6 × 2.3 | 1.2, 1.6, 0 | #907060 + #6A5040 X-brace paint + #56606A bolts | 70 | hull |",
         "| Brace_Right | X-braced side scaffold panel with raised centre rail | 0.12 × 1.6 × 2.3 | 1.2, 1.6, 0 | #907060 + #6A5040 X-brace paint + #56606A bolts | 82 | hull |"),
        ("| Deck | timber platform deck at 3.2 m | 2.8 × 0.2 × 2.8 | 0, 3.15, 0 | #8C7A64 + #6A5040 plank seams + #B59E78 worn + #5A7830 moss paint | 280 | hull |",
         "| Deck | timber platform deck at 3.2 m with raised perimeter fascia | 2.84 × 0.2 × 2.84 | 0, 3.15, 0 | #8C7A64 + #6A5040 plank seams + #B59E78 worn + #5A7830 moss paint | 328 | hull |"),
        ("paint tris 3628 / cap 6000; ink tris 3628; total 7256 / cap 20000",
         "paint tris 3868 / cap 6000; ink tris 3868; total 7736 / cap 20000"),
    ]
    for nm, x, z in (("Rail_Post_FL", -1.35, -1.35), ("Rail_Post_FR", 1.35, -1.35),
                     ("Rail_Post_BL", -1.35, 1.35), ("Rail_Post_BR", 1.35, 1.35)):
        reps.append((f"| {nm} | deck rail post | 0.1 × 1 × 0.1 | {x:g}, 3.75, {z:g} | #6A5040 + #43332A | 48 | hull |",
                     f"| {nm} | deck rail post with raised cap | 0.12 × 1.04 × 0.12 | {x:g}, 3.77, {z:g} | #6A5040 + #43332A | 60 | hull |"))
    for old, new in reps:
        if old not in t:
            print("note spec not found:", old[:55])
        t = t.replace(old, new)
    t = t.replace("- [x] ", "- [ ] ")
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-7-beacon-tower -->\n"
    write(SPEC, t)
    print("patched:", SPEC)

# ---------------- README counts ---------------------------------------------
t = read(README)
if "WALLS-PASS-7-beacon-tower" not in t:
    reps = [
        ("paint 3,628 tris (spec budget 3,628, every row exact; cap 6,000), ink 3,628 tris, total 7,256 (cap 20,000)",
         "paint 3,868 tris (spec budget 3,868, every row exact; cap 6,000), ink 3,868 tris, total 7,736 (cap 20,000)"),
        ("`source_tris=3628`", "`source_tris=3868`"),
        ("summing 3,628", "summing 3,868"),
        ("src 1,944 verts / 3,628 tris", "src 2,104 verts / 3,868 tris"),
        ("Deck x -1.4..1.4, y 3.05..3.25, z -1.4..1.4 on the leg tops y 3.05",
         "Deck x -1.42..1.42, y 3.05..3.25, z -1.42..1.42 on the leg tops y 3.05"),
        ("Leg_FL/FR/BL/BR x +-1.2+-0.11, y 0.25..3.05, z +-1.2+-0.11 on the footing tops",
         "Leg_FL/FR/BL/BR x +-1.2+-0.13, y 0.25..3.05, z +-1.2+-0.13 on the footing tops"),
        ("Brace_Front/Back x -1.15..1.15, y 0.8..2.4, z -1.25..-1.15 / 1.15..1.25 and Brace_Left/Right x -1.25..-1.15 / 1.15..1.25, y 0.8..2.4, z -1.15..1.15 (overlap the legs)",
         "Brace_Front/Back x -1.15..1.15, y 0.8..2.4, z -1.26..-1.14 / 1.14..1.26 and Brace_Left/Right x -1.26..-1.14 / 1.14..1.26, y 0.8..2.4, z -1.15..1.15 (overlap the legs)"),
        ("Rail_Post_FL/FR/BL/BR x +-1.35+-0.05, y 3.25..4.25, z +-1.35+-0.05 on the deck top y 3.25",
         "Rail_Post_FL/FR/BL/BR x +-1.35+-0.06, y 3.25..4.29, z +-1.35+-0.06 on the deck top y 3.25"),
        ("Deck rect fan k=35 = 280", "Deck rect fan k=35 = 280 + 4 fascia boxes = 328"),
        ("Leg pent fan k=7 = 70 each", "Leg pent fan k=7 = 70 + 2 collar boxes = 94 each"),
        ("Brace pent fan k=7 = 70 each", "Brace pent fan k=7 = 70 + 1 rail box = 82 each"),
        ("Rail_Post rect fan k=6 = 48 each", "Rail_Post rect fan k=6 = 48 + 1 cap box = 60 each"),
    ]
    for old, new in reps:
        if old not in t:
            print("note README not found:", old[:55])
        t = t.replace(old, new)
    t = t.rstrip("\n") + "\n\n<!-- WALLS-PASS-7-beacon-tower -->\n"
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
for nm in ("Leg_FL", "Leg_FR", "Leg_BL", "Leg_BR", "Brace_Front", "Brace_Back",
           "Brace_Left", "Brace_Right", "Deck", "Rail_Post_FL", "Rail_Post_FR",
           "Rail_Post_BL", "Rail_Post_BR"):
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
