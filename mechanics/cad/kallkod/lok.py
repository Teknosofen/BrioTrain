"""Locomotive: chassis, body, roof, wheels, XIAO support. Run: python lok.py"""
import os, sys
ROOT=os.path.dirname(os.path.abspath(__file__))
CAD=os.path.dirname(ROOT)                       # mechanics/cad: component models in, results out
for d in('step','stl','bilder'): os.makedirs(os.path.join(CAD,d),exist_ok=True)
import cadquery as cq, math, glob, itertools
from cadquery import Workplane as W, Vector as V
U=os.path.join(CAD,'')
L=38.; ZA=12.1          # wheelbase, and axle height in the model
WW=4.0                  # wheel width. Check it with kurva.py: 4.4 would touch the groove in the tightest curve
# Tyres: O-rings, 25 in outer diameter and 3 thick, so 19 in inner diameter
RS=9.7                  # radius of the seat in the wheel: stretches the ring 2 %, so that it grips
TW=1.485                # half the thickness of the ring once it is stretched (1.5 before)
RR=10.6                 # radius of the rim: the seat is 0.9 deep and the ring stands out 2.07
TR=RS+2*TW              # outer radius of the fitted tyre, 12.67
GB=ZA-TR                # height of the groove bottom, -0.57: the loco stands this much higher than z=0
TF=.8                   # free space between the tyres and the deck
SH=3.0                  # motor shaft diameter, measured on the real motor
SF=2.5                  # the same shaft measured across its flat side (D-shaped)
HC=.10                  # how much larger than the shaft the wheel holes are, found by printing hjulprov.py
HM=.8                   # chamfer at the mouth of the wheel holes, against elephant foot on the print bed
HI=2.0                  # how far the wheel hub reaches in towards the chassis from the inside of the wheel. The motor
                        # screws and nuts (about 1.6 high) end 0.8 from it, so 2.5 would leave only 0.3
HR=6.0                  # radius of that inner hub. It turns above the wood between the grooves, which is
                        # TR-3 = 9.67 below the axle, so it must stay smaller than that
SR=SH/2+.2              # radius of the shaft slots in the chassis: 0.2 free all round
D0,D1=25.,27.           # underside and top of the deck
# The bodies of loco and wagon are held by M3 screws from below, in heat-set inserts in posts in the body
IL,IR=6.0,1.95          # insert length, and radius of its hole, found by printing insatsprov.py (insert is 4 mm)
PR=3.5                  # radius of the posts, which leaves 1.55 of plastic around the insert
BL=8.0                  # screw length: 2 of deck + 6 of insert
def box(x0,x1,y0,y1,z0,z1): return W().box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cylz(x,y,r,z0,z1): return W('XY',origin=(x,y,z0)).circle(r).extrude(z1-z0)
def cyly(x,z,r,y0,y1): return W('XZ',origin=(x,y0,z)).circle(r).extrude(-(y1-y0))
def cylx(y,z,r,x0,x1): return W('YZ',origin=(x0,y,z)).circle(r).extrude(x1-x0)
def flare(x0,x1,y0,y1,z,c,up=1):
    # Tool for chamfering the mouth of a rectangular opening in a face at height z.
    # It is c wider on every side at the face and narrows to the opening's own size c into the part.
    # up=1: the part is below the face (chassis deck), up=-1: the part is above it (body underside).
    # Both faces lie on the print bed, where squashed first layers would narrow the opening.
    e=.2  # start slightly outside the face for a clean cut
    dx,dy=x1-x0,y1-y0
    return W('XY',origin=((x0+x1)/2,(y0+y1)/2,z+up*e)).rect(dx+2*(c+e),dy+2*(c+e)).workplane(offset=-up*(c+e)).rect(dx,dy).loft(ruled=True)
def ihole(x,y,z,top,r=IR):
    # Hole for an insert, from the body's underside at z. The insert goes in from there and ends flush.
    # Chamfer at the mouth to centre it, 0.5 extra depth for melted plastic, then free space for the screw end.
    h=cylz(x,y,r,z-1,z+IL+.5).union(cylz(x,y,1.65,z,top))
    return h.union(W('XY',origin=(x,y,z-.2)).circle(r+.6).workplane(offset=.6).circle(r).loft())
