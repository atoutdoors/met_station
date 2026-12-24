# Rev K electronics-box mast clamp: one split collar on the mast with a flat plate (1.5 in) the box screws to.
# Needs: pip install trimesh manifold3d numpy.  Mast axis = Z, box side = +X.
# Print standing upright (mast axis up) with a brim. VERIFY values marked (verify) before printing.
import math, trimesh
from trimesh.boolean import union, difference

mast_od   = 20.0    # measured mast diameter (verify)
plate_h   = 38.1    # 1.5 in plate, same height as the collar
plate_w   = 56.0    # plate width
plate_t   = 6.0
hole_dy   = 40.0    # screw spacing across the box width (verify against the inside of your box)
hole_dz   = 20.0    # screw spacing along the box length (verify)
collar_h  = plate_h
collar_od = mast_od + 10
bore      = mast_od + 0.4
slit      = 1.5
bolt_d, nut_af = 3.4, 5.5   # M3 rod clearance and nut flats: 3 mm threaded rod + a nut each side
hexd = (nut_af+0.2)*2/math.sqrt(3)
screw_d   = 3.4     # M3 clearance for the box screws
nut_t     = 2.6
plate_x   = collar_od/2 + 2.0             # back of the plate; leaves room for screw tips

def box(x0,x1,y0,y1,z0,z1):
    m=trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def cz(x,y,d,h,z0=0,sec=96):
    m=trimesh.creation.cylinder(radius=d/2,height=h,sections=sec); m.apply_translation([x,y,z0+h/2]); return m
def ca(axis,a,b,d,t0,t1,sec=48):
    m=trimesh.creation.cylinder(radius=d/2,height=t1-t0,sections=sec)
    r=trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0] if axis=='y' else [0,1,0]); m.apply_transform(r)
    m.apply_translation(([a,(t0+t1)/2,b] if axis=='y' else [(t0+t1)/2,a,b])); return m
def hexp(axis_x0,y,z,af,t):
    m=trimesh.creation.cylinder(radius=(af+0.2)/math.sqrt(3),height=t,sections=6)
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[0,1,0])); m.apply_translation([axis_x0+t/2,y,z]); return m

zs=[0]
parts=[box(plate_x,plate_x+plate_t,-plate_w/2,plate_w/2,0,plate_h)]
for z0 in zs:
    parts+=[cz(0,0,collar_od,collar_h,z0),
            box(collar_od/2-2,plate_x+1,-15,15,z0,z0+collar_h),
            box(-collar_od/2-5,-bore/2-1,-8,8,z0,z0+collar_h)]
m=union(parts,engine='manifold')
cuts=[]
bx=-collar_od/2+0.7
for z0 in zs:
    zc=z0+collar_h/2
    cuts+=[cz(0,0,bore,collar_h+2,z0-1), box(-collar_od/2-6,-bore/2+0.5,-slit/2,slit/2,z0-1,z0+collar_h+1),
           ca('y',bx,zc,bolt_d,-9,9), ca('y',bx,zc,hexd,-9,-5.5,6), ca('y',bx,zc,hexd,5.5,9,6)]
zm=plate_h/2
for sy in (-1,1):
    for sz in (-1,1):
        y,z=sy*hole_dy/2, zm+sz*hole_dz/2
        cuts+=[ca('x',y,z,screw_d,plate_x-1,plate_x+plate_t+1), hexp(plate_x-0.1,y,z,nut_af,nut_t+0.1)]
m=difference([m]+cuts,engine='manifold')
print('watertight',m.is_watertight,'bodies',len(m.split()),'bounds',m.bounds.round(1).tolist())
m.export('box_mast_clamp_revK.stl')
