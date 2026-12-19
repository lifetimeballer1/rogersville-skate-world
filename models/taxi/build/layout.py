"""Shared layout for the taxi rebuild (spec models/specs/taxi.md).

Part table in SPEC coordinates (x right, y up, z depth; front = -Z).
Blender coords = (x, -z, y), so Blender front = +Y and up = +Z.

Ref sheet: no roger-taxi* sheet exists in Drive Refs (the Drive vehicles sheet
has only bicycle / sedan / pickup sections). Taxi look comes from the repo
concept sheet concept_art/vehicles/taxi.jpg (5 views: front, side-L, rear,
side-R, 3/4 front-L) and the car body is the sedan shape (Drive sheet 02).
Faded yellow 4-door, black-and-cream checker band under the windows, bare grey
primer left rear door, black rub strip and handles, blank yellow roof sign,
dark roof basket with an olive duffel and a grey-tan suitcase, dark steel
wheels, red tail lamps with pale reverse blocks, blank plates, no lettering.

Vehicle game-hook waiver (STYLE_BLENDER.md, 2026-12-19):
  4 materials: ink, mat_taxi, mat_taxi_glass, mat_taxi_taillight
  8 draws: Taxi_ink, Taxi_Paint, Taxi_Glass, Taxi_TailLight and
           4 wheel meshes wheel_FL/FR/RL/RR.
Wheels, glass and tail lights are real meshes with their own nodes so the game
can spin/steer wheels, clear the glass and light the brake lamps. Only the
static body (including glass and tail lights) gets one merged ink hull; wheel
tyres carry a painted dark ink ring in the tyre tile instead.
"""
ATLAS = 1024
INK_T = 0.014
CLASS = "vehicle"

ORIGINS = {
    "wheel_FL": (-0.80, 0.33, -1.35),
    "wheel_FR": (0.80, 0.33, -1.35),
    "wheel_RL": (-0.80, 0.33, 1.35),
    "wheel_RR": (0.80, 0.33, 1.35),
}

# Muted warm palette from concept_art/vehicles/taxi.jpg, inside the new-set luma band.
TAXI = "A88334"
PRIMER = "8A877C"
BAG = "8C8567"
CASE = "948C7C"
STEEL = "7E8280"
TRIM = "6E665C"
RUBBER = "5E5A52"
GLASS = "5F6E6E"
OCHRE = "B58A46"
BRICK = "8E4638"
GRILLE = "6B655C"
PLATE = "C8BCA2"

