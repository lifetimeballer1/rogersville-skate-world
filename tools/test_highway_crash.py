"""Highway skate crash regression: far plane, sky radii, frame resilience."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
game = (ROOT / 'web/game.js').read_text()
atmo = (ROOT / 'web/visual_atmosphere.js').read_text()
variants = (ROOT / 'web/atmosphere_variants.js').read_text()

def num(pat, text):
    m = re.search(pat, text); assert m, pat; return float(m.group(1))

def test_far_plane_just_past_fog():
    far = num(r'CAMERA_FAR = (\d+)', game)
    assert 600 < far <= 1000, far
    # Atmosphere variant tables still carry far fog numbers above the camera
    # far plane; game.js clamps every fog.far write to CAMERA_FAR at runtime.
    ranges = [(float(a), float(b)) for a, b in re.findall(r'fogFar: \[(\d+), (\d+)\]', variants)]
    assert ranges and max(b for _, b in ranges) > far
    assert r'scene.fog.far = Math.min(CAMERA_FAR, g.fogFar);' in game
    assert r'scene.fog.far = Math.min(CAMERA_FAR, p.fogFar);' in game
    assert r'if (scene.fog.far > CAMERA_FAR) scene.fog.far = CAMERA_FAR;' in game

def test_sky_inside_far_plane():
    far = num(r'CAMERA_FAR = (\d+)', game)
    assert num(r'SphereGeometry\((\d+), 24, 16\)', game) < far
    for name in ('DOME_RADIUS', 'STAR_RADIUS', 'MOON_RADIUS', 'SUN_GLOW_RADIUS'):
        assert num(name + r' = (\d+)', atmo) < far, name
    # clouds: max radius + half width stays inside
    assert 460 + 190 + (150 + 85) / 2 < far

def test_frame_error_does_not_kill_loop():
    frame = game[game.index('function frame(t)'):]
    catch_start = frame.index('} catch (err) {')
    finally_start = frame.index('} finally {', catch_start)
    catch = frame[catch_start:finally_start]
    assert 'throw err' not in catch
    assert 'err && err.message' in catch
    assert 'requestAnimationFrame(frame);' in frame[finally_start:finally_start + 120]
    assert 'webglcontextlost' in game and 'preventDefault' in game