def bscrew(x,y,z):      # M3 socket head screw, head 5.5 x 3, from below against the deck's underside at z
    return cylz(x,y,1.5,z,z+BL).union(cylz(x,y,2.75,z-3,z)).val()
def insert(x,y,z):      # drawn with the diameter of its hole; the knurls melt 0.05 into the plastic
    return cylz(x,y,IR,z,z+IL).cut(cylz(x,y,1.5,z-1,z+IL+1)).val()
def flarec(x,y,r,z,c):  # the same for a round hole in the deck
    return W('XY',origin=(x,y,z+.2)).circle(r+c+.2).workplane(offset=-(c+.2)).circle(r).loft()
# ---------- komponenter ----------
def load(p):
    w=cq.importers.importStep((glob.glob(U+p) or sys.exit(f'Missing component file in mechanics/cad: {p}'))[0]); return cq.Compound.makeCompound(w.solids().vals())
def T(s,X,Z,t):  # X,Z = bilden av lokala x- och z-axeln; t=translation
    return s.located(cq.Location(cq.Plane(origin=t,xDir=X,normal=Z)))
mot=load('*MotorBody.step')
# The motor model has a 2.5 shaft (local x -15..15 at z=13.75). Replace it with one of the real diameter.
isshaft=lambda s:(lambda b:b.xlen>29 and b.ylen<3)(s.BoundingBox())
rest=[s for s in mot.Solids() if not isshaft(s)]; assert len(rest)==len(mot.Solids())-1
sft=cylx(0,13.75,SH/2,-15,15)
for a,b in((-16,-6),(6,16)): sft=sft.cut(box(a,b,SF-SH/2,3,10,17))   # the flat, towards local +y, at both ends
mot=cq.Compound.makeCompound(rest+[sft.val()])
C={}
C['motor_fram']=T(mot,(0,1,0),(1,0,0),(L-13.75,0,ZA))
C['motor_bak']=T(mot,(0,1,0),(0,0,-1),(0,0,ZA+13.75))
# Motor screws, M2: two through each gearbox, head on the left (+Y) and nut on the right (-Y).
# MB is the bottom of the pockets in the chassis walls. ML is the length after cutting an M2 x 16:
# uncut it would reach the wheel hub, and an M2 x 14 only gets half way through the nut.
MSC={'fram':((L+2.25,ZA-4),(L+2.25,ZA+4)),'bak':((-4,ZA-2.25),(4,ZA-2.25))}   # x,z of the screws
MB,ML=6.6,15.
def hexy(x,z,af,y0,y1): return W('XZ',origin=(x,y0,z)).polygon(6,af/math.cos(math.pi/6)).extrude(-(y1-y0))
for n,q in MSC.items():
    s=[]
    for x,z in q:
        s.append(cyly(x,z,1,MB-ML,MB).union(cyly(x,z,2,MB,MB+1.6)).val())       # pan head, 4 x 1.6
        s.append(hexy(x,z,4,-MB-1.6,-MB).cut(cyly(x,z,1,-MB-2,-MB+1)).val())   # nut, 4 across flats, 1.6 high
    C['skruv_'+n]=cq.Compound.makeCompound(s)
# XIAO ESP32-C3: USB to the rear, component side towards the motor (-Y). The buttons and the
# antenna connector are on the short edge opposite the USB port, so they end up at the front.
# Board: x -15.27..5.68, y 11.99..12.9, z 27.8..45.58.
C['xiao']=T(load('*XIAO*ESP32C3.step'),(-1,0,0),(0,-1,0),(69.18,12.8,54.47))
# DRV8833 module, red 16-pin type. Size measured in a photo, +-0.5, so the holder has extra play.
# It stands on the deck with the component side towards the motor (+Y), inputs up and VM lower front.
# The two upper corner holes are then NC and GND, which need no solder and can pass the grooves.
DW,DH,DT=20.5,17.7,1.6                                   # width, height, thickness (thickness assumed)
DG0,DG1=-13.75,7.45                                      # bottoms of the two grooves in x
DX,DY,DZ=(DG0+DG1)/2,-12.9,D1+.3                         # centre in x, back of the board, lower edge
drv=box(DX-DW/2,DX+DW/2,DY,DY+DT,DZ,DZ+DH)
for i in range(8):
    for h in(1.23,DH-1.23): drv=drv.cut(cyly(DX+(i-3.5)*2.54,DZ+h,.5,DY-1,DY+DT+1))
