"""Shared layout for the SUV rebuild (spec models/specs/suv.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Ref sheet (Drive Refs):
  roger-suv-ref-sheet.jpg   five views: front, side-L, rear, rear 3/4,
                            front 3/4. Faded sage-green boxy 4-door SUV with
                            roof rack (2 cargo bags + 2 blue jerry cans), dark
                            bull bar, horizontal-slat grille, three side windows
                            per side, rear spare tyre, tall rear tail lights.

Vehicle game-hook waiver (STYLE_BLENDER.md, 2026-12-19):
  4 materials: ink, mat_suv, mat_suv_glass, mat_suv_taillight
  8 draws: Suv_ink, Suv_Paint, Suv_Glass, Suv_TailLight and
           4 wheel meshes wheel_FL/FR/RL/RR.
Glass panes are real separate mesh rows and never enter the ink hull. The
tailgate is a four-part frame around the rear window. Wheel tyres carry a
painted dark ink ring in the tyre tile.
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "vehicle"

ORIGINS = {
    "wheel_FL": (-0.85, 0.38, -1.70),
    "wheel_FR": (0.85, 0.38, -1.70),
    "wheel_RL": (-0.85, 0.38, 1.70),
    "wheel_RR": (0.85, 0.38, 1.70),
}

# Muted warm palette for the sage SUV ref sheet.
SAGE = "73856B"
SAGE_LT = "89987A"
SAGE_DK = "55654F"
STEEL = "7E8280"
STEEL_LT = "A5A8A0"
STEEL_DK = "5A5E5C"
TRIM = "6E665C"
TRIM_LT = "8A8174"
TRIM_DK = "524B43"
RUBBER = "5E5A52"
RUBBER_LT = "7A756C"
RUBBER_DK = "4A4640"
GLASS = "7C8A88"
BRICK = "8E4638"
OCHRE = "B58A46"
GRILLE = "6B655C"
PLATE = "C8BCA2"
CARGO = "8C8068"
BLUE = "5E7A86"

WHEEL_MESHES = ["wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"]
MESH_ORDER = ["Paint", "Glass", "TailLight"] + WHEEL_MESHES
MATERIAL_OF_MESH = {
    "Paint": "mat_suv",
    "Glass": "mat_suv_glass",
    "TailLight": "mat_suv_taillight",
    "wheel_FL": "mat_suv",
    "wheel_FR": "mat_suv",
    "wheel_RL": "mat_suv",
    "wheel_RR": "mat_suv",
}
MESH_NODE = {
    "Paint": "Suv_Paint",
    "Glass": "Suv_Glass",
    "TailLight": "Suv_TailLight",
    "wheel_FL": "wheel_FL",
    "wheel_FR": "wheel_FR",
    "wheel_RL": "wheel_RL",
    "wheel_RR": "wheel_RR",
}


def mk_rings(c, half, ins, k):
    """k rings along an axis: chamfered end rings (inset) + full rings."""
    if k == 2:
        return [(c - half, 0.0), (c + half, 0.0)]
    if k == 3:
        return [(c - half, ins), (c, 0.0), (c + half, ins)]
    if k == 4:
        return [(c - half, ins), (c - half + ins, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 5:
        return [(c - half, ins), (c - half + ins, 0.0), (c, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    if k == 6:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.35, 0.0),
                (c + half * 0.35, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


def prism_z(size, style, prof="rect", c=0.0, ins=0.0, k=2, cap="flat"):
    return dict(axis="z", prof=prof, c=c, rings=mk_rings(0.0, size[2] * 0.5, ins, k), cap=cap, style=style)


# (name, mesh, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
PARTS = [
    # ---------------- lower body / hood / roof ----------------
    ("Lower_Body", "Paint", (1.60, 0.60, 4.86), (0.0, 0.70, 0.0), SAGE, 144, "prism",
     dict(axis="z", prof="rrect12", c=0.06, rings=mk_rings(0.0, 2.43, 0.06, 6), cap="fan", style="body")),
    ("Hood", "Paint", (1.48, 0.10, 0.92), (0.0, 0.99, -1.92), SAGE, 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-1.92, 0.46, 0.02, 4), cap="flat", style="hood")),
    ("Front_Fascia", "Paint", (1.62, 0.42, 0.10), (0.0, 0.76, -2.46), SAGE, 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-2.46, 0.05, 0.02, 5), cap="flat", style="fascia")),
    ("Cowl", "Paint", (1.56, 0.10, 0.22), (0.0, 1.01, -1.53), TRIM, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.53, 0.11, 0.02, 3), cap="fan", style="cowl")),
    ("Roof", "Paint", (1.64, 0.06, 3.72), (0.0, 1.67, 0.50), SAGE, 72, "prism",
     dict(axis="z", prof="rrect12", c=0.03, rings=[(-1.36, 0.016), (-0.30, 0.0), (2.36, 0.016)], cap="fan", style="roof")),

    # ---------------- glass: 8 real panes, never in HULL_PARTS ----------------
    ("Windshield", "Glass", (1.36, 0.61, 0.31), (0.0, 1.335, -1.465), GLASS, 12, "rake",
     dict(y0=1.03, y1=1.64, zf_bottom=-1.62, zf_top=-1.36, thick=0.05, style="glass")),
    # Front side panes: raked front edge follows the A-pillar back face (zf+0.10); vertical rear edge z -0.302.
    ("Glass_Front_L", "Glass", (0.04, 0.60, 1.213737705), (-0.835, 1.34, -0.9088688525), GLASS, 24, "pane",
     dict(y0=1.04, y1=1.64, zf_bottom=-1.515737705, zf_top=-1.26, zrear=-0.302, style="glass_side")),
    ("Glass_Front_R", "Glass", (0.04, 0.60, 1.213737705), (0.835, 1.34, -0.9088688525), GLASS, 24, "pane",
     dict(y0=1.04, y1=1.64, zf_bottom=-1.515737705, zf_top=-1.26, zrear=-0.302, style="glass_side")),
    ("Glass_RearDoor_L", "Glass", (0.04, 0.60, 1.156), (-0.835, 1.34, 0.28), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.28, 0.578, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_RearDoor_R", "Glass", (0.04, 0.60, 1.156), (0.835, 1.34, 0.28), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.28, 0.578, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_Quarter_L", "Glass", (0.04, 0.60, 1.078), (-0.835, 1.34, 1.401), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.401, 0.539, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_Quarter_R", "Glass", (0.04, 0.60, 1.078), (0.835, 1.34, 1.401), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.401, 0.539, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_Rear", "Glass", (1.30, 0.50, 0.04), (0.0, 1.35, 2.42), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.42, 0.02, 0.0, 3), cap="fan", style="glass_rear")),

    # ---------------- pillars / window frames / belt ----------------
    # A-pillars: raked slab x 0.68..0.887 (outer face 3.2 cm proud of the glass at 0.855; inner edge meets the windshield edge).
    ("Pillar_A_L", "Paint", (0.207, 0.61, 0.36), (-0.7835, 1.335, -1.44), RUBBER, 12, "rake",
     dict(y0=1.03, y1=1.64, zf_bottom=-1.62, zf_top=-1.36, thick=0.10, style="pillar")),
    ("Pillar_A_R", "Paint", (0.207, 0.61, 0.36), (0.7835, 1.335, -1.44), RUBBER, 12, "rake",
     dict(y0=1.03, y1=1.64, zf_bottom=-1.62, zf_top=-1.36, thick=0.10, style="pillar")),
    ("Pillar_B_L", "Paint", (0.08, 0.60, 0.12), (-0.80, 1.34, -0.34), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.34, 0.06, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_B_R", "Paint", (0.08, 0.60, 0.12), (0.80, 1.34, -0.34), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.34, 0.06, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_C_L", "Paint", (0.08, 0.60, 0.20), (-0.80, 1.34, 0.96), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.96, 0.10, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_C_R", "Paint", (0.08, 0.60, 0.20), (0.80, 1.34, 0.96), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.96, 0.10, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_D_L", "Paint", (0.08, 0.64, 0.46), (-0.80, 1.32, 2.145), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.145, 0.23, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_D_R", "Paint", (0.08, 0.64, 0.46), (0.80, 1.32, 2.145), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.145, 0.23, 0.0, 2), cap="flat", style="pillar")),
    ("Belt_Trim_L", "Paint", (0.08, 0.07, 4.70), (-0.80, 1.005, 0.05), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.05, 2.35, 0.0, 2), cap="flat", style="belt_trim")),
    ("Belt_Trim_R", "Paint", (0.08, 0.07, 4.70), (0.80, 1.005, 0.05), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.05, 2.35, 0.0, 2), cap="flat", style="belt_trim")),

    # ---------------- doors / handles / mirrors / side step ----------------
    ("Door_Seam_A_L", "Paint", (0.05, 0.58, 0.04), (-0.82, 0.71, -1.12), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.12, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_A_R", "Paint", (0.05, 0.58, 0.04), (0.82, 0.71, -1.12), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.12, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_B_L", "Paint", (0.05, 0.58, 0.04), (-0.82, 0.71, -0.32), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.32, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_B_R", "Paint", (0.05, 0.58, 0.04), (0.82, 0.71, -0.32), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.32, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_C_L", "Paint", (0.05, 0.58, 0.04), (-0.82, 0.71, 0.92), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.92, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_C_R", "Paint", (0.05, 0.58, 0.04), (0.82, 0.71, 0.92), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.92, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Handle_FL", "Paint", (0.05, 0.04, 0.16), (-0.845, 0.94, -0.46), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.46, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_FR", "Paint", (0.05, 0.04, 0.16), (0.845, 0.94, -0.46), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.46, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_RL", "Paint", (0.05, 0.04, 0.16), (-0.845, 0.94, 0.58), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.58, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_RR", "Paint", (0.05, 0.04, 0.16), (0.845, 0.94, 0.58), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.58, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Mirror_L", "Paint", (0.15, 0.12, 0.08), (-0.95, 1.22, -1.42), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.42, 0.04, 0.0, 2), cap="flat", style="mirror")),
    ("Mirror_R", "Paint", (0.15, 0.12, 0.08), (0.95, 1.22, -1.42), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.42, 0.04, 0.0, 2), cap="flat", style="mirror")),
    ("Mirror_Arm_L", "Paint", (0.14, 0.04, 0.04), (-0.86, 1.20, -1.42), TRIM, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(-0.86, 0.07, 0.0, 2), cap="fan", style="mirror_arm")),
    ("Mirror_Arm_R", "Paint", (0.14, 0.04, 0.04), (0.86, 1.20, -1.42), TRIM, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.86, 0.07, 0.0, 2), cap="fan", style="mirror_arm")),
    ("Side_Step_L", "Paint", (0.12, 0.07, 2.70), (-0.86, 0.36, 0.05), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.05, 1.35, 0.0, 2), cap="flat", style="side_step")),
    ("Side_Step_R", "Paint", (0.12, 0.07, 2.70), (0.86, 0.36, 0.05), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.05, 1.35, 0.0, 2), cap="flat", style="side_step")),

    # ---------------- front end: horizontal grille, bull bar, signals ----------------
    ("Bumper_Front", "Paint", (1.86, 0.18, 0.12), (0.0, 0.52, -2.52), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.93, 0.03, 4), cap="fan", style="bumper")),
    ("Grille", "Paint", (0.78, 0.26, 0.06), (0.0, 0.82, -2.52), GRILLE, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.52, 0.03, 0.01, 5), cap="fan", style="grille_h")),
    ("Grille_Slat_1", "Paint", (0.70, 0.033, 0.045), (0.0, 0.7065, -2.555), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.555, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_2", "Paint", (0.70, 0.033, 0.045), (0.0, 0.76325, -2.555), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.555, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_3", "Paint", (0.70, 0.033, 0.045), (0.0, 0.82, -2.555), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.555, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_4", "Paint", (0.70, 0.033, 0.045), (0.0, 0.87675, -2.555), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.555, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_5", "Paint", (0.70, 0.033, 0.045), (0.0, 0.9335, -2.555), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.555, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Headlight_L", "Paint", (0.26, 0.20, 0.06), (-0.59, 0.84, -2.54), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.03, rings=mk_rings(-2.54, 0.03, 0.0, 2), cap="flat", style="headlight")),
    ("Headlight_R", "Paint", (0.26, 0.20, 0.06), (0.59, 0.84, -2.54), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.03, rings=mk_rings(-2.54, 0.03, 0.0, 2), cap="flat", style="headlight")),
    ("Turn_Signal_L", "Paint", (0.10, 0.09, 0.03), (-0.83, 0.51, -2.58), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.58, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Turn_Signal_R", "Paint", (0.10, 0.09, 0.03), (0.83, 0.51, -2.58), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.58, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Bullbar_Bar", "Paint", (1.90, 0.09, 0.08), (0.0, 0.64, -2.56), RUBBER, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.95, 0.0, 2), cap="fan", style="bullbar")),
    ("Bullbar_Upright_L", "Paint", (0.07, 0.40, 0.07), (-0.30, 0.80, -2.56), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.56, 0.035, 0.0, 2), cap="flat", style="bullbar")),
    ("Bullbar_Upright_R", "Paint", (0.07, 0.40, 0.07), (0.30, 0.80, -2.56), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.56, 0.035, 0.0, 2), cap="flat", style="bullbar")),
    ("Bullbar_Top", "Paint", (0.70, 0.08, 0.07), (0.0, 1.01, -2.56), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.56, 0.035, 0.0, 2), cap="flat", style="bullbar")),
    ("License_Plate_Front", "Paint", (0.34, 0.14, 0.04), (0.0, 0.50, -2.58), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.58, 0.02, 0.0, 2), cap="flat", style="plate")),

    # ---------------- rear: tailgate frame, spare wheel, tail lights ----------------
    ("Tailgate_Lower", "Paint", (1.58, 0.12, 0.10), (0.0, 1.04, 2.39), SAGE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.39, 0.05, 0.02, 3), cap="fan", style="tailgate")),
    ("Tailgate_Top", "Paint", (1.58, 0.04, 0.10), (0.0, 1.62, 2.39), SAGE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.39, 0.05, 0.008, 3), cap="fan", style="tailgate")),
    ("Tailgate_L", "Paint", (0.14, 0.54, 0.10), (-0.72, 1.37, 2.39), SAGE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.39, 0.05, 0.02, 3), cap="fan", style="tailgate")),
    ("Tailgate_R", "Paint", (0.14, 0.54, 0.10), (0.72, 1.37, 2.39), SAGE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.39, 0.05, 0.02, 3), cap="fan", style="tailgate")),
    ("Tailgate_Handle", "Paint", (0.26, 0.04, 0.05), (-0.42, 1.05, 2.45), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.45, 0.025, 0.0, 2), cap="flat", style="handle")),
    ("Tail_Light_L", "TailLight", (0.10, 0.50, 0.06), (-0.745, 0.86, 2.44), BRICK, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.44, 0.03, 0.0, 2), cap="flat", style="tail_light")),
    ("Tail_Light_R", "TailLight", (0.10, 0.50, 0.06), (0.745, 0.86, 2.44), BRICK, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.44, 0.03, 0.0, 2), cap="flat", style="tail_light")),
    ("Spare_Tyre", "Paint", (0.64, 0.64, 0.12), (0.36, 0.98, 2.53), RUBBER, 64, "spare",
     dict(seg=16, style="spare_tyre")),
    ("Spare_Rim", "Paint", (0.38, 0.38, 0.04), (0.36, 0.98, 2.58), STEEL, 64, "spare",
     dict(seg=16, style="spare_rim")),
    ("Spare_Mount", "Paint", (0.18, 0.18, 0.08), (0.36, 0.98, 2.42), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.42, 0.04, 0.0, 2), cap="flat", style="axle")),
    ("Rear_Plate", "Paint", (0.34, 0.15, 0.04), (-0.42, 0.94, 2.44), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.44, 0.02, 0.0, 2), cap="flat", style="plate")),
    ("Bumper_Rear", "Paint", (1.86, 0.16, 0.12), (0.0, 0.44, 2.51), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.93, 0.03, 4), cap="fan", style="bumper")),
    ("Tow_Hook_Rear", "Paint", (0.10, 0.10, 0.10), (-0.34, 0.36, 2.54), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.54, 0.05, 0.0, 2), cap="flat", style="tow")),

    # ---------------- roof rack + 2 cargo bags + 2 blue jerry cans ----------------
    ("Rack_Rail_L", "Paint", (0.06, 0.06, 3.20), (-0.72, 1.76, 0.60), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.60, 1.60, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Rail_R", "Paint", (0.06, 0.06, 3.20), (0.72, 1.76, 0.60), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.60, 1.60, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_1", "Paint", (1.48, 0.05, 0.06), (0.0, 1.76, -0.90), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.74, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_2", "Paint", (1.48, 0.05, 0.06), (0.0, 1.76, -0.10), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.74, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_3", "Paint", (1.48, 0.05, 0.06), (0.0, 1.76, 0.70), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.74, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_4", "Paint", (1.48, 0.05, 0.06), (0.0, 1.76, 1.50), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.74, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_FL", "Paint", (0.06, 0.04, 0.06), (-0.72, 1.72, -0.85), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.85, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_FR", "Paint", (0.06, 0.04, 0.06), (0.72, 1.72, -0.85), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.85, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_RL", "Paint", (0.06, 0.04, 0.06), (-0.72, 1.72, 1.60), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.60, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_RR", "Paint", (0.06, 0.04, 0.06), (0.72, 1.72, 1.60), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.60, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Cargo_Bag_L", "Paint", (0.60, 0.11, 0.68), (-0.32, 1.845, 0.05), CARGO, 32, "prism",
     dict(axis="z", prof="oct", c=0.04, rings=mk_rings(0.05, 0.34, 0.0, 2), cap="fan", style="cargo_bag")),
    ("Cargo_Bag_R", "Paint", (0.60, 0.11, 0.68), (0.32, 1.845, 0.05), CARGO, 32, "prism",
     dict(axis="z", prof="oct", c=0.04, rings=mk_rings(0.05, 0.34, 0.0, 2), cap="fan", style="cargo_bag")),
    ("Jerry_Can_L", "Paint", (0.24, 0.11, 0.42), (-0.24, 1.845, 1.42), BLUE, 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(1.42, 0.21, 0.0, 2), cap="fan", style="jerrycan")),
    ("Jerry_Can_R", "Paint", (0.24, 0.11, 0.42), (0.24, 1.845, 1.42), BLUE, 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(1.42, 0.21, 0.0, 2), cap="fan", style="jerrycan")),

    # ---------------- black rectangular arches / axle carriers / mudflaps ----------------
    ("Arch_Top_FL", "Paint", (0.12, 0.08, 0.86), (-0.87, 0.84, -1.70), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.70, 0.43, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_Top_FR", "Paint", (0.12, 0.08, 0.86), (0.87, 0.84, -1.70), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.70, 0.43, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_Top_RL", "Paint", (0.12, 0.08, 0.86), (-0.87, 0.84, 1.70), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.70, 0.43, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_Top_RR", "Paint", (0.12, 0.08, 0.86), (0.87, 0.84, 1.70), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.70, 0.43, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_FL", "Paint", (0.12, 0.48, 0.08), (-0.87, 0.60, -2.09), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.09, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_FR", "Paint", (0.12, 0.48, 0.08), (0.87, 0.60, -2.09), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.09, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_FL", "Paint", (0.12, 0.48, 0.08), (-0.87, 0.60, -1.31), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.31, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_FR", "Paint", (0.12, 0.48, 0.08), (0.87, 0.60, -1.31), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.31, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_RL", "Paint", (0.12, 0.48, 0.08), (-0.87, 0.60, 1.31), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.31, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_RR", "Paint", (0.12, 0.48, 0.08), (0.87, 0.60, 1.31), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.31, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_RL", "Paint", (0.12, 0.48, 0.08), (-0.87, 0.60, 2.09), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.09, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_RR", "Paint", (0.12, 0.48, 0.08), (0.87, 0.60, 2.09), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.09, 0.04, 0.0, 2), cap="flat", style="arch_trim")),
    ("Axle_Mount_FL", "Paint", (0.12, 0.16, 0.16), (-0.74, 0.38, -1.70), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.74, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_FR", "Paint", (0.12, 0.16, 0.16), (0.74, 0.38, -1.70), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.74, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RL", "Paint", (0.12, 0.16, 0.16), (-0.74, 0.38, 1.70), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.74, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RR", "Paint", (0.12, 0.16, 0.16), (0.74, 0.38, 1.70), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.74, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Mudflap_FL", "Paint", (0.24, 0.26, 0.06), (-0.84, 0.26, -1.20), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.20, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_FR", "Paint", (0.24, 0.26, 0.06), (0.84, 0.26, -1.20), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.20, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_RL", "Paint", (0.24, 0.26, 0.06), (-0.84, 0.26, 2.20), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.20, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_RR", "Paint", (0.24, 0.26, 0.06), (0.84, 0.26, 2.20), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.20, 0.03, 0.0, 2), cap="flat", style="mudflap")),

    # ---------------- four spinning steel 5-spoke wheels (mat_suv only) ----------------
    ("Tyre_FL", "wheel_FL", (0.27, 0.76, 0.76), (-0.85, 0.38, -1.70), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.38, r_in=0.21, side=-1, style="tyre")),
    ("Tyre_FR", "wheel_FR", (0.27, 0.76, 0.76), (0.85, 0.38, -1.70), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.38, r_in=0.21, side=1, style="tyre")),
    ("Tyre_RL", "wheel_RL", (0.27, 0.76, 0.76), (-0.85, 0.38, 1.70), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.38, r_in=0.21, side=-1, style="tyre")),
    ("Tyre_RR", "wheel_RR", (0.27, 0.76, 0.76), (0.85, 0.38, 1.70), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.38, r_in=0.21, side=1, style="tyre")),
    ("Rim_FL", "wheel_FL", (0.08, 0.40, 0.40), (-0.975, 0.38, -1.70), STEEL_DK, 128, "rim",
     dict(n=16, r=0.20, side=-1, style="rim")),
    ("Rim_FR", "wheel_FR", (0.08, 0.40, 0.40), (0.975, 0.38, -1.70), STEEL_DK, 128, "rim",
     dict(n=16, r=0.20, side=1, style="rim")),
    ("Rim_RL", "wheel_RL", (0.08, 0.40, 0.40), (-0.975, 0.38, 1.70), STEEL_DK, 128, "rim",
     dict(n=16, r=0.20, side=-1, style="rim")),
    ("Rim_RR", "wheel_RR", (0.08, 0.40, 0.40), (0.975, 0.38, 1.70), STEEL_DK, 128, "rim",
     dict(n=16, r=0.20, side=1, style="rim")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = [p[0] for p in PARTS if p[7].get("detail", False)]
WHEEL_PARTS = [p[0] for p in PARTS if p[1] in WHEEL_MESHES]
HULL_PARTS = [p[0] for p in PARTS if p[1] not in WHEEL_MESHES and p[1] != "Glass" and not p[7].get("detail", False)]
GLASS_PARTS = [p[0] for p in PARTS if p[1] == "Glass"]
MESH_GROUPS = {m: [p[0] for p in PARTS if p[1] == m] for m in MESH_ORDER}
GROUPS = MESH_ORDER
NODE_NAME = dict(MESH_NODE)
WHEEL_NODES = list(WHEEL_MESHES)
NODES = ["Suv_Root", "Suv_Paint", "Suv_ink", "Suv_Glass", "Suv_TailLight"] + WHEEL_NODES


def mesh_of(part):
    return PART_BY_NAME[part][1] if isinstance(part, str) else part[1]


def role_of(part):
    p = PART_BY_NAME[part] if isinstance(part, str) else part
    if p[1] in WHEEL_MESHES:
        return "wheel"
    if p[1] == "Glass":
        return "glass"
    if p[7].get("detail", False):
        return "detail"
    return "hull"


TILE_PX = {}
for _p in PARTS:
    _n = _p[0]
    if _n.startswith("Tyre_"):
        TILE_PX[_n] = 176
    elif _n == "Lower_Body":
        TILE_PX[_n] = 160
    elif _n in ("Hood", "Roof", "Tailgate_Lower", "Tailgate_Top", "Tailgate_L", "Tailgate_R",
                "Spare_Tyre", "Spare_Rim", "Rim_FL", "Rim_FR", "Rim_RL", "Rim_RR",
                "Front_Fascia", "Bumper_Front", "Bumper_Rear"):
        TILE_PX[_n] = 128
    elif _n in ("Windshield", "Glass_Front_L", "Glass_Front_R", "Glass_RearDoor_L",
                "Glass_RearDoor_R", "Glass_Quarter_L", "Glass_Quarter_R", "Glass_Rear",
                "Grille", "Headlight_L", "Headlight_R", "Cargo_Bag_L", "Cargo_Bag_R",
                "Jerry_Can_L", "Jerry_Can_R"):
        TILE_PX[_n] = 96
    else:
        TILE_PX[_n] = 64

# Shelf-pack square tiles into the 1024 atlas, 2 px margin, 4 px gutter.
TILES = {}
_x = 2
_y = 2
_rowh = 0
for _p in sorted(PARTS, key=lambda q: (-TILE_PX[q[0]], q[0])):
    _s = TILE_PX[_p[0]]
    if _x + _s > ATLAS - 2:
        _x = 2
        _y += _rowh + 4
        _rowh = 0
    TILES[_p[0]] = (_x, _y, _s)
    _x += _s + 4
    _rowh = max(_rowh, _s)
ATLAS_USED_H = _y + _rowh
if ATLAS_USED_H > ATLAS:
    raise RuntimeError("atlas overflow: used height %d > %d" % (ATLAS_USED_H, ATLAS))


def aabb(p):
    name, size, pos = p[0], p[2], p[3]
    return (pos[0] - size[0] * 0.5, pos[0] + size[0] * 0.5,
            pos[1] - size[1] * 0.5, pos[1] + size[1] * 0.5,
            pos[2] - size[2] * 0.5, pos[2] + size[2] * 0.5)


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    hull = sum(p[5] for p in PARTS if role_of(p) == "hull")
    detail = sum(p[5] for p in PARTS if role_of(p) == "detail")
    wheel = sum(p[5] for p in PARTS if role_of(p) == "wheel")
    glass = sum(p[5] for p in PARTS if role_of(p) == "glass")
    print("parts", len(PARTS), "paint tris", tot, "ink tris", hull,
          "detail", len(DETAIL_PARTS), "hull parts", len(HULL_PARTS),
          "glass", len(GLASS_PARTS), "wheels", len(WHEEL_PARTS),
          "tris detail/glass/wheel", detail, glass, wheel)
    print("tiles", len(TILES), "used height", ATLAS_USED_H)
    for m in MESH_ORDER:
        print(m, len(MESH_GROUPS[m]), sum(p[5] for p in PARTS if p[1] == m))
