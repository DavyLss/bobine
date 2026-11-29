export const ACTIONS=['handoff','branch','repair','reveal','balance','bridge','domino','orbit','stack','spotlight'];
export function drawAction(h,s,u,span){
 const {g,text,blockText,line,box,circle,palette}=h,[bg,ink,a,b]=palette;
 const p=Math.max(0,Math.min(1,(u-.3)/Math.max(1.8,span-1))),q=p*p*(3-2*p),L=s.labels;
 const label=(v,x,y,w=320)=>blockText(v,x,y,w,32,ink);
 const packet=(x,y)=>{box(x-25,y-20,50,40,1,a);line([[x-25,y-20],[x,y],[x+25,y-20]],1,ink,3);};
 const person=(x,dir)=>{circle(x,290,31,1,ink,5);box(x-35,340,70,110,1,a);line([[x-17,450],[x-28,540]],1,ink,9);line([[x+17,450],[x+28,540]],1,ink,9);line([[x+dir*35,360],[x+dir*65,395],[x+dir*(90+10*Math.sin(q*Math.PI)),390]],1,ink,8);};
 if(s.visual==='handoff'){
  person(200,1);person(800,-1);line([[120,550],[880,550]],1,ink,3);packet(300+400*q,385-75*Math.sin(Math.PI*q));label(L[0],200,620);label(L[1],800,620);if(L[2])label(L[2],500,130,700);
 }else if(s.visual==='branch'){
  line([[300,290],[375,365],[300,440],[225,365],[300,290]],1,a,7);text('?',300,365,58,ink,'center');
  const paths=[[[375,365],[530,365],[650,205],[830,205]],[[375,365],[530,365],[650,525],[830,525]]];
  paths.forEach((path,j)=>{line(path,1,j?a:b,6);box(780,path[3][1]-35,95,70,1,a);label(L[L.length-2+j],735,path[3][1]+80,420);});
  const path=paths[0],lens=path.slice(1).map((v,i)=>Math.hypot(v[0]-path[i][0],v[1]-path[i][1]));let left=q*lens.reduce((a,b)=>a+b,0);
  for(let i=0;i<lens.length;i++){const t=Math.min(1,left/lens[i]);if(left<=lens[i]||i===lens.length-1){packet(path[i][0]+t*(path[i+1][0]-path[i][0]),path[i][1]+t*(path[i+1][1]-path[i][1]));break;}left-=lens[i];}
  if(L[2])label(L[0],250,130,400);text('PARCOURS ILLUSTRATIF',500,715,18,ink,'center');
 }else if(s.visual==='repair'){
  box(110,260,180,210,1,a);box(710,260,180,210,1,a);line([[290,365],[460,365]],1,ink,9);line([[540,365],[710,365]],1,ink,9);
  line(q<.6?[[460,340],[480,390],[500,340],[520,390],[540,340]]:[[460,365],[540,365]],1,q<.6?b:a,7);
  const t=Math.min(1,q/.5),x=650-150*t,y=150+145*t;line([[x-36,y+40],[x+35,y-35]],1,b,16);circle(x+37,y-40,27,1,b,10);
  packet(210+580*Math.max(0,(q-.6)/.4),365);label(L[0],200,550);label(L.at(-1),800,550);if(L[2])label(L[1],500,110,600);
 }else if(s.visual==='reveal'){
  box(120,190,760,370,1,a);for(let j=0;j<3;j++){const x=230+j*265;line([[x,260],[x,480]],1,ink,4);[300,370,440].forEach(y=>circle(x,y,9,1,b,4));}
  const x=780-160*q,y=300+45*q,r=60+95*q;g.fillStyle=bg;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();circle(x,y,r,1,ink,8);line([[x+r*.7,y+r*.7],[x+r*1.2,y+r*1.2]],1,ink,12);line([[x-r*.5,y-r*.2],[x+r*.5,y-r*.2]],1,a,6);circle(x,y+r*.3,18,1,b,7);
  label(L[0],250,110,400);label(L[1],520,650,720);if(L[2])label(L[2],260,590,300);
 }else if(s.visual==='bridge'){
  box(100,420,250,150,1,a);box(650,420,250,150,1,a);line([[350,420],[650,420]],q,a,20);
  for(let x=370;x<650;x+=60)line([[x,420],[x,520]],q,ink,4);
  const cross=Math.max(0,(q-.4)/.6);packet(190+620*cross,370-30*Math.sin(Math.PI*cross));label(L[0],230,620);label(L[1],770,620);if(L[2])label(L[2],500,160,600);
 }else if(s.visual==='domino'){
  for(let j=0;j<5;j++){const t=Math.max(0,Math.min(1,(q*1.8-j*.18)/.5)),angle=t*1.05,x=150+j*150,y=530;
   g.save();g.translate(x,y);g.rotate(angle);g.fillStyle=j%2?a:b;g.fillRect(0,-160,42,160);g.strokeStyle=ink;g.strokeRect(0,-160,42,160);g.restore();}
  line([[90,540],[940,540]],1,ink,4);label(L[0],220,150);label(L[1],770,650);if(L[2])label(L[2],500,230,600);
 }else if(s.visual==='orbit'){
  g.beginPath();g.ellipse(500,390,310,210,0,0,Math.PI*2);g.strokeStyle=ink;g.lineWidth=3;g.stroke();circle(500,390,65,1,a,10);label(L[0],500,95,700);
  for(let j=0;j<3;j++){const angle=q*Math.PI*1.2+j*Math.PI*2/3,x=500+310*Math.cos(angle),y=390+210*Math.sin(angle);line([[500,390],[x,y]],1,j%2?a:b,4);circle(x,y,30,1,a,8);}
  label(L[1],500,690,700);if(L[2])label(L[2],500,130,650);
 }else if(s.visual==='stack'){
  for(let j=0;j<4;j++){const t=Math.max(0,Math.min(1,(q-j*.17)/.4)),y=550-j*95-(1-t)*230;if(t>0)box(230+j*20,y,540-j*40,75,1,j%2?a:b);}
  label(L[0],500,100,700);label(L[1],500,680,700);if(L[2])label(L[2],500,145,650);
 }else if(s.visual==='spotlight'){
  for(let j=0;j<3;j++)circle(200+j*300,370,40+(j===1?55*q:0),1,j%2?a:b,10);
  const r=140-30*q;circle(500,370,r,1,ink,6);line([[500+r*.7,370+r*.7],[500+r*1.2,370+r*1.2]],1,ink,10);
  label(L[0],200,590);label(L[1],500,130,650);if(L[2])label(L[2],800,590);
 }else{
  const angle=-.22*(1-q)+Math.sin(q*Math.PI*3)*.08*(1-q),ends=[-280,280].map(dx=>[500+dx*Math.cos(angle),310+dx*Math.sin(angle)]);
  line([[500,330],[420,600],[580,600],[500,330]],1,a,7);line(ends,1,ink,12);circle(500,310,17,1,b,7);
  ends.forEach(([x,y],j)=>{line([[x,y],[x-70,y+170],[x+70,y+170],[x,y]],1,ink,4);box(x-65,y+130,130,40,1,j?a:b);label(L[j],x,110,370);});packet(220+560*q,560-100*Math.sin(Math.PI*q));text('ARBITRAGE ILLUSTRATIF - SANS MESURE',500,710,18,ink,'center');
 }
}
