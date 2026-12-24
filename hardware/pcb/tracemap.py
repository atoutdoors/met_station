import pickle, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import design as D
G,po,sg=pickle.load(open('/tmp/pcb.pkl','rb'))
cols={'NODE1':'#e6194b','PIN1':'#f58231','NODE2':'#3cb44b','PIN2':'#911eb4','NODE3':'#4363d8','PIN3':'#42d4f4','VANE_A':'#808000','VANE_B':'#9a6324',
 '3V3':'#f032e6','SDA':'#008080','SCL':'#bfef45','12V_RAW':'#ff0000','12V_FUSED':'#ff7f00','12V_PROT':'#cc9900','5V_REG':'#00aa55','5V':'#000075','GND':'#999999'}
fig,a=plt.subplots(figsize=(21,16.4)); a.set_facecolor('#f4f4f0')
a.add_patch(plt.Rectangle((0,0),70,55,fc='#fbfbf7',ec='k',lw=2))
for t in G['tracks']:
    c=cols.get(t['net'],'#bbbbbb')
    a.plot([t['a'][0],t['b'][0]],[t['a'][1],t['b'][1]],color=c,lw=t['w']*9,solid_capstyle='round',ls='-' if t['layer']==0 else (0,(1.2,1.2)),alpha=.95 if t['layer']==0 else .8)
for v in G['vias']: a.add_patch(Circle((v['x'],v['y']),.55,fc='w',ec=cols[v['net']],lw=2.5))
for p in G['pads']:
    c=cols.get(p['net'],'#bbbbbb'); r=D.parts[p['ref']]['pad'][1]/2
    a.add_patch(Circle((p['x'],p['y']),r,fc='white',ec=c,lw=3))
    a.text(p['x'],p['y'],'',fontsize=5)
    a.annotate(f"{p['ref']}.{p['pin']}",(p['x'],p['y']),xytext=(0,-r*13-3),textcoords='offset points',ha='center',fontsize=6.5,color='#222')
for hx,hy in D.HOLES: a.add_patch(Circle((hx,hy),D.HOLE_D/2,fc='#333'))
import matplotlib.lines as ml
h=[ml.Line2D([],[],color=cols[n],lw=4,label=n+(' (pour)' if n=='GND' else '')) for n in cols]
h+= [ml.Line2D([],[],color='k',lw=3,label='solid = top layer'),ml.Line2D([],[],color='k',lw=3,ls=(0,(1.2,1.2)),label='dotted = bottom layer'),ml.Line2D([],[],color='w',marker='o',mec='k',mew=2,ls='',label='via')]
a.legend(handles=h,loc='upper left',bbox_to_anchor=(1.005,1),fontsize=10,frameon=False)
a.set_xlim(-1,71); a.set_ylim(56,-1); a.set_aspect('equal'); a.axis('off')
a.set_title('Rev 1 input board: trace map (top view, ground is a pour on both layers so it is not drawn as traces)',fontsize=12)
plt.tight_layout(); plt.savefig('trace_map.png',dpi=95); 
