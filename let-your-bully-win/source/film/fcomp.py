import sys,os,json,math,random,re,functools
D0=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D0+'/../work')
import comp as K1
from comp import *
FR=os.environ.get('FR',D0+'/fr')
def load():
    import types
    src=open(D0+'/shots.py').read();ns={};L=[]
    def S(id,cue,cam,fn,mv=(1,1.08,.5,.45),fx=(),st=2,blur=3,dark=.9): L.append(dict(id=id,cue=cue,mv=mv,fx=list(fx),st=st,blur=blur,dark=dark))
    def D_(id,cue,card,fx=(),**k): L.append(dict(id=id,cue=cue,card=card,fx=list(fx),k=k))
    z=lambda *a,**k:None
    for l in src.split('\n'):
        if re.match(r"[SD]\('",l):
            e=dict(S=S,D=D_,b=None,full=z,mid=z,clo=z,kfull=z,kclo=z,gclo=z,gful=z);exec(l,e)
    return L
PICK=None
SHL=load();SHD={s['id']:s for s in SHL}
lerp=lambda a,b,t:a+(b-a)*max(0,min(1,t))
eout=lambda t,p=3:1-(1-max(0,min(1,t)))**p
io=lambda t:(lambda q:q*q*(3-2*q))(max(0,min(1,t)))
@functools.lru_cache(4)
def bgl(id,blur,dark):
    p=f'{FR}/{id}_b.png'
    if not os.path.exists(p): return Image.new('RGB',(W,H),(24,20,54))
    b=Image.open(p).convert('RGB').resize((W,H),Image.BICUBIC)
    if blur: b=b.filter(ImageFilter.GaussianBlur(blur))
    return b.point(lambda v:int(v*dark)) if dark!=1 else b
@functools.lru_cache(3)
def fgl(id,i):
    p=f'{FR}/{id}_{i:03d}_f.png'
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None
def zoom(im,z,fx,fy):
    w,h=im.size;cw,ch=w/z,h/z;x=(w-cw)*fx;y=(h-ch)*fy;return im.resize((W,H),Image.BICUBIC,box=(x,y,x+cw,y+ch))
