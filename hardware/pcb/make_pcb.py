import pickle, os, sys
import build, out, silk, design as D
tr, vi, pads = build.get_route()
G = build.build_geom(tr, vi, pads)
po = build.make_pour(G)
assert not build.drc(G, po), build.drc(G, po)
assert not build.connectivity(G, po), build.connectivity(G, po)
items = silk.silk_geom()
sg = out.write_all(G, po, items)
pickle.dump((G, po, sg), open('/tmp/pcb.pkl', 'wb'))
print('written', len(G['pads']), 'pads', len(G['vias']), 'vias')
