"""Locomotive: chassis, body, roof, wheels, XIAO support. Run: python lok.py"""
import os, sys
ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(ROOT,'out'); os.makedirs(OUT,exist_ok=True)
import cadquery as cq, math, glob, itertools
from cadquery import Workplane as W, Vector as V
U=os.path.join(ROOT,'components','')
L=38.; ZA=12.1          # axelavstånd, axelhöjd över spårbotten
WW=3.0                  # hjulbredd
def box(x0,x1,y0,y1,z0,z1): return W().box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cylz(x,y,r,z0,z1): return W('XY',origin=(x,y,z0)).circle(r).extrude(z1-z0)
def cyly(x,z,r,y0,y1): return W('XZ',origin=(x,y0,z)).circle(r).extrude(-(y1-y0))
def cylx(y,z,r,x0,x1): return W('YZ',origin=(x0,y,z)).circle(r).extrude(x1-x0)
# ---------- komponenter ----------
def load(p):
    w=cq.importers.importStep((glob.glob(U+p) or sys.exit(f'Missing component file: components/{p}'))[0]); return cq.Compound.makeCompound(w.solids().vals())
def T(s,X,Z,t):  # X,Z = bilden av lokala x- och z-axeln; t=translation
    return s.located(cq.Location(cq.Plane(origin=t,xDir=X,normal=Z)))
mot=load('*MotorBody.step')
C={}
C['motor_fram']=T(mot,(0,1,0),(1,0,0),(L-13.75,0,ZA))
C['motor_bak']=T(mot,(0,1,0),(0,0,-1),(0,0,ZA+13.75))
C['boost']=T(load('*DCDCBoost.step'),(1,0,0),(0,-1,0),(30,0,29.5))
C['xiao']=T(load('*XIAO*.step'),(-1,0,0),(0,0,1),(-2.99,12.65,42.8))
C['drv8871']=T(load('*DRV8871*.step'),(0,0,1),(0,1,0),(-4.8,-12.1,37.6))
xled=56.4; zled=34.
C['led']=(cylx(0,zled,2.9,xled-1,xled).union(cylx(0,zled,2.5,xled,xled+5.2)).union(W('XY').sphere(2.5).translate((xled+5.2,0,zled)))).val()
# ---------- chassi ----------
D0,D1=25.,27.
SCR=[(-13.8,0),(55.5,9.5),(55.5,-9.5)]
ch=box(-19,63,-17,17,D0,D1).edges('|Z').fillet(4)
ch=ch.union(box(-8.6,L+6.6,-7.6,7.6,4.8,D0+.5).edges('|Z').fillet(1.5).faces('<Z').edges().chamfer(.6))
ch=ch.union(box(53.5,62.5,-16,16,10,D0+.5).edges('|Z and >X').fillet(4).faces('<Z').edges('>X').chamfer(1.5))
ch=ch.union(box(-18.5,-13.6,-15,15,15,D0+.5).edges('|Z and <X').fillet(3))
for s in(1,-1):
    ch=ch.union(box(14,24,min(s*7,s*16.3),max(s*7,s*16.3),9,D0+.5).edges('|Z').edges('>Y' if s>0 else '<Y').fillet(2))
    ch=ch.union(cylx(s*10,18.5,2.6,62,64.5)).union(cylx(s*10,18.5,4,63.8,66).faces('>X').edges().fillet(1))
ch=ch.union(box(-29,-18,-6,6,22.5,D1).edges('|Z and <X').fillet(5.5)).cut(cylz(-24,0,1.7,20,30))
ch=ch.cut(box(7,L+4.6,-5.2,5.2,5.95,30)).cut(box(-6.3,7.01,-5.2,5.2,7.75,30)).cut(box(6.6,10,-10,10,D0-.01,30))
for x in(0,L): ch=ch.cut(box(x-1.45,x+1.45,-15.4,15.4,ZA,30)).cut(cyly(x,ZA,1.45,-15.4,15.4))
for x,z in((L+2.25,ZA-4),(L+2.25,ZA+4),(-4,ZA-2.25),(4,ZA-2.25)):
    ch=ch.cut(cyly(x,z,1.1,-9,9)).cut(cyly(x,z,2.15,6.6,9)).cut(W('XZ',origin=(x,-6.6,z)).polygon(6,4.2/math.cos(math.pi/6)).extrude(3))
