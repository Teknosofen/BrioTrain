"""Renders PNG previews to ../bilder/ (offscreen VTK)."""
from vagn import *
import vtk
from vtk.util import numpy_support as ns
import numpy as np
def poly(s,mv=(0,0,0)):
    v,t=s.tessellate(.04,.12); pd=vtk.vtkPolyData(); p=vtk.vtkPoints(); p.SetData(ns.numpy_to_vtk(np.array([(a.x+mv[0],a.y+mv[1],a.z+mv[2]) for a in v]),deep=1))
    c=vtk.vtkCellArray(); 
    for q in t: c.InsertNextCell(3,q)
    pd.SetPoints(p); pd.SetPolys(c); n=vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(25); n.SplittingOn(); n.Update(); return n.GetOutput()
Y=(1,.74,.08);B=(.08,.68,.6);D_BLACK=(.12,.12,.14)
cc={'chassi':Y,'kaross':B,'tak':Y,'motor_fram':(.72,.72,.75),'motor_bak':(.72,.72,.75),'drv8833':(.85,.12,.15),'s1':(.25,.4,.8),'c1':(.5,.2,.65),'xiao':(.1,.5,.3),'led':(.97,.97,.97),'antenn':(.9,.45,.1),'skruv_fram':(.3,.3,.33),'skruv_bak':(.3,.3,.33),'skruv_kaross':(.3,.3,.33),'insatser':(.85,.62,.2)}
wheels=[k for k in P if 'hjul' in k]
def ring(x,s): return cq.Solid.makeTorus(11.1,1.0,V(x,s*13,ZA),V(0,1,0))
def track():
    t=box(-75,115,-20,20,-9,3)
    for s in(1,-1): t=t.cut(box(-80,120,min(s*10,s*16),max(s*10,s*16),0,4))
    return t.val()
def shot(items,fn,pos,foc,scale,size=(1500,1000),up=(0,0,1)):
    r=vtk.vtkRenderer(); r.SetBackground(.96,.96,.94)
    for s,c,o,mv in items:
        m=vtk.vtkPolyDataMapper(); m.SetInputData(poly(s,mv)); m.ScalarVisibilityOff(); a=vtk.vtkActor(); a.SetMapper(m); p=a.GetProperty(); p.SetColor(*c); p.SetOpacity(o); p.SetAmbient(.3); p.SetDiffuse(.72); p.SetSpecular(.12); p.SetSpecularPower(20); r.AddActor(a)
    r.SetUseDepthPeeling(1); lk=vtk.vtkLightKit(); lk.AddLightsToRenderer(r)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetAlphaBitPlanes(1); w.SetMultiSamples(0); w.SetSize(*size); w.AddRenderer(r)
    ss=vtk.vtkSSAAPass(); 
    ca=r.GetActiveCamera(); ca.SetFocalPoint(*foc); ca.SetPosition(*pos); ca.SetViewUp(*up); ca.ParallelProjectionOn(); ca.SetParallelScale(scale); r.ResetCameraClippingRange(); w.Render()
    f=vtk.vtkWindowToImageFilter(); f.SetInput(w); f.SetScale(1); f.Update(); o=vtk.vtkPNGWriter(); o.SetFileName(fn); o.SetInputConnection(f.GetOutputPort()); o.Write()
z=(0,0,0)
def look(d,cd,o=1,mv=z): return [(s,(B if 'kaross' in n else Y),o,mv) for n,s in d.items()]
tyres=[(ring(x,s),D_BLACK,1,z) for x in(0,L) for s in(1,-1)]
comp=[(C[k],cc[k],1,z) for k in C]
cv={'hallare':(.2,.2,.22),'cell18650':(.85,.3,.55),'laddmodul':(.15,.35,.8),'axel1':(.7,.7,.72),'axel2':(.7,.7,.72),'skruv_kaross':(.3,.3,.33),'insatser':(.85,.62,.2)}
wcomp=[(s,cv[n],1,z) for n,s in CV.items()]
led=[(C['led'],cc['led'],1,z)]
sw=[(C['s1'],cc['s1'],1,z)]
shot(look(P,0)+tyres+led+sw,f'{CAD}/bilder/lok_utsida.png',(200,-150,95),(20,0,22),42)
shot(look(P,0,.25)+tyres+comp,f'{CAD}/bilder/lok_genomskarning.png',(150,-230,110),(20,0,25),40)
shot(look(P,0)+look(PV,0)+tyres+led+sw,f'{CAD}/bilder/tag_utsida.png',(180,-260,130),(-36,0,20),62,(1700,1000))
shot(look(PV,0,.25)+wcomp,f'{CAD}/bilder/vagn_genomskarning.png',(XV-160,230,140),(XV,0,24),42)

# Exploded view of the loco
ex={'tak':(0,0,62),'kaross':(0,0,36),'xiao_stod':(0,0,14)}
exc={'antenn':(0,0,48),'xiao':(0,0,24),'drv8833':(0,0,24),'s1':(-14,0,36),'led':(14,0,36),'c1':(0,0,16),'motor_fram':(0,0,16),'motor_bak':(0,0,22),'insatser':(0,0,25),'skruv_kaross':(0,0,-34)}
# Motor screws beside the raised motors: screws pulled out to the left (+Y), nuts to the right
scr=[(s,cc[k],1,(0,24 if s.BoundingBox().ymax>0 else -24,exc[m][2])) for k,m in(('skruv_fram','motor_fram'),('skruv_bak','motor_bak')) for s in C[k].Solids()]
shot([(s,(B if n=='kaross' else Y),1,ex.get(n,z)) for n,s in P.items()]+tyres+[(C[k],cc[k],1,exc[k]) for k in exc]+scr,f'{CAD}/bilder/lok_sprangskiss.png',(200,-210,150),(20,0,51),75,(1300,1500))
# The cab from above without roof, and the XIAO seen from the motor side (cut at y=5)
red=(.85,.2,.15)
hel={'chassi':Y,'kaross':B,'xiao_stod':red}
shot([(P[k],c,1,z) for k,c in hel.items()]+[(C[k],cc[k],1,z) for k in('xiao','drv8833','s1','motor_bak')],f'{CAD}/bilder/lok_kortplatser.png',(-4,0,200),(-4,0,30),21,(1300,1200),(0,1,0))
cutb=box(-40,30,5,30,15,60).val()
shot([(P[k].intersect(cutb),c,1,z) for k,c in {**hel,'tak':Y}.items()]+[(C['xiao'],cc['xiao'],1,z),(C['antenn'].intersect(cutb),cc['antenn'],1,z)],f'{CAD}/bilder/lok_xiao_sida.png',(-2,-200,38),(-2,0,38),18,(1300,1000))
# The driver holder seen from the motor side (cut at y=-7)
cutd=box(-40,30,-30,-7,15,60).val()
shot([(P[k].intersect(cutd),c,1,z) for k,c in {**hel,'tak':Y}.items() if k!='xiao_stod']+[(C['drv8833'],cc['drv8833'],1,z)],f'{CAD}/bilder/lok_drivkort.png',(-4,200,38),(-4,0,38),18,(1300,1000))
# Roof from below with the antenna pocket
shot([(P['tak'],Y,1,z),(C['antenn'],cc['antenn'],1,z)],f'{CAD}/bilder/lok_tak_antenn.png',(-30,-60,-60),(1,0,50),26,(1300,1000))
