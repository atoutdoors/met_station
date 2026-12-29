"""SHT40 sensor mount, Rev 1: 1" NPT male stem + louvered shield, hangs from a female 1" NPT fitting on a post.
Installed orientation: +Z up, stem on top. Units mm. Prints stem-DOWN (STL is exported flipped for printing).
Cable runs up the 12 mm bore through the stem and into the pipe fitting."""
import numpy as np, trimesh, math
from trimesh.creation import box, cylinder, revolve
U=lambda L: trimesh.boolean.union(L,engine='manifold')
D=lambda L: trimesh.boolean.difference(L,engine='manifold')
def rev(pts,sec=96):               # pts = [(r,z)...] closed profile, r>=0
    m=revolve(np.array(pts,float),sections=sec); m.merge_vertices(); m.fix_normals(); return m
def bx(sx,sy,sz,cx,cy,z0):
    m=box(extents=[sx,sy,sz]); m.apply_translation([cx,cy,z0+sz/2]); return m
def cy_(d,y0,y1,x,z,sec=32):       # cylinder along Y
    m=cylinder(radius=d/2,height=y1-y0,sections=sec)
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); m.apply_translation([x,(y0+y1)/2,z]); return m

# ---------------- parameters ----------------
BORE=12.0                       # cable bore through stem
P=25.4/11.5                     # 1" NPT pitch 2.209 mm
STEM_Z0, STEM_L = 12.0, 20.0    # stem base z, length (thread engagement ~ 20 mm)
R_TIP=15.95                     # major radius at the tip (dia 31.9); taper 1:16 on diameter -> grows downward
DEPTH=1.55                      # thread depth (printed-thread friendly, < theoretical 1.77)
HEX_AF=36.0; HEX_Z=(6.0,12.0)   # wrench flats (1-1/2" wrench = 38 mm; use adjustable) 
ROOF_R=27.0; ROOF_H=6.0         # conical roof: R27 at z=0 narrowing to R21 at z=6 (sheds rain, prints w/o support when flipped)
LOUV=5; PITCH_Z=8.5; RISE=7.0; R_IN=18.0; R_OUT=25.0; T=1.8
RIB_R=(17.0,21.5); RIB_W=3.0
BOARD_W,BOARD_H=25.4,17.8       # Adafruit SHT40/41 board (verify)
HOLES=[-10.15,10.15]            # hole x offsets on the board centre line (verify)
WEB_Y=-9.0; WEB_T=3.0; BOSS_H=3.0; BOSS_D=5.5; PILOT=2.2
ZC=-16.0                        # board centre height

# ---------------- tapered male thread (height-field mesh) ----------------
def thread(z0,L,nt=240,dz=0.12):
    z1=z0+L; zs=np.arange(z1,z0-1e-9,-dz)  # tip -> base
    th=np.linspace(0,2*np.pi,nt,endpoint=False)
    Z,TH=np.meshgrid(zs,th,indexing='ij')
    u=((z1-Z)/P-TH/(2*np.pi))%1.0
    f=np.clip((0.5-np.abs(u-0.5))/(1.02/P/1.0),0,1)          # 60 deg flanks + flat crest
    Rmaj=R_TIP+(z1-Z)/32.0                                    # 1:16 taper on diameter
    R=Rmaj-DEPTH*(1-f)
    R=np.minimum(R,R_TIP-1.3+1.0*(z1-Z)*1.0+0.0)              # 45 deg lead-in chamfer at the tip
    V=np.stack([R*np.cos(TH),R*np.sin(TH),Z],-1).reshape(-1,3)
    nz=len(zs); F=[]
    for i in range(nz-1):
        for j in range(nt):
            a=i*nt+j; b=i*nt+(j+1)%nt; c=(i+1)*nt+j; d=(i+1)*nt+(j+1)%nt
            F+= [[a,c,b],[b,c,d]]
    ct=len(V); V=np.vstack([V,[0,0,zs[0]],[0,0,zs[-1]]])
    for j in range(nt): F.append([ct,j,(j+1)%nt])                                     # top cap
    base=(nz-1)*nt
    for j in range(nt): F.append([ct+1,base+(j+1)%nt,base+j])                         # bottom cap
    m=trimesh.Trimesh(V,np.array(F),process=True); m.fix_normals(); return m
stem=thread(STEM_Z0,STEM_L)

# ---------------- body ----------------
roof=rev([(0,0),(ROOF_R,0),(ROOF_R,1.5),(21.0,ROOF_H),(0,ROOF_H)])
hexb=cylinder(radius=HEX_AF/math.sqrt(3),height=HEX_Z[1]-HEX_Z[0],sections=6)
hexb.apply_translation([0,0,(HEX_Z[0]+HEX_Z[1])/2])
parts=[roof,hexb,stem]
# louvers: cone sheets sloping down and outward
for j in range(LOUV):
    zt=-2.0-PITCH_Z*j
    prof=[(R_IN,zt),(R_OUT,zt-RISE),(R_OUT,zt-RISE-T),(R_IN,zt-T)]
    parts.append(rev((prof+[prof[0]])[::-1],128))
zbot=-2.0-PITCH_Z*(LOUV-1)-RISE-T
# ribs at 45 deg
for k in range(4):
    a=math.radians(45+90*k); rl=(RIB_R[0]+RIB_R[1])/2
    r=bx(RIB_R[1]-RIB_R[0],RIB_W,2.0-zbot+0.5,rl,0,zbot)
    r.apply_transform(trimesh.transformations.rotation_matrix(a,[0,0,1])); parts.append(r)
# board web and bosses
web=bx(28,WEB_T,-ZC-(-30.0)+0,0,WEB_Y,-30.0)   # z -30..0 hung from roof
web=bx(28,WEB_T,30.0,0,WEB_Y,-30.0)
parts.append(web)
for hx in HOLES:
    parts.append(cy_(BOSS_D,WEB_Y+WEB_T/2,WEB_Y+WEB_T/2+BOSS_H,hx,ZC))
for i,p in enumerate(parts): print(i,p.is_volume,p.is_watertight,round(p.volume,1))
body=U(parts)
cuts=[cylinder(radius=BORE/2,height=60,sections=64)]
cuts[0].apply_translation([0,0,STEM_Z0+STEM_L-30+1])
for hx in HOLES: cuts.append(cy_(PILOT,WEB_Y-WEB_T/2-0.1,WEB_Y+WEB_T/2+BOSS_H+0.1,hx,ZC,24))
body=D([body]+cuts)
print('watertight',body.is_watertight,'volume cm3 %.1f'%(body.volume/1000),'bounds',body.bounds.round(1).tolist())
# export flipped for printing (stem down, tip on bed)
pr=body.copy(); pr.apply_transform(trimesh.transformations.rotation_matrix(math.pi,[1,0,0]))
pr.apply_translation([0,0,-pr.bounds[0][2]])
pr.export('/home/claude/met_station/cad/stl/sht40_npt_mount_rev1.stl')
body.export('/tmp/sht40_installed.stl')
print('print bounds',pr.bounds.round(1).tolist())
