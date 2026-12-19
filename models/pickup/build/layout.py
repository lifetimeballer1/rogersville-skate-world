"""Shared layout for the pickup rebuild (spec models/specs/pickup.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Ref sheets (Drive Refs):
  roger-vehicles-ref-sheet.webp       section 03 Pickup Truck (faded cream,
                                      single cab, long bed, wood rails, worn steel)
  roger-pickup-trucks-ref-sheet.webp  pickup truck variants (muted weathered
                                      palette, faded paint / rust / dusty rubber)

One painted mesh `Pickup_Paint` + one ink hull `Pickup_ink`: 2 materials, 2 draws.
Wheels, glass and trim are fused into those two materials. Four empty nodes
keep the game wheel names at the hub centres.
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "vehicle"

ORIGINS = {
    "wheel_FL": (-0.83, 0.40, -1.78),
    "wheel_FR": (0.83, 0.40, -1.78),
    "wheel_RL": (-0.83, 0.40, 1.82),
    "wheel_RR": (0.83, 0.40, 1.82),
}

# Muted warm palette from the two sheets (lifted off pure black for the luma floor).
CREAM = "CFC0A0"
WOOD = "8B6E4E"
STEEL = "7E8280"
TRIM = "4E4640"
RUBBER = "3F3C38"
GLASS = "6E7C84"
OCHRE = "B58A46"
BRICK = "8E4638"
GRILLE = "4E4942"
PLATE = "C8BCA2"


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
    if k == 7:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.5, 0.0), (c, 0.0),
                (c + half * 0.5, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, group, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# kind: prism, arch, tyre, rim; params["detail"]=True skips the ink hull.
PARTS = [
    # ---------------- body shell / bed ----------------
    ("Lower_Body", "Paint", (1.50, 0.50, 5.40), (0.0, 0.72, 0.0), CREAM, 144, "prism",
     dict(axis="z", prof="rrect12", c=0.06, rings=mk_rings(0.0, 2.70, 0.06, 6), cap="fan", style="body")),
    ("Bed_Floor", "Paint", (1.44, 0.10, 2.84), (0.0, 0.94, 1.28), WOOD, 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(1.28, 1.42, 0.03, 4), cap="flat", style="bed_floor")),
    ("Bed_Side_L", "Paint", (0.08, 0.46, 2.84), (-0.68, 1.17, 1.28), CREAM, 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.42, 0.02, 7), cap="fan", style="bed_side")),
    ("Bed_Side_R", "Paint", (0.08, 0.46, 2.84), (0.68, 1.17, 1.28), CREAM, 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.42, 0.02, 7), cap="fan", style="bed_side")),
    ("Bed_Rail_L", "Paint", (0.12, 0.10, 2.84), (-0.68, 1.45, 1.28), WOOD, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(1.28, 1.42, 0.02, 3), cap="fan", style="bed_rail")),
    ("Bed_Rail_R", "Paint", (0.12, 0.10, 2.84), (0.68, 1.45, 1.28), WOOD, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(1.28, 1.42, 0.02, 3), cap="fan", style="bed_rail")),
    ("Bed_Plank_1", "Paint", (0.42, 0.04, 2.60), (-0.45, 0.995, 1.28), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.30, 0.0, 2), cap="flat", style="bed_plank")),
    ("Bed_Plank_2", "Paint", (0.42, 0.04, 2.60), (0.0, 0.995, 1.28), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.30, 0.0, 2), cap="flat", style="bed_plank")),
    ("Bed_Plank_3", "Paint", (0.42, 0.04, 2.60), (0.45, 0.995, 1.28), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 1.30, 0.0, 2), cap="flat", style="bed_plank")),
    ("Bed_Post_F_L", "Paint", (0.14, 0.14, 0.10), (-0.68, 1.50, -0.05), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.05, 0.05, 0.01, 2), cap="flat", style="bed_post")),
    ("Bed_Post_F_R", "Paint", (0.14, 0.14, 0.10), (0.68, 1.50, -0.05), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.05, 0.05, 0.01, 2), cap="flat", style="bed_post")),
    ("Bed_Post_M_L", "Paint", (0.14, 0.14, 0.10), (-0.68, 1.50, 1.28), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 0.05, 0.01, 2), cap="flat", style="bed_post")),
    ("Bed_Post_M_R", "Paint", (0.14, 0.14, 0.10), (0.68, 1.50, 1.28), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.28, 0.05, 0.01, 2), cap="flat", style="bed_post")),
    ("Bed_Post_B_L", "Paint", (0.14, 0.14, 0.10), (-0.68, 1.50, 2.61), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.61, 0.05, 0.01, 2), cap="flat", style="bed_post")),
    ("Bed_Post_B_R", "Paint", (0.14, 0.14, 0.10), (0.68, 1.50, 2.61), WOOD, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.61, 0.05, 0.01, 2), cap="flat", style="bed_post")),
    ("Tailgate", "Paint", (1.36, 0.44, 0.08), (0.0, 1.17, 2.70), CREAM, 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.70, 0.04, 0.01, 7), cap="fan", style="tailgate")),
    ("Tailgate_Latch", "Paint", (0.24, 0.10, 0.06), (0.0, 1.34, 2.75), STEEL, 24, "prism",
     dict(axis="x", prof="hex", c=0.0, rings=mk_rings(0.0, 0.12, 0.0, 2), cap="fan", style="latch")),
    ("Tailgate_Band", "Paint", (1.30, 0.08, 0.04), (0.0, 1.10, 2.75), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.75, 0.02, 0.0, 2), cap="flat", style="steel_band")),
    ("Rear_Valance", "Paint", (1.44, 0.26, 0.12), (0.0, 0.64, 2.77), TRIM, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.77, 0.06, 0.02, 5), cap="fan", style="valance")),
    ("Bumper_Rear", "Paint", (1.94, 0.18, 0.12), (0.0, 0.50, 2.89), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.97, 0.03, 4), cap="fan", style="bumper")),
    ("Tail_Light_L", "Paint", (0.20, 0.26, 0.06), (-0.62, 1.14, 2.73), BRICK, 32, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.73, 0.03, 0.0, 2), cap="fan", style="tail_light")),
    ("Tail_Light_R", "Paint", (0.20, 0.26, 0.06), (0.62, 1.14, 2.73), BRICK, 32, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(2.73, 0.03, 0.0, 2), cap="fan", style="tail_light")),
    ("License_Plate", "Paint", (0.32, 0.16, 0.04), (0.0, 0.70, 2.85), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.85, 0.02, 0.0, 2), cap="flat", style="plate")),
    # ---------------- front end ----------------
    ("Front_Clip", "Paint", (1.50, 0.40, 1.10), (0.0, 0.72, -2.15), CREAM, 72, "prism",
     dict(axis="z", prof="rrect12", c=0.05, rings=mk_rings(-2.15, 0.55, 0.05, 3), cap="fan", style="front_clip")),
    ("Hood", "Paint", (1.44, 0.10, 1.16), (0.0, 0.98, -2.12), CREAM, 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-2.12, 0.58, 0.02, 4), cap="flat", style="hood")),
    ("Hood_Ridge", "Paint", (0.34, 0.04, 1.00), (0.0, 1.04, -2.12), CREAM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.12, 0.50, 0.0, 2), cap="flat", style="hood_ridge")),
    ("Hood_Vent_L", "Paint", (0.12, 0.03, 0.18), (-0.36, 1.04, -2.25), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.25, 0.09, 0.0, 2), cap="flat", style="vent", detail=True)),
    ("Hood_Vent_R", "Paint", (0.12, 0.03, 0.18), (0.36, 1.04, -2.25), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.25, 0.09, 0.0, 2), cap="flat", style="vent", detail=True)),
    ("Hood_Latch", "Paint", (0.12, 0.03, 0.08), (0.0, 1.045, -2.67), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.67, 0.04, 0.0, 2), cap="flat", style="latch", detail=True)),
    ("Cowl", "Paint", (1.50, 0.12, 0.30), (0.0, 1.09, -1.62), TRIM, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.62, 0.15, 0.02, 3), cap="fan", style="cowl")),
    ("Front_Fascia", "Paint", (1.62, 0.44, 0.12), (0.0, 0.74, -2.74), CREAM, 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-2.74, 0.06, 0.02, 5), cap="flat", style="fascia")),
    ("Grille", "Paint", (0.90, 0.26, 0.06), (0.0, 0.80, -2.81), GRILLE, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.81, 0.03, 0.01, 5), cap="fan", style="grille")),
    ("Grille_Bar_1", "Paint", (0.07, 0.20, 0.03), (-0.22, 0.80, -2.845), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.845, 0.015, 0.0, 2), cap="flat", style="grille_bar", detail=True)),
    ("Grille_Bar_2", "Paint", (0.07, 0.20, 0.03), (0.0, 0.80, -2.845), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.845, 0.015, 0.0, 2), cap="flat", style="grille_bar", detail=True)),
    ("Grille_Bar_3", "Paint", (0.07, 0.20, 0.03), (0.22, 0.80, -2.845), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.845, 0.015, 0.0, 2), cap="flat", style="grille_bar", detail=True)),
    ("Headlight_L", "Paint", (0.26, 0.18, 0.06), (-0.61, 0.82, -2.81), PLATE, 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-2.81, 0.03, 0.0, 2), cap="fan", style="headlight")),
    ("Headlight_R", "Paint", (0.26, 0.18, 0.06), (0.61, 0.82, -2.81), PLATE, 32, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-2.81, 0.03, 0.0, 2), cap="fan", style="headlight")),
    ("Turn_Signal_L", "Paint", (0.16, 0.08, 0.05), (-0.66, 0.64, -2.81), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.81, 0.025, 0.0, 2), cap="flat", style="turn")),
    ("Turn_Signal_R", "Paint", (0.16, 0.08, 0.05), (0.66, 0.64, -2.81), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.81, 0.025, 0.0, 2), cap="flat", style="turn")),
    ("Bumper_Front", "Paint", (1.94, 0.20, 0.14), (0.0, 0.48, -2.88), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.97, 0.03, 4), cap="fan", style="bumper")),
    ("Bumper_Guard_L", "Paint", (0.12, 0.24, 0.06), (-0.62, 0.56, -2.92), STEEL, 20, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.92, 0.03, 0.01, 3), cap="flat", style="bumper_guard")),
    ("Bumper_Guard_R", "Paint", (0.12, 0.24, 0.06), (0.62, 0.56, -2.92), STEEL, 20, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.92, 0.03, 0.01, 3), cap="flat", style="bumper_guard")),
    # ---------------- cab / glass / trim ----------------
    ("Cab_Roof", "Paint", (1.66, 0.10, 1.46), (0.0, 1.85, -1.05), CREAM, 72, "prism",
     dict(axis="z", prof="rrect12", c=0.03, rings=mk_rings(-1.05, 0.73, 0.03, 3), cap="fan", style="roof")),
    ("Cab_Back", "Paint", (1.66, 0.86, 0.08), (0.0, 1.38, -0.36), CREAM, 48, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-0.36, 0.04, 0.02, 3), cap="fan", style="cab_back")),
    ("Cab_Side_L", "Paint", (0.08, 0.86, 1.40), (-0.79, 1.38, -1.06), CREAM, 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.06, 0.70, 0.02, 7), cap="fan", style="cab_side")),
    ("Cab_Side_R", "Paint", (0.08, 0.86, 1.40), (0.79, 1.38, -1.06), CREAM, 56, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.06, 0.70, 0.02, 7), cap="fan", style="cab_side")),
    ("Pillar_A_L", "Paint", (0.12, 0.86, 0.10), (-0.78, 1.38, -1.74), CREAM, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.74, 0.05, 0.01, 5), cap="fan", style="pillar")),
    ("Pillar_A_R", "Paint", (0.12, 0.86, 0.10), (0.78, 1.38, -1.74), CREAM, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.74, 0.05, 0.01, 5), cap="fan", style="pillar")),
    ("Windshield", "Paint", (1.50, 0.56, 0.06), (0.0, 1.53, -1.72), GLASS, 32, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.72, 0.03, 0.01, 4), cap="fan", style="glass")),
    ("Glass_Rear", "Paint", (1.30, 0.34, 0.06), (0.0, 1.54, -0.40), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.40, 0.03, 0.0, 3), cap="fan", style="glass_rear")),
    ("Glass_Side_L", "Paint", (0.04, 0.42, 0.86), (-0.835, 1.48, -1.06), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.06, 0.43, 0.0, 3), cap="fan", style="glass_side")),
    ("Glass_Side_R", "Paint", (0.04, 0.42, 0.86), (0.835, 1.48, -1.06), GLASS, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.06, 0.43, 0.0, 3), cap="fan", style="glass_side")),
    ("Door_Handle_L", "Paint", (0.05, 0.04, 0.16), (-0.81, 1.18, -0.75), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.75, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_R", "Paint", (0.05, 0.04, 0.16), (0.81, 1.18, -0.75), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.75, 0.08, 0.0, 2), cap="flat", style="handle")),
    ("Mirror_L", "Paint", (0.14, 0.14, 0.08), (-0.94, 1.42, -1.58), TRIM, 48, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-1.58, 0.04, 0.01, 3), cap="fan", style="mirror")),
    ("Mirror_R", "Paint", (0.14, 0.14, 0.08), (0.94, 1.42, -1.58), TRIM, 48, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-1.58, 0.04, 0.01, 3), cap="fan", style="mirror")),
    ("Mirror_Arm_L", "Paint", (0.16, 0.05, 0.05), (-0.84, 1.40, -1.60), TRIM, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(-0.84, 0.08, 0.0, 2), cap="fan", style="mirror_arm")),
    ("Mirror_Arm_R", "Paint", (0.16, 0.05, 0.05), (0.84, 1.40, -1.60), TRIM, 16, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.84, 0.08, 0.0, 2), cap="fan", style="mirror_arm")),
    ("Side_Trim_L", "Paint", (0.05, 0.08, 2.48), (-0.765, 0.56, 0.02), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.02, 1.24, 0.0, 2), cap="flat", style="side_trim")),
    ("Side_Trim_R", "Paint", (0.05, 0.08, 2.48), (0.765, 0.56, 0.02), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.02, 1.24, 0.0, 2), cap="flat", style="side_trim")),
    ("Belt_Trim_L", "Paint", (0.04, 0.06, 1.36), (-0.835, 1.12, -1.06), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.06, 0.68, 0.0, 2), cap="flat", style="belt_trim")),
    ("Belt_Trim_R", "Paint", (0.04, 0.06, 1.36), (0.835, 1.12, -1.06), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.06, 0.68, 0.0, 2), cap="flat", style="belt_trim")),
    ("Side_Marker_L", "Paint", (0.04, 0.08, 0.14), (-0.76, 0.92, -2.45), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.45, 0.07, 0.0, 2), cap="flat", style="marker")),
    ("Side_Marker_R", "Paint", (0.04, 0.08, 0.14), (0.76, 0.92, -2.45), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.45, 0.07, 0.0, 2), cap="flat", style="marker")),
    # ---------------- arches / wheels ----------------
    ("Fender_FL", "Paint", (0.29, 0.52, 1.04), (-0.865, 0.66, -1.78), CREAM, 88, "arch",
     dict(cy=0.40, cz=-1.78, r_o=0.52, r_i=0.44, x0=-1.01, x1=-0.72, n_arc=11, style="fender")),
    ("Fender_FR", "Paint", (0.29, 0.52, 1.04), (0.865, 0.66, -1.78), CREAM, 88, "arch",
     dict(cy=0.40, cz=-1.78, r_o=0.52, r_i=0.44, x0=0.72, x1=1.01, n_arc=11, style="fender")),
    ("Fender_RL", "Paint", (0.29, 0.52, 1.04), (-0.865, 0.66, 1.82), CREAM, 88, "arch",
     dict(cy=0.40, cz=1.82, r_o=0.52, r_i=0.44, x0=-1.01, x1=-0.72, n_arc=11, style="fender")),
    ("Fender_RR", "Paint", (0.29, 0.52, 1.04), (0.865, 0.66, 1.82), CREAM, 88, "arch",
     dict(cy=0.40, cz=1.82, r_o=0.52, r_i=0.44, x0=0.72, x1=1.01, n_arc=11, style="fender")),
    ("Axle_Mount_FL", "Paint", (0.12, 0.16, 0.16), (-0.69, 0.40, -1.78), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.69, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_FR", "Paint", (0.12, 0.16, 0.16), (0.69, 0.40, -1.78), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.69, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RL", "Paint", (0.12, 0.16, 0.16), (-0.69, 0.40, 1.82), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.69, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RR", "Paint", (0.12, 0.16, 0.16), (0.69, 0.40, 1.82), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.69, 0.06, 0.015, 3), cap="flat", style="axle")),
    ("Tyre_FL", "Paint", (0.26, 0.80, 0.80), (-0.84, 0.40, -1.78), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=-1, style="tyre")),
    ("Tyre_FR", "Paint", (0.26, 0.80, 0.80), (0.84, 0.40, -1.78), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=1, style="tyre")),
    ("Tyre_RL", "Paint", (0.26, 0.80, 0.80), (-0.84, 0.40, 1.82), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=-1, style="tyre")),
    ("Tyre_RR", "Paint", (0.26, 0.80, 0.80), (0.84, 0.40, 1.82), RUBBER, 252, "tyre",
     dict(seg=36, r_out=0.40, r_in=0.22, side=1, style="tyre")),
    ("Rim_FL", "Paint", (0.08, 0.42, 0.42), (-0.96, 0.40, -1.78), STEEL, 128, "rim",
     dict(n=16, r=0.21, side=-1, style="rim")),
    ("Rim_FR", "Paint", (0.08, 0.42, 0.42), (0.96, 0.40, -1.78), STEEL, 128, "rim",
     dict(n=16, r=0.21, side=1, style="rim")),
    ("Rim_RL", "Paint", (0.08, 0.42, 0.42), (-0.96, 0.40, 1.82), STEEL, 128, "rim",
     dict(n=16, r=0.21, side=-1, style="rim")),
    ("Rim_RR", "Paint", (0.08, 0.42, 0.42), (0.96, 0.40, 1.82), STEEL, 128, "rim",
     dict(n=16, r=0.21, side=1, style="rim")),
    ("Mudflap_FL", "Paint", (0.26, 0.28, 0.06), (-0.86, 0.28, -1.30), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.30, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_FR", "Paint", (0.26, 0.28, 0.06), (0.86, 0.28, -1.30), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-1.30, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_RL", "Paint", (0.26, 0.28, 0.06), (-0.86, 0.28, 2.34), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.34, 0.03, 0.0, 2), cap="flat", style="mudflap")),
    ("Mudflap_RR", "Paint", (0.26, 0.28, 0.06), (0.86, 0.28, 2.34), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.34, 0.03, 0.0, 2), cap="flat", style="mudflap")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
HULL_PARTS = [p[0] for p in PARTS if not p[7].get("detail", False)]
DETAIL_PARTS = [p[0] for p in PARTS if p[7].get("detail", False)]
MESH_GROUPS = {"Paint": [p[0] for p in PARTS]}

TILE_PX = {}
for _p in PARTS:
    _n = _p[0]
    if _n.startswith("Tyre_"):
        TILE_PX[_n] = 192
    elif _n == "Lower_Body":
        TILE_PX[_n] = 160
    elif _n in ("Hood", "Cab_Roof", "Bed_Floor", "Tailgate", "Front_Clip", "Front_Fascia",
                "Bumper_Front", "Bumper_Rear", "Cab_Back", "Cab_Side_L", "Cab_Side_R",
                "Fender_FL", "Fender_FR", "Fender_RL", "Fender_RR",
                "Rim_FL", "Rim_FR", "Rim_RL", "Rim_RR"):
        TILE_PX[_n] = 128
    elif _n in ("Bed_Side_L", "Bed_Side_R", "Bed_Rail_L", "Bed_Rail_R", "Windshield",
                "Glass_Rear", "Glass_Side_L", "Glass_Side_R", "Grille",
                "Headlight_L", "Headlight_R"):
        TILE_PX[_n] = 96
    elif _n in ("Bed_Plank_1", "Bed_Plank_2", "Bed_Plank_3", "Cowl", "Pillar_A_L", "Pillar_A_R",
                "Mirror_L", "Mirror_R", "Side_Trim_L", "Side_Trim_R", "Axle_Mount_FL",
                "Axle_Mount_FR", "Axle_Mount_RL", "Axle_Mount_RR", "Mudflap_FL", "Mudflap_FR",
                "Mudflap_RL", "Mudflap_RR", "Rear_Valance", "License_Plate", "Tail_Light_L",
                "Tail_Light_R", "Hood_Ridge", "Tailgate_Band"):
        TILE_PX[_n] = 64
    else:
        TILE_PX[_n] = 48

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

GROUPS = ["Paint"]
NODE_NAME = {"Paint": "Pickup_Paint"}
WHEEL_NODES = ["wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"]
NODES = ["Pickup_Root", "Pickup_Paint", "Pickup_ink"] + WHEEL_NODES


def aabb(p):
    name, size, pos = p[0], p[2], p[3]
    return (pos[0] - size[0] * 0.5, pos[0] + size[0] * 0.5,
            pos[1] - size[1] * 0.5, pos[1] + size[1] * 0.5,
            pos[2] - size[2] * 0.5, pos[2] + size[2] * 0.5)


if __name__ == "__main__":
    tot = sum(p[5] for p in PARTS)
    hull = sum(p[5] for p in PARTS if not p[7].get("detail", False))
    print("parts", len(PARTS), "paint tris", tot, "ink tris", hull, "detail", len(DETAIL_PARTS))
    print("tiles", len(TILES), "used height", ATLAS_USED_H)
    for g in GROUPS:
        print(g, sum(p[5] for p in PARTS if p[1] == g))
