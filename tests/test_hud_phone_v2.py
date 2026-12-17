"""HUD C polished-survival portrait boxes: no overlaps 360/390/430.

Boxes mirror the hud-c CSS in index.html (390x844 verified by real
Chromium render of the actual HUD DOM, getBoundingClientRect).
"""
def boxes(W,H):
 B={}
 def top(n,x,y,w,h): B[n]=(x,y,x+w,y+h)
 def bot(n,xr,yb,w,h): B[n]=(W-xr-w,H-yb-h,W-xr,H-yb)
 def botl(n,x,yb,w,h): B[n]=(x,H-yb-h,x+w,H-yb)
 top('haul',8,8,W-60,34); top('pause',W-44,7,36,36)
 top('guide',8,50,min(.56*W,218,W-182),52); top('clock',W-162,48,154,62)
 top('build',W-56,150,46,46); top('map',W-56,204,46,46); top('kit',W-56,258,46,46)
 botl('needs',8,8,min(.54*W,208),111); botl('stick',10,176,110,110)
 botl('weapon',10,126,80 if W>380 else 74,46)
 bot('go',10,10,64,64); bot('attack',82,10,56,56)
 bot('ollie',14,82,48,48); bot('walk',70,82,46,46); bot('use',10,138,88,40)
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
 assert 'hud-c-polished-survival' in html and '#f4ead3' in html
 assert 'sh-dial' in open('web/survival_hud.js').read()