def over(im,col,m): im.paste(Image.new('RGB',(W,H),col),mask=m)
def lay(): l=Image.new('RGBA',(W,H),(0,0,0,0));return l,ImageDraw.Draw(l)
def put(im,l,xy=(0,0)): im.paste(l,(int(xy[0]),int(xy[1])),l)
def grad(cx,cy,rx,ry,p=1.5):
    y,x=np.mgrid[0:H//8,0:W//8]*8.0;d=np.hypot((x-cx)/rx,(y-cy)/ry);return Image.fromarray((np.clip(1-d,0,1)**p*255).astype('uint8')).resize((W,H),Image.BILINEAR)
def fade(m,k): return m.point(lambda v:int(v*max(0,min(1,k))))
def crackpts(seed,x,y,a,L,n=9):
    r=random.Random(seed);P=[(x,y)];out=[]
    for i in range(n):
        a2=a+r.uniform(-.8,.8);x+=math.cos(a2)*L/n;y+=math.sin(a2)*L/n;P.append((x,y))
        if L>120 and r.random()<.55: out+=crackpts(seed*7+i,x,y,a+r.choice((-1,1))*r.uniform(.5,1.2),L*r.uniform(.25,.45),5)
    return [P]+out
def crack(im,x,y,a,L,k,seed=1,col=(18,10,24),n=5,w=11):
    l,d=lay();r=random.Random(seed)
    for q in range(n):
        for P in crackpts(seed*31+q,x,y,a+6.283*q/n+r.uniform(-.3,.3) if n>1 else a,L*r.uniform(.6,1)):
            m=max(2,int(len(P)*min(1,k*1.2)+1));Q=P[:m]
            for j in range(len(Q)-1): ww=max(2,int(w*(1-j/len(P))));d.line([(Q[j][0]+4,Q[j][1]+4),(Q[j+1][0]+4,Q[j+1][1]+4)],fill=(255,240,220,120),width=ww);d.line([Q[j],Q[j+1]],fill=col+(255,),width=ww)
    put(im,l)
def dust(im,x,y,amt,t,seed=2,col=(236,208,172)):
    if amt<=0: return
    r=random.Random(seed);l=Image.new('L',(W//4,H//4));d=ImageDraw.Draw(l)
    for i in range(int(46*min(1.3,amt))):
        a=r.uniform(-1,1);px=(x*W+a*W*.75*(.35+.65*eout(t/1.2)))/4;py=(y*H-r.random()*H*.42*eout(t/1.8)*(1-abs(a)*.6))/4;R=(60+150*r.random())*(.5+.7*eout(t/1.4))/4;d.ellipse((px-R,py-R,px+R,py+R),fill=int(150*min(1,amt)))
    l=l.filter(ImageFilter.GaussianBlur(7)).resize((W,H),Image.BICUBIC);over(im,col,fade(l,.95))
def bubble(im,s,x,y,age,rot):
    k=1.35-.35*min(1,age/.10);f=fnt('l',int(74*k));w=f.getlength(s);l=Image.new('RGBA',(int(w+150),230));d=ImageDraw.Draw(l);d.rounded_rectangle((10,20,w+140,170),60,fill='white',outline='#120a18',width=9);d.polygon([(w*.4,164),(w*.4+70,164),(w*.4+ (70 if x<.5 else 0),222)],fill='white',outline='#120a18');d.rectangle((w*.4+6,150,w*.4+64,166),fill='white');d.text(((w+150)/2,97),s,font=f,fill='#d8262f',anchor='mm');l=l.rotate(rot,Image.BICUBIC,expand=True);put(im,l,(min(max(x*W-l.width/2,10),W-l.width-10),max(8,y*H-l.height/2)))
CH=(240,246,255)
def cline(d,P,k=1,w=9,col=CH):
    n=max(2,int(len(P)*k)) if k>0 else 0
    if n>=2: d.line(P[:n],fill=col+(255,),width=w,joint='curve');[d.ellipse((p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2),fill=col+(255,)) for p in(P[0],P[n-1])]
def arc(cx,cy,rx,ry,a0,a1,n=40): return [(cx+rx*math.cos(lerp(a0,a1,i/n)),cy+ry*math.sin(lerp(a0,a1,i/n))) for i in range(n+1)]
def head(d,p,a,s=44,col=CH): [d.line([p,(p[0]-s*math.cos(a+q),p[1]-s*math.sin(a+q))],fill=col+(255,),width=10) for q in(-.5,.5)]
def chalk(im,kind,t,u):
    l,d=lay();k=min(1,t/.45)
    if kind in('chin','chin2','chin3'):
        x,y={'chin':(1330,300),'chin2':(1500,260),'chin3':(1330,280)}[kind];cline(d,[(x,y+i*26) for i in range(13)],k);k>=1 and head(d,(x,y+312),math.pi/2,60);d.text((x,y-60),'CHIN DOWN',font=fnt('m',84),fill=CH,anchor='mm')
    if kind in('roll','roll2'):
        cx,cy,rx,ry=(1230,520,330,330) if kind=='roll' else (960,600,560,330);a1=math.pi*(1.75 if kind=='roll' else 1.05);P=arc(cx,cy,rx,ry,math.pi if kind=='roll2' else -2.6,math.pi+a1-.05 if kind=='roll2' else -2.6+a1);cline(d,P,k,11)
        if k>=1: q=P[-1];p=P[-4];head(d,q,math.atan2(q[1]-p[1],q[0]-p[0]),60)
        d.text((1560,190) if kind=='roll' else (1480,130),'ROLL WITH IT',font=fnt('m',84),fill=CH,anchor='mm')
    if kind=='break':
        x,y=1010,455;r=random.Random(5)
        if t>.35:
            for q in range(7): a=q*.9+.3;cline(d,[(x-70,y),(x-70+90*math.cos(a)+r.uniform(-14,14),y+90*math.sin(a)),(x-70+170*math.cos(a+.12),y+170*math.sin(a+.12))],min(1,(t-.35)/.15),8,(255,90,80))
        cline(d,arc(x-70,y,205,205,-1.57,4.71),min(1,t/.4),9);d.text((x-70,y-275),'SNAP',font=fnt('m',110),fill=(255,110,95),anchor='mm') if t>.5 else None
    im.paste(l,mask=l.split()[3])
def confetti(im,t,t0=0,n=90,seed=5):
    if t<t0: return
    t-=t0;l,d=lay();r=random.Random(seed);C=('#ff4d6d','#ffd84a','#5ac8f0','#7cd05f','#c98af0','#ffffff')
    for i in range(n):
        x=r.random()*W+50*math.sin(t*3+i);y=(r.random()*1.4*H+t*r.uniform(230,480))%(H*1.2)-90 if not t0 else -60+t*r.uniform(300,1100)*(1)-r.random()*200;a=t*r.uniform(3,9)+i;w,h=r.uniform(9,17),r.uniform(14,28);c,s=math.cos(a),math.sin(a);hh=h*abs(math.cos(t*6+i));d.polygon([(x+c*w-s*hh,y+s*w+c*hh),(x-c*w-s*hh,y-s*w+c*hh),(x-c*w+s*hh,y-s*w-c*hh),(x+c*w+s*hh,y+s*w-c*hh)],fill=r.choice(C))
    put(im,l)
def crowdsil(im,t,y0=930,amp=26,cc=((36,30,72),(20,15,42)),seed=2,arms=.6):
    l,d=lay();r=random.Random(seed)
    for row in range(2):
        for q in range(17):
            x=q*122+row*60-20+r.uniform(-14,14);y=y0+row*80+amp*abs(math.sin(t*9+r.random()*6));c=cc[row]+(255,);d.ellipse((x-50,y-55,x+50,y+50),fill=c);d.rounded_rectangle((x-78,y+36,x+78,y+420),50,fill=c)
            if r.random()<arms: d.line([(x+55,y+80),(x+76,y-95)],fill=c,width=32);d.ellipse((x+50,y-128,x+104,y-74),fill=c)
    put(im,l)
def device(scr,t,u,comments=(),live=52000,rot=1):
    o=scr.resize((int(W*1.1),int(H*1.1)),Image.BILINEAR).filter(ImageFilter.GaussianBlur(24)).point(lambda v:int(v*.4)).crop((60,40,60+W,40+H));sw,sh=1390,800;s=scr.crop((130,40,W-130,H-60)).resize((sw,sh),Image.BICUBIC)
    ph=Image.new('RGBA',(sw+90,sh+76));d=ImageDraw.Draw(ph);d.rounded_rectangle((0,0,sw+89,sh+75),58,fill='#17131f',outline='#3b3550',width=7);m=Image.new('L',s.size);ImageDraw.Draw(m).rounded_rectangle((0,0,sw-1,sh-1),30,fill=255);ph.paste(s,(45,38),m);d.rounded_rectangle((76,68,182,114),12,fill='#ff2d3d');d.text((129,92),'LIVE',font=fnt('a',30),fill='white',anchor='mm');d.text((200,92),f'{int(live+t*21300):,} watching',font=fnt('a',30),fill='white',anchor='lm',stroke_width=3,stroke_fill='#17131f');r=random.Random(4)
    for q in range(16): y=sh-((t*430+r.random()*sh*1.2)%(sh*1.05));x=sw-70+36*math.sin(t*4+q)+r.uniform(-50,50);heart(d,x,y+30,r.uniform(22,40),r.choice(('#ff4d6d','#ff8fa3','#ffd84a')))
    for q,c in enumerate(comments):
        at=.10+.3*q
        if t>at: e=min(1,(t-at)/.15);y=sh-190+q*70;w=fnt('a',36).getlength(c);d.rounded_rectangle((85-60*(1-e),y,85-60*(1-e)+w+44,y+56),26,fill=(15,10,25,225));d.text((107-60*(1-e),y+28),c,font=fnt('a',36),fill='white',anchor='lm')
    z=.98+.05*u;ph=ph.resize((int(ph.width*z),int(ph.height*z)),Image.BICUBIC).rotate(rot*(-2.5+1.2*math.sin(t*3)),Image.BICUBIC,expand=True);o.paste(ph,((W-ph.width)//2,(H-ph.height)//2-10),ph);return o
def scan(im,k=.84): a=np.asarray(im).copy();a[::6]=(a[::6]*k).astype('uint8');return Image.fromarray(a)
def post(im,vg=True):
    return Image.fromarray(np.clip(np.asarray(im,'float32')*VG,0,255).astype('uint8')) if vg else im
def still(id,u,DUR,raw=False):
    s=SHD[id];N=DUR[id];i=int(u*(N-1));return comp2(id,i,N,DUR,raw=True)
def paper(im,cx,cy,w,h,rot=0,col=(250,240,214),lines_=True):
    l=Image.new('RGBA',(w+60,h+60));d=ImageDraw.Draw(l);d.rectangle((36,40,w+42,h+46),fill=(10,6,20,110));d.rectangle((24,24,w+24,h+24),fill=col,outline='#120a18',width=8)
    if lines_: [d.line([(40,24+y),(w+8,24+y)],fill=(170,190,226),width=3) for y in range(110,h-20,84)]
    return l
def card(id,i,N,t,u,DUR):
    s=SHD[id];k=s['k'];c=s['card']
    if c=='reuse':
        n=k['shot'];off=k.get('off',0);P={p['shot']:p['n'] for p in json.load(open(D0+'/../work/plan.json'))};m=P[n];j=min(m-1,i+off);im=K1.compose(n,j,m,j/24,j/(m-1))
        if i+off>m-1: e=(i+off-m+1)/24;im=zoom(im,1+.05*e,.5,.45)
        return im
    if c=='flash':
        im=still(k['shot'],.35+.6*u,DUR).convert('L').convert('RGB');im=Image.fromarray(np.clip(np.asarray(im,'float32')*np.array((1.12,1.0,.82))+np.array((26,18,8)),0,255).astype('uint8'));return zoom(im,1+.08*u,.5,.55)
    if c in('mapwave','mappins'):
        im=Image.new('RGB',(W,H),(38,86,150));l,d=lay();r=random.Random(9)
        for q in range(26): y=q*46;d.line([(x,y+7*math.sin(x/60+q)) for x in range(0,W+20,20)],fill=(60,112,178,255),width=3)
        LAND=[((430,470),(330,240)),((900,330),(190,150)),((1090,760),(260,170)),((1520,430),(320,260)),((320,880),(200,110)),((1680,900),(190,110))]
        for (cx,cy),(rx,ry) in LAND:
            P=[(cx+rx*(1+.13*math.sin(3*a+cx)+.08*math.sin(7*a+cy))*math.cos(a),cy+ry*(1+.12*math.sin(4*a+cy)+.08*math.sin(6*a))*math.sin(a)) for a in np.linspace(0,6.283,70)]
            d.polygon([(x+10,y+16) for x,y in P],fill=(20,44,92,255));d.polygon(P,fill=(118,178,104,255));d.line(P+P[:2],fill=(20,14,30,255),width=9)
            for g in range(5): gx,gy=cx+r.uniform(-.5,.5)*rx,cy+r.uniform(-.5,.5)*ry;d.polygon([(gx-34,gy+22),(gx,gy-30),(gx+34,gy+22)],fill=(92,146,86,255),outline=(20,14,30,255))
        put(im,l)
        if c=='mapwave':
            a,b=(430,470),(1520,430);g=Image.new('L',(W,H));d=ImageDraw.Draw(g)
            for q in range(4):
                R=(t-.12*q)*820
                if R>0: d.ellipse((a[0]-R,a[1]-R*.8,a[0]+R,a[1]+R*.8),outline=int(255*max(.15,1-R/1900)),width=16)
            over(im,(255,240,170),g);d=ImageDraw.Draw(im);d.ellipse((a[0]-24,a[1]-24,a[0]+24,a[1]+24),fill='#2450e6',outline='white',width=7);text(im,(a[0],a[1]-74),'YOU',fnt('l',70),'white',10)
            if t>.9*N/48: e=math.sin(t*22)*8;d.ellipse((b[0]-34+e,b[1]-34,b[0]+34+e,b[1]+34),fill='#d8262f',outline='white',width=8);text(im,(b[0]+e,b[1]-90),'?',fnt('l',120),'#ffd84a',12)
            im=zoom(im,1.05+.45*io((u-.35)/.6),.5+.33*io((u-.3)/.5),.42)
        else:
            C=[(300,430),(520,380),(560,560),(860,300),(1010,720),(1160,800),(1370,360),(1620,330),(1560,560)];d=ImageDraw.Draw(im);n=0
            for q,(x,y) in enumerate(C):
                at=.06+.085*q*N/24*.9
                if t>at: n+=1;e=1+1.2*max(0,1-(t-at)/.12);R=30*e;d.polygon([(x-R,y-R*2),(x+R,y-R*2),(x,y)],fill='#ffc43a',outline='#120a18');d.ellipse((x-R,y-R*3,x+R,y-R),fill='#ffc43a',outline='#120a18',width=6);d.ellipse((x-R*.4,y-R*2.4,x+R*.4,y-R*1.6),fill='#120a18')
                if q and t>at: d.line([C[q-1],(x,y)],fill='#fff3d0',width=5)
            text(im,(W/2,110),f'{n} CITIES',fnt('l',130),'#ffd84a',14);im=zoom(im,1.02+.08*u,.5,.45)
        return post(im)
    if c in('msgs','ring'):
        im=still('C02',.5,DUR) if c=='msgs' else still('D09',.8,DUR);im=im.filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*.5));sw,sh=760,1300;ph=Image.new('RGBA',(sw+70,sh+70));d=ImageDraw.Draw(ph);d.rounded_rectangle((0,0,sw+69,sh+69),92,fill='#17131f',outline='#4a4266',width=8);d.rounded_rectangle((35,35,sw+34,sh+34),62,fill='#f3f2fa' if c=='msgs' else '#22305e')
        if c=='msgs':
            d.rectangle((35,110,sw+34,250),fill='#e2e0f0');d.ellipse((85,130,185,230),fill='#8f8ab8');d.text((135,180),'D',font=fnt('l',62),fill='white',anchor='mm');d.text((215,182),'DAD',font=fnt('l',62),fill='#22182e',anchor='lm')
            if k['first']: M=[("HAPPY BIRTHDAY, KID.",.0),("CAN'T MAKE IT TONIGHT.",.45)];y=330
            else: M=[(f"CAN'T MAKE IT TONIGHT.",0)]*14;y=300-int(900*io(u*1.1))
            for q,(m,at) in enumerate(M):
                if t<at: continue
                yy=y+q*(150 if k['first'] else 150)
                if not k['first'] and q%2==0: d.text((sw/2+35,yy-10),['MAY 3','JUNE 11','JULY 2','AUG 19','OCT 5','NOV 23','DEC 9'][q//2],font=fnt('a',34),fill='#8a86a8',anchor='mm')
                if 250<yy<1240: w=fnt('a',50).getlength(m);d.rounded_rectangle((75,yy+22,75+w+70,yy+122),40,fill='#d9d6ea');d.text((110,yy+72),m,font=fnt('a',50),fill='#22182e',anchor='lm')
            d.rectangle((35,110,sw+34,250),fill='#e2e0f0') if not k['first'] else None
            if not k['first']: d.ellipse((85,130,185,230),fill='#8f8ab8');d.text((135,180),'D',font=fnt('l',62),fill='white',anchor='mm');d.text((215,182),'DAD',font=fnt('l',62),fill='#22182e',anchor='lm')
        else:
            q=8*math.sin(t*50) if (t%.9)<.55 else 0;d.ellipse((sw/2-105,200,sw/2+175,480),fill='#8f8ab8');d.text((sw/2+35,342),'D',font=fnt('l',170),fill='white',anchor='mm');d.text((sw/2+35,590),'DAD',font=fnt('l',120),fill='white',anchor='mm');d.text((sw/2+35,690),'calling...',font=fnt('a',50),fill='#b9c4ee',anchor='mm')
            for x,cc in((230,'#ff4d5a'),(600,'#3fd07a')): R=78+(8*math.sin(t*9) if x==600 else 0);d.ellipse((x-R,900-R,x+R,900+R),fill=cc);d.line([(x-32,900),(x+32,900)],fill='white',width=22)
        z=1.0+.06*u;ph=ph.resize((int(ph.width*z),int(ph.height*z)),Image.BICUBIC).rotate(-4+(math.sin(t*50)*1.6 if c=='ring' and (t%.9)<.55 else 0),Image.BICUBIC,expand=True);put(im,ph,((W-ph.width)/2,40+60*(1-eout(t/.2))));g=np.zeros((H,W),'uint8');g[int(H*.80):]=(np.linspace(0,1,H-int(H*.80))[:,None]**.6*235).astype('uint8');over(im,(18,12,40),Image.fromarray(g));return post(im)
    if c=='tvpause':
        im=still('D05',.45,DUR);z=1+1.5*io((u-.12)/.45);im=zoom(im,z,.26,.80);im=scan(im);d=ImageDraw.Draw(im)
        if u<.5: d.rectangle((90,80,120,180),fill='white');d.rectangle((145,80,175,180),fill='white')
        if u>.55: l,q=lay();cline(q,arc(W*.66,H*.755,210,190,-1.2,5.3),min(1,(u-.55)/.2),13,(255,60,60));put(im,l)
        return post(im)
    if c=='strip':
        im=Image.new('RGB',(W,H),(24,18,44));L=['B04','B06','B08','B09','C10','B10'];x0=-u*1500-60
        for q,sid in enumerate(L*2):
            x=x0+q*620
            if -640<x<W: p=still(sid,.55,DUR).resize((960,540),Image.BILINEAR).crop((180,0,780,540)).resize((600,540));im.paste(p,(int(x),270));d=ImageDraw.Draw(im);d.rectangle((x-6,264,x+606,816),outline='#120a18',width=12)
        d=ImageDraw.Draw(im)
        for y in(170,850): d.rectangle((0,y,W,y+62),fill='#120a18');[d.rounded_rectangle((x+(x0%90),y+12,x+(x0%90)+46,y+50),8,fill='#e8dcc8') for x in range(-90,W,90)]
        return im
    if c in('plan','list'):
        if c=='plan': im=still('H07',.5,DUR).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.65))
        else: im=still('N10',.5,DUR).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.5))
        if c=='plan':
            p=paper(im,0,0,1240,760);d=ImageDraw.Draw(p);d.text((660,130),'THE PLAN',font=fnt('m',110),fill='#22305e',anchor='mm');A=(('1. SAVE BROCK',.30,300),('2. NEVER CLOSE YOUR HAND',.52,470))
            for m,at,y in A:
                n=int(len(m)*min(1,max(0,(u-at)/.2)));d.text((90,y),m[:n],font=fnt('m',78),fill='#c0303a' if '2.' in m else '#22182e',anchor='lm')
            z=1.0+.08*u;p=p.resize((int(p.width*z),int(p.height*z)),Image.BICUBIC).rotate(-3,Image.BICUBIC,expand=True);put(im,p,((W-p.width)/2,(H-p.height)/2-50))
        else:
            p=paper(im,0,0,900,1500,lines_=False,col=(240,224,188));d=ImageDraw.Draw(p);d.text((490,120),'THE TEN',font=fnt('m',120),fill='#5a1a24',anchor='mm');n=['?????','??????','????','???????','?????','????','??????','?????','????','KRAG']
            for q,m in enumerate(n): y=260+q*122;d.text((110,y),f'{q+1}.',font=fnt('m',92),fill='#22182e',anchor='lm');d.text((300,y),m if m=='KRAG' else ['VORR','ISKA','THE TWINS','MORDANE','OSK','HALE','RUUN','SELKA','DROMM'][q],font=fnt('m',92),fill='#c0303a' if m=='KRAG' else '#22182e',anchor='lm')
            e=io((u-.45)/.25);y0=lerp(30,-620,io(u/.45));z=1+.35*e
            if u>.62: l=Image.new('RGBA',p.size);q=ImageDraw.Draw(l);cline(q,arc(410,1358,330,78,-1.4,5.2),min(1,(u-.62)/.15),13,(192,48,58));p.alpha_composite(l)
            pr=p.resize((int(p.width*z),int(p.height*z)),Image.BICUBIC).rotate(2,Image.BICUBIC,expand=True);put(im,pr,((W-pr.width)/2+60*e,y0-570*e))
        g=np.zeros((H,W),'uint8');g[int(H*.84):]=(np.linspace(0,1,H-int(H*.84))[:,None]**.5*225).astype('uint8');over(im,(18,12,40),Image.fromarray(g));return post(im)
    if c=='board':
        im=still('N08',.9,DUR).filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*.55));l=Image.new('RGBA',(1360,720));d=ImageDraw.Draw(l);d.rounded_rectangle((8,8,1352,712),44,fill='#1b2a24',outline='#e9d8b0',width=22);d.text((680,150),'YOU     BROCK',font=fnt('m',120),fill='white',anchor='mm');n=1000 if u<.55 else 1001;e=max(0,1-abs(u-.55)*12) if u>=.55 else 0;d.text((330,430),'0',font=fnt('m',int(300)),fill='#ffd84a',anchor='mm');d.text((900,430),f'{n:,}',font=fnt('m',int(230*(1+.25*e))),fill='#ffd84a',anchor='mm');z=1+.07*u;l=l.resize((int(1360*z),int(720*z)),Image.BICUBIC).rotate(-2,Image.BICUBIC,expand=True);put(im,l,((W-l.width)/2,(H-l.height)/2-50));return post(shake(im,14*e,i))
    if c=='clouds':
        k=io((u-.12)/.55);y,x=np.mgrid[0:H,0:W].astype('float32');g=y/H;a=np.stack([lerp(0,1,0)+70+150*g,80+120*g,150+70*g],-1);im=Image.fromarray(a.clip(0,255).astype('uint8'));cx=W*.5
        beam=Image.new('L',(W,H));q=ImageDraw.Draw(beam);w=30+430*k;q.polygon([(cx-w*.5,0),(cx+w*.5,0),(cx+w*1.25,H),(cx-w*1.25,H)],fill=int(235*min(1,k*3)));over(im,(255,240,190),beam.filter(ImageFilter.GaussianBlur(38)));r=random.Random(6);l,d=lay();L=[]
        for q in range(92): L.append((r.uniform(0,1),r.uniform(-.05,.72),r.uniform(90,190),r.random()))
        for sh_ in(0,1,2):
            for x_,y_,R,h in L:
                sd=-1 if x_<.5 else 1;px=x_*W+sd*(k*560*(.6+.6*h));py=y_*H+(18,0,-16)[sh_];cc=((58,50,98),(142,134,190),(214,206,240))[sh_];R2=R*(1.06,1,.72)[sh_];d.ellipse((px-R2*1.35,py-R2*.62,px+R2*1.35,py+R2*.62),fill=cc+(255,))
        put(im,l);l,d=lay();c0=(22,14,40,255);d.rectangle((0,H*.93,W,H),fill=c0);x=cx;y=H*.93;d.ellipse((x-62,y-330,x+62,y-206),fill=c0);d.polygon([(x-12,y-318),(x,y-385),(x+30,y-318)],fill=c0);d.rounded_rectangle((x-120,y-225,x+120,y-60),60,fill=c0);d.rectangle((x-80,y-80,x-14,y+4),fill=c0);d.rectangle((x+14,y-80,x+80,y+4),fill=c0);d.line([(x-108,y-180),(x-146,y-60)],fill=c0,width=52);d.line([(x+108,y-180),(x+146,y-60)],fill=c0,width=52);put(im,l)
        if .08<u<.2: im=Image.blend(im,Image.new('RGB',(W,H),(255,255,255)),.8*(1-(u-.08)/.12))
        return post(shake(zoom(im,1+.10*u,.5,.7),16*math.exp(-3*t),i))
    raise SystemExit(c)