drv=drv.union(box(DX-3.4,DX+1.6,DY+DT-.01,DY+DT+1.2,DZ+6.6,DZ+11))              # the chip
drv=drv.union(box(DX+DW/2-4,DX+DW/2-.7,DY+DT-.01,DY+DT+2,DZ+5.1,DZ+11.4))       # yellow capacitor near the VM end
C['drv8833']=drv.val()
# Power switch S1, SMTS-102: body 8 x 5 x 7, in the rear cab wall. Thread, lever and lugs are approximate.
SY,SZ=-.5,43.4
C['s1']=(box(-16.98,-10,SY-4,SY+4,SZ-2.5,SZ+2.5).union(cylx(SY,SZ,2.45,-22,-16.9)).union(cylx(SY,SZ,1.2,-31,-21.9))
  .union(box(-10.1,-6,SY-3.2,SY+3.2,SZ-1,SZ+1))).val()
# Capacitor C1, 470 uF, 8 x 11.5: lies across the deck and rests in the front pocket, which fits it
C['c1']=cyly(48.75,D1-1.4+4.02,4,-5.75,5.75).val()
xled=56.4; zled=34.
C['led']=(cylx(0,zled,2.9,xled-1,xled).union(cylx(0,zled,2.5,xled,xled+5.2)).union(W('XY').sphere(2.5).translate((xled+5.2,0,zled)))).val()
# ---------- outside of the body ----------
# Made before the chassis, because the deck of the chassis gets the same outline
def arch(r,zc,x0,x1,z0=D1): return W('YZ',origin=(x0,0,0)).moveTo(-r,z0).lineTo(-r,zc).threePointArc((0,zc+r),(r,zc)).lineTo(r,z0).close().extrude(x1-x0)
ZC=30.3; ZT=48.5
out=arch(16.2,ZC,5,62).faces('>X').edges('not <Z').fillet(1.5)
for x in(17,38): out=out.union(arch(16.8,ZC,x,x+3))
# the dome sits just in front of the roof, which reaches out over the boiler
out=out.union(cylz(30,0,5,44,48).faces('>Z').edges().fillet(2))
out=out.union(cylz(48,0,4,44,48.2)).union(W('XY',origin=(48,0,46.7)).circle(4).workplane(offset=1.8).circle(5.5).loft()).union(cylz(48,0,5.5,48.5,50.3).faces('>Z').edges().fillet(.6))
out=out.union(box(-19,9.5,-17,17,D1,ZT).edges('|Z').fillet(3))
def deck(body,z0,z1):
    # A plate from z0 to z1 with exactly the outline of the body's underside, so that the two meet edge to edge
    f=body.faces('<Z').vals(); assert len(f)==1
    return W(cq.Solid.extrudeLinear(f[0].outerWire(),[],V(0,0,z0-z1))).translate((0,0,z1-f[0].Center().z))
# ---------- chassi ----------
SCR=[(-13.8,0),(55.5,9.5),(55.5,-9.5)]
C['skruv_kaross']=cq.Compound.makeCompound([bscrew(x,y,D0) for x,y in SCR])
C['insatser']=cq.Compound.makeCompound([insert(x,y,D1) for x,y in SCR])
ch=deck(out,D0,D1)
ch=ch.union(box(-8.6,L+6.6,-7.6,7.6,4.8,D0+.5).edges('|Z').fillet(1.5).faces('<Z').edges().chamfer(.6))
# The nose continues the front of the body downwards: same width and corners as the boiler
ch=ch.union(box(53.5,62,-16.2,16.2,10,D0+.5).edges('|Z and >X').fillet(1.5).faces('<Z').edges('>X').chamfer(1.2))   # smaller than the corner radius, or the mesh gets holes
ch=ch.union(box(-18.5,-13.6,-15,15,15,D0+.5).edges('|Z and <X').fillet(3))
for s in(1,-1):
    ch=ch.union(box(14,24,min(s*7,s*16.2),max(s*7,s*16.2),9,D0+.5).edges('|Z').edges('>Y' if s>0 else '<Y').fillet(2))
    ch=ch.union(cylx(s*10,18.5,2.6,61,64.5)).union(cylx(s*10,18.5,4,63.8,66).faces('>X').edges().fillet(1))
