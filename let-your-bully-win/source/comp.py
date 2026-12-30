import json,math,random,sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageEnhance
W,H=1920,1080;FPS=24;D=os.path.dirname(os.path.abspath(__file__));F=D+'/../fonts/'
fnt=lambda n,s:ImageFont.truetype(F+dict(l='LuckiestGuy-Regular.ttf',a='Anton-Regular.ttf',m='PermanentMarker-Regular.ttf')[n],s)
def text(im,xy,s,f,fill='white',st=0,sc='#120a18',anchor='mm',rot=0):
    l=Image.new('RGBA',im.size);ImageDraw.Draw(l).text(xy,s,font=f,fill=fill,stroke_width=st,stroke_fill=sc,anchor=anchor)
    if rot: l=l.rotate(rot,center=xy,resample=Image.BICUBIC)
    im.paste(l,mask=l.split()[3])
def vign(k=.5):
    y,x=np.mgrid[0:H,0:W];d=np.hypot((x-W/2)/(W*.62),(y-H/2)/(H*.66));return np.clip(1-k*np.clip(d-.45,0,1)**1.5*1.6,0,1)[...,None].astype('float32')
VG=vign()
def lines(im,c,n,seed,inner=.52,col=(255,250,235),a=210,w=1):
    r=random.Random(seed);m=Image.new('L',(W,H));d=ImageDraw.Draw(m);cx,cy=c[0]*W,c[1]*H
    for _ in range(n):
        t=r.random()*6.283;i=(inner+.25*r.random())*W*.75;o=W*1.4;q=(.003+.009*r.random())*w
        d.polygon([(cx+i*math.cos(t),cy+i*math.sin(t)*.7),(cx+o*math.cos(t-q),cy+o*math.sin(t-q)),(cx+o*math.cos(t+q),cy+o*math.sin(t+q))],fill=a)
    im.paste(Image.new('RGB',(W,H),col),mask=m)
def burst(im,c,R,seed,a=1.0,cols=('#ffffff','#ffd84a','#ff7a1f')):
    r=random.Random(seed);d=ImageDraw.Draw(im);n=11
    for k,col in zip((1.0,.78,.5),cols[::-1]):
        P=[];
        for i in range(2*n):
            t=math.pi*i/n+.2;q=R*k*((1 if i%2==0 else .46)*(.8+.4*r.random()));P.append((c[0]*W+q*math.cos(t),c[1]*H+q*math.sin(t)))
        d.polygon(P,fill=col,outline='#120a18',width=6 if k==1 else 0)
def shake(im,amp,k,zoom=1.0):
    z=zoom+amp/H*2.3;w,h=int(W*z),int(H*z);r=random.Random(k*7+1);dx,dy=r.uniform(-amp,amp),r.uniform(-amp,amp)
    return im.resize((w,h),Image.BICUBIC).crop((int((w-W)/2+dx),int((h-H)/2+dy),int((w-W)/2+dx)+W,int((h-H)/2+dy)+H))
def whip(im,dx,n=14):
    a=np.asarray(im,'float32');o=np.zeros_like(a)
    for i in range(n): o+=np.roll(a,int(dx*(i/n-.5)),1)
    return Image.fromarray((o/n).astype('uint8'))
def bw(im):
    g=im.convert('L').filter(ImageFilter.GaussianBlur(1.2));a=np.asarray(g,'float32');e=np.hypot(a-np.roll(a,3,0),a-np.roll(a,3,1));return Image.fromarray(np.where((e>16)|(a<45),0,255).astype('uint8')).convert('RGB')
def layer(n,i,blur=5,dark=.62,tint=(1,1,1)):
    p=f'{D}/fr/{n}_{i:03d}'
    if os.path.exists(p+'_b.png'):
        b=Image.open(p+'_b.png').convert('RGB').resize((W,H),Image.BICUBIC)
        if blur: b=b.filter(ImageFilter.GaussianBlur(blur))
        if dark!=1 or tint!=(1,1,1): b=Image.fromarray(np.clip(np.asarray(b,'float32')*dark*np.array(tint),0,255).astype('uint8'))
    else: b=Image.new('RGB',(W,H),(30,24,70))
    f=Image.open(p+'_f.png').convert('RGBA')
    if f.size!=(W,H): f=f.resize((W,H),Image.LANCZOS)
    return b,f
def flatn(b,f): b=b.copy();b.paste(f,mask=f.split()[3]);return b
AN=json.load(open(D+'/fr/anchor.json')) if os.path.exists(D+'/fr/anchor.json') else {}
BL=None
def crowdblur():
    global BL
    if BL is None: BL=Image.open(D+'/fr/s05_000_b.png').convert('RGB').resize((int(W*1.15),int(H*1.15))).filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.55))
    return BL
