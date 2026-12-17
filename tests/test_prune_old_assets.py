import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]
def test_prune_old_assets_node():
    r = subprocess.run(['node','tests/js/prune_old_assets_test.mjs'],cwd=ROOT,capture_output=True,text=True,timeout=60)
    assert 'prune_old_assets PASS' in r.stdout, r.stdout+r.stderr
    assert r.returncode == 0
def test_no_old_car_load():
    game=(ROOT/'web/game.js').read_text()
    assert "assets/imported/' + CAR_FILES" not in game
    assert 'pruneBlenderMap(map)' in game
