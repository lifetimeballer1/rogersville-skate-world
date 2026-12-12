from rogersville_world.geo import (
    RADIUS_5_MI_M,
    classify_road_tier,
    clip_polyline_to_radius,
    clip_polyline_to_rect,
    find_bridge_crossings,
    find_bridge_segments,
    is_rural_road,
    is_rural_turner_lindsey,
    latlon_to_meters,
    road_width_for_highway,
    split_lee_mid_rural,
)


def test_latlon_to_meters_origin_and_scale():
    x0, y0 = latlon_to_meters(34.848307, -87.319506, 34.848307, -87.319506)
    assert abs(x0) < 1e-6 and abs(y0) < 1e-6
    x1, y1 = latlon_to_meters(34.858307, -87.319506, 34.848307, -87.319506)
    assert 1100.0 < y1 < 1125.0 and abs(x1) < 1e-3


def test_clip_polyline_to_radius_keeps_inside_and_interpolates_boundary():
    clipped = clip_polyline_to_radius([(0.0, 0.0), (10000.0, 0.0)], RADIUS_5_MI_M)
    assert len(clipped) == 1
    assert clipped[0][0] == (0.0, 0.0)
    assert abs(clipped[0][-1][0] - RADIUS_5_MI_M) < 1.0


def test_classify_road_tier_separates_town_core_from_outer_roads():
    assert classify_road_tier("Turner Lindsey Road", "residential", [(1110.0, -899.0), (-50.0, 1586.0)]) == "tier1"
    assert classify_road_tier("Wheeler Street", "primary", [(2294.0, -2657.0), (2285.0, -1692.0)]) == "tier1"
    assert classify_road_tier("United States Highway 72", "trunk", [(1486.0, -2400.0), (2294.0, -2657.0)]) == "tier1"
    assert classify_road_tier("County Road 99", "secondary", [(5500.0, 5000.0), (7000.0, 5000.0)]) == "tier2"


def test_find_bridge_segments_detects_water_crossing():
    road = [(-100.0, 0.0), (-20.0, 0.0), (20.0, 0.0), (100.0, 0.0)]
    water = [[(0.0, -100.0), (0.0, 100.0)]]
    spans = find_bridge_segments(road, water, is_bridge_tag=False)
    assert spans == [(1, 2)]


def test_find_bridge_crossings_locates_actual_crossing():
    road = [(-100.0, 0.0), (100.0, 0.0)]
    water = [[(30.0, -50.0), (30.0, 50.0)]]
    pts = find_bridge_crossings(road, water, is_bridge_tag=False)
    assert len(pts) == 1
    assert abs(pts[0][0] - 30.0) < 1e-6 and abs(pts[0][1]) < 1e-6
    assert find_bridge_crossings(road, water, is_bridge_tag=True) == []


def test_road_width_for_highway_returns_positive_widths():
    assert road_width_for_highway("trunk", "tier1") >= 12.0
    assert road_width_for_highway("residential", "tier1") >= 6.5
    assert road_width_for_highway("unclassified", "tier2") >= 5.5


def test_is_rural_turner_lindsey_north_only():
    # 1295/1205 Turner Lindsey area (avg y ~-650): rural cross-section
    assert is_rural_turner_lindsey("Turner Lindsey Road", [(0.0, -640.0), (100.0, -660.0)]) is True
    # Southern downtown approach keeps the urban Tier 1 section
    assert is_rural_turner_lindsey("Turner Lindsey Road", [(1110.0, -900.0), (1110.0, -1100.0)]) is False
    assert is_rural_turner_lindsey("Coleman Drive", [(0.0, -640.0), (100.0, -660.0)]) is False
    assert is_rural_turner_lindsey("Turner Lindsey Road", []) is False


def test_is_rural_road_includes_coleman():
    assert is_rural_road("Coleman Drive", [(118.0, -657.0), (0.0, -400.0)]) is True
    assert is_rural_road("Wheeler Street", [(2300.0, -2500.0), (2350.0, -2450.0)]) is False


def test_is_rural_road_county_outside_downtown_only():
    assert is_rural_road("County Road 55", [(0.0, -400.0)]) is False
    assert is_rural_road("Lauderdale County Road 55", [(0.0, -400.0), (100.0, -500.0)]) is True
    # Any downtown point (600<=x<=3400, -3000<=y<=-1400) keeps the urban section
    assert is_rural_road("Lauderdale County Road 91", [(0.0, -400.0), (1000.0, -2000.0)]) is False
    assert is_rural_road("Lauderdale County Road 55", None) is True


def test_is_rural_road_far_southwest_mclean_only():
    # McLean Dr 7781266 clipped piece (centroid ~(479,-2882), northern tip in
    # the Turner corridor, piece reaching y=-3322): rural cross-section.
    mclean = [(26.0, -1845.0), (-12.0, -2285.0), (213.0, -2677.0),
              (355.0, -2967.0), (400.0, -3285.0), (935.0, -3295.0),
              (1437.0, -3322.0)]
    assert is_rural_road("McLean Drive", mclean, "unclassified") is True
    # The SW branch needs the highway tag; legacy 2-arg callers unaffected.
    assert is_rural_road("McLean Drive", mclean) is False
    # Downtown Lee St (centroid inside the downtown rect) stays urban Tier1.
    lee = [(26.0, -1845.0), (2000.0, -2200.0), (3900.0, -2996.0)]
    assert is_rural_road("Lee Street", lee, "residential") is False
    # Near-in subdivision street south-west of the corridor but never
    # reaching far south (min_y -2335) is not swept rural.
    assert is_rural_road("Erica Drive", [(442.0, -2335.0)], "residential") is False


def test_split_lee_mid_rural_only_lee_way():
    # Lee 7785033 skeleton through the Rose (738.6,-1660.4) / Bank
    # (2518.9,-2559.8) junction vertices: only Rose->Bank forces rural.
    lee = [(25.6, -1844.5), (400.0, -1620.0), (738.6, -1660.4),
           (1603.0, -2087.0), (2518.9, -2559.8), (3300.0, -2740.0)]
    pieces = split_lee_mid_rural(lee, 7785033)
    assert [f for _, f in pieces] == [False, True, False]
    assert pieces[0][0][-1] == pieces[1][0][0] == (738.6, -1660.4)
    assert pieces[1][0][-1] == pieces[2][0][0] == (2518.9, -2559.8)
    # Other ways and Lee pieces lacking a junction pass through untouched.
    assert split_lee_mid_rural(lee, 7778795) == [(lee, False)]
    assert split_lee_mid_rural(lee[:3], 7785033) == [(lee[:3], False)]


def test_clip_polyline_to_rect_keeps_inside_and_interpolates():
    pieces = clip_polyline_to_rect(
        [(-100.0, 0.0), (0.0, 0.0), (100.0, 0.0), (100.0, 550.0)],
        -50.0, 50.0, -50.0, 50.0,
    )
    assert len(pieces) == 1
    assert pieces[0][0] == (-50.0, 0.0)
    assert pieces[0][1] == (0.0, 0.0)
    assert pieces[0][-1] == (50.0, 0.0)
    assert clip_polyline_to_rect([(200.0, 200.0), (300.0, 300.0)], -50.0, 50.0, -50.0, 50.0) == []
