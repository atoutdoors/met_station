import numpy as np, trimesh, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from trimesh.creation import box, cylinder
from layout import comps,nets,U
OX,OY=1.98,2.14
P=lambda g:(OX+g[0]*U,OY+g[1]*U)
def bxm(sx,sy,sz,c): m=box(extents=[sx,sy,sz]); m.apply_translation(c); return m
def cyl_between(p,q,r,z,sec=20):
    p=np.array(p);q=np.array(q); d=q-p; L=np.linalg.norm(d)
    m=cylinder(radius=r,height=L,sections=sec)
    zax=np.array([0,0,1.]); v=d/L
    ax=np.cross(zax,v)
    if np.linalg.norm(ax)>1e-9:
        ang=math.acos(np.clip(zax@v,-1,1)); m.apply_transform(trimesh.transformations.rotation_matrix(ang,ax))
    elif v[2]<0: m.apply_transform(trimesh.transformations.rotation_matrix(math.pi,[1,0,0]))
    m.apply_translation((p+q)/2); return m
BT=1.6
parts=[]
def add(m,c): parts.append((m,c))
bd=bxm(70,50,BT,(35,25,BT/2))
for _ in range(4): bd=bd.subdivide()
add(bd,'#c9a35b')   # perfboard
# solder pads (tiny)
for gx in range(27):
    for gy in range(19):
        pass
for ref,c in comps.items():
    k=c['kind']; pins={n:np.array(P(h)) for n,h in c['pins'].items()}
    if k in('res','diode','tvs'):
        a,b=list(pins.values())
        z=BT+{'res':1.2,'diode':1.4,'tvs':2.5}[k]
        r={'res':1.2,'diode':1.4,'tvs':2.5}[k]
        mid=(a+b)/2; d=(b-a)/np.linalg.norm(b-a)
        L={'res':6.3,'diode':4.2,'tvs':6.5}[k]
        col={'res':'#d9b77e','diode':'#222222','tvs':'#1a1a1a'}[k]
        add(cyl_between(np.r_[mid-d*L/2,z],np.r_[mid+d*L/2,z],r,z),col)
        if k!='res':
            kp=pins['K']; band=np.r_[mid+(kp-mid)/np.linalg.norm(kp-mid)*(L/2-0.6),z]
            add(cyl_between(band-np.r_[d,0]*0.5,band+np.r_[d,0]*0.5,r+0.08,z),'#ffffff')
        for p in(a,b): add(cyl_between(np.r_[p,BT],np.r_[p,z],0.35,z,8),'#bbbbbb')
    elif k=='cap':
        a,b=list(pins.values()); mid=(a+b)/2
        add(bxm(2.6,5.0,4.2,np.r_[mid,BT+2.1]),'#2a62b0')
    elif k=='capE':
        a,b=list(pins.values()); mid=(a+b)/2
        m=cylinder(radius=2.5,height=11,sections=28); m.apply_translation(np.r_[mid,BT+5.5]); add(m,'#222222')
        s=cylinder(radius=2.55,height=9.5,sections=28); s.apply_translation(np.r_[mid,BT+5.5]); 
    elif k=='fuse':
        a,b=list(pins.values()); mid=(a+b)/2
        m=cylinder(radius=3.7,height=3.8,sections=28); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])); m.apply_translation(np.r_[mid,BT+4.2]); add(m,'#e8c030')
    elif k=='term':
        a,b=pins['+'],pins['-']; mid=(a+b)/2
        add(bxm(10.2,8.0,10,np.r_[mid+[0,-0.5],BT+5]),'#2e8b57')
    elif k=='reg':
        mid=pins['GND']
        add(bxm(11.5,8.5,17.5,np.r_[mid+[0,2.0],BT+8.75+0.5]),'#222222')
    elif k=='hdr':
        for nm,h in c['pins'].items():
            p=P(h); add(bxm(2.5,2.5,8.5,np.r_[p,BT+4.25]),'#111111')
    elif k=='pad':
        pass
    elif k=='xiao':
        x0,y0,x1,y1=[v*U for v in c['body']]; x0+=OX;x1+=OX;y0+=OY;y1+=OY
        cx,cy=(x0+x1)/2,(y0+y1)/2
        add(bxm(17.8,21.0,1.2,np.r_[cx,cy,BT+2.5+0.6]),'#16508f')
        add(bxm(9.0,7.6,3.2,np.r_[cx,y1-3.0,BT+2.5+1.2+1.6]),'#c0c0c0')
        # headers
        for nm,h in c['pins'].items(): 
            p=P(h); add(bxm(1.2,1.2,2.5,np.r_[p,BT+1.25]),'#111111')
# pads
for ref,c in comps.items():
    if c['kind']=='pad':
        for nm,h in c['pins'].items():
            p=P(h); m=cylinder(radius=1.4,height=0.3,sections=16); m.apply_translation(np.r_[p,BT+0.15]); add(m,'#d8d8d8')
light=np.array([0.4,-0.6,0.8]); light/=np.linalg.norm(light)
def draw3d(ax,elev,azim):
    ax.view_init(elev,azim); ax.computed_zorder=False
    for i,(m,c) in enumerate(parts):
        sh=0.5+0.5*np.clip(m.face_normals@light,0,1)
        col=np.array(matplotlib.colors.to_rgb(c))[None,:]*sh[:,None]
        pc=Poly3DCollection(m.triangles,facecolors=np.c_[col,np.ones(len(col))],edgecolors='none'); pc.set_zorder(i); ax.add_collection3d(pc)
    ax.set_xlim(0,70);ax.set_ylim(-5,55);ax.set_zlim(0,26);ax.set_box_aspect((70,60,26)); ax.set_axis_off()
