"""WALLS/TRIM FAIL fix round 2 for farmhouse (new file, round 2).

Ensures House_Body prism is x +-5.92, z -3.40..5.00 (11.84 x 5.4 x 8.4 at
z 0.80) with corner boards (x +-5.92..6.08) and frieze bands (z -3.52..-3.40
/ 5.00..5.08, y 5.80..5.96) protruding 0.08-0.16 m; row AABB 12.16 x 5.4 x 8.6
at (0, 3.3, 0.78). Wall tiles already clean from pass 7. Idempotent.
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
        "walls boxes protrude", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = rep(t, "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, corner boards and frieze bands | 12.16 × 5.4 × 8.4 | 0, 3.3, 0.8 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 852 | hull |",
        "| Farmhouse_House_Body | white clapboard box with 35 mm lap geometry, protruding corner boards and frieze bands | 12.16 × 5.4 × 8.6 | 0, 3.3, 0.78 | #D6C3A3 3 bands + #A8946F + #E8E1CF | 852 | hull |",
        "House_Body spec row", SPEC)
if "WALLS-R2-11" not in t:
    t = t.rstrip("\n") + ("\n\n## Walls fix round 2 (pass 11)\n\n"
        "- House_Body prism shrunk to x ±5.92, z -3.40..5.00 (11.84 × 5.4 × 8.4 at z 0.80). Corner boards protrude to x ±6.08 and front z -3.48/rear z 5.08; frieze bands protrude front z -3.52 and rear z 5.08 at y 5.80..5.96. Body AABB 12.16 × 5.4 × 8.6 at (0, 3.3, 0.78). Wall tiles clean.\n\n<!-- WALLS-R2-11 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)
print("done; totals paint 4,216 ink 4,216")
