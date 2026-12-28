"""Loco checks: board insertion, body assembly, free space for solder joints."""
from lok import *
for f in C['xiao'].Faces():
    if f.geomType()=='CYLINDER':
        b=f.BoundingBox()
        if .3<b.xlen/2<1.3 and b.ylen<2 and b.ylen>.8 and b.xmin<-10: print('xiao-hal x %.2f..%.2f z %.2f..%.2f'%(b.xmin,b.xmax,b.zmin,b.zmax))
def iv(a,b):
    # Overlap volume. Shapes whose bounding boxes are apart cannot overlap, so skip the slow calculation.
    p,q=a.BoundingBox(),b.BoundingBox()
    if any(getattr(p,k+'max')<getattr(q,k+'min') or getattr(q,k+'max')<getattr(p,k+'min') for k in 'xyz'): return 0.0
    return round(a.intersect(b).Volume(),2)
sh=lambda s,z:s.translate(V(0,0,z))
print('skjut in XIAO',{d:iv(sh(C['xiao'],-d),P['kaross']) for d in(0,1,2,4,6,8,10,12,15,18,21)})
print('skjut in DRV',{d:iv(sh(C['drv8833'],-d),P['kaross']) for d in(0,1,2,4,6,8,10,12,15,18,20)})
# How far the board can move in its holder (smaller and larger boards must work too)
print('DRV spel',{(x,y,z_):iv(C['drv8833'].translate(V(x,y,z_)),P['kaross']) for x,y,z_ in((.3,0,0),(-.3,0,0),(0,.4,0),(0,-.4,0),(0,0,.4),(0,0,1.2))})
R_=[P['chassi'],P['xiao_stod'],C['motor_fram'],C['motor_bak'],C['c1']]
for n in('kaross','xiao','drv8833','s1','led'):
    s=P.get(n) or C[n]; print('lagg pa',n,{d:round(sum(iv(sh(s,d),r) for r in R_),2) for d in(0,.5,1,2,3,5,8,12,16,20,25)})
# The motors are lowered into the chassis from above
for n in('motor_fram','motor_bak'): print('satt i',n,{d:iv(sh(C[n],d),P['chassi']) for d in(0,1,3,6,10,15,20)})
# Chamfers in the deck: width of the axle slot and the front motor opening at the bed side and further in
for n,x,y in(('axelspar',0,8),('motoroppning',30,0)):
    def bredd(z,x=x,y=y):  # distance between the walls on each side of the point (x,y)
        lin=lambda a,b:cq.Edge.makeLine(V(*a),V(*b))
        l=lin((x-9,y,z),(x+9,y,z)) if n=='axelspar' else lin((x,-15,z),(x,15,z))
        fri=max(l.cut(P['chassi']).Edges(),key=lambda e:e.Length()); return round(fri.Length(),2)
    print('avfasning',n,{z:bredd(z) for z in(26.95,26.6,26.1)})
E={'bakom XIAO 2.4':box(-14.2,4.4,12.92,15.32,28,45.4),'framfor XIAO 3 ovre':box(-14,4.4,8.6,11.6,43.7,45.4),'framfor XIAO 3 nedre':box(-14,4.4,8.6,11.6,28,29.7),
 'bakom DRV 2.4':box(DG0+1.7,5.8,-15.35,-12.95,27.6,47.6),'framfor DRV 6':box(DG0+1.7,5.8,DY+DT+2.05,-5.25,27.6,47.2),'bakom VM-halet':box(4.5,7.0,-15.2,-12.95,27.6,30.4),'framfor VM-halet':box(5,7.3,-11.25,-7.5,27.6,30.4),
 # Reserve: an MT3608 boost board, 37.5 x 17, on 1 mm tape behind C1, with 10 for its parts
 'reserv MT3608':box(7.15,44.65,-8.5,8.5,28,39.6),
 'bakom S1 2':box(-5.9,-3.9,SY-3.2,SY+3.2,SZ-1,SZ+1),'antennkontakt med kabel':box(2.2,7.1,8.6,11.7,34,39),'knappar':box(2.8,5.5,9.8,10.8,30.6,42.8),'antennkabel under taket':box(-15,5,-9.4,8,46.2,49.2),'antennkabel framfor S1':box(-3.5,5,-9.4,8,44,46.2),
 'nos, LED-ben':box(52.8,55.2,-6,6,27.2,40)}
A={**P,**C}
for n,e in E.items(): print(n,{k:v for k in A if (v:=iv(e.val(),A[k]))>.02} or 'FRITT')
