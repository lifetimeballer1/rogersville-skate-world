"""Highway skate crash regression: far plane, sky radii, frame resilience."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
game = (ROOT / 'web/game.js').read_text()
atmo = (ROOT / 'web/visual_atmosphere.js').read_text()

def num(pat, text):
    m = re.search(pat, text); assert m, pat; return float(m.group(1))

def test_far_plane_just_past_fog():
    far = num(r'CAMERA_FAR = (\d+)', game)
    fog_fars = [float(x) for x in re.findall(r'fogFar: (\d+)', game)]
    assert fog_fars and max(fog_fars) < far <= 1000, (far, fog_fars)

def test_sky_inside_far_plane():
    far = num(r'CAMERA_FAR = (\d+)', game)
    assert num(r'SphereGeometry\((\d+), 24, 16\)', game) < far
    for name in ('DOME_RADIUS', 'STAR_RADIUS', 'MOON_RADIUS', 'SUN_GLOW_RADIUS'):
        assert num(name + r' = (\d+)', atmo) < far, name
    # clouds: max radius + half width stays inside
    assert 460 + 190 + (150 + 85) / 2 < far

def test_frame_error_does_not_kill_loop():
    frame = game[game.index('function frame(t)'):]
    catch = frame[frame.index('} catch (err) {'):frame.index('requestAnimationFrame(frame);')]
    assert 'throw err' not in catch
    assert 'webglcontextlost' in game and 'preventDefault' in game