WHEEL_MESHES = ["wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"]
MESH_ORDER = ["Paint", "Glass", "TailLight"] + WHEEL_MESHES
MATERIAL_OF_MESH = {
    "Paint": "mat_taxi",
    "Glass": "mat_taxi_glass",
    "TailLight": "mat_taxi_taillight",
    "wheel_FL": "mat_taxi",
    "wheel_FR": "mat_taxi",
    "wheel_RL": "mat_taxi",
    "wheel_RR": "mat_taxi",
}
MESH_NODE = {
    "Paint": "Taxi_Paint",
    "Glass": "Taxi_Glass",
    "TailLight": "Taxi_TailLight",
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
    if k == 7:
        return [(c - half, ins), (c - half + ins, 0.0), (c - half * 0.5, 0.0), (c, 0.0),
                (c + half * 0.5, 0.0), (c + half - ins, 0.0), (c + half, ins)]
    raise ValueError(k)


# (name, mesh, size (sx,sy,sz), pos (x,y,z), colour hex, tris, kind, params)
# mesh: Paint, Glass, TailLight, wheel_FL/FR/RL/RR.
# params["detail"]=True skips the ink hull for tiny painted details.
# Wheel parts are separate spinning meshes and never enter the ink hull.
PARTS = [
    # ---------------- body shell / 4-door cabin ----------------
    ("Lower_Body", "Paint", (1.76, 0.46, 4.36), (0.0, 0.51, 0.0), TAXI, 84, "sidebody",
     dict(y0=0.28, y1=0.74, z0=-2.18, z1=2.18,
          arches=[(-1.35, 0.33, 0.38), (1.35, 0.33, 0.38)], n_arc=9, style="body")),
    ("Beltline", "Paint", (1.76, 0.16, 2.06), (0.0, 0.80, 0.09), TAXI, 144, "prism",
     dict(axis="z", prof="rrect12", c=0.04, rings=mk_rings(0.09, 1.03, 0.03, 6), cap="fan", style="belt")),
    ("Hood", "Paint", (1.76, 0.08, 1.22), (0.0, 0.78, -1.55), TAXI, 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(-1.55, 0.61, 0.02, 4), cap="flat", style="hood")),
    ("Cowl", "Paint", (1.60, 0.08, 0.14), (0.0, 0.86, -0.93), TRIM, 24, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.93, 0.07, 0.02, 3), cap="fan", style="cowl")),
    ("Trunk", "Paint", (1.64, 0.08, 1.02), (0.0, 0.82, 1.61), TAXI, 60, "prism",
     dict(axis="z", prof="oct", c=0.02, rings=mk_rings(1.61, 0.51, 0.02, 4), cap="flat", style="trunk")),
    ("Roof", "Paint", (1.40, 0.08, 1.24), (0.0, 1.40, 0.10), TAXI, 72, "prism",
     dict(axis="z", prof="rrect12", c=0.03, rings=[(-0.52, 0.03), (0.10, 0.0), (0.72, 0.0)], cap="fan", style="roof")),
    # pillars lean in from beltline (+-0.875 at y 0.88) to the roof edge (+-0.72 at y 1.38)
    ("Pillar_A_L", "Paint", (0.255, 0.50, 0.56), (-0.7475, 1.13, -0.66), TAXI, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=-0.94, zf_top=-0.48, thick=0.10,
          xlo_b=-0.875, xhi_b=-0.775, xlo_t=-0.72, xhi_t=-0.62, style="pillar")),
    ("Pillar_A_R", "Paint", (0.255, 0.50, 0.56), (0.7475, 1.13, -0.66), TAXI, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=-0.94, zf_top=-0.48, thick=0.10,
          xlo_b=0.775, xhi_b=0.875, xlo_t=0.62, xhi_t=0.72, style="pillar")),
    ("Pillar_B_L", "Paint", (0.235, 0.50, 0.10), (-0.7575, 1.13, 0.03), TAXI, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=-0.02, zf_top=-0.02, thick=0.10,
          xlo_b=-0.875, xhi_b=-0.795, xlo_t=-0.72, xhi_t=-0.64, style="pillar")),
    ("Pillar_B_R", "Paint", (0.235, 0.50, 0.10), (0.7575, 1.13, 0.03), TAXI, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=-0.02, zf_top=-0.02, thick=0.10,
          xlo_b=0.795, xhi_b=0.875, xlo_t=0.64, xhi_t=0.72, style="pillar")),
    ("Pillar_C_L", "Paint", (0.255, 0.50, 0.52), (-0.7475, 1.13, 0.98), TAXI, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=1.12, zf_top=0.72, thick=0.12,
          xlo_b=-0.875, xhi_b=-0.775, xlo_t=-0.72, xhi_t=-0.62, style="pillar")),
    ("Pillar_C_R", "Paint", (0.255, 0.50, 0.52), (0.7475, 1.13, 0.98), TAXI, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=1.12, zf_top=0.72, thick=0.12,
          xlo_b=0.775, xhi_b=0.875, xlo_t=0.62, xhi_t=0.72, style="pillar")),
    # ---------------- front end: faded grille, yellowed lamps ----------------
    ("Front_Fascia", "Paint", (1.76, 0.43, 0.14), (0.0, 0.605, -2.25), TAXI, 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(-2.25, 0.07, 0.02, 5), cap="flat", style="fascia")),
    ("Grille", "Paint", (0.78, 0.16, 0.06), (0.0, 0.62, -2.35), GRILLE, 40, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.35, 0.03, 0.01, 5), cap="fan", style="grille")),
    ("Grille_Bar_1", "Paint", (0.72, 0.035, 0.036), (0.0, 0.585, -2.38), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.38, 0.018, 0.0, 2), cap="flat", style="grille_bar")),
    ("Grille_Bar_2", "Paint", (0.72, 0.035, 0.036), (0.0, 0.655, -2.38), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.38, 0.018, 0.0, 2), cap="flat", style="grille_bar")),
    ("Headlight_In_L", "Paint", (0.12, 0.15, 0.05), (-0.48, 0.64, -2.335), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.02, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="headlight")),
    ("Headlight_Out_L", "Paint", (0.12, 0.15, 0.05), (-0.62, 0.64, -2.335), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.02, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="headlight")),
    ("Headlight_Div_L", "Paint", (0.02, 0.15, 0.05), (-0.55, 0.64, -2.335), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="headlight_div", detail=True)),
    ("Headlight_In_R", "Paint", (0.12, 0.15, 0.05), (0.48, 0.64, -2.335), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.02, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="headlight")),
    ("Headlight_Out_R", "Paint", (0.12, 0.15, 0.05), (0.62, 0.64, -2.335), PLATE, 44, "prism",
     dict(axis="z", prof="rrect12", c=0.02, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="headlight")),
    ("Headlight_Div_R", "Paint", (0.02, 0.15, 0.05), (0.55, 0.64, -2.335), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="headlight_div", detail=True)),
    ("Turn_Signal_L", "Paint", (0.07, 0.15, 0.05), (-0.73, 0.64, -2.335), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="turn")),
    ("Turn_Signal_R", "Paint", (0.07, 0.15, 0.05), (0.73, 0.64, -2.335), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.335, 0.025, 0.0, 2), cap="flat", style="turn")),
    ("Turn_Bumper_L", "Paint", (0.14, 0.07, 0.03), (-0.55, 0.44, -2.435), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.435, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Turn_Bumper_R", "Paint", (0.14, 0.07, 0.03), (0.55, 0.44, -2.435), OCHRE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.435, 0.015, 0.0, 2), cap="flat", style="turn", detail=True)),
    ("Hood_Latch", "Paint", (0.12, 0.03, 0.06), (0.0, 0.805, -2.06), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.06, 0.03, 0.0, 2), cap="flat", style="latch", detail=True)),
    ("Bumper_Front", "Paint", (1.85, 0.18, 0.12), (0.0, 0.40, -2.37), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.925, 0.03, 4), cap="fan", style="bumper")),
    ("License_Plate_Front", "Paint", (0.30, 0.15, 0.04), (0.0, 0.42, -2.43), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-2.43, 0.02, 0.0, 2), cap="flat", style="plate")),
    # ---------------- rear end ----------------
    ("Rear_Fascia", "Paint", (1.76, 0.34, 0.14), (0.0, 0.57, 2.25), TAXI, 56, "prism",
     dict(axis="z", prof="hex_top", c=0.05, rings=mk_rings(2.25, 0.07, 0.02, 5), cap="flat", style="fascia")),
    ("Rear_Trim", "Paint", (0.70, 0.05, 0.04), (0.0, 0.775, 2.34), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.34, 0.02, 0.0, 2), cap="flat", style="rear_trim")),
    ("Tail_Light_L", "TailLight", (0.44, 0.15, 0.06), (-0.60, 0.67, 2.35), BRICK, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.35, 0.03, 0.0, 2), cap="flat", style="tail_light_l")),
    ("Tail_Light_R", "TailLight", (0.44, 0.15, 0.06), (0.60, 0.67, 2.35), BRICK, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.35, 0.03, 0.0, 2), cap="flat", style="tail_light_r")),
    ("Bumper_Rear", "Paint", (1.85, 0.18, 0.12), (0.0, 0.40, 2.37), STEEL, 64, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(0.0, 0.925, 0.03, 4), cap="fan", style="bumper")),
    ("License_Plate_Rear", "Paint", (0.34, 0.15, 0.04), (0.0, 0.66, 2.34), PLATE, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.34, 0.02, 0.0, 2), cap="flat", style="plate")),
    ("Trunk_Latch", "Paint", (0.12, 0.03, 0.06), (0.0, 0.83, 2.14), STEEL, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.14, 0.03, 0.0, 2), cap="flat", style="latch", detail=True)),
    ("Exhaust", "Paint", (0.06, 0.06, 0.40), (-0.45, 0.24, 2.25), STEEL, 20, "prism",
     dict(axis="z", prof="hex", c=0.0, rings=mk_rings(2.25, 0.20, 0.0, 2), cap="flat", style="exhaust")),
    ("Rear_Quarter_L", "Paint", (0.06, 0.14, 1.22), (-0.85, 0.81, 1.71), TAXI, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.71, 0.61, 0.0, 2), cap="flat", style="quarter")),
    ("Rear_Quarter_R", "Paint", (0.06, 0.14, 1.22), (0.85, 0.81, 1.71), TAXI, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(1.71, 0.61, 0.0, 2), cap="flat", style="quarter")),
    # rear deck: closes the trough behind the trunk lid (top y 0.86, rear face at z 2.32)
    ("Rear_Deck", "Paint", (1.64, 0.12, 0.20), (0.0, 0.80, 2.22), TAXI, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(2.22, 0.10, 0.0, 2), cap="flat", style="deck")),
    # ---------------- side trim / handles / mirrors ----------------
    ("Side_Trim_L", "Paint", (0.04, 0.07, 2.10), (-0.885, 0.50, 0.0), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.0, 1.05, 0.0, 2), cap="flat", style="side_trim")),
    ("Side_Trim_R", "Paint", (0.04, 0.07, 2.10), (0.885, 0.50, 0.0), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.0, 1.05, 0.0, 2), cap="flat", style="side_trim")),
    ("Door_Handle_FL", "Paint", (0.05, 0.04, 0.14), (-0.895, 0.59, -0.28), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.28, 0.07, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_FR", "Paint", (0.05, 0.04, 0.14), (0.895, 0.59, -0.28), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.28, 0.07, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_RL", "Paint", (0.05, 0.04, 0.14), (-0.895, 0.59, 0.66), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.66, 0.07, 0.0, 2), cap="flat", style="handle")),
    ("Door_Handle_RR", "Paint", (0.05, 0.04, 0.14), (0.895, 0.59, 0.66), RUBBER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.66, 0.07, 0.0, 2), cap="flat", style="handle")),
    ("Mirror_L", "Paint", (0.06, 0.09, 0.05), (-0.895, 0.93, -0.86), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.86, 0.025, 0.0, 2), cap="flat", style="mirror")),
    ("Mirror_R", "Paint", (0.06, 0.09, 0.05), (0.895, 0.93, -0.86), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.86, 0.025, 0.0, 2), cap="flat", style="mirror")),
    # ---------------- arch lip flares / axle carriers ----------------
    ("Fender_FL", "Paint", (0.04, 0.40, 0.80), (-0.90, 0.53, -1.35), TAXI, 84, "arch",
     dict(cy=0.33, cz=-1.35, r_o=0.40, r_i=0.35, x0=-0.92, x1=-0.88, n_arc=11, style="fender")),
    ("Fender_FR", "Paint", (0.04, 0.40, 0.80), (0.90, 0.53, -1.35), TAXI, 84, "arch",
     dict(cy=0.33, cz=-1.35, r_o=0.40, r_i=0.35, x0=0.88, x1=0.92, n_arc=11, style="fender")),
    ("Fender_RL", "Paint", (0.04, 0.40, 0.80), (-0.90, 0.53, 1.35), TAXI, 84, "arch",
     dict(cy=0.33, cz=1.35, r_o=0.40, r_i=0.35, x0=-0.92, x1=-0.88, n_arc=11, style="fender")),
    ("Fender_RR", "Paint", (0.04, 0.40, 0.80), (0.90, 0.53, 1.35), TAXI, 84, "arch",
     dict(cy=0.33, cz=1.35, r_o=0.40, r_i=0.35, x0=0.88, x1=0.92, n_arc=11, style="fender")),
    ("Axle_Mount_FL", "Paint", (0.10, 0.14, 0.14), (-0.65, 0.33, -1.35), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.65, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_FR", "Paint", (0.10, 0.14, 0.14), (0.65, 0.33, -1.35), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.65, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RL", "Paint", (0.10, 0.14, 0.14), (-0.65, 0.33, 1.35), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(-0.65, 0.05, 0.015, 3), cap="flat", style="axle")),
    ("Axle_Mount_RR", "Paint", (0.10, 0.14, 0.14), (0.65, 0.33, 1.35), TRIM, 44, "prism",
     dict(axis="x", prof="oct", c=0.02, rings=mk_rings(0.65, 0.05, 0.015, 3), cap="flat", style="axle")),
    # ---------------- four spinning wheel meshes (mat_taxi only) ----------------
    ("Tyre_FL", "wheel_FL", (0.20, 0.66, 0.66), (-0.80, 0.33, -1.35), RUBBER, 224, "tyre",
     dict(seg=32, r_out=0.33, r_in=0.17, side=-1, style="tyre")),
    ("Tyre_FR", "wheel_FR", (0.20, 0.66, 0.66), (0.80, 0.33, -1.35), RUBBER, 224, "tyre",
     dict(seg=32, r_out=0.33, r_in=0.17, side=1, style="tyre")),
    ("Tyre_RL", "wheel_RL", (0.20, 0.66, 0.66), (-0.80, 0.33, 1.35), RUBBER, 224, "tyre",
     dict(seg=32, r_out=0.33, r_in=0.17, side=-1, style="tyre")),
    ("Tyre_RR", "wheel_RR", (0.20, 0.66, 0.66), (0.80, 0.33, 1.35), RUBBER, 224, "tyre",
     dict(seg=32, r_out=0.33, r_in=0.17, side=1, style="tyre")),
    ("Rim_FL", "wheel_FL", (0.07, 0.37, 0.37), (-0.875, 0.33, -1.35), STEEL, 128, "rim",
     dict(n=16, r=0.185, side=-1, style="rim")),
    ("Rim_FR", "wheel_FR", (0.07, 0.37, 0.37), (0.875, 0.33, -1.35), STEEL, 128, "rim",
     dict(n=16, r=0.185, side=1, style="rim")),
    ("Rim_RL", "wheel_RL", (0.07, 0.37, 0.37), (-0.875, 0.33, 1.35), STEEL, 128, "rim",
     dict(n=16, r=0.185, side=-1, style="rim")),
    ("Rim_RR", "wheel_RR", (0.07, 0.37, 0.37), (0.875, 0.33, 1.35), STEEL, 128, "rim",
     dict(n=16, r=0.185, side=1, style="rim")),
    # ---------------- taxi livery: primer door, fuel cap, roof rack, sign, cargo ----------------
    ("Primer_Door", "Paint", (0.04, 0.44, 0.84), (-0.895, 0.52, 0.48), PRIMER, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.48, 0.42, 0.0, 2), cap="flat", style="primer_door")),
    ("Fuel_Cap", "Paint", (0.04, 0.15, 0.15), (-0.895, 0.79, 1.60), PRIMER, 44, "prism",
     dict(axis="x", prof="oct", c=0.03, rings=mk_rings(-0.895, 0.02, 0.015, 3), cap="flat", style="fuel_cap")),
    ("Rack_Rail_L", "Paint", (0.05, 0.05, 1.30), (-0.62, 1.525, 0.13), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.13, 0.65, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Rail_R", "Paint", (0.05, 0.05, 1.30), (0.62, 1.525, 0.13), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.13, 0.65, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_1", "Paint", (1.29, 0.04, 0.05), (0.0, 1.525, -0.50), TRIM, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.645, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_2", "Paint", (1.29, 0.04, 0.05), (0.0, 1.525, -0.17), TRIM, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.645, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_3", "Paint", (1.29, 0.04, 0.05), (0.0, 1.525, 0.16), TRIM, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.645, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Cross_4", "Paint", (1.29, 0.04, 0.05), (0.0, 1.525, 0.49), TRIM, 12, "prism",
     dict(axis="x", prof="rect", c=0.0, rings=mk_rings(0.0, 0.645, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_FL", "Paint", (0.05, 0.06, 0.06), (-0.62, 1.47, -0.46), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.46, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_FR", "Paint", (0.05, 0.06, 0.06), (0.62, 1.47, -0.46), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(-0.46, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_RL", "Paint", (0.05, 0.06, 0.06), (-0.62, 1.47, 0.72), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.72, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Rack_Leg_RR", "Paint", (0.05, 0.06, 0.06), (0.62, 1.47, 0.72), TRIM, 12, "prism",
     dict(axis="z", prof="rect", c=0.0, rings=mk_rings(0.72, 0.03, 0.0, 2), cap="flat", style="rack")),
    ("Roof_Sign", "Paint", (0.90, 0.26, 0.20), (0.0, 1.68, -0.38), TAXI, 44, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(-0.38, 0.10, 0.03, 3), cap="flat", style="roof_sign")),
    ("Cargo_Bag", "Paint", (0.50, 0.22, 0.34), (0.25, 1.66, 0.34), BAG, 44, "prism",
     dict(axis="z", prof="oct", c=0.05, rings=mk_rings(0.34, 0.17, 0.04, 3), cap="flat", style="bag")),
    ("Cargo_Case", "Paint", (0.42, 0.19, 0.30), (-0.26, 1.645, 0.34), CASE, 44, "prism",
     dict(axis="z", prof="oct", c=0.03, rings=mk_rings(0.34, 0.15, 0.03, 3), cap="flat", style="case")),
    # ---------------- glass (separate Glass mesh) ----------------
    ("Windshield", "Glass", (1.56, 0.50, 0.52), (0.0, 1.13, -0.68), GLASS, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=-0.94, zf_top=-0.48, thick=0.06,
          xlo_b=-0.78, xhi_b=0.78, xlo_t=-0.70, xhi_t=0.70, style="glass")),
    ("Glass_Rear", "Glass", (1.50, 0.50, 0.38), (0.0, 1.13, 0.97), GLASS, 12, "rake",
     dict(y0=0.88, y1=1.38, zf_bottom=1.10, zf_top=0.78, thick=0.06,
          xlo_b=-0.75, xhi_b=0.75, xlo_t=-0.70, xhi_t=0.70, style="glass_rear")),
    # side panes lean in: bottom outer +-0.875 at y 0.88 -> top outer +-0.70 at y 1.36
    ("Glass_Side_FL", "Glass", (0.215, 0.48, 0.90), (-0.7675, 1.12, -0.45), GLASS, 12, "slantx",
     dict(x0=-0.875, x1=-0.835, x0t=-0.70, x1t=-0.66, y0=0.88, y1=1.36,
          zfb=-0.90, zft=-0.46, z_rear=0.00, style="glass_side")),
    ("Glass_Side_FR", "Glass", (0.215, 0.48, 0.90), (0.7675, 1.12, -0.45), GLASS, 12, "slantx",
     dict(x0=0.835, x1=0.875, x0t=0.66, x1t=0.70, y0=0.88, y1=1.36,
          zfb=-0.90, zft=-0.46, z_rear=0.00, style="glass_side")),
    ("Glass_Side_RL", "Glass", (0.215, 0.48, 1.07), (-0.7675, 1.12, 0.595), GLASS, 12, "slantx",
     dict(x0=-0.875, x1=-0.835, x0t=-0.70, x1t=-0.66, y0=0.88, y1=1.36,
          zfb=0.06, zft=0.06, zrb=1.13, zrt=0.71, style="glass_side")),
    ("Glass_Side_RR", "Glass", (0.215, 0.48, 1.07), (0.7675, 1.12, 0.595), GLASS, 12, "slantx",
     dict(x0=0.835, x1=0.875, x0t=0.66, x1t=0.70, y0=0.88, y1=1.36,
          zfb=0.06, zft=0.06, zrb=1.13, zrt=0.71, style="glass_side")),
]

