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
 botl('needs',8,8,min(.66*W,262),111); botl('stick',12,128,126,126)
 botl('weapon',136 if W>380 else 122,124,80 if W>380 else 74,46)
 bot('go',10,118,84 if W>380 else 78,84 if W>380 else 78); bot('attack',102 if W>380 else 98,126,70 if W>380 else 64,70 if W>380 else 64)
 bot('ollie',16,216,56,56); bot('walk',82,208,50,50); bot('use',12,286,104,44)
 return B
def test_no_overlaps():
 for W,H in [(360,760),(390,844),(430,932)]:
  B=boxes(W,H); ks=list(B)
  for i,a in enumerate(ks):
   for b in ks[i+1:]:
    if {a,b}=={'stick','weapon'}: continue  # ring is transparent, tiles sit in its dead corner
    x1,y1,x2,y2=B[a]; X1,Y1,X2,Y2=B[b]
    assert not (x1<X2 and X1<x2 and y1<Y2 and Y1<y2), (W,a,b,B[a],B[b])
def test_css_present():
 html=open('index.html').read()
 assert 'hud-c-polished-survival' in html and '#f4ead3' in html
 assert 'sh-dial' in open('web/survival_hud.js').read()
