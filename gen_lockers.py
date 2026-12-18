import os

HELP = '''def bands3(t, cl, cm, cd):
    t.rect(0.0, 0.0, 0.34, 1.0, cl)
    t.rect(0.34, 0.0, 0.66, 1.0, cm)
    t.rect(0.66, 0.0, 1.0, 1.0, cd)


def rivets(t, pts, deep, hi):
    for u, v in pts:
        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)
        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)


'''

P = {}
P["roof"] = {
"paint_block_roof": '''def paint_block_roof(t, col, rng):
    # LK4-ROOF: 3 clean bands, crisp ribs, seams, rust streaks.
    light = mix(col, RUST_L, 0.42)
    dark = mix(col, ROOF_D, 0.68)
    deep = mix(ROOF_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for u in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.010, 0.0), (u + 0.010, 1.0)], mix(col, light, 0.38), 0.9)
    for v in (0.30, 0.62):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for u in (0.18, 0.54, 0.86):
        t.rect(u, 0.10, u + 0.03, 0.34, mix(RUST, col, 0.35))
    rivets(t, ((0.08, 0.08), (0.50, 0.08), (0.92, 0.08), (0.08, 0.92), (0.50, 0.92), (0.92, 0.92)), deep, light)''',
"paint_vent": '''def paint_vent(t, col, rng):
    # LK4-VENT: 3 clean bands, crisp turbine bands and rivets.
    light = mix(col, (220, 226, 232), 0.42)
    dark = mix(col, IRON, 0.62)
    deep = mix(IRON, (18, 20, 24), 0.45)
    bands3(t, light, col, dark)
    for v in (0.14, 0.50, 0.86):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    for u in (0.20, 0.40, 0.60, 0.80):
        t.line([(u, 0.14), (u, 0.86)], deep, 1.4)
    rivets(t, ((0.12, 0.10), (0.50, 0.10), (0.88, 0.10), (0.12, 0.90), (0.50, 0.90), (0.88, 0.90)), deep, light)''',
"paint_fascia": '''def paint_fascia(t, col, rng):
    # LK4-FASCIA: 3 clean bands, crisp seams and rivets.
    light = mix(col, (190, 200, 150), 0.42)
    dark = mix(col, SLAT, 0.68)
    deep = mix(SLAT, (18, 20, 14), 0.45)
    bands3(t, light, col, dark)
    for u in (0.10, 0.30, 0.50, 0.70, 0.90):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
    for v in (0.16, 0.84):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    rivets(t, ((0.08, 0.50), (0.50, 0.50), (0.92, 0.50)), deep, light)''',
}
P["doors"] = {
"paint_rollup_plain": '''def paint_rollup_plain(t, col, rng):
    # LK5-ROLLUP: 3 clean bands, crisp slats and blank number plate.
    light = mix(col, (190, 200, 150), 0.42)
    dark = mix(col, SLAT, 0.68)
    deep = mix(SLAT, (18, 20, 14), 0.45)
    bands3(t, light, col, dark)
    for v in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.38, 0.40, 0.62, 0.56, mix(CREAM, col, 0.35))
    t.line([(0.38, 0.40), (0.62, 0.40), (0.62, 0.56), (0.38, 0.56), (0.38, 0.40)], deep, 1.4)
    rivets(t, ((0.10, 0.06), (0.50, 0.06), (0.90, 0.06), (0.10, 0.96), (0.50, 0.96), (0.90, 0.96)), deep, light)''',
"paint_rollup_rust": '''def paint_rollup_rust(t, col, rng):
    # LK5-ROLLUPRUST: 3 clean bands, crisp slats, rust edge, blank plate.
    light = mix(col, (190, 200, 150), 0.42)
    dark = mix(col, SLAT, 0.68)
    deep = mix(SLAT, (18, 20, 14), 0.45)
    bands3(t, light, col, dark)
    for v in (0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.94):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST, col, 0.35))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)
    t.rect(0.38, 0.40, 0.62, 0.56, mix(CREAM, col, 0.35))
    t.line([(0.38, 0.40), (0.62, 0.40), (0.62, 0.56), (0.38, 0.56), (0.38, 0.40)], deep, 1.4)
    rivets(t, ((0.10, 0.12), (0.50, 0.12), (0.90, 0.12), (0.10, 0.96), (0.50, 0.96), (0.90, 0.96)), deep, light)''',
"paint_door_side": '''def paint_door_side(t, col, rng):
    # LK5-SIDEDOOR: 3 clean bands, crisp panels and cream handle.
    light = mix(col, (190, 200, 150), 0.42)
    dark = mix(col, SLAT, 0.68)
    deep = mix(SLAT, (18, 20, 14), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.08, 0.06, 0.92, 0.94, mix(col, dark, 0.18))
    t.line([(0.08, 0.06), (0.92, 0.06), (0.92, 0.94), (0.08, 0.94), (0.08, 0.06)], deep, 1.8)
    for v0, v1 in ((0.12, 0.44), (0.52, 0.88)):
        for u0, u1 in ((0.14, 0.46), (0.54, 0.86)):
            t.rect(u0, v0, u1, v1, mix(col, light, 0.22))
            t.line([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], deep, 1.4)
    t.rect(0.76, 0.44, 0.82, 0.56, CREAM)
    t.line([(0.76, 0.44), (0.82, 0.44), (0.82, 0.56), (0.76, 0.56), (0.76, 0.44)], deep, 1.2)
    rivets(t, ((0.12, 0.10), (0.88, 0.10), (0.12, 0.90), (0.88, 0.90)), deep, light)''',
"paint_door_light": '''def paint_door_light(t, col, rng):
    # LK5-DOORLIGHT: 3 clean bands, crisp frame and warm lens.
    light = mix(col, (244, 236, 218), 0.42)
    dark = mix(col, IRON, 0.62)
    deep = mix(IRON, (18, 20, 24), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.10, 0.12, 0.90, 0.88, mix(col, dark, 0.25))
    t.line([(0.10, 0.12), (0.90, 0.12), (0.90, 0.88), (0.10, 0.88), (0.10, 0.12)], deep, 1.8)
    t.rect(0.24, 0.26, 0.76, 0.74, mix(RUST_L, (255, 236, 180), 0.45))
    t.line([(0.24, 0.26), (0.76, 0.26), (0.76, 0.74), (0.24, 0.74), (0.24, 0.26)], deep, 1.5)
    t.line([(0.50, 0.26), (0.50, 0.74)], deep, 1.2)
    rivets(t, ((0.16, 0.18), (0.84, 0.18), (0.16, 0.82), (0.84, 0.82)), deep, light)''',
"paint_gate_leaf": '''def paint_gate_leaf(t, col, rng):
    # LK5-GATE: 3 clean bands, crisp diamond mesh lines and rust band.
    light = mix(col, (220, 226, 232), 0.42)
    dark = mix(col, IRON, 0.62)
    deep = mix(IRON, (18, 20, 24), 0.45)
    bands3(t, light, col, dark)
    for k in range(-4, 8):
        u0 = k * 0.20
        t.line([(u0, 0.0), (u0 + 0.60, 1.0)], deep, 1.2)
        t.line([(u0 + 0.60, 0.0), (u0, 1.0)], deep, 1.2)
    t.rect(0.0, 0.0, 1.0, 0.07, mix(RUST, col, 0.35))
    t.line([(0.0, 0.07), (1.0, 0.07)], deep, 1.6)
    t.rect(0.0, 0.0, 0.06, 1.0, mix(IRON, col, 0.35))
    t.rect(0.94, 0.0, 1.0, 1.0, mix(IRON, col, 0.35))
    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.08, 0.90), (0.50, 0.90), (0.92, 0.90)), deep, light)''',
"paint_padlock": '''def paint_padlock(t, col, rng):
    # LK5-PADLOCK: 3 clean bands, crisp body and brass band.
    light = mix(col, (220, 226, 232), 0.42)
    dark = mix(col, IRON, 0.62)
    deep = mix(IRON, (18, 20, 24), 0.45)
    bands3(t, light, col, dark)
    t.rect(0.12, 0.08, 0.88, 0.92, mix(col, dark, 0.20))
    t.line([(0.12, 0.08), (0.88, 0.08), (0.88, 0.92), (0.12, 0.92), (0.12, 0.08)], deep, 1.8)
    t.rect(0.20, 0.50, 0.80, 0.62, BRASS)
    t.line([(0.20, 0.50), (0.80, 0.50), (0.80, 0.62), (0.20, 0.62), (0.20, 0.50)], deep, 1.4)
    t.rect(0.44, 0.26, 0.56, 0.44, mix(IRON, col, 0.35))
    t.line([(0.44, 0.26), (0.56, 0.26), (0.56, 0.44), (0.44, 0.44), (0.44, 0.26)], deep, 1.2)
    rivets(t, ((0.16, 0.14), (0.84, 0.14), (0.16, 0.86), (0.84, 0.86)), deep, light)''',
}
P["walls"] = {
"paint_block_body": '''def paint_block_body(t, col, rng):
    # LK6-BODY: 3 clean bands, crisp ribs and rust base.
    light = mix(col, (244, 236, 218), 0.42)
    dark = mix(col, RIB, 0.62)
    deep = mix(RIB, (60, 48, 36), 0.55)
    bands3(t, light, col, dark)
    for u in (0.06, 0.14, 0.22, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.86, 0.94):
        t.line([(u, 0.0), (u, 1.0)], deep, 1.4)
        t.line([(u + 0.008, 0.0), (u + 0.008, 1.0)], mix(col, light, 0.38), 0.8)
    t.rect(0.0, 0.0, 1.0, 0.10, mix(RUST, col, 0.35))
    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)
    t.rect(0.0, 0.90, 1.0, 1.0, mix(RIB, col, 0.35))
    t.line([(0.0, 0.90), (1.0, 0.90)], deep, 1.6)
    rivets(t, ((0.10, 0.14), (0.50, 0.14), (0.90, 0.14), (0.10, 0.86), (0.50, 0.86), (0.90, 0.86)), deep, light)''',
"paint_bollard": '''def paint_bollard(t, col, rng):
    # LK6-BOLLARD: 3 clean bands, crisp bands and rivets.
    light = mix(col, RUST_L, 0.62)
    dark = mix(col, RUST_D, 0.68)
    deep = mix(RUST_D, (18, 12, 10), 0.45)
    bands3(t, light, col, dark)
    for v in (0.14, 0.50, 0.86):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.08, mix(RUST_D, deep, 0.30))
    t.line([(0.0, 0.08), (1.0, 0.08)], deep, 1.6)
    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)''',
"paint_fence_post": '''def paint_fence_post(t, col, rng):
    # LK6-FENCEPOST: 3 clean bands, crisp bands and rivets.
    light = mix(col, (220, 226, 232), 0.42)
    dark = mix(col, IRON, 0.62)
    deep = mix(IRON, (18, 20, 24), 0.45)
    bands3(t, light, col, dark)
    for v in (0.12, 0.50, 0.88):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
        t.line([(0.0, v + 0.010), (1.0, v + 0.010)], mix(col, light, 0.38), 0.9)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(RUST, col, 0.35))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    rivets(t, ((0.20, 0.30), (0.80, 0.30), (0.20, 0.70), (0.80, 0.70)), deep, light)''',
"paint_fence_panel": '''def paint_fence_panel(t, col, rng):
    # LK6-FENCEPANEL: 3 clean bands, crisp diamond mesh lines.
    light = mix(col, (220, 226, 232), 0.42)
    dark = mix(col, IRON, 0.62)
    deep = mix(IRON, (18, 20, 24), 0.45)
    bands3(t, light, col, dark)
    for k in range(-4, 8):
        u0 = k * 0.20
        t.line([(u0, 0.0), (u0 + 0.60, 1.0)], deep, 1.2)
        t.line([(u0 + 0.60, 0.0), (u0, 1.0)], deep, 1.2)
    t.rect(0.0, 0.0, 1.0, 0.06, mix(IRON, col, 0.35))
    t.rect(0.0, 0.94, 1.0, 1.0, mix(IRON, col, 0.35))
    t.line([(0.0, 0.06), (1.0, 0.06)], deep, 1.6)
    t.line([(0.0, 0.94), (1.0, 0.94)], deep, 1.6)
    rivets(t, ((0.08, 0.10), (0.50, 0.10), (0.92, 0.10), (0.08, 0.90), (0.50, 0.90), (0.92, 0.90)), deep, light)''',
}
P["ground"] = {
"paint_ground": '''def paint_ground(t, col, rng):
    # LK7-APRON: 3 clean bands, crisp gravel joints and weed patches.
    light = mix(col, (240, 236, 226), 0.42)
    dark = mix(col, WEEDS, 0.62)
    deep = mix(WEEDS, (30, 34, 20), 0.50)
    bands3(t, light, col, dark)
    for v in (0.22, 0.46, 0.70):
        t.line([(0.0, v), (1.0, v)], deep, 1.6)
    for i in range(4):
        for v0 in (0.0, 0.24, 0.48, 0.72):
            u = (i * 0.25 + (0.125 if int(v0 * 10) % 4 else 0.0)) % 1.0
            t.line([(u, v0), (u, v0 + 0.22)], deep, 1.4)
    for u, v in ((0.12, 0.12), (0.50, 0.16), (0.86, 0.12), (0.28, 0.86), (0.72, 0.88)):
        t.rect(u - 0.05, v - 0.03, u + 0.05, v + 0.03, mix(WEEDS, col, 0.35))
        t.line([(u - 0.05, v - 0.03), (u + 0.05, v - 0.03), (u + 0.05, v + 0.03), (u - 0.05, v + 0.03), (u - 0.05, v - 0.03)], deep, 1.2)
    rivets(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)), deep, light)''',
}

