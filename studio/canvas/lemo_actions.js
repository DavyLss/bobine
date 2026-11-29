// Bobine scenes using actual Lemo-Opuscar MIT mechanics and character animation.
import {gearPts,meshAngle,explodeOf} from './vendor/lemo/mechanics.js';
import {drawPerson,caseBox} from './vendor/lemo/kit.js';
import {ss,seg,lerp} from './vendor/lemo/lib.js';
export const LEMO_ACTIONS=['mechanism','exploded','workshop'];
export function drawLemoAction(h,s,u,span){
 const {g,line,box,circle,blockText,palette:P}=h,[bg,ink,a,b]=P,L=s.labels,p=ss(seg(u,.25,Math.max(2,span-.7)));
 const label=(v,x,y,w=390)=>blockText(v,x,y,w,32,ink);
 if(s.visual==='mechanism'){
  const centers=[[350,370],[550,370]],rotation=p*Math.PI*.85,second=meshAngle(rotation,24,16,...centers);
  [[24,rotation,a],[16,second,b]].forEach(([teeth,rot,color],i)=>{
   const pts=gearPts(...centers[i],teeth,10,rot);g.beginPath();pts.forEach(([x,y],j)=>j?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=color;g.fill();g.strokeStyle=ink;g.lineWidth=4;g.stroke();
   circle(...centers[i],22,1,ink,5);const r=teeth*5;line([centers[i],[centers[i][0]+r*.65*Math.cos(rot),centers[i][1]+r*.65*Math.sin(rot)]],1,ink,6);
  });
  label(L[0],280,590);label(L[1],710,590);if(L[2])label(L[2],500,130,750);
 }else if(s.visual==='exploded'){
  // Original machine timing, mapped to three generic components instead of its crane.
  const E=ss(seg(p,0,.48))*(1-ss(seg(p,.55,1)));
  line([[500,110],[500,640]],1,b,2);
  [['base',510,0],['mast',370,-115],['big',230,-140]].forEach(([part,y,offset],j)=>{
   const e=explodeOf(part,E),yy=y+offset*e,xx=500+(j-1)*120*e;
   box(xx-170,yy-40,340,80,1,j%2?a:b);line([[xx-170,yy+40],[xx-145,yy+65],[xx+195,yy+65],[xx+170,yy+40]],1,ink,3);
   label(L[j%L.length],xx,yy,290);
  });
 }else{
  const walk=ss(seg(p,0,.33)),place=ss(seg(p,.78,1)),lift=ss(seg(p,.35,.7))-.15*place,x=220+330*walk+150*place,base=610,height=300;
  line([[90,625],[920,625]],1,ink,4);box(680,330,200,35,1,b);line([[710,365],[710,610]],1,ink,8);line([[850,365],[850,610]],1,ink,8);
  g.save();g.translate(x,base);drawPerson(g,{h:height,top:a,legs:ink,bagc:b},{walking:(p>0&&p<.33)||(p>.78&&p<1),phase:walk*20+place*5,lift,caseUp:false});g.restore();
  caseBox(g,lerp(x,760,place),lerp(base+lerp(-.62,-1.22,lift)*height,300,place),height,{bagc:b});
  label(L[0],230,710);label(L[1],770,710);if(L[2])label(L[2],500,130,750);
 }
}
