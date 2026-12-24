import numpy as np, trimesh, manifold3d as m3, itertools
from trimesh.transformations import rotation_matrix as RM
P=9.0; T=2.0; TB=5.0; LIP=1.4; L=8.0; RS=25.0; RI=18.0
RL=[30.5,33,35.5,38]; RR=40.5; RB=28.0; RODR=22.0; PH=P-T
XM0=0
def M(me): return m3.Manifold(m3.Mesh(vert_properties=np.array(me.vertices,dtype=np.float32),tri_verts=np.array(me.faces,dtype=np.uint32)))
def T3(m):
    o=m.to_mesh(); return trimesh.Trimesh(np.array(o.vert_properties)[:,:3],np.array(o.tri_verts))
def rev(pts): return m3.Manifold.revolve(m3.CrossSection([[(float(r),float(z)) for r,z in pts][::-1]]),96)
def cyl(r,h,pos,axis='z',sec=48):
    c=trimesh.creation.cylinder(radius=r,height=h,sections=sec)
    if axis=='y': c.apply_transform(RM(np.pi/2,[1,0,0]))
    c.apply_translation(pos); return M(c)
def box(x0,x1,y0,y1,z0,z1):
    b=trimesh.creation.box([x1-x0,y1-y0,z1-z0]); b.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return M(b)
RODS=[(RODR*np.cos(np.radians(a)),RODR*np.sin(np.radians(a))) for a in (0,120,240)]
def plate(zf,R,inner,posts=True):
    cz=zf-(R-RS)
    pts=[(0 if inner==0 else RI,zf),(RS,zf),(R,cz),(R,cz-L),(R-LIP,cz-L),(R-LIP,zf-(R-LIP-RS)-T),(RS,zf-T),((0 if inner==0 else RI),zf-T)]
    m=rev(pts)
    for x,y in RODS:
        if posts: m=m+cyl(3,PH,[x,y,zf-T-PH/2])
    for x,y in RODS: m=m-cyl(1.7,PH+T+2,[x,y,zf-(PH+T)/2])
    return m
out={}
base=rev([(0,-TB),(0,0),(RS,0),(RB,-3),(RB,-TB)])
for x,y in RODS: base=base-cyl(1.7,TB+2,[x,y,-TB/2])
for sx in(-1,1):
    base=base-cyl(1.35,TB+2,[sx*10.15,-3.4,-TB/2])
    base=base-cyl(2.8,2,[sx*10.15,-3.4,-TB+1-0.01])
    base=base-cyl(1.6,TB+2,[-23,sx*4,-TB/2])
    base=base-cyl(1.6,TB+2,[-18.5,sx*11.5,-TB/2])
base=base-cyl(2.5,TB+2,[0,12.5,-TB/2])
for sx in(-1,1): base=base-cyl(1.5,TB+2,[sx*8,-13,-TB/2])
out['v3_base']=base
for k,R in enumerate(RL): out[f'v3_louver{k+1}']=plate((k+1)*P,R,RI)
out['v3_roof']=plate(5*P,RR,0)
# mast clamp (robust): OD 36 collar 30 tall, 8 mm tab 28 wide, 4 base screws, M4 clamp bolt
XM=-61.0; zc=-13; H=30; OD=36
c=cyl(OD/2,H,[XM,0,zc+H/2])+box(XM-24,XM-12,-10,10,zc,zc+H)+box(XM,-14,-15.5,15.5,zc,-5)+box(-14.5,16,-12,12,zc,-5)
c=c+box(XM,XM+OD/2,-14,14,zc,zc+H) if False else c
c=c-cyl(4.2,10,[0,12.5,-8.5])-cyl(2.3,10,[8,-13,-8.5])-cyl(2.3,10,[-8,-13,-8.5])
c=c-cyl(10.2,H+4,[XM,0,zc+H/2])-box(XM-34,XM-9,-.9,.9,zc-1,zc+H+1)
from shapely.geometry import Polygon
for yy in (-10,0,10):
    rb=trimesh.creation.extrude_polygon(Polygon([(-50,-5),(-33,-5),(-46,17),(-50,17)]),height=3.5)
    rb.apply_transform(RM(np.pi/2,[1,0,0])); rb.apply_translation([0,yy+1.75,0]); c=c+M(rb)
bx=XM-18; 
for dz in(-8,8):
    zz=zc+H/2+dz
    c=c-cyl(2.2,24,[bx,0,zz],'y')
    hn=trimesh.creation.cylinder(radius=4.15,height=3.4,sections=6); hn.apply_transform(RM(np.pi/2,[1,0,0])); hn.apply_translation([bx,7.8,zz]); c=c-M(hn)
for (px,py) in [(-23,4),(-23,-4),(-18.5,11.5),(-18.5,-11.5)]:
    c=c-cyl(1.6,10,[px,py,-8.5])
    c=c-cyl(3.75,2.8,[px,py,zc+1.4-.01],sec=6)
out['v3_mast_clamp']=c
for n,mm in out.items():
    t=T3(mm); print(n,t.is_watertight,round(t.volume/1000,1),'cm3'); out[n]=t
# interference
for a,b in itertools.combinations(out,2):
    i=trimesh.boolean.intersection([out[a],out[b]],engine='manifold')
    if len(i.faces) and i.volume>0.5: print('OVERLAP',a,b,round(i.volume,1))
# print-orientation export
for n,t in out.items():
    q=t.copy()
    if n!='v3_mast_clamp': q.apply_transform(RM(np.pi,[1,0,0]))
    q.apply_translation([0,0,-q.bounds[0][2]]); q.export(f'shield_{n}.stl')
    t.export(f'asm_{n}.stl')