PART_BY_NAME = {p[0]: p for p in PARTS}
DETAIL_PARTS = [p[0] for p in PARTS if p[7].get("detail", False)]
WHEEL_PARTS = [p[0] for p in PARTS if p[1] in WHEEL_MESHES]
HULL_PARTS = [p[0] for p in PARTS if p[1] not in WHEEL_MESHES and p[1] != "Glass" and not p[7].get("detail", False)]
MESH_GROUPS = {m: [p[0] for p in PARTS if p[1] == m] for m in MESH_ORDER}
GROUPS = MESH_ORDER
NODE_NAME = dict(MESH_NODE)
WHEEL_NODES = list(WHEEL_MESHES)
NODES = ["Taxi_Root", "Taxi_Paint", "Taxi_ink", "Taxi_Glass", "Taxi_TailLight"] + WHEEL_NODES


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
    elif _n in ("Beltline", "Hood", "Trunk", "Rear_Deck", "Roof", "Front_Fascia", "Rear_Fascia",
                "Bumper_Front", "Bumper_Rear", "Fender_FL", "Fender_FR", "Fender_RL",
                "Fender_RR", "Rim_FL", "Rim_FR", "Rim_RL", "Rim_RR"):
        TILE_PX[_n] = 128
    elif _n in ("Windshield", "Glass_Rear", "Glass_Side_FL", "Glass_Side_FR",
                "Glass_Side_RL", "Glass_Side_RR", "Grille",
                "Tail_Light_L", "Tail_Light_R", "Roof_Sign",
                "Cargo_Bag", "Cargo_Case", "Primer_Door"):
        TILE_PX[_n] = 96
    elif _n in ("Cowl", "Pillar_A_L", "Pillar_A_R", "Pillar_B_L", "Pillar_B_R",
                "Pillar_C_L", "Pillar_C_R", "Mirror_L", "Mirror_R", "Side_Trim_L",
                "Side_Trim_R", "Door_Handle_FL", "Door_Handle_FR", "Door_Handle_RL",
                "Door_Handle_RR", "Axle_Mount_FL", "Axle_Mount_FR", "Axle_Mount_RL",
                "Axle_Mount_RR", "License_Plate_Front", "License_Plate_Rear",
                "Exhaust", "Rear_Trim", "Rear_Quarter_L", "Rear_Quarter_R",
                "Rack_Rail_L", "Rack_Rail_R", "Rack_Cross_1", "Rack_Cross_2",
                "Rack_Cross_3", "Rack_Cross_4", "Fuel_Cap"):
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
    print("parts", len(PARTS), "paint tris", tot, "ink tris", hull,
          "detail", len(DETAIL_PARTS), "hull parts", len(HULL_PARTS),
          "wheels", len(WHEEL_PARTS), "tris detail/wheel", detail, wheel)
    print("tiles", len(TILES), "used height", ATLAS_USED_H)
    for m in MESH_ORDER:
        print(m, len(MESH_GROUPS[m]), sum(p[5] for p in PARTS if p[1] == m))