fig=plt.figure(figsize=(14,12),dpi=130)
ax=fig.add_axes([0,0.40,1,0.58],projection='3d'); draw3d(ax,38,-62)
ax.set_title('Suggested perfboard layout, 70 x 50 mm (my layout, not from the paper)',fontsize=11)
# top view
t=fig.add_axes([0.02,0.0,0.96,0.46]); t.set_aspect('equal')
t.add_patch(Rectangle((0,0),70,50,fc='#e6cf9a',ec='k',lw=1))
for gx in range(27):
    for gy in range(19): t.add_patch(Circle(P((gx,gy)),0.45,fc='#8a6d2b',ec='none'))
netcol={'3V3':'#d62728','GND':'#222222','12V_FUSED':'#ff7f0e','12V_AFTER_FUSE':'#ff7f0e','12V_PROT':'#ff7f0e','5V_REG':'#9467bd','5V_XIAO':'#9467bd','SDA':'#1f77b4','SCL':'#bcbd22','VANE30K':'#8c564b','VANE30Kb':'#8c564b'}
for ref,c in comps.items():
    x0,y0,x1,y1=c['body']
    colr={'res':'#d9b77e','cap':'#2a62b0','capE':'#222222','diode':'#333333','tvs':'#222222','fuse':'#e8c030','term':'#2e8b57','reg':'#444444','xiao':'#16508f','pad':'#d8d8d8','hdr':'#111111'}[c['kind']]
    a=P((x0,y0));b=P((x1,y1))
    t.add_patch(Rectangle(a,b[0]-a[0],b[1]-a[1],fc=colr,ec='k',lw=0.6,alpha=0.85 if c['kind']!='xiao' else 0.5,zorder=2))
    if c['kind']!='pad':
        cx,cy=(a[0]+b[0])/2,(a[1]+b[1])/2
        t.text(cx,cy,ref,fontsize=6.5,ha='center',va='center',color='white' if c['kind'] in('capE','diode','tvs','reg','term','cap','xiao','hdr') else 'k',zorder=5,rotation=90 if (b[1]-a[1])>(b[0]-a[0])*1.5 else 0)
    if c['kind'] in('diode','tvs'):
        kp=np.array(P(c['pins']['K'])); ap=np.array(P(c['pins']['A'])); u=(kp-ap)/np.linalg.norm(kp-ap)
        cen=np.array([(a[0]+b[0])/2,(a[1]+b[1])/2]); half=abs(np.dot(np.array([b[0]-a[0],b[1]-a[1]]),u))/2
        bc=cen+u*(half-0.9); w=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1)
        nrm=np.array([-u[1],u[0]]); wd=min(abs(b[0]-a[0]),abs(b[1]-a[1]))/2+0.4 if abs(u[1])>abs(u[0]) else min(abs(b[0]-a[0]),abs(b[1]-a[1]))/2+0.4
        p1=bc+nrm*wd; p2=bc-nrm*wd
        t.plot([p1[0],p2[0]],[p1[1],p2[1]],color='white',lw=3.2,solid_capstyle='butt',zorder=6)
        kk=kp+u*0.0; t.text(kk[0]+nrm[0]*1.9+u[0]*0.5,kk[1]+nrm[1]*1.9+u[1]*0.5,'K',fontsize=6,color='#c00000',ha='center',va='center',fontweight='bold',zorder=7)
    for nm,h in c['pins'].items():
        p=P(h); t.add_patch(Circle(p,0.7,fc='#f2f2f2',ec='k',lw=0.5,zorder=3))
        if c['kind']=='xiao': t.text(p[0]+(-1.2 if h[0]==16 else 1.2),p[1],nm,fontsize=5.5,ha='right' if h[0]==16 else 'left',va='center',zorder=5)
for n,ps in nets.items():
    pts=[P(comps[p.split('.')[0]]['pins'][p.split('.')[1]]) for p in ps]
    if len(pts)<2: continue
    col=netcol.get(n,'#2ca02c' if n.startswith('PIN') else '#17becf')
    left=pts[1:]; cur=pts[0]; 
    while left:
        j=min(range(len(left)),key=lambda i:(left[i][0]-cur[0])**2+(left[i][1]-cur[1])**2)
        nxt=left.pop(j); t.plot([cur[0],nxt[0]],[cur[1],nxt[1]],color=col,lw=1.0,alpha=0.9,zorder=4); cur=nxt
for k,(lab) in enumerate(['VANE','WIND','RAIN']):
    p=P((2+4*k,12)); t.text(p[0],p[1]+2.3,lab,fontsize=6,ha='center',color='#7a1f00',zorder=5)
t.text(35,-3.8,'Top view with point-to-point wiring (straight lines show which holes connect; route them with wire on the underside).  White band and K = diode cathode (banded end).  Red 3V3, black GND, orange 12 V, purple 5 V, green signal to XIAO pin, brown vane 30 k chain.',fontsize=6.3,ha='center')
t.set_xlim(-2,72);t.set_ylim(-6,52);t.axis('off')
plt.savefig('board_render.png',bbox_inches='tight',pad_inches=0.1); print('ok')
