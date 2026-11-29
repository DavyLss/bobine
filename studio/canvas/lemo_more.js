// Bobine scenes. Lemo geometry is MIT, see vendor/lemo/PROVENANCE.json.
import {Stroke,ribbon} from './vendor/lemo/marker.js';
import {rounded,pointAt,dirAt,subPath} from './vendor/lemo/routes.js';
import {ss,seg,lerp} from './vendor/lemo/lib.js';
export const MORE_ACTIONS=['marker','reroute','conveyor'];
const inkStroke=new Stroke([170,480,310,350,440,400,610,220,800,280],{w:12,jitter:0,smooth:2,seed:41});
inkStroke.t0=0;inkStroke.t1=1;
const bypass=rounded([[300,400],[410,230],[630,230],[740,400],[870,400]],35);
export function drawLemoMore(h,s,u,span){
 const {g,line,box,circle,blockText,palette:P}=h,[bg,ink,a,b]=P,L=s.labels,p=ss(seg(u,.25,Math.max(2,span-.7)));
 const label=(v,x,y,w=390)=>blockText(v,x,y,w,32,ink);
 if(s.visual==='marker'){
  line([[100,560],[900,560]],1,ink,3);line([[120,580],[120,170]],1,ink,3);
  const q=inkStroke.prog(p),length=q*inkStroke.len,tip=inkStroke.at(length);
  g.beginPath();ribbon(g,inkStroke,length,1);g.fillStyle=a;g.fill();
  if(p<.95){g.save();g.translate(...tip);g.rotate(-.65);g.fillStyle=b;g.fillRect(-12,-75,24,65);g.beginPath();g.moveTo(-12,-10);g.lineTo(0,5);g.lineTo(12,-10);g.closePath();g.fill();g.restore();}
  label(L[0],230,660);label(L[1],760,660);if(L[2])label(L[2],500,100,750);
 }else if(s.visual==='reroute'){
  line([[130,400],[870,400]],1,b,4);box(435,345,130,110,1,b);line([[450,360],[550,440]],1,b,7);line([[550,360],[450,440]],1,b,7);
  const q=ss(seg(p,.2,.95));g.beginPath();subPath(g,bypass,0,q*bypass.total);g.strokeStyle=a;g.lineWidth=9;g.stroke();
  const travel=p<.2?p/.2*(170/740):null;
  const pos=travel===null?pointAt(bypass,q*bypass.total):[130+740*travel,400],angle=travel===null?dirAt(bypass,q*bypass.total):0;
  g.save();g.translate(...pos);g.rotate(angle);g.fillStyle=a;g.fillRect(-28,-18,56,36);g.restore();
  circle(130,400,36,1,ink,3);circle(870,400,36,1,ink,3);label(L[0],210,650);label(L[1],790,650);if(L[2])label(L[2],500,120,750);
 }else{
  // Port of assembly-line-diagram/demo/body.js belt2: rollers + phased spokes.
  const belt=(x0,x1,y)=>{line([[x0,y],[x1,y]],1,ink,28);line([[x0,y],[x1,y]],1,bg,20);
   for(let x=x0+8;x<x1-6;x+=32){circle(x,y,6.5,1,ink,2);const ph=p*14;line([[x-Math.cos(ph)*4.55,y-Math.sin(ph)*4.55],[x+Math.cos(ph)*4.55,y+Math.sin(ph)*4.55]],1,a,2);}};
  belt(110,890,500);box(425,190,150,225,1,ink);line([[500,415],[500,470]],1,ink,10);
  const x=150+700*p,processed=p>.5,size=processed?45:32;
  if(processed){g.fillStyle=a;g.fillRect(x-size,500-size*2,size*2,size*2);}else{g.fillStyle=b;g.beginPath();g.arc(x,500-size,size,0,Math.PI*2);g.fill();}
  const press=ss(seg(p,.35,.5))*(1-ss(seg(p,.5,.65)));box(410,415+55*press,180,30,1,b);
  label(L[0],220,650);label(L[1],780,650);if(L[2])label(L[2],500,110,750);
 }
}
