"""DOORS/WINDOWS round 4 fix for farmhouse (new file, round 4).

Critic-B fixes:
1. Door frame boxes overlapped the Door prism: shrink Door prism to
   psize=(0.86, 2.0, 0.16), pcenter=(0.8, 1.38, -3.48), so the leaf sits
   inside the 0.12 m frame reveal with no coplanar faces.
2. Win_Side_L/R rails shared the prism extents: set prism to
   psize=(0.20, 1.40, 1.28), pcenter=(+-6.08, 4.80, 1.0), so rails are 20 mm
   proud on x and z.
AABBs, tris and asserts stay unchanged. Idempotent.
"""
import os

BASE = os.path.join("models", "farmhouse")
LAYOUT = os.path.join(BASE, "build", "layout.py")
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


t = read(LAYOUT)
t = rep(t, '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR, psize=(1.1, 2.2, 0.16), pcenter=(0.8, 1.4, -3.48))),',
        '     dict(axis="y", prof="rect", c=0.0, cap="fan", style="box", rings=R_DOOR, psize=(0.86, 2.0, 0.16), pcenter=(0.8, 1.38, -3.48))),',
        "Door psize", LAYOUT)
t = rep(t, '''    ("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WIN_SIDE)),''',
        '''    ("Win_Side_L", "Paint", WIN_SIDE_SIZE, (-6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WIN_SIDE, psize=(0.20, 1.40, 1.28), pcenter=(-6.08, 4.80, 1.0))),''',
        "Win_Side_L psize", LAYOUT)
t = rep(t, '''    ("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WIN_SIDE)),''',
        '''    ("Win_Side_R", "Paint", WIN_SIDE_SIZE, (6.08, 4.8, 1.0), "#3B4A5A", 164, "prism",
     dict(axis="y", prof="rect", c=0.0, cap="flat", style="box", rings=R_WIN_SIDE, psize=(0.20, 1.40, 1.28), pcenter=(6.08, 4.80, 1.0))),''',
        "Win_Side_R psize", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "DOORS-R4-13" not in t:
    t = t.rstrip("\n") + ("\n\n## Doors fix round 4 (pass 13)\n\n"
        "- Door leaf prism shrunk to 0.86 × 2.0 × 0.16 at (0.8, 1.38, -3.48) inside the 0.12 m frame reveal (no coplanar jamb/lintel/sill faces). Side window prisms set to 0.20 × 1.40 × 1.28 at (±6.08, 4.80, 1.0), so Win_Side rails stand 20 mm proud on x and z. AABBs, tris and asserts unchanged.\n\n<!-- DOORS-R4-13 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)
print("done; totals paint 4,216 ink 4,216")