ch=ch.union(box(-29,-18,-6,6,22.5,D1).edges('|Z and <X').fillet(5.5)).cut(cylz(-24,0,1.7,20,30))
ch=ch.cut(box(7,L+4.6,-5.2,5.2,5.95,30)).cut(box(-6.3,7.01,-5.2,5.2,7.75,30)).cut(box(6.6,10,-10,10,D0-.01,30))
# The axle slots end 0.3 outside the shaft ends. Beside the boiler that leaves an edge of 0.9 on the deck
SE=15.3
for x in(0,L): ch=ch.cut(box(x-SR,x+SR,-SE,SE,ZA,30)).cut(cyly(x,ZA,SR,-SE,SE))
for x,z in MSC['fram']+MSC['bak']:
    ch=ch.cut(cyly(x,z,1.1,-9,9)).cut(cyly(x,z,2.15,MB,9)).cut(hexy(x,z,4.2,-MB-3,-MB))
for x,y in SCR: ch=ch.cut(cylz(x,y,1.65,20,30)).cut(cylz(x,y,3.2,0,D0))
# Hollows in the underside of the deck above the tyres, at most 0.57 deep. They end at the same
# width as the axle slots, so that the outer edge of the deck keeps its full thickness.
for x in(0,L):
    for s in(1,-1): ch=ch.cut(cyly(x,ZA,TR+TF,min(s*10.6,s*SE),max(s*10.6,s*SE)).intersect(box(x-9,x+9,-20,20,D0-1,D1)))
