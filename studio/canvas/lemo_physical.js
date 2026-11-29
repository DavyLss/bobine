// Bobine action scenes, powered by attributed MIT Lemo geometry.
import {ik,noodle,flapM,foldS} from './vendor/lemo/motion.js';
import {ss,seg,lerp} from './vendor/lemo/lib.js';
export const PHYSICAL_ACTIONS=['unfold','grasp','elastic'];
export function drawPhysicalAction(h,s,u,span){
 const {g,line,box,circle,blockText,palette:P}=h,[bg,ink,a,b]=P,L=s.labels,p=ss(seg(u,.25,Math.max(2,span-.7)));
 const label=(v,x,y,w=390)=>blockText(v,x,y,w,32,ink);
 const poly=(pts,color)=>{g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fillStyle=color;g.fill();g.strokeStyle=ink;g.lineWidth=3;g.stroke();};
 if(s.visual==='unfold'){
  g.fillStyle=b;g.fillRect(260,230,240,300);box(260,230,240,300,1,ink);
  const scale=-foldS(p);g.save();g.translate(500,230);g.transform(...flapM([1,0],scale));g.fillStyle=scale<0?b:a;g.fillRect(0,0,240,300);box(0,0,240,300,1,ink);g.restore();
  line([[500,230],[500,530]],1,ink,4);
  if(p>.65){const q=ss(seg(p,.65,.92));line([[550,370],[590,410],[680,310]],q,ink,10);}
  label(L[0],280,640);label(L[1],730,640);if(L[2])label(L[2],500,100,750);
 }else if(s.visual==='grasp'){
  const reach=ss(seg(p,0,.25)),carry=ss(seg(p,.3,.8)),release=ss(seg(p,.85,1));
  const wrist=[lerp(lerp(400,350,reach),650,carry)-90*release,lerp(lerp(270,440,reach),320,carry)-70*release,0],shoulder=[250,300,0];
  const elbow=ik(shoulder,wrist,220,220,[0,-1,0]);
  line([[120,610],[900,610]],1,ink,4);box(170,540,160,70,1,b);line([[250,540],[250,300]],1,ink,16);
  line([shoulder.slice(0,2),elbow.slice(0,2),wrist.slice(0,2)],1,a,22);
  [shoulder,elbow,wrist].forEach(([x,y])=>circle(x,y,17,1,ink,6));
  const gap=55-15*ss(seg(p,.22,.3))+15*release;
  line([[wrist[0]-gap,wrist[1]],[wrist[0]+gap,wrist[1]]],1,ink,6);
  line([[wrist[0]-gap,wrist[1]],[wrist[0]-gap,wrist[1]+35]],1,ink,6);line([[wrist[0]+gap,wrist[1]],[wrist[0]+gap,wrist[1]+35]],1,ink,6);
  box(610,380,180,25,1,b);line([[640,405],[640,610]],1,ink,7);line([[760,405],[760,610]],1,ink,7);
  box(290,500,120,20,1,b);line([[310,520],[310,610]],1,ink,6);line([[390,520],[390,610]],1,ink,6);
  const x=350+300*carry,y=470-120*carry;g.fillStyle=b;g.fillRect(x-35,y-30,70,60);box(x-35,y-30,70,60,1,ink);
  label(L[0],300,700);label(L[1],760,700);if(L[2])label(L[2],500,30,750);
 }else{
  // One load/release/settle, no endless idle loop.
  const load=ss(seg(p,0,.4)),r=seg(p,.45,1),drop=130*load*(1-r)+35*Math.sin(r*Math.PI*3)*Math.exp(-r*4);
  const center=[500,390+drop];
  box(100,300,60,230,1,ink);box(840,300,60,230,1,ink);
  poly(noodle([160,350],center,22,16,22),a);poly(noodle(center,[840,350],-22,22,16),a);
  line([center,[500,center[1]+50]],1,ink,7);g.fillStyle=b;g.fillRect(450,center[1]+50,100,80);box(450,center[1]+50,100,80,1,ink);
  label(L[0],230,690);label(L[1],770,690);if(L[2])label(L[2],500,110,750);
 }
}
