"""DOORS/WINDOWS FAIL fix round 2b for farmhouse (new file, round 2).

Refines apply9 after critic guidance:
- House_Body prism shrinks to x +-5.92, z -3.40..5.00 at z 0.80 (psize +
  pcenter), row AABB (12.16, 5.4, 8.60) at (0, 3.3, 0.78) from corner/frieze
  boxes restored to their protruding positions.
- Door leaf and front window prisms stay at their original z -3.48 centre
  (front face -3.56, 0.16 m proud of wall face -3.40); frames protrude 0.28 m.
Idempotent.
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
t = rep(t, '    ("House_Body", "Paint", (12.16, 5.4, 8.4), (0.0, 3.3, 0.8), "#D6C3A3", 852, "prism",',
        '    ("House_Body", "Paint", (12.16, 5.4, 8.6), (0.0, 3.3, 0.78), "#D6C3A3", 852, "prism",',
        "House_Body row", LAYOUT)
t = rep(t, '     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_BODY, psize=(11.84, 5.4, 8.24))),',
        '     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_BODY, psize=(11.84, 5.4, 8.4), pcenter=(0.0, 3.3, 0.8))),',
        "House_Body prism", LAYOUT)
t = rep(t, '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR, psize=(1.1, 2.2, 0.16))),',
        '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR, psize=(1.1, 2.2, 0.16), pcenter=(0.8, 1.4, -3.48))),',
        "Door pcenter", LAYOUT)
# front window pcenters at original z -3.48 (lower L/R, upper L/R)
t = rep(t, '''    ("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.54), "#6A5040", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16))),''',
        '''    ("Win_Lower_L", "Paint", WIN_LOWER_SIZE, (-3.2, 2.2, -3.54), "#6A5040", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16), pcenter=(-3.2, 2.2, -3.48))),''',
        "Win_Lower_L pcenter", LAYOUT)
t = rep(t, '''    ("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.54), "#6A5040", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16))),''',
        '''    ("Win_Lower_R", "Paint", WIN_LOWER_SIZE, (3.2, 2.2, -3.54), "#6A5040", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_LOWER, psize=(1.4, 1.6, 0.16), pcenter=(3.2, 2.2, -3.48))),''',
        "Win_Lower_R pcenter", LAYOUT)
t = rep(t, '''    ("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16))),''',
        '''    ("Win_Upper_L", "Paint", WIN_UPPER_SIZE, (-3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16), pcenter=(-3.2, 4.8, -3.48))),''',
        "Win_Upper_L pcenter", LAYOUT)
t = rep(t, '''    ("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16))),''',
        '''    ("Win_Upper_R", "Paint", WIN_UPPER_SIZE, (3.2, 4.8, -3.54), "#3B4A5A", 184, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_WIN_UPPER, psize=(1.2, 1.4, 0.16), pcenter=(3.2, 4.8, -3.48))),''',
        "Win_Upper_R pcenter", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build
t = read(BUILD)
t = rep(t, '''        psize = prm.get("psize", size)
        vs, fs = gen_prism(prm, pos, psize)''',
        '''        psize = prm.get("psize", size)
        ppos = prm.get("pcenter", pos)
        vs, fs = gen_prism(prm, ppos, psize)''',
        "build_geom pcenter", BUILD)
t = rep(t, '''            (-6.08, -5.92, 0.60, 6.00, -3.40, -3.32),
            (5.92, 6.08, 0.60, 6.00, -3.40, -3.32),
            (-6.08, -5.92, 0.60, 6.00, 4.92, 5.00),
            (5.92, 6.08, 0.60, 6.00, 4.92, 5.00),
            (-6.08, 6.08, 5.80, 5.96, -3.40, -3.32),
            (-6.08, 6.08, 5.80, 5.96, 4.92, 5.00),''',
        '''            (-6.08, -5.92, 0.60, 6.00, -3.48, -3.40),
            (5.92, 6.08, 0.60, 6.00, -3.48, -3.40),
            (-6.08, -5.92, 0.60, 6.00, 5.00, 5.08),
            (5.92, 6.08, 0.60, 6.00, 5.00, 5.08),
            (-6.08, 6.08, 5.80, 5.96, -3.52, -3.40),
            (-6.08, 6.08, 5.80, 5.96, 5.00, 5.08),''',
        "walls boxes back to protruding", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, corner boards and frieze bands | 12.16 × 5.4 × 8.4 | 0, 3.3, 0.8 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 852 | hull |",
        "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, protruding corner boards and frieze bands | 12.16 × 5.4 × 8.6 | 0, 3.3, 0.78 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 852 | hull |",
        "House_Body spec row", SPEC)
if "DOORS-R2-10" not in t:
    t = t.rstrip("\n") + ("\n\n## Doors fix round 2b (pass 10)\n\n"
        "- House_Body prism is 11.84 × 5.4 × 8.4 at z 0.80 (x ±5.92, z -3.40..5.00); corner boards and frieze bands protrude 0.08-0.16 m. Door leaf and front window prisms sit at their original z -3.48 centre (front 0.16 m proud of the wall face); frames/sills/lintels protrude 0.28 m.\n\n<!-- DOORS-R2-10 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)
print("done; totals paint 4,216 ink 4,216")