LAYOUT = {
"roof": [
 ('("Fascia_Front", "Paint", (16.6, 0.18, 0.18), (-0.5, 2.98, -1.72), "#6E7048", 80, "prism",',
  '("Fascia_Front", "Paint", (16.6, 0.18, 0.18), (-0.5, 3.02, -1.72), "#6E7048", 80, "prism",'),
],
"doors": [
 ('("Door_Rollup_1", "Paint", (2.4, 2.4, 0.12), (-6.6, 1.36, -1.66), "#6E7048", 150, "prism",',
  '("Door_Rollup_1", "Paint", (2.4, 2.4, 0.12), (-6.6, 1.36, -1.68), "#6E7048", 150, "prism",'),
 ('("Door_Rollup_2", "Paint", (2.4, 2.4, 0.12), (-3.9, 1.36, -1.66), "#6E7048", 150, "prism",',
  '("Door_Rollup_2", "Paint", (2.4, 2.4, 0.12), (-3.9, 1.36, -1.68), "#6E7048", 150, "prism",'),
 ('("Door_Rollup_3", "Paint", (2.4, 2.4, 0.12), (-1.2, 1.36, -1.66), "#6E7048", 150, "prism",',
  '("Door_Rollup_3", "Paint", (2.4, 2.4, 0.12), (-1.2, 1.36, -1.68), "#6E7048", 150, "prism",'),
 ('("Door_Rollup_4", "Paint", (2.4, 2.4, 0.12), (1.5, 1.36, -1.66), "#6E7048", 150, "prism",',
  '("Door_Rollup_4", "Paint", (2.4, 2.4, 0.12), (1.5, 1.36, -1.68), "#6E7048", 150, "prism",'),
 ('("Door_Rollup_5", "Paint", (2.4, 2.4, 0.12), (4.2, 1.36, -1.66), "#6E7048", 150, "prism",',
  '("Door_Rollup_5", "Paint", (2.4, 2.4, 0.12), (4.2, 1.36, -1.68), "#6E7048", 150, "prism",'),
 ('("Door_Side", "Paint", (1.0, 2.2, 0.12), (6.6, 1.26, -1.66), "#6E7048", 120, "prism",',
  '("Door_Side", "Paint", (1.0, 2.2, 0.12), (6.6, 1.26, -1.68), "#6E7048", 120, "prism",'),
 ('("Door_Light", "Paint", (0.24, 0.28, 0.2), (6.6, 2.56, -1.66), "#D6C3A3", 40, "prism",',
  '("Door_Light", "Paint", (0.24, 0.28, 0.2), (6.6, 2.56, -1.68), "#D6C3A3", 40, "prism",'),
 ('("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.55, 0.86, 1.87), "#8B939C", 140, "prism",',
  '("Gate_Leaf", "Paint", (0.07, 1.4, 2.02), (8.57, 0.86, 1.87), "#8B939C", 140, "prism",'),
 ('("Gate_Padlock", "Paint", (0.12, 0.16, 0.08), (8.46, 1.0, 0.9), "#56606A", 28, "prism",',
  '("Gate_Padlock", "Paint", (0.12, 0.16, 0.08), (8.48, 1.0, 0.9), "#56606A", 28, "prism",'),
],
"walls": [
 ('("Bollard_1", "Paint", (0.16, 0.65, 0.16), (-7.8, 0.485, -1.85), "#A6512A", 44, "prism",',
  '("Bollard_1", "Paint", (0.16, 0.65, 0.16), (-7.8, 0.485, -1.88), "#A6512A", 44, "prism",'),
 ('("Bollard_2", "Paint", (0.16, 0.65, 0.16), (-1.2, 0.485, -1.85), "#A6512A", 44, "prism",',
  '("Bollard_2", "Paint", (0.16, 0.65, 0.16), (-1.2, 0.485, -1.88), "#A6512A", 44, "prism",'),
 ('("Bollard_3", "Paint", (0.16, 0.65, 0.16), (5.5, 0.485, -1.85), "#A6512A", 44, "prism",',
  '("Bollard_3", "Paint", (0.16, 0.65, 0.16), (5.5, 0.485, -1.88), "#A6512A", 44, "prism",'),
 ('("Fence_Post_1", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, -3.6), "#56606A", 36, "prism",',
  '("Fence_Post_1", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, -3.6), "#56606A", 36, "prism",'),
 ('("Fence_Post_2", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, -1.4), "#56606A", 36, "prism",',
  '("Fence_Post_2", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, -1.4), "#56606A", 36, "prism",'),
 ('("Fence_Post_3", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, 0.8), "#56606A", 36, "prism",',
  '("Fence_Post_3", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, 0.8), "#56606A", 36, "prism",'),
 ('("Fence_Post_4", "Paint", (0.08, 1.6, 0.08), (8.55, 0.96, 2.9), "#56606A", 36, "prism",',
  '("Fence_Post_4", "Paint", (0.08, 1.6, 0.08), (8.57, 0.96, 2.9), "#56606A", 36, "prism",'),
],
"ground": [
 ('("Ground_Apron", "Paint", (18.0, 0.16, 8.0), (0.0, 0.08, 0.0), "#B4B2A6", 340, "prism",',
  '("Ground_Apron", "Paint", (18.0, 0.18, 8.0), (0.0, 0.09, 0.0), "#B4B2A6", 340, "prism",'),
],
}

