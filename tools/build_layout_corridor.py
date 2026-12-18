"""Layout A Homestead Corridor placements from actual town.json roads/buildings.
Roads are read-only exact; buildings placed close (centroid), footprint snapped
2m modular contract, modeled new-pack ids only. Deterministic."""
import json, math, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REF_ONLY={'town-hall','farmhouse','auto-parts-store','broken-span-bridge','cemetery-gate'}
POOLS={
 'homestead':['ranch-house','mobile-home','garage-shed','metal-barn'],
 'farm-belt':['metal-barn','orchard-coop-stand','garage-shed','ranch-house'],
 'strip-downtown':['commercial-storefront','apartment-block','self-storage','deli-mile'],
 'lake-shallows':['lakeside-cabin','ranch-house','garage-shed'],
 'north-woods':['garage-shed','metal-barn','mobile-home'],
}
def zone(x,y):
    if x>3800: return 'lake-shallows'
    if -1200<y<=0 and x<1800: return 'homestead'
    if y>0: return 'north-woods'
    if y>-2100: return 'farm-belt'
    return 'strip-downtown'
def main():
    town=json.loads((ROOT/'town.json').read_text())
    manifest=json.loads((ROOT/'models/manifest.json').read_text())
    modeled={m['id'] for m in manifest['models']}
    overrides=json.loads((ROOT/'data/game/building_overrides.json').read_text())
    taken={b.get('old') for b in overrides['buildings']}
    roads=[r for r in town['roads'] if r.get('pts')]
    def nearest_road(x,y):
        best=(1e18,0)
        for r in roads:
            for a,b in zip(r['pts'],r['pts'][1:]):
                # coarse: segment midpoint distance is enough for facing
                mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
                d=(x-mx)**2+(y-my)**2
                if d<best[0]: best=(d,math.degrees(math.atan2(mx-x,my-y)))
        return best
    placements=[]
    for b in town['buildings']:
        if b['id'] in taken or not b.get('pts'): continue
        xs=[p[0] for p in b['pts']]; ys=[p[1] for p in b['pts']]
        cx,cy=sum(xs)/len(xs),sum(ys)/len(ys)
        z=zone(cx,cy); pool=[m for m in POOLS[z] if m in modeled and m not in REF_ONLY]
        if not pool: continue
        h=int(hashlib.sha256(b['id'].encode()).hexdigest()[:8],16)
        w=max(2,round((max(xs)-min(xs))/2)*2); d=max(2,round((max(ys)-min(ys))/2)*2)
        _,yaw=nearest_road(cx,cy)
        # Road-clearance relocation: the authored UMC centroid sits in
        # Turner Lane; the church placement lives west of the road.
        if 'umc-51' in b['id']:
            cx,cy=1065,-1091
            src='relocated west off Turner Lane 2026-12-18 (authored centroid was in the road)'
        else:
            src='town.json building centroid (close, not exact)'
        placements.append({'id':b['id'],'zone':z,'modelId':'country-church' if 'umc-51' in b['id'] else pool[h%len(pool)],
          'anchor':[round(cx,1),round(cy,1)],'yaw':round(yaw,1),'footprint':[w,d],
          'confidence':'estimated','source':src})
    placements.sort(key=lambda p:p['id'])
    doc={'version':1,'layout':'A-homestead-corridor','frame':'town.json scene metres',
      'roads':'actual Rogersville roads, read-only exact from town.json',
      'contract':{'pivot':'ground-centre','gridM':2,'clearanceM':1,'scaleClamp':[0.7,1.4],
        'note':'Edited GLBs fit if ground-centre pivot kept and nominal footprint within clamp of snapped footprint'},
      'zones':[{'id':z,'propSpacingM':s,'pool':POOLS[z]} for z,s in
        [('homestead',[25,60]),('farm-belt',[20,50]),('strip-downtown',[8,15]),('lake-shallows',[20,50]),('north-woods',[25,60])]],
      'landmarks':[
        {'id':'spawn-1295','modelId':'prop-town-sign','anchor':[26,-630],'zone':'homestead','blueprint':'fence_gate'},
        {'id':'base-1205','modelId':'base-house','anchor':[154,-683],'zone':'homestead','blueprint':'workbench'},
        {'id':'church','modelId':'country-church','anchor':[1065,-1091],'zone':'homestead','blueprint':None},
        {'id':'redrock','modelId':'redrock-fuel','anchor':[2476.8,-2668.4],'zone':'strip-downtown','blueprint':'generator'},
        {'id':'vault','modelId':'cypress-savings-bank','anchor':[2531.5,-2691.8],'zone':'strip-downtown','blueprint':None},
        {'id':'archive','modelId':'public-library','anchor':[2528.1,-2612.1],'zone':'strip-downtown','blueprint':None},
        {'id':'gym','modelId':'high-school','anchor':[2782.9,-2121.8],'zone':'strip-downtown','blueprint':'beacon'}],
      'mapClearBoxes':[{'id':'umc-51-old-mass','anchor':[1110,-1088],'yaw':0,
        'footprint':[20,28],'reason':'cut old Blender-map church mass left in Turner Lane after placement moved west; spawns nothing'}],
      'placements':placements}
    for l in doc['landmarks']:
        l['anchorSource']=('relocated west off Turner Lane 2026-12-18: authored centroid sat in the road; actual roads unchanged'
          if l['id']=='church' else
          'building override / town centroid, close not exact; actual roads unchanged')
    doc['landmarks']=[l for l in doc['landmarks'] if l['modelId'] in modeled]
    out=ROOT/'data/game/layout_corridor.json'
    out.write_text(json.dumps(doc,indent=1)+'\n')
    from collections import Counter
    print(len(placements), Counter(p['zone'] for p in placements), 'landmarks',len(doc['landmarks']))
if __name__=='__main__': main()
