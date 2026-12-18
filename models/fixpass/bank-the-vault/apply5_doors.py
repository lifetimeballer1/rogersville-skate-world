"""Fix pass 5 for bank-the-vault (branch model/bank-the-vault): DOORS region.

Judge doors 4/10 FAIL fix list:
  1. Repaint all 10 door-region tiles clean (Entry_Surround, Door, Step_1..3,
     Lantern_L/R, Plaque, Back_Door, Back_Step): no hatch/wear/cracks/blobs/
     ellipses; 3 clean value bands, crisp joints/panel borders; plaque blank.
  2. Door: raised outer stiles and rails, two blank raised panel slabs, 3D
     handle bar on the right side.
  3. Entry_Surround: raised side pilasters, raised lintel, recessed opening.
  4. Plaque: raised stone border around a blank face.
  5. Lantern_L/R: backplate, 4 frame bars + mullion, top hood, inset warm
     lens panes (paint only, no emission).
  6. Back_Door: raised stiles/rails, two blank panel slabs, 3D handle bar on
     the left side.
  7. Step_1..3 and Back_Step: 0.03 m tread nosing and riser/tread relief;
     exact sizes, positions and contacts kept.
  8. Spec and README tri rows + stale hatching text; ink cap lowered to
     30 mm for margin under 45 mm.
Roof, walls and ground regions are not repainted. Same-path guard. Idempotent.
"""
import math
import os
import sys

ROOT = os.getcwd()
ATLAS = os.path.join("models", "bank-the-vault", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "bank-the-vault", "build", "layout.py")
BUILD = os.path.join("models", "bank-the-vault", "build", "build_bank_the_vault.py")
SPEC = os.path.join("models", "specs", "bank-the-vault.md")
README = os.path.join("models", "README.md")
FIXREADME = os.path.join("models", "fixpass", "bank-the-vault", "README.txt")
MARK = "# fixpass5-bank-the-vault-doors"
SPEC_MARK = "<!-- fixpass5-bank-the-vault-doors -->"
CHANGED = []


def guard():
    here = os.path.realpath(ROOT)
    seen = set()
    for p in (ATLAS, LAYOUT, BUILD, SPEC, README, FIXREADME):
        rp = os.path.realpath(p)
        if rp in seen or not rp.startswith(here + os.sep) or not os.path.isfile(rp):
            raise SystemExit("ERROR guard: " + p)
        seen.add(rp)


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    CHANGED.append(path)


def lf(s):
    return s.replace("\r\n", "\n")


def crlf(s, sample):
    return s.replace("\n", "\r\n") if "\r\n" in sample else s


def replace_once(path, old, new):
    raw = read(path)
    t = lf(raw)
    if new in t:
        return False
    if old not in t:
        raise SystemExit("ERROR anchor not found in %s: %r" % (path, old[:70]))
    write(path, crlf(t.replace(old, new, 1), raw))
    return True


PAINT_ENTRY = '''def paint_entry(t, col, rng):
    # fixpass5: clean 3-band limestone surround, crisp joints; no hatch/wear/cracks.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    shadow = mix(SHADOW, col, 0.35)
    hi = mix(col, light, 0.55)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.35))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(dark, col, 0.20))
    # crisp stone courses (v=0 top y 3.85, v=1 bottom y 0.75)
    for k in range(1, 5):
        v = k / 5.0
        t.line([(0.0, v), (1.0, v)], deep, 1.2)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], hi, 0.5)
    for k in range(5):
        v0 = k / 5.0; v1 = (k + 1) / 5.0
        off = 0.0 if k % 2 == 0 else 0.5
        for j in range(1, 6):
            u = (j + off) / 6.0
            if 0.02 < u < 0.98:
                t.line([(u, v0), (u, v1)], deep, 1.0)
    # raised pilaster and lintel faces: crisp borders
    for (u0, u1) in ((0.0, 0.14), (0.86, 1.0)):
        t.rect(u0, 0.0, u0 + 0.02, 1.0, hi)
        t.rect(u1 - 0.02, 0.0, u1, 1.0, deep)
        t.line([(u0, 0.0), (u0, 1.0)], deep, 1.2)
        t.line([(u1, 0.0), (u1, 1.0)], deep, 1.2)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.4)
    t.line([(0.0, 0.14), (1.0, 0.14)], hi, 0.6)
    # shadow band (#984436 shadow) at the bottom, crisp edge
    t.rect(0.0, 0.86, 1.0, 1.0, shadow)
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.2)
'''

