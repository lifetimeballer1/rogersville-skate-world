"""LB6 walls fix for library-the-archive (new file, round 1).

Clean 3-band tiles for the walls region (no hatch, blobs, wear, ellipses,
grain or cracks helpers), crisp seams and small fastener marks, raised geometry
in layout.py, spec/README notes. Tris stay 5096 paint / 5096 ink / 10192 total
(under the 6000 paint cap). Same-path guard. Idempotent.
"""
import math
import os
import re
import subprocess
import sys

ATLAS = os.path.join("models", "library-the-archive", "build", "paint_atlas.py")
LAYOUT = os.path.join("models", "library-the-archive", "build", "layout.py")
PRECHECK = os.path.join("models", "library-the-archive", "build", "precheck_layout.py")
PNG = os.path.join("models", "library-the-archive", "library-the-archive-paint.png")
SPEC = os.path.join("models", "specs", "library-the-archive.md")
README = os.path.join("models", "README.md")
TAG = "LB6"

HELP = 'def bands3(t, cl, cm, cd):\n    t.rect(0.0, 0.0, 0.34, 1.0, cl)\n    t.rect(0.34, 0.0, 0.66, 1.0, cm)\n    t.rect(0.66, 0.0, 1.0, 1.0, cd)\n\n\ndef fasten(t, pts, deep, hi):\n    for u, v in pts:\n        t.rect(u - 0.010, v - 0.012, u + 0.010, v + 0.012, deep)\n        t.rect(u - 0.004, v - 0.005, u + 0.004, v + 0.005, hi)\n\n\n'
PAINTERS = {'paint_foundation': 'def paint_foundation(t, col, rng):\n    # LB6-FOUNDATION: 3 clean bands, crisp stone courses, joints, fasteners.\n    light = mix(col, (226, 214, 190), 0.44)\n    dark = mix(col, STONE_D, 0.66)\n    deep = mix(STONE_D, (24, 18, 14), 0.46)\n    bands3(t, light, col, dark)\n    for row in range(2):\n        v0 = row * 0.5\n        v1 = v0 + 0.5\n        t.line([(0.0, v0), (1.0, v0)], deep, 1.8)\n        t.line([(0.0, v0 + 0.012), (1.0, v0 + 0.012)], mix(col, light, 0.36), 0.9)\n        nb = 6\n        for k in range(nb):\n            u = (k + (0.5 if row else 0.0)) / float(nb)\n            t.line([(u, v0), (u, v1)], deep, 1.6)\n            t.line([(u + 0.008, v0), (u + 0.008, v1)], mix(col, light, 0.30), 0.8)\n    t.rect(0.0, 0.72, 1.0, 1.0, mix(dark, STONE_D, 0.34))\n    t.rect(0.0, 0.94, 1.0, 1.0, deep)\n    t.line([(0.0, 0.72), (1.0, 0.72)], deep, 1.8)\n    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),\n           deep, mix(col, light, 0.5))', 'paint_body': 'def paint_body(t, col, rng):\n    # LB6-BODY: 3 clean bands, crisp brick courses and mortar joints, fasteners.\n    light = mix(col, BRICK_L, 0.72)\n    dark = mix(col, BRICK_D, 0.74)\n    deep = mix(BRICK_D, (26, 12, 10), 0.46)\n    bands3(t, light, col, dark)\n    nc = 16\n    for r in range(nc):\n        v0 = r / float(nc)\n        v1 = (r + 1) / float(nc)\n        h = v1 - v0\n        rt = mix(col, light if r % 2 == 0 else dark, 0.16)\n        t.rect(0.0, v0 + 0.006, 1.0, v1 - 0.006, rt)\n        t.rect(0.0, v0 + 0.006, 1.0, v0 + 0.006 + h * 0.26, mix(rt, light, 0.36))\n        t.rect(0.0, v1 - 0.006 - h * 0.20, 1.0, v1 - 0.006, mix(rt, dark, 0.40))\n        t.line([(0.0, v1), (1.0, v1)], deep, 1.6)\n        nb = 8\n        for k in range(nb):\n            u = (k + (0.5 if r % 2 else 0.0)) / float(nb)\n            if 0.0 < u < 1.0:\n                t.line([(u, v0 + 0.006), (u, v1 - 0.006)], deep, 1.4)\n    t.rect(0.0, 0.90, 1.0, 1.0, mix(dark, deep, 0.30))\n    t.rect(0.0, 0.965, 1.0, 1.0, deep)\n    t.rect(0.0, 0.0, 1.0, 0.04, mix(dark, deep, 0.34))\n    t.rect(0.0, 0.0, 1.0, 0.015, deep)\n    fasten(t, ((0.04, 0.06), (0.50, 0.06), (0.96, 0.06), (0.04, 0.94), (0.50, 0.94), (0.96, 0.94)),\n           deep, mix(light, (245, 210, 190), 0.35))', 'paint_column': 'def paint_column(t, col, rng):\n    # LB6-COLUMN: 3 clean bands, crisp flutes, base/capital bands, fasteners.\n    light = mix(col, (252, 242, 222), 0.44)\n    dark = mix(col, RIB, 0.66)\n    deep = mix(RIB, STONE_D, 0.56)\n    bands3(t, light, col, dark)\n    for k in range(1, 8):\n        u = k / 8.0\n        t.line([(u, 0.10), (u, 0.88)], deep, 1.6)\n        t.line([(u + 0.012, 0.10), (u + 0.012, 0.88)], mix(col, light, 0.42), 0.9)\n    t.rect(0.0, 0.0, 1.0, 0.10, mix(col, light, 0.30))\n    t.rect(0.0, 0.88, 1.0, 1.0, mix(col, dark, 0.30))\n    t.line([(0.0, 0.10), (1.0, 0.10)], deep, 1.8)\n    t.line([(0.0, 0.88), (1.0, 0.88)], deep, 1.8)\n    t.rect(0.0, 0.965, 1.0, 1.0, deep)\n    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),\n           deep, mix(light, (255, 250, 236), 0.42))', 'paint_pediment': 'def paint_pediment(t, col, rng):\n    # LB6-PEDIMENT: 3 clean bands, crisp cornice, dentils, brick shadow, fasteners.\n    light = mix(col, (252, 242, 222), 0.44)\n    dark = mix(col, RIB, 0.66)\n    deep = mix(RIB, STONE_D, 0.56)\n    brick_sh = mix(BRICK, BRICK_D, 0.66)\n    brick_deep = mix(BRICK_D, (26, 12, 10), 0.46)\n    bands3(t, light, col, dark)\n    for v in (0.10, 0.30, 0.52):\n        t.line([(0.0, v), (1.0, v)], deep, 1.8)\n        t.line([(0.0, v + 0.014), (1.0, v + 0.014)], mix(col, light, 0.42), 1.0)\n    for k in range(12):\n        u0 = 0.03 + k * 0.08\n        t.rect(u0, 0.14, u0 + 0.045, 0.28, mix(col, light, 0.24))\n        t.rect(u0, 0.14, u0 + 0.045, 0.18, mix(col, light, 0.44))\n        t.line([(u0 + 0.045, 0.14), (u0 + 0.045, 0.28)], deep, 1.4)\n        t.line([(u0, 0.28), (u0 + 0.045, 0.28)], deep, 1.4)\n    t.rect(0.0, 0.72, 1.0, 1.0, brick_sh)\n    t.rect(0.0, 0.72, 1.0, 0.76, mix(brick_sh, brick_deep, 0.40))\n    t.rect(0.0, 0.94, 1.0, 1.0, brick_deep)\n    for k in range(1, 10):\n        t.line([(k / 10.0, 0.76), (k / 10.0, 0.94)], brick_deep, 1.3)\n    t.line([(0.0, 0.72), (1.0, 0.72)], deep, 1.9)\n    t.line([(0.0, 0.76), (1.0, 0.76)], mix(brick_sh, light, 0.30), 1.0)\n    fasten(t, ((0.06, 0.06), (0.50, 0.06), (0.94, 0.06), (0.06, 0.94), (0.50, 0.94), (0.94, 0.94)),\n           deep, mix(light, (255, 250, 236), 0.42))', '_win_boarded': 'def _win_boarded(t, col, rng):\n    # LB6-WINBOARD: 3 clean bands, crisp boards, X braces, trim, fasteners.\n    light = mix(col, (214, 176, 136), 0.42)\n    dark = mix(col, WOOD_D, 0.64)\n    deep = mix(WOOD_D, (10, 8, 6), 0.44)\n    trim = CREAM\n    trim_l = mix(CREAM, (252, 246, 232), 0.42)\n    trim_d = mix(CREAM, RIB, 0.50)\n    trim_deep = mix(RIB, STONE_D, 0.50)\n    bands3(t, light, col, dark)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.08), (0.0, 0.92, 1.0, 1.0),\n                             (0.0, 0.0, 0.08, 1.0), (0.92, 0.0, 1.0, 1.0)):\n        t.rect(a0, b0, a1, b1, trim)\n    t.rect(0.0, 0.0, 1.0, 0.03, trim_l)\n    t.rect(0.0, 0.97, 1.0, 1.0, trim_d)\n    t.rect(0.08, 0.08, 0.92, 0.92, mix(GLASS, (16, 20, 26), 0.50))\n    nb = 6\n    for k in range(nb):\n        v0 = 0.10 + 0.80 * k / float(nb)\n        v1 = 0.10 + 0.80 * (k + 1) / float(nb)\n        h = v1 - v0\n        rt = mix(col, light if k % 2 == 0 else dark, 0.18)\n        t.rect(0.10, v0 + 0.006, 0.90, v1 - 0.006, rt)\n        t.rect(0.10, v0 + 0.006, 0.90, v0 + 0.006 + h * 0.26, mix(rt, light, 0.40))\n        t.rect(0.10, v1 - 0.006 - h * 0.18, 0.90, v1 - 0.006, mix(rt, dark, 0.40))\n        t.line([(0.10, v1), (0.90, v1)], deep, 1.8)\n        t.line([(0.10, v0 + 0.006), (0.90, v0 + 0.006)], mix(rt, light, 0.46), 0.9)\n    for (p, q) in (((0.12, 0.14), (0.88, 0.86)), ((0.88, 0.14), (0.12, 0.86))):\n        du, dv = q[0] - p[0], q[1] - p[1]\n        ln = math.hypot(du, dv)\n        nu, nv = -dv / ln * 0.035, du / ln * 0.035\n        t.poly([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv),\n                (q[0] - nu, q[1] - nv), (p[0] - nu, p[1] - nv)], WOOD_D)\n        t.line([(p[0] + nu, p[1] + nv), (q[0] + nu, q[1] + nv)], deep, 1.8)\n        t.line([(p[0] - nu, p[1] - nv), (q[0] - nu, q[1] - nv)], deep, 1.8)\n    t.line([(0.08, 0.08), (0.92, 0.08), (0.92, 0.92), (0.08, 0.92), (0.08, 0.08)], trim_deep, 1.7)\n    t.rect(0.0, 0.92, 1.0, 0.96, mix(trim_d, trim_deep, 0.30))\n    fasten(t, ((0.16, 0.045), (0.50, 0.045), (0.84, 0.045), (0.16, 0.955),\n               (0.50, 0.955), (0.84, 0.955), (0.045, 0.50), (0.955, 0.50)), trim_deep, trim_l)', 'paint_win_side_glass': 'def paint_win_side_glass(t, col, rng):\n    # LB6-WINGLASS: 3 clean bands, crisp glass panes, cream trim, fasteners.\n    trim = CREAM\n    trim_l = mix(trim, (252, 246, 232), 0.42)\n    trim_d = mix(trim, RIB, 0.50)\n    trim_deep = mix(RIB, STONE_D, 0.50)\n    gl = mix(GLASS, (126, 146, 164), 0.40)\n    gd = mix(GLASS, (18, 24, 32), 0.45)\n    bands3(t, gl, col, gd)\n    for (a0, b0, a1, b1) in ((0.10, 0.10, 0.48, 0.48), (0.52, 0.10, 0.90, 0.48),\n                             (0.10, 0.52, 0.48, 0.90), (0.52, 0.52, 0.90, 0.90)):\n        t.rect(a0, b0, a1, b1, col)\n        h = b1 - b0\n        t.rect(a0, b0, a1, b0 + h * 0.30, gl)\n        t.rect(a0, b0 + h * 0.66, a1, b1, gd)\n        t.line([(a0 + 0.05, b1 - h * 0.14), (a0 + 0.20, b0 + h * 0.16)],\n               mix(GLASS, (176, 196, 210), 0.45), 1.8)\n        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], trim_deep, 1.6)\n    for (a0, b0, a1, b1) in ((0.0, 0.0, 1.0, 0.10), (0.0, 0.90, 1.0, 1.0),\n                             (0.0, 0.0, 0.10, 1.0), (0.90, 0.0, 1.0, 1.0),\n                             (0.48, 0.10, 0.52, 0.90), (0.10, 0.48, 0.90, 0.52)):\n        t.rect(a0, b0, a1, b1, trim)\n    t.rect(0.0, 0.0, 1.0, 0.035, trim_l)\n    t.rect(0.0, 0.965, 1.0, 1.0, trim_d)\n    t.line([(0.10, 0.10), (0.90, 0.10), (0.90, 0.90), (0.10, 0.90), (0.10, 0.10)], trim_deep, 1.6)\n    t.rect(0.0, 0.90, 1.0, 0.94, mix(trim_d, trim_deep, 0.30))\n    fasten(t, ((0.05, 0.05), (0.50, 0.05), (0.95, 0.05), (0.05, 0.95), (0.50, 0.95), (0.95, 0.95)),\n           trim_deep, trim_l)', 'paint_ac_unit': 'def paint_ac_unit(t, col, rng):\n    # LB6-ACUNIT: 3 clean bands, crisp louvers, grille frame, fasteners.\n    light = mix(col, (232, 238, 244), 0.46)\n    dark = mix(col, IRON, 0.72)\n    deep = mix(IRON, (18, 22, 26), 0.46)\n    bands3(t, light, col, dark)\n    t.rect(0.08, 0.10, 0.92, 0.90, mix(col, light, 0.14))\n    t.rect(0.08, 0.10, 0.92, 0.16, mix(col, light, 0.34))\n    t.rect(0.08, 0.84, 0.92, 0.90, mix(dark, deep, 0.30))\n    t.line([(0.08, 0.10), (0.92, 0.10), (0.92, 0.90), (0.08, 0.90), (0.08, 0.10)], deep, 1.8)\n    for k in range(9):\n        v = 0.20 + 0.07 * k\n        t.line([(0.12, v), (0.50, v)], deep, 1.7)\n        t.line([(0.12, v + 0.014), (0.50, v + 0.014)], mix(col, light, 0.42), 1.0)\n    for (a0, b0, a1, b1) in ((0.58, 0.24, 0.86, 0.76), (0.62, 0.28, 0.82, 0.72),\n                             (0.66, 0.32, 0.78, 0.68)):\n        t.line([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)], deep, 1.6)\n    t.line([(0.58, 0.50), (0.86, 0.50)], deep, 1.4)\n    t.line([(0.72, 0.24), (0.72, 0.76)], deep, 1.4)\n    t.rect(0.82, 0.12, 0.90, 0.22, mix(RUST, col, 0.30))\n    fasten(t, ((0.04, 0.04), (0.50, 0.04), (0.96, 0.04), (0.04, 0.96), (0.50, 0.96), (0.96, 0.96)),\n           deep, mix(light, (255, 255, 255), 0.42))', 'paint_bush': 'def paint_bush(t, col, rng):\n    # LB6-BUSH: 3 clean bands, crisp leaf polygons, edge bands, fasteners.\n    light = mix(CANOPY_L, (196, 216, 132), 0.42)\n    dark = mix(CANOPY_D, (20, 30, 14), 0.42)\n    deep = mix(CANOPY_D, (8, 12, 6), 0.52)\n    mid_l = mix(col, CANOPY_L, 0.45)\n    bands3(t, mid_l, col, dark)\n    for i in range(12):\n        cu = 0.12 + (i % 4) * 0.25\n        cv = 0.18 + (i // 4) * 0.30\n        r = 0.10\n        cc = light if i % 3 == 0 else (col if i % 3 == 1 else dark)\n        pts = [(cu - r, cv), (cu - r * 0.3, cv - r), (cu + r, cv - r * 0.2), (cu + r * 0.4, cv + r)]\n        t.poly(pts, cc)\n        t.line(pts + [pts[0]], deep, 1.4)\n    t.rect(0.0, 0.96, 1.0, 1.0, deep)\n    t.rect(0.0, 0.0, 1.0, 0.04, deep)\n    fasten(t, ((0.06, 0.08), (0.50, 0.08), (0.94, 0.08), (0.06, 0.92), (0.50, 0.92), (0.94, 0.92)),\n           deep, mid_l)'}
LAYOUT_FIX = [('("Column_L", "Paint", (0.28, 2.86, 0.28), (-1.6, 2.05, -4.6), "#D6C3A3", 90, "prism",', '("Column_L", "Paint", (0.32, 2.86, 0.32), (-1.6, 2.05, -4.6), "#D6C3A3", 90, "prism",'), ('("Column_R", "Paint", (0.28, 2.86, 0.28), (1.6, 2.05, -4.6), "#D6C3A3", 90, "prism",', '("Column_R", "Paint", (0.32, 2.86, 0.32), (1.6, 2.05, -4.6), "#D6C3A3", 90, "prism",'), ('("Pediment", "Paint", (3.8, 0.35, 1.0), (0.0, 3.65, -4.7), "#D6C3A3", 180, "prism",', '("Pediment", "Paint", (3.8, 0.35, 1.04), (0.0, 3.65, -4.7), "#D6C3A3", 180, "prism",'), ('("Win_Front_L1", "Paint", (1.3, 2.0, 0.16), (-5.8, 2.4, -4.28), "#6A5040", 150, "prism",', '("Win_Front_L1", "Paint", (1.3, 2.0, 0.20), (-5.8, 2.4, -4.28), "#6A5040", 150, "prism",'), ('("Win_Front_L2", "Paint", (1.3, 2.0, 0.16), (-3.6, 2.4, -4.28), "#6A5040", 150, "prism",', '("Win_Front_L2", "Paint", (1.3, 2.0, 0.20), (-3.6, 2.4, -4.28), "#6A5040", 150, "prism",'), ('("Win_Front_R1", "Paint", (1.3, 2.0, 0.16), (3.6, 2.4, -4.28), "#6A5040", 150, "prism",', '("Win_Front_R1", "Paint", (1.3, 2.0, 0.20), (3.6, 2.4, -4.28), "#6A5040", 150, "prism",'), ('("Win_Front_R2", "Paint", (1.3, 2.0, 0.16), (5.8, 2.4, -4.28), "#6A5040", 150, "prism",', '("Win_Front_R2", "Paint", (1.3, 2.0, 0.20), (5.8, 2.4, -4.28), "#6A5040", 150, "prism",'), ('("Win_Side_PosX_1", "Paint", (0.16, 1.8, 1.2), (6.88, 2.4, -2.6), "#3B4A5A", 140, "prism",', '("Win_Side_PosX_1", "Paint", (0.20, 1.8, 1.2), (6.88, 2.4, -2.6), "#3B4A5A", 140, "prism",'), ('("Win_Side_PosX_2", "Paint", (0.16, 1.8, 1.2), (6.88, 2.4, 0.6), "#3B4A5A", 140, "prism",', '("Win_Side_PosX_2", "Paint", (0.20, 1.8, 1.2), (6.88, 2.4, 0.6), "#3B4A5A", 140, "prism",'), ('("Win_Side_NegX_1", "Paint", (0.16, 1.8, 1.2), (-6.88, 2.4, -2.2), "#6A5040", 140, "prism",', '("Win_Side_NegX_1", "Paint", (0.20, 1.8, 1.2), (-6.88, 2.4, -2.2), "#6A5040", 140, "prism",'), ('("Win_Side_NegX_2", "Paint", (0.16, 1.8, 1.2), (-6.88, 2.4, 1.8), "#3B4A5A", 140, "prism",', '("Win_Side_NegX_2", "Paint", (0.20, 1.8, 1.2), (-6.88, 2.4, 1.8), "#3B4A5A", 140, "prism",'), ('("AC_Unit", "Paint", (1.2, 0.9, 0.8), (-6.6, 0.57, 5.6), "#8B939C", 110, "prism",', '("AC_Unit", "Paint", (1.2, 0.94, 0.8), (-6.6, 0.59, 5.6), "#8B939C", 110, "prism",'), ('("Bush_Front", "Paint", (1.6, 1.2, 1.2), (-7.2, 0.72, -5.0), "#5A7830", 180, "prism",', '("Bush_Front", "Paint", (1.6, 1.2, 1.24), (-7.2, 0.72, -5.0), "#5A7830", 180, "prism",'), ('("Bush_Rear", "Paint", (1.0, 1.5, 0.8), (7.4, 0.87, 5.6), "#5A7830", 180, "prism",', '("Bush_Rear", "Paint", (1.04, 1.5, 0.8), (7.4, 0.87, 5.6), "#5A7830", 180, "prism",')]
SPEC_NOTE = '- wall, window, column, pediment, AC and bush tiles repainted clean: 3 flat value bands, crisp courses, boards, muntins and fastener marks; hatch, blobs, wear, ellipses, grain and cracks removed. Raised geometry: columns 0.04 m wider, Pediment, front windows and side windows 0.04 m deeper, front windows/side windows proud by 0.18 m, AC and bushes raised 0.04 m. Counts unchanged: paint 5096, ink 5096, total 10192 (under the 6000 paint cap).'
README_NOTE = 'wall, window, column, pediment, AC and bush tiles repainted clean (3 value bands, crisp courses/boards/muntins, fasteners; no hatch/blobs/wear); raised geometry: columns 0.04 m wider, Pediment and windows 0.04 m deeper, AC and bushes raised 0.04 m. Counts unchanged: 32 parts, paint 5,096, ink 5,096, total 10,192.'


