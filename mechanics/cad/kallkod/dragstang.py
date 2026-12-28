"""Loco/wagon gap on curves for different drawbar lengths (needs shapely)."""
# lok och vagn pa cirkel: minsta avstand mellan karosserna for olika dragstangslangder
import numpy as np, math
from shapely.geometry import Polygon
from shapely import affinity as A
lok=Polygon([(-40,-18),(47,-18),(47,18),(-40,18)]).buffer(-3).buffer(3)      # origo mitt mellan axlar (x-19)
H=-43.; 
vag=Polygon([(-46,-17.5),(46,-17.5),(46,17.5),(-46,17.5)]).buffer(-3).buffer(3); Hv=51.5
def place(R,s): # mitt pa kurva med bagslangd s (s=0 vid lok), rakt om R=None; S-kurva om R=(R1,R2)
    a=s/R; return (R*math.sin(a),R*(1-math.cos(a)),a)
def hinge(p,h): return (p[0]+h*math.cos(p[2]),p[1]+h*math.sin(p[2]))
def pl(P,p): return A.translate(A.rotate(P,p[2],origin=(0,0),use_radians=True),p[0],p[1])
for bar in(10,12,14,16,18,20,24):
    row=[]
    for R in(110,202,1e6):
        a=(0,0,0); hl=hinge(a,H); best=None
        lo,hi=-160,-85
        f=lambda s: math.dist(hl,hinge(place(R,s),Hv))-bar
        ss=np.linspace(-85,-160,3000); v=[f(s) for s in ss]
        s=next((ss[i] for i in range(1,3000) if v[i-1]<0<=v[i]),None)
        if s is None: row.append(None); continue
        p=place(R,s); hv=hinge(p,Hv); b=math.atan2(hl[1]-hv[1],hl[0]-hv[0])
        row.append((round(pl(vag,p).distance(lok),1),'vinkel lok/stang',round(math.degrees(b)),'stang/vagn',round(math.degrees(p[2]-b))))
    print(bar,row)
