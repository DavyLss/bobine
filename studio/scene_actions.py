"""Action vocabulary shared by scenario planning and the Pillow renderers."""
import math,re,unicodedata
from PIL import Image,ImageDraw
import motion as m
from lemo_math import gear_points,mesh_angle,explode_of,ik_point,fold_scale

ACTIONS=('handoff','branch','repair','reveal','balance','bridge','domino','orbit','stack','spotlight','mechanism','exploded','workshop','marker','reroute','conveyor','unfold','grasp','elastic')
VISUALS=('flow','cycle','compare','steps','target','people','chart','question',*ACTIONS)

def plan_actions(scenes):
    """Choose supported actions from the narrative, not from random decoration."""
    rules=[('unfold',r'depli|revel|ouvrir|decouvr'),('grasp',r'saisir|saisit|attrap|robot|depos'),('elastic',r'absor|amorti|resilien|souples|elastic'),('marker',r'dessin|trac|schema|esquiss'),('reroute',r'obstacle|contourn|detour|bloqu'),('conveyor',r'traitement|transform|convoy|automat'),('repair',r'corrig|repar|resou|retabl|restaur'),('branch',r'\bsi\b|choisi|choix|alternative|selon'),
           ('handoff',r'transmet|partag|pass.*relais|echang|confie|collabor'),('reveal',r'observ|inspect|detail|diagnost|identif|examin|journal'),
           ('mechanism',r'engren|mecan|coordin|synchron'),('exploded',r'composant|decompos|assembl|architecture'),('workshop',r'manipul|soulev|atelier|deplac'),
           ('bridge',r'reli|connect|lien|pont'),('domino',r'consequence|declench|cascade|impact'),
           ('orbit',r'interact|depend|autour|ecosystem'),('stack',r'construi|ajout|cumul|fondation'),('spotlight',r'essentiel|attention|concentr|important'),
           ('balance',r'compromis|arbitr|equilibr|prioris|\bcout|contrepartie')]
    if len(scenes)>len(VISUALS):raise ValueError(f'{len(scenes)} plans pour {len(VISUALS)} animations : réduire le nombre de plans.')
    changes=[];used={'question'}
    for i,scene in enumerate(scenes):
        original=scene['visual'];text=' '.join([scene.get('title',''),scene.get('text','')])
        text=''.join(c for c in unicodedata.normalize('NFD',text.lower()) if not unicodedata.combining(c))
        matches=[kind for kind,pattern in rules if re.search(pattern,text)]
        if i==len(scenes)-1:selected='question'
        else:
            preferred=[*matches,original,'reveal','spotlight','flow','people','steps','stack','orbit','compare','target','bridge','cycle','domino','chart','balance','branch','handoff','repair','mechanism','exploded','workshop','marker','reroute','conveyor','unfold','grasp','elastic']
            selected=next(kind for kind in preferred if kind in VISUALS and kind not in used)
        scene['visual']=selected;used.add(selected)
        if selected!=original:changes.append({'plan':i+1,'before':original,'after':selected,'reason':'Action narrative disponible, sans répétition dans la vidéo'})
    assert len({s['visual'] for s in scenes})==len(scenes)

    return changes

