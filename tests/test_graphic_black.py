import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_graphic_black_node():
    r = subprocess.run(
        ['node', 'tests/js/graphic_black_test.mjs'],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
    )
    assert 'graphic_black PASS' in r.stdout, r.stdout + r.stderr
    assert r.returncode == 0


def test_graphic_black_wired_into_game():
    game = (ROOT / 'web/game.js').read_text()
    assert 'createGraphicBlack' in game
    assert "cornerButton('gb-btn'" in game
    assert 'comicVfx.bloodSplatter(' in game