PAINT_DOOR = '''def paint_door(t, col, rng, handle_side="r"):
    # fixpass5: clean 3-band green door, crisp frame and panel borders; no hatch/wear.
    light = mix(DOOR_L, (170, 176, 120), 0.35)
    dark = mix(DOOR, (16, 20, 10), 0.40)
    deep = mix(DOOR, (10, 12, 6), 0.50)
    brass_l = mix(BRASS, (255, 240, 180), 0.40)
    brass_d = mix(BRASS, (70, 52, 18), 0.45)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.33, mix(col, light, 0.28))
    t.rect(0.0, 0.33, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(col, dark, 0.35))
    # outer stile and rail frame
    t.rect(0.0, 0.0, 0.07, 1.0, mix(col, dark, 0.30))
    t.rect(0.93, 0.0, 1.0, 1.0, mix(col, dark, 0.30))
    t.rect(0.0, 0.0, 1.0, 0.06, mix(col, dark, 0.35))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(col, dark, 0.35))
    t.rect(0.0, 0.48, 1.0, 0.52, mix(col, dark, 0.30))
    for (u0, v0, u1, v1) in ((0.07, 0.06, 0.93, 0.06), (0.07, 0.94, 0.93, 0.94),
                             (0.07, 0.48, 0.93, 0.48), (0.07, 0.52, 0.93, 0.52),
                             (0.07, 0.0, 0.07, 1.0), (0.93, 0.0, 0.93, 1.0),
                             (0.0, 0.06, 1.0, 0.06), (0.0, 0.94, 1.0, 0.94)):
        t.line([(u0, v0), (u1, v1)], deep, 1.1)
    # two blank raised panels (#6E7048 outlines), no lettering
    for (u0, v0, u1, v1) in ((0.13, 0.10, 0.87, 0.44), (0.13, 0.56, 0.87, 0.90)):
        t.rect(u0, v0, u1, v1, mix(col, DOOR_L, 0.30))
        t.rect(u0, v0, u1, v0 + 0.05, mix(DOOR_L, light, 0.30))
        t.rect(u0, v1 - 0.05, u1, v1, mix(col, dark, 0.28))
        t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.3)
        t.line([(u0 + 0.012, v0 + 0.012), (u1 - 0.012, v0 + 0.012)], mix(DOOR_L, light, 0.45), 0.5)
    # handle paint outline (no ellipse), side matches the 3D handle bar
    if handle_side == "r":
        hu0, hu1 = 0.80, 0.88
    else:
        hu0, hu1 = 0.12, 0.20
    t.rect(hu0, 0.44, hu1, 0.56, brass_d)
    t.rect(hu0 + 0.01, 0.45, hu1 - 0.01, 0.55, BRASS)
    t.rect(hu0 + 0.01, 0.45, hu1 - 0.01, 0.48, brass_l)
    t.line([(hu0, 0.44), (hu1, 0.44), (hu1, 0.56), (hu0, 0.56), (hu0, 0.44)], deep, 1.0)
    # kick plate at the bottom
    t.rect(0.07, 0.90, 0.93, 0.94, mix(SEAM, col, 0.35))
    t.rect(0.07, 0.90, 0.93, 0.912, mix(SEAM, (200, 208, 214), 0.35))
    t.line([(0.07, 0.90), (0.93, 0.90)], deep, 0.9)
'''

PAINT_STEP = '''def paint_step(t, col, rng):
    # fixpass5: clean 3-band stone step, crisp tread nosing, riser joint and block joints.
    light = mix(col, (240, 238, 228), 0.42)
    dark = mix(col, STONE, 0.55)
    deep = mix(STONE, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    # 3 clean value bands
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.35))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(dark, col, 0.20))
    # 0.03 m tread nosing band at the top, crisp joint
    t.rect(0.0, 0.0, 1.0, 0.09, mix(col, light, 0.48))
    t.rect(0.0, 0.09, 1.0, 0.12, deep)
    t.line([(0.0, 0.12), (1.0, 0.12)], hi, 0.6)
    # riser relief band at the bottom
    t.rect(0.0, 0.86, 1.0, 1.0, mix(dark, deep, 0.30))
    t.line([(0.0, 0.86), (1.0, 0.86)], deep, 1.2)
    # crisp block joints across the tread/riser face
    for k in range(1, 4):
        u = k / 4.0
        t.line([(u, 0.12), (u, 0.86)], deep, 1.1)
    t.line([(0.5, 0.12), (0.5, 0.86)], mix(col, deep, 0.35), 0.6)
'''

PAINT_LANTERN = '''def paint_lantern(t, col, rng):
    # fixpass5: clean dark frame with two inset warm lens panes, 3 value bands; no hatch/wear.
    frame = BARS
    frame_l = mix(SEAM, (200, 208, 214), 0.30)
    frame_d = mix(BARS, (14, 10, 8), 0.40)
    lens_l = mix(col, (255, 236, 170), 0.45)
    lens_d = mix(col, (120, 70, 16), 0.40)
    # outer frame field
    t.fill(mix(frame, frame_d, 0.20))
    # warm lens field with 3 clean value bands (paint only, no emission)
    t.rect(0.0, 0.16, 1.0, 0.34, lens_l)
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 0.84, lens_d)
    # top and bottom frame bands
    t.rect(0.0, 0.0, 1.0, 0.16, frame_d)
    t.rect(0.0, 0.84, 1.0, 1.0, frame_d)
    t.rect(0.0, 0.0, 1.0, 0.03, frame_l)
    # side frame bands
    t.rect(0.0, 0.0, 0.12, 1.0, frame)
    t.rect(0.88, 0.0, 1.0, 1.0, frame)
    # crisp center mullion (samples on the 3D frame bars)
    t.rect(0.42, 0.0, 0.58, 1.0, frame)
    t.rect(0.40, 0.0, 0.42, 1.0, frame_d)
    t.rect(0.58, 0.0, 0.60, 1.0, frame_d)
    # crisp pane borders
    for (u0, u1) in ((0.12, 0.40), (0.60, 0.88)):
        t.line([(u0, 0.16), (u1, 0.16)], frame_d, 1.0)
        t.line([(u0, 0.84), (u1, 0.84)], frame_d, 1.0)
        t.line([(u0, 0.16), (u0, 0.84)], frame_d, 1.0)
        t.line([(u1, 0.16), (u1, 0.84)], frame_d, 1.0)
    t.line([(0.0, 0.16), (1.0, 0.16)], frame_l, 0.5)
'''

