import json,pathlib
R=pathlib.Path(__file__).resolve().parents[1]
def test_landmarks():
 d=json.loads((R/'data/game/layout_corridor.json').read_text());lm={l['id']:l for l in d['landmarks']}
 assert lm['church']['anchor']==[1065,-1091]  # relocated west off Turner Lane 2026-12-18 and lm['church']['zone']=='homestead'
 assert lm['redrock']['anchor']==[2476.8,-2668.4] and lm['gym']['blueprint']=='beacon'
 assert lm['base-1205']['blueprint']=='workbench'
 umc=[p for p in d['placements'] if 'umc-51' in p['id']][0];assert umc['modelId']=='country-church'
