"""Fit gauge for the M3 heat-set inserts: five holes of different size. Run: python insatsprov.py

Print it like the bodies (same filament and settings), with the hole mouths on the print bed. Then turn it
over and melt an insert into each hole. The number is the hole diameter in mm. Set IR in lok.py to half of
the best one: 3.9 means IR=1.95.
"""
from lok import *
import trimesh
TEST=(3.5,3.6,3.7,3.8,3.9)
DX=11                   # distance between the holes
H=10                    # height: insert 6, 0.5 for melted plastic, then free space for the screw end
FL=2.7                  # from hole centre to the flat side of the post, the same as towards the cell holder in the
                        # wagon. That is the thinnest wall around any insert: 0.75 at the 3.9 hole
N=len(TEST)
# A bar along the back holds the posts together, like the walls of the body do
g=box(0,DX*N,1.5,6,0,H).edges('|Z').fillet(1)
for i in range(N): g=g.union(cylz(DX*(i+.5),0,PR,0,H))
g=g.cut(box(-1,DX*N+1,-PR-1,-FL,-1,H+1))
for i,d in enumerate(TEST):
    x=DX*(i+.5)
    g=g.cut(ihole(x,0,0,H+1,d/2))
    # Number on the back, upright when the piece is turned over with the holes facing up
    t=W('XY').text(str(d),5,1.2).val().rotate(V(0,0,0),V(1,0,0),-90)
    g=g.cut(W(t.translate(V(x,5.4,H/2))))
s=g.val(); print('insatsprov',s.isValid(),len(s.Solids()))
for i,d in enumerate(TEST):                              # measure the finished holes above the mouth
    q=cylz(DX*(i+.5),0,2.5,3,4).val().cut(s).Solids()
    print(d,'hole',[round(v.BoundingBox().xlen,2) for v in q])
cq.exporters.export(g,f'{CAD}/stl/insatsprov.stl',tolerance=.02,angularTolerance=.1)
m=trimesh.load(f'{CAD}/stl/insatsprov.stl'); print('watertight',m.is_watertight,m.extents.round(2))