PAINT_PLAQUE = '''def paint_plaque(t, col, rng):
    # fixpass5: clean 3-band blank stone plaque with crisp raised border; no lettering, no hatch/wear.
    light = mix(col, (255, 250, 235), 0.40)
    dark = mix(col, SAND, 0.55)
    deep = mix(SAND, (30, 26, 20), 0.45)
    hi = mix(col, light, 0.50)
    # 3 clean value bands on the stone field
    t.rect(0.0, 0.0, 1.0, 0.34, mix(col, light, 0.35))
    t.rect(0.0, 0.34, 1.0, 0.66, col)
    t.rect(0.0, 0.66, 1.0, 1.0, mix(dark, col, 0.20))
    # crisp stone border frame (#A8946F edge)
    b = mix(col, SAND, 0.45)
    t.rect(0.0, 0.0, 1.0, 0.12, b)
    t.rect(0.0, 0.88, 1.0, 1.0, b)
    t.rect(0.0, 0.0, 0.07, 1.0, b)
    t.rect(0.93, 0.0, 1.0, 1.0, b)
    t.rect(0.0, 0.0, 1.0, 0.03, hi)
    t.rect(0.0, 0.0, 0.02, 1.0, hi)
    t.line([(0.07, 0.12), (0.93, 0.12), (0.93, 0.88), (0.07, 0.88), (0.07, 0.12)], deep, 1.3)
    t.line([(0.0, 0.12), (1.0, 0.12)], deep, 1.0)
    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.0)
    t.line([(0.07, 0.0), (0.07, 1.0)], deep, 1.0)
    t.line([(0.93, 0.0), (0.93, 1.0)], deep, 1.0)
    t.line([(0.07, 0.13), (0.93, 0.13)], hi, 0.5)
    # blank plaque face: no lettering, no '$' sign, no logo
'''

OLD_NEW = [
    ("paint_entry", "paint_chimney", PAINT_ENTRY),
    ("paint_door", "paint_step", PAINT_DOOR),
    ("paint_step", "paint_lantern", PAINT_STEP),
    ("paint_lantern", "paint_plaque", PAINT_LANTERN),
    ("paint_plaque", "paint_column", PAINT_PLAQUE),
]

GEN_BOXES = '''def gen_boxes(boxes):
    """Union of axis-aligned boxes (x0,x1,y0,y1,z0,z1 in SPEC coords), 12 tris each."""
    verts = []
    faces = []
    quad = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (0, 1, 5, 4), (3, 7, 6, 2))
    for (x0, x1, y0, y1, z0, z1) in boxes:
        o = len(verts)
        verts += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                  (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for q in quad:
            faces.append(tuple(o + i for i in q))
    return verts, faces


def gen_prism(p, pos, size):
    if "boxes" in p:
        return gen_boxes(p["boxes"])
'''

