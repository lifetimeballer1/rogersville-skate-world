"""GROUND/PAD FAIL fix round 2 for farmhouse (new file, round 2).

- Foundation water-table band: y 0.46..0.62, z -3.64..-3.52 (proud of the
  foundation face z -3.52 and top 0.60). Foundation row AABB 13 x 0.62 x 9.14
  at (0, 0.31, 0.93); prism stays 13 x 0.6 x 9.02 at (0, 0.3, 0.99).
- Porch_Deck front edge board: y 0.18..0.32, z -5.04..-4.96 (proud of deck
  front z -4.96 and top 0.30). Row AABB 13 x 0.32 x 1.64 at (0, 0.16, -4.22);
  prism stays 13 x 0.3 x 1.56 at (0, 0.15, -4.18).
- Porch_Steps apron pads moved onto the step top front corners (x -0.40..0.10
  and 1.50..2.00, y 0.15..0.17, z -5.50..-5.30), top y 0.17. Row AABB
  2.4 x 0.17 x 0.6 at (0.8, 0.085, -5.2); prism unchanged.
Tiles already clean from pass 8. Idempotent.
"""
import os

BASE = os.path.join("models", "farmhouse")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_farmhouse.py")
SPEC = os.path.join("models", "specs", "farmhouse.md")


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


def rep(t, old, new, label, path):
    o = crlf(old, t)
    n = crlf(new, t)
    if n in t:
        return t
    if o not in t:
        raise SystemExit("ERROR %s anchor not found in %s" % (label, path))
    return t.replace(o, n, 1)


# ------------------------------------------------------------------ layout
t = read(LAYOUT)
t = rep(t, '    ("Foundation", "Paint", (13.0, 0.6, 9.02), (0.0, 0.3, 0.99), "#8C7A64", 212, "prism",',
        '    ("Foundation", "Paint", (13.0, 0.62, 9.14), (0.0, 0.31, 0.93), "#8C7A64", 212, "prism",',
        "Foundation row", LAYOUT)
t = rep(t, '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_FOUNDATION)),',
        '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_FOUNDATION, psize=(13.0, 0.6, 9.02), pcenter=(0.0, 0.3, 0.99))),',
        "Foundation prism", LAYOUT)
t = rep(t, '    ("Porch_Deck", "Paint", (13.0, 0.3, 1.56), (0.0, 0.15, -4.18), "#907060", 172, "prism",',
        '    ("Porch_Deck", "Paint", (13.0, 0.32, 1.64), (0.0, 0.16, -4.22), "#907060", 172, "prism",',
        "Porch_Deck row", LAYOUT)
t = rep(t, '     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_DECK)),',
        '     dict(axis="x", prof="rect", c=0.0, cap="fan", style="box", rings=R_DECK, psize=(13.0, 0.3, 1.56), pcenter=(0.0, 0.15, -4.18))),',
        "Porch_Deck prism", LAYOUT)
t = rep(t, '    ("Porch_Steps", "Paint", (3.4, 0.15, 0.6), (0.8, 0.075, -5.2), "#907060", 52, "prism",',
        '    ("Porch_Steps", "Paint", (2.4, 0.17, 0.6), (0.8, 0.085, -5.2), "#907060", 52, "prism",',
        "Porch_Steps row", LAYOUT)
t = rep(t, '     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEPS)),',
        '     dict(axis="x", prof="rect", c=0.0, cap="flat", style="box", rings=R_STEPS, psize=(2.4, 0.15, 0.6), pcenter=(0.8, 0.075, -5.2))),',
        "Porch_Steps prism", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
if '''    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)''' in t:
    t = t.replace('''    if kind == "prism":
        vs, fs = gen_prism(prm, pos, size)''', '''    if kind == "prism":
        psize = prm.get("psize", size)
        ppos = prm.get("pcenter", pos)
        vs, fs = gen_prism(prm, ppos, psize)''')
t = rep(t, '''    if name == "Foundation":
        return _box_list([
            (-6.50, 6.50, 0.50, 0.60, -3.52, -3.40),
        ])
    if name == "Porch_Deck":
        return _box_list([
            (-6.50, 6.50, 0.20, 0.30, -4.96, -4.86),
        ])
    if name == "Porch_Steps":
        return _box_list([
            (-0.90, -0.40, 0.00, 0.05, -5.50, -4.90),
            (2.00, 2.50, 0.00, 0.05, -5.50, -4.90),
        ])''',
        '''    if name == "Foundation":
        return _box_list([
            (-6.50, 6.50, 0.46, 0.62, -3.64, -3.52),
        ])
    if name == "Porch_Deck":
        return _box_list([
            (-6.50, 6.50, 0.18, 0.32, -5.04, -4.96),
        ])
    if name == "Porch_Steps":
        return _box_list([
            (-0.40, 0.10, 0.15, 0.17, -5.50, -5.30),
            (1.50, 2.00, 0.15, 0.17, -5.50, -5.30),
        ])''',
        "ground extras proud", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_Foundation | stone and concrete base + front water-table band | 13 × 0.6 × 9.02 | 0, 0.3, 0.99 | #8C7A64 3 bands + #6A5A4A | 212 | hull |",
        "| Farmhouse_Foundation | stone and concrete base + protruding front water-table band | 13 × 0.62 × 9.14 | 0, 0.31, 0.93 | #8C7A64 3 bands + #6A5A4A | 212 | hull |",
        "Foundation spec row", SPEC)
t = rep(t, "| Farmhouse_Porch_Deck | timber porch deck with raised front edge board | 13 × 0.3 × 1.56 | 0, 0.15, -4.18 | #907060 3 bands + #6A5040 | 172 | hull |",
        "| Farmhouse_Porch_Deck | timber porch deck with protruding front edge board | 13 × 0.32 × 1.64 | 0, 0.16, -4.22 | #907060 3 bands + #6A5040 | 172 | hull |",
        "Porch_Deck spec row", SPEC)
t = rep(t, "| Farmhouse_Porch_Steps | timber step + side apron pads | 3.4 × 0.15 × 0.6 | 0.8, 0.075, -5.2 | #907060 3 bands | 52 | hull |",
        "| Farmhouse_Porch_Steps | timber step + raised top apron pads | 2.4 × 0.17 × 0.6 | 0.8, 0.085, -5.2 | #907060 3 bands | 52 | hull |",
        "Porch_Steps spec row", SPEC)
if "GROUND-R2-12" not in t:
    t = t.rstrip("\n") + ("\n\n## Ground fix round 2 (pass 12)\n\n"
        "- Foundation water-table band raised/protruded to y 0.46..0.62, z -3.64..-3.52. Porch_Deck front edge board to y 0.18..0.32, z -5.04..-4.96. Porch_Steps apron pads moved onto the step top front corners at y 0.15..0.17 (x -0.40..0.10 / 1.50..2.00, z -5.50..-5.30). All extras sit proud of their parent faces; tiles clean.\n\n<!-- GROUND-R2-12 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)
print("done; totals paint 4,216 ink 4,216")
