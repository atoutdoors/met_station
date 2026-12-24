import pickle, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import design as D
G,po,sg=pickle.load(open('/tmp/pcb.pkl','rb'))
def polys(g): return list(g.geoms) if hasattr(g,'geoms') else [g]
def draw(side, path, scale=40):
    l = 0 if side=='top' else 1
    fig,a=plt.subplots(figsize=(70*scale/100,50*scale/100)); a.set_facecolor('#0b3d1c')
    a.add_patch(plt.Rectangle((0,0),70,50,color='#14572b'))
    for g in polys(po[l]):
        x,y=g.exterior.xy; a.fill(x,y,color='#1f7a3d',lw=0)
        for i in g.interiors: x,y=i.xy; a.fill(x,y,color='#14572b',lw=0)
    for t in G['tracks']:
        if t['layer']==l and t.get('land'): x,y=t['geom'].exterior.xy; a.fill(x,y,color='#d8c28a',lw=0)
        elif t['layer']==l: a.plot([t['a'][0],t['b'][0]],[t['a'][1],t['b'][1]],color='#2fa354',lw=t['w']*scale/100*72/25.4*1.0, solid_capstyle='round')
    for p in G['pads']:
        x,y=p['geom'].exterior.xy; a.fill(x,y,color='#d8c28a')
    for v in G['vias']: a.add_patch(Circle((v['x'],v['y']),0.4,color='#d8c28a'))
    for p in G['pads']: a.add_patch(Circle((p['x'],p['y']),D.parts[p['ref']]['pad'][2]/2,color='#111'))
    for hx,hy in D.HOLES: a.add_patch(Circle((hx,hy),D.HOLE_D/2,color='#111'))
    if l==0:
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
        for g in polys(sg):
            rings=[list(g.exterior.coords)]+[list(i.coords) for i in g.interiors]
            verts=[];codes=[]
            for r in rings:
                verts+=r; codes+=[Path.MOVETO]+[Path.LINETO]*(len(r)-2)+[Path.CLOSEPOLY]
            a.add_patch(PathPatch(Path(verts,codes),fc='white',ec='none'))
    a.set_xlim(0,70); a.set_ylim(50,0)
    if side=='bottom': a.set_xlim(70,0)
    a.set_aspect('equal'); a.axis('off'); plt.subplots_adjust(0,0,1,1); plt.savefig(path,dpi=100); plt.close()
draw('top','/tmp/prev_top.png'); draw('bottom','/tmp/prev_bot.png')
