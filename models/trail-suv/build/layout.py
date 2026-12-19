"""Shared layout for the trail-suv rebuild (spec models/specs/trail-suv.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Ref sheet (Drive Refs, file id 1A143P7qB1kEyLNIOpAYZEXrS5ZJmgtga):
  roger-trail-suv-ref-sheet.jpg   five views: front, side-L, rear, side-R,
                            front 3/4. Faded olive-green Defender-like station
                            wagon with a cream hardtop roof, black basket roof
                            rack (2 red jerry cans + dark roll bag), left-side
                            snorkel, 6-slat grille with round headlights in dark
                            bezels, weathered steel bumpers, squared dark arch
                            flares, khaki steel wheels, centred rear spare with
                            a khaki steel rim, rear door window plus 2 narrow
                            rear corner windows, small round tail lights, blank
                            plates, rust/primer chips, no lettering.

Vehicle game-hook waiver (STYLE_BLENDER.md, 2026-12-19):
  4 materials: ink, mat_trail-suv, mat_trail-suv_glass, mat_trail-suv_taillight
  8 draws: TrailSuv_ink, TrailSuv_Paint, TrailSuv_Glass, TrailSuv_TailLight and
           4 wheel meshes wheel_FL/FR/RL/RR.
Glass panes are real separate mesh rows and never enter the ink hull. The
tailgate is a frame around the rear window opening. Wheel tyres carry a
painted dark ink ring in the tyre tile.
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "vehicle"

ORIGINS = {
    "wheel_FL": (-0.82, 0.40, -1.70),
    "wheel_FR": (0.82, 0.40, -1.70),
    "wheel_RL": (-0.82, 0.40, 1.30),
    "wheel_RR": (0.82, 0.40, 1.30),
}

# Muted warm palette for the olive trail-suv ref sheet (sits beside the
# sage suv, pickup and sedan: same rubber/trim/glass/plate family).
OLIVE = "77855F"
OLIVE_LT = "8D9A74"
OLIVE_DK = "586546"
CREAM = "C4BDA6"
STEEL = "7C7A70"
STEEL_LT = "9A978A"
STEEL_DK = "5C5A52"
RIMK = "8E8A76"
TRIM = "6A6258"
TRIM_LT = "857C6E"
TRIM_DK = "504A42"
RUBBER = "5E5A52"
RUBBER_LT = "7A756C"
RUBBER_DK = "4A4640"
GLASS = "7C8A88"
BRICK = "8E4638"
OCHRE = "B58A46"
GRILLE = "6B655C"
PLATE = "C8BCA2"
REDCAN = "A2543F"
CARGO = "6E6557"

WHEEL_MESHES = ["wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"]
MESH_ORDER = ["Paint", "Glass", "TailLight"] + WHEEL_MESHES
MATERIAL_OF_MESH = {
    "Paint": "mat_trail-suv",
    "Glass": "mat_trail-suv_glass",
    "TailLight": "mat_trail-suv_taillight",
    "wheel_FL": "mat_trail-suv",
    "wheel_FR": "mat_trail-suv",
    "wheel_RL": "mat_trail-suv",
    "wheel_RR": "mat_trail-suv",
}
MESH_NODE = {
    "Paint": "TrailSuv_Paint",
    "Glass": "TrailSuv_Glass",
    "TailLight": "TrailSuv_TailLight",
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
    ("Lower_Body", "Paint", (1.72, 0.60, 4.82), (0.0, 0.72, 0.0), OLIVE, 144, "prism",
     dict(axis="z", prof="rrect12", c=0.06, rings=mk_rings(0.0, 2.41, 0.06, 6), cap="fan", style="body")),
    ("Hood", "Paint", (1.54, 0.10, 0.94), (0.0, 1.15, -1.89), OLIVE, 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-1.89, 0.47, 0.02, 4), cap="flat", style="hood")),
    ("Front_Fascia", "Paint", (1.68, 0.52, 0.12), (0.0, 0.84, -2.40), OLIVE, 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-2.40, 0.06, 0.02, 5), cap="flat", style="fascia")),
    ("Front_Wing_L", "Paint", (0.12, 0.10, 0.80), (-0.80, 1.07, -1.96), OLIVE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.96, 0.40, 0.0, 2), cap="flat", style="wing")),
    ("Front_Wing_R", "Paint", (0.12, 0.10, 0.80), (0.80, 1.07, -1.96), OLIVE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.96, 0.40, 0.0, 2), cap="flat", style="wing")),
    ("Cowl", "Paint", (1.56, 0.10, 0.20), (0.0, 1.15, -1.64), TRIM, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.64, 0.10, 0.02, 3), cap="fan", style="cowl")),
    ("Roof", "Paint", (1.80, 0.12, 3.58), (0.0, 1.84, 0.46), CREAM, 72, "prism",
     dict(axis="z", prof="rrect12", c=0.04, rings=[(-1.33, 0.02), (0.46, 0.0), (2.25, 0.02)], cap="fan", style="roof")),
    ("Roof_Rear", "Paint", (1.80, 0.08, 0.16), (0.0, 1.82, 2.33), CREAM, 48, "prism",
     dict(axis="z", prof="rrect12", c=0.02, rings=mk_rings(2.33, 0.08, 0.01, 2), cap="fan", style="roof")),

    # ---------------- glass: 8 real panes, never in HULL_PARTS ----------------
    ("Windshield", "Glass", (1.44, 0.66, 0.21), (0.0, 1.45, -1.395), GLASS, 12, "rake",
     dict(y0=1.12, y1=1.78, zf_bottom=-1.50, zf_top=-1.34, thick=0.05, style="glass")),
    ("Glass_Front_L", "Glass", (0.04, 0.64, 0.93), (-0.875, 1.44, -0.915), GLASS, 24, "pane",
     dict(y0=1.12, y1=1.76, zf_bottom=-1.38, zf_top=-1.22, zrear=-0.45, style="glass_side")),
    ("Glass_Front_R", "Glass", (0.04, 0.64, 0.93), (0.875, 1.44, -0.915), GLASS, 24, "pane",
     dict(y0=1.12, y1=1.76, zf_bottom=-1.38, zf_top=-1.22, zrear=-0.45, style="glass_side")),
    ("Glass_Mid_L", "Glass", (0.04, 0.64, 2.36), (-0.875, 1.44, 0.83), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.83, 1.18, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_Mid_R", "Glass", (0.04, 0.64, 2.36), (0.875, 1.44, 0.83), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.83, 1.18, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_Corner_L", "Glass", (0.17, 0.62, 0.04), (-0.70, 1.41, 2.39), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.39, 0.02, 0.0, 3), cap="fan", style="glass_rear")),
    ("Glass_Corner_R", "Glass", (0.17, 0.62, 0.04), (0.70, 1.41, 2.39), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.39, 0.02, 0.0, 3), cap="fan", style="glass_rear")),
    ("Glass_Rear", "Glass", (0.92, 0.66, 0.04), (0.0, 1.43, 2.39), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.39, 0.02, 0.0, 3), cap="fan", style="glass_rear")),

    # ---------------- pillars / window frames / belt / quarter panels ----------------
    ("Pillar_A_L", "Paint", (0.195, 0.68, 0.28), (-0.8175, 1.44, -1.36), RUBBER, 12, "rake",
     dict(y0=1.10, y1=1.78, zf_bottom=-1.50, zf_top=-1.34, thick=0.12, style="pillar")),
    ("Pillar_A_R", "Paint", (0.195, 0.68, 0.28), (0.8175, 1.44, -1.36), RUBBER, 12, "rake",
     dict(y0=1.10, y1=1.78, zf_bottom=-1.50, zf_top=-1.34, thick=0.12, style="pillar")),
    ("Pillar_B_L", "Paint", (0.07, 0.68, 0.10), (-0.88, 1.44, -0.40), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.40, 0.05, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_B_R", "Paint", (0.07, 0.68, 0.10), (0.88, 1.44, -0.40), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.40, 0.05, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_D_L", "Paint", (0.07, 0.70, 0.04), (-0.88, 1.45, 2.03), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.03, 0.02, 0.0, 2), cap="flat", style="pillar")),
    ("Pillar_D_R", "Paint", (0.07, 0.70, 0.04), (0.88, 1.45, 2.03), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.03, 0.02, 0.0, 2), cap="flat", style="pillar")),
    ("Quarter_Panel_L", "Paint", (0.07, 0.82, 0.25), (-0.88, 1.39, 2.175), OLIVE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.175, 0.125, 0.0, 2), cap="flat", style="panel")),
    ("Quarter_Panel_R", "Paint", (0.07, 0.82, 0.25), (0.88, 1.39, 2.175), OLIVE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.175, 0.125, 0.0, 2), cap="flat", style="panel")),
    ("Window_Header_L", "Paint", (0.07, 0.06, 3.74), (-0.88, 1.77, 0.54), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.54, 1.87, 0.0, 2), cap="flat", style="pillar")),
    ("Window_Header_R", "Paint", (0.07, 0.06, 3.74), (0.88, 1.77, 0.54), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.54, 1.87, 0.0, 2), cap="flat", style="pillar")),
    ("Belt_Trim_L", "Paint", (0.07, 0.08, 3.68), (-0.88, 1.06, 0.46), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.46, 1.84, 0.0, 2), cap="flat", style="belt_trim")),
    ("Belt_Trim_R", "Paint", (0.07, 0.08, 3.68), (0.88, 1.06, 0.46), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.46, 1.84, 0.0, 2), cap="flat", style="belt_trim")),

    # ---------------- doors / handles / mirrors ----------------
    ("Door_Seam_A_L", "Paint", (0.05, 0.56, 0.04), (-0.875, 0.72, -0.84), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.84, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_A_R", "Paint", (0.05, 0.56, 0.04), (0.875, 0.72, -0.84), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.84, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_B_L", "Paint", (0.05, 0.56, 0.04), (-0.875, 0.72, -0.40), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.40, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_B_R", "Paint", (0.05, 0.56, 0.04), (0.875, 0.72, -0.40), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.40, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_C_L", "Paint", (0.05, 0.56, 0.04), (-0.875, 0.72, 1.22), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.22, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Seam_C_R", "Paint", (0.05, 0.56, 0.04), (0.875, 0.72, 1.22), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.22, 0.02, 0.0, 2), cap="flat", style="door_seam")),
    ("Door_Handle_FL", "Paint", (0.05, 0.04, 0.16), (-0.885, 0.96, -0.56), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.56, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_FR", "Paint", (0.05, 0.04, 0.16), (0.885, 0.96, -0.56), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.56, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_RL", "Paint", (0.05, 0.04, 0.16), (-0.885, 0.96, 0.66), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.66, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_RR", "Paint", (0.05, 0.04, 0.16), (0.885, 0.96, 0.66), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.66, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Mirror_L", "Paint", (0.10, 0.12, 0.08), (-0.975, 1.30, -1.38), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.38, 0.04, 0.0, 2), cap="flat", style="mirror")),
    ("Mirror_R", "Paint", (0.10, 0.12, 0.08), (0.975, 1.30, -1.38), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.38, 0.04, 0.0, 2), cap="flat", style="mirror")),
    ("Mirror_Arm_L", "Paint", (0.14, 0.04, 0.04), (-0.86, 1.28, -1.38), TRIM, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(-0.86, 0.07, 0.0, 2), cap="fan", style="mirror_arm")),
    ("Mirror_Arm_R", "Paint", (0.14, 0.04, 0.04), (0.86, 1.28, -1.38), TRIM, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.86, 0.07, 0.0, 2), cap="fan", style="mirror_arm")),
    ("Fuel_Cap", "Paint", (0.04, 0.14, 0.14), (-0.875, 0.94, 1.48), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.48, 0.07, 0.0, 2), cap="flat", style="fuel_cap")),

    # ---------------- left A-pillar snorkel ----------------
    ("Snorkel_Pipe", "Paint", (0.09, 0.92, 0.10), (-0.935, 1.44, -1.48), RUBBER, 12, "prism",
     dict(axis="y", prof="rect", c=0.0, rings=mk_rings(1.44, 0.46, 0.0, 2), cap="flat", style="snorkel")),
    ("Snorkel_Head", "Paint", (0.12, 0.12, 0.24), (-0.935, 1.96, -1.50), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.50, 0.12, 0.0, 2), cap="flat", style="snorkel_head")),
    ("Snorkel_Base", "Paint", (0.20, 0.10, 0.12), (-0.86, 1.07, -1.54), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.54, 0.06, 0.0, 2), cap="flat", style="snorkel")),

    # ---------------- front end: bumper, 6-slat grille, round headlights ----------------
    ("Bumper_Front", "Paint", (1.88, 0.20, 0.16), (0.0, 0.56, -2.51), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.94, 0.03, 4), cap="fan", style="bumper")),
    ("Grille", "Paint", (0.76, 0.30, 0.06), (0.0, 0.86, -2.44), GRILLE, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.44, 0.03, 0.01, 5), cap="fan", style="grille_h")),
    ("Grille_Slat_1", "Paint", (0.66, 0.033, 0.045), (0.0, 0.740, -2.475), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.475, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_2", "Paint", (0.66, 0.033, 0.045), (0.0, 0.788, -2.475), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.475, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_3", "Paint", (0.66, 0.033, 0.045), (0.0, 0.836, -2.475), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.475, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_4", "Paint", (0.66, 0.033, 0.045), (0.0, 0.884, -2.475), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.475, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_5", "Paint", (0.66, 0.033, 0.045), (0.0, 0.932, -2.475), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.475, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Grille_Slat_6", "Paint", (0.66, 0.033, 0.045), (0.0, 0.980, -2.475), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.475, 0.0225, 0.0, 2), cap="flat", style="grille_slat")),
    ("Headlight_L", "Paint", (0.34, 0.34, 0.06), (-0.63, 0.87, -2.455), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.04, rings=mk_rings(-2.455, 0.03, 0.0, 2), cap="flat", style="headlight")),
    ("Headlight_R", "Paint", (0.34, 0.34, 0.06), (0.63, 0.87, -2.455), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.04, rings=mk_rings(-2.455, 0.03, 0.0, 2), cap="flat", style="headlight")),
    ("Turn_Signal_L", "Paint", (0.10, 0.09, 0.03), (-0.80, 0.56, -2.585), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.585, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Turn_Signal_R", "Paint", (0.10, 0.09, 0.03), (0.80, 0.56, -2.585), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.585, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("License_Plate_Front", "Paint", (0.34, 0.14, 0.04), (0.10, 0.52, -2.58), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.58, 0.02, 0.0, 2), cap="flat", style="plate")),

    # ---------------- rear: tailgate frame, corner posts, spare, tail lights ----------------
    ("Tailgate_Lower", "Paint", (1.72, 0.10, 0.10), (0.0, 1.05, 2.36), OLIVE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.36, 0.05, 0.02, 3), cap="fan", style="tailgate")),
    ("Tailgate_Top", "Paint", (1.72, 0.06, 0.10), (0.0, 1.79, 2.36), OLIVE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.36, 0.05, 0.008, 3), cap="fan", style="tailgate")),
    ("Tailgate_L", "Paint", (0.10, 0.66, 0.10), (-0.51, 1.43, 2.36), OLIVE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.36, 0.05, 0.02, 3), cap="fan", style="tailgate")),
    ("Tailgate_R", "Paint", (0.10, 0.66, 0.10), (0.51, 1.43, 2.36), OLIVE, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.36, 0.05, 0.02, 3), cap="fan", style="tailgate")),
    ("Corner_Post_L", "Paint", (0.05, 0.70, 0.10), (-0.585, 1.45, 2.36), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.36, 0.05, 0.0, 2), cap="flat", style="pillar")),
    ("Corner_Post_R", "Paint", (0.05, 0.70, 0.10), (0.585, 1.45, 2.36), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.36, 0.05, 0.0, 2), cap="flat", style="pillar")),
    ("Corner_Outer_L", "Paint", (0.11, 0.72, 0.10), (-0.845, 1.46, 2.36), OLIVE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.36, 0.05, 0.0, 2), cap="flat", style="panel")),
    ("Corner_Outer_R", "Paint", (0.11, 0.72, 0.10), (0.845, 1.46, 2.36), OLIVE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.36, 0.05, 0.0, 2), cap="flat", style="panel")),
    ("Corner_Header_L", "Paint", (0.20, 0.06, 0.10), (-0.70, 1.75, 2.36), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.36, 0.05, 0.0, 2), cap="flat", style="pillar")),
    ("Corner_Header_R", "Paint", (0.20, 0.06, 0.10), (0.70, 1.75, 2.36), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.36, 0.05, 0.0, 2), cap="flat", style="pillar")),
    ("Tailgate_Handle", "Paint", (0.24, 0.04, 0.05), (-0.56, 1.05, 2.43), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.43, 0.025, 0.0, 2), cap="flat", style="handle")),
    ("Tail_Light_L", "TailLight", (0.10, 0.36, 0.06), (-0.82, 0.86, 2.43), BRICK, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.43, 0.03, 0.0, 2), cap="flat", style="tail_light")),
    ("Tail_Light_R", "TailLight", (0.10, 0.36, 0.06), (0.82, 0.86, 2.43), BRICK, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.43, 0.03, 0.0, 2), cap="flat", style="tail_light")),
    ("Rear_Signal_L", "Paint", (0.10, 0.08, 0.03), (-0.70, 0.50, 2.545), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.545, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Rear_Signal_R", "Paint", (0.10, 0.08, 0.03), (0.70, 0.50, 2.545), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.545, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Spare_Tyre", "Paint", (0.72, 0.72, 0.11), (0.08, 0.98, 2.505), RUBBER, 64, "spare",
     dict(seg=16, style="spare_tyre")),
    ("Spare_Rim", "Paint", (0.40, 0.40, 0.04), (0.08, 0.98, 2.58), RIMK, 64, "spare",
     dict(seg=16, style="spare_rim")),
    ("Spare_Mount", "Paint", (0.18, 0.16, 0.10), (0.08, 0.94, 2.41), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.41, 0.05, 0.0, 2), cap="flat", style="axle")),
    ("Rear_Plate", "Paint", (0.34, 0.15, 0.04), (0.0, 0.50, 2.545), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.545, 0.02, 0.0, 2), cap="flat", style="plate")),
    ("Bumper_Rear", "Paint", (1.88, 0.18, 0.14), (0.0, 0.47, 2.46), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.94, 0.03, 4), cap="fan", style="bumper")),
    ("Tow_Hook_Rear", "Paint", (0.10, 0.10, 0.10), (-0.44, 0.38, 2.55), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.55, 0.05, 0.0, 2), cap="flat", style="tow")),

    # ---------------- roof rack basket + 2 red jerry cans + dark roll bag ----------------
    ("Rack_Rail_L", "Paint", (0.06, 0.08, 2.10), (-0.78, 1.98, 1.15), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.15, 1.05, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Rail_R", "Paint", (0.06, 0.08, 2.10), (0.78, 1.98, 1.15), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.15, 1.05, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_1", "Paint", (1.56, 0.05, 0.06), (0.0, 1.955, 0.16), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.78, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_2", "Paint", (1.56, 0.05, 0.06), (0.0, 1.955, 0.82), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.78, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_3", "Paint", (1.56, 0.05, 0.06), (0.0, 1.955, 1.48), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.78, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_4", "Paint", (1.56, 0.05, 0.06), (0.0, 1.955, 2.14), RUBBER, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.78, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_FL", "Paint", (0.06, 0.07, 0.08), (-0.70, 1.935, 0.16), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.16, 0.04, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_FR", "Paint", (0.06, 0.07, 0.08), (0.70, 1.935, 0.16), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.16, 0.04, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_RL", "Paint", (0.06, 0.07, 0.08), (-0.70, 1.935, 2.14), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.14, 0.04, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_RR", "Paint", (0.06, 0.07, 0.08), (0.70, 1.935, 2.14), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.14, 0.04, 0.0, 2), cap="flat", style="rack")),
    ("Cargo_Roll", "Paint", (0.52, 0.28, 1.10), (0.0, 2.13, 1.55), CARGO, 32, "prism",
     dict(axis="z", prof="oct", c=0.08, rings=mk_rings(1.55, 0.55, 0.0, 2), cap="fan", style="cargo_roll")),
    ("Jerry_Can_1", "Paint", (0.22, 0.34, 0.36), (0.30, 2.15, 0.30), REDCAN, 32, "prism",
     dict(axis="y", prof="oct", c=0.03, rings=mk_rings(2.15, 0.17, 0.0, 2), cap="fan", style="jerrycan")),
    ("Jerry_Can_2", "Paint", (0.22, 0.34, 0.36), (0.54, 2.15, 0.30), REDCAN, 32, "prism",
     dict(axis="y", prof="oct", c=0.03, rings=mk_rings(2.15, 0.17, 0.0, 2), cap="fan", style="jerrycan")),

    # ---------------- squared dark arches / axle carriers / mudflaps ----------------
    ("Arch_Top_FL", "Paint", (0.14, 0.10, 0.96), (-0.905, 0.90, -1.70), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.70, 0.48, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_Top_FR", "Paint", (0.14, 0.10, 0.96), (0.905, 0.90, -1.70), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.70, 0.48, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_Top_RL", "Paint", (0.14, 0.10, 0.96), (-0.905, 0.90, 1.30), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.30, 0.48, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_Top_RR", "Paint", (0.14, 0.10, 0.96), (0.905, 0.90, 1.30), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.30, 0.48, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_FL", "Paint", (0.14, 0.48, 0.10), (-0.905, 0.62, -2.19), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.19, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_FR", "Paint", (0.14, 0.48, 0.10), (0.905, 0.62, -2.19), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.19, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_FL", "Paint", (0.14, 0.48, 0.10), (-0.905, 0.62, -1.21), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.21, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_FR", "Paint", (0.14, 0.48, 0.10), (0.905, 0.62, -1.21), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.21, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_RL", "Paint", (0.14, 0.48, 0.10), (-0.905, 0.62, 0.81), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.81, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegF_RR", "Paint", (0.14, 0.48, 0.10), (0.905, 0.62, 0.81), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.81, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_RL", "Paint", (0.14, 0.48, 0.10), (-0.905, 0.62, 1.79), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.79, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Arch_LegR_RR", "Paint", (0.14, 0.48, 0.10), (0.905, 0.62, 1.79), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.79, 0.05, 0.0, 2), cap="flat", style="arch_trim")),
    ("Axle_Mount_FL", "Paint", (0.12, 0.16, 0.16), (-0.72, 0.40, -1.70), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.72, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_FR", "Paint", (0.12, 0.16, 0.16), (0.72, 0.40, -1.70), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.72, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RL", "Paint", (0.12, 0.16, 0.16), (-0.72, 0.40, 1.30), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.72, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RR", "Paint", (0.12, 0.16, 0.16), (0.72, 0.40, 1.30), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.72, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Mudflap_FL", "Paint", (0.26, 0.28, 0.06), (-0.82, 0.30, -1.21), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.21, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_FR", "Paint", (0.26, 0.28, 0.06), (0.82, 0.30, -1.21), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.21, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_RL", "Paint", (0.26, 0.28, 0.06), (-0.82, 0.30, 1.79), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.79, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_RR", "Paint", (0.26, 0.28, 0.06), (0.82, 0.30, 1.79), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.79, 0.03, 0.0, 2), cap="flat", style="mudflap")),

    # ---------------- four spinning khaki steel wheels (mat_trail-suv only) ----------------
    ("Tyre_FL", "wheel_FL", (0.28, 0.80, 0.80), (-0.82, 0.40, -1.70), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=-1, style="tyre")),
    ("Tyre_FR", "wheel_FR", (0.28, 0.80, 0.80), (0.82, 0.40, -1.70), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=1, style="tyre")),
    ("Tyre_RL", "wheel_RL", (0.28, 0.80, 0.80), (-0.82, 0.40, 1.30), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=-1, style="tyre")),
    ("Tyre_RR", "wheel_RR", (0.28, 0.80, 0.80), (0.82, 0.40, 1.30), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=1, style="tyre")),
    ("Rim_FL", "wheel_FL", (0.08, 0.42, 0.42), (-0.945, 0.40, -1.70), RIMK, 128, "rim",
     dict(n=16, r=0.21, side=-1, style="rim")),
    ("Rim_FR", "wheel_FR", (0.08, 0.42, 0.42), (0.945, 0.40, -1.70), RIMK, 128, "rim",
     dict(n=16, r=0.21, side=1, style="rim")),
    ("Rim_RL", "wheel_RL", (0.08, 0.42, 0.42), (-0.945, 0.40, 1.30), RIMK, 128, "rim",
     dict(n=16, r=0.21, side=-1, style="rim")),
    ("Rim_RR", "wheel_RR", (0.08, 0.42, 0.42), (0.945, 0.40, 1.30), RIMK, 128, "rim",
     dict(n=16, r=0.21, side=1, style="rim")),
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
NODES = ["TrailSuv_Root", "TrailSuv_Paint", "TrailSuv_ink", "TrailSuv_Glass", "TrailSuv_TailLight"] + WHEEL_NODES

BIG128 = ("Hood", "Roof", "Tailgate_Lower", "Tailgate_Top", "Tailgate_L", "Tailgate_R",
          "Spare_Tyre", "Spare_Rim", "Rim_FL", "Rim_FR", "Rim_RL", "Rim_RR",
          "Front_Fascia", "Bumper_Front", "Bumper_Rear")
MID96 = ("Windshield", "Glass_Front_L", "Glass_Front_R", "Glass_Mid_L", "Glass_Mid_R",
         "Glass_Corner_L", "Glass_Corner_R", "Glass_Rear", "Headlight_L", "Headlight_R",
         "Jerry_Can_1", "Jerry_Can_2", "Front_Wing_L", "Front_Wing_R", "Quarter_Panel_L",
         "Quarter_Panel_R", "Cargo_Roll", "Corner_Outer_L", "Corner_Outer_R", "Snorkel_Pipe",
         "Tail_Light_L", "Tail_Light_R", "Window_Header_L", "Window_Header_R")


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
    elif _n in BIG128:
        TILE_PX[_n] = 128
    elif _n in MID96:
        TILE_PX[_n] = 96
    else:
        TILE_PX[_n] = 56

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
