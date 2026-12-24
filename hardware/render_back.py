import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from layout import comps,nets,U
OX,OY=1.98,2.14
W=70
# viewed from the back: mirror left-right
P=lambda g:(W-(OX+g[0]*U),OY+g[1]*U)
netcol={'3V3':'#d62728','GND':'#222222','12V_FUSED':'#ff7f0e','12V_AFTER_FUSE':'#ff7f0e','12V_PROT':'#ff7f0e','5V_REG':'#9467bd','5V_XIAO':'#9467bd','VANE30K':'#8c564b','VANE30Kb':'#8c564b'}
fig=plt.figure(figsize=(14,10.5),dpi=130)
t=fig.add_axes([0.01,0.02,0.98,0.93]); t.set_aspect('equal')
t.add_patch(Rectangle((0,0),70,50,fc='#e6cf9a',ec='k',lw=1))
for gx in range(27):
    for gy in range(19): t.add_patch(Circle(P((gx,gy)),0.55,fc='#b89443',ec='#8a6d2b',lw=0.4))
# faint component outlines (they are on the other side)
for ref,c in comps.items():
    x0,y0,x1,y1=c['body']; a=P((x0,y0)); b=P((x1,y1))
    t.add_patch(Rectangle((min(a[0],b[0]),min(a[1],b[1])),abs(b[0]-a[0]),abs(b[1]-a[1]),fill=False,ec='#999',ls=(0,(3,3)),lw=0.6,zorder=1))
    if c['kind']!='pad':
        t.text((a[0]+b[0])/2,(a[1]+b[1])/2,ref,fontsize=6.5,color='#888',ha='center',va='center',style='italic',zorder=2,rotation=90 if abs(b[1]-a[1])>abs(b[0]-a[0])*1.5 else 0)
# traces
for n,ps in nets.items():
    pts=[P(comps[p.split('.')[0]]['pins'][p.split('.')[1]]) for p in ps]
    if len(pts)<2: continue
    col=netcol.get(n,'#2ca02c' if n.startswith('PIN') else '#17becf')
    left=pts[1:]; cur=pts[0]
    while left:
        j=min(range(len(left)),key=lambda i:(left[i][0]-cur[0])**2+(left[i][1]-cur[1])**2)
        nxt=left.pop(j); t.plot([cur[0],nxt[0]],[cur[1],nxt[1]],color=col,lw=2.6,alpha=0.85,solid_capstyle='round',zorder=4); cur=nxt
# pins + labels
for ref,c in comps.items():
    for nm,h in c['pins'].items():
        p=P(h); t.add_patch(Circle(p,0.8,fc='#f2f2f2',ec='k',lw=0.7,zorder=5))
        if c['kind']=='xiao': t.text(p[0]+(1.2 if h[0]==16 else -1.2),p[1],nm,fontsize=5.5,ha='left' if h[0]==16 else 'right',va='center',zorder=6)
        if c['kind'] in('diode','tvs') and nm=='K': t.text(p[0],p[1]+1.5,'K',fontsize=6,color='#c00000',fontweight='bold',ha='center',va='center',zorder=6)
        if c['kind'] not in('xiao','pad'): t.text(p[0],p[1]-1.35,f'{ref}.{nm}',fontsize=4.2,ha='center',va='top',color='#333',zorder=6)
for k,lab in enumerate(['VANE','WIND','RAIN']):
    p=P((2+4*k,12)); t.text(p[0],p[1]+2.3,lab,fontsize=6,ha='center',color='#7a1f00',zorder=6)
t.text(35,52.3,'BACK (solder side), mirrored left-right, as seen when you flip the board over like a book page',fontsize=10,ha='center',fontweight='bold')
t.text(35,-3.2,'Lines = solder traces / bridging wire between holes.  Dashed boxes = parts on the FRONT.  Red K = diode cathode pin.\nRed 3V3, black GND, orange 12 V, purple 5 V, green signal to XIAO pin, brown vane 30 k chain, cyan other (SDA/SCL to XIAO D4/D5).',fontsize=7,ha='center',va='top')
t.set_xlim(-2,72);t.set_ylim(-7,54);t.axis('off')
plt.savefig('board_back.png',bbox_inches='tight',pad_inches=0.1); print('ok')
