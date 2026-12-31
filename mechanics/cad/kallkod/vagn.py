"""Battery wagon and drawbar. Run: python vagn.py (imports lok.py)"""
from lok import *
from lok import CAD
D=19.; AX=19.; ZW=8.; XV=-24-14-51.5
SC=[(41.8,13),(41.8,-13),(-41.8,-13),(-41.8,2)]
def rod(x,y,z0,z1): return cylz(x,y,1.65,z0,z1)
# Outside of the body, and a deck with the same outline
def ar(w,zs,zt,x0,x1,z0): return W('YZ',origin=(x0,0,0)).moveTo(-w,z0).lineTo(-w,zs).threePointArc((0,zt),(w,zs)).lineTo(w,z0).close().extrude(x1-x0)
o=ar(17,38,48,-45.5,45.5,D); o=o.faces('<X or >X').edges('not <Z').fillet(1.5)
c=deck(o,D-2,D)
c=c.union(box(-38,38,-7,7,8.5,D-1).edges('|Z').fillet(2))
for s in(1,-1):
    c=c.union(box(s*AX-5,s*AX+5,-11,11,4.8,D-1).edges('<Z').chamfer(1))
    c=c.union(box(-6.5,6.5,min(s*6,s*16.3),max(s*6,s*16.3),7,D-1).edges('|Z').edges('>Y' if s>0 else '<Y').fillet(2))
    c=c.cut(cyly(s*AX,ZW,1.65,-12,12))
    c=c.union(box(min(s*36,s*45.5),max(s*36,s*45.5),-17,17,9.5,D-1).edges('|Z').edges('>X' if s>0 else '<X').fillet(1.5))   # flush with deck and body
    c=c.union(cylx(s*10,13.8,2.4,-48,-45)).union(cylx(s*10,13.8,3.6,-49.5,-47.3).faces('<X').edges().fillet(1))
c=c.union(box(43,57,-6,6,14.5,D).edges('|Z and >X').fillet(5.5)).cut(cylz(51.5,0,1.7,0,30))
for x,y in SC: c=c.cut(rod(x,y,0,30)).cut(cylz(x,y,3.0,0,D-2))
R=(17**2+10**2)/20; w=15.2; zs=48-R+math.sqrt((R-1.8)**2-w*w)
k=o.cut(ar(w,zs,46.2,-43.7,43.7,D-1))
ad=None
for x,y in SC:
    q=cylz(x,y,PR,D,30)
    q=q.union(box(min(x,x/abs(x)*45),max(x,x/abs(x)*45),y-PR,y+PR,D,30))
    if abs(y)>5: q=q.union(box(x-PR,x+PR,min(y,y/abs(y)*16.5),max(y,y/abs(y)*16.5),D,30))
    q=q.cut(box(-39.1,39.1,-20,20,D-1,31))      # flat towards the cell holder, 0.6 free
    k=k.union(q.intersect(o))
k=k.union(box(-12.6,-10.6,9.8,16,D,36.5).intersect(o))          # stopp for laddmodulen
for x,y in SC: k=k.cut(ihole(x,y,D,29))
k=k.cut(W('YZ',origin=(-50,11.2,28.4)).rect(7,12.6).extrude(8).edges('|X').fillet(2.5))   # USB-C bak
k=k.cut(box(43,50,-9.5,-4.5,D-1,D+4.5))                          # kabel fram
bolt=[(1,37),(-6,27.2),(-.8,27.2),(-2,20.9),(6,31),(.8,31),(3.6,37)]
for s in(1,-1):
    k=k.cut(W('XZ',origin=(0,s*17+ (1.0 if s>0 else 1.0),0)).polyline([(a,b) for a,b in bolt]).close().extrude(2))
    for x in(-32,-19,19,32): k=k.cut(box(x-.6,x+.6,s*17-.6,s*17+.6,D-1,37))
