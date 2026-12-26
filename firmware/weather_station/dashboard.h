#pragma once
#include <pgmspace.h>
// Single-page dashboard. Served from flash. Reads /api/current and /api/history.
const char DASH_HTML[] PROGMEM = R"rawliteral(<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Weather station</title>
<style>
:root{--bg:#0f1720;--card:#18222e;--fg:#e8eef4;--mut:#8da0b3;--acc:#4cc2ff;--ok:#4cd080;--bad:#ff6b6b}
@media(prefers-color-scheme:light){:root{--bg:#eef2f6;--card:#fff;--fg:#14202b;--mut:#5b6b7b;--acc:#0a7fc2}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:12px max(12px,env(safe-area-inset-right)) 28px max(12px,env(safe-area-inset-left))}
header{display:flex;justify-content:space-between;align-items:center;margin:2px 2px 10px}h1{font-size:18px;margin:0}
button{background:var(--card);color:var(--fg);border:1px solid #3a4a5c;border-radius:16px;padding:6px 12px;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}
.card{background:var(--card);border-radius:14px;padding:12px 14px}.card h2{margin:0 0 4px;font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--mut)}
.big{font-size:38px;font-weight:700;line-height:1.05}.unit{font-size:16px;color:var(--mut);font-weight:500;margin-left:2px}.sub{color:var(--mut);font-size:14px;margin-top:4px}
.wide{grid-column:1/-1}.row{display:flex;gap:14px;align-items:center}
canvas{width:100%;height:150px;display:block}.chart h2{display:flex;justify-content:space-between}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;background:var(--bad)}.dot.ok{background:var(--ok)}
footer{color:var(--mut);font-size:12px;margin:14px 2px;line-height:1.7}
</style></head><body>
<header><h1>Weather station</h1><button id="u">Switch units</button></header>
<div class="grid">
<div class="card"><h2>Temperature</h2><div class="big"><span id="t">--</span><span class="unit" id="tu"></span></div><div class="sub">Feels like <span id="fl">--</span> &middot; Dew point <span id="dp">--</span></div></div>
<div class="card"><h2>Humidity</h2><div class="big"><span id="rh">--</span><span class="unit">%</span></div><div class="sub" id="rhs"></div></div>
<div class="card"><h2>Pressure</h2><div class="big"><span id="p">--</span><span class="unit" id="pu"></span></div><div class="sub" id="pt">--</div></div>
<div class="card"><h2>Wind</h2><div class="row"><div><div class="big"><span id="w">--</span><span class="unit" id="wu"></span></div><div class="sub">Gust (1 h) <span id="g">--</span> &middot; 2 min avg <span id="wa">--</span></div></div>
<svg id="rose" width="64" height="64" viewBox="-32 -32 64 64"><circle r="30" fill="none" stroke="#8da0b3" stroke-opacity=".5"/><text y="-21" font-size="9" text-anchor="middle" fill="#8da0b3">N</text><g id="arrow"><path d="M0-22L6 8L0 3L-6 8Z" fill="#4cc2ff"/></g></svg></div><div class="sub">From <b id="wd">--</b></div></div>
<div class="card"><h2>Rain</h2><div class="big"><span id="rd">--</span><span class="unit" id="ru"></span></div><div class="sub">Today &middot; last hour <span id="rh1">--</span> &middot; rate <span id="rr">--</span></div></div>
<div class="card"><h2>UV index</h2><div class="big" id="uv">--</div><div class="sub" id="uvs"></div></div>
<div class="card"><h2>Light</h2><div class="big"><span id="lx">--</span><span class="unit">lux</span></div></div>
<div class="card chart wide"><h2><span>Wind direction</span><span id="c8m"></span></h2><canvas id="c8" style="height:250px"></canvas><div class="sub" id="c8p" style="margin-top:6px"></div></div>
<div class="card chart wide"><h2><span>Temperature</span><span id="c1m"></span></h2><canvas id="c1"></canvas></div>
<div class="card chart wide"><h2><span>Humidity</span><span id="c2m"></span></h2><canvas id="c2"></canvas></div>
<div class="card chart wide"><h2><span>Pressure</span><span id="c3m"></span></h2><canvas id="c3"></canvas></div>
<div class="card chart wide"><h2><span>Wind average and gust</span><span id="c4m"></span></h2><canvas id="c4"></canvas></div>
<div class="card chart wide"><h2><span>Rain rate (line: 1 h average)</span><span id="c5m"></span></h2><canvas id="c5"></canvas></div>
<div class="card chart wide"><h2><span>UV index</span><span id="c6m"></span></h2><canvas id="c6"></canvas></div>
<div class="card wide chart" id="tidecard" style="display:none"><h2><span>Tides</span><span id="tst"></span></h2><div class="row"><div><div class="big"><span id="tn">--</span><span class="unit" id="tnu"></span></div><div class="sub" id="ts"></div></div><div class="sub" id="tl" style="margin-left:auto;text-align:right"></div></div><canvas id="c7"></canvas></div>
</div>
<footer><span class="dot" id="dot"></span><span id="st">connecting</span><br><span id="sn"></span></footer>
<script>
const $=id=>document.getElementById(id);
let imp=localStorage.getItem('imp')!=='0',cur=null,hist=null;
const U=()=>imp?{t:'\u00B0F',p:'mb',w:'mph',r:'in'}:{t:'\u00B0C',p:'mb',w:'m/s',r:'mm'};
const cv={t:c=>imp?c*1.8+32:c,p:h=>h,w:m=>imp?m*2.23694:m,r:m=>imp?m/25.4:m};
const f=(x,d)=>x==null||isNaN(x)?'--':x.toFixed(d);
function render(){const u=U();if(!cur)return;const c=cur;
$('tu').textContent=u.t;$('pu').textContent=u.p;$('wu').textContent=u.w;$('ru').textContent=u.r;
$('t').textContent=f(cv.t(c.t_c),1);$('fl').textContent=f(cv.t(c.feels_c),0)+u.t;$('dp').textContent=f(cv.t(c.dew_c),0)+u.t;
$('rh').textContent=f(c.rh,0);$('rhs').textContent=c.rh>=95?'Fog or rain likely':c.rh<30?'Dry air':'';
$('p').textContent=f(c.p_hpa,1);
$('pt').textContent=c.trend_hpa==null?'':(c.trend_hpa>1?'Rising':c.trend_hpa<-1?'Falling':'Steady')+' ('+(c.trend_hpa>0?'+':'')+f(c.trend_hpa,1)+' in 3 h)';
$('w').textContent=f(cv.w(c.wind_avg_ms),1);$('g').textContent=f(cv.w(c.gust_ms),1);$('wa').textContent=f(cv.w(c.wind_avg_ms),1);
$('wd').textContent=c.wind_dir==null?'--':c.wind_dir_name+' '+Math.round(c.wind_dir_avg)+'\u00B0';
$('arrow').setAttribute('transform','rotate('+(((c.wind_dir_avg||0)+180)%360)+')');
$('rd').textContent=f(cv.r(c.rain_day_mm),imp?2:1);$('rh1').textContent=f(cv.r(c.rain_hr_mm),imp?2:1)+' '+u.r;$('rr').textContent=f(cv.r(c.rain_rate_mmh),imp?2:1)+' '+u.r+'/h';
$('uv').textContent=f(c.uvi,1);const x=c.uvi;$('uvs').textContent=x==null?'':x<3?'Low':x<6?'Moderate':x<8?'High':x<11?'Very high':'Extreme';
$('uv').style.color=x==null?'':x<3?'#4cd080':x<6?'#ffd24c':x<8?'#ff9a3c':'#ff5a5a';
$('lx').textContent=c.lux==null?'--':c.lux>=1000?(c.lux/1000).toFixed(1)+'k':c.lux.toFixed(0);
$('dot').className='dot ok';$('st').textContent='Updated '+new Date().toLocaleTimeString()+' \u00B7 Wi-Fi '+c.rssi+' dBm \u00B7 up '+Math.floor(c.uptime/3600)+' h';
$('sn').textContent='Sensors: SHT41 '+(c.sensors.sht?'ok':'MISSING')+', BMP580 '+(c.sensors.bmp?'ok':'MISSING')+', LTR390 '+(c.sensors.ltr?'ok':'MISSING');}
function chart(id,series,opt){const cvs=$(id),d=window.devicePixelRatio||1,W=cvs.clientWidth,H=cvs.clientHeight;cvs.width=W*d;cvs.height=H*d;const g=cvs.getContext('2d');g.scale(d,d);
const col=getComputedStyle(document.body).getPropertyValue('--mut'),n=series[0].v.length;if(n<2){g.fillStyle=col;g.fillText('Collecting data (a point every 5 minutes)',10,20);return;}
let all=[];series.forEach(s=>s.v.forEach(x=>{if(x!=null)all.push(x)}));let lo=Math.min(...all),hi=Math.max(...all);if(opt.zero)lo=0;if(hi-lo<(opt.min||1)){const m=(hi+lo)/2;lo=m-(opt.min||1)/2;hi=m+(opt.min||1)/2;}if(opt.zero)lo=0;
const L=38,R=6,T=6,B=18,pw=W-L-R,ph=H-T-B;g.font='11px system-ui';g.fillStyle=col;g.strokeStyle=col;g.globalAlpha=1;
for(let i=0;i<=3;i++){const y=T+ph*i/3;let val=hi-(hi-lo)*i/3;if(Math.abs(val)<1e-9)val=0;g.globalAlpha=.25;g.beginPath();g.moveTo(L,y);g.lineTo(W-R,y);g.stroke();g.globalAlpha=1;g.fillText(val.toFixed(opt.d||0),2,y+4);}
const now=cur&&cur.time>1e9?cur.time:null;for(let i=0;i<=4;i++){const k=Math.round((n-1)*i/4);const lab=now?new Date((now-(n-1-k)*hist.step)*1000).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'}):'-'+Math.round((n-1-k)*hist.step/3600)+' h';g.fillText(lab,Math.min(W-52,Math.max(L-10,L+pw*k/(n-1)-22)),H-3);}
series.forEach(s=>{g.strokeStyle=s.c;g.fillStyle=s.c;g.lineWidth=2;if(s.bars!==undefined?s.bars:opt.bars){const bw=Math.max(1,pw/n-1);s.v.forEach((x,i)=>{if(x==null)return;const h=ph*(x-lo)/(hi-lo);g.fillRect(L+pw*i/n,T+ph-h,bw,h);});}else{g.beginPath();let st=false;s.v.forEach((x,i)=>{if(x==null){st=false;return}const X=L+pw*i/(n-1),Y=T+ph-ph*(x-lo)/(hi-lo);if(!st){g.moveTo(X,Y);st=true}else g.lineTo(X,Y)});g.stroke();}});
cvs._a=[id,series,opt];if(cvs._hi!=null){const h=Math.min(cvs._hi,n-1),X=L+pw*h/(n-1);g.save();g.strokeStyle=col;g.globalAlpha=.7;g.setLineDash([3,3]);g.beginPath();g.moveTo(X,T);g.lineTo(X,T+ph);g.stroke();g.restore();
series.forEach(s=>{const x=s.v[h];if(x==null)return;g.fillStyle=s.c;g.beginPath();g.arc(X,T+ph-ph*(x-lo)/(hi-lo),3.5,0,7);g.fill();});
const tm=now?new Date((now-(n-1-h)*hist.step)*1000).toLocaleString([],{weekday:'short',hour:'numeric',minute:'2-digit'}):'-'+Math.round((n-1-h)*hist.step/60)+' min';
const tx=tm+'   '+series.map(s=>s.v[h]==null?'--':s.v[h].toFixed(opt.d||0)).join(' / ');g.font='bold 11px system-ui';const tw=g.measureText(tx).width,bx=X>W/2?X-tw-14:X+6;
g.fillStyle=getComputedStyle(cvs.closest('.card')).backgroundColor;g.globalAlpha=.92;g.fillRect(bx-3,T,tw+10,17);g.globalAlpha=1;g.fillStyle=getComputedStyle(document.body).getPropertyValue('--fg');g.textAlign='left';g.fillText(tx,bx+2,T+12);}}

function tideFt(ev,t){for(let i=0;i<ev.length-1;i++){if(t>=ev[i].t&&t<ev[i+1].t){const f=(t-ev[i].t)/(ev[i+1].t-ev[i].t);return ev[i].ft+(ev[i+1].ft-ev[i].ft)*(1-Math.cos(Math.PI*f))/2;}}return null;}
function tides(){const c=cur;if(!c||!c.tides||c.tides.length<2||!(c.time>1e9)){$('tidecard').style.display='none';return;}
$('tidecard').style.display='';const ev=c.tides,now=c.time,m=imp?1:0.3048,un=imp?'ft':'m';
$('tst').textContent=c.tide_station;const h=tideFt(ev,now);let st='';
for(let i=0;i<ev.length-1;i++)if(now>=ev[i].t&&now<ev[i+1].t)st=ev[i+1].ty=='H'?'Rising':'Falling';
$('tn').textContent=h==null?'--':st;$('tnu').textContent='';$('ts').textContent=h==null?'':(h*m).toFixed(1)+' '+un+' now (estimate)';
const nx=ev.filter(e=>e.t>now).slice(0,4);const tf=t=>new Date(t*1000).toLocaleTimeString([],{hour:'numeric',minute:'2-digit'});
$('tl').innerHTML=nx.map(e=>(e.ty=='H'?'High ':'Low ')+tf(e.t)+' &middot; '+(e.ft*m).toFixed(1)+' '+un).join('<br>');
const cvs=$('c7'),d=window.devicePixelRatio||1,W=cvs.clientWidth,H=cvs.clientHeight;cvs.width=W*d;cvs.height=H*d;const g=cvs.getContext('2d');g.scale(d,d);
const col=getComputedStyle(document.body).getPropertyValue('--mut'),t0=now-6*3600,t1=now+30*3600,pts=[];
for(let t=t0;t<=t1;t+=600){const y=tideFt(ev,t);if(y!=null)pts.push([t,y*m]);}if(pts.length<2)return;
let lo=Math.min(...pts.map(p=>p[1])),hi=Math.max(...pts.map(p=>p[1]));const pad=(hi-lo)*0.1||0.5;lo-=pad;hi+=pad;
const L=30,R=6,T=6,B=18,pw=W-L-R,ph=H-T-B,X=t=>L+pw*(t-t0)/(t1-t0),Y=v=>T+ph-ph*(v-lo)/(hi-lo);
g.font='11px system-ui';g.fillStyle=col;g.strokeStyle=col;
for(let i=0;i<=2;i++){const v=lo+(hi-lo)*i/2,y=Y(v);g.globalAlpha=.25;g.beginPath();g.moveTo(L,y);g.lineTo(W-R,y);g.stroke();g.globalAlpha=1;g.fillText(v.toFixed(1),2,y+4);}
for(let k=0;k<=3;k++){const t=t0+(t1-t0)*k/3;g.fillText(new Date(t*1000).toLocaleTimeString([],{hour:'numeric'}),Math.min(W-34,X(t)-12),H-3);}
g.beginPath();pts.forEach((p,i)=>i?g.lineTo(X(p[0]),Y(p[1])):g.moveTo(X(p[0]),Y(p[1])));g.strokeStyle='#4c8dff';g.lineWidth=2;g.stroke();
g.globalAlpha=.2;g.lineTo(X(pts[pts.length-1][0]),T+ph);g.lineTo(X(pts[0][0]),T+ph);g.fillStyle='#4c8dff';g.fill();g.globalAlpha=1;
g.strokeStyle=col;g.setLineDash([3,3]);g.beginPath();g.moveTo(X(now),T);g.lineTo(X(now),T+ph);g.stroke();g.setLineDash([]);
ev.forEach(e=>{if(e.t>t0&&e.t<t1){g.fillStyle=e.ty=='H'?'#4cc2ff':'#ffd24c';g.beginPath();g.arc(X(e.t),Y(e.ft*m),3.5,0,7);g.fill();}});}

function rose(){const c=cur;if(!c)return;const cvs=$('c8'),d=window.devicePixelRatio||1,W=cvs.clientWidth,H=cvs.clientHeight;cvs.width=W*d;cvs.height=H*d;const g=cvs.getContext('2d');g.scale(d,d);
const col=getComputedStyle(document.body).getPropertyValue('--mut'),fg=getComputedStyle(document.body).getPropertyValue('--fg'),cx=W/2,cy=H/2+2,R=Math.min(W,H)/2-22;
const P=(deg,r)=>[cx+r*Math.sin(deg*Math.PI/180),cy-r*Math.cos(deg*Math.PI/180)];
g.strokeStyle=col;g.fillStyle=col;g.lineWidth=1;g.font='12px system-ui';g.textAlign='center';g.textBaseline='middle';
[0.5,1].forEach(f=>{g.globalAlpha=.35;g.beginPath();g.arc(cx,cy,R*f,0,7);g.stroke();});
for(let i=0;i<16;i++){const a=i*22.5,[x1,y1]=P(a,R),[x2,y2]=P(a,R-(i%4?4:9));g.globalAlpha=.5;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke();}
g.globalAlpha=1;[['N',0],['E',90],['S',180],['W',270]].forEach(([t,a])=>{const [x,y]=P(a,R+13);g.fillStyle=t=='N'?'#ff6b6b':col;g.font='bold 13px system-ui';g.fillText(t,x,y);});
if(hist&&hist.dir){const NM=['N','NNE','NE','ENE','E','ESE','SE','SSE','S','SSW','SW','WSW','W','WNW','NW','NNW'];const bins=new Array(16).fill(0);let calm=0,tot=0;hist.dir.forEach((v,i)=>{if(v==null||hist.wind[i]==null)return;tot++;if(hist.wind[i]>0.5)bins[Math.round(v/22.5)%16]++;else calm++;});const mx=Math.max(...bins),wn=tot-calm;
if(mx>0){bins.forEach((b,i)=>{if(!b)return;const r=R*0.92*b/mx,a0=(i*22.5-9)*Math.PI/180-Math.PI/2,a1=(i*22.5+9)*Math.PI/180-Math.PI/2;g.globalAlpha=.55;g.fillStyle='#4cc2ff';g.beginPath();g.moveTo(cx,cy);g.arc(cx,cy,r,a0,a1);g.closePath();g.fill();});
const top=bins.indexOf(mx),pc=b=>Math.round(100*b/wn);$('c8m').textContent='Most common: '+NM[top]+' '+pc(mx)+'% (24 h)';
bins.forEach((b,i)=>{if(pc(b)<5)return;const r=Math.min(R*0.92*b/mx+10,R-6),[x,y]=P(i*22.5,r);g.globalAlpha=1;g.fillStyle=fg;g.font='bold 10px system-ui';g.textAlign='center';g.fillText(pc(b)+'%',x,y+3);});g.textAlign='left';
$('c8p').textContent=bins.map((b,i)=>[b,i]).filter(a=>a[0]).sort((a,b)=>b[0]-a[0]).slice(0,5).map(a=>NM[a[1]]+' '+pc(a[0])+'%').join(' \u00b7 ')+' \u00b7 calm '+Math.round(100*calm/tot)+'%';}}
g.globalAlpha=1;const dv=c.wind_dir_avg;if(dv!=null){const [tx,ty]=P(dv,R-6),[bx,by]=P(dv,R-24),[ax,ay]=P(dv+10,R-24),[ex,ey]=P(dv-10,R-24);
g.strokeStyle='#ffd24c';g.fillStyle='#ffd24c';g.lineWidth=3;g.beginPath();g.moveTo(cx,cy);g.lineTo(bx,by);g.stroke();g.beginPath();g.moveTo(tx,ty);g.lineTo(ax,ay);g.lineTo(ex,ey);g.closePath();g.fill();
g.fillStyle=fg;g.beginPath();g.arc(cx,cy,3,0,7);g.fill();g.textAlign='left';g.font='bold 16px system-ui';g.fillText(c.wind_dir_name+' '+Math.round(dv)+'\u00B0',4,H-34);g.font='11px system-ui';g.fillStyle=col;g.fillText('wind from, 2 min avg',4,H-16);g.textAlign='center';}
if(c.wind_dir!=null){const [x,y]=P(c.wind_dir,R-2);g.fillStyle='#fff';g.strokeStyle='#14202b';g.lineWidth=1.5;g.beginPath();g.arc(x,y,4,0,7);g.fill();g.stroke();}}
const Z=[288,144,72,36,12],ZL=['24 h','12 h','6 h','3 h','1 h'],zi={c1:0,c2:0,c3:0,c4:0,c5:0,c6:0},sl=(a,id)=>a.slice(-Z[zi[id]]);
function charts(){tides();rose();if(!hist)return;const u=U(),A=(k,id)=>sl(hist[k].map(x=>x==null?null:x),id);
const m=(id,a)=>$(id).textContent=a+' \u00b7 '+ZL[zi[id.slice(0,2)]]+' (tap)';
chart('c1',[{v:A('t','c1').map(cv.t),c:'#ff8a4c'}],{d:0,min:4});m('c1m',u.t);
chart('c2',[{v:A('rh','c2'),c:'#4cc2ff'}],{d:0,min:10});m('c2m','%');
chart('c3',[{v:A('p','c3').map(cv.p),c:'#b48cff'}],{d:0,min:3});m('c3m',u.p);
chart('c4',[{v:A('gust','c4').map(cv.w),c:'#ffd24c'},{v:A('wind','c4').map(cv.w),c:'#4cd080'}],{d:0,min:4,zero:true});m('c4m',u.w);
const rate=hist.rain.map(x=>x==null?null:x*12),roll=rate.map((x,i)=>{let s=0,k=0;for(let j=Math.max(0,i-11);j<=i;j++)if(rate[j]!=null){s+=rate[j];k++}return k?s/k:null});
chart('c5',[{v:sl(rate,'c5').map(x=>x==null?null:cv.r(x)),c:'#4c8dff',bars:true},{v:sl(roll,'c5').map(x=>x==null?null:cv.r(x)),c:'#ff5c8a',bars:false}],{d:imp?2:1,min:imp?0.1:2,zero:true});m('c5m',u.r+'/h');
chart('c6',[{v:A('uvi','c6'),c:'#ff9a3c'}],{d:1,min:2,zero:true});}
['c1','c2','c3','c4','c5','c6'].forEach(id=>{const e=$(id);e.style.cursor='pointer';e.style.touchAction='pan-y';
const ix=ev=>{const r=e.getBoundingClientRect(),a=e._a;if(!a)return null;const n=a[1][0].v.length,L=38,pw=r.width-L-6;return Math.max(0,Math.min(n-1,Math.round((ev.clientX-r.left-L)/pw*(n-1))));};
e.addEventListener('pointermove',ev=>{if(ev.pointerType==='mouse'||ev.buttons){e._hi=ix(ev);charts();}});
e.addEventListener('pointerleave',()=>{if(e._hi!=null){e._hi=null;charts();}});
e.addEventListener('pointerup',ev=>{if(ev.pointerType!=='mouse')setTimeout(()=>{e._hi=null;charts();},2500);});
e.addEventListener('click',()=>{zi[id]=(zi[id]+1)%Z.length;e._hi=null;charts();});});
async function poll(){try{const r=await fetch('/api/current');cur=await r.json();render();charts();}catch(e){$('dot').className='dot';$('st').textContent='No connection';}}
async function loadHist(){try{const r=await fetch('/api/history');hist=await r.json();charts();}catch(e){}}
$('u').onclick=()=>{imp=!imp;localStorage.setItem('imp',imp?'1':'0');render();charts();};
addEventListener('resize',charts);poll();loadHist();setInterval(poll,1000);setInterval(loadHist,60000);
</script></body></html>)rawliteral";
