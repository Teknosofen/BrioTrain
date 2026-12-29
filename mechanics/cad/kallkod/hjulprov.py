"""Fit gauge for the wheels: six shaft holes of different size. Run: python hjulprov.py

Print it like the wheels (same filament and settings) and try the motor shaft in each hole. The number
is the extra size in hundredths of a mm. Set HC in lok.py to the best one: 10 means HC=.10.
"""
from lok import *
import trimesh
TEST=(10,15,20,25,30,40)
T0=3.65                                                  # thickness; deep enough to feel the fit
g=W('XY').box(11*len(TEST),17,T0,centered=False).edges('|Z').fillet(2)
for i,c in enumerate(TEST):
    x=5.5+11*i
    # The hole tool lies along y; turn it upright, with the wide mouth towards the print bed as on the wheel
    h=dhole(-1,T0+1,c/100).union(mouth(0,(SH+c/100)/2,SF-SH/2+c/200)).val().rotate(V(0,0,0),V(1,0,0),90)
    g=g.cut(W(h.translate(V(x,5.5,0))))
    g=g.cut(W('XY',origin=(x,13.2,T0-.6)).text(str(c),5.5,2))
s=g.val(); print('hjulprov',s.isValid(),len(s.Solids()))
for i,c in enumerate(TEST):                              # measure the finished holes above the mouth
    q=cylz(5.5+11*i,5.5,2.6,1.5,2.5).val().cut(s).BoundingBox(); print(c,'hole',round(q.xlen,2),'x',round(q.ylen,2))
cq.exporters.export(g,f'{CAD}/stl/hjulprov.stl',tolerance=.02,angularTolerance=.1)
m=trimesh.load(f'{CAD}/stl/hjulprov.stl'); print('watertight',m.is_watertight,m.extents.round(2))
