import numpy as np, trimesh, matplotlib, math
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
from trimesh.creation import box, cylinder
B='/home/claude/bracket/'
def bx(sx,sy,sz,cx,cy,z0):
    m=box(extents=[sx,sy,sz]); m.apply_translation([cx,cy,z0+sz/2]); return m
def cz(r,h,cx,cy,z0,sec=40):
    m=cylinder(radius=r,height=h,sections=sec); m.apply_translation([cx,cy,z0+h/2]); return m
def tf(m,T=None,rz=0):
    m=m.copy()
    if rz: m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(rz),[0,0,1]))
    if T is not None: m.apply_translation(T)
    return m
parts=[]  # (mesh,color,alpha,name)
def add(m,c,a=1,n=''): parts.append((m,c,a,n))
MAST=(0.62,0.64,0.68); PLAS='#4f6d8f'; BOXC='#cfd3d8'; ROD='#8a8a8a'
add(cz(10,580,0,0,0),MAST,1,'mast')
# box on -x side
BZ0=380
add(bx(40,65,120,-43,0,BZ0),BOXC,0.35,'box')
gl=[(-22.5,'12 V'),(-7.5,'wind'),(7.5,'rain'),(22.5,'I2C')]
for y,_ in gl: add(cz(6.5,10,-43,y,BZ0-10,24),'#222222',1,'gland')
add(tf(trimesh.load(B+'box_mast_clamp_revK.stl'),[0,0,BZ0+41],rz=180),'#d98a2b',1,'boxclamp')
# UV housing on top of box
uvb=trimesh.load('uv_housing_clamp.stl'); uvr=trimesh.load('uv_housing_ring.stl')
uz=BZ0+130
add(tf(uvb,[0,0,uz]),PLAS,1,'uv'); add(bx(22,30,1,-29,0,uz+19.0),'#f4f4f0',1,'ptfe'); add(tf(uvr,[-29,0,uz+20],rz=90),'#2f3b4a',1,'uvring')
for sy in(-1,1):
    g=cylinder(radius=8.7,height=4,sections=6); g.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); g.apply_translation([-29,sy*24.5,uz+9.5]); add(g,'#222222',1,'gland')
    d=cylinder(radius=6,height=6,sections=32); d.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); d.apply_translation([-29,sy*29.5,uz+9.5]); add(d,'#222222',1,'gland')
# shield v3 (hangs from the mast clamp; shield centre 61 mm from mast axis)
V3='/home/claude/shield/v3/'
SX,SZ=61,340
def v3(n,dz=0): return tf(trimesh.load(V3+'asm_v3_%s.stl'%n),[SX,0,SZ+dz])
add(v3('base'),'#c9ced4',1,'base')
for n in ('louver1','louver2','louver3','louver4'): add(v3(n),'#e4e8ec',1,'plate')
add(v3('roof'),'#f4f6f8',1,'roof')
add(v3('mast_clamp'),'#d98a2b',1,'shieldclamp')
import math as _m
for k in range(3):
    a_=_m.radians(k*120); rx,ry=SX+22*_m.cos(a_),22*_m.sin(a_)
    add(cz(1.5,60,rx,ry,SZ-8,16),ROD,1,'rod')
br=trimesh.load(B+'sht41_bracket_revK.stl')
add(tf(br,[SX,2,SZ]),'#3f8f6b',1,'sht41bracket')
# kit sensors (approximate)
add(bx(8,500,8,0,0,560),'#7d7d7d',1,'arm')
add(cz(6,30,0,230,568),'#444444',1,'anemo hub')
for k in range(3):
    a=math.radians(k*120+20)
    arm=bx(50,3,3,0,0,0); arm.apply_translation([25,0,0]); arm.apply_transform(trimesh.transformations.rotation_matrix(a,[0,0,1]))
    arm.apply_translation([0,230,600]); add(arm,'#444444',1,'cup arm')
    cup=cz(11,16,50*math.cos(a),230+50*math.sin(a),592); add(cup,'#2a2a2a',1,'cup')