# Pockets in the deck: the front one holds C1,
# the rear one gives solder space under a boost board, if one is added
for a,b in((8.2,14.5),(45.5,52)): ch=ch.cut(box(a,b,-11.2,11.2,D1-1.4,30))
# Groove for xiao_stod. The bar between its two ends lies flush with the deck, so there is
# still 0.8 free under the board for solder on its edge.
SB=1.0                                                   # groove depth
GR=(-17.0,7.15,10.15,14.35)                              # groove x0,x1,y0,y1
ch=ch.cut(box(*GR,D1-SB,30))
# Chamfers around the motors and axles, and smaller ones on the other openings in the deck. The
# chassis is printed with the deck on the bed, so an elephant foot would narrow them right here.
CF=.8
for a in((7,L+4.6,-5.2,5.2),(-6.3,7.01,-5.2,5.2),(6.6,10,-10,10)): ch=ch.cut(flare(*a,D1,CF))
# Only 0.3 at the ends of the axle slots, to keep the edge there
for x in(0,L): ch=ch.cut(flare(x-SR,x+SR,-SE-.3+CF,SE+.3-CF,D1,CF))
for a in((8.2,14.5,-11.2,11.2),(45.5,52,-11.2,11.2),GR): ch=ch.cut(flare(*a,D1,.4))
for x,y,q in[(a,b,1.65) for a,b in SCR]+[(-24,0,1.7)]: ch=ch.cut(flarec(x,y,q,D1,.4))
# Lower XIAO support, one part glued into the groove. The rear end grips the board corner below the
# USB port. The front end is only a lip in front of the board, below the lower button. The body cannot
# have that lip: the buttons reach 0.2 from the board edge and must pass when the board is pushed up.
YP=11.75                                                 # front side of the board groove
stod=box(-16.85,7.0,10.3,14.2,D1-SB+.1,D1-.05)
stod=stod.union(box(-16.85,-14.3,10.3,14.2,D1-.1,31.3).cut(box(-15.42,-14,YP,13.05,27.55,33)))
stod=stod.union(box(4.5,7.0,10.3,YP,D1-.1,30.4))
# ---------- kaross ----------
inn=arch(14,ZC,5,59.5,D1-1).union(box(-17,7.5,-15.4,15.4,D1-1,ZT+1).edges('|Z').fillet(1))
bd=out.cut(inn)
# DRV8833 holder: two posts with a groove for the short edges of the board, which is pushed up from below.
# The long edges must stay free, because the solder holes sit right at them.
GZ=D1+18.5                                               # top of the grooves, stops the board
add=box(-17.2,DG0+1.55,-15.7,-9.8,D1,47.9).union(box(5.9,7.9,-15.7,-9.9,D1,30.3)).union(box(5.9,9.4,-15.7,-9.9,30.2,47.9))
add=add.cut(box(DG0,DG1,-13.05,-11.15,D1-1,GZ))
# The front lips start above the lowest holes, and at the VM end also above the yellow capacitor
add=add.cut(box(DG0,DG0+2,-11.2,-9,D1-1,31)).cut(box(5,DG1,-11.2,-9,D1-1,39.8))
# Behind the lowest holes the posts are cut away too: the VM cable is soldered through there
add=add.cut(box(DG0,DG0+1.7,-15.4,-13,D1-1,31)).cut(box(5,DG1,-15.4,-13,D1-1,31))
xf=box(4.5,8.2,11.3,15.7,D1,47.1).union(box(4.5,9.4,10.3,15.7,34.5,47.1))
# Front of the XIAO: groove for the board edge, and a free channel for the buttons and the antenna
# plug, which pass here when the board is pushed up. Only the top corner, above the upper button
# (which ends at z=42.63), has a lip in front. The lower corner is held by xiao_stod.
xf=xf.cut(box(4,5.9,YP,13.05,D1-1,46)).cut(box(4,7.25,8,YP+.01,D1-1,43.0))
# Rear upper L support, clear of the charge LED beside the USB port
xb=box(-17.2,-14.3,10.3,15.7,42.0,47.1).cut(box(-15.42,-14,YP,13.05,41,45.9)).cut(box(-15.42,-14,9,YP+.01,41,43.65))
add=add.union(xf).union(xb)
for x,y in SCR: add=add.union(cylz(x,y,PR,D1,38))
add=add.union(box(-17.5,-13.8,-PR,PR,D1,38))
for s in(1,-1): add=add.union(box(55.5,60,min(s*8,s*12.7),max(s*8,s*12.7),D1,38))
add=add.union(cylx(0,zled,4.6,xled,60))
add=add.intersect(out)
bd=bd.union(add)
for x,y in SCR: bd=bd.cut(ihole(x,y,D1,37))
bd=bd.cut(cylx(0,zled,2.65,50,65))
# Chamfers where the two boards are pushed in: this side is on the print bed too
bd=bd.cut(flare(DG0,DG1,-13.05,-11.15,D1,.5,-1)).cut(flare(4.4,5.9,YP,13.05,D1,.5,-1))
usb=cq.Workplane('YZ',origin=(-25,10.2,36.7)).rect(7,12.6).extrude(9.5-1.5+0.0).edges('|X').fillet(2.5)
bd=bd.cut(usb.translate((0,0,0)))
bd=bd.cut(box(-25,-16.9,-9.5,-4.5,D1-1,31.5))
bd=bd.cut(cylx(SY,SZ,2.6,-25,-16.9))                      # hole for the power switch
for s in(1,-1):
    bd=bd.cut(box(-13,4,s*17-.6,s*17+.6,34,44).edges('|Y').fillet(2.5))
    bd=bd.cut(cylx(s*6.4,40.6,2.7,60.7,65))
sm=W('YZ',origin=(60.7,0,37.5)).circle(9.4).circle(7.6).extrude(3).intersect(box(60,65,-20,20,20,33.2))
bd=bd.cut(sm)
# ---------- tak & hjul ----------
# The roof holds the antenna supplied with the XIAO ESP32-C3: a flexible one, 40 x 20 x 0.2, stuck flat
# to the ceiling of a pocket. It is longer than the cab, so the roof reaches out over the boiler.
RT=3.4                                                   # roof thickness
AX0,AX1,AY=-18.9,21.6,10.3                               # antenna pocket: x from, x to, half width
AZ=ZT+RT-1.2                                             # ceiling of the pocket
AM=5.4                                                   # open from below up to this x, a closed slot in front of it
tk=box(-21,23.2,-18,18,ZT,ZT+RT).edges('|Z').fillet(4).faces('>Z').edges().fillet(1.8)
lip=box(-16.8,7.3,-15.2,15.2,ZT-1.2,ZT+.1).edges('|Z').fillet(1).cut(box(-15.4,5.9,-13.4,13.4,ZT-2,ZT))
lip=lip.cut(box(-20,9,-16,-9.6,40,ZT)).cut(box(5,9,-16,-9.6,40,ZT)).cut(box(4,9,10,16,40,ZT)).cut(box(-20,-14,10,16,40,ZT))
tk=tk.union(lip)
tk=tk.cut(box(AX0,AM,-AY,AY,40,AZ)).cut(box(AM-.1,AX1,-AY,AY,ZT+1.0,AZ))
# Antenna and its solder joint (up to 1.8 high, about 14 from one end). That end goes to the rear.
C['antenn']=box(AX0+.25,AX0+40.25,-10,10,AZ-.25,AZ-.05).union(box(AX0+12,AX0+18,-3,3,AZ-1.8,AZ-.2)).val()
def dhole(y0,y1,c):
    # D-shaped shaft hole along y, c larger than the shaft in both directions, flat side towards +z
    r=(SH+c)/2; return cyly(0,0,r,y0,y1).cut(box(-3,3,y0-1,y1+1,SF-SH/2+c/2,4))