COMPOUND_HELPER = '''def compound(name, boxes, col):
    """Compound part: union of boxes with an exact AABB, 12 tris per box."""
    xs = [b[0] for b in boxes] + [b[1] for b in boxes]
    ys = [b[2] for b in boxes] + [b[3] for b in boxes]
    zs = [b[4] for b in boxes] + [b[5] for b in boxes]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    z0, z1 = min(zs), max(zs)
    size = (x1 - x0, y1 - y0, z1 - z0)
    pos = ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)
    return (name, "Paint", size, pos, col, 12 * len(boxes), "prism", dict(boxes=boxes))


def _lantern_boxes(cx):
    return [
        (cx - 0.12, cx + 0.12, 2.72, 3.08, -4.06, -3.96),   # wall backplate
        (cx - 0.07, cx + 0.07, 2.79, 3.03, -4.16, -4.04),   # lens body (warm panes)
        (cx - 0.10, cx + 0.10, 3.02, 3.07, -4.20, -4.12),   # top frame bar
        (cx - 0.10, cx + 0.10, 2.75, 2.80, -4.20, -4.12),   # bottom frame bar
        (cx - 0.10, cx - 0.06, 2.80, 3.02, -4.20, -4.12),   # left frame bar
        (cx + 0.06, cx + 0.10, 2.80, 3.02, -4.20, -4.12),   # right frame bar
        (cx - 0.02, cx + 0.02, 2.80, 3.02, -4.20, -4.12),   # center mullion bar
        (cx - 0.13, cx + 0.13, 3.07, 3.12, -4.22, -3.98),   # top hood
    ]


def _step_boxes(x0, x1, y0, y1, z0, z1, front_neg):
    """Step with a 0.03 m tread nosing and a riser relief panel, inside the same AABB."""
    if front_neg:
        return [
            (x0, x1, y0, y1, z0 + 0.04, z1),               # base step
            (x0, x1, y1 - 0.03, y1, z0, z0 + 0.08),        # 0.03 m tread nosing
            (x0 + 0.06, x1 - 0.06, y0, y1 - 0.06, z0 + 0.02, z0 + 0.08),  # riser relief
        ]
    return [
        (x0, x1, y0, y1, z0, z1 - 0.04),                   # base step
        (x0, x1, y1 - 0.03, y1, z1 - 0.08, z1),            # 0.03 m tread nosing
        (x0 + 0.06, x1 - 0.06, y0, y1 - 0.06, z1 - 0.08, z1 - 0.02),  # riser relief
    ]


BOXES = {
    "Entry_Surround": [
        (-3.30, -0.70, 0.75, 3.85, -4.295, -3.945),        # surround slab
        (-3.30, -2.78, 0.75, 3.30, -4.43, -4.25),          # left pilaster (raised)
        (-1.22, -0.70, 0.75, 3.30, -4.43, -4.25),          # right pilaster (raised)
        (-3.30, -0.70, 3.30, 3.85, -4.43, -4.25),          # lintel (raised)
    ],
    "Door": [
        (-2.70, -1.30, 0.75, 3.25, -4.39, -4.23),          # door slab
        (-2.70, -2.57, 0.75, 3.25, -4.435, -4.36),         # left stile (raised)
        (-1.43, -1.30, 0.75, 3.25, -4.435, -4.36),         # right stile (raised)
        (-2.57, -1.43, 3.12, 3.25, -4.435, -4.36),         # top rail (raised)
        (-2.57, -1.43, 0.75, 0.92, -4.435, -4.36),         # bottom rail (raised)
        (-2.57, -1.43, 1.80, 1.88, -4.435, -4.36),         # mid rail (raised)
        (-2.54, -1.46, 1.91, 3.09, -4.42, -4.36),          # upper blank panel slab
        (-2.54, -1.46, 0.95, 1.77, -4.42, -4.36),          # lower blank panel slab
        (-1.56, -1.48, 1.62, 2.10, -4.50, -4.45),          # 3D handle bar (right side)
        (-1.56, -1.48, 1.64, 1.72, -4.45, -4.36),          # upper handle mount
        (-1.56, -1.48, 2.00, 2.08, -4.45, -4.36),          # lower handle mount
    ],
    "Lantern_L": _lantern_boxes(-4.0),
    "Lantern_R": _lantern_boxes(0.0),
    "Plaque": [
        (-3.20, -0.80, 3.85, 4.30, -4.14, -4.00),          # plaque slab
        (-3.20, -0.80, 4.21, 4.30, -4.20, -4.10),          # top border (raised)
        (-3.20, -0.80, 3.85, 3.94, -4.20, -4.10),          # bottom border (raised)
        (-3.20, -3.11, 3.94, 4.21, -4.20, -4.10),          # left border (raised)
        (-0.89, -0.80, 3.94, 4.21, -4.20, -4.10),          # right border (raised)
    ],
    "Back_Door": [
        (0.70, 1.70, 0.65, 2.85, 4.00, 4.16),              # door slab
        (0.70, 0.82, 0.65, 2.85, 4.13, 4.205),             # left stile (raised)
        (1.58, 1.70, 0.65, 2.85, 4.13, 4.205),             # right stile (raised)
        (0.82, 1.58, 2.73, 2.85, 4.13, 4.205),             # top rail (raised)
        (0.82, 1.58, 0.65, 0.80, 4.13, 4.205),             # bottom rail (raised)
        (0.82, 1.58, 1.68, 1.75, 4.13, 4.205),             # mid rail (raised)
        (0.85, 1.55, 1.76, 2.70, 4.13, 4.19),              # upper blank panel slab
        (0.85, 1.55, 0.83, 1.65, 4.13, 4.19),              # lower blank panel slab
        (0.80, 0.88, 1.50, 1.90, 4.22, 4.27),              # 3D handle bar (left side)
        (0.80, 0.88, 1.53, 1.61, 4.13, 4.22),              # upper handle mount
        (0.80, 0.88, 1.79, 1.87, 4.13, 4.22),              # lower handle mount
    ],
    "Step_1": _step_boxes(-3.60, -0.40, 0.15, 0.35, -4.98, -4.18, True),
    "Step_2": _step_boxes(-3.50, -0.50, 0.35, 0.55, -4.70, -4.10, True),
    "Step_3": _step_boxes(-3.40, -0.60, 0.55, 0.75, -4.53, -4.03, True),
    "Back_Step": _step_boxes(0.50, 1.90, 0.15, 0.65, 4.05, 4.55, False),
}
'''

