#!/usr/bin/env python3
"""Classify kind=yes buildings with confidence; never guess low confidence.
Output overrides-ready JSON. Pure stdlib, deterministic."""
import json, math, argparse, collections, re

NAME_RULES=[(r'\bchurch|chapel\b','church'),(r'\bschool\b','school'),(r'\bbank\b','shop'),
(r'\btown hall|library|post office|fire\b','civic'),(r'\bstore|shop|market|fuel|pharmacy|restaurant|cafe\b','shop'),
(r'\bwarehouse|plant|factory\b','industrial')]
KNOWN={'house':'house','apartments':'house','church':'church','retail':'shop','industrial':'industrial',
'shed':'shed','garage':'shed','garages':'shed','roof':'shed'}

def area(pts):
    return abs(sum(x1*y2-x2*y1 for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1])))/2
def centroid(pts):
    return [sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)]
def bbox(pts):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    return max(xs)-min(xs), max(ys)-min(ys)
def seg_dist(p,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]; wx,wy=p[0]-a[0],p[1]-a[1]
    t=max(0,min(1,(wx*vx+wy*vy)/max(1e-9,vx*vx+vy*vy)))
    q=(a[0]+t*vx,a[1]+t*vy); return math.hypot(p[0]-q[0],p[1]-q[1]),q,(vx,vy)

def nearest_road(c,roads):
    best=(1e18,None,None,None)
    for r in roads:
        pts=r.get('pts',[])
        for a,b in zip(pts,pts[1:]):
            if abs(a[0]-c[0])>200 and abs(b[0]-c[0])>200: continue
            if abs(a[1]-c[1])>200 and abs(b[1]-c[1])>200: continue
            d,q,v=seg_dist(c,a,b)
            if d<best[0]: best=(d,r,q,v)
    return best

def classify(b,roads):
    pts=b.get('pts',[]); a=area(pts); w,h=bbox(pts); c=centroid(pts)
    d,road,q,v=nearest_road(c,roads)
    facing=round(math.degrees(math.atan2(q[1]-c[1],q[0]-c[0])),1) if q else None
    kind=(b.get('kind') or '').lower(); name=(b.get('name') or '')
    if kind in KNOWN: cls,conf,why=KNOWN[kind],0.95,f'kind={kind}'
    else:
        cls=conf=None; why=''
        for pat,k in NAME_RULES:
            if re.search(pat,name,re.I): cls,conf,why=k,0.9,f'name:{name}'; break
        if not cls:
            hw=(road or {}).get('highway','')
            if a<25: cls,conf,why='shed',0.7,'area<25'
            elif 60<=a<=350 and d<60 and hw in('residential','unclassified','living_street',''):
                cls,conf,why='house',0.65,'house-size near residential road'
            elif a>800 and hw in('primary','secondary','tertiary','trunk'):
                cls,conf,why='shop',0.55,'large on major road'
            elif a>1500: cls,conf,why='industrial',0.5,'very large'
            else: cls,conf,why='unknown',0.3,'insufficient evidence'
    return {'id':b.get('id'),'name':name or None,'class':cls,'confidence':conf,'why':why,
      'area_m2':round(a,1),'bbox_m':[round(w,1),round(h,1)],'centroid':[round(c[0],1),round(c[1],1)],
      'road':(road or {}).get('name'),'road_class':(road or {}).get('highway'),
      'road_dist_m':round(d,1) if d<1e17 else None,'facing_deg':facing}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--town',default='town.json')
    ap.add_argument('--out',default='building_classification.json'); ap.add_argument('--min-confidence',type=float,default=0.6)
    x=ap.parse_args(); t=json.load(open(x.town))
    rows=[classify(b,t.get('roads',[])) for b in t.get('buildings',[])]
    counts=collections.Counter(r['class'] for r in rows)
    overrides={r['id']:{'class':r['class'],'confidence':r['confidence'],'facing_deg':r['facing_deg']}
               for r in rows if r['confidence']>=x.min_confidence and r['class']!='unknown'}
    json.dump({'summary':dict(sorted(counts.items())),'total':len(rows),
      'overrides_ready':len(overrides),'buildings':rows,'overrides':overrides},
      open(x.out,'w'),indent=1,sort_keys=True)
    print(json.dumps({'total':len(rows),'summary':dict(sorted(counts.items())),
      'overrides_ready':len(overrides)},sort_keys=True))
if __name__=='__main__': main()
