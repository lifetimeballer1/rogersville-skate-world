"""HUD v2 portrait boxes must not overlap at 360/390/430 (mirrors index.html)."""
def boxes(W,H):
 B={}
 def top(n,x,y,w,h): B[n]=(x,y,x+w,y+h)
 def bot(n,xr,yb,w,h): B[n]=(W-xr-w,H-yb-h,W-xr,H-yb)
 def botl(n,x,yb,w,h): B[n]=(x,H-yb-h,x+w,H-yb)
 top('clock',10,8,118,40); top('pause',W-54,10,44,44)
 top('haul',10,56,168,32); top('guide',10,96,min(.6*W,240),44)
 top('build',W-58,62,48,48); top('map',W-58,116,48,48); top('kit',W-58,170,48,48)
 botl('stick',16,22,118,118); botl('needs',10,158,138,36); botl('weapon',10,206,48,48)
 bot('go',12,18,72,72); bot('ollie',94,24,56,56); bot('attack',66,96,62,62)
 bot('walk',18,160,48,48); bot('use',70,170,76,44)
 return B
def test_no_overlaps():
 for W,H in [(360,760),(390,844),(430,932)]:
  B=boxes(W,H); ks=list(B)
  for i,a in enumerate(ks):
   for b in ks[i+1:]:
    x1,y1,x2,y2=B[a]; X1,Y1,X2,Y2=B[b]
    assert not (x1<X2 and X1<x2 and y1<Y2 and Y1<y2), (W,a,b)
def test_css_present():
 html=open('index.html').read()
 assert 'hud-phone-v2' in html and '#rsw-attack-btn' in html
