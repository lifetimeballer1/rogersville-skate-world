"""Entrypoint script to build the Rogersville 5-mile skateboard world inside Blender."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(r"C:\Users\Bubs\.gemini\antigravity\scratch\rogersville-skate-world")
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from rogersville_world.blender_scene import (  # noqa: E402
    build_stage_collision_meshes,
    build_stage_dressing,
    build_stage_downtown_props,
    build_stage_imported_assets,
    build_stage_infill_1205_1295,
    build_stage_lot_1205,
    build_stage_lot_1295,
    build_stage_necorr_props,
    build_stage_jimmysims_roads,
    build_stage_jimmysims_terrain,
    build_stage_leemid_props,
    build_stage_leemid_roads,
    build_stage_leemid_terrain,
    build_stage_us72tails_props,
    build_stage_us72tails_roads,
    build_stage_us72tails_terrain,
    build_stage_necorr_whitehouse_fix,
    build_stage_necorr_roads,
    build_stage_necorr_terrain,
    build_stage_tlmids_props,
    build_stage_tlmids_roads,
    build_stage_tlmids_terrain,
    build_stage_roseadams_props,
    build_stage_roseadams_roads,
    build_stage_roseadams_terrain,
    build_stage_swwest_props,
    build_stage_swwest_roads,
    build_stage_swwest_terrain,
    build_stage_terrain_and_roads,
    build_stage_tier1_landmarks,
    build_stage_tier2_instances,
    build_stage_tl_detail_pass,
    build_stage_tl_east_1205,
    build_stage_tl_remaining,
    build_stage_tl_south_465_808,
    build_stage_tl_streetscape,
    build_stage_us72_hero,
    build_stage_wheeler_hero,
    export_world_glbs,
    organize_master_collections,
    save_compressed_world,
)


def run_all() -> dict[str, object]:
    s1 = build_stage_terrain_and_roads(ROOT)
    s2 = build_stage_tier1_landmarks(ROOT)
    s3 = build_stage_tier2_instances(ROOT)
    s4 = build_stage_lot_1205(ROOT)
    s5 = build_stage_lot_1295(ROOT)
    s6 = build_stage_infill_1205_1295(ROOT)
    s7 = build_stage_tl_east_1205(ROOT)
    s8 = build_stage_tl_south_465_808(ROOT)
    s9 = build_stage_tl_remaining(ROOT)
    s10 = build_stage_tl_detail_pass(ROOT)
    s11 = build_stage_tl_streetscape(ROOT)
    s11b = build_stage_dressing(ROOT)
    s12 = build_stage_imported_assets(ROOT)
    s13 = build_stage_us72_hero(ROOT)
    s14 = build_stage_wheeler_hero(ROOT)
    s14b = build_stage_downtown_props(ROOT)
    s14c = build_stage_roseadams_roads(ROOT)
    s14d = build_stage_roseadams_terrain(ROOT)
    s14e = build_stage_roseadams_props(ROOT)
    s15b = build_stage_swwest_roads(ROOT)
    s15c = build_stage_swwest_terrain(ROOT)
    s15d = build_stage_swwest_props(ROOT)
    s15e = build_stage_necorr_roads(ROOT)
    s15f = build_stage_necorr_terrain(ROOT)
    s15g = build_stage_necorr_props(ROOT)
    s16a = build_stage_tlmids_roads(ROOT)
    s16b = build_stage_tlmids_terrain(ROOT)
    s16c = build_stage_tlmids_props(ROOT)
    s16d = build_stage_necorr_whitehouse_fix(ROOT)
    s17 = build_stage_jimmysims_roads(ROOT)
    s18 = build_stage_jimmysims_terrain(ROOT)
    s19 = build_stage_us72tails_roads(ROOT)
    s20 = build_stage_us72tails_terrain(ROOT)
    s21 = build_stage_us72tails_props(ROOT)
    s22 = build_stage_leemid_roads(ROOT)
    s23 = build_stage_leemid_terrain(ROOT)
    s24 = build_stage_leemid_props(ROOT)
    s15 = build_stage_collision_meshes(ROOT)
    organized = organize_master_collections()
    out = save_compressed_world(ROOT)
    glbs = export_world_glbs(ROOT)
    return {"stage1": s1, "stage2": s2, "stage3": s3, "lot1205": s4, "lot1295": s5,
            "infill": s6, "tl_east": s7, "tl_south": s8, "tl_remaining": s9, "detail": s10,
            "streetscape": s11, "dressing": s11b, "imported": s12, "us72_hero": s13, "wheeler_hero": s14,
            "downtown": s14b, "roseadams_roads": s14c, "roseadams_terrain": s14d,
            "roseadams_props": s14e, "swwest_roads": s15b, "swwest_terrain": s15c,
            "swwest_props": s15d, "necorr_roads": s15e, "necorr_terrain": s15f,
            "necorr_props": s15g,
            "tlmids_roads": s16a, "tlmids_terrain": s16b, "tlmids_props": s16c,
            "necorr_whitehouse_fix": s16d, "jimmysims_roads": s17,
            "jimmysims_terrain": s18,
            "us72tails_roads": s19, "us72tails_terrain": s20,
            "us72tails_props": s21,
            "leemid_roads": s22, "leemid_terrain": s23, "leemid_props": s24,
            "collision": s15,
            "collections": organized,
            "glbs": glbs, "saved_bytes": out.stat().st_size}


if __name__ == "__main__":
    print(run_all())
