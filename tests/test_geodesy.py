from rogersville_world.geo import (
    latlon_to_utm_meters,
    utm16n,
    utm_meters_to_latlon,
)

ORIGIN = (34.848307, -87.319506)


def test_utm16n_origin_known_value():
    e, n = utm16n(*ORIGIN)
    # Rogersville origin in UTM 16N (verified by scripts/audit_geodesy.py).
    assert abs(e - 470790.79) < 0.05
    assert abs(n - 3856267.63) < 0.05


def test_latlon_to_utm_meters_relative():
    x0, y0 = latlon_to_utm_meters(*ORIGIN, *ORIGIN)
    assert abs(x0) < 1e-6 and abs(y0) < 1e-6
    # Turner Lindsey north terminus (OSM way 7774667 end) vs audit values.
    x1, y1 = latlon_to_utm_meters(34.862651, -87.320048, *ORIGIN)
    assert abs(x1 - (-44.5)) < 0.2 and abs(y1 - 1590.8) < 0.2


def test_utm_roundtrip():
    for lat, lon in [(34.840175, -87.307357), (34.862651, -87.320048), (34.82, -87.28)]:
        x, y = latlon_to_utm_meters(lat, lon, *ORIGIN)
        lat2, lon2 = utm_meters_to_latlon(x, y, *ORIGIN)
        assert abs(lat2 - lat) < 1e-7 and abs(lon2 - lon) < 1e-7
