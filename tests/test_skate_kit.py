from rogersville_world.skate_kit import (
    build_bench,
    build_light_pole,
    build_parking_block,
    build_picnic_table,
    build_skate_handrail,
    build_skate_ledge,
    build_stair_set,
    build_tier2_archetypes,
)


def test_skate_prop_ergonomic_heights():
    rail = build_skate_handrail(length=4.0, height=0.75)
    rail_max_z = max(v[2] for v in rail.verts)
    assert 0.70 <= rail_max_z <= 0.80

    ledge = build_skate_ledge(length=4.0, width=0.8, height=0.45)
    ledge_max_z = max(v[2] for v in ledge.verts)
    assert 0.40 <= ledge_max_z <= 0.55

    stairs = build_stair_set(step_count=6)
    assert max(v[2] for v in stairs.verts) > 0.8


def test_archetype_vertex_budget():
    archetypes = build_tier2_archetypes()
    assert len(archetypes) >= 6
    for name, buf in archetypes.items():
        assert len(buf.verts) <= 160, f"{name} too dense: {len(buf.verts)}"
        assert len(buf.faces) > 0
    for prop_fn in (build_parking_block, build_bench, build_picnic_table, build_light_pole):
        buf = prop_fn()
        assert len(buf.verts) <= 120