def comp2(id,i,N,DUR,raw=False):
    s=SHD[id];t=i/24;u=i/max(1,N-1);F=[(f[0],f[1:]) for f in s['fx']];has={f[0] for f in s['fx']}
    if 'card' in s: return card(id,i,N,t,u,DUR)
    z0,z1,fx,fy=s['mv'];e=.6*u+.4*eout(u,2);z=lerp(z0,z1,e);zb=1+(z-1)*.55;j=PICK(id,i,N) if PICK else i//s['st']*s['st'];f=fgl(id,j)
    if f is None:
        while j>0 and f is None: j-=1;f=fgl(id,j)
    im=zoom(bgl(id,s['blur'],s['dark']),max(1,zb),fx,fy)
    P=lambda x,y:((x-fx*(1-1/z))*z*W,(y-fy*(1-1/z))*z*H)
    for n,a in F: # behind the people
        if n=='glow' or n=='glowout': k=1 if n=='glow' else 1-io(u/a[2]);x,y=P(a[0],a[1]);over(im,(255,240,180),fade(grad(x,y,760,760),.75*k))
        if n=='godray': x,y=P(*a);over(im,(255,246,205),fade(grad(x,y,900,760,1.2),.9))
        if n=='tvwall':
            sc=scan(still(a[0],.35+.5*u,DUR)).resize((980,552),Image.BICUBIC);x,y=P(.70,.40);o=Image.new('RGB',(1040,612),(12,8,22));o.paste(sc,(30,30));over(im,(90,150,230),fade(grad(x,y,1200,900),.55));im.paste(o,(int(x-520),int(y-306)))
        if n=='crowdbg': crowdsil(im,t,640,16,((120,92,150),(92,70,128)))
        if n=='lightsout':
            pass
    if f is not None: g=zoom(f,z,fx,fy);im.paste(g,mask=g.split()[3])
    amp=0
    for n,a in F:
        if n=='lines': lines(im,(.5,.47),40,i//2,a[0])
        elif n=='shake': amp=max(amp,a[0])
        elif n=='shakeat' and u>=a[0]: amp=max(amp,a[1]*math.exp(-6*(u-a[0])*N/24))
        elif n=='stomp': q=(u*a[0])%1;amp=max(amp,20*math.exp(-9*q*N/24/a[0]))
        elif n=='trem': amp=max(amp,2)
        elif n=='crack': x,y=P(a[0],a[1]);crack(im,x,y,a[2],a[3]*300*z,eout(t/.45,2),len(id)+int(a[0]*50),n=5 if a[3]<2 else 3)
        elif n=='dust': dust(im,a[0],a[1],(a[3] if len(a)>3 else .6)*min(1,max(0,(t-a[2])/.4)),max(.25,t-a[2]))
        elif n in('rings','ringsat'):
            k=t if n=='rings' else (u-a[2])*N/24
            if k>=0:
                x,y=P(a[0],a[1]);g=Image.new('L',(W,H));d=ImageDraw.Draw(g)
                for q in(0,.12,.24):
                    if k>q: R=1500*(1-math.exp(-2.4*(k-q)));sq=.3 if id in('A16','E06') else 1;d.ellipse((x-R,y-R*sq,x+R,y+R*sq),outline=int(230*math.exp(-2.6*(k-q))),width=int(8+40*math.exp(-4*(k-q))))
                over(im,(255,250,232),g)
        elif n in('burst','burstat'):
            k=t if n=='burst' else (u-a[2])*N/24;x,y=P(a[0],a[1])
            if 0<=k<.24: burst(im,(x/W,y/H),230*(1-k*1.5),i//2)
        elif n=='pat':
            k=(u-a[2])*N/24;x,y=P(a[0],a[1])
            if 0<=k<.5:
                l,d=lay()
                for q in range(6): an=q*1.05+.3;r0=40+130*eout(k/.3);d.line([(x+r0*math.cos(an),y+r0*math.sin(an)),(x+(r0+34)*math.cos(an),y+(r0+34)*math.sin(an))],fill=(255,255,255,int(255*(1-k/.5))),width=10)
                put(im,l)
        elif n=='name':
            k=max(0,t-.15);e_=1+1.0*max(0,1-k/.12);text(im,(W*.5,H*.80),a[0],fnt('l',int(230*e_)),'#ffd84a',20,rot=-3) if k>0 else None
        elif n=='leaf':
            k=min(1,u/.5);x,y=P(lerp(.70,a[0],io(k)),lerp(-.05,a[1],k));x+=70*math.sin(k*9)*(1-k);l=Image.new('RGBA',(220,220));d=ImageDraw.Draw(l);d.polygon([(110+88*math.cos(q)*(1 if math.cos(q)>0 else 1),110+40*math.sin(q)*(1-abs(math.cos(q))**3)) for q in np.linspace(0,6.283,60)],fill='#e8842a',outline='#120a18');d.line([(20,110),(205,110)],fill='#8a3f12',width=7);l=l.resize((330,330),Image.BICUBIC).rotate(-20+60*math.sin(k*8)*(1-k),Image.BICUBIC);put(im,l,(x-165,y-165))
        elif n=='blue': im=Image.fromarray(np.clip(np.asarray(im.convert('L').convert('RGB'),'float32')*np.array((.34,.48,.95))+np.array((14,22,60)),0,255).astype('uint8'))
        elif n=='chalk': chalk(im,a[0],t,u)
        elif n=='count': e_=max(0,1-t/.14);text(im,(W*.5,66),a[0],fnt('l',66),'white',9);text(im,(W*.5,170),f'LOSSES: {a[1]}',fnt('l',int(112*(1+.5*e_))),'#ffd84a',13,rot=-2)
        elif n=='tries': e_=max(0,1-t/.14);text(im,(W*(.5 if a[0]!='TRY 197' else .17),96 if a[0]!='TRY 197' else 130),a[0],fnt('l',int(112*(1+.4*e_))),'#ffd84a',13,rot=-2)
        elif n=='daycard':
            if t<1.25: e_=max(0,1-t/.16);text(im,(W*.5,H*.20),a[0],fnt('l',int(210*(1+.6*e_))),'#ffd84a',20,rot=-2)
        elif n=='spark':
            l,d=lay();x,y=P(a[0],a[1]);r=random.Random(3)
            for q in range(5):
                px,py=x+r.uniform(-330,330),y+r.uniform(-190,190);R=max(0,46*math.sin(t*5+q*1.3));d.polygon([(px,py-R),(px+R*.22,py-R*.22),(px+R,py),(px+R*.22,py+R*.22),(px,py+R),(px-R*.22,py+R*.22),(px-R,py),(px-R*.22,py-R*.22)],fill=(255,255,240,255))
            put(im,l)
        elif n=='bubble':
            if u>a[3]: bubble(im,a[0],a[1],a[2],(u-a[3])*N/24,a[4])
        elif n=='candle':
            x,y=P(a[0],a[1]);over(im,(255,200,90),fade(grad(x,y,520,520),.6+.06*math.sin(t*19)));l,d=lay()
            for R,cc in((1,(255,130,30)),(.62,(255,225,110))): w=34*R;h=92*R+6*math.sin(t*23);d.polygon([(x+w*math.sin(q)*(1-.5*max(0,-math.cos(q))),y+26-h*.5*(1-math.cos(q))+0) for q in np.linspace(0,6.283,40)],fill=cc+(255,))
            put(im,l)
        elif n=='smoke':
            x,y=P(a[0],a[1]);l=Image.new('L',(W//4,H//4));d=ImageDraw.Draw(l);r=random.Random(8)
            for q in range(18): k=(t*.9+r.random())%1;R=(24+88*k)/4*2;px=(x+160*k*math.sin(q)+40*math.sin(q*3))/4;py=(y-460*k)/4;d.ellipse((px-R/2,py-R/2,px+R/2,py+R/2),fill=int(120*(1-k)))
            over(im,(236,230,240),l.filter(ImageFilter.GaussianBlur(4)).resize((W,H),Image.BICUBIC))
        elif n=='shadowgrow': k=io(u*1.15);g=Image.new('L',(W,H));d=ImageDraw.Draw(g);d.rectangle((lerp(W,W*.0,k),0,W,H),fill=150);over(im,(20,12,40),g.filter(ImageFilter.GaussianBlur(70)))
        elif n=='light': over(im,(255,248,210),fade(grad(W*1.0,H*.45,1300,900,1.1),.9*io(u*1.1)))
        elif n=='confetti': confetti(im,t,(a[0]*N/24 if a else 0))
        elif n=='crowdfg': crowdsil(im,t,960)
        elif n=='flashes':
            r=random.Random(i//3)
            for q in range(2):
                if r.random()<.45: x,y=r.random()*W,r.uniform(.05,.35)*H;over(im,(255,255,255),fade(grad(x,y,260,260),.9))
        elif n=='tvglow': over(im,(110,170,255),fade(grad(W*.5,H*1.15,1300,800),.35+.12*math.sin(t*13)))
        elif n=='years': y_=1+min(9,int(u*10));text(im,(W*.80,H*.14),f'YEAR {y_}',fnt('l',150),'#ffd84a',15,rot=-2)
        elif n=='darken': over(im,(10,6,28),Image.new('L',(W,H),int(150*a[0]*2*io(u*1.3))))
        elif n=='pulse': q=(t*1.7)%1;k=math.exp(-6*q)+.6*math.exp(-6*((q-.22)%1));over(im,(200,20,40),fade(Image.fromarray((255*(1-np.asarray(grad(W/2,H/2,W*.75,H*.85,.8),'float32')/255)).astype('uint8')),.32*k+.12))
        elif n=='glass':
            for q in range(22): x,y=W*(.06+.127*(q%8)+.03*(q//8)),H*(.16+.27*(q//8)); (t>.05+.01*q) and crack(im,x,y,q,120,min(1,(t-.05-.01*q)/.10),q+3,(30,40,80),4,5)
            l,d=lay();r=random.Random(3)
            for q in range(110):
                t1=max(0,t-.12-r.random()*.2)
                if t1>0: x=r.random()*W+r.uniform(-120,120)*t1;y=r.random()*H*.8+900*t1*t1+60*t1;R=r.uniform(8,30);an=t1*r.uniform(-9,9);d.polygon([(x+R*math.cos(an+w),y+R*math.sin(an+w)*(.5+w/5)) for w in(0,1.9,3.8)],fill=(225,244,255,225),outline=(90,120,170,255))
            put(im,l)
            if t<.09: im=Image.blend(im,Image.new('RGB',(W,H),'white'),.65)
        elif n=='allcrack':
            r=random.Random(4)
            for q in range(13): x,y=P(.04+.075*q,r.uniform(.40,.62));crack(im,x,y,r.random()*6,110,1,q+5,(40,30,60),4,6)
        elif n=='splash':
            k=(t-a[2])
            if k>0:
                l,d=lay();r=random.Random(4)
                for q in range(60): x=W*a[0]+r.uniform(-620,620);v=r.uniform(500,1050);y=H*a[1]-v*k+900*k*k;R=r.uniform(8,30);d.ellipse((x-R,y-R*1.4,x+R,y+R*1.4),fill=(214,236,255,235))
                put(im,l)
        elif n=='signno': x,y=P(.70,.20);d=ImageDraw.Draw(im);text(im,(W*.70,H*.17),'NO WAY OUT',fnt('l',110),'#ff5a5a',14,rot=3)
        elif n=='lamp':
            m=grad(W*.5,H*.28,W*.72,H*1.05,.8);inv=Image.fromarray((255-np.asarray(m)).astype('uint8'));over(im,(20,10,34),fade(inv,.62))
        elif n=='warmside': over(im,(255,236,170),fade(grad(W*1.02,H*.4,900,900),.55*io(u*2)))
        elif n=='wind':
            l,d=lay();x,y=P(a[0],a[1])
            for q in range(6): L=eout((t-.08*q)/.5);yy=y-70+q*30;P_=[(x+30+w*26,yy+12*math.sin(w*.5+t*7+q)+(q-2.5)*w*1.4) for w in range(int(38*L))];len(P_)>2 and d.line(P_,fill=(235,246,255,190),width=8)
            put(im,l)
        elif n in('eyes','eyes2'):
            if n=='eyes': x,y=P(a[0],a[1]);k=max(0,(u-a[2])/.12);w,sp,cc=30,74,(255,196,70)
            else:
                ky=22+(14-22)*min(1,t/4);cp=np.array((0,-26,3.0));fw=np.array((0,10,11.5))-cp;fw=fw/np.linalg.norm(fw);rt=np.array((1,0,0));up=np.cross(rt,fw);d_=np.array((0,ky-3.2,-2+6.2*3.2))-cp;zc=d_@fw;X_=(d_@rt)/zc*31/36;Y_=(d_@up)/zc*31/36*16/9;x,y=P(.5+X_,.5-Y_);k=max(0,(u-.12)/.08);w=34*z;sp=1.25/zc*31/36*W*z;cc=(255,120,60)
            if k>0 and math.sin(t*2.1)>-.96:
                for sg in(-1,1): px=x+sg*sp;over(im,cc,fade(grad(px,y,150,110),.8*min(1,k)));d=ImageDraw.Draw(im);h=15*min(1,k);d.polygon([(px-w*sg*1.1,y-h*.2),(px+w*sg*1.2,y-h*1.5),(px+w*sg*.9,y+h*.9),(px-w*sg*.6,y+h)],fill=(255,246,210))
        elif n=='spot': m=grad(W*a[0],H*a[1],W*.33,H*.80,.5);over(im,(12,8,30),fade(Image.fromarray(255-np.asarray(m)),.62*io(u*2)))
        elif n=='blackout': k=1 if u>.55 else (.5 if u>.28 else 0);amp=max(amp,8);over(im,(6,4,20),Image.new('L',(W,H),int(150*k*(1 if (i//2)%5 else .6))))
        elif n=='bolts':
            l,d=lay();r=random.Random(i//2)
            for q in range(4):
                x,y=W/2+r.uniform(-150,150),H*.6;an=r.random()*6.28;Q=[(x,y)]
                for w in range(12): a2=an+r.uniform(-1.1,1.1);x+=math.cos(a2)*62;y+=math.sin(a2)*52;Q.append((x,y))
                d.line(Q,fill=(150,195,255,255),width=11);d.line(Q,fill=(255,255,255,255),width=4)
            put(im,l)
        elif n=='skyglow': over(im,(255,240,196),fade(grad(W*.5,-80,1000,1100,1.2),.75))
        elif n=='inch':
            if u>.32:
                k=eout((u-.32)/.12);l,d=lay();x,y=P(a[0],a[1]);yy=y-215;d.line([(x-46,yy),(x-46,yy+90)],fill='white',width=8);d.line([(x+46,yy),(x+46,yy+90)],fill='white',width=8);d.line([(x-46,yy+45),(x+46,yy+45)],fill='white',width=8);put(im,fadeA(l,k));text(im,(x,yy-62),'1 INCH',fnt('l',84),'#ffd84a',11)
        elif n=='zzz':
            for q in range(3): k=(t*.55+q*.33)%1;x,y=P(a[0]+.09*k+.02*math.sin(t*3+q),a[1]-.24*k);text(im,(x,y),'Z',fnt('l',int(60+90*k)),'white',8,rot=10)
        elif n=='red': over(im,(120,10,30),fade(Image.fromarray(255-np.asarray(grad(W/2,H*.4,W*.8,H*.95,.7))),.55))
    if 'bigscreen' in has:
        g=scan(im).resize((1500,844),Image.BICUBIC);o=Image.new('RGB',(W,H),(22,17,52));d=ImageDraw.Draw(o);d.rounded_rectangle((180,28,W-180,912),26,fill='#0c0818',outline='#4b4180',width=10);o.paste(g,(210,48));k=u-.4;k>0 and text(o,(W*.5,740),'3 DAYS',fnt('l',int(230*(1+.7*max(0,1-k*9)))),'#ff5a5a',20,rot=-3);crowdsil(o,t,965,5,arms=0);im=o
    if 'phone' in has: im=device(im,t,u,[f for f in F if f[0]=='phone'][0][1][0])
    if 'lightsout' in has: k=int(min(8,max(0,(u-.35)*14)));g=Image.new('L',(W,H));d=ImageDraw.Draw(g);k and d.rectangle((W-k*W/8,0,W,H),fill=150);over(im,(14,10,40),g.filter(ImageFilter.GaussianBlur(50)))
    if amp>.4: im=shake(im,amp,i)
    if 'bwhit' in has:
        f0=[a for n,a in F if n=='bwhit'][0][0];k=i-int(f0*(N-1))
        if 0<=k<2: im=bw(im);lines(im,(.5,.47),70,i,.34,(0,0,0),255,1.6)
    if 'whiteout' in has:
        q=[a for n,a in F if n=='whiteout'][0][0];k=(u-q)*N/24
        if 0<=k<.09: im=bw(im);lines(im,(.5,.47),70,i,.30,(0,0,0),255,1.6)
        elif k>=.09: im=Image.blend(im,Image.new('RGB',(W,H),(255,253,246)),min(1,(k-.09)/.10))
    im=post(im)
    if 'sub' in has and t>.15:
        k=eout((t-.15)/.3);cl=1.15<t;y=H*.80+260*(1-k);l,d=lay();p=.94 if 1.15<t<1.3 else 1;w,h=330*p,70*p;d.rounded_rectangle((W/2-w,y-h,W/2+w,y+h),36,fill='#8a8a98' if cl else '#ff2d3d',outline='white',width=8);d.text((W/2,y+4),'SUBSCRIBED' if cl else 'SUBSCRIBE',font=fnt('l',int(82*p)),fill='white',anchor='mm')
        if t<1.6: x,yy=lerp(W*.75,W*.56,io((t-.4)/.7)),lerp(H*1.05,y+30,io((t-.4)/.7));d.polygon([(x,yy),(x,yy+92),(x+22,yy+72),(x+40,yy+108),(x+58,yy+98),(x+40,yy+64),(x+70,yy+62)],fill='white',outline='#120a18')
        put(im,l)
    return im
def fadeA(l,k): l.putalpha(fade(l.split()[3],k));return l
if __name__=='__main__': # preview sheets from pv/
    os.makedirs('sheets',exist_ok=True)