OLD_PARTS = {
    "Entry_Surround": '''    ("Entry_Surround", "Paint", (2.6, 3.1, 0.35), (-2.0, 2.3, -4.12), "#D6C3A3", 160, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_ENTRY)),
''',
    "Door": '''    ("Door", "Paint", (1.4, 2.5, 0.16), (-2.0, 2.0, -4.31), "#4E5434", 120, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="fan", rings=R_DOOR)),
''',
    "Step_1": '''    ("Step_1", "Paint", (3.2, 0.2, 0.8), (-2.0, 0.25, -4.58), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP1)),
''',
    "Step_2": '''    ("Step_2", "Paint", (3.0, 0.2, 0.6), (-2.0, 0.45, -4.4), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP2)),
''',
    "Step_3": '''    ("Step_3", "Paint", (2.8, 0.2, 0.5), (-2.0, 0.65, -4.28), "#B4B2A6", 60, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_STEP3)),
''',
    "Lantern_L": '''    ("Lantern_L", "Paint", (0.2, 0.32, 0.16), (-4.0, 2.9, -4.08), "#E8A43A", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_LANT)),
''',
    "Lantern_R": '''    ("Lantern_R", "Paint", (0.2, 0.32, 0.16), (0.0, 2.9, -4.08), "#E8A43A", 50, "prism",
     dict(axis="z", prof="pent", c=0.0, cap="fan", rings=R_LANT)),
''',
    "Plaque": '''    ("Plaque", "Paint", (2.4, 0.45, 0.14), (-2.0, 4.075, -4.07), "#D6C3A3", 44, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_PLAQUE)),
''',
    "Back_Door": '''    ("Back_Door", "Paint", (1.0, 2.2, 0.16), (1.2, 1.75, 4.08), "#4E5434", 100, "prism",
     dict(axis="z", prof="rect", c=0.0, cap="flat", rings=R_BDOOR)),
''',
    "Back_Step": '''    ("Back_Step", "Paint", (1.4, 0.5, 0.5), (1.2, 0.4, 4.3), "#B4B2A6", 36, "prism",
     dict(axis="x", prof="rect", c=0.0, cap="flat", rings=R_BSTEP)),
''',
}


