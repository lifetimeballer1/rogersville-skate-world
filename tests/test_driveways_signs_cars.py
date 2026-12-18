"""Layout A lane: driveways / signs / cars on actual roads, new assets."""
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_placement_consumer_node():
    r = subprocess.run(['node', 'tools/test_placement_consumer.mjs'],
                       cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert 'ALL PASS' in r.stdout, r.stdout + r.stderr
    assert r.returncode == 0


def test_game_wiring_new_assets_stays_visible():
    game = (ROOT / 'web/game.js').read_text()
    assert 'createPlacementConsumer' in game
    # Boot diet: near-spawn cars gate first frame, far cars idle-trickle;
    # either way every parked-car model is ensured through the pack.
    assert 'modelPack.ensure(gateIds)' in game
    assert 'carModelIds.filter' in game
    assert 'placement.update(player.x, player.y)' in game
    # Layout A layer stays over the Blender map (like Layout A buildings);
    # hiding it there made driveways/signs/cars invisible in the build.
    assert 'placement.setVisible(false)' not in game
    consumer = (ROOT / 'web/placement_consumer.js').read_text()
    assert 'fetch(' not in consumer and 'writeFile' not in consumer


def test_shipped_data_new_assets_actual_ends():
    doc = json.loads((ROOT / 'data/game/placement.json').read_text())
    assert doc['summary'] == {
        'driveway_aprons': 374,
        'excluded': {'driveway:not_usable': 814,
                     'driveway:road_to_road': 20,
                     'parked_car:base_lot': 1},
        'hooks_in': 1589, 'parked_cars': 196, 'street_signs': 187  # 184 hook signs + 3 route approach signs,
    }
    manifest = json.loads((ROOT / 'models/manifest.json').read_text())
    manifest_ids = {m['id'] for m in manifest['models']}
    assert {c['model_id'] for c in doc['parked_cars']} <= manifest_ids
    # Day-1 junction sign + actual drives near spawn survive the lane.
    names = {n for s in doc['street_signs'] for n in s['names']}
    assert {'Coleman Drive', 'Turner Lindsey Road'} <= names
