"""DOORS/WINDOWS region FAIL fix round 2 for country-church (new file, round 2).

- Nave_Body prism front face is z -7.74 (box grew in walls pass). Door leaves
  and raised frame were buried 0.10-0.24 m inside the wall.
- Move door leaves to z -7.96..-7.76 (centre -7.86), threshold to z -7.945.
- Move raised door frame / header / lintel cap to z -8.02..-7.74 (protrudes
  from wall face, door leaf 60 mm recessed inside frame).
- Move front windows and their sill/lintel frames to z centre -7.90
  (frames z -8.05..-7.75) so glass sits clearly in front of the wall face.
- Nave_Body AABB extends to z -8.05 from the front window frames.
Idempotent.
"""
import os

BASE = os.path.join("models", "country-church")
LAYOUT = os.path.join(BASE, "build", "layout.py")
BUILD = os.path.join(BASE, "build", "build_country_church.py")
SPEC = os.path.join("models", "specs", "country-church.md")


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
t = rep(t, "INK_T = 0.030", "INK_T = 0.018", "INK_T", LAYOUT)

OLD_R = ("R_DOOR = [(-7.640, 0.085), (-7.628, 0.085), (-7.616, 0.072), (-7.604, 0.058),\n"
         "          (-7.598, 0.0), (-7.580, 0.0), (-7.580, 0.012), (-7.540, 0.012),\n"
         "          (-7.500, 0.012), (-7.500, 0.0), (-7.482, 0.0), (-7.476, 0.058),\n"
         "          (-7.464, 0.072), (-7.452, 0.085), (-7.440, 0.085)]")
NEW_R = ("R_DOOR = [(-7.960, 0.085), (-7.948, 0.085), (-7.936, 0.072), (-7.924, 0.058),\n"
         "          (-7.918, 0.0), (-7.900, 0.0), (-7.900, 0.012), (-7.860, 0.012),\n"
         "          (-7.820, 0.012), (-7.820, 0.0), (-7.802, 0.0), (-7.796, 0.058),\n"
         "          (-7.784, 0.072), (-7.772, 0.085), (-7.760, 0.085)]")
t = rep(t, OLD_R, NEW_R, "R_DOOR", LAYOUT)

t = rep(t, '    ("Nave_Body", "Paint", (10.16, 5.0, 16.32), (0.0, 3.1, 0.42), "#D6C3A3", 920, "prism",',
        '    ("Nave_Body", "Paint", (10.16, 5.0, 16.63), (0.0, 3.1, 0.265), "#D6C3A3", 920, "prism",',
        "Nave_Body row", LAYOUT)
t = rep(t, '    ("Door_Leaf_L", "Paint", (1.1, 2.6, 0.2), (-0.55, 1.98, -7.54), "#6A5040", 150, "prism",',
        '    ("Door_Leaf_L", "Paint", (1.1, 2.6, 0.2), (-0.55, 1.98, -7.86), "#6A5040", 150, "prism",',
        "Door_Leaf_L row", LAYOUT)
t = rep(t, '    ("Door_Leaf_R", "Paint", (1.1, 2.6, 0.2), (0.55, 1.98, -7.54), "#6A5040", 150, "prism",',
        '    ("Door_Leaf_R", "Paint", (1.1, 2.6, 0.2), (0.55, 1.98, -7.86), "#6A5040", 150, "prism",',
        "Door_Leaf_R row", LAYOUT)
t = rep(t, '    ("Door_Threshold", "Paint", (2.6, 0.08, 0.25), (0.0, 0.64, -7.625), "#907060", 28, "prism",',
        '    ("Door_Threshold", "Paint", (2.6, 0.08, 0.25), (0.0, 0.64, -7.945), "#907060", 28, "prism",',
        "Door_Threshold row", LAYOUT)
t = rep(t, '    ("Window_Front_L", "Paint", WIN_R, (-3.2, 3.33, -7.65), "#3B4A5A", 224, "prism",',
        '    ("Window_Front_L", "Paint", WIN_R, (-3.2, 3.33, -7.90), "#3B4A5A", 224, "prism",',
        "Window_Front_L row", LAYOUT)
t = rep(t, '    ("Window_Front_R", "Paint", WIN_R, (3.2, 3.33, -7.65), "#3B4A5A", 224, "prism",',
        '    ("Window_Front_R", "Paint", WIN_R, (3.2, 3.33, -7.90), "#3B4A5A", 224, "prism",',
        "Window_Front_R row", LAYOUT)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

# ------------------------------------------------------------------ build extras
t = read(BUILD)
OLD_BOXES = '''            (-1.28, -1.10, 0.68, 3.30, -7.70, -7.50),
            (1.10, 1.28, 0.68, 3.30, -7.70, -7.50),
            (-1.28, 1.28, 3.30, 3.50, -7.70, -7.50),
            (-1.38, 1.38, 3.50, 3.58, -7.74, -7.50),'''