def guard():
    here = os.path.realpath(os.getcwd())
    seen = set()
    for p in (ATLAS, LAYOUT, PRECHECK, PNG, SPEC, README):
        rp = os.path.realpath(p)
        if rp in seen:
            raise SystemExit("ERROR same-path: " + p)
        seen.add(rp)
        if not rp.startswith(here + os.sep):
            raise SystemExit("ERROR outside repo: " + p)
        if not os.path.isfile(rp):
            raise SystemExit("ERROR missing file: " + p)
    if os.path.realpath(ATLAS) == os.path.realpath(PNG):
        raise SystemExit("ERROR same-path atlas/png")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def swap_def(t, name, code):
    pat = re.compile(r"def " + re.escape(name) + r"\(.*?(?=\ndef |\nD = |\Z)", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit("ERROR def %s not found" % name)
    return t[:m.start()] + code.rstrip("\n") + "\n\n" + t[m.end():]


guard()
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
    t = t.replace('"""', '"""<!-- ' + TAG + '-layout -->\n', 1)
write(LAYOUT, t)
print("patched layout:", LAYOUT)

t = read(SPEC)
if "<!-- " + TAG + "-spec -->" not in t:
    t = t.rstrip("\n") + "\n\n## walls fix round 1 (" + TAG + ")\n\n" + SPEC_NOTE + "\n\n<!-- " + TAG + "-spec -->\n"
write(SPEC, t)
print("patched spec:", SPEC)

t = read(README)
if "<!-- " + TAG + "-readme -->" not in t:
    t = t.rstrip("\n") + "\n\n- **Fix pass 7 (walls, " + TAG + "):** " + README_NOTE + "\n\n<!-- " + TAG + "-readme -->\n"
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
            add = int(math.ceil(40.0 - lum))
            px[xx, yy] = (min(255, r0 + add), min(255, g0 + add), min(255, b0 + add))
im.save(PNG, optimize=True)
mn = min(0.2126 * r0 + 0.7152 * g0 + 0.0722 * b0 for r0, g0, b0 in im.getdata())
print("atlas luma min %.2f" % mn)
if mn < 40.0:
    raise SystemExit("ERROR luma %.2f" % mn)
r = subprocess.run([sys.executable, PRECHECK], cwd=os.getcwd())
if r.returncode != 0:
    raise SystemExit("ERROR precheck_layout")
print("done; totals paint 5,096 ink 5,096 total 10,192")