def heart(d,x,y,s,c): d.polygon([(x+s*.062*16*math.sin(t)**3,y-s*.062*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in np.linspace(0,6.28,40)],fill=c)
def star(im,cx,cy,R,rot,c1,c2,n=14):
    d=ImageDraw.Draw(im)
    for i in range(2*n): a=rot+math.pi*i/n;d.polygon([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a)),(cx+R*math.cos(a+math.pi/n),cy+R*math.sin(a+math.pi/n))],fill=c1 if i%2 else c2)
def compose(n,i,N,t,u):
    b,f=layer(n,i,*({'s10a':(2,.95),'s10b':(2,.95),'s10c':(2,.95),'s13':(5,.8),'s14':(4,.8),'s05':(1.5,.72),'s09':(0,1)}.get(n,(5,.62))));im=flatn(b,f);c=AN.get(f'{n}_{i:03d}',(.5,.5))
    if n=='s01': lines(im,(.36,.45),int(14+50*u),i//2,.62-.10*u);im=shake(im,3+10*u,i)
    if n=='s02': lines(im,(.5,.45),46,i//2,.56);im=shake(im,9,i)
    if n=='s03':
        k=t-.20
        if k<0: lines(im,c,60,i//2,.45)
        elif k<2/FPS-.001: im=bw(im);lines(im,c,70,i,.30,(0,0,0),255,1.6)
        else:
            g=Image.new('L',(W,H));d=ImageDraw.Draw(g)
            for q in(0,.10):
                if k>q: R=1500*(1-math.exp(-3.0*(k-q)));d.ellipse((c[0]*W-R,c[1]*H-R,c[0]*W+R,c[1]*H+R),outline=int(230*math.exp(-3*(k-q))),width=int(8+46*math.exp(-4*(k-q))))
            im.paste(Image.new('RGB',(W,H),(255,250,232)),mask=g.filter(ImageFilter.GaussianBlur(2)))
            if k<.22: burst(im,c,240*(1-k*2.2),i//2)
            im=shake(im,34*math.exp(-6*k),i)
    if n=='s05':
        im=shake(im,16*math.exp(-2.5*t),i)
    if n=='s06': im=shake(im,2,i)
    if n=='s07':
        scr=im.crop((int(W*.08),0,int(W*.87),H)).resize((1330,int(1330*H/(W*.79))));o=crowdblur().copy().crop((60+int(30*math.sin(t)),50,60+int(30*math.sin(t))+W,50+H));sw,sh=1330,scr.height
        ph=Image.new('RGBA',(sw+90,sh+76));d=ImageDraw.Draw(ph);d.rounded_rectangle((0,0,sw+89,sh+75),58,fill='#17131f',outline='#3b3550',width=7);m=Image.new('L',scr.size);ImageDraw.Draw(m).rounded_rectangle((0,0,sw-1,sh-1),30,fill=255);ph.paste(scr,(45,38),m)
        if (i//8)%2==0: d.ellipse((85,76,115,106),fill='#ff2d3d')
        d.rounded_rectangle((126,68,232,114),12,fill='#ff2d3d');d.text((179,92),'LIVE',font=fnt('a',30),fill='white',anchor='mm');d.text((250,92),f'{int(48210+t*9300):,} watching',font=fnt('a',30),fill='white',anchor='lm',stroke_width=3,stroke_fill='#17131f')
        r=random.Random(4)
        for q in range(16):
            y=sh-((t*430+r.random()*sh*1.2)%(sh*1.05));x=sw-90+36*math.sin(t*4+q)+r.uniform(-50,50);heart(d,x,y+30,r.uniform(22,40),r.choice(('#ff4d6d','#ff8fa3','#ffd84a')))
        for q,(s,at) in enumerate((('BROCK DID IT',.10),('HE BLOCKED IT!!',.45),('WHO IS THIS KID',.80))):
            if t>at:
                e=min(1,(t-at)/.15);y=sh-190+q*70;w=fnt('a',36).getlength(s);d.rounded_rectangle((85-60*(1-e),y,85-60*(1-e)+w+44,y+56),26,fill=(15,10,25,215));d.text((107-60*(1-e),y+28),s,font=fnt('a',36),fill='white',anchor='lm')
        z=.98+.05*u;ph=ph.resize((int(ph.width*z),int(ph.height*z)),Image.BICUBIC).rotate(-3+1.2*math.sin(t*3),Image.BICUBIC,expand=True);o.paste(ph,((W-ph.width)//2,(H-ph.height)//2+16),ph);im=o
    if n=='s08': im=shake(im,1.5,i)
    if n=='s09':
        sc=Image.new('RGB',(1500,790));star(sc,750,430,1300,t*.5,'#e8344a','#b81f3a');g=f.resize((1404,790));g=g.crop((0,0,1404,790));z=1+.35*max(0,1-t/.18);g2=g.resize((int(1404*1.25*z),int(790*1.25*z)));sc.paste(g2,(750-g2.width//2-20,430-g2.height//2+70),g2)
        k=min(1,t/.16);s=int(250*(2.2-1.2*k));text(sc,(750,640),'BROCK',fnt('l',s),'#ffd84a',14,rot=-3)
        a=np.asarray(sc).copy();a[::6]=(a[::6]*.82).astype('uint8');sc=Image.fromarray(a)
        d=ImageDraw.Draw(sc);d.rectangle((0,722,1500,790),fill='#1a1030');tx='   HERO OF THE CITY   ★   HERO OF THE CITY   ★'.replace('★','-')*3;d.text((-int(t*260),756),tx,font=fnt('a',44),fill='white',anchor='lm')
        o=Image.new('RGB',(W,H),(22,17,52));d=ImageDraw.Draw(o)
        for q in range(3): d.polygon([(300+q*660-50,0),(300+q*660+50,0),(300+q*660+330+80*math.sin(t*2+q),H),(300+q*660-330+80*math.sin(t*2+q),H)],fill=(34,28,84))
        d.rounded_rectangle((180,40,W-180,40+850),26,fill='#0c0818',outline='#4b4180',width=10);o.paste(sc,(210,70))
        r=random.Random(2)
        for row in range(2):
            for q in range(17):
                x=q*122+row*60-20+r.uniform(-14,14);y=930+row*85+22*abs(math.sin(t*9+r.random()*6));cc=(16,11,34) if row else (30,22,62);d.ellipse((x-50,y-55,x+50,y+50),fill=cc);d.rounded_rectangle((x-78,y+36,x+78,y+320),50,fill=cc)
                if r.random()<.6: d.line([(x+55,y+80),(x+76,y-95)],fill=cc,width=32);d.ellipse((x+50,y-128,x+104,y-74),fill=cc)
        im=shake(o,3,i,1+.04*u)
    if n[:3]=='s10':
        q={'a':(1,.52,'YEAR 1'),'b':(214,.47,'YEAR 4'),'c':(688,.53,'YEAR 9')}[n[3]]
        if .02<t<.24: burst(im,(c[0],c[1]),190*(1-t*1.4),i//2)
        if t<.2: im=shake(im,18*math.exp(-9*t),i)
        lines(im,(.5,.48),26,i//2,.64)
        text(im,(W*.5,62),q[2],fnt('l',62),'white',9);e=max(0,1-t/.14);text(im,(W*.5,158),f'LOSSES: {q[0]}',fnt('l',int(104*(1+.5*e))),'#ffd84a',12,rot=-2)
    if n=='s11':
        v=int(688+312*min(1,(t/.62))**.7);e=.0 if v<1000 else max(0,1-(t-.62)/.16);im=shake(im,10*e,i);text(im,(W*.755,H*.36),'YOU  0',fnt('l',120),'white',12);text(im,(W*.755,H*.56),f'BROCK  {v:,}',fnt('l',int(132*(1+.35*e))),'#ffd84a',14)
    if n=='s14':
        k=max(0,(u-.45)/.35)
        if k>0:
            k=min(1,k);R=max(10,c[2]*H) if len(c)>2 else 200;l=Image.new('RGBA',(700,420));d=ImageDraw.Draw(l);d.rounded_rectangle((6,6,694,414),34,fill='#1b2a24',outline='#e9d8b0',width=14);d.text((350,120),'YOU - BROCK',font=fnt('m',78),fill='white',anchor='mm');d.text((350,270),'0 - 1,000',font=fnt('m',132),fill='#ffd84a',anchor='mm')
            s=R*1.5/700;l=l.resize((max(4,int(700*s)),max(3,int(420*s))),Image.LANCZOS).rotate(-3,Image.BICUBIC,expand=True);l.putalpha(l.split()[3].point(lambda v:int(v*.92*k)));im.paste(l,(int(c[0]*W-l.width/2),int(c[1]*H-l.height/2+R*.05)),l)
    a=np.asarray(im,'float32')*VG;return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def caption(im,s,age):
    if not s: return im
    f=fnt('l',64);z=1+.10*max(0,1-age/.10);f=fnt('l',int(64*z));text(im,(W/2,H-88),s.upper(),f,'white',10);return im