vane=bx(70,3,28,-30,-230,570); add(vane,'#444444',1,'vane'); add(bx(40,3,3,0,-230,584),'#444444',1,'vane tail')
add(bx(8,150,8,0,-75,150),'#7d7d7d',1,'gauge arm')
add(cz(55,110,0,-150,140,48),'#dddddd',1,'rain gauge')
# ---- wiring (polylines) ----
def pl(pts): return np.array(pts,float)
GZ=BZ0
wires={
 '12 V supply (red)':('#d62728',[(-43,22.5,GZ),(-43,22.5,GZ-25),(-43,60,GZ-25),(-43,60,GZ-200)]),
 'Wind cable (blue)':('#1f77b4',[(0,230,565),(0,-6,565),(-12,-12,555),(-12,-12,GZ-45),(-43,-22.5,GZ-45),(-43,-22.5,GZ)]),
 'Rain cable (green)':('#2ca02c',[(0,-150,150),(0,-16,150),(12,-12,150),(12,-12,GZ-52),(-43,-7.5,GZ-52),(-43,-7.5,GZ)]),
 'I2C: box to UV housing (orange)':('#ff7f0e',[(-43,7.5,GZ),(-43,7.5,GZ-20),(-66,36,GZ-20),(-66,36,uz+9.5),(-29,34,uz+9.5)]),
 'I2C: UV housing to SHT41 (purple)':('#9467bd',[(-29,-34,uz+9.5),(-29,-40,uz+9.5),(-14,-22,uz-20),(-14,-14,SZ-22),(SX,14,SZ-22),(SX,12.5,SZ+8),(SX,6,SZ+12)]),
}
import numpy as _n
for k,(c,p) in wires.items():
    p=_n.array(p,float); print(k,round(float(_n.linalg.norm(_n.diff(p,axis=0),axis=1).sum())),'mm')
light=np.array([0.4,-0.6,0.8]); light/=np.linalg.norm(light)
labels=[('Anemometer',(0,230,625)),('Wind vane',(-30,-230,605)),('Rain gauge',(0,-150,262)),('UV housing',(-29,0,545)),('Electronics box',(-43,0,440)),('Box clamp',(-43,-48,440)),('Gland row',(-43,0,365)),('Shield',(61,0,400)),('Shield clamp',(61,-60,330)),('SHT41 bracket',(61,-55,352)),('12 V in',(-43,60,200))]
def draw(ax,sel,elev,azim,lim,wire=True,lab=False):
    ax.view_init(elev,azim)
    for m,c,a,n in parts:
        if not sel(m): continue
        tri=m.triangles; sh=0.45+0.55*np.clip(m.face_normals@light,0,1)
        col=np.array(matplotlib.colors.to_rgb(c))[None,:]*sh[:,None]
        ax.add_collection3d(Poly3DCollection(tri,facecolors=np.c_[col,np.full(len(col),a)],edgecolors='none'))
    if wire:
        for k,(c,p) in wires.items():
            p=pl(p); ax.plot(p[:,0],p[:,1],p[:,2],color=c,lw=2.2,solid_capstyle='round')
    (x0,x1),(y0,y1),(z0,z1)=lim
    ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_zlim(z0,z1)
    ax.set_box_aspect((x1-x0,y1-y0,z1-z0)); ax.set_axis_off()
    for t,(x,y,z) in (labels if lab else []):
        if z0<=z<=z1: ax.text(x,y,z,t,fontsize=7.5,ha='center',color='#111111')
fig=plt.figure(figsize=(16,9),dpi=130)
ax=fig.add_axes([0.0,0.07,0.36,0.9],projection='3d')
draw(ax,lambda m:True,8,-70,((-200,200),(-320,320),(0,640)))
ax.set_title('Whole mast (kit sensors drawn roughly)',fontsize=10)
ax=fig.add_axes([0.30,0.07,0.70,0.9],projection='3d')
draw(ax,lambda m:m.bounds[1][2]>300,14,-72,((-110,190),(-110,110),(310,560)),lab=True)
ax.set_title('Equipment zone: shield, box clamp, box and UV housing',fontsize=10)
from matplotlib.lines import Line2D
fig.legend([Line2D([0],[0],color=c,lw=3) for c,_ in wires.values()],list(wires.keys()),loc='lower center',ncol=3,fontsize=9,frameon=False)
plt.savefig('assembly_render.png',bbox_inches='tight',pad_inches=0.1); print('done')
