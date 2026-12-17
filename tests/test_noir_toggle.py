import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]

def test_noir_toggle_node():
    r = subprocess.run(['node', 'tests/js/noir_toggle_test.mjs'], cwd=ROOT,
                       capture_output=True, text=True, timeout=60)
    assert 'noir_toggle PASS' in r.stdout, r.stdout + r.stderr
    assert r.returncode == 0

def test_noir_wired_into_game():
    # Integration (2026-12-17): noir toggle wraps the filmic post chain in
    # game.js (replace, never stack), judged on real screenshots.
    game = (ROOT / 'web/game.js').read_text()
    assert 'createNoirToggle' in game
    assert 'createComicLook' in game
    assert "cornerButton('noir-btn'" in game
