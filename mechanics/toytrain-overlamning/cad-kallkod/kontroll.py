"""Loco checks: board insertion, body assembly, free space for solder joints."""
from lok import *
for f in C['xiao'].Faces():
    if f.geomType()=='CYLINDER':
        b=f.BoundingBox()
        if .3<b.xlen/2<1.3 and b.ylen<2 and b.ylen>.8 and b.xmin<-10: print('xiao-hal x %.2f..%.2f z %.2f..%.2f'%(b.xmin,b.xmax,b.zmin,b.zmax))
iv=lambda a,b:round(a.intersect(b).Volume(),2)
sh=lambda s,z:s.translate(V(0,0,z))
print('skjut in XIAO',{d:iv(sh(C['xiao'],-d),P['kaross']) for d in(0,1,2,4,6,8,10,12,15,18,21)})
print('skjut in DRV',{d:iv(sh(C['drv8871'],-d),P['kaross']) for d in(0,2,6,12,20)})
R_=[P['chassi'],P['xiao_stod'],C['motor_fram'],C['motor_bak'],C['boost']]
for n in('kaross','xiao','drv8871','led'):
    s=P.get(n) or C[n]; print('lagg pa',n,{d:round(sum(iv(sh(s,d),r) for r in R_),2) for d in(0,.5,1,2,3,5,8,12,16,20,25)})
b=C['xiao'].BoundingBox()
E={'bakom XIAO 2.4':box(-14.2,4.4,12.92,15.32,28,45.4),'framfor XIAO 3 ovre':box(-14,4.4,8.6,11.6,43.7,45.4),'framfor XIAO 3 nedre':box(-14,4.4,8.6,11.6,28,29.7),
 'bakom DRV 2.4':box(-15.6,5.8,-15.35,-12.95,27.6,47.6),'framfor DRV 6':box(-15.6,5.8,-11.25,-5.25,27.6,47.2),
 'under boost bak':box(8.4,14.4,-10.7,10.7,25.65,27.95),'under boost fram':box(45.6,51.6,-10.7,10.7,25.65,27.95),
 'brytarplats':box(-16.9,-6.4,-8.5,6,38.3,47.2),'antenn':box(-15.2,5.7,-9.4,13.2,44,48.4),'antenn over motor':box(-15.2,5.7,-9.4,8,42.4,48.4),
 'over boost':box(18.5,41,-6,6,39.9,42.8),'nos':box(52,55.2,-6,6,27.2,40)}
A={**P,**C}
for n,e in E.items(): print(n,{k:v for k in A if (v:=iv(e.val(),A[k]))>.02} or 'FRITT')
