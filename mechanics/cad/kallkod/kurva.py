"""Wheel clearance in the track grooves on curves (R182, R90 inner radius). Prints L, wheel width, margins in mm.

Only the part of the wheel that is below the top of the wood can touch the groove walls. The rim of the wheel is
smaller than the tyre, so it reaches less far down and is shorter there. That is why rim and tyre are checked
separately. The numbers repeat those in lok.py: edit them here too if they change there.
"""
import numpy as np
RS,RR,TW=9.7,10.6,1.485                 # tyre seat, rim, and half the thickness of the fitted tyre
RA=RS+2*TW                              # axle height above the groove bottom
def profile(w):
    # Points (radius, half width) of the wheel: rim with its 0.2 chamfer, then the round tyre
    p=[(RR-.2,w/2),(RR,w/2-.2)]
    return p+[(RS+TW+TW*np.sin(a),TW*np.cos(a)) for a in np.radians(range(-20,91,5))]
def m(Ri,L,prof,y=13,ra=RA):
    R=Ri+20;best=-9
    # c: half the length of the wheel at the top of the wood, 3 above the groove bottom
    pts=[((r*r-(ra-3)**2)**.5,h) for r,h in prof if r>ra-3]
    for s in np.arange(-3,3,.02):       # let the loco find the best sideways position
        g=9
        for sg in(1,-1):
            q=[np.hypot(R+s+sg*y+e*h,x) for c,h in pts for e in(1,-1) for x in(L/2-c,L/2+c)]
            g=min(g,min(q)-(R+sg*13-3),R+sg*13+3-max(q))
        best=max(best,g)
    return round(best,2)
if __name__=='__main__':
    for L in(38,):
        for w in(3.6,4.0,4.4): print(L,w,m(182,L,profile(w)),m(90,L,profile(w)),'tyre alone',m(90,L,profile(0)[2:]))
    print('old wheel, for comparison',m(90,38,[(11.6,1.5)],ra=12.1))