def draw_action(film,k,u):
    s=film.scenes[k];kind=s['visual'];labels=s['labels'];im=Image.new('RGBA',(1000,760));d=ImageDraw.Draw(im)
    if film.config['theme']=='papier':film.block(d,(5,5,995,755),film.surface,film.ink,10,4)
    ink=film.ink;c=film.colors;span=max(2,film.timing[k]['end']-film.starts[k]);p=m.ease((u-.3)/max(1.8,span-1))
    def box(x,y,w,h,color=None):film.block(d,(x,y,x+w,y+h),color or film.surface,ink,10,4)
    def label(text,x,y,w=300):film.title(d,text,x,y,w,32)
    def dot(x,y,r,color):d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    def packet(x,y):box(x-27,y-22,54,44,c[0]);d.line((x-27,y-22,x,y,x+27,y-22),fill=ink,width=3)
    def actor(x,reach,flip=False):
        dot(x,290,31,ink);box(x-36,340,72,112,c[2])
        d.line((x-18,455,x-28,540),fill=ink,width=9);d.line((x+18,455,x+28,540),fill=ink,width=9)
        direction=-1 if flip else 1;end=x+direction*(70+25*reach)
        d.line((x+direction*32,360,x+direction*55,390,end,400-12*reach),fill=ink,width=8);dot(end,400-12*reach,8,ink)
        d.line((x-direction*32,360,x-direction*50,425),fill=ink,width=8)
    if kind=='handoff':
        actor(200,m.ease(u/.9));actor(800,m.ease((u-span*.5)/.9),True)
        d.line((120,550,880,550),fill=ink,width=3)
        packet(300+400*p,388-75*math.sin(math.pi*p));label(labels[0],200,620);label(labels[1],800,620)
        if len(labels)>2:label(labels[2],500,130,700)
        if p>.9:d.arc((710,270,890,450),200,340,fill=c[0],width=6)
    elif kind=='branch':
        d.polygon([(300,290),(375,365),(300,440),(225,365)],fill=c[0],outline=ink,width=4)
        film.tx(d,300,365,'?',58,ink)
        paths=[[(375,365),(530,365),(650,205),(830,205)],[(375,365),(530,365),(650,525),(830,525)]]
        for j,path in enumerate(paths):
            d.line(path,fill=c[j+1],width=7,joint='curve');box(780,path[-1][1]-35,95,70)
            label(labels[-2+j],735,path[-1][1]+80,420)
        chosen=k%2;path=paths[chosen];lengths=[math.dist(a,b) for a,b in zip(path,path[1:])];left=p*sum(lengths)
        for a,b,length in zip(path,path[1:],lengths):
            q=min(1,left/length);x=m.mix(a[0],b[0],q);y=m.mix(a[1],b[1],q)
            if left<=length:break
            left-=length
        packet(x,y)
        if len(labels)>2:label(labels[0],250,130,400)
        film.tx(d,500,715,'PARCOURS ILLUSTRATIF',20,film.muted)
    elif kind=='repair':
        box(110,260,180,210);box(710,260,180,210)
        d.line((290,365,460,365),fill=c[0],width=10);d.line((540,365,710,365),fill=c[0],width=10)
        fixed=m.ease((p-.2)/.4)
        if fixed<1:
            d.line((460,340,480,390,500,340,520,390,540,340),fill=c[1],width=7)
        else:d.line((460,365,540,365),fill=c[0],width=10)
        toolx=650-150*m.ease(p/.5);tooly=150+145*m.ease(p/.5)
        d.line((toolx-36,tooly+40,toolx+35,tooly-35),fill=c[2],width=17)
        d.arc((toolx+9,tooly-68,toolx+66,tooly-11),0,280,fill=c[2],width=12)
        packet(210+580*m.ease((p-.6)/.4),365)
        label(labels[0],200,550);label(labels[-1],800,550)
        if len(labels)>2:label(labels[1],500,110,600)
    elif kind=='reveal':
        box(120,190,760,370)
        for j in range(3):
            x=230+j*265;d.line((x,260,x,480),fill=film.muted,width=5)
            for yy in [300,370,440]:dot(x,yy,9,c[j])
        x=780-160*p;y=300+45*p;r=60+95*p
        d.ellipse((x-r,y-r,x+r,y+r),fill=film.surface,outline=c[0],width=8)
        d.line((x+r*.7,y+r*.7,x+r*1.2,y+r*1.2),fill=ink,width=12)
        d.line((x-r*.5,y-r*.2,x+r*.5,y-r*.2),fill=ink,width=5)
        dot(x,y+r*.3,18,c[1]);d.line((x,y-r*.1,x,y+r*.05),fill=c[1],width=5)
        label(labels[0],250,110,400);label(labels[1],520,650,720)
        if len(labels)>2:label(labels[2],260,590,300)
    elif kind=='unfold':
        box(260,230,240,300,c[1]);scale=-fold_scale(p);x=500+240*scale
        if abs(scale)>.001:box(min(500,x),230,abs(x-500),300,c[1] if scale<0 else c[0])
        d.line((500,230,500,530),fill=ink,width=4)
        if p>.65:
            q=m.ease((p-.65)/.27);path=[(550,370),(590,410),(680,310)];distance=q*(math.dist(path[0],path[1])+math.dist(path[1],path[2]));drawn=[path[0]]
            for aa,bb in zip(path,path[1:]):
                length=math.dist(aa,bb);t=min(1,distance/length);drawn.append((m.mix(aa[0],bb[0],t),m.mix(aa[1],bb[1],t)))
                if distance<=length:break
                distance-=length
            d.line(drawn,fill=ink,width=10)
        label(labels[0],280,640);label(labels[1],730,640)
        if len(labels)>2:label(labels[2],500,100,750)
    elif kind=='grasp':
        reach=m.ease(p/.25);carry=m.ease((p-.3)/.5);release=m.ease((p-.85)/.15)
        wrist=[m.mix(m.mix(400,350,reach),650,carry)-90*release,m.mix(m.mix(270,440,reach),320,carry)-70*release,0];shoulder=[250,300,0];elbow=ik_point(shoulder,wrist,220,220,[0,-1,0])
        d.line((120,610,900,610),fill=ink,width=4);box(170,540,160,70,c[1]);d.line((250,540,250,300),fill=ink,width=16)
        d.line([tuple(shoulder[:2]),tuple(elbow[:2]),tuple(wrist[:2])],fill=c[0],width=22,joint='curve')
        for x,y,_ in [shoulder,elbow,wrist]:d.ellipse((x-17,y-17,x+17,y+17),outline=ink,width=6)
        gap=55-15*m.ease((p-.22)/.08)+15*release
        d.line((wrist[0]-gap,wrist[1],wrist[0]+gap,wrist[1]),fill=ink,width=6)
        for direction in [-1,1]:d.line((wrist[0]+direction*gap,wrist[1],wrist[0]+direction*gap,wrist[1]+35),fill=ink,width=6)
        box(610,380,180,25,c[1]);box(290,500,120,20,c[1])
        for x,top in [(640,405),(760,405),(310,520),(390,520)]:d.line((x,top,x,610),fill=ink,width=6)
        x=350+300*carry;y=470-120*carry;box(x-35,y-30,70,60,c[1])
        label(labels[0],300,700);label(labels[1],760,700)
        if len(labels)>2:label(labels[2],500,30,750)
    elif kind=='elastic':
        load=m.ease(p/.4);r=max(0,min(1,(p-.45)/.55));drop=130*load*(1-r)+35*math.sin(r*math.pi*3)*math.exp(-r*4);center=(500,390+drop)
        box(100,300,60,230);box(840,300,60,230)
        for aa,bb,bend in [((160,350),center,22),(center,(840,350),-22)]:
            dx=bb[0]-aa[0];dy=bb[1]-aa[1];length=math.hypot(dx,dy);control=((aa[0]+bb[0])/2-dy/length*bend,(aa[1]+bb[1])/2+dx/length*bend)
            points=[((1-t)**2*aa[0]+2*(1-t)*t*control[0]+t*t*bb[0],(1-t)**2*aa[1]+2*(1-t)*t*control[1]+t*t*bb[1]) for t in [j/30 for j in range(31)]]
            d.line(points,fill=c[0],width=20,joint='curve')
        d.line((500,center[1],500,center[1]+50),fill=ink,width=7);box(450,center[1]+50,100,80,c[1])
        label(labels[0],230,690);label(labels[1],770,690)
        if len(labels)>2:label(labels[2],500,110,750)
    elif kind in ('marker','reroute'):
        points=[(170,480),(310,350),(440,400),(610,220),(800,280)] if kind=='marker' else [(300,400),(410,230),(630,230),(740,400),(870,400)]
        q=p-math.sin(math.tau*p)/math.tau*.8 if kind=='marker' else m.ease((p-.2)/.75)
        lengths=[math.dist(a,b) for a,b in zip(points,points[1:])];left=q*sum(lengths);drawn=[points[0]]
        for a,b,length in zip(points,points[1:],lengths):
            t=min(1,max(0,left/length));tip=(m.mix(a[0],b[0],t),m.mix(a[1],b[1],t));drawn.append(tip)
            if left<=length:break
            left-=length
        if kind=='marker':
            d.line((100,560,900,560),fill=ink,width=3);d.line(drawn,fill=c[0],width=12,joint='curve')
            x,y=tip
            if p<.95:d.line((x,y,x+45,y-65),fill=c[1],width=20);dot(x,y,7,c[1])
        else:
            d.line((130,400,870,400),fill=c[1],width=4);box(435,345,130,110)
            d.line((450,360,550,440),fill=c[1],width=7);d.line((550,360,450,440),fill=c[1],width=7)
            d.line(drawn,fill=c[0],width=9,joint='curve')
            x,y=(130+170*p/.2,400) if p<.2 else tip
            box(x-28,y-18,56,36,c[0])
            for x in [130,870]:d.ellipse((x-36,364,x+36,436),outline=ink,width=3)
        label(labels[0],210,650);label(labels[1],790,650)
        if len(labels)>2:label(labels[2],500,120,750)
    elif kind=='conveyor':
        # Port of Lemo assembly-line body.js belt2 roller/spoke geometry.
        d.line((110,500,890,500),fill=ink,width=28);d.line((110,500,890,500),fill=film.surface,width=20)
        for x in range(118,884,32):
            d.ellipse((x-6.5,493.5,x+6.5,506.5),outline=ink,width=2);ph=p*14
            d.line((x-math.cos(ph)*4.55,500-math.sin(ph)*4.55,x+math.cos(ph)*4.55,500+math.sin(ph)*4.55),fill=c[0],width=2)
        box(425,190,150,225);d.line((500,415,500,470),fill=ink,width=10)
        x=150+700*p
        if p>.5:box(x-45,410,90,90,c[0])
        else:d.ellipse((x-32,436,x+32,500),fill=c[1])
        press=m.ease((p-.35)/.15)*(1-m.ease((p-.5)/.15));box(410,415+55*press,180,30,c[1])
        label(labels[0],220,650);label(labels[1],780,650)
        if len(labels)>2:label(labels[2],500,110,750)
    elif kind=='mechanism':
        centers=[(350,370),(550,370)];rotation=p*math.pi*.85;second=mesh_angle(rotation,24,16,*centers)
        for i,(teeth,rot) in enumerate([(24,rotation),(16,second)]):
            x,y=centers[i];d.polygon(gear_points(x,y,teeth,10,rot),fill=c[i],outline=ink,width=4)
            d.ellipse((x-22,y-22,x+22,y+22),outline=ink,width=5)
            d.line((x,y,x+teeth*5*.65*math.cos(rot),y+teeth*5*.65*math.sin(rot)),fill=ink,width=6)
        label(labels[0],280,590);label(labels[1],710,590)
        if len(labels)>2:label(labels[2],500,130,750)
    elif kind=='exploded':
        E=m.ease(p/.48)*(1-m.ease((p-.55)/.45));d.line((500,110,500,640),fill=c[1],width=2)
        for j,(part,y,offset) in enumerate([('base',510,0),('mast',370,-115),('big',230,-140)]):
            e=explode_of(part,E);yy=y+offset*e;xx=500+(j-1)*120*e
            box(xx-170,yy-40,340,80)
            d.line((xx-170,yy+40,xx-145,yy+65,xx+195,yy+65,xx+170,yy+40),fill=ink,width=3)
            label(labels[j%len(labels)],xx,yy-12,290)
    elif kind=='workshop':
        walk=m.ease(p/.33);place=m.ease((p-.78)/.22);lift=m.ease((p-.35)/.35)-.15*place;x=220+330*walk+150*place
        d.line((90,625,920,625),fill=ink,width=4);box(680,330,200,35,c[1])
        d.line((710,365,710,610),fill=ink,width=8);d.line((850,365,850,610),fill=ink,width=8)
        # Pillow adaptation of walking/lifting; Canvas uses the original Lemo rig.
        dot(x,345,28,ink);box(x-32,390,64,100,c[0]);swing=math.sin(walk*20)*22 if 0<p<.33 else 0
        d.line((x-15,490,x-24+swing,610),fill=ink,width=12);d.line((x+15,490,x+24-swing,610),fill=ink,width=12)
        hand_y=450-195*lift
        for direction in [-1,1]:d.line((x+direction*33,405,x+direction*60,hand_y),fill=ink,width=10)
        px=m.mix(x,760,place);py=m.mix(450-195*lift,300,place);box(px-48,py-30,96,60,c[1])
        label(labels[0],230,710);label(labels[1],770,710)
        if len(labels)>2:label(labels[2],500,130,750)
    elif kind=='bridge':
        box(100,420,250,150);box(650,420,250,150)
        d.line((350,420,650,420),fill=c[0],width=round(4+18*p))
        for x in [370,430,490,550,610]:d.line((x,420,x,520),fill=ink,width=4)
        cross=m.ease((p-.4)/.6);packet(190+620*cross,370-30*math.sin(math.pi*cross));label(labels[0],230,620);label(labels[1],770,620)
        if len(labels)>2:label(labels[2],500,160,600)
    elif kind=='domino':
        for j in range(5):
            q=m.ease((p*1.8-j*.18)/.5);angle=q*1.05;x=150+j*150;y=530
            points=[(x,y),(x+42,y),(x+42+160*math.sin(angle),y-160*math.cos(angle)),(x+160*math.sin(angle),y-160*math.cos(angle))]
            d.polygon(points,fill=c[j%3],outline=ink,width=4)
        d.line((90,540,940,540),fill=ink,width=4);label(labels[0],220,150);label(labels[1],770,650)
        if len(labels)>2:label(labels[2],500,230,600)
    elif kind=='orbit':
        d.ellipse((190,180,810,600),outline=ink,width=3);dot(500,390,65,c[0]);label(labels[0],500,95,700)
        for j in range(3):
            angle=p*math.pi*1.2+j*math.pi*2/3;x=500+310*math.cos(angle);y=390+210*math.sin(angle)
            d.line((500,390,x,y),fill=c[j],width=4);dot(x,y,30,c[j])
        label(labels[1],500,690,700)
        if len(labels)>2:label(labels[2],500,130,650)
    elif kind=='stack':
        for j in range(4):
            q=m.ease((p-j*.17)/.4);y=550-j*95-(1-q)*230
            if q>0:box(230+j*20,y,540-j*40,75,c[j%3])
        label(labels[0],500,100,700);label(labels[1],500,680,700)
        if len(labels)>2:label(labels[2],500,145,650)
    elif kind=='spotlight':
        for j in range(3):
            x=200+j*300;r=40+(55*p if j==1 else 0);dot(x,370,r,c[j])
        r=140-30*p;d.ellipse((500-r,370-r,500+r,370+r),outline=ink,width=6)
        d.line((500+r*.7,370+r*.7,500+r*1.2,370+r*1.2),fill=ink,width=10)
        label(labels[0],200,590);label(labels[1],500,130,650)
        if len(labels)>2:label(labels[2],800,590)
    elif kind=='balance':
        angle=-.22*(1-p)+math.sin(p*math.pi*3)*.08*(1-p);cx,cy=500,310
        d.polygon([(500,330),(420,600),(580,600)],fill=c[2],outline=ink,width=4)
        ends=[(cx+dx*math.cos(angle),cy+dx*math.sin(angle)) for dx in [-280,280]]
        d.line((*ends[0],*ends[1]),fill=ink,width=12);dot(cx,cy,17,c[0])
        for j,(x,y) in enumerate(ends):
            d.line((x,y,x-70,y+170,x+70,y+170,x,y),fill=ink,width=4)
            box(x-65,y+130,130,40,c[j]);label(labels[j],x,110,370)
        packet(220+560*p,560-100*math.sin(math.pi*p))
        film.tx(d,500,710,'ARBITRAGE ILLUSTRATIF - SANS MESURE',18,film.muted)
    return im