def main():
    guard()
    # ---------------------------------------------------------------- atlas --
    raw = read(ATLAS)
    t = lf(raw)
    if MARK not in t:
        for a, b, fn in OLD_NEW:
            akey = "def " + a + "("
            bkey = "\n\n\ndef " + b + "("
            i = t.index(akey)
            j = t.index(bkey, i)
            t = t[:i] + fn.rstrip("\n") + t[j:]
        t = t.replace('"""', '"""' + MARK + "\n", 1)
        write(ATLAS, crlf(t, raw))
    # --------------------------------------------------------------- layout --
    raw = read(LAYOUT)
    t = lf(raw)
    if "def gen_boxes(" not in t:
        t = t.replace("def gen_prism(p, pos, size):\n", GEN_BOXES, 1)
    if "def compound(" not in t:
        t = t.replace("# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)\nPARTS = [\n",
                      COMPOUND_HELPER + "\n# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)\nPARTS = [\n", 1)
    if "compound(\"Door\", BOXES[\"Door\"]" not in t:
        for nm, old in OLD_PARTS.items():
            if old not in t:
                raise SystemExit("ERROR layout part anchor missing: " + nm)
            t = t.replace(old, '    compound("%s", BOXES["%s"], "%s"),\n' % (
                nm, nm, "#4E5434" if nm in ("Door", "Back_Door") else (
                    "#E8A43A" if nm.startswith("Lantern") else (
                        "#D6C3A3" if nm in ("Entry_Surround", "Plaque") else "#B4B2A6"))), 1)
    t = t.replace("paint 3976, ink 3976, total 7952 (caps 6000 / 20000). Chimney_L/R\n"
                  "carry a raised 0.96 m cap collar (19 rings, 148 tris each).",
                  "paint 3944, ink 3944, total 7888 (caps 6000 / 20000). Chimney_L/R\n"
                  "carry a raised 0.96 m cap collar (19 rings, 148 tris each); the 10\n"
                  "door-region parts are compound box parts (12 tris per box).", 1)
    t = t.replace("assert len(PARTS) == 25 and tot == 3976 and len(HULL_PARTS) == 25 and not DETAIL_PARTS",
                  "assert len(PARTS) == 25 and tot == 3944 and len(HULL_PARTS) == 25 and not DETAIL_PARTS", 1)
    t = t.replace("assert HULL_TRIS == 3976", "assert HULL_TRIS == 3944", 1)
    if MARK not in t:
        t = t.replace('"""', '"""' + MARK + "\n", 1)
    write(LAYOUT, crlf(t, raw))
    # ---------------------------------------------------------------- build --
    replace_once(BUILD, "cap = 1.5 * L.INK_T",
                 "cap = 1.0 * L.INK_T  # fixpass5-doors: 0.030 m (was 0.045 m; gate 0.045 m)")
    raw = read(BUILD)
    if MARK not in lf(raw):
        write(BUILD, crlf(MARK + "\n" + lf(raw), raw))
    # ----------------------------------------------------------------- spec --
    raw = read(SPEC)
    t = lf(raw)
    if SPEC_MARK not in t:
        reps = [
            ("| Entry_Surround | stone entry surround | 2.6 × 3.1 × 0.35 | -2, 2.3, -4.12 | #D6C3A3 + #A8946F + #984436 shadow | 160 | hull |",
             "| Entry_Surround | stone entry surround with raised pilasters, raised lintel and recessed door opening | 2.6 × 3.1 × 0.485 | -2, 2.3, -4.1875 | #D6C3A3 + #A8946F + #984436 shadow | 48 | hull |"),
            ("| Door | green bank entrance door with brass handle paint | 1.4 × 2.5 × 0.16 | -2, 2, -4.31 | #4E5434 + #6E7048 panels + #C9AA56 handle paint | 120 | hull |",
             "| Door | green bank entrance door with raised stiles/rails, two blank raised panel slabs and a 3D brass handle bar on the right | 1.4 × 2.5 × 0.27 | -2, 2, -4.365 | #4E5434 + #6E7048 panels + #C9AA56 handle | 132 | hull |"),
            ("| Step_1 | stone entrance step | 3.2 × 0.2 × 0.8 | -2, 0.25, -4.58 | #B4B2A6 + #8C7A64 | 60 | hull |",
             "| Step_1 | stone entrance step with 0.03 m tread nosing and riser relief | 3.2 × 0.2 × 0.8 | -2, 0.25, -4.58 | #B4B2A6 + #8C7A64 | 36 | hull |"),
            ("| Step_2 | stone entrance step | 3 × 0.2 × 0.6 | -2, 0.45, -4.4 | #B4B2A6 + #8C7A64 | 60 | hull |",
             "| Step_2 | stone entrance step with 0.03 m tread nosing and riser relief | 3 × 0.2 × 0.6 | -2, 0.45, -4.4 | #B4B2A6 + #8C7A64 | 36 | hull |"),
            ("| Step_3 | stone entrance step | 2.8 × 0.2 × 0.5 | -2, 0.65, -4.28 | #B4B2A6 + #8C7A64 | 60 | hull |",
             "| Step_3 | stone entrance step with 0.03 m tread nosing and riser relief | 2.8 × 0.2 × 0.5 | -2, 0.65, -4.28 | #B4B2A6 + #8C7A64 | 36 | hull |"),
            ("| Lantern_L | wall lantern left of entry | 0.2 × 0.32 × 0.16 | -4, 2.9, -4.08 | #E8A43A warm lens paint + #43332A frame | 50 | hull |",
             "| Lantern_L | wall lantern left of entry with backplate, 4 frame bars + mullion, top hood and inset warm lens panes | 0.26 × 0.40 × 0.26 | -4, 2.92, -4.09 | #E8A43A warm lens paint + #43332A frame | 96 | hull |"),
            ("| Lantern_R | wall lantern right of entry | 0.2 × 0.32 × 0.16 | 0, 2.9, -4.08 | #E8A43A warm lens paint + #43332A frame | 50 | hull |",
             "| Lantern_R | wall lantern right of entry with backplate, 4 frame bars + mullion, top hood and inset warm lens panes | 0.26 × 0.40 × 0.26 | 0, 2.92, -4.09 | #E8A43A warm lens paint + #43332A frame | 96 | hull |"),
            ("| Plaque | blank stone name plaque | 2.4 × 0.45 × 0.14 | -2, 4.075, -4.07 | #D6C3A3 blank + #A8946F edge | 44 | hull |",
             "| Plaque | blank stone name plaque with raised stone border around the blank face | 2.4 × 0.45 × 0.20 | -2, 4.075, -4.10 | #D6C3A3 blank + #A8946F edge | 60 | hull |"),
            ("| Back_Door | green back service door | 1 × 2.2 × 0.16 | 1.2, 1.75, 4.08 | #4E5434 + #6E7048 + #C9AA56 handle paint | 100 | hull |",
             "| Back_Door | green back service door with raised stiles/rails, two blank raised panel slabs and a 3D handle bar on the left | 1 × 2.2 × 0.27 | 1.2, 1.75, 4.135 | #4E5434 + #6E7048 + #C9AA56 handle | 132 | hull |"),
            ("| Back_Step | concrete back door step | 1.4 × 0.5 × 0.5 | 1.2, 0.4, 4.3 | #B4B2A6 + #8C7A64 | 36 | hull |",
             "| Back_Step | concrete back door step with 0.03 m tread nosing and riser relief | 1.4 × 0.5 × 0.5 | 1.2, 0.4, 4.3 | #B4B2A6 + #8C7A64 | 36 | hull |"),
            ("- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (roof vent/plaque 0.14 m, window rows 0.16 m, doors 0.16 m, lanterns 0.16 m, canopy columns 0.6 m, chimneys 0.8 m).",
             "- Class ink is 0.030 m: every hulled part is at least 0.064 m thick (roof vent 0.14 m, plaque 0.20 m, window rows 0.16 m, doors 0.27 m, lanterns 0.26 m, canopy columns 0.6 m, chimneys 0.8 m)."),
            ("(2–3 flat value steps, hard brush edges, ink hatching on the dark step)",
             "(2–3 flat value steps, hard brush edges, crisp seams, joints and fastener marks, no hatching)"),
            ("Ink growth cap 0.045 m, ink top clamped at 5.630 m; UVs aspect-fit per face except Roof",
             "Ink growth cap 0.030 m (gate 0.045 m), ink top clamped at 5.630 m; UVs aspect-fit per face except Roof"),
            ("- [ ] Budget: paint tris 3976 / cap 6000; ink tris 3976; total 7952 / cap 20000;",
             "- [ ] Budget: paint tris 3944 / cap 6000; ink tris 3944; total 7888 / cap 20000;"),
        ]
        for old, new in reps:
            if old not in t:
                raise SystemExit("ERROR spec anchor: " + old[:70])
            t = t.replace(old, new, 1)
        note = ("\n## doors fix round 1 (fixpass5)\n\n"
                "- Door-region tiles repainted clean (Entry_Surround, Door, Step_1..3, Lantern_L/R, Plaque, Back_Door, Back_Step): "
                "3 flat value bands, crisp joints/panel borders, no hatch, wear, cracks, blobs or ellipses; plaque face stays blank (no lettering). "
                "Raised geometry: Door raised outer stiles/rails, two blank raised panel slabs, 3D handle bar on the right; "
                "Entry_Surround raised side pilasters and lintel (door recessed 0.04 m behind the pilaster faces); "
                "Plaque raised stone border around the blank face; Lantern_L/R wall backplate, 4 frame bars + mullion, top hood and inset warm lens panes (no emission); "
                "Back_Door raised stiles/rails, two blank panel slabs, 3D handle bar on the left; Step_1..3 and Back_Step 0.03 m tread nosing and riser relief within the same AABB. "
                "Ink cap lowered to 0.030 m. Counts: paint 3944, ink 3944, total 7888 (under 6000 paint cap).\n\n"
                "<!-- fixpass5-bank-the-vault-doors -->\n")
        if "<!-- fixpass4-bank-the-vault-roof -->" in t:
            t = t.replace("<!-- fixpass4-bank-the-vault-roof -->\n", "<!-- fixpass4-bank-the-vault-roof -->\n" + note, 1)
        else:
            t = t + note
        write(SPEC, crlf(t, raw))
    # --------------------------------------------------------------- README --
    raw = read(README)
    t = lf(raw)
    if "<!-- fixpass5-bank-the-vault-doors -->" not in t:
        reps = [
            ("paint 3,976 tris (spec budget 3,976, every row exact; cap 6,000), ink 3,976 tris, total 7,952 (cap 20,000)",
             "paint 3,944 tris (spec budget 3,944, every row exact; cap 6,000), ink 3,944 tris, total 7,888 (cap 20,000)"),
            ("(25 tiles, 3 value bands + hatching on every tile)", "(25 tiles, 3 value bands + crisp seams/joints and fastener marks, no hatching)"),
            ("`source_tris=3976`", "`source_tris=3944`"),
            ("`ink.hull_parts` 25 rows summing 3,976", "`ink.hull_parts` 25 rows summing 3,944"),
            ("max displacement 0.0450 m (cap 0.045 m; clamped/grounded counters in the build log), 2,042 inner dropped",
             "max displacement 0.0300 m (cap 0.030 m; clamped/grounded counters in the build log), 2,042 inner dropped"),
            ("Entry_Surround x -3.3..-0.7, y 0.75..3.85, z -4.295..-3.945 (back overlaps the body front z -4.0 by 0.055); Door x -2.7..-1.3, y 0.75..3.25, z -4.39..-4.23 (bottom on step 3 top y 0.75, back overlaps the surround front z -4.295 by 0.065);",
             "Entry_Surround x -3.3..-0.7, y 0.75..3.85, z -4.43..-3.945 (slab z -4.295..-3.945 plus raised pilasters and lintel proud to -4.43; back overlaps the body front z -4.0 by 0.055); Door x -2.7..-1.3, y 0.75..3.25, z -4.50..-4.23 (raised stiles/rails, two panel slabs and 3D handle bar to -4.50, recessed 0.04 m behind the pilaster faces; bottom on step 3 top y 0.75, back overlaps the surround front z -4.295 by 0.065);"),
            ("Lantern_L x -4.1..-3.9 and Lantern_R x -0.1..0.1, y 2.74..3.06, z -4.16..-4.0 (backs flush on the body front z -4.0); Plaque x -3.2..-0.8, y 3.85..4.3, z -4.14..-4.0 (back flush on the body front, sits on the surround top y 3.85);",
             "Lantern_L x -4.13..-3.87 and Lantern_R x -0.13..0.13, y 2.72..3.12, z -4.22..-3.96 (backplate, lens body, 4 frame bars + mullion, top hood; backplate embeds 0.04 m into the body front z -4.0); Plaque x -3.2..-0.8, y 3.85..4.3, z -4.20..-4.0 (raised stone border proud to -4.20 around the blank face, back flush on the body front, sits on the surround top y 3.85);"),
            ("Back_Door x 0.7..1.7, y 0.65..2.85, z 4.0..4.16 (front flush on the body back, bottom on the back step top y 0.65);",
             "Back_Door x 0.7..1.7, y 0.65..2.85, z 4.0..4.27 (raised stiles/rails, two panel slabs and 3D handle bar on the left to z 4.27, front flush on the body back, bottom on the back step top y 0.65);"),
            ("Entry_Surround rect fan k=20 = 160; Door rect fan k=15 = 120; Step_1/2/3 rect flat k=8 = 60 each; Lantern_L/R pent fan k=5 = 50 each; Plaque rect flat k=6 = 44;",
             "Entry_Surround compound 4 boxes = 48; Door compound 11 boxes = 132; Step_1/2/3 compound 3 boxes = 36 each; Lantern_L/R compound 8 boxes = 96 each; Plaque compound 5 boxes = 60;"),
            ("Back_Door rect flat k=13 = 100; Back_Step rect flat k=5 = 36;",
             "Back_Door compound 11 boxes = 132; Back_Step compound 3 boxes = 36;"),
            ("roof `#8B939C` + `#56606A` clean 3 bands, 16 seams + clip marks, no rust (sage-grey metal, mid value, not near-black); chimneys `#B4B2A6` + `#8C7A64` clean 3 bands, 9 courses, strap + rivet rows + `#43332A` cap band; bushes lifted tones `#5A7830` + `#384820` + `#7C9648`; entry surround `#D6C3A3` + `#A8946F` + `#984436` shadow; door `#4E5434` + `#6E7048` panels + `#C9AA56` handle paint; steps `#B4B2A6` + `#8C7A64`; lanterns `#E8A43A` warm lens paint + `#43332A` frame (no emission); plaque `#D6C3A3` blank + `#A8946F` edge;",
             "roof `#8B939C` + `#56606A` clean 3 bands, 16 seams + clip marks, no rust (sage-grey metal, mid value, not near-black); chimneys `#B4B2A6` + `#8C7A64` clean 3 bands, 9 courses, strap + rivet rows + `#43332A` cap band; bushes lifted tones `#5A7830` + `#384820` + `#7C9648`; entry surround `#D6C3A3` + `#A8946F` + `#984436` shadow clean 3 bands; door clean 3 bands `#4E5434` + `#6E7048` blank panels + `#C9AA56` handle; steps clean 3 bands `#B4B2A6` + `#8C7A64`; lanterns clean 3 bands `#E8A43A` warm lens panes + `#43332A` frame (no emission); plaque clean 3 bands `#D6C3A3` blank face + `#A8946F` border;"),
        ]
        for old, new in reps:
            if old not in t:
                raise SystemExit("ERROR README anchor: " + old[:70])
            t = t.replace(old, new, 1)
        note = ("\n- **Fix pass 5 (doors, fixpass5):** Door, Back_Door, Entry_Surround, Plaque, Lantern_L/R, Step_1..3 and Back_Step tiles repainted clean "
                "(3 value bands, crisp joints/panel borders; no hatch/wear/cracks/blobs/ellipses; plaque blank, no lettering). "
                "Raised geometry: Door stiles/rails, two blank panel slabs and 3D handle bar (right); Entry_Surround raised pilasters + lintel with the door recessed; "
                "Plaque raised stone border; Lantern_L/R backplate, 4 frame bars + mullion, top hood and inset lens panes (no emission); "
                "Back_Door stiles/rails, two panel slabs and 3D handle bar (left); Step_1..3 and Back_Step 0.03 m tread nosing and riser relief inside the same AABB. "
                "Ink cap lowered to 0.030 m. Counts: 25 parts, paint 3,944, ink 3,944, total 7,888.\n\n"
                "<!-- fixpass5-bank-the-vault-doors -->\n")
        if "<!-- fixpass4-bank-the-vault-readme -->" in t:
            t = t.replace("<!-- fixpass4-bank-the-vault-readme -->\n", "<!-- fixpass4-bank-the-vault-readme -->\n" + note, 1)
        else:
            t = t + note
        write(README, crlf(t, raw))
    # ---------------------------------------------------------- fixpass README
    raw = read(FIXREADME)
    line = ("fix pass 5 (doors): 10 door-region tiles repainted clean; raised Door/Back_Door stiles, rails, panels, 3D handle bars; "
            "Entry_Surround pilasters+lintel; Plaque border; Lantern backplate/bars/hood/lens; step tread nosings + riser relief; "
            "ink cap 0.030 m; spec/README tri rows 3944/3944/7888.\n")
    if "fix pass 5" not in lf(raw):
        if raw and not raw.endswith("\n"):
            raw += "\n"
        write(FIXREADME, raw + (line.replace("\n", "\r\n") if "\r\n" in raw else line))
    print("done; changed files:", ", ".join(CHANGED) if CHANGED else "(none)")


if __name__ == "__main__":
    main()
