// Bobine adaptations: technical drawing, symbols, conveyor, figure rig and transit map.
// Timing helpers: Lemo-Opuscar (MIT, vendor/lemo/LICENSE.txt). No upstream prompts/assets.
import {ss,seg,lerp} from './vendor/lemo/lib.js';
const phase=(u,span)=>ss(seg(u,.8,Math.max(2.3,span-1)));
function dot(g,x,y,r,color){g.fillStyle=color;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();}
function gear(g,x,y,r,angle,color){g.save();g.translate(x,y);g.rotate(angle);g.strokeStyle=color;g.lineWidth=5;g.beginPath();for(let i=0;i<32;i++){let a=i*Math.PI/16,rr=r*(i%4<2?1:.81);g.lineTo(Math.cos(a)*rr,Math.sin(a)*rr);}g.closePath();g.stroke();g.beginPath();g.arc(0,0,r*.24,0,Math.PI*2);g.stroke();g.restore();}
export function drawBlueprint(c,s,u,span){
 const {g,line,box,circle,arrow,blockText,text,palette:p}=c;
 g.strokeStyle='#254764';g.lineWidth=1;for(let x=35;x<=965;x+=40){g.beginPath();g.moveTo(x,40);g.lineTo(x,725);g.stroke();}for(let y=45;y<730;y+=40){g.beginPath();g.moveTo(35,y);g.lineTo(965,y);g.stroke();}
 const n=s.labels.length,q=phase(u,span),split=s.visual==='compare',rows=['steps','question'].includes(s.visual);
 if(s.visual==='target'){
  [190,125,60].forEach((r,j)=>circle(500,330,r,ss(seg(u,.1+j*.18,.9+j*.18)),p[1],3));arrow(800,80,500,330,q,p[3]);blockText(s.labels[0],500,630,850,36,p[1]);return;
 }
 for(let j=0;j<n;j++){
  const x=rows?500:170+j*660/Math.max(1,n-1),y=rows?145+j*205:325,a=ss(seg(u,j*.25,j*.25+.9));
  if(rows){box(80,y-60,840,130,a,p[1]);if(a>.7){text(`F${j+1}`,135,y+7,34,p[3]);blockText(s.labels[j],555,y,630,35,p[1]);}}
  else{circle(x,y,83,a,p[1],3);if(a>.7){gear(g,x,y,53,q*Math.PI*(j%2?-1:1),p[3]);blockText(s.labels[j],x,490,270,32,p[1]);}
   if(j<n-1&&!split)arrow(x+90,y,x+660/(n-1)-90,y,ss(seg(u,.8+j*.3,1.4+j*.3)),p[3]);}
 }
 if(!rows){line([[100,590],[900,590]],ss(seg(u,.3,1)),p[3],2);line([[100,575],[100,605]],1,p[3],2);line([[900,575],[900,605]],1,p[3],2);text('VUE DE PRINCIPE - SANS ÉCHELLE',500,630,22,p[1],'center');}
 if(s.visual==='cycle')line([[830,575],[830,675],[170,675],[170,575]],ss(seg(u,2,Math.max(3,span-.4))),p[1],3);
 if(s.visual==='chart')text('COMPARAISON ILLUSTRATIVE',500,715,20,p[1],'center');
}
export function drawPictograms(c,s,u,span){
 const {g,icon,blockText,arrow,circle,palette:p}=c,n=s.labels.length,q=phase(u,span),rows=['steps','question'].includes(s.visual);
 if(s.visual==='target'){dot(g,500,330,195,p[2]);dot(g,500,330,125,p[0]);dot(g,500,330,58,p[3]);arrow(800,90,500,330,q,p[1]);blockText(s.labels[0],500,630,850,41,p[1]);return;}
 for(let j=0;j<n;j++){
  let x=rows?190:170+j*660/Math.max(1,n-1),y=rows?130+j*220:330,a=ss(seg(u,j*.28,j*.28+.65));
  g.save();g.translate(x,y+(1-a)*75);g.scale(a||.001,a||.001);dot(g,0,0,95,j%2?p[3]:p[2]);icon(s.labels[j],0,0,1,'#FFFFFF');g.restore();
  if(a>.75)blockText(s.labels[j],rows?550:x,rows?y:505,rows?620:280,rows?40:34,p[1]);
  if(j<n-1&&!rows&&!['compare','chart'].includes(s.visual))arrow(x+110,330,x+660/(n-1)-110,330,ss(seg(u,1+j*.2,1.5+j*.2)),p[1]);
 }
 if(!rows&&['flow','people','cycle'].includes(s.visual)){
  dot(g,170+660*q,650,16,p[2]);if(s.visual==='cycle')circle(500,350,260,ss(seg(u,2,Math.max(3,span-.3))),p[1],3);
 }
}
export function drawAssembly(c,s,u,span){
 const {g,box,line,icon,blockText,text,palette:p}=c,n=s.labels.length,q=phase(u,span),xs=Array.from({length:n},(_,j)=>170+j*660/Math.max(1,n-1));
 // One item crosses a fixed conveyor, stops at an operation and exits. No idle loop.
 box(65,480,870,90,1,p[1]);for(let x=100;x<930;x+=65)gear(g,x,525,19,q*Math.PI*3,p[3]);
 for(let j=0;j<n;j++){
  let x=xs[j],a=ss(seg(u,j*.25,j*.25+.6));
  box(x-85,215,170,190,a,p[1]);if(a>.7){icon(s.labels[j],x,295,1,p[3]);blockText(s.labels[j],x,130,280,32,p[1]);}
  const operation=ss(seg(q,j/n,(j+.2)/n))*(1-ss(seg(q,(j+.55)/n,(j+.85)/n)));
  g.fillStyle=p[3];g.fillRect(x-25,405,50,Math.max(3,55*operation));
  if(s.visual==='compare'||s.visual==='chart'){g.fillStyle=j%2?p[3]:p[2];g.fillRect(x-30,433,60,45);}
 }
 if(!['compare','chart'].includes(s.visual)){
  let travel=s.visual==='cycle'?(q<.65?q/.65:1-(q-.65)/.35):q,x=120+760*travel;
  g.fillStyle=q>.8?p[2]:p[3];g.fillRect(x-28,433,56,45);if(q>.8)line([[x-14,452],[x-2,464],[x+17,440]],1,'#FFFFFF',4);
 }
 text('FLUX ILLUSTRATIF - AUCUNE CADENCE MESURÉE',500,685,21,p[1],'center');
}
function figure(c,x,y,reach,color,walk=0){
 const {g,line}=c;circleHead(g,x,y-160,color);line([[x,y-136],[x,y-62]],1,color,9);
 line([[x,y-65],[x-28-walk*13,y],[x-40-walk*13,y]],1,color,8);line([[x,y-65],[x+28+walk*13,y],[x+40+walk*13,y]],1,color,8);
 line([[x,y-119],[x-35,y-90],[x-54,y-70]],1,color,7);line([[x,y-119],[x+32,y-105-reach*35],[x+65+reach*18,y-90-reach*65]],1,color,7);
}
function circleHead(g,x,y,color){g.beginPath();g.arc(x,y,24,0,Math.PI*2);g.strokeStyle=color;g.lineWidth=8;g.stroke();}
export function drawFigures(c,s,u,span){
 const {g,line,box,arrow,blockText,palette:p}=c,n=s.labels.length,q=phase(u,span),rows=['steps','question'].includes(s.visual);
 const xs=Array.from({length:n},(_,j)=>170+j*660/Math.max(1,n-1));
 line([[65,555],[935,555]],ss(seg(u,0,.7)),p[1],3);
 for(let j=0;j<n;j++){
  const x=xs[j],a=ss(seg(u,j*.2,j*.2+.7)),active=ss(seg(q,j/n,(j+.2)/n))*(1-ss(seg(q,(j+.6)/n,(j+.9)/n)));
  g.save();g.globalAlpha=a;figure(c,x,545,active,j%2?p[2]:p[1]);g.restore();
  if(a>.7)blockText(s.labels[j],x,255,270,34,p[1]);
  if(rows&&q>(j+.4)/n)line([[x-28,645],[x-5,667],[x+36,622]],1,p[2],8);
 }
 if(['flow','people','cycle'].includes(s.visual)){
  let travel=s.visual==='cycle'?(q<.65?q/.65:1-(q-.65)/.35):q,x=170+660*travel;
  box(x-25,365,50,40,1,p[2]);line([[x-25,365],[x,385],[x+25,365]],1,p[2],3);
 }else if(s.visual==='target'){
  const x=xs.at(-1);arrow(180,350,x,350,q,p[2]);
 }else if(s.visual==='compare'||s.visual==='chart'){
  for(let j=0;j<n;j++)box(xs[j]-110,310,220,270,ss(seg(u,.4+j*.2,1+j*.2)),p[2]);
 }
}
function along(points,q){let lengths=[],sum=0;for(let i=1;i<points.length;i++){let d=Math.hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1]);lengths.push(d);sum+=d;}let remaining=sum*q;for(let i=1;i<points.length;i++){if(remaining<=lengths[i-1]){let p=remaining/lengths[i-1];return [lerp(points[i-1][0],points[i][0],p),lerp(points[i-1][1],points[i][1],p)];}remaining-=lengths[i-1];}return points.at(-1);}
export function drawTransit(c,s,u,span){
 const {g,line,blockText,text,palette:p}=c,n=s.labels.length,q=phase(u,span),stops=n===2?[[150,285],[850,465]]:[[150,285],[500,465],[850,465]];
 const route=[[150,285],[320,285],[500,465],[850,465]],loop=[...route,[850,620],[500,620],[320,440],[150,440],[150,285]];
 const points=s.visual==='cycle'?loop:route;
 line(points,1,'#30405A',18);line(points,ss(seg(u,0,1.1)),p[3],10);
 if(['compare','people','chart'].includes(s.visual))line([[150,600],[300,600],[500,400],[850,400]],ss(seg(u,.6,1.6)),p[2],8);
 for(let j=0;j<n;j++){
  const [x,y]=stops[j],a=ss(seg(u,j*.3,j*.3+.7));dot(g,x,y,15*a,p[1]);dot(g,x,y,7*a,p[0]);
  if(a>.8)blockText(s.labels[j],x,y-80,270,32,p[1]);
 }
 const [x,y]=along(points,q);g.fillStyle=p[1];g.fillRect(x-18,y-13,36,26);g.fillStyle=p[2];g.fillRect(x-9,y-5,18,10);
 text('PARCOURS CONCEPTUEL - PAS UNE CARTE RÉELLE',500,725,20,p[1],'center');
}