def mouth(y,r0,r1):
    # 45 degree cone for the hole mouth at y: HM wider than the hole radius r0 at the face, narrowing to r1.
    # For the D-shaped hole r1 is the distance to the flat, so that the whole edge gets a chamfer.
    # It starts e outside the face for a clean cut.
    e=.2; a=r0+HM+e; return W(cq.Solid.makeCone(a,r1,a-r1,V(0,y-e,0),V(0,1,0)))
yi=13-WW/2                                               # inside of the wheel
yh=yi-HI                                                 # inside of the hub, lies on the print bed
def wheel():
    w=cyly(0,0,RR,yi,yi+WW).faces('<Y or >Y').edges().chamfer(.2)
    w=w.union(cyly(0,0,4.4,yi+WW-.1,16.1).faces('>Y').edges().fillet(.9))
    # Inner hub: a longer grip on the shaft, without making the running surface wider
    w=w.union(cyly(0,0,HR,yh,yi+.5).faces('<Y').edges().chamfer(.4))
    # D-shaped hole for a press fit, with a chamfered mouth
    w=w.cut(dhole(yh-1,15.15,HC)).cut(mouth(yh,(SH+HC)/2,SF-SH/2+HC/2))
    # Seat for the tyre: flat bottom and 45 degree sides, which print well without support. The bottom is just
    # wide enough for the round ring to rest on it and on both sides at once.
    f=TW*math.tan(math.pi/8); o=RR+1-RS
    w=w.cut(W('XY').polyline([(RS,13-f),(RS+o,13-f-o),(RS+o,13+f+o),(RS,13+f)]).close().revolve(360,(0,0,0),(0,1,0)))
    for i in range(5):
        a=math.radians(90+72*i); w=w.cut(cyly(6.7*math.cos(a),6.7*math.sin(a),1.9,yi+WW-1.4,20))
    return w
wh=wheel()
C['dack']=cq.Compound.makeCompound([cq.Solid.makeTorus(RS+TW,TW,V(x,s*13,ZA),V(0,1,0)) for x in(0,L) for s in(1,-1)])   # tyres
P={'chassi':ch.val(),'kaross':bd.val(),'tak':tk.val(),'xiao_stod':stod.val()}
i=0
for x in(0,L):
    for r in(0,180):
        i+=1; P[f'hjul{i}']=wh.val().rotate(V(0,0,0),V(0,0,1),r).rotate(V(0,0,0),V(0,1,0),0 if x else 90).translate(V(x,0,ZA)) # the rear motor stands up, so its flat faces +x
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
    asm.export(CAD+'/step/lok_komplett.step')
    prt={'chassi':P['chassi'].rotate(V(0,0,0),V(1,0,0),180),'kaross':P['kaross'],'tak':P['tak'].rotate(V(0,0,0),V(1,0,0),180),'xiao_stod':P['xiao_stod'],'hjul_4st':wh.val().rotate(V(0,0,0),V(1,0,0),90)}
    for k,s in prt.items():
        s=s.translate(V(0,0,-s.BoundingBox().zmin)); cq.exporters.export(W(s),f'{CAD}/stl/{k}.stl',tolerance=.03,angularTolerance=.15)
        cq.exporters.export(W(s),f'{CAD}/step/{k}.step')
    import trimesh
    for k in prt: m=trimesh.load(f'{CAD}/stl/{k}.stl'); print(k,'tät',m.is_watertight,m.extents.round(1))
