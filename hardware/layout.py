# Suggested perfboard layout, grid units of 2.54 mm; board 27 x 19 holes (70 x 50 mm)
U=2.54
comps={}   # ref -> dict(kind, pins{name:(gx,gy)}, label, body(gx0,gy0,gx1,gy1))
def add(ref,kind,pins,label,body): comps[ref]=dict(kind=kind,pins=pins,label=label,body=body)
names=['VANE','WIND','RAIN']
for k in range(3):
    g=1+4*k
    add(f'R{1+k}','res',{'A':(g,16),'B':(g,12)},'10k pull-up',(g-.45,12,g+.45,16))
    add(f'R{4+k}','res',{'A':(g,10),'B':(g,6)},'1k series',(g-.45,6,g+.45,10))
    add(f'C{1+k}','cap',{'A':(g+1,6),'B':(g+1,4)},'100 nF',(g+.6,4,g+1.4,6))
    add(f'CLU{k+1}','diode',{'A':(g+2,6),'K':(g+2,10)},'BAT85 to 3V3',(g+1.65,6,g+2.35,10))
    add(f'CLD{k+1}','diode',{'A':(g+2,1),'K':(g+2,4)},'BAT85 to GND',(g+1.65,1,g+2.35,4))
    add(f'P{1+k}','pad',{'N':(g+1,12),'G':(g+1,1)},names[k]+' wires',(g+.6,11.6,g+1.4,12.4))
add('R7','res',{'A':(13,17),'B':(13,13)},'10k',(12.55,13,13.45,17))
add('R8','res',{'A':(13,12),'B':(13,8)},'10k',(12.55,8,13.45,12))
add('R9','res',{'A':(13,7),'B':(13,3)},'10k',(12.55,3,13.45,7))
xi=dict(L=16,R=23)
xp={'D0':(16,17),'D1':(16,16),'D2':(16,15),'D3':(16,14),'D4':(16,13),'D5':(16,12),'D6':(16,11),
    '5V':(23,17),'GND':(23,16),'3V3':(23,15),'D10':(23,14),'D9':(23,13),'D8':(23,12),'D7':(23,11)}
add('U2','xiao',xp,'XIAO ESP32-C3',(15.4,10.4,23.6,19.0))
add('J2','hdr',{'3V3':(14,15),'GND':(14,14),'SDA':(14,13),'SCL':(14,12)},'I2C out',(13.55,11.6,14.45,15.4))
add('J1','term',{'+':(15,3),'-':(17,3)},'12 V in',(14.4,1.6,18.0,4.4))
add('F1','fuse',{'A':(15,6),'B':(17,6)},'fuse RXEF020',(14.6,5.4,17.4,6.6))
add('TVS','tvs',{'K':(19,8),'A':(19,4)},'P6KE18A',(18.4,4,19.6,8))
add('D1','diode',{'A':(20,6),'K':(23,6)},'1N5819',(20,5.6,23,6.4))
add('C7','cap',{'A':(21,3),'B':(21,1)},'100 nF',(20.6,1,21.4,3))
add('C8','capE',{'A':(23,3),'B':(24,3)},'47 uF 25 V',(22.5,2.3,24.6,3.7))
add('U1','reg',{'VIN':(24,8),'GND':(25,8),'VOUT':(26,8)},'R-78E5.0',(23.5,5.5,26.6,8.6))
add('C9','cap',{'A':(24,10),'B':(25,10)},'100 nF',(23.8,9.6,25.2,10.4))
add('C10','capE',{'A':(26,4),'B':(26,2)},'47 uF 10 V',(25.4,1.6,26.6,4.4))
add('D2','diode',{'A':(26,11),'K':(26,13)},'1N5819',(25.65,11,26.35,13))
add('C11','capE',{'A':(25,15),'B':(26,15)},'47 uF 3V3',(24.5,14.3,26.6,15.7))
add('C12','cap',{'A':(25,17),'B':(26,17)},'100 nF 3V3',(24.8,16.6,26.2,17.4))
nets={}
def net(n,*pins): nets[n]=list(pins)
for k in range(3):
    g=1+4*k
    net(f'NODE{k}',f'R{1+k}.B',f'R{4+k}.A',f'P{1+k}.N')
    net(f'PIN{k}',f'R{4+k}.B',f'C{1+k}.A',f'CLU{k+1}.A',f'CLD{k+1}.K',f"U2.D{1+k}")
nets['NODE0']+=['R7.A']
nets['VANE30K']=['R7.B','R8.A']; nets['VANE30Kb']=['R8.B','R9.A']
nets['3V3']=['R1.A','R2.A','R3.A','CLU1.K','CLU2.K','CLU3.K','U2.3V3','C11.A','C12.A','J2.3V3']
nets['GND']=['C1.B','C2.B','C3.B','CLD1.A','CLD2.A','CLD3.A','P1.G','P2.G','P3.G','R9.B','U2.GND','J1.-','TVS.A','C7.B','C8.B','U1.GND','C10.B','C11.B','C12.B','J2.GND']
nets['SDA']=['U2.D4','J2.SDA']; nets['SCL']=['U2.D5','J2.SCL']
nets['12V_FUSED']=['J1.+','F1.A']
nets['12V_AFTER_FUSE']=['F1.B','TVS.K','D1.A']
nets['12V_PROT']=['D1.K','C8.A','C7.A','U1.VIN']
nets['5V_REG']=['U1.VOUT','C10.A','C9.A','D2.A']
nets['5V_XIAO']=['D2.K','U2.5V']
if __name__=='__main__':
    # sanity: unique holes, no pin missing, body overlaps
    holes={}
    for r,c in comps.items():
        for p,h in c['pins'].items():
            assert h not in holes,(r,p,h,holes[h]); holes[h]=(r,p)
            assert 0<=h[0]<=26 and 0<=h[1]<=18,(r,p,h)
    for n,ps in nets.items():
        for p in ps:
            r,pn=p.split('.'); assert pn in comps[r]['pins'],p
    refs=list(comps)
    bad=[]
    for i,a in enumerate(refs):
        for b in refs[i+1:]:
            A=comps[a]['body'];B=comps[b]['body']
            if A[0]<B[2] and B[0]<A[2] and A[1]<B[3] and B[1]<A[3]: bad.append((a,b))
    print('overlaps',bad)
