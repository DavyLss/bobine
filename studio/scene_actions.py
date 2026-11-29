"""Action vocabulary shared by scenario planning and the Pillow renderers."""
import math,re,unicodedata
from PIL import Image,ImageDraw
import motion as m

ACTIONS=('handoff','branch','repair','reveal','balance')
VISUALS=('flow','cycle','compare','steps','target','people','chart','question',*ACTIONS)

def plan_actions(scenes):
    """Choose supported actions from the narrative, not from random decoration."""
    rules=[('repair',r'corrig|repar|resou|retabl|restaur'),('branch',r'\bsi\b|choisi|choix|alternative|selon'),
           ('handoff',r'transmet|partag|pass.*relais|echang|confie|collabor'),('reveal',r'observ|inspect|detail|diagnost|identif|examin|journal'),
           ('balance',r'compromis|arbitr|equilibr|prioris|\bcout|contrepartie')]
    changes=[];previous=None
    for i,scene in enumerate(scenes):
        original=scene['visual'];text=' '.join([scene.get('title',''),scene.get('text','')])
        text=''.join(c for c in unicodedata.normalize('NFD',text.lower()) if not unicodedata.combining(c))
        matches=[kind for kind,pattern in rules if re.search(pattern,text)]
        # Keep a visual conclusion. Never add an unrelated action merely to fill a quota.
        selected=original
        if i<len(scenes)-1 and original not in ACTIONS:
            selected=next((kind for kind in matches if kind!=previous),original)
        scene['visual']=selected
        if selected!=original:changes.append({'plan':i+1,'before':original,'after':selected,'reason':'Action compatible avec le texte'})
        previous=selected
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
