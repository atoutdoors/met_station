import schemdraw, schemdraw.elements as elm
from schemdraw import Drawing
schemdraw.use('matplotlib')
FS=9
def lab(d,x,y,t,fs=FS,ha='left',bold=False): d.add(elm.Label().at((x,y)).label(t,fontsize=fs,halign=ha,valign='center',font='DejaVu Sans'))

def L(d,x,y,t,fs=FS-1,ha='left'): lab(d,x,y,t,fs,ha)
def inputs():
    d=Drawing(unit=2.2,fontsize=FS,lw=1.2)
    specs=[('1','D1 (GPIO3)','Wind vane','vane','R1','R4','C1','CLU1','CLD1'),
           ('2','D2 (GPIO4)','Anemometer','sw','R2','R5','C2','CLU2','CLD2'),
           ('3','D3 (GPIO5)','Rain gauge','sw','R3','R6','C3','CLU3','CLD3')]
    for i,(n,pin,name,kind,rp,rs,cc,cu,cd) in enumerate(specs):
        oy=-i*9.4; top,bot,mid=oy+6,oy,oy+3; x=8
        d.add(elm.Line().at((-6.5,top)).to((17.5,top)).color('#b03030'))
        d.add(elm.Line().at((-6.5,bot)).to((17.5,bot)).color('#333'))
        L(d,-6.4,top+.5,'3V3',FS); L(d,-6.4,bot-.5,'GND',FS)
        L(d,-6.4,top+1.9,'Input %s: %s'%(n,name),FS+1)
        d.add(elm.Resistor().at((x,top)).to((x,mid))); L(d,x+.5,(top+mid)/2,'%s  10 k pull-up'%rp)
        d.add(elm.Dot().at((x,mid)))
        d.add(elm.Line().at((x,mid)).to((3,mid)))
        if kind=='sw':
            d.add(elm.Switch().at((3,mid)).to((3,bot)))
            L(d,3.6,(mid+bot)/2,'reed switch on P%s'%n)
        else:
            d.add(elm.Resistor().at((3,mid)).to((3,bot))); L(d,3.6,(mid+bot)/2,'vane 0.7 k to 120 k, P1')
            d.add(elm.Dot().at((3,mid)))
            d.add(elm.Line().at((3,mid)).to((-1,mid)))
            d.add(elm.Resistor().at((-1,mid)).to((-1,bot))); L(d,-1.5,(mid+bot)/2,'30 k  R7+R8+R9\n(3 x 10 k)',ha='right')
            d.add(elm.Dot().at((-1,mid)))
        d.add(elm.Resistor().at((x,mid)).to((x+3.5,mid))); L(d,x+.4,mid+.75,'%s  1 k'%rs)
        px=x+3.5; d.add(elm.Dot().at((px,mid)))
        d.add(elm.Diode().at((px,mid)).to((px,top))); L(d,px+.5,(top+mid)/2,'%s BAT85'%cu)
        d.add(elm.Diode().at((px,bot)).to((px,mid))); L(d,px+.5,(mid+bot)/2,'%s BAT85'%cd)
        cx=px+4.3
        d.add(elm.Line().at((px,mid)).to((cx,mid)))
        d.add(elm.Capacitor().at((cx,mid)).to((cx,bot))); L(d,cx+.5,(mid+bot)/2,'%s\n100 nF'%cc)
        d.add(elm.Dot().at((cx,mid)))
        d.add(elm.Line().at((cx,mid)).to((cx+1.6,mid))); d.add(elm.Dot(open=True).at((cx+1.6,mid)))
        L(d,cx+1.9,mid,'XIAO '+pin,FS)
    return d

def box(d,x0,y0,x1,y1):
    for a,b in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): d.add(elm.Line().at(a).to(b))

