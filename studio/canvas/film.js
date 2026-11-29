import {PHYSICAL_ACTIONS,drawPhysicalAction} from './lemo_physical.js';
import {MORE_ACTIONS,drawLemoMore} from './lemo_more.js';
import {LEMO_ACTIONS,drawLemoAction} from './lemo_actions.js';
import {ACTIONS,drawAction} from './actions.js';
// Bobine's parameterised scenes. Upstream MIT helpers: vendor/lemo/LICENSE.txt.
import {ss,seg,lerp,eo} from './vendor/lemo/lib.js';
import {Iso,tri} from './vendor/lemo/engine.js';
import {drawPerson} from './vendor/lemo/kit.js';
import {drawBlueprint,drawPictograms,drawAssembly,drawFigures,drawTransit} from './lot2.js';
const canvas=document.querySelector('canvas'),g=canvas.getContext('2d');
let film, W,H,vertical,boxes=[];
const names={isometrique:'SCÈNES ISOMÉTRIQUES',tableau:'TABLEAU BLANC',swiss:'SWISS MOTION',blueprint:'BLUEPRINT',pictogrammes:'PICTOGRAMMES ANIMÉS',chaine:'CHAÎNE DE PRODUCTION',personnages:'PERSONNAGES DESSINÉS',metro:'PLAN DE MÉTRO'};
const colors={isometrique:['#F1EEE5','#263631','#317C70','#BE603E'],tableau:['#FCFCF7','#293E48','#236EAC','#C9533C'],swiss:['#EEEDE7','#181818','#D53524','#181818'],blueprint:['#153452','#E8F4FF','#306E9A','#9AD8EE'],pictogrammes:['#F4C647','#252E3B','#224D87','#C74D34'],chaine:['#172A32','#F2F0E8','#28766E','#E5AF48'],personnages:['#F5F3F9','#302C40','#6451A0','#BE5A45'],metro:['#14213B','#EDF3FA','#BD4937','#46B4A3']};
function text(s,x,y,size=32,color,align='left',weight=600){g.font=`${weight} ${size}px Arial, sans-serif`;g.fillStyle=color||colors[film.theme][1];g.textAlign=align;g.textBaseline='middle';g.fillText(s,x,y);const w=g.measureText(s).width,x0=x-(align==='center'?w/2:align==='right'?w:0),m=g.getTransform(),pts=[[x0,y-size*.6],[x0+w,y-size*.6],[x0+w,y+size*.6],[x0,y+size*.6]].map(([a,b])=>m.transformPoint({x:a,y:b}));boxes.push({text:s,x0:Math.min(...pts.map(p=>p.x)),y0:Math.min(...pts.map(p=>p.y)),x1:Math.max(...pts.map(p=>p.x)),y1:Math.max(...pts.map(p=>p.y))});}
function lines(s,width,size,weight=700){g.font=`${weight} ${size}px Arial, sans-serif`;let rows=[],row='';for(const w of String(s).split(/\s+/)){const next=(row+' '+w).trim();if(row&&g.measureText(next).width>width){rows.push(row);row=w;}else row=next;}if(row)rows.push(row);return rows;}
function fit(s,width,size,max=3){let rows;do{rows=lines(s,width,size);if(rows.length<=max&&rows.every(r=>g.measureText(r).width<=width))return {rows,size};size-=2;}while(size>16);return {rows,size};}
function blockText(s,x,y,width,size=32,color,align='center'){const f=fit(s,width,size);for(let i=0;i<f.rows.length;i++)text(f.rows[i],x,y+i*f.size*1.2,f.size,color,align);return f;}
function line(points,p=1,color='#293E48',width=5){let lengths=[],sum=0;for(let i=1;i<points.length;i++){let n=Math.hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1]);lengths.push(n);sum+=n;}let left=sum*Math.max(0,Math.min(1,p));g.beginPath();g.moveTo(...points[0]);for(let i=1;i<points.length&&left>0;i++){let q=Math.min(1,left/(lengths[i-1]||1));g.lineTo(lerp(points[i-1][0],points[i][0],q),lerp(points[i-1][1],points[i][1],q));left-=lengths[i-1];}g.strokeStyle=color;g.lineWidth=width;g.lineCap='round';g.lineJoin='round';g.stroke();}
function box(x,y,w,h,p,color){line([[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]],p,color);}
function circle(x,y,r,p,color,width=5){g.beginPath();g.arc(x,y,r,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.max(.001,p));g.strokeStyle=color;g.lineWidth=width;g.stroke();}
function arrow(x,y,x2,y2,p,color){let xx=lerp(x,x2,p),yy=lerp(y,y2,p);line([[x,y],[xx,yy]],1,color);if(p>.95){let a=Math.atan2(y2-y,x2-x);line([[xx-16*Math.cos(a-.5),yy-16*Math.sin(a-.5)],[xx,yy],[xx-16*Math.cos(a+.5),yy-16*Math.sin(a+.5)]],1,color);}}
function icon(label,x,y,p,color){
 const s=label.toLowerCase();
 if(/test|vérif|valid|action/.test(s)){box(x-48,y-58,96,116,p,color);line([[x-24,y],[x-3,y+24],[x+30,y-25]],ss(seg(p,.5,1)),color,7);}
 else if(/erreur|panne|problème|défaut/.test(s)){line([[x,y-56],[x+62,y+50],[x-62,y+50],[x,y-56]],p,color);if(p>.75)text('!',x,y+12,50,color,'center');}
 else if(/serveur|prod|système/.test(s)){box(x-60,y-60,120,120,p,color);line([[x-60,y-20],[x+60,y-20]],p,color);line([[x-60,y+20],[x+60,y+20]],p,color);}
 else if(/code|dévelop|application/.test(s)){box(x-68,y-55,136,100,p,color);line([[x-86,y+55],[x+86,y+55]],p,color);if(p>.8)text('</>',x,y,32,color,'center');}
 else {circle(x,y,52,p,color);line([[x-27,y+2],[x+27,y+2]],p,color);line([[x,y-27],[x,y+27]],p,color);}
}
function whiteboard(scene,u,span){
 const ink=colors.tableau[1],accent=colors.tableau[2],labels=scene.labels,n=labels.length;
 const rows=['steps','question'].includes(scene.visual);
 if(scene.visual==='target'){
  [180,118,56].forEach((r,j)=>circle(500,330,r,ss(seg(u,.1+j*.25,.9+j*.25)),j===2?accent:ink,4));
  arrow(790,100,500,330,ss(seg(u,1.2,2.2)),accent);blockText(labels[0],500,620,800,39);return;
 }
 for(let j=0;j<n;j++){
  const x=rows?500:170+j*660/Math.max(1,n-1),y=rows?140+j*210:330,p=ss(seg(u,j*.42,j*.42+.9));
  if(rows){box(65,y-62,870,138,p,ink);if(p>.7){text(String(j+1).padStart(2,'0'),125,y+6,45,accent);blockText(labels[j],540,y,680,39);}}
  else {if(p>.01)icon(labels[j],x,y,p,j===1?accent:ink);if(p>.65)blockText(labels[j],x,465,270,32);if(j<n-1&&scene.visual!=='compare'&&scene.visual!=='chart')arrow(x+83,330,x+660/(n-1)-83,330,ss(seg(u,.8+j*.42,1.4+j*.42)),accent);}
 }
 if(['flow','cycle','people'].includes(scene.visual)){
  const p=ss(seg(u,1.4,Math.max(2.4,span-1.2))),x=170+660*p;
  box(x-22,170,44,34,1,accent);if(scene.visual==='cycle')line([[830,570],[830,650],[170,650],[170,570]],ss(seg(u,2.6,span-.5)),accent);
 }
 if(scene.visual==='chart'){line([[100,610],[900,610]],ss(seg(u,.1,1)),ink);text('SCHÉMA ILLUSTRATIF - SANS MESURE',500,680,20,ink,'center');}
}
function swiss(scene,u,span){
 const ink='#181818',red='#D53524',labels=scene.labels,n=labels.length,p=ss(seg(u,.1,.7));
 // A typographic poster occupies the whole visual field; no enclosing cards.
 if(scene.visual==='target'){
  for(let j=0;j<3;j++){g.beginPath();g.arc(500,325,(210-j*65)*ss(seg(u,j*.18,j*.18+.7)),0,Math.PI*2);g.fillStyle=j%2?colors.swiss[0]:red;g.fill();}
  blockText(labels[0],500,640,850,48,ink);return;
 }
 if(['steps','question'].includes(scene.visual)){
  for(let j=0;j<n;j++){const a=eo(seg(u,j*.32,j*.32+.6)),y=125+j*220;g.save();g.globalAlpha=a;text(String(j+1).padStart(2,'0'),65-(1-a)*75,y,120,red);blockText(labels[j],270,y-15,655,48,ink,'left');g.fillStyle=ink;g.fillRect(65,y+97,870*a,3);g.restore();}return;
 }
 for(let j=0;j<n;j++){
  const x=165+j*670/Math.max(1,n-1),a=ss(seg(u,j*.3,j*.3+.65));
  g.save();g.translate(x,305+(1-a)*170);g.globalAlpha=a;g.fillStyle=j===1?ink:red;
  if(j%2){g.beginPath();g.arc(0,0,92,0,Math.PI*2);g.fill();}else{g.rotate((1-a)*Math.PI/2);g.fillRect(-92,-92,184,184);}
  text(String(j+1).padStart(2,'0'),0,0,64,'#EEEDE7','center',700);g.restore();
  if(a>.7)blockText(labels[j],x,490,285,36,ink);
 }
 if(['flow','cycle','people'].includes(scene.visual)){
  const q=ss(seg(u,1.15,Math.max(2.3,span-1.1)));g.fillStyle=ink;g.fillRect(165,640,670,3);g.fillStyle=red;g.fillRect(155+670*q,625,25,32);
  if(scene.visual==='cycle')arrow(835,715,165,715,ss(seg(u,2.8,span-.3)),red);
 }
 if(scene.visual==='chart')text('COMPARAISON ILLUSTRATIVE - SANS DONNÉES CHIFFRÉES',500,690,19,ink,'center');
}
function isometric(scene,u,span){
 const iso=new Iso(g,1000,780);iso.cam={x:0,y:0,z:0,k:62};
 iso.box(-5,-2.8,-.26,10,5.6,.26,tri('#C8D9D4'),{layer:0});
 const labels=scene.labels,n=labels.length,kind=scene.visual,p=ss(seg(u,.6,Math.max(2,span-1.3)));
 for(let j=0;j<n;j++){
  const x=-3.5+j*7/Math.max(1,n-1),y=-.7,h=1.1*ss(seg(u,j*.22,j*.22+.8));
  iso.box(x-.65,y-.7,0,1.3,1.4,Math.max(.01,h),tri(j===1?'#BE603E':'#317C70'));
  // A fixed workstation/prop, with an explicit process label rather than airport scenery.
  iso.box(x-.45,y-.48,h+.02,.9,.12,.65,tri('#384B4B'));
  const travelling=j===0&&['flow','people'].includes(kind),px=travelling?-3.5+7*p:x+.8,py=travelling?1.5:y+1;
  iso.bill(px,py,0,gg=>drawPerson(gg,{h:2.35,top:j===1?'#B16C46':'#64889A',legs:'#3E4851',hairLong:j===1},{walking:travelling&&p>0&&p<1,phase:p*22,lift:travelling?.35:ss(seg(u,.8+j*.25,1.5+j*.25))*(1-ss(seg(u,2.2+j*.2,2.8+j*.2))),caseUp:false}));
 }
 if(['flow','cycle','people'].includes(kind)){
  let q=p;if(kind==='cycle'&&p>.65)q=1-(p-.65)/.35;else if(kind==='cycle')q=p/.65;
  iso.box(-3.05+7*q,1.5,.95,.5,.5,.45,tri('#D8AB49'));
 }else if(['steps','question'].includes(kind)){
  for(let j=0;j<n;j++){let x=-3.5+j*7/Math.max(1,n-1);iso.box(x-.35,1.5,0,.7,.7,.6*ss(seg(u,1+j*.6,1.5+j*.6))+.01,tri('#D8AB49'));}
 }else if(kind==='target')iso.box(-.4,1.2,0,.8,.8,1.9*p+.01,tri('#D8AB49'));
 iso.flush();
 for(let j=0;j<n;j++){
  const x=-3.5+j*7/Math.max(1,n-1),[sx,sy]=iso.P(x,-.7,2.65);
  if(u>.35+j*.22)blockText(labels[j],sx,sy-15,280,29,'#263631');
 }
 if(kind==='chart')text('SCÈNE ILLUSTRATIVE - SANS MESURE',500,745,19,'#52635C','center');
}
function caption(t){
 const group=film.groups.find(ws=>ws[0].start-.04<=t&&t<=ws.at(-1).end+.13);if(!group)return;
 let size=vertical?53:46,limit=vertical?900:610;g.font=`600 ${size}px Arial`;let s=group.map(w=>w.text).join(' ');
 while(g.measureText(s).width>limit&&size>20){size-=2;g.font=`600 ${size}px Arial`;}
 const cx=vertical?W/2:355,cy=vertical?1530:770,total=g.measureText(s).width;let x=cx-total/2;
 for(const w of group){const ww=g.measureText(w.text).width;const active=w.start-.02<=t&&t<=w.end+.05;if(active){g.fillStyle=colors[film.theme][2];g.fillRect(x-5,cy-size*.65,ww+10,size*1.3);}text(w.text,x,cy,size,active?'#FFFFFF':colors[film.theme][1]);g.font=`600 ${size}px Arial`;x+=ww+g.measureText(' ').width;}
}
window.setup=data=>{film=data;vertical=data.format==='reel';W=canvas.width=vertical?1080:1920;H=canvas.height=vertical?1920:1080;window.DUR=data.duration;};
window.render=t=>{
 if(!film)throw Error('Film non initialisé');boxes=[];
 let k=0;for(let j=0;j<film.timing.length;j++)if(t>=film.timing[j].start)k=j;
 const scene=film.scenes[k],u=Math.max(0,t-film.timing[k].start),span=film.timing[k].end-film.timing[k].start;
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle=colors[film.theme][0];g.fillRect(0,0,W,H);
 text('BOBINE / '+names[film.theme],75,75,22,colors[film.theme][1]);
 const title=fit(scene.title,vertical?920:575,vertical?76:65,3),tx=75,ty=vertical?185:210;
 for(let i=0;i<title.rows.length;i++)text(title.rows[i],tx,ty+i*title.size*1.16,title.size,undefined,'left',700);
 boxes.push({id:'title',text:scene.title,x0:tx,y0:ty-title.size*.6,x1:tx+(vertical?920:575),y1:ty+title.rows.length*title.size*1.16});
 if(film.theme==='swiss'){g.fillStyle=colors.swiss[2];g.fillRect(75,vertical?390:500,vertical?930:540,8);}
 g.save();g.translate(vertical?40:770,vertical?465:110);g.scale(vertical?1:1.06,vertical?1:1.06);
 const extra={blueprint:drawBlueprint,pictogrammes:drawPictograms,chaine:drawAssembly,personnages:drawFigures,metro:drawTransit};
 if(PHYSICAL_ACTIONS.includes(scene.visual))drawPhysicalAction({g,text,blockText,line,box,circle,arrow,icon,palette:colors[film.theme]},scene,u,span);
 else if(MORE_ACTIONS.includes(scene.visual))drawLemoMore({g,text,blockText,line,box,circle,arrow,icon,palette:colors[film.theme]},scene,u,span);
 else if(LEMO_ACTIONS.includes(scene.visual))drawLemoAction({g,text,blockText,line,box,circle,arrow,icon,palette:colors[film.theme]},scene,u,span);
 else if(ACTIONS.includes(scene.visual))drawAction({g,text,blockText,line,box,circle,arrow,icon,palette:colors[film.theme]},scene,u,span);
 else if(extra[film.theme])extra[film.theme]({g,text,blockText,line,box,circle,arrow,icon,palette:colors[film.theme]},scene,u,span);
 else ({tableau:whiteboard,swiss,isometrique:isometric})[film.theme](scene,u,span);
 g.restore();caption(t);
 text(`${String(k+1).padStart(2,'0')} / ${String(film.scenes.length).padStart(2,'0')}`,75,H-110,23,colors[film.theme][1]);
 g.fillStyle=colors[film.theme][2];g.fillRect(75,H-75,(W-150)*Math.min(1,t/film.duration),5);
};
window.TEXTS=()=>boxes;
window.READY=true;