for x,y in SCR: ch=ch.cut(cylz(x,y,1.65,20,30)).cut(cylz(x,y,3.2,0,D0))
# fickor for lodningar under boost-kortets kortandar + tappal for nedre L-stodet
for a,b in((8.2,14.5),(45.5,52)): ch=ch.cut(box(a,b,-11.2,11.2,D1-1.4,30))
ch=ch.cut(box(-17.0,-14.45,10.65,13.85,21.8,30))
stod=box(-16.85,-14.3,10.3,14.2,D1,31.3).union(box(-16.85,-14.6,10.8,13.7,22,D1+.1)).cut(box(-15.42,-14,11.5,13.05,27.55,33)).cut(box(-15.42,-14,9,11.55,29.75,33))
# ---------- kaross ----------
def arch(r,zc,x0,x1,z0=D1): return W('YZ',origin=(x0,0,0)).moveTo(-r,z0).lineTo(-r,zc).threePointArc((0,zc+r),(r,zc)).lineTo(r,z0).close().extrude(x1-x0)
ZC=30.3; ZT=48.5
out=arch(16.2,ZC,5,62).faces('>X').edges('not <Z').fillet(1.5)
for x in(17,38): out=out.union(arch(16.8,ZC,x,x+3))
out=out.union(cylz(28,0,5,44,48).faces('>Z').edges().fillet(2))
out=out.union(cylz(48,0,4,44,48.2)).union(W('XY',origin=(48,0,46.7)).circle(4).workplane(offset=1.8).circle(5.5).loft()).union(cylz(48,0,5.5,48.5,50.3).faces('>Z').edges().fillet(.6))
out=out.union(box(-19,9.5,-17,17,D1,ZT).edges('|Z').fillet(3))
inn=arch(14,ZC,5,59.5,D1-1).union(box(-17,7.5,-15.4,15.4,D1-1,ZT+1).edges('|Z').fillet(1))
bd=out.cut(inn)
add=box(-17.2,-15.7,-15.7,-9.8,D1,47.9).union(box(5.9,7.9,-15.7,-9.9,D1,30.3)).union(box(5.9,9.4,-15.7,-9.9,30.2,47.9))
add=add.cut(box(-16.98,7.0+.45,-13.05,-11.15,D1-1,49)) # DRV-spar
xf=box(4.5,8.2,11.3,15.7,D1,47.1).union(box(4.5,9.4,10.3,15.7,34.5,47.1))
xf=xf.cut(box(4,5.9,11.5,13.05,D1-1,46)).cut(box(4,5.9,9,11.55,D1-1,34.5)) # XIAO fram
xb=box(-17.2,-14.3,10.3,15.7,42.0,47.1).cut(box(-15.42,-14,11.5,13.05,41,45.9)).cut(box(-15.42,-14,9,11.55,41,43.65)) # ovre L-stod, fri fran knappen
add=add.union(xf).union(xb)
for x,y in SCR: add=add.union(cylz(x,y,3.2,D1,38))
add=add.union(box(-17.5,-13.8,-3.2,3.2,D1,38))
for s in(1,-1): add=add.union(box(55.5,60,min(s*8,s*12.7),max(s*8,s*12.7),D1,38))
add=add.union(cylx(0,zled,4.6,xled,60))
add=add.intersect(out)
bd=bd.union(add)
for x,y in SCR: bd=bd.cut(cylz(x,y,1.25,D1-1,37))
bd=bd.cut(cylx(0,zled,2.65,50,65))
usb=cq.Workplane('YZ',origin=(-25,10.05,36.7)).rect(7,12.6).extrude(9.5-1.5+0.0).edges('|X').fillet(2.5)
bd=bd.cut(usb.translate((0,0,0)))
bd=bd.cut(box(-25,-16.9,-9.5,-4.5,D1-1,31.5))
for s in(1,-1):
    bd=bd.cut(box(-13,4,s*17-.6,s*17+.6,34,44).edges('|Y').fillet(2.5))
    bd=bd.cut(cylx(s*6.4,40.6,2.7,60.7,65))
