import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def test_corridor():
    doc=json.loads((ROOT/'data/game/layout_corridor.json').read_text())
    modeled={m['id'] for m in json.loads((ROOT/'models/manifest.json').read_text())['models']}
    assert doc['layout']=='A-homestead-corridor'
    assert doc['contract']['gridM']==2 and doc['contract']['pivot']=='ground-centre'
    zones={z['id'] for z in doc['zones']}; assert len(zones)==5
    assert len(doc['placements'])>2000
    for p in doc['placements']:
        assert p['zone'] in zones and p['modelId'] in modeled
        assert p['footprint'][0]%2==0 and p['footprint'][1]%2==0
    assert all(l['modelId'] in modeled for l in doc['landmarks'])
