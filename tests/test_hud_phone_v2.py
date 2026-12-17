"""HUD C polished-survival portrait boxes: no overlaps 360/390/430."""
def boxes(W,H):
 B={}
 def top(n,x,y,w,h): B[n]=(x,y,x+w,y+h)
 def bot(n,xr,yb,w,h): B[n]=(W-xr-w,H-yb-h,W-xr,H-yb)
 def botl(n,x,yb,w,h): B[n]=(x,H-yb-h,x+w,H-yb)
 top('haul',8,8,W-68,34); top('pause',W-52,8,44,44)
 top('guide',8,50,min(.54*W,220),44); top('clock',W-134,56,126,56)
 top('build',W-56,114,48,48); top('map',W-56,168,48,48); top('kit',W-56,222,48,48)
 botl('needs',8,8,min(.64*W,258),72); botl('stick',14,86,118,118); botl('weapon',8,214,188,44)
 bot('go',10,84,76,76); bot('ollie',94,92,58,58); bot('attack',70,164,64,64)
 bot('walk',14,232,48,48); bot('use',12,288,92,44)
 return B
def test_no_overlaps():
 for W,H in [(360,760),(390,844),(430,932)]:
  B=boxes(W,H); ks=list(B)
  for i,a in enumerate(ks):
   for b in ks[i+1:]:
    x1,y1,x2,y2=B[a]; X1,Y1,X2,Y2=B[b]
    assert not (x1<X2 and X1<x2 and y1<Y2 and Y1<y2), (W,a,b,B[a],B[b])
def test_css_present():
 html=open('index.html').read()
 assert 'hud-c-polished-survival' in html and '#f7efdb' in html
