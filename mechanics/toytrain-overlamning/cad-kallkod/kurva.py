"""Wheel clearance in the track grooves on curves (R182, R90 inner radius). Prints L, wheel width, margins in mm."""
import numpy as np
def m(Ri,L,w,y=13,r=11.6,ra=12.1):
    R=Ri+20;c=(r*r-(ra-3)**2)**.5;best=-9
    for s in np.arange(-3,3,.02):
        g=9
        for sg in(1,-1):
            q=[np.hypot(R+s+sg*y+e*w/2,x) for e in(1,-1) for x in(L/2-c,L/2+c)]
            g=min(g,min(q)-(R+sg*13-3),R+sg*13+3-max(q))
        best=max(best,g)
    return round(best,2)
for L in(38,):
  for w in(3.0,): print(L,w,m(182,L,w),m(90,L,w))