def power():
    d=Drawing(unit=2.2,fontsize=FS,lw=1.2)
    top,bot=6,0
    d.add(elm.Line().at((-1,bot)).to((27,bot)).color('#333')); L(d,-1,bot-.5,'GND',FS)
    L(d,0,top+2.4,'12 V input and 5 V supply',FS+1)
    d.add(elm.Dot(open=True).at((0,top))); L(d,-.2,top+.7,'J1 +12 V')
    d.add(elm.Resistor().at((0,top)).to((3.5,top))); L(d,.3,top-.8,'F1 RXEF020 fuse')
    d.add(elm.Dot().at((3.5,top)))
    d.add(elm.Zener().at((3.5,bot)).to((3.5,top))); L(d,4,3,'TVS P6KE18A')
    d.add(elm.Line().at((3.5,top)).to((5.5,top)))
    d.add(elm.Diode().at((5.5,top)).to((8.5,top))); L(d,5.5,top+.7,'D1 1N5819')
    d.add(elm.Dot().at((8.5,top)))
    d.add(elm.Capacitor().at((8.5,top)).to((8.5,bot))); L(d,9,2.4,'C7\n100 nF')
    d.add(elm.Line().at((8.5,top)).to((11,top))); d.add(elm.Dot().at((11,top)))
    d.add(elm.Capacitor(polar=True).at((11,top)).to((11,bot))); L(d,11.5,2.4,'C8\n47 uF 25 V')
    d.add(elm.Line().at((11,top)).to((14,top)))
    box(d,14,top-1.4,17.5,top+1.4)
    L(d,14.25,top,'VIN',FS-1); L(d,15.4,top+.55,'VOUT',FS-1); L(d,14.3,top-.55,'U1 R-78E5.0-0.5',FS-3); L(d,15.0,top-1.1,'GND',FS-2)
    d.add(elm.Line().at((15.75,top-1.4)).to((15.75,bot)))
    d.add(elm.Line().at((17.5,top)).to((19.5,top))); d.add(elm.Dot().at((19.5,top)))
    d.add(elm.Capacitor(polar=True).at((19.5,top)).to((19.5,bot))); L(d,20,2.4,'C10\n47 uF 10 V')
    d.add(elm.Line().at((19.5,top)).to((22,top))); d.add(elm.Dot().at((22,top)))
    d.add(elm.Capacitor().at((22,top)).to((22,bot))); L(d,22.5,2.4,'C9\n100 nF')
    d.add(elm.Line().at((22,top)).to((23.2,top)))
    d.add(elm.Diode().at((23.2,top)).to((26,top))); L(d,23.2,top+.7,'D2 1N5819')
    d.add(elm.Dot(open=True).at((26,top))); L(d,26.3,top,'XIAO 5V pin')
    # lower: 3V3 and I2C
    y0=-3.5; g=-9.5
    d.add(elm.Line().at((-1,g)).to((27,g)).color('#333')); L(d,-1,g-.5,'GND',FS)
    L(d,0,y0+2.2,'XIAO 3V3 pin, decoupling and I2C cable',FS+1)
    d.add(elm.Dot(open=True).at((0,y0))); L(d,-.2,y0+.7,'XIAO 3V3')
    d.add(elm.Line().at((0,y0)).to((24,y0)).color('#b03030'))
    d.add(elm.Dot().at((3,y0))); d.add(elm.Capacitor(polar=True).at((3,y0)).to((3,g))); L(d,3.5,-6.5,'C11\n47 uF')
    d.add(elm.Dot().at((7,y0))); d.add(elm.Capacitor().at((7,y0)).to((7,g))); L(d,7.5,-6.5,'C12\n100 nF')
    L(d,10,y0+.7,'3V3 also feeds the three 10 k pull-ups and the three BAT85 upper diodes',FS-2)
    for yy,t,r in ((y0-2.4,'XIAO D4 (GPIO6) SDA','blue'),(y0-4.4,'XIAO D5 (GPIO7) SCL','yellow')):
        d.add(elm.Dot(open=True).at((10,yy))); d.add(elm.Line().at((10,yy)).to((24,yy))); L(d,9.8,yy+.6,t,FS-1)
        d.add(elm.Dot(open=True).at((24,yy)))
    d.add(elm.Dot(open=True).at((24,y0))); d.add(elm.Dot(open=True).at((24,g)))
    L(d,24.4,y0,'cable red: 3V3',FS-1); L(d,24.4,y0-2.4,'cable blue: SDA',FS-1); L(d,24.4,y0-4.4,'cable yellow: SCL',FS-1); L(d,24.4,g,'cable black: GND',FS-1)
    L(d,0,g-1.6,'The STEMMA QT cable goes to the BMP580, then out through the box gland to the UV housing and the SHT41. The boards have their own I2C pull-ups.',FS-2)
    return d

for name,fn in (('schematic_inputs',inputs),('schematic_power',power)):
    d=fn(); d.save(name+'.png',dpi=150); print(name)
