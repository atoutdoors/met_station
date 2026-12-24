from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter, landscape

W,H = landscape(letter)          # 11 x 8.5 in
PW, PH = 8.25, 6.0               # plate size
ox, oy = (11-PW)/2, 1.1          # plate lower-left on page (in)
c = canvas.Canvas("Weather station display frame.pdf", pagesize=landscape(letter))
c.setTitle("Weather station display frame (inches)")

def I(x): return x*inch
def rect(x,y,w,h,dash=None,lw=0.8):
    c.setLineWidth(lw); c.setDash(dash or []); c.rect(I(ox+x),I(oy+y),I(w),I(h)); c.setDash([])
def line(x0,y0,x1,y1,dash=None,lw=0.5):
    c.setLineWidth(lw); c.setDash(dash or []); c.line(I(ox+x0),I(oy+y0),I(ox+x1),I(oy+y1)); c.setDash([])
def circ(x,y,d,lw=0.8):
    c.setLineWidth(lw); c.circle(I(ox+x),I(oy+y),I(d/2))
def text(x,y,s,size=9,bold=False,align='l'):
    c.setFont("Helvetica-Bold" if bold else "Helvetica",size)
    f={'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align]; f(I(ox+x),I(oy+y),s)
def header(title,sub):
    c.setFont("Helvetica-Bold",15); c.drawString(I(0.6),I(7.9),title)
    c.setFont("Helvetica",9.5); c.drawString(I(0.6),I(7.65),sub)
def scale_bar():
    c.setLineWidth(1); c.line(I(0.6),I(0.55),I(1.6),I(0.55))
    c.line(I(0.6),I(0.5),I(0.6),I(0.6)); c.line(I(1.6),I(0.5),I(1.6),I(0.6))
    c.setFont("Helvetica",8); c.drawString(I(1.7),I(0.52),"This bar must measure exactly 1 in. Print at 100% / Actual size.")
def cross(x,y,s=0.15):
    line(x-s,y,x+s,y,lw=0.4); line(x,y-s,x,y+s,lw=0.4)

# Page 1: front plate
header("Front plate: 1/4 in x 8-1/4 in x 6 in","Cut the window LAST, after the panel arrives and you have traced its visible display area. Dashed = guides only.")
rect(0,0,PW,PH,lw=1.2)
wx,wy,ww,wh = (PW-6.4375)/2,(PH-3.875)/2,6.4375,3.875
rect(wx,wy,ww,wh,lw=1.2)
text(PW/2,PH/2-0.04,"WINDOW 6-7/16 x 3-7/8 (nominal, centered)",9,True,'c')
rect((PW-6.75)/2,(PH-4.5)/2,6.75,4.5,dash=[3,2])
text(PW/2,(PH-4.5)/2-0.17,"Ring opening 6-3/4 x 4-1/2 (dashed)",8,False,'c')
rect((PW-6.70)/2,(PH-4.378)/2+0.0,6.70,4.378,dash=[1,2])
text(PW/2,PH+0.15,"Panel outline 6.70 x 4.38 (dotted)  |  display area 6.43 x 3.85",8,False,'c')
for x,y in [(0.75,0.75),(PW-0.75,0.75),(0.75,PH-0.75),(PW-0.75,PH-0.75)]: cross(x,y)
text(0,-0.25,"Corner ticks = where the 3/4 in ring walls meet the plate.",8)
scale_bar(); c.showPage()

# Page 2: back plate
header("Back plate: 1/4 in x 8-1/4 in x 6 in","Print, tape to the wood, and mark through the holes with an awl. All holes 1/8 in unless noted.")
rect(0,0,PW,PH,lw=1.2)
for x,y in [(1.5,0.375),(PW-1.5,0.375),(1.5,PH-0.375),(PW-1.5,PH-0.375)]:
    circ(x,y,0.125); cross(x,y,0.12)
text(PW/2,PH-0.62,"4 screw holes, 3/8 in from edge (into ring), countersink",8,False,'c')
# vent holes
for i in range(5): circ(PW/2+(i-2)*0.5,PH-1.0,0.125)
text(PW/2,PH-1.28,"5 vent holes, 1/2 in apart",8,False,'c')
# cable notch at bottom
c.setLineWidth(1.2); c.rect(I(ox+PW/2-0.25),I(oy),I(0.5),I(0.25))
text(PW/2,0.33,"Cable notch 1/2 x 1/4",8,False,'c')
# pi hole pattern 2.28 x 0.91 centered
px,py = PW/2,PH/2
for dx in (-1.14,1.14):
    for dy in (-0.455,0.455): circ(px+dx,py+dy,0.1); cross(px+dx,py+dy,0.1)
rect(px-1.28,py-0.59,2.56,1.18,dash=[3,2])
text(px,py-0.9,"Pi Zero 2.56 x 1.18 (dashed). Holes 2.28 x 0.91 apart, 0.10 dia pilot for M2.5 standoffs",8,False,'c')
text(px,py-1.05,"CHECK against your board before drilling. Keep the Pi's USB end toward the notch.",8,False,'c')
text(PW/2,PH+0.15,"Hanger: center a sawtooth hanger on the back plate, about 1 in below the top edge.",8,False,'c')
scale_bar(); c.showPage()

# Page 3: cut list
header("Cut list, materials and assembly","Hardwood or plywood. Inches.")
y=7.2
def para(s,b=False):
    global y; c.setFont("Helvetica-Bold" if b else "Helvetica",10.5); c.drawString(I(0.8),I(y),s); y-=0.27
para("CUT LIST",True)
for s in ["1  Front plate        1/4 x 8-1/4 x 6, window about 6-7/16 x 3-7/8 (cut last)",
          "2  Back plate         1/4 x 8-1/4 x 6, 1/2 x 1/4 bottom notch, 5 vent holes, 4 screw holes",
          "4  Ring strips        3/4 wide x 1 deep, mitered 45 degrees:",
          "                      two at 8-1/4 long edge (6-3/4 inside), two at 6 long edge (4-1/2 inside)"]: para(s)
y-=0.15; para("OVERALL",True); para("8-1/4 x 6 x 1-1/2 in deep. Opening in the ring 6-3/4 x 4-1/2 in; cavity depth 1 in.")
y-=0.15; para("ASSEMBLY",True)
for s in ["1  Dry-fit the panel, ribbon cable and driver board. Handle the panel by its edges.",
          "2  Glue the mitered ring to the front plate. Clamp square. Keep glue out of the opening.",
          "3  Stick 1/8 in wide x 1/16 in thick foam tape around the panel's blank border (not on the",
          "    display area). Press the panel into the opening, face against the front plate.",
          "4  Glue four small blocks (about 1/4 x 1/2 x 1/2) to the ring's inner walls so they just touch",
          "    the panel back. Use a thin scrap as a depth guide. Add a foam pad to each block face.",
          "    Leave the ribbon cable side clear of blocks.",
          "5  Mount the Pi Zero on the back plate on M2.5 standoffs. Plug in the HAT and route the",
          "    ribbon cable gently. Route the power cable through the notch.",
          "6  Screw the back plate to the ring with four screws, then seal the wood and hang it."]: para(s)
c.setFont("Helvetica-Oblique",9); c.drawString(I(0.8),I(0.8),"Panel size from the manufacturer's listing. Measure your own panel and Pi board before cutting.")
c.showPage(); c.save()
