"""SHT40 mast mount that carries an R.M. Young style radiation shield (female 1" NPT in its base).
Mast clamp -> side arm -> hex + male 1" NPT stem pointing UP. The shield screws down onto the stem and rests on the hex.
A thin blade rises from the stem top into the shield; the SHT40 board sits on it with its long axis vertical so board+blade
slide through the shield's 1" NPT opening. Cable goes down a 9 mm bore and out under the arm. Units mm, +Z up, prints as modelled."""
import numpy as np, trimesh, math
from trimesh.creation import box, cylinder, revolve
U=lambda L: trimesh.boolean.union(L,engine='manifold')
D=lambda L: trimesh.boolean.difference(L,engine='manifold')
def bx(sx,sy,sz,cx,cy,z0):
    m=box(extents=[sx,sy,sz]); m.apply_translation([cx,cy,z0+sz/2]); return m
def cz(r,h,cx,cy,z0,sec=64):
    m=cylinder(radius=r,height=h,sections=sec); m.apply_translation([cx,cy,z0+h/2]); return m
def cy_(d,y0,y1,x,z,sec=32):
    m=cylinder(radius=d/2,height=y1-y0,sections=sec)
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); m.apply_translation([x,(y0+y1)/2,z]); return m
P=25.4/11.5; R_TIP=15.95; DEPTH=1.55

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

# ---------------- parameters ----------------
MAST_OD=20.0; COLLAR_R=15.0; COLLAR_H=24.0; BOLT_D=3.4; NUT_AF=5.5
ARM=90.0; ARM_W=22.0; ARM_H=16.0; FLANGE_R=22.0           # stem axis is ARM mm from the mast axis
HEX_AF=36.0; HEX_Z=(ARM_H,ARM_H+6.0)
STEM_Z0=ARM_H+5.0; STEM_L=21.0; STEM_TOP=STEM_Z0+STEM_L
BORE=9.0; BORE_Y=-4.0
SENSOR_H=60.0                    # board centre above the stem top (set to the middle of your plate stack)
BOARD_W,BOARD_L=17.8,25.4        # board stands with the 25.4 mm side vertical (verify)
HOLE_DZ=10.15                    # hole offsets along the long axis (verify)
BLADE_Y=(1.0,4.5)
OPEN_R=13.6                      # assumed smallest radius of the shield's 1" NPT opening (verify)
zc=STEM_TOP+SENSOR_H
stem=thread(STEM_Z0,STEM_L)
stem.apply_translation([ARM,0,0])
parts=[stem]
# mast collar with split clamp, ears at -x
parts+= [cz(COLLAR_R,COLLAR_H,0,0,0,96), bx(ARM,ARM_W,ARM_H,ARM/2,0,0), cz(FLANGE_R,ARM_H,ARM,0,0,96)]
hexb=cylinder(radius=HEX_AF/math.sqrt(3),height=HEX_Z[1]-HEX_Z[0],sections=6); hexb.apply_translation([ARM,0,(HEX_Z[0]+HEX_Z[1])/2]); parts.append(hexb)
parts.append(bx(11,18,COLLAR_H,-16.5,0,0))                    # clamp ears (x -22..-11, y +-9)
# gusset under the shield seat: triangular web, arm to flange keeps stiffness (arm is 16 mm thick already)
parts.append(bx(17.8,BLADE_Y[1]-BLADE_Y[0],zc+BOARD_L/2+2-(STEM_TOP-3),ARM,(BLADE_Y[0]+BLADE_Y[1])/2,STEM_TOP-3))
body=U(parts)
cuts=[bx(14,1.5,COLLAR_H+2,-17,0,-1),                         # slit from bore out through the ears
      cz(MAST_OD/2+0.2,COLLAR_H+2,0,0,-1,96),
      cy_(BOLT_D,-12,12,-16.5,COLLAR_H/2),
      cz(BORE/2,STEM_TOP+2,ARM,BORE_Y,-1,48)]
n=cylinder(radius=(NUT_AF+0.2)/math.sqrt(3),height=3.0,sections=6)                 # nut trap on +y ear
n.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); n.apply_translation([-16.5,7.6,COLLAR_H/2]); cuts.append(n)
for s in(-1,1): cuts.append(cy_(2.2,BLADE_Y[1]-3.0,BLADE_Y[1]+0.1,ARM,zc+s*HOLE_DZ,24))   # M2.5 pilots in blade
body=D([body]+cuts)
# fix: slit cut must run from bore to the outside; ensure the cut above also removes collar between bore and ears
print('watertight',body.is_watertight,'components',len(body.split(only_watertight=False)),'vol cm3 %.1f'%(body.volume/1000),'bounds',body.bounds.round(1).tolist())
# envelope check: blade + board (board sits on y 4.5..9.1) must fit through the shield's opening
env=math.hypot(BOARD_W/2,BLADE_Y[1]+1.6+3.0); print('board+blade corner radius %.1f mm (opening assumed %.1f)'%(env,OPEN_R))
print('board centre z above base %.0f'%zc, 'total height %.0f'%(zc+BOARD_L/2+2))
body.export('/home/claude/met_station/cad/stl/sht40_shield_mast_mount_rev2.stl')