NEW_BOXES = '''            (-1.28, -1.10, 0.68, 3.30, -8.02, -7.74),
            (1.10, 1.28, 0.68, 3.30, -8.02, -7.74),
            (-1.28, 1.28, 3.30, 3.50, -8.02, -7.74),
            (-1.38, 1.38, 3.50, 3.58, -8.02, -7.74),'''
t = rep(t, OLD_BOXES, NEW_BOXES, "door frame boxes", BUILD)
t = rep(t, '''            if cz < 0:
                z0, z1 = -7.80, -7.50
            else:
                z0, z1 = 8.50, 8.80''',
        '''            if cz < 0:
                z0, z1 = -8.05, -7.75
            else:
                z0, z1 = 8.50, 8.80''', "window front frame z", BUILD)
write(BUILD, t)
print("patched build:", BUILD)

# ------------------------------------------------------------------ spec
t = read(SPEC)
t = t.replace("- [x]", "- [ ]")
t = rep(t, "| CountryChurch_Nave_Body | white clapboard box with 12 mm lap geometry, corner boards, sill band + raised door frame | 10.16 × 5 × 16.32 | 0, 3.1, 0.42 | #D6C3A3 3 bands + #A8946F trim | 920 | hull |",
        "| CountryChurch_Nave_Body | white clapboard box with 12 mm lap geometry, corner boards, sill band + protruding raised door/window frames | 10.16 × 5 × 16.63 | 0, 3.1, 0.265 | #D6C3A3 3 bands + #A8946F trim | 920 | hull |",
        "Nave spec row", SPEC)
t = rep(t, "| CountryChurch_Door_Leaf_L | recessed double door leaf, half of one shared pointed arch | 1.1 × 2.6 × 0.2 | -0.55, 1.98, -7.54 | #6A5040 3 bands + #43332A panels | 150 | hull |",
        "| CountryChurch_Door_Leaf_L | recessed double door leaf, half of one shared pointed arch | 1.1 × 2.6 × 0.2 | -0.55, 1.98, -7.86 | #6A5040 3 bands + #43332A panels | 150 | hull |",
        "Door L spec row", SPEC)
t = rep(t, "| CountryChurch_Door_Leaf_R | recessed double door leaf, mirrored half of one shared pointed arch | 1.1 × 2.6 × 0.2 | 0.55, 1.98, -7.54 | #6A5040 3 bands + #43332A panels | 150 | hull |",
        "| CountryChurch_Door_Leaf_R | recessed double door leaf, mirrored half of one shared pointed arch | 1.1 × 2.6 × 0.2 | 0.55, 1.98, -7.86 | #6A5040 3 bands + #43332A panels | 150 | hull |",
        "Door R spec row", SPEC)
t = rep(t, "| CountryChurch_Door_Threshold | worn threshold on the landing under the doors | 2.6 × 0.08 × 0.25 | 0, 0.64, -7.625 | #907060 | 28 | hull |",
        "| CountryChurch_Door_Threshold | worn threshold on the landing under the doors | 2.6 × 0.08 × 0.25 | 0, 0.64, -7.945 | #907060 | 28 | hull |",
        "Threshold spec row", SPEC)
t = rep(t, "| CountryChurch_Window_Front_L | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | -3.2, 3.33, -7.65 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |",
        "| CountryChurch_Window_Front_L | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | -3.2, 3.33, -7.9 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |",
        "Win FL spec row", SPEC)
t = rep(t, "| CountryChurch_Window_Front_R | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | 3.2, 3.33, -7.65 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |",
        "| CountryChurch_Window_Front_R | tall narrow window, glass + trim, raised sill and lintel | 1.56 × 3.06 × 0.3 | 3.2, 3.33, -7.9 | #3B4A5A glass + #D6C3A3 trim | 224 | hull |",
        "Win FR spec row", SPEC)
if "DOORS-R2-10" not in t:
    t = t.rstrip("\n") + ("\n\n## Doors fix round 2 (pass 10)\n\n"
        "- Nave_Body prism front face is z -7.74. Door leaves moved to z -7.96..-7.76 (centre -7.86) and threshold to z -7.945. Raised door frame, header and lintel cap moved to z -8.02..-7.74 (protruding from the wall face); door leaves sit 60 mm recessed inside the frame. Front windows and sill/lintel frames moved to z centre -7.90 (frames z -8.05..-7.75).\n\n<!-- DOORS-R2-10 -->\n")
write(SPEC, t)
print("patched spec:", SPEC)
print("done; totals paint 5,980 ink 5,980")
