import numpy as np, trimesh, math
from trimesh.creation import box, cylinder
def bx(sx,sy,sz,cx,cy,z0):
    m=box(extents=[sx,sy,sz]); m.apply_translation([cx,cy,z0+sz/2]); return m
def cz(r,h,cx,cy,z0,sec=64):
    m=cylinder(radius=r,height=h,sections=sec); m.apply_translation([cx,cy,z0+h/2]); return m
def cx_(r,h,cx,cy,z0,sec=48):   # axis along x
    m=cylinder(radius=r,height=h,sections=sec); m.apply_translation([0,0,h/2])
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); m.apply_translation([cx,cy,z0]); return m
def cy_(d,y0,y1,x,z,sec=48):
    m=cylinder(radius=d/2,height=y1-y0,sections=sec); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); m.apply_translation([x,(y0+y1)/2,z]); return m
U=lambda L: trimesh.boolean.union(L,engine='manifold')
D=lambda L: trimesh.boolean.difference(L,engine='manifold')
H=20.0; HH=26.0; CX=35.0; WALL=3.0; FLOOR=5.5; GX=26.0; OL=2*(CX+WALL); OY=28.0; GZ=9.5
CW=22.0            # cavity width (was 19.4)
DECK=19.0          # cavity ceiling; window deck above it
NUT_AF=17.0        # hex pocket across flats (PG7 nuts are ~15; extra room)
HOLE_R=6.4         # 12.8 mm gland hole
# housing in x-long frame (as before, no tabs)
h=bx(OL,OY,HH,0,0,0)
cuts=[bx(2*CX,CW,DECK-FLOOR,0,0,FLOOR), bx(27,19.4,HH-DECK+0.01,0,0,DECK), bx(30,22,2,0,0,HH-1.2)]
hexr=NUT_AF/np.sqrt(3)
for sx in(-1,1):     # glands point straight down through the floor
    cuts.append(cz(HOLE_R,FLOOR+2,sx*GX,0,-1,48))
    n=cylinder(radius=hexr,height=3.5,sections=6)
    n.apply_transform(trimesh.transformations.rotation_matrix(np.pi/6,[0,0,1]))
    n.apply_translation([sx*GX,0,FLOOR-3.5+1.75+0.01]); cuts.append(n)
for sx in(-1,1):
    for sy in(-1,1): cuts.append(cz(0.85,6,sx*16.5,sy*12.5,HH-6,16))
h=D([h]+cuts)
pads=[bx(3,3,14.5-FLOOR,sx*12,sy*8.5,FLOOR) for sx in(-1,1) for sy in(-1,1)]
h=U([h]+pads)
h.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]))   # cable axis -> y
XH=-29.0
h.apply_translation([XH,0,0])
# mast collar at origin, ears on +x, neck to housing
mast_od=20.0; collar_od=30.0; bore=mast_od+0.4; slit=1.5; bolt_d=3.4; nut_af=5.5
hexd=(nut_af+0.2)*2/math.sqrt(3)
parts=[h, cz(collar_od/2,H,0,0,0), bx(5,16,H,-13.5,0,0), bx(collar_od/2+5-(bore/2+1),16,H,(bore/2+1+collar_od/2+5)/2,0,0)]
m=U(parts)
bxp=collar_od/2-0.7
c=[cz(bore/2,H+2,0,0,-1), bx(collar_od/2+6-bore/2+0.5,slit,H+2,(bore/2-0.5+collar_od/2+6)/2,0,-1),
   cy_(bolt_d,-9,9,bxp,H/2), cy_(hexd,-9,-5.5,bxp,H/2,6)]
nut=cylinder(radius=(nut_af+0.2)/math.sqrt(3),height=3.0,sections=6)
nut.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); nut.apply_translation([bxp,7.0,H/2]); c.append(nut)
m=D([m]+c)
m.export('uv_housing_clamp_v4.stl'); print(m.is_watertight,m.bounds.round(1).tolist(),len(m.split()))