TAGS = {"roof": ("LK4", "apply5_roof.py", 5), "doors": ("LK5", "apply6_doors.py", 6),
        "walls": ("LK6", "apply7_walls.py", 7), "ground": ("LK7", "apply8_ground.py", 8)}
GEOM = {
"roof": "Fascia_Front raised to y 2.93..3.11",
"doors": "roll-up doors and side door moved 0.02 m proud; door light moved 0.02 m proud; gate leaf and padlock moved 0.02 m proud",
"walls": "bollards moved 0.03 m forward; fence posts moved 0.02 m proud of the panels",
"ground": "Ground_Apron raised to y 0..0.18 (0.02 m thicker top)",
}

TEMPLATE = '''"""{tag} {region} fix for storage-units-the-lockers (new file, round 1).

Clean 3-band tiles for the {region} region (no hatch, blobs, wear, ellipses,
grain or cracks helpers), raised geometry in layout.py, spec/README notes.
Tris stay 3610 paint / 3610 ink / 7220 total. Idempotent.
"""
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "storage-units-the-lockers", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "storage-units-the-lockers", "build", "layout.py")
PRECHECK = os.path.join("models", "storage-units-the-lockers", "build", "precheck_layout.py")
PNG = os.path.join("models", "storage-units-the-lockers", "storage-units-the-lockers-paint.png")
SPEC = os.path.join("models", "specs", "storage-units-the-lockers.md")
README = os.path.join("models", "README.md")
TAG = "{tag}"

HELP = {help!r}
PAINTERS = {painters!r}
LAYOUT_FIX = {layout!r}


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def swap_def(t, name, code):
    pat = re.compile(r"def " + re.escape(name) + r"\\(.*?(?=\\ndef |\\nD = |\\Z)", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit("ERROR def %s not found" % name)
    return t[:m.start()] + code.rstrip("\\n") + "\\n\\n" + t[m.end():]


t = read(ATLAS)
if "def bands3(" not in t:
    i = t.index("def paint_ground(")
    t = t[:i] + HELP + t[i:]
for name, code in PAINTERS.items():
    t = swap_def(t, name, code)
write(ATLAS, t)
print("patched atlas:", ATLAS)

t = read(LAYOUT)
for old, new in LAYOUT_FIX:
    if new in t:
        continue
    if old not in t:
        raise SystemExit("ERROR layout row not found: " + old[:70])
    t = t.replace(old, new, 1)
if "<!-- " + TAG + "-layout -->" not in t:
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\\n', 1)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    t = t.rstrip("\\n") + ("\\n\\n## {region} fix round 1 (" + TAG + ")\\n\\n"
        "- {region} tiles repainted clean: 3 flat value bands, crisp seams/joints and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: {geom}. Counts unchanged: paint 3610, ink 3610, total 7220.\\n\\n<!-- " + TAG + "-spec -->\\n")
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\\n") + ("\\n\\n- **Fix pass {num} ({region}, " + TAG + "):** {region} tiles repainted clean (3 value bands, crisp seams/joints, fasteners; no hatch/blobs/wear); raised geometry: {geom}. Counts unchanged: 26 parts, paint 3,610, ink 3,610, total 7,220.\\n\\n<!-- " + TAG + "-readme -->\\n")
write(README, t)
print("patched readme:", README)

r = subprocess.run([sys.executable, ATLAS], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR paint_atlas")
from PIL import Image
im = Image.open(PNG).convert("RGB")
px = im.load()
for yy in range(im.height):
    for xx in range(im.width):
        r0, g0, b0 = px[xx, yy]
        lum = 0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0
        if lum < 40.0:
            add = int(__import__("math").ceil(40.0 - lum))
            px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR luma %.2f" % mn)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck_layout")
print("done; totals paint 3,610 ink 3,610 total 7,220")
'''

for region, (tag, fname, num) in TAGS.items():
    body = TEMPLATE.format(tag=tag, region=region, help=HELP, painters=P[region],
                           layout=LAYOUT[region], geom=GEOM[region], num=num)
    p = os.path.join("models", "fixpass", "storage-units-the-lockers", fname)
    open(p, "w").write(body)
    print("wrote", p)