sm=W('YZ',origin=(60.7,0,37.5)).circle(9.4).circle(7.6).extrude(3).intersect(box(60,65,-20,20,20,33.2))
bd=bd.cut(sm)
# ---------- tak & hjul ----------
tk=box(-21,11.5,-18,18,ZT,ZT+2.4).edges('|Z').fillet(4).faces('>Z').edges().fillet(1.8)
lip=box(-16.8,7.3,-15.2,15.2,ZT-1.2,ZT+.1).edges('|Z').fillet(1).cut(box(-15.4,5.9,-13.4,13.4,ZT-2,ZT))
lip=lip.cut(box(-20,9,-16,-9.6,40,ZT)).cut(box(5,9,-16,-9.6,40,ZT)).cut(box(4,9,10,16,40,ZT)).cut(box(-20,-14,10,16,40,ZT))
tk=tk.union(lip)
yi=13-WW/2
def wheel():
    w=cyly(0,0,11.6,yi,yi+WW).faces('<Y or >Y').edges().chamfer(.35)
    w=w.union(cyly(0,0,4.4,yi+WW-.1,16.1).faces('>Y').edges().fillet(.9))
    w=w.cut(cyly(0,0,1.25,yi-1,15.15)).cut(cyly(0,0,1.6,yi-1,yi+.5))
    w=w.cut(cq.Workplane(cq.Solid.makeTorus(11.1,1.05,V(0,13,0),V(0,1,0))))
    for i in range(5):
        a=math.radians(90+72*i); w=w.cut(cyly(7*math.cos(a),7*math.sin(a),2,yi+WW-1.4,20))
    return w
wh=wheel()
P={'chassi':ch.val(),'kaross':bd.val(),'tak':tk.val(),'xiao_stod':stod.val()}
i=0
for x in(0,L):
    for r in(0,180):
        i+=1; P[f'hjul{i}']=wh.val().rotate(V(0,0,0),V(0,0,1),r).translate(V(x,0,ZA))
if __name__=='__main__':
    for k,s in P.items():
        b=s.BoundingBox(); print(k,s.isValid(),len(s.Solids()),round(s.Volume()/1000,1),'cm3',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
    A={**P,**C}
    for a,b in itertools.combinations(A,2):
        try: v=A[a].intersect(A[b]).Volume()
        except Exception as e: v=str(e)
        if isinstance(v,str) or v>.02: print('KROCK',a,b,v)
    for k in C:
        d={p:round(C[k].distance(P[p]),2) for p in('chassi','kaross','tak','xiao_stod')}; print('spel',k,d)
    asm=cq.Assembly()
    col={'chassi':(1,.78,.1),'kaross':(.1,.68,.6),'tak':(1,.78,.1)}
    for k,s in A.items(): asm.add(cq.Workplane(s),name=k,color=cq.Color(*col.get(k,(1,.78,.1) if 'hjul' in k else (.45,.45,.5))))
    asm.export(OUT+'/lok_komplett.step')
    prt={'chassi':P['chassi'].rotate(V(0,0,0),V(1,0,0),180),'kaross':P['kaross'],'tak':P['tak'].rotate(V(0,0,0),V(1,0,0),180),'xiao_stod':P['xiao_stod'].rotate(V(0,0,0),V(0,1,0),-90),'hjul_4st':wh.val().rotate(V(0,0,0),V(1,0,0),90)}
    for k,s in prt.items():
        s=s.translate(V(0,0,-s.BoundingBox().zmin)); cq.exporters.export(W(s),f'{OUT}/{k}.stl',tolerance=.03,angularTolerance=.15)
        cq.exporters.export(W(s),f'{OUT}/{k}.step')
    import trimesh
    for k in prt: m=trimesh.load(f'{OUT}/{k}.stl'); print(k,'tät',m.is_watertight,m.extents.round(1))
