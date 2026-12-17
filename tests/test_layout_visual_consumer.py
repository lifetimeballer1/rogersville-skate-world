import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]

def test_layout_visual_consumer_node():
    r = subprocess.run(['node', 'tools/test_layout_visual_consumer.mjs'],
                       cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert 'layout_visual_consumer PASS' in r.stdout, r.stdout + r.stderr
    assert r.returncode == 0

def test_game_wiring():
    game = (ROOT / 'web/game.js').read_text()
    assert "createLayoutVisualConsumer" in game
    assert "old procedural buildings never spawn" in game  # pruned, supersedes blocksRecord gate
    assert "layoutVisual.applyToMap(map)" in game
    assert "layoutVisual.update(player.x, player.y)" in game
    # actual roads stay read-only: consumer never fetches/writes town data
    consumer = (ROOT / 'web/layout_visual_consumer.js').read_text()
    assert 'fetch(' not in consumer and 'writeFile' not in consumer
