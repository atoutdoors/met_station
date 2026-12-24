import numpy as np, trimesh
from trimesh.creation import box, cylinder
from trimesh.boolean import union, difference, intersection
def B(x0,x1,y0,y1,z0,z1):
    m=box(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def Cz(r,cx,cy,z0,z1,sec=48):
    m=cylinder(radius=r,height=z1-z0,sections=sec); m.apply_translation([cx,cy,(z0+z1)/2]); return m
def Cx(r,x0,x1,cy,cz,sec=40):
    m=cylinder(radius=r,height=x1-x0,sections=sec); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); m.apply_translation([(x0+x1)/2,cy,cz]); return m
def Tx(r,x0,x1,cy,cz):
    c=Cx(r,x0,x1,cy,cz)
    d=box(extents=[x1-x0,r*1.4142,r*1.4142]); d.apply_transform(trimesh.transformations.rotation_matrix(np.pi/4,[1,0,0])); d.apply_translation([(x0+x1)/2,cy,cz])
    return union([c,d],engine='manifold')
def U(*a):
    r=a[0]
    for x in a[1:]: r=union([r,x],engine='manifold')
    return r
def D(a,*bs):
    for b in bs: a=difference([a,b],engine='manifold')
    return a
BW,BH,BT=70,50,1.6
E=BW/2          # 35 : board end faces at +-35 (clamped)
FL=3.0; ZB=9.0            # board bottom (6 mm under-board clearance)
ZTOP=ZB+BT                # 10.6
LIPB=ZTOP+0.4; LIPT=LIPB+1.5   # lip 11.0 .. 12.5
DEP=2.5                   # jaw overlap onto board edge
JY=27.0                   # jaw half width (board 25)
GW=0.6                    # guide clearance
YW=JY+GW; YO=YW+3.0       # guide wall inner/outer
FY=YO                     # floor half width 30.6
XB0,XB1=55.0,63.0         # bolt block
AX=7.5                    # bolt axis height
TRAVEL=6.0
# ---------- fixed jaw (at -x) ----------
def jaw(sign,x_back):
    # block from board end (35) outward to x_back, slot for board edge
    s=sign
    xa,xb=sorted([s*E, s*x_back])
    blk=B(xa,xb,-JY,JY,FL,12.5)
    # cut the down-step so body behind lip is 11.0 high; keep head to 12.5 within 39 of end
    return blk
# ---------- base ----------
base=B(-47,XB1,-FY,FY,0,FL)
fj=B(-47,-E,-JY,JY,FL,12.5)
# slot: board slot z 9..11 from face inward? we need support below board (z<=9) and lip above (z>=11) over x -E .. -E+DEP
# jaw block occupies x<-E. Add support + lip protruding inward over the board edge:
fj=U(fj,B(-E,-E+DEP,-JY,JY,FL,ZB),B(-E,-E+DEP,-JY,JY,LIPB,LIPT))
# remove material in slot between ZB and LIPB at x<-E? board end face sits at x=-E: slot region x in [-E-0.0,-E+DEP], z ZB..LIPB. Cut slot wall at x=-E is the board stop; fine (solid)
fj=D(fj,B(-E-0.0,-E+DEP+0.1,-JY-1,JY+1,ZB,LIPB))   # clear slot (leaves wall x<-E as stop)
# the above cut starts at x=-E, so wall x<-E stays; lip/support protrude into x>-E
base=U(base,fj)
# guide walls with lips for slider
for t in(-1,1):
    y0,y1=sorted([t*YW,t*YO]); wall=B(E+1,XB0,y0,y1,0,16.9)
    ly0,ly1=sorted([t*(YW-2.5),t*YO]); lip=B(E+4,XB0-1,ly0,ly1,15.3,16.9)
    base=U(base,wall,lip)
# bolt block
bb=B(XB0,XB1,-9,9,0,14.0)
bb=D(bb,Tx(2.3,XB0-1,XB1+1,0,AX))                       # M4 clearance 4.6
bb=D(bb,B(XB0+2.0,XB0+2.0+3.6,-3.9,3.9,AX-4.4,16))        # nut slot open at top (M4 nut AF7 corner 8.1)
base=U(base,bb); 
base=D(base,Tx(2.3,XB0-1,XB1+1,0,AX),B(XB0+2.0,XB0+5.6,-3.9,3.9,AX-4.4,16))
# ears (4) for #10
EH=[(sx*22, sy*(FY+7.5)) for sx in(-1,1) for sy in(-1,1)]
for sx in(-1,1):
    for sy in(-1,1):
        x=sx*22; y0,y1=sorted([sy*(FY-1),sy*(FY+13.5)])
        base=U(base,B(x-11,x+11,y0,y1,0,5.0))
for x,y in EH: base=D(base,Cz(2.75,x,y,-1,7),Cz(5.25,x,y,2.0,6))
base=D(base,B(-28,26,-17,17,-1,FL+1))   # lightening window under board
# strain-relief / drain slots in floor
for x in(-25,-10,10,25):
    for y in(-21.5,21.5): base=D(base,B(x-2.5,x+2.5,y-1.5,y+1.5,-1,FL+1))
# ---------- slider ----------
sl=B(E,E+12,-JY,JY,FL,11.0)
SLOT=6.35; SB=ZB-2.0; LB2=SB+SLOT; LT2=LB2+1.5      # slot bottom 7.0, top 13.35, lip to 14.85
sl=U(sl,B(E-DEP,E,-JY,JY,FL,SB),B(E-DEP,E,-JY,JY,LB2,LT2))
sl=U(sl,B(E,E+4,-JY,JY,11.0,LT2))   # head block full height
# slot clear between support and lip over board edge x E-DEP..E : between z ZB..LIPB is empty (not added) but wall block x>=E is solid; board end face touches x=E
for n,m in(('base',base),('slider',sl)): print(n,m.is_watertight,round(m.volume/1000,1),m.bounds.round(1).tolist())
iv=intersection([base,sl],engine='manifold'); print('clamped overlap mm3',iv.volume if len(iv.vertices) else 0)
sr=sl.copy(); sr.apply_translation([TRAVEL,0,0]); iv=intersection([base,sr],engine='manifold'); print('retracted overlap mm3',iv.volume if len(iv.vertices) else 0)
bd=B(-E,E,-BH/2,BH/2,ZB,ZTOP)
for n,m in(('base',base),('slider',sl)):
    iv=intersection([m,bd],engine='manifold'); print(n,'vs board',iv.volume if len(iv.vertices) else 0)
base.export('Perfboard vise base v2.stl'); sl.export('Perfboard vise slider wide slot.stl'); bd.export('bd3.stl')
bolt=U(Cx(2.0,E+12+0.0-0.0+2,XB1+14,0,AX),B(XB1+14,XB1+16.8,-3.5,3.5,AX-3.2,AX+3.2)); bolt.export('bolt3.stl')