yi=11.5
wv=cyly(0,0,8,yi,yi+3).faces('<Y or >Y').edges().chamfer(.4).union(cyly(0,0,3.8,yi+2.9,16.1).faces('>Y').edges().fillet(.9)).cut(cyly(0,0,1.5+HC/2,yi-1,15.15))   # 3 mm axle, same extra size as the loco wheels
wv=wv.cut(mouth(yi,1.5+HC/2,1.5+HC/2))   # chamfer for the axle, this side is printed on the bed
for i in range(5):
    a=math.radians(90+72*i); wv=wv.cut(cyly(5.4*math.cos(a),5.4*math.sin(a),1.1,yi+1.8,20))
st=box(-7,7,-4,4,0,3).union(cylz(7,0,4,0,3)).union(cylz(-7,0,4,0,3)).cut(cylz(7,0,1.75,-1,4)).cut(cylz(-7,0,1.75,-1,4)).faces('<Z or >Z').edges('%LINE').chamfer(.3)
mv=lambda s,x=0,y=0,z=0: s.translate(V(x,y,z+GB))      # the wagon stands on the same groove bottom as the loco
PV={'vagn_chassi':mv(c.val(),XV),'vagn_kaross':mv(k.val(),XV),'dragstang':mv(st.val(),-31,0,19.25)}
j=0
for x in(AX,-AX):
    for r in(0,180): j+=1; PV[f'vagnshjul{j}']=mv(wv.val().rotate(V(0,0,0),V(0,0,1),r),x+XV,0,ZW)
hy=-1.6
hall=box(-38.5,38.5,-10.75,10.75,0,15).cut(box(-37,37,-9.4,9.4,1.5,20)).val()
CV={'hallare':mv(hall,XV,hy,D+.8),'cell18650':mv(cylx(0,0,9.3,-32.6,32.6).val(),XV,hy,D+.8+1.6+9.3),
 'laddmodul':mv(box(-41.5,-13,12.6,14.2,19.7,37.2).union(box(-43.4,-36,9.4,12.7,23.9,32.9)).union(box(-34,-16,10.4,12.7,22,35)).val(),XV),
 'skruv_kaross':mv(cq.Compound.makeCompound([bscrew(x,y,D-2) for x,y in SC]),XV),'insatser':mv(cq.Compound.makeCompound([insert(x,y,D) for x,y in SC]),XV),
 'axel1':mv(cyly(0,0,1.5,-15,15).val(),XV+AX,0,ZW),'axel2':mv(cyly(0,0,1.5,-15,15).val(),XV-AX,0,ZW)}
if __name__=='__main__':
    for n,s in PV.items(): b=s.BoundingBox(); print(n,s.isValid(),len(s.Solids()),round(s.Volume()/1000,1),[round(v,1) for v in(b.xmin-XV,b.xmax-XV,b.ymin,b.ymax,b.zmin,b.zmax)])
    A={**PV,**CV,**{q:P[q] for q in('chassi','kaross')}}
    for a,b in itertools.combinations(A,2):
        v=A[a].intersect(A[b]).Volume()
        if v>.02: print('KROCK',a,b,round(v,2))
    for q in CV: print('spel',q,{p:round(CV[q].distance(PV[p]),2) for p in('vagn_chassi','vagn_kaross')})
    import trimesh
    O=V(0,0,0)
    prt={'vagn_chassi':c.val().rotate(O,V(1,0,0),180),'vagn_kaross':k.val(),'vagn_hjul_4st':wv.val().rotate(O,V(1,0,0),90),'dragstang':st.val()}
    for n,s in prt.items():
        s=s.translate(V(0,0,-s.BoundingBox().zmin)); cq.exporters.export(W(s),f'{CAD}/stl/{n}.stl',tolerance=.03,angularTolerance=.15); cq.exporters.export(W(s),f'{CAD}/step/{n}.step')
        m=trimesh.load(f'{CAD}/stl/{n}.stl'); print(n,'tät',m.is_watertight,m.extents.round(1))
    asm=cq.Assembly(); G=(1,.78,.1); T_=(.1,.68,.6)
    for n,s in {**P,**C,**PV,**{(q if q not in C else 'vagn_'+q):v for q,v in CV.items()}}.items(): asm.add(W(s),name=n,color=cq.Color(*(T_ if 'kaross' in n else G if n in P or n in PV else (.45,.45,.5))))
    asm.export(CAD+'/step/tag_komplett.step')
