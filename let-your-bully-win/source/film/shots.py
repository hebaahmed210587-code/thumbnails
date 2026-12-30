from core import *
SH=[]
def S(id,cue,cam,fn,mv=(1,1.08,.5,.45),fx=(),st=2,blur=3,dark=.9): SH.append(dict(id=id,cue=cue,cam=cam,fn=fn,mv=mv,fx=list(fx),st=st,blur=blur,dark=dark))
def D(id,cue,card,fx=(),**k): SH.append(dict(id=id,cue=cue,card=card,fx=list(fx),k=k))
def full(x=0,r=0,z=4.2,d=17): return ((x,-d,z+.2),(x,0,z),36,r)
def mid(x=0,r=0,z=5.0): return ((x,-11,z+.3),(x,0,z),40,r)
def clo(x=0,r=0,z=5.85): return ((x,-9,z+.1),(x,0,z),50,r)
def kfull(x=0,r=0): return ((x,-12,2.9),(x,0,2.55),38,r)
def kclo(x=0,r=0,z=3.85): return ((x,-7,z),(x,0,z),46,r)
def gclo(x=0,r=0,z=9.6): return ((x,-13,z-.8),(x,0,z),44,r)
def gful(x=0,r=0,z=6): return ((x,-23,3.2),(x,0,z),34,r)
nod=lambda a=6,w=5:(lambda c,t,u:c.h.__setitem__(0,c.h[0]+a*math.sin(t*w)))
def talk(c,t,u): c.h[0]+=3*math.sin(t*9);c.h[2]+=2*math.sin(t*5)
def trem(k=.03): return lambda c,t,u:(c.pos.__setitem__(0,c.pos[0]+k*math.sin(t*61)),c.h.__setitem__(2,c.h[2]+1.5*math.sin(t*47)))
def seq(*L): return [f() if callable(f) else f for f in L]
# ================= 2 the promise
def b():
    hall();C('hero7','fistdown','worry',0,0,-12,hr=(6,0,0))
S('A01','n06.1',kfull(0),b,(1.0,1.12,.5,.6))
def b(): hall();C('hero7','fistdown','mean',0,0,0,hr=(8,0,0),m=trem(.012))
S('A02','n06.2',kclo(0,-4),b,(1.0,1.16,.5,.5),[('lines',.6)])
def wallx(x=3.1): box((x+.5,1,5),(1,12,12),T('wx','e9b35c',True),ol=1)
def b():
    hall();tag('f',wallx);C('hero7','wind','angry',.4,0,84,sw=[(.45,'hit','angry')],m=lambda c,t,u:c.pos.__setitem__(0,lerp(-.4,1.2,eout((u-.45)/.2))if u>.45 else -.4))
S('A03','n06.3',((-.2,-11,3.2),(.9,0,2.7),40,3),b,(1.0,1.08,.7,.5),[('shakeat',.45,26)],st=1)
def b():
    hall();tag('f',lambda:wallx(2.0));C('hero7','hit','mean',.42,0,86)
S('A04','n07.1',((-.6,-6.2,3.3),(1.35,0,2.95),46,6),b,(1.0,1.2,.72,.46),[('bwhit',0),('crack',.735,.47,.25,1.5),('hush',)])
def b():
    G.update(HALLG);bg(lin('c98f3f'));tag('b',lambda:(floor(),box((0,4,9),(70,.4,20),T('wl','e9b35c'),ol=0),box((0,3.7,.8),(70,.2,1.6),T('wl2','c9834a'),ol=.6)));C('hero7','fistdown','shock',-3.2,1.5,150,hr=(-14,0,0))
S('A05','n08.1',((-1,-17,4.0),(0,0,4.6),34,-2),b,(1.0,1.1,.5,.4),[('crack',.42,.60,0,2.6),('shake',5)],blur=1)
def b():
    G.update(HALLG);bg(lin('fbe3b0'))
    def f():
        for i in range(-2,9):
            for j in range(-2,2): box((j*3+1.5,i*5,-.1),(2.95,4.95,.2),T('fa' if (i+j)%2 else 'fb','d9cdb8' if (i+j)%2 else 'c4b39b',True),ol=0)
        for a in(-1,1):
            for i in range(-2,18): box((a*6.6,i*2.5,4.2),(1.4,2.42,8.4),T('lk','2f9c95' if i%3 else '1d6f6d'),ol=.7)
        box((0,18,12.3),(16,60,.3),T('ce','f4dca8'),ol=0)
        for i in range(0,8): box((0,i*5,12.0),(3,1.6,.2),flat('lt',(1,1,.92)),ol=.7)
    tag('b',f);debris(34,(0,8,11),4,'e8dcc8',7,.1,9);debris(26,(2,3,11),9,'c9b79a',6,.3,9)
S('A06','n08.2',((0,-9,3.4),(0,10,5.0),26,5),b,(1.05,1.18,.5,.42),[('crack',.5,.92,-1.57,2.4),('crack',.5,.06,1.4,1.6),('shake',16)],st=1,blur=1)
def b():
    G.update(DAY);bg(lin('8fc4ec'));tag('b',lambda:(box((0,0,-.3),(160,60,.6),T('gd','9cc47a',True),ol=0),box((0,-6,.02),(5,24,.1),T('pt','d8cbb4',True),ol=0),[ellip((x,16,z),(4,3,z),T('tr'+str(i),c),.9) for i,(x,z,c) in enumerate(((-27,5,'6fa85a'),(-22,4,'7fb868'),(23,4.6,'6fa85a'),(28,5.6,'7fb868')))],[ellip((x,34,17+a),(4.5,1,1.3),flat('cl',(1,1,1)),0) for x,a in((-20,0),(-16.5,.9),(13,2),(16.5,2.8),(20,2))]))
    S_,L_=shatter(B.school_panels(),0,8,t0=.62,seed=4,g=15,core_='d8c8b4',pile=2.6);a=tag('f',schoolsign(0,0,0));mv(a,lambda o,t,u:(setattr(o,'location',V((.4*max(0,t-.7),5.4-2.2*max(0,min(.8,t-.7)),max(.9,6.1-7.5*max(0,t-.66)**2)))),setattr(o,'rotation_euler',(-1.0*min(1,max(0,t-.8)*1.6),.35*min(1,max(0,t-.62)*2.4),0))))
    for k in a.children: mv(k,lambda o,t,u:None)
    puffs(16,-19,19,3.2,5.4,.72,2,'e4d3ba',2.7,1.6,.9);puffs(9,-15,15,10,12,.85,5,'d6c3a8',4.2,4.2,1.0);debris(26,(0,5.5,8),13,'c9704e',7,.66,12,(5,4));debris(20,(-10,6,6),14,'e8dcc8',5,.70,12,(6,3.4));debris(20,(10,6,6),15,'e8dcc8',5,.70,12,(6,3.4))
S('A07','n08.3',((-3,-31,3.4),(0,8,8.2),32,-2),b,(1.0,1.08,.5,.5),[('shake',14)],st=1,blur=1)
def ruins(day=True):
    G.update(DUSTG);bg(lin('e8c9a0'))
    tag('b',lambda:(box((0,0,-.3),(160,60,.6),T('gd','b9a486',True),ol=0),[box((x,34,h/2),(w,2,h),T('hz',c),ol=0) for x,h,w,c in((-24,7,9,'dcb890'),(-13,10,6,'d8b48c'),(2,6,12,'dcb890'),(15,9,7,'d8b48c'),(26,12,9,'dcb890'))]))
    wallrest(-13.5,13,11,11,'c9704e',3);wallrest(-3.2,17,7,6.5,'dc9560',8);wallrest(4.2,16.5,6,5,'c9704e',12);wallrest(13.8,13,11,12.5,'c9704e',5)
    r=random.Random(9)
    for i in range(30):
        x=-17+34*(i+r.random())/30;q=r.uniform(.6,1.5)
        if abs(x)<5: q*=.7
        slab(x,r.uniform(5.5,11),q*.33,q,i,r.choice(('c9704e','dc9560','c9704e','6a4660')),(r.uniform(-85,-35),r.uniform(-25,25),r.uniform(-50,50)))
    rubble(26,-17,17,4,9,3,'cdbda6','b',.7)
def b():
    ruins()
    for i,(x,e) in enumerate(((-5.2,'worry'),(-2.6,'scared'),(0,'worry'),(2.6,'scared'),(5.2,'worry'))): C('stu','hurt' if i%2 else 'stand',e,x,.6*(i%2),-10+6*i,s=.62 if i not in(2,) else .92,seed=i)
S('A08','n09.1',((0,-15,3.8),(0,0,3.4),36,0),b,(1.04,1.14,.5,.55),[('dust',.5,.9,0,.35)])
def b(): ruins();C('mom','hurt','tear',0,3,0,hr=(6,0,-6),m=lambda c,t,u:(c.pos.__setitem__(1,lerp(4.5,0,u)),c.pos.__setitem__(2,.10*abs(math.sin(t*4)))))
S('A09','n09.2',((0,-13,5),(0,0,4.6),38,2),b,(1.0,1.12,.5,.35),[('dust',.5,1.0,0,.5,.8)])
def b(): ruins();C('mom','kneel','warm',1.75,0,-68,-1.25,hr=(10,0,0));C('hero7','fistdown','tear',-1.35,0,66,hr=(-6,0,0))
S('A10','n10.1',((.2,-10.5,3.9),(.2,0,3.4),40,0),b,(1.0,1.12,.55,.45))
def hands(mf,ex='mean',who='hero7',s=1.0):
    ruins();C('hero7','lookf',ex,-.75,.25,60,sw=[(.55,'look',ex)]);C('mom','kneel','warm',1.65,0,-72,-1.45)
def b(): hands(0)
S('A11','n10.2',((.35,-5.4,3.3),(.32,0,2.62),46,4),b,(1.0,1.14,.5,.55))
def b(): ruins();C('mom','kneel','talk',0,0,-14,-1.0,hr=(8,0,-4),m=talk)
S('A12','c01.1',((-.3,-8,4.9),(0,0,4.85),46,-2),b,(1.0,1.10,.5,.45))
def b(): ruins();C('hero7','stand','tear',0,0,8,hr=(0,0,0),m=lambda c,t,u:c.h.__setitem__(0,c.h[0]+(9*math.sin(min(1,u*1.6)*3.14))))
S('A13','n11.1',kclo(0),b,(1.0,1.14,.5,.45))
D('A14','n12.1','mapwave')
def b():
    arena_(dict(ARG,KEY=(1,.86,.72),SH=(.42,.26,.46)));C('krag','kwind','roar2',2.6,0,-72,m=lambda c,t,u:None if u>.35 else c.h.__setitem__(2,c.h[2]+4*math.sin(t*30)),sw=[(.42,'kwind','shock')]);C('fig','guard','scared',-3.4,-.4,82,m=trem(.03))
S('A15','n12.1@.55',((0,-23,4.0),(0,0,5.9),34,-3),b,(1.0,1.12,.6,.4))
def b():
    arena_(dict(ARG,KEY=(1,.86,.72),SH=(.42,.26,.46)));C('krag','kstand','shock',0,0,-20)
S('A16','n13.1',((-1.2,-9,1.5),(0,0,1.1),38,4),b,(1.0,1.16,.5,.6),[('rings',.5,.74),('shake',7)])
def b(): arena_(dict(ARG,KEY=(1,.86,.72),SH=(.42,.26,.46)));C('krag','kstand','mean',0,0,0,hr=(6,0,-4))
S('A17','n14.1',gclo(0,-4),b,(1.0,1.18,.5,.45),[('name','KRAG')])
def b():
    arena_(dict(ARG,KEY=(1,.86,.72),SH=(.42,.26,.46)));C('krag','kwalk','mean',1,2,-150,sw=[(.33,'kwalk2','mean'),(.66,'kwalk','mean')],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(0,3.2,u)),c.pos.__setitem__(1,lerp(-1,7,u))));C('fig','lie','shutscared',-4.6,-2.6,40,.75,rx=-90,sh=False)
S('A18','n14.2',((0,-23,5.5),(0,2,5.2),34,2),b,(1.0,1.1,.5,.45))
# ================= 3 one thousand losses
def b():
    hall();C('brock7','shove','mean',-1.7,0,84,m=lambda c,t,u:c.pos.__setitem__(0,lerp(-3.6,-1.4,eout(u/.35))));C('hero7','stand','bored',1.0,0,-80,m=lambda c,t,u:c.rot.__setitem__(0,-5*eout((u-.3)/.2)))
S('B01','n15.1',kfull(0,-3),b,(1.0,1.1,.5,.5),[('shakeat',.3,10)])
def b(): hall();C('hero7','stand','bored',0,0,-24,hr=(6,0,14))
S('B02','n15.2',((.1,-6.4,3.7),(.1,0,3.5),44,3),b,(1.0,1.1,.5,.5),[('leaf',.36,.66)])
def b():
    hall();C('brock7','shove','shock',-2.4,0,84);C('hero7','ouch','bored',1.2,0,-76,m=lambda c,t,u:(c.rot.__setitem__(0,-86*ease(u/.6,2)),c.pos.__setitem__(2,.5*math.sin(min(1,u/.6)*3.14)+.45*ease(u/.6,2)),c.pos.__setitem__(0,1.0+1.0*u)))
S('B03','n16.1',((1.0,-15,2.9),(1.0,0,2.6),36,3),b,(1.0,1.08,.6,.6),[('shakeat',.6,8)],st=1)
def pun(wall,lock,dk,flip=1,s=1.0,hx='bored',soft=False,bx='effort'):
    G.update(HALLG);hall(lock=lock,dk=dk,wall=wall)
    C('brock','hit',bx,-2.5*flip,0,78*flip,rx=10,s=1.04*s,m=lambda c,t,u:c.pos.__setitem__(0,(-3.6+1.2*eout(t/.35))*flip*s))
    C('hero','ouch',hx,1.75*flip,0,-66*flip,s=s,hr=(-8,0,18*flip),m=lambda c,t,u:(c.pos.__setitem__(0,(1.3+1.4*eout(t/.35))*flip*s),c.pos.__setitem__(2,.1+.5*math.sin(min(1,t/.45)*3.14)),c.rot.__setitem__(0,-6-24*eout(t/.35))))
def b(): pun('8fb8d8','c2485a','7d2f3e',-1,.8)
S('B04','n17.1',((-1.5,-12.5,4.4),(0,0,4.3),36,5),b,(1.0,1.1,.5,.45),[('burst',.44,.45),('lines',.66),('shakeat',0,16)],st=1)
def b(): hall(wall='d98a7a',lock='5468c4',dk='3c4a8f');C('hero','guard','focus',0,0,-38,hr=(0,0,0),m=lambda c,t,u:c.h.__setitem__(0,lerp(-4,20,eout(u/.4))))
S('B05','n17.2',clo(-.1,3),b,(1.0,1.08,.5,.5),[('chalk','chin')])
def b():
    hall(wall='d98a7a',lock='5468c4',dk='3c4a8f');C('brock','hit','effort',-2.9,0,82,rx=8);C('hero','ouch','bored',1.1,0,-60,m=lambda c,t,u:(c.rot.__setitem__(2,-60-250*io(u)),c.pos.__setitem__(0,1.0+1.0*u),c.rot.__setitem__(1,14*math.sin(u*3.1))))
S('B06','n17.3',full(-.4,-4,4.4,15),b,(1.0,1.1,.6,.45),[('chalk','roll'),('lines',.7)],st=1)
def b():
    G.update(dict(HALLG));bg(lin('20305e'));C('brock','hit','effort',-3.0,0,84,rx=8);C('hero','stand','bored',.72,0,-86)
S('B07','n18.1',((-.8,-8,5.1),(-.75,0,4.9),36,0),b,(1.0,1.18,.5,.47),[('blue',),('chalk','break')])
def b(): pun('e9b35c','2f9c95','1d6f6d',1,.86)
S('B08','n19.1',((1.5,-13.5,4.4),(0,0,4.6),34,-4),b,(1.0,1.08,.5,.45),[('burst',.53,.45),('count','YEAR 2','50'),('shakeat',0,18)],st=1)
def b(): pun('8fb8d8','c2485a','7d2f3e',-1,.95)
S('B09','n19.2',((-3.2,-12.5,6.5),(0,0,5.0),33,6),b,(1.0,1.08,.5,.45),[('burst',.40,.52),('count','YEAR 6','400'),('shakeat',0,18),('whip',1)],st=1)
def b():
    G.update(HALLG);bg(lin('c98f3f'));tag('f',lambda:floor());C('hero','lie','bored',0,-4.2,0,.75,rx=-90,hr=(0,0,-6),sh=False)
S('B10','n19.3',((.1,-.61,16),(.1,-.6,0),34,-46),b,(1.12,1.0,.5,.5),[('count','YEAR 10','1,000'),('shakeat',0,24),('whip',-1)],blur=0,dark=1)
def b(): kitchen();C('mom','givef','worry',1.55,0,-70,s=1.0,hr=(4,0,0));C('hero','stand','bored',-1.35,0,64)
S('B11','n20.1',((.1,-11.5,5.4),(.1,0,5.0),40,0),b,(1.0,1.12,.45,.4))
def b(): kitchen();C('hero','stand','calm2',0,0,6,m=lambda c,t,u:c.h.__setitem__(2,c.h[2]+lerp(-26,22,io(u))))
S('B12','n20.2',clo(0,-3),b,(1.0,1.1,.5,.5),[('spark',.24,.45)])
def b(): kitchen();C('momc','stand','worry',0,0,-16,hr=(8,0,-5))
S('B13','n21.1',clo(0,2,5.8),b,(1.0,1.12,.5,.45))
def b():
    hall();C('hero','walk','bored',0,-1.4,-30,sw=[(.25,'walk2','bored'),(.5,'walk','bored'),(.75,'walk2','bored')],hr=(12,0,0),m=lambda c,t,u:c.pos.__setitem__(0,lerp(1.8,-1.2,u)))
    for i,(x,p,e) in enumerate(((-6.4,'point','laugh'),(-3.8,'stand','laugh'),(4.0,'point','laugh'),(6.6,'stand','smug'))): C('stu',p,e,x,2.3,30 if x<0 else -30,s=.98,seed=i,m=lambda c,t,u:c.pos.__setitem__(2,.12*abs(math.sin(t*9+c.seed))))
S('B14','n21.2',((0,-15.5,5.0),(0,0,4.5),35,-2),b,(1.0,1.1,.5,.5),[('bubble','COWARD!',.22,.17,.1,-5),('bubble','COWARD!',.79,.15,.4,6)])
# ================= 4 the steps
def b(): steps_night();C('brock','sit','worry',1.0,6.0,-8,z=-.7,hr=(14,0,0),sh=False);C('hero','walk','calm2',-4.6,-3.5,165)
S('C01','n22.1',((-1.5,-17,5.6),(0,5,5.0),33,2),b,(1.0,1.12,.6,.5),blur=1.2)
def b(): steps_night();C('brock','sit','worry',0,4.6,-10,z=-.9,hr=(12,0,-6),sh=False)
S('C02','n22.2',((0,-6.5,4.8),(0,4.6,4.0),42,0),b,(1.0,1.12,.5,.45))
def b():
    steps_night()
    def cup(): tb([(0,2.6,1.35),(0,2.6,2.0)],[.42,.6],T('cp','e0596a',True),18,1);ellip((0,2.6,2.15),(.72,.72,.42),T('ic','ffe6ee',True),1);tb([(0,2.6,2.4),(0,2.6,3.1)],[.07,.07],T('cn','5ac8f0'),10,.6)
    tag('f',lambda:(cup(),box((0,3.2,.7),(24,2.6,1.3),T('stp','8088b8',True),ol=.8)))
S('C03','n23.1',((-.6,-3.2,3.0),(0,2.6,2.2),42,4),b,(1.0,1.14,.5,.45),[('candle',.505,.335)],blur=6)
D('C04','n23.2','msgs',first=1)
D('C05','n23.3','msgs',first=0)
def b(): steps_night();C('brock','sit','worry',0,4.6,-20,z=-.9,hr=(12,0,0),sh=False,sw=[(.45,'sit','mean')],m=lambda c,t,u:(c.h.__setitem__(2,lerp(-10,26,eout((u-.3)/.25))),c.h.__setitem__(0,lerp(12,0,u*2))))
S('C06','n24.1',((0,-6,4.9),(0,4.6,4.5),50,-3),b,(1.0,1.12,.5,.4))
def b(): steps_night();C('hero','stand','calm2',0,-2,12,sw=[(.35,'stand','shut')],m=lambda c,t,u:c.h.__setitem__(0,lerp(0,16,eout((u-.35)/.3))))
S('C07','n24.2',((0,-11,5.9),(0,-2,5.75),50,3),b,(1.0,1.1,.5,.45))
def b():
    steps_night();C('brock','sit','bored',4.3,5.0,-60,z=-.8,sh=False,sw=[(.12,dict(P['sit'],B=[(1.15,-1.0,4.3),(.95,-2.1,4.7)],h=('relax','open')),'bored')]);C('hero','stand','shut',-3.4,0,62,sw=[(.62,'look','shock')])
    s=sandwich();mv(s,lambda o,t,u:(setattr(o,'location',V((lerp(2.6,-1.95,(u-.12)/.5),lerp(3.6,-.9,(u-.12)/.5),lerp(5.2,4.55,(u-.12)/.5)+2.6*math.sin(3.14*max(0,min(1,(u-.12)/.5)))))),setattr(o,'rotation_euler',(0,-7*max(0,min(1,(u-.12)/.5)),0)),setattr(o,'scale',(.55,)*3)))
S('C08','n25.1',((-.2,-15,5.6),(0,1,5.0),34,-2),b,(1.0,1.08,.45,.45),st=1,blur=1.5)
def b():
    steps_night();C('brock','siteat','chew',3.4,5.6,-14,z=-.7,sh=False,m=lambda c,t,u:c.h.__setitem__(0,8+3*math.sin(t*8)));C('hero','siteat','chew',-3.4,5.6,14,z=-.7,sh=False,m=lambda c,t,u:c.h.__setitem__(0,8+3*math.sin(t*7+1)))
    for x,a in((3.95,-10),(-2.55,14)): s=sandwich();s.location=(x,3.6,4.15);s.scale=(.38,)*3;s.rotation_euler=(0,0,rad(a))
S('C09','n26.1',((0,-15,6.0),(0,5,4.6),34,0),b,(1.0,1.1,.5,.45),blur=1.2)
def b(): pun('e9b35c','2f9c95','1d6f6d',1)
S('C10','n27.1',((1.5,-14.5,4.6),(0,0,5.35),33,-4),b,(1.0,1.1,.5,.45),[('burst',.55,.45),('shakeat',0,14)],st=1)
def b():
    hall();C('brock',P['hit'],'bored',-3.0,0,84,rx=6,m=lambda c,t,u:c.pos.__setitem__(0,lerp(-4.4,-3.15,io(u/.5))));C('hero','stand','calm2',.72,0,-84)
S('C11','n28.1',((-.9,-8.0,5.3),(-.55,0,5.1),42,0),b,(1.0,1.12,.55,.45),[('pat',.60,.50,.5)])
# ================= 5 the truck
def b():
    street();E=truck();E.rotation_euler=(0,0,rad(74));mv(E,lambda o,t,u:setattr(o,'location',V((lerp(4.5,.6,u),lerp(22,-1,u),.05*math.sin(t*40)))))
S('D01','n29.1',((-1.5,-15,2.0),(0,4,3.8),30,-6),b,(1.0,1.12,.5,.5),[('lines',.55),('shake',9),('smoke',.6,.72)],st=1,blur=1.5)
def b(): street();C('brock','stand','calm2',0,0,-30,sw=[(.30,'ouch','shock')],m=lambda c,t,u:c.h.__setitem__(2,0 if u<.3 else 14))
S('D02','n29.2',((0,-11,4.6),(0,0,5.2),36,5),b,(1.0,1.2,.5,.42),[('shadowgrow',),('lines',.6)])
def b(): street();C('brock','guard','shutscared',.4,0,84,rx=-6,m=trem(.04));C('hero','foot','bored',-1.5,-1.5,84,m=lambda c,t,u:(c.pos.__setitem__(0,lerp(-4.2,-1.4,eout(u/.45)))))
S('D03','n30.1',full(.6,-2,4.3,15),b,(1.0,1.1,.5,.5),[('light',)],blur=2)
def b():
    street();C('hero','foot','bored',-2.6,0,86);E=truck();mv(E,lambda o,t,u:setattr(o,'location',V((lerp(16,3.35,ease(u/.97,1.4)),1.2,0))))
S('D04','n30.1@.72',((1.0,-9.5,2.0),(.9,0,2.2),40,4),b,(1.0,1.1,.4,.55),[('lines',.5),('shake',6)],st=1,blur=3)
def b():
    street();C('brock','guard','shutscared',-1.6,.9,84,rx=-6);C('hero','foot','bored',-3.4,-1.0,86);E=truck();crumple(E);debris(30,(1.0,-.4,3),7,'f08a24',13,.03,8)
    mv(E,lambda o,t,u:(setattr(o,'location',V((2.75+.4*math.exp(-3*t)*math.sin(t*20),.5,0))),setattr(o,'scale',(lerp(1,.30,eout(t/.4,2.4)),1.04,lerp(1,1.16,eout(t/.35)))),setattr(o,'rotation_euler',(0,rad(lerp(0,11,eout(t/.5))),0))))
S('D05','n31.1',((-1.5,-17,4.0),(1.2,0,4.6),31,-5),b,(1.0,1.1,.5,.5),[('bwhit',.0),('rings',.50,.66),('shakeat',0,34),('smoke',.62,.40)],st=1,blur=1.5)
def crumple(E,k=.55,seed=3):
    r=random.Random(seed)
    for o in bpy.data.objects:
        if o.parent==E and o.type=='MESH' and len(o.data.vertices)<=8:
            for v in o.data.vertices: v.co+=V((r.uniform(-1,1)*k*1.5,r.uniform(-1,1)*k*.5,r.uniform(-1,1)*k*.7))
def wreck(x=6,y=4.5): E=truck();crumple(E);E.location=(x,y,0);E.scale=(.34,1.04,1.16);E.rotation_euler=(0,rad(11),0);return E
def b(): street();wreck();C('brock','guard','shutscared',0,0,-8,sw=[(.5,'guard','peek')],m=trem(.02))
S('D06','n32.1',((0,-13.5,5.0),(.8,0,4.9),38,0),b,(1.0,1.06,.5,.45),[('whip',1),('phone',('HE STOPPED A TRUCK','WITH ONE HAND??','WHO IS THAT')),('smoke',.75,.35)],blur=1.5)
def b():
    street(lit=0,cols=('f0a86a','e07a8a','8fb0e0','e8c77a','8fc4ae'));E=grp(lambda:(box((0,0,2.0),(11,4.6,1.7),T('cr','e8344a',True),ol=1.2),box((.6,0,3.1),(5,4,.9),T('cr','e8344a',True),ol=1),[tb([(x,-2.4,1.1),(x,-2.2,1.1)],[1.1,1.1],T('wh','2a2636'),20,1) for x in(-3.4,3.4)],[ellip((x,-2.35,2.0),(.3,.1,.3),flat('hl',(1,.93,.6)),.7) for x in(-5,5)]))
    mv(E,lambda o,t,u:setattr(o,'location',V((lerp(-2.4,2.2,u),1,0))));C('brock','cheer','happy',0,1,-10,z=1.2,sh=False,sw=[(.35,'wave','happy'),(.7,'cheer','happy')],m=lambda c,t,u:c.pos.__setitem__(0,lerp(-2.4,2.2,u)))
S('D07','n33.1',((0,-19,4.4),(0,0,5.4),35,-2),b,(1.0,1.1,.5,.45),[('confetti',),('crowdfg',)],blur=1.5)
def square(g=DAY,sky='8fc4ec',lit=.1,**k): street(g=g,sky=sky,lit=lit,y=14,**k)
def b(): square();p=pedestal();statue();C('hero','stand','bored',-4.6,-3.0,24);C('brock','stand','worry',4.4,-3.0,-24,hr=(-14,0,0))
S('D08','n33.2',((0,-23,3.2),(0,0,6.4),33,0),b,(1.0,1.14,.5,.35),[('spark',.5,.2),('confetti',)],blur=1.5)
def b(): square();C('brock','stand','doubt',0,0,-14,hr=(4,0,0),m=lambda c,t,u:c.h.__setitem__(2,c.h[2]-14*io(u)))
S('D09','n34.1',clo(0,-2,5.9),b,(1.0,1.12,.5,.45))
def mics(x0=0,y=-2.2,z=4.4):
    def f():
        for i,(x,c) in enumerate(((-1.3,'d8262f'),(-.5,'2450e6'),(.45,'2f9c95'),(1.3,'f2b632'))): tb([(x0+x*1.7,y-1.6,z-2.6),(x0+x,y,z)],[.10,.10],T('mc','2a2636'),10,.8);ellip((x0+x*.96,y+.05,z+.15),(.24,.24,.30),T('mh','3a3350'),.8);box((x0+x*1.12,y-.25,z-.35),(.5,.42,.36),T('mq',c,True),ol=.8)
    tag('f',f)
def b(): square();mics();C('brock','stand','worry',0,0,0,sw=[(.35,'stand','talk'),(.75,'stand','worry')])
S('D10','n34.2',((0,-10,5.4),(0,0,5.4),40,2),b,(1.0,1.1,.5,.42),[('flashes',)])
D('D11','n35.1','ring')
def b(): square();C('brock','phone','worry',0,0,-10,hr=(2,0,6),sw=[(.42,'phone','cryhappy')]);ph=box((1.22,-.62,5.95),(.16,.52,.95),T('ph','1a1526'),(0,8,-10),.8);ph['lay']='f'
S('D12','n35.3',clo(0,0,5.8),b,(1.0,1.14,.5,.45))
def b(): square();C('brock','wave','happy',0,0,0,sw=[(.55,'wave','worry')],m=lambda c,t,u:c.rot.__setitem__(1,2*math.sin(t*8)))
S('D13','n36.1',mid(0,-2,5.3),b,(1.0,1.12,.5,.4),[('flashes',),('crowdfg',)])
def b():
    square();C('brock','walk','happy',2.6,.8,70,sw=[(.25,'walk2','happy'),(.5,'walk','happy'),(.75,'walk2','happy')],m=lambda c,t,u:c.pos.__setitem__(0,lerp(.8,4.2,u)));C('hero','bag','bored',-2.4,-.6,64,sw=[(.5,'bag','bored')],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(-3.6,-.6,u)),c.pos.__setitem__(2,.08*abs(math.sin(t*7)))));B_=bagprop();B_.scale=(1.35,)*3;mv(B_,lambda o,t,u:setattr(o,'location',V((lerp(-4.6,-1.6,u),.5,4.55+.08*abs(math.sin(t*7))))))
S('D14','n36.2',full(0,2,4.4,16),b,(1.0,1.08,.45,.45),[('crowdbg',)])
# ================= 6 Krag
def den():
    G.update(dict(NIGHT,L=(.1,-.75,.55),KEY=(.62,.76,1.0),SH=(.20,.20,.42)));bg((.012,.01,.04));tag('b',lambda:(floor('2c2a55','26244c',8,3),box((0,9,8),(60,.4,22),T('dw','28264e'),ol=0)))
def b(): den();C('krag','ksit','mean',-3.4,0,150,z=-1.4,sh=False)
S('E01','n37.1',((-1,-16,6.4),(0,4,5.8),33,0),b,(1.0,1.12,.66,.40),[('tvwall','D06')],blur=0)
def b():
    G.update(dict(DAWN,KEY=(1,.74,.56),SH=(.42,.26,.48)));bg(lin('f0956a'));r=random.Random(3)
    tag('b',lambda:(box((0,0,-.3),(200,90,.6),T('sd','c96f5a',True),ol=0),[ellip((x,50,-3),(16,6,r.uniform(9,19)),T('mt','8a4668' if i%2 else 'a35468'),1) for i,x in enumerate(range(-60,61,15))],ellip((14,60,20),(7,1,7),flat('sun',(1,.88,.55)),0)))
    C('krag','kwalk','mean',0,0,62,sw=[(k/6,'kwalk2' if k%2 else 'kwalk','mean') for k in range(1,6)],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(-4,3.6,u)),c.pos.__setitem__(2,.25*abs(math.sin(u*9.4)))))
S('E02','n38.1',((0,-25,3.2),(0,0,6.6),34,0),b,(1.0,1.08,.5,.5),[('years',)],blur=1)
D('E03','n39.1','mappins')
def b():
    arena_(dict(ARG,KEY=(1,.86,.72),SH=(.42,.26,.46)));C('krag','kstand','bored',0,1.4,0)
    for i,(x,y,a) in enumerate(((-5.2,-1.6,50),(4.8,-2.2,-60),(-1.6,-3.8,95))): C('fig','lie','shutscared',x,y,a,.75,rx=-90,sh=False,cols=dict(FIG,hood=('2f9c95','b8434f','7b4fa8')[i],hair=('2a2030','c9973f','8a3f22')[i]))
S('E04','n39.2',((0,-24,6.2),(0,0,5.2),34,3),b,(1.0,1.12,.5,.4))
def b(): arena_(dict(ARG,KEY=(1,.86,.72),SH=(.42,.26,.46)));C('krag','kstand','bored',0,0,10,m=lambda c,t,u:c.h.__setitem__(0,lerp(0,12,io(u))))
S('E05','n40.1',gclo(0,3),b,(1.0,1.1,.5,.45))
def smallcity(t0=.35):
    G.update(DUSTG);bg(lin('f0b98a'));tag('b',lambda:(box((0,0,-.3),(200,90,.6),T('sd','a08a92',True),ol=0),[box((x,60,h/2),(w,2,h),T('hz','e2aa82'),ol=0) for x,h,w in((-34,15,9),(-22,22,8),(-9,14,10),(6,19,8),(20,24,9),(34,16,10))]));tag('b',lambda:[bld(x,24+abs(x)*.2,6.4,h,4,c,lit=.1,seed=i) for i,(x,h,c) in enumerate(((-27,11,'c9776a'),(-19.5,15,'8f9ccf'),(-12,10,'d9b77a'),(12,12,'7fae9f'),(19.5,16,'e2a06a'),(27,10,'c9776a')))])
    for i,(x,w,h,c) in enumerate(((-10.6,4.6,10,'e2a06a'),(-6.0,3.8,7,'8f9ccf'),(6.0,3.8,8,'c9776a'),(10.7,4.6,11,'7fae9f'))):
        F,tr,dk,gh=B.facade(w,h,c,random.Random(i*7+4),h>=10,'86a8cc','ffe9a8',.1,1.25,1.9);F=[f for f in F if f[0]!='AWN'];w2=w/2
        P=[dict(poly=rc(-w2,0,w2,h),col=c,F=F,d=2.6,y=0,n=int(w*h*.62)),dict(poly=rc(-w2-.25,h,w2+.25,h+.7),col=tr,F=[],d=3.0,y=0,n=4)]
        shatter(P,x,3+abs(x)*.12,t0=t0+.10+.02*abs(x)*.5,seed=i+2,g=14,lean=(.10 if x>0 else -.10),pile=1.3,spread=.8,pre=.10,core_='cdb49a')
    for a in(-1,1): puffs(7,a*4.6 if a>0 else -13.5,13.5 if a>0 else -4.6,-.2,1.4,t0+.22,3+a,'e6c4a0',1.7,1.0,.9);debris(18,(a*8.3,1.5,5),20+a,'d8b898',5,t0+.12,11,(4,3.6))
def b(): smallcity(.30);C('krag','klift','mean',0,0,0,z=2.6,sw=[(.18,'kstand','angry')],m=lambda c,t,u:c.pos.__setitem__(2,lerp(3.2,0,ease((t-.05)/.24,2))))
S('E06','n40.1@.55',((0,-27,3.0),(0,0,6.0),34,-3),b,(1.0,1.1,.5,.5),[('shakeat',.17,40),('rings',.5,.86)],st=1,blur=1)
D('E07','n41.1','tvpause')
def b(): den();C('krag','kstand','mean',0,0,-8,sw=[(.40,'kstand','meang')],hr=(6,0,0))
S('E08','n41.2',gclo(0,-3),b,(1.0,1.18,.5,.45),[('tvglow',)])
def b(): square();C('krag','kpoint','talka',0,0,0,sh=False,m=talk)
S('E09','n42.1',((.4,-17,8.0),(0,0,8.2),40,0),b,(1.0,1.05,.5,.45),[('bigscreen','3 DAYS')])
# ================= 7 falling
def b(): bedroom();C('brock','wave','scared',.2,7.0,-6,z=-.6,lay='b',sh=False,m=lambda c,t,u:c.pos.__setitem__(1,7.0-.18*abs(math.sin(t*16))));C('hero','stand','calm2',-4.6,-1.2,150)
S('F01','n43.1',((-1,-15,5.9),(0,4,5.6),34,0),b,(1.0,1.1,.55,.42),[('daycard','DAY 1')],blur=.6)
def night_b(): G.update(NIGHT);bg(lin('1a1c4a'));tag('b',lambda:cityfar(28,-10))
def b(): night_b();C('brock','shake','scared',0,0,0,m=lambda c,t,u:(c.pos.__setitem__(0,.035*math.sin(t*70)),c.pos.__setitem__(2,.02*math.sin(t*53))))
S('F02','n43.3',((0,-7.5,4.9),(0,0,4.6),44,3),b,(1.0,1.1,.5,.55),[('trem',)])
def b(): night_b();C('brock','stand','talk',0,0,-8,m=talk)
S('F03','c02.1',clo(0,-2),b,(1.0,1.12,.5,.45))
def b(): G.update(NIGHT);bedroom();C('hero','stand','calm2',0,0,10,sw=[(.45,'stand','talkc')])
S('F04','n44.1',clo(0,2),b,(1.0,1.1,.5,.45))
def b(): bedroom();C('hero','pocket','shut',0,0,16,m=lambda c,t,u:c.h.__setitem__(0,lerp(0,12,io(u*1.6))))
S('F05','n44.2',((0,-10.5,5.4),(0,0,5.2),42,-2),b,(1.0,1.08,.5,.45))
def b(): roof();C('brock','beg','worry',1.8,0,-66,m=lambda c,t,u:c.pos.__setitem__(2,.05*math.sin(t*9)));C('hero','stand','bored',-1.8,0,62)
S('F06','n45.1',((0,-13.5,5.2),(0,0,4.9),37,0),b,(1.0,1.12,.55,.42),blur=1.5)
D('F07','n46.1','strip')
def fall(c,t,u,x0=0,d=1,a=.15,b=.75,back=True,spin=0):
    k=ease((u-a)/(b-a),1.8);c.rot[0]=(-88 if back else 88)*k;c.pos[2]=.75*k+.7*math.sin(3.14*k);c.pos[0]=x0+d*k
def mat_(x=0): tag('f',lambda:box((x,-.2,.12),(9,5.4,.34),T('mtt','5ac0b0',True),ol=1))
def b(): roof();mat_(-1);C('hero','ouch','bored',-1.2,0,70,sh=False,m=lambda c,t,u:fall(c,t,u,.2,-1.6));C('brock','stand','doubt',4.8,1,-50,sw=[(.6,'stand','shock')])
S('F08','n47.1',full(.6,0,4.2,17),b,(1.0,1.1,.45,.55),[('shakeat',.72,8)],st=1,blur=1.5)
def b(): roof();C('brock','guard','focus',.5,0,-34,m=lambda c,t,u:c.h.__setitem__(0,lerp(-10,18,eout((u-.25)/.3))));C('hero','givef','calm2',-2.1,-.1,72)
S('F09','n48.1',((-.5,-9.5,5.6),(-.5,0,5.4),42,2),b,(1.0,1.08,.6,.45),[('chalk','chin2')],blur=2)
def bfail(ex='effort',back=False,x=0): roof();mat_(0);C('brock','ouch',ex,x,0,80,sh=False,m=lambda c,t,u:fall(c,t,u,x-1.0 if back else x-3.2,1.6 if back else 1.0,.0,.6,back))
def b(): bfail('effort',True)
S('F10','n48.2',full(0,3,3.8,14),b,(1.0,1.08,.5,.6),[('shakeat',.6,16),('tries','TRY 3')],st=1,blur=1.5)
def b(): bfail('shock',False)
S('F11','n48.3',full(0,-4,3.6,13),b,(1.0,1.08,.5,.6),[('shakeat',.6,22),('tries','TRY 41'),('whip',1)],st=1,blur=1.5)
def b(): bfail('scared',True,.6)
S('F12','n48.3@.85',full(.4,5,3.8,15),b,(1.0,1.08,.5,.6),[('shakeat',.6,18),('tries','TRY 112'),('whip',-1)],st=1,blur=1.5)
def rollm(c,t,u):
    k=io(u/.62);tumble(c,360*k,lerp(-3.6,1.4,k),2.4+1.7*math.sin(3.14*k)-1.0*io((u-.12)/.5))
def droof(): roof(DAWN,'ffc08a',.12,('b06a7a','c97f7a','a8607e'))
def b(): droof();mat_(0);C('brock','ouch','focus',0,0,84,sh=False,sw=[(.12,'crouch','focus'),(.80,'crouch','shock')],m=rollm)
S('F13','n49.1',full(0,0,3.8,15),b,(1.0,1.1,.6,.55),[('chalk','roll2'),('tries','TRY 197')],st=1,blur=1.5)
def b(): droof();C('brock','stand','laugh',0,0,-10,sw=[(.5,'cheer','laugh')],m=lambda c,t,u:(c.pos.__setitem__(2,.10*abs(math.sin(t*10))),c.h.__setitem__(0,-6+5*math.sin(t*20))))
S('F14','n49.2',clo(0,3,5.8),b,(1.0,1.12,.5,.5),blur=2)
def b(): droof();C('hero','stand','calm2',-1.0,-1,22,sw=[(.4,'stand','warm')]);C('brock','stand','laugh',2.6,2.4,-30,m=lambda c,t,u:c.h.__setitem__(0,-6+4*math.sin(t*18)))
S('F15','n50.1',((-.2,-11,5.9),(.2,0,5.5),40,0),b,(1.0,1.12,.4,.42),[('lightsout',)],blur=2)
# ================= 8 Krag is here
def dusty(lit=.0): street(g=DUSTG,sky='e8b98a',lit=lit,cols=('c98f6a','b9706a','8f8ab0','c9a87a','8f9c96'),wd='8a8fb0')
def kstep(n): return [(k/n,'kwalk2' if k%2 else 'kwalk','mean') for k in range(1,n)]
def b(): dusty();C('krag','kwalk','mean',0,4,0,sw=kstep(4),m=lambda c,t,u:(c.pos.__setitem__(1,lerp(8,-3,u)),c.pos.__setitem__(2,.22*abs(math.sin(u*6.28)))))
S('G01','n51.1',((1.6,-20,1.5),(0,0,6.4),30,4),b,(1.0,1.14,.5,.45),[('daycard','DAY 2'),('stomp',4),('dust',.5,1.0,0,.45)],blur=1.5)
def b(): dusty();E=tank();E.rotation_euler=(0,0,rad(180-140));barrel_=barrel();barrel_.parent=E;barrel_.matrix_parent_inverse.identity();E.rotation_euler=(0,0,rad(38));mv(E,lambda o,t,u:setattr(o,'location',V((lerp(3.4,1.2,u),lerp(5,1,u),.04*math.sin(t*37)))))
S('G02','n52.1',((-1.5,-18,3.0),(.6,0,3.4),34,-4),b,(1.0,1.12,.5,.5),[('shake',4),('dust',.6,.95,0,.4)],st=1,blur=1.5)
def b():
    dusty();E=tank();E.location=(-1.2,0,0);g=[barrel(k) for k in(0,.35,.7,1.0)]
    for q in g: q.location=(-1.2,0,0)
    def go(t,u):
        w=0 if u<.42 else 1 if u<.47 else 2 if u<.52 else 3
        for i,q in enumerate(g): q.hide_render=i!=w
    ACT.append(go);mv(E,lambda o,t,u:(setattr(o,'rotation_euler',(0,rad(lerp(0,-6,eout((u-.42)/.15))),0))))
    C('krag','klean','bored',6.6,.6,-14,m=lambda c,t,u:c.rot.__setitem__(1,lerp(2,-9,eout((u-.40)/.15))))
S('G03','n52.2',((1.2,-21,4.4),(1.6,0,5.6),32,2),b,(1.0,1.1,.5,.45),[('shakeat',.42,16)],blur=1.5)
def b(): dusty();pedestal();statue(s=1.0);C('krag','kstand','doubt',6.0,-1.0,-62,hr=(-2,0,0))
S('G04','n53.1',((2,-21,5.4),(2.4,0,7.0),32,-2),b,(1.0,1.12,.55,.35),blur=1.5)
def b():
    dusty();c=statue(s=1.0,z=.0,rz=0,m=lambda c,t,u:None)
    def go(t,u): k=eout((u-.32)/.22);c.H.scale=(c.hs0[0]*(1+.55*k),c.hs0[1]*(1+.3*k),c.hs0[2]*(1-.72*k));c.H.location.z=c.hz0-.45*k
    c.hs0=tuple(c.hs[0].scale);c.hz0=c.hs[0].location.z;ACT.append(go)
    h=tag('f',lambda:(tb([(4.6,.2,11.2),(1.6,-.1,8.6)],[1.0,.86],T('ks','b9714d',True),16,1.1),tb([(1.75,-.1,8.75),(1.35,-.1,8.35)],[1.02,1.02],T('kc','2a1a35',True),16,1),ellip((.55,-.1,7.75),(1.25,1.15,.62),T('ks','b9714d',True),1.1),[ellip((-.35+i*.42,-1.05,7.45),(.27,.34,.55),T('ks','b9714d',True),1) for i in range(4)]))
    HO=[o for o in bpy.data.objects if o.name.startswith(('tb','el')) and o.get('lay')=='f']
    mv(HO[0],lambda o,t,u:[setattr(q,'location',V((0,0,lerp(.9,0,eout(u/.25))-.95*eout((u-.32)/.22)))) for q in HO])
S('G05','n53.1@.5',((-.5,-11.5,6.0),(.3,0,6.7),40,3),b,(1.0,1.1,.5,.4),[('shakeat',.32,18)],st=1,blur=3)
def b(): dusty();C('krag','kstand','doubt',2.6,0,-26,hr=(20,0,20));C('boy','run','neutral',-3.6,-1.8,80,sw=[(.18,'run2','neutral'),(.36,'run','neutral'),(.54,'kick','neutral'),(.72,'stand','neutral'),(.82,'kick','neutral')],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(-7.5,-.35,u/.54)),c.pos.__setitem__(2,.18*abs(math.sin(t*12)) if u<.54 else 0)))
S('G06','n54.1',((-.6,-22,3.4),(0,0,5.4),33,0),b,(1.0,1.12,.45,.6),[('pat',.46,.83,.56)],blur=1.5)
def b(): dusty();C('krag','klift','mean',0,0,0,hr=(24,0,0),sw=[(.0,'kstand','mean'),(.3,'klift','mean')])
S('G07','n55.1',((-.6,-13,1.0),(0,0,8.2),25,-5),b,(1.0,1.12,.45,.4),[('darken',.35)],blur=2)
def handclose(set_,seqp=((0,'look'),(.35,'pocketr'),(.65,'lookf')),ex='focus',cam=None): pass
def b():
    dusty();C('hero','look','focus',0,0,-30,sw=[(.40,dict(P['look'],h=('relax','relax')),'focus'),(.74,'lookf','focus')],m=trem(.02))
S('G08','n56.1',((-.75,-6.4,5.0),(-.72,0,4.55),46,5),b,(1.0,1.18,.5,.5),[('pulse',),('trem',),('lines',.62)],blur=4)
def b(): G.update(DUSTG);bg(lin('e8b98a'));tag('b',lambda:[bld(x,8,9.6,26,6,c,lit=0,seed=i,wd='9fd0ee',dx=2.9,dz=3.6) for i,(x,c) in enumerate(((-10.2,'c98f6a'),(0,'b9706a'),(10.2,'8f8ab0')))])
S('G09','n57.1',((0,-15,8.4),(0,8,9.4),30,-4),b,(1.0,1.1,.5,.5),[('glass',),('shake',10)],st=1,blur=0,dark=1)
def b(): dusty();C('krag','klift','mean',0,0,-20,sw=[(.3,'klift','shock')])
S('G10','n58.1',((-.5,-12,9.6),(0,0,9.8),50,4),b,(1.0,1.14,.5,.42),blur=4)
def b():
    dusty();C('krag','kstand','mean',0,3.5,160,m=lambda c,t,u:c.rot.__setitem__(2,lerp(170,12,io(u/.8))))
    for i,(x,e) in enumerate(((-6.6,'scared'),(-4.2,'shock'),(4.4,'scared'),(6.8,'shock'))): C('stu','stand',e,x,-5.4,180+(-10 if x<0 else 10),seed=i)
    C('hero','pocket','calm2',-1.9,-6.2,-6,hr=(8,0,0))
S('G11','n58.2',((-.4,-20,5.8),(0,0,6.6),33,0),b,(1.0,1.1,.4,.45),blur=1.5)
def b(): dusty();C('hero','lookf','worry',0,0,-22,sw=[(.30,'look','worry'),(.62,'pocket','calm2')])
S('G12','n59.1',((0,-11,5.0),(0,0,4.8),42,2),b,(1.0,1.1,.5,.5),blur=3)
def b(): dusty();C('boy','run','neutral',0,0,-80,sw=[(k/6,'run2' if k%2 else 'run','neutral') for k in range(1,6)],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(3.4,-6.5,u)),c.pos.__setitem__(2,.22*abs(math.sin(t*12)))));C('krag','kstand','doubt',7.2,3,20)
S('G13','n59.2',((-.6,-16,3.6),(0,0,3.9),36,-3),b,(1.0,1.08,.35,.6),blur=1.5)
def b(): dusty();C('hero','look','worry',0,0,-16,hr=(18,0,-8))
S('G14','n60.1',((-.2,-9.6,5.6),(-.1,0,5.2),42,0),b,(1.0,1.12,.5,.5),blur=3)
def b(): dusty();C('hero','stand','worry',0,-2,180);rubble(14,-14,14,1,7,5,'b9aebf','f',.7)
S('G15','n60.2',((0,-24,7.0),(0,4,7.2),28,0),b,(1.14,1.0,.5,.6),[('allcrack',)],blur=0)
# ================= 9 mother
def b():
    G.update(dict(NIGHT,KEY=(.90,.80,.86)));bg(lin('5a4a86'));tag('b',lambda:(box((0,0,-6),(300,200,.4),T('wt','3f5a9c'),ol=0),cityfar(60,-12,n=30)))
    for a in(-1,1):
        box((a*13,4,3),(1.6,1.6,20),T('tw','d8653f',True),ol=1.2)['lay']='f';box((a*13,-1,3),(1.6,1.6,20),T('tw','d8653f',True),ol=1.2)['lay']='f';box((a*13,1.5,11),(1.2,5,1),T('tw','d8653f',True),ol=1)['lay']='f'
        tag('f',lambda:box((a*25,1.5,1.2),(22,5.6,1.2),T('dk','8a86a8',True),ol=1))
    r=random.Random(2);L=[]
    for i in range(12):
        o=tag('f',lambda:box((-11+i*2+.0,1.5,1.2),(1.97,5.6,1.2),T('dk','8a86a8',True),ol=1));L.append((o,V((-11+i*2,1.5,1.2)),.25+.07*abs(i-6),V((r.uniform(-1,1),0,0)),r.uniform(-2.5,2.5)))
    def go(t,u):
        for o,c,s,v,w in L: k=max(0,t-s);o.location=c+v*k+V((0,0,-12*k*k));o.rotation_euler=(w*k*.6,w*k,0)
    ACT.append(go);cb=T('cbl','f0a070');yy=-1.9
    def side():
        for a in(-1,1):
            P_=[(a*(13+23*k/12),yy,2.4+10.6*(1-k/12)**2) for k in range(13)];tb(P_,[.17]*13,cb,8,.6)
            for p in P_[1:-1]: tb([p,(p[0],yy,1.8)],[.06,.06],cb,6,.3)
            box((a*25,yy+.5,2.4),(22,.12,.14),T('rl','c8c4dc'),ol=.4)
    tag('f',side);M=[tag('f',lambda:tb([(-13+26*k/20,yy,4.2+8.8*(k/10-1)**2) for k in range(21)],[.17]*21,cb,8,.6))]+[tag('f',lambda:tb([(-13+26*k/20,yy,4.2+8.8*(k/10-1)**2),(-13+26*k/20,yy,1.8)],[.06,.06],cb,6,.3)) for k in range(1,20)]
    B_=[tag('f',lambda:tb([(a*13,yy,13),(a*12.2,yy,9.5),(a*11.9,yy,5.5),(a*12.3,yy,1.0),(a*11.8,yy,-2.5)],[.17]*5,cb,8,.6)) for a in(-1,1)]
    ACT.append(lambda t,u:([setattr(o,'hide_render',t>.34) for o in M],[(setattr(o,'hide_render',t<=.34),setattr(o,'location',V((.5*math.sin(t*5+i)*math.exp(-t*.6),0,0)))) for i,o in enumerate(B_)]));C('krag','kstand','mean',-19,1.5,70,z=1.8,s=1.0,sh=False)
S('H01','n61.1',((-2,-38,8),(0,0,4.6),33,-3),b,(1.0,1.1,.5,.5),[('shakeat',.1,26),('splash',.5,.92,.35)],st=1,blur=1)
def b():
    G.update(NIGHT);bg(lin('2a2a5e'));tag('b',lambda:(box((0,0,-6),(300,200,.4),T('wt','3f5a9c'),ol=0),cityfar(50,-12,n=30)))
    tag('f',lambda:box((-14,1,-.6),(24,12,1.2),T('dk','8a86a8',True),ol=1));
    for i,(x,c) in enumerate(((-5.2,'d8653f'),(-12,'5ac0b0'),(-18.8,'e0b04a'))): grp(lambda:(box((x,2,1.3),(5.2,2.6,1.2),T('ca',c,True),ol=1),box((x-.2,2,2.3),(3,2.3,1.0),flat('cw',lin('9fd4f4')),ol=.9),[tb([(x+a,.6,.7),(x+a,.75,.7)],[.6,.6],T('wh','2a2636'),16,.9) for a in(-1.6,1.6)]))
    for i,x in enumerate((-4.6,-7.6,-10.4)): C('stu','stand',('scared','shock','worry')[i],x,-1.6,55,s=.9,seed=i+1)
S('H02','n61.2',((-3.5,-20,6.2),(-4,0,3.0),32,2),b,(1.0,1.1,.7,.5),[('signno','CITY LIMIT')],blur=1.5)
def b(): kitchen(True);table(0,-.4,6.4,2.4,3.1,'a86a48');C('hero','sit','worry',-2.4,1.2,48,z=-.75,sh=False);C('momc','sit','worry',2.4,1.2,-48,z=-.75,sh=False)
S('H03','n62.1',((0,-14,6.2),(0,1,4.6),36,0),b,(1.0,1.14,.5,.45),[('lamp',)],blur=1.5)
OPENT=dict(P['sit'],B=[(1.15,-.9,3.9),(.75,-2.1,4.15)],h=('relax','open'))
def b(): kitchen(True);table(0,-1.4,7,3.4,3.15,'a86a48');C('hero',OPENT,'worry',-1.7,1.0,44,z=-.75,sh=False);C('momc','sit','worry',1.9,1.0,-46,z=-.75,sh=False,hr=(22,0,0))
S('H04','n63.1',((-.2,-7.6,6.0),(.25,0,4.0),40,-3),b,(1.0,1.16,.52,.55),[('lamp',)],blur=3)
def b(): kitchen(True);C('momc','stand','talk',0,0,-18,m=talk,hr=(4,0,0))
S('H05','c03.1',clo(0,0),b,(1.0,1.12,.5,.45),[('lamp',)])
def b(): kitchen(True);C('hero','stand','tear',0,0,20,hr=(12,0,0))
S('H06','n64.1',clo(0,2),b,(1.0,1.1,.5,.45),[('lamp',)])
def b(): kitchen(True);C('hero','look','worry',0,0,-26,m=trem(.022))
S('H07','n64.2',((-.7,-6.6,4.8),(-.68,0,4.5),46,-4),b,(1.0,1.16,.5,.5),[('lamp',),('trem',)],blur=4)
D('H08','n65.1','plan')
# ================= 10 locker room
def b(): lockerroom();C('brock','sitwrap','worry',-5.5,1.7,24,z=-1.2,sh=False,hr=(16,0,0),m=lambda c,t,u:c.h.__setitem__(2,c.h[2]+3*math.sin(t*5)));C('hero','stand','calm2',3.2,1.4,-40)
S('I01','n66.1',((-.8,-17,5.4),(-.8,2,4.6),35,0),b,(1.0,1.1,.4,.5),[('daycard','DAY 3')],blur=1.2)
def exitdoor(open_=1,ang=None):
    lockerroom(last=1);G.update(dict(NIGHT,KEY=(.86,.88,1.0),SH=(.38,.36,.62)))
    tag('b',lambda:(box((5.6,6.7,5.2),(6.4,.5,10.6),T('df','3a3866'),ol=1),mesh('flat',[(2.9,6.35,0),(8.3,6.35,0),(8.3,6.35,9.8),(2.9,6.35,9.8)],[(0,1,2,3)],flat('dl',lin('fff0b8')),0),box((5.6,6.3,11.4),(3.4,.3,1.2),flat('ex',lin('3fd07a')),ol=.8)))
    E=grp(lambda:(box((2.7,0,4.9),(5.4,.3,9.8),T('do','c2485a',True),ol=1),ellip((4.9,-.3,4.7),(.2,.2,.2),T('kn','f2b632'),.8)));E.location=(2.9,6.1,0);return E
def b(): E=exitdoor();E.rotation_euler=(0,0,rad(-100));G.update(NIGHT);tag('f',lambda:mesh('flat',[(3.1,5.8,.03),(8.1,5.8,.03),(5,-9,.03),(-4,-9,.03)],[(0,1,2,3)],flat('lb',(1,.92,.62),.35),0))
S('I02','n66.3',((2.0,-13,4.6),(4.6,6,5.0),36,3),b,(1.0,1.12,.6,.45),[('glow',.58,.47)],blur=1)
def b(): lockerroom();C('brock','stand','worry',0,0,18,hr=(0,0,0),m=lambda c,t,u:c.h.__setitem__(2,lerp(-24,22,eout(u/.4))))
S('I03','n67.1',clo(0,-2),b,(1.0,1.1,.5,.45),[('warmside',)])
def b():
    lockerroom();tag('f',lambda:mesh('flat',[(.6,3,.03),(9,3,.03),(9,-8,.03),(-.4,-8,.03)],[(0,1,2,3)],flat('lb',(1,.92,.62),.55),0));C('brock','walk','worry',-1.1,0,80,m=lambda c,t,u:c.pos.__setitem__(0,lerp(-1.8,-1.0,eout(u/.5))))
S('I04','n67.2',((-.3,-7.2,2.0),(-.1,0,1.1),38,3),b,(1.0,1.12,.55,.6),blur=2)
def sign(x,y,z,s,rot=0):
    t=bpy.data.curves.new('tx','FONT');t.body=s;t.size=min(1.0,5.6/len(s));t.align_x='CENTER';t.align_y='CENTER'
    def f(): box((x,y,z),(4.4,.12,1.9),T('sg','fff6e4'),(0,rot,0),1);box((x,y+.15,z-2),(.16,.16,2.6),T('sk','8a5a3a'),ol=.6)
    tag('f',f);o=bpy.data.objects.new('tx',t);bpy.context.scene.collection.objects.link(o);t.materials.append(flat('txm',lin('d8262f')));o.location=(x,y-.1,z);o.rotation_euler=(rad(90),rad(rot),0);t.offset=.02;m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);q=mesh('flat',[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)],flat('txm',lin('d8262f')),0);q.data=m;q.location=(x,y-.1,z);q.rotation_euler=(rad(90),rad(rot),0);q['lay']='f'
def b():
    arena_()
    for i,x in enumerate((-6,-3,0,3,6)): C('stu','cheer',('happy','laugh')[i%2],x,.8*(i%2),0,s=.66,seed=i,m=lambda c,t,u:c.pos.__setitem__(2,.35*abs(math.sin(t*8+c.seed))))
    sign(-4.4,1.6,6.6,'BROCK!',-5);sign(4.2,1.6,6.9,'GO BROCK',4)
S('I05','n68.1',((0,-16,4.4),(0,0,4.3),36,-2),b,(1.0,1.1,.5,.5),[('confetti',)],blur=2)
def b(): arena_();C('boy','cheer','neutral',0,0,-6,m=lambda c,t,u:c.pos.__setitem__(2,.3*abs(math.sin(t*9))),cols=dict(BOY,mask=0),sw=[(.01,'cheer','laugh')])
S('I06','n68.2',((0,-8.6,4.0),(0,0,3.9),42,3),b,(1.0,1.12,.5,.45),[('bubble','BROCK!',.22,.22,.08,-6),('bubble','BROCK!',.80,.20,.35,6)],blur=3)
def b(): E=exitdoor();mv(E,lambda o,t,u:setattr(o,'rotation_euler',(0,0,rad(lerp(-100,0,io(u/.62))))));C('brock','door','focus',1.6,3.2,140)
S('I07','n69.1',((1.0,-11,5.0),(4.2,6,5.0),36,0),b,(1.0,1.08,.55,.45),[('glowout',.58,.47,.62),('shakeat',.62,10)],st=1,blur=.8)
def b(): lockerroom();C('hero','towel','calm2',0,0,-14,sw=[(.4,'towel','shock')])
S('I08','n70.1',clo(0,2),b,(1.0,1.1,.5,.45))
def tunnel():
    G.update(dict(NIGHT,L=(.1,.5,.7),KEY=(1,.93,.75),SH=(.24,.22,.44)));bg(lin('fff2c4'))
    tag('b',lambda:[box((a*8,4,6),(6,40,14),T('tn','2e2c5a'),ol=0) for a in(-1,1)]+[box((0,4,13),(24,40,3),T('tn2','25234c'),ol=0),box((0,4,-.2),(24,40,.4),T('tf','4a4678',True),ol=0)])
def b(): tunnel();C('brock','walk','focus',0,2,180,sw=[(k/4,'walk2' if k%2 else 'walk','focus') for k in(1,2,3)],m=lambda c,t,u:(c.pos.__setitem__(1,lerp(-3,6,u)),c.pos.__setitem__(2,.1*abs(math.sin(u*6.28)))))
S('I09','n70.2',((0,-15,2.4),(0,4,5.2),32,0),b,(1.0,1.1,.5,.45),[('godray',.5,.4)],blur=0)
def towel_(cols='f7f3ec'): return grp(lambda:(box((0,0,0),(2.1,.5,.26),T('tw','f7f3ec',True),ol=.9),box((0,-.28,-.65),(1.9,.14,1.3),T('tw','f7f3ec',True),ol=.9),box((0,-.36,-1.0),(1.9,.05,.16),flat('ts',lin('2450e6')),ol=0)))
def b():
    tunnel();G.update(NIGHT);C('hero','towel','bored',0,0,-6,sw=[(k/4,dict(P['towel'],L=P['walk2' if k%2 else 'walk']['L']),'bored') for k in(1,2,3)],m=lambda c,t,u:c.pos.__setitem__(2,.1*abs(math.sin(u*6.28))));w=towel_();w.location=(0,-1.75,4.1)
S('I10','n71.1',((0,-13,4.4),(0,0,4.7),38,-2),b,(1.0,1.12,.5,.45),[('godray',.5,.3)],blur=1)
# ================= 11 the fight
D('J01','n72.1','reuse',shot='s02')
def b(): arena_();C('brock','guard','shock',0,0,-12,sw=[(.45,'guard','shutscared')],m=trem(.03))
S('J02','n72.2',clo(0,-4,5.8),b,(1.0,1.18,.5,.45),[('shadowgrow',),('lines',.6)])
D('J03','n73.1','reuse',shot='s03',off=2)
D('J03b','n73.1+0.95','reuse',shot='s04')
D('J04','n74.1','reuse',shot='s08')
def b(): arena_();C('brock',P['shake'],'shock',0,0,0,sw=[(.45,dict(P['beg'],A=[(-1.25,-.55,3.8),(-.85,-1.25,3.9)],B=[(1.25,-.55,3.8),(.85,-1.25,3.9)]),'happy')],m=lambda c,t,u:c.h.__setitem__(0,lerp(24,-2,io(u*1.4))))
S('J05','n74.2',mid(0,2,5.2),b,(1.0,1.1,.5,.45))
def duel(kx=5.4,kp='kstand',ke='doubt',ksw=None,km=None,**k): arena_();return C('krag',kp,ke,kx,.4,-80,sw=ksw,m=km)
def b():
    duel(4.6);C('hero','towel','bored',-4.6,1.3,80);C('brock','wind','shutscared',-1.9,0,84,sw=[(.42,'noodle','shutscared')],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(-2.6,-.1,eout((u-.42)/.12)) if u>.42 else -2.6-.02*math.sin(t*50)),c.rot.__setitem__(1,3*math.sin(t*20) if u>.5 else 0)))
S('J06','n75.1',((.4,-19,4.8),(.6,0,5.6),34,0),b,(1.0,1.1,.45,.5),[('pat',.545,.60,.52)],blur=2)
def b(): arena_();C('brock','noodle','shutscared',1.5,.8,80);C('hero','stand','blow',-1.5,-.2,64,hr=(-4,0,0))
S('J07','n76.1',((.1,-9.8,6.0),(.1,0,5.7),42,-2),b,(1.0,1.12,.45,.45),[('wind',.46,.52)],blur=4)
def b():
    G.update(ARG);bg(lin('4a4486'));tag('b',lambda:(box((0,0,-.3),(200,40,.6),T('fl','6a6296',True),ol=0),box((0,12,10),(200,.5,26),T('bw','5a5290'),ol=0),[box((x,11.6,10),(.5,.3,26),T('bw2','4a4480'),ol=0) for x in range(-60,61,8)]))
    for i,x in enumerate((-9,0,9)):
        t0=.16+.41*i;r=random.Random(i)
        for j in range(3):
            for k in range(7):
                c0=V((x,-3.4+j*3.4,1+k*2));o=tag('f',lambda:box(c0,(1.1,3.35,1.96),T('br','d98a5f' if (j+k)%2 else 'c9764f',True),ol=.9));hit=abs(k-2.6)<2.6
                if hit: v=V((r.uniform(8,20),r.uniform(-6,4),r.uniform(-1,9)));w=r.uniform(-9,9);mv(o,lambda o,t,u,c0=c0,v=v,w=w,t0=t0:(setattr(o,'location',c0+v*max(0,t-t0)+V((0,0,-12*max(0,t-t0)**2))),setattr(o,'rotation_euler',(w*max(0,t-t0),w*max(0,t-t0),0))))
    C('krag','ouch','shock',-14,0,-90,rx=-60,s=1.2,sh=False,m=lambda c,t,u:(c.pos.__setitem__(0,-17+22*t),c.pos.__setitem__(2,2.6+.6*math.sin(t*4))))
S('J08','n77.1',((0,-32,6.5),(0,0,6.4),33,-2),b,(1.0,1.08,.5,.5),[('lines',.66),('shake',20),('dust',.7,.9,.3,.8)],st=1,blur=2)
def b(): arena_();C('brock','cheer','shock',0,0,0,sw=[(.3,'cheer','laugh')],m=lambda c,t,u:c.pos.__setitem__(2,.3*abs(math.sin(t*8))));C('hero','towel','calm2',-3.6,2,30)
S('J09','n78.1',((0,-15,3.4),(0,0,4.9),36,2),b,(1.0,1.1,.5,.45),[('confetti',),('bubble','BROCK! BROCK!',.76,.16,.1,4),('flashes',)],blur=2)
def b(): arena_();C('hero','towel','calm2',0,0,-14,sw=[(.35,'towel','smug')])
S('J10','n78.2',clo(0,-2),b,(1.0,1.12,.5,.45),[('confetti',)])
def hole():
    G.update(DARKG);bg((.02,.015,.05));r=random.Random(1)
    def f():
        box((0,0,-.3),(80,40,.6),T('fl','5a5488',True),ol=0)
        for i in range(-9,10):
            for k in range(11):
                if ((i*2.2)/6.4)**2+((k*1.9-5)/7.4)**2>1+r.uniform(-.12,.12): box((i*2.2+(k%2)*1.1,8,k*1.9),(2.16,1.2,1.86),T('br','8a5a78' if (i+k)%3 else '7a4e6c',True),ol=.7)
    tag('b',f);rubble(16,-8,8,3,7,3,'8a5a78','b',1.3)
def b(): hole()
S('J11','n79.1',((0,-16,4.0),(0,8,5.6),36,0),b,(1.0,1.14,.5,.45),[('dust',.5,.75,0,1.1),('eyes',.5,.36,.45)],blur=.8)
def b(): hole();C('krag','kwalk','mean',0,8,0,sw=kstep(4),m=lambda c,t,u:(c.pos.__setitem__(1,lerp(12,-.5,u)),c.pos.__setitem__(2,.22*abs(math.sin(u*6.28)))))
S('J12','n80.1',((1.0,-20,2.2),(0,2,5.6),33,3),b,(1.0,1.1,.5,.45),[('dust',.5,.95,0,.8),('stomp',4)],blur=.8)
def b(): hole();G.update(ARG);C('krag','kbrush','smug',0,0,-6,m=lambda c,t,u:c.h.__setitem__(2,c.h[2]+6*math.sin(t*3)))
S('J13','n80.2',((0,-13,8.0),(0,0,8.6),42,-3),b,(1.0,1.12,.5,.45),blur=2)
# ================= 12 exposed
def b(): duel(3.7,'kpoint','bored',km=lambda c,t,u:c.pos.__setitem__(0,lerp(5.2,4.05,eout(u/.35))));C('brock','stand','scared',-2.95,-.5,82,m=lambda c,t,u:c.rot.__setitem__(0,-7*eout((u-.3)/.2)))
S('K01','n81.1',((-.3,-14,5.6),(.0,0,6.1),38,2),b,(1.0,1.12,.45,.5),blur=3)
def b(): duel(5.6,'kpoint','bored');C('brock','ouch','shock',-1.8,0,80,m=lambda c,t,u:fall(c,t,u,-1.2,-.9,0,.55),sh=False)
S('K02','n81.2',((.4,-18,4.6),(.6,0,5.2),35,-2),b,(1.0,1.08,.4,.6),[('shakeat',.55,14)],st=1,blur=2)
def b():
    arena_()
    for i,(x,e) in enumerate(((-5.6,'shock'),(-2.8,'doubt'),(0,'shock'),(2.8,'doubt'),(5.6,'worry'))): C('stu','stand',e,x,.6*(i%2),0,seed=i)
S('K03','n82.1',((0,-14.5,5.6),(0,0,5.2),36,0),b,(1.0,1.1,.5,.45),[('hush',)],blur=3,dark=.6)
def b():
    arena_();C('brock','crouch','worry',0,0,-20,z=-1.1,hr=(16,0,0),sw=[(.55,'crouch','tear')]);cn=grp(lambda:(tb([(0,0,-.35),(0,0,.35)],[.26,.26],T('cn','d8262f',True),14,.8)));mv(cn,lambda o,t,u:(setattr(o,'location',V((lerp(6,.9,u/.5) if u<.5 else lerp(.9,2.6,(u-.5)*2),-.8,lerp(8.4,5.9,u/.5) if u<.5 else 5.9-7*(u-.5)))),setattr(o,'rotation_euler',(0,t*12,t*5))))
S('K04','n82.2',((0,-12,4.6),(0,0,4.1),38,3),b,(1.0,1.1,.5,.5),[('bubble','LIAR!',.24,.20,.08,-7),('bubble','LIAR!',.80,.30,.5,6)],blur=3)
def b():
    arena_();C('dad','stand','worry',0,0,0,hr=(4,0,0))
    for i,x in enumerate((-5.4,-2.8,2.8,5.4)): C('stu','stand',('mean','doubt')[i%2],x,1.2,0,seed=i)
S('K05','n83.1',((0,-13,6.2),(0,0,5.9),40,0),b,(1.0,1.16,.5,.42),[('spot',.5,.45)],blur=3)
def b(): arena_();C('dad','walk','worry',1.5,3,170,sw=[(k/5,'walk2' if k%2 else 'walk','worry') for k in(1,2,3,4)],m=lambda c,t,u:(c.pos.__setitem__(1,lerp(1,11,u)),c.pos.__setitem__(0,lerp(1.2,4.4,u))));C('brock','crouch','tear',-3.6,-2.4,150,z=-1.1)
S('K06','n83.2',((-.6,-14.5,5.0),(0,2,4.6),36,0),b,(1.0,1.1,.6,.42),blur=1.5)
def b(): arena_();C('brock','lie','worry',-.6,0,92,.75,rx=-90,sh=False,hr=(-20,0,0));C('krag','kwalk','bored',2.6,1.6,-84,sw=[(.45,'kwalk2','bored')],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(6.2,-2.8,u)),c.pos.__setitem__(2,.5*math.sin(3.14*u))))
S('K07','n84.1',((-.4,-16,2.8),(0,0,3.8),35,3),b,(1.0,1.1,.45,.6),[('stomp',2)],blur=2)
def b():
    arena_();C('krag','kstand','mean',2.7,.3,-80,hr=(20,0,0));C('hero','towel','calm2',-2.5,-.2,80,hr=(-16,0,0),sw=[(.55,'stand','calm2')]);w=towel_();mv(w,lambda o,t,u:(setattr(o,'location',V((-.85,-.4,4.1 if u<.55 else max(.35,4.1-9*((u-.55)*2.4)**2)))),setattr(o,'rotation_euler',(0,0,rad(80)))))
S('K08','n84.2',((.2,-20,3.6),(.2,0,5.6),36,0),b,(1.0,1.16,.5,.45),[('hush',)],blur=2,dark=.7)
def b(): arena_();C('krag','kstand','talka',0,0,-16,hr=(12,0,0),m=talk)
S('K09','c04.1',gclo(0,-3),b,(1.0,1.18,.5,.45),dark=.7)
def b():
    arena_();C('krag','kwind','angry',5.0,-2.2,-84,rx=11,sw=[(.38,'kpunch','angry')]);C('hero','stand','bored',-3.1,-1.3,84,m=lambda c,t,u:c.rot.__setitem__(0,-3*math.exp(-6*max(0,u-.4))*(u>.4)))
S('K10','n85.1',((.2,-19,4.4),(.4,0,5.6),34,-3),b,(1.0,1.1,.4,.5),[('burstat',.42,.335,.47),('ringsat',.42,.335,.47),('shakeat',.42,34),('lines',.66)],st=1,blur=2)
def b(): arena_();C('krag','kpunch','shock',3.75,-1.0,-84,z=-1.3);C('hero','stand','bored',-3.2,-.9,60)
S('K11','n85.2',((-1.6,-10.5,5.8),(-1.5,0,5.7),42,3),b,(1.0,1.14,.4,.45),[('lines',.7),('rings',.45,.5)],blur=4)
def b(): arena_();C('hero','stand','bored',0,0,-10)
S('K12','n85.3',((.0,-8.5,3.6),(.0,0,3.4),40,-3),b,(1.0,1.12,.5,.5),blur=4)
D('K13','n86.1','flash',shot='A11')
def b(): arena_();C('krag','kpunch','doubt',0,0,-24,sw=[(.45,'kstand','doubt')])
S('K14','n87.1',((-.3,-14,8.4),(0,0,8.6),42,2),b,(1.0,1.1,.5,.42),blur=4)
def b():
    arena_();C('krag','kwind','angry',1.6,0,-90,m=lambda c,t,u:c.rot.__setitem__(2,lerp(-90,-172,io(u/.5))),sw=[(.55,'kwind','roar2')]);C('hero','stand','shock',-4.6,-2.6,70)
S('K15','n87.2',((-.4,-21,4.4),(0,0,6.0),34,-4),b,(1.0,1.12,.55,.45),[('lines',.64),('shake',5)],blur=1.5)
def b():
    arena_();C('momc','beg','shock',0,0,0,sw=[(.55,'beg','scared')])
    for i,x in enumerate((-5.2,-2.7,2.7,5.2)): C('stu','beg','shock' if i%2 else 'scared',x,1.0,0,seed=i+1)
S('K16','n88.1',((0,-12.5,5.4),(0,0,5.4),40,0),b,(1.0,1.26,.5,.42),[('shadowgrow',),('lines',.6)],blur=3)
# ================= 13 Brock
def b():
    arena_(DARKG);C('krag','kpunch','roar2',6.6,.8,-86);C('brock','star','focus',-2,0,82,z=1.0,sh=False,sw=[(.0,'run','focus'),(.4,'star','focus')],m=lambda c,t,u:(c.pos.__setitem__(0,lerp(-9.5,-1.6,eout(u/.8,1.6))),c.pos.__setitem__(2,.4+2.2*math.sin(3.14*min(1,u*.9)))))
S('L01','n89.1',((0,-20,4.2),(0,0,6.0),34,4),b,(1.0,1.1,.45,.45),[('lines',.6),('rim',)],st=1,blur=2)
def b(): arena_();C('brock','star','focus',0,0,-8,m=trem(.02));C('momc','beg','shock',-3.2,4,0,sh=False)
S('L02','n90.1',((0,-14.5,3.6),(0,0,4.8),36,-3),b,(1.0,1.1,.5,.45),[('name','BROCK')],blur=2)
def b(): arena_(crowdon=False);C('brock','star','focus',0,0,0,hr=(6,0,0))
S('L03','n90.3',clo(0,2,5.8),b,(1.0,1.2,.5,.45),dark=.6)
def b():
    arena_();C('krag','kpunch','angry',4.5,-1.2,-88,z=-1.4);C('brock','guard','shutscared',-2.0,.0,84,hr=(18,0,0),m=lambda c,t,u:(c.rot.__setitem__(2,84+70*eout(t/.4)),c.pos.__setitem__(0,-2.0-1.4*eout(t/.5))))
S('L04','n91.1',((-.4,-14,5.0),(-.2,0,5.8),36,-5),b,(1.0,1.12,.42,.47),[('bwhit',0),('rings',.42,.47),('burst',.42,.47),('shakeat',0,40)],st=1,blur=3)
def b(): arena_();C('brock','guard','shutscared',4,0,84,sh=False,m=lambda c,t,u:tumble(c,-300*u,lerp(7.5,-7.0,u),3.4+3.2*math.sin(3.14*min(1,u*1.05))))
S('L05','n91.2',((0,-22,4.8),(0,0,5.2),34,3),b,(1.0,1.06,.5,.5),[('lines',.66),('shake',8)],st=1,blur=2)
def b(): G.update(ARG);bg(lin('20305e'));C('brock','guard','shutscared',0,0,-46,hr=(20,0,0))
S('L06','n92.1',((-.2,-10,5.6),(-.2,0,5.3),42,0),b,(1.0,1.1,.5,.45),[('blue',),('chalk','chin3')])
def l7(c,t,u):
    k=eout(u/.62,1.6)
    if u<.62: tumble(c,-450*k,lerp(6,.6,k),2.0+1.2*abs(math.sin(9.4*k))*(1-k))
    else: c.rot[0]=-90;c.rot[2]=90;c.pos[0]=.6+2.4-.6*eout((u-.62)/.3);c.pos[1]=0;c.pos[2]=.75
def b(): arena_();C('brock','guard','shutscared',0,0,84,sh=False,sw=[(.62,'lie','shutscared')],m=l7)
S('L07','n92.2',((0,-17,3.8),(0,0,3.4),35,-2),b,(1.0,1.1,.45,.6),[('dust',.45,.9,.1,.5)],st=1,blur=2)
def b(): arena_();C('brock','lie','shutscared',2.2,0,90,.75,rx=-90,sh=False,sw=[(.45,'lie','peek')],hr=(0,0,20))
S('L08','n93.1',((-2.6,-8.5,4.2),(-3.2,0,1.2),38,3),b,(1.0,1.14,.5,.5),blur=2)
def b(): arena_();C('brock','crouch','worry',2.6,.2,-66,z=-1.1,hr=(-10,0,0));C('hero','stand','worry',-2.6,-.4,66,hr=(12,0,0))
S('L09','n93.2',((0,-13.5,4.6),(0,0,4.5),36,0),b,(1.0,1.12,.5,.5),blur=2.5)
def b(): arena_();C('brock','crouch','talk',0,0,-14,z=-1.1,hr=(2,0,0),m=talk)
S('L10','c05.1',((0,-9.5,4.9),(0,0,4.75),48,2),b,(1.0,1.14,.5,.45))
def b(): arena_();C('hero','stand','tear',0,0,-20,m=lambda c,t,u:c.h.__setitem__(2,lerp(-10,24,io(u*1.3))))
S('L11','n94.1',clo(0,-2),b,(1.0,1.1,.5,.45))
def b(): arena_();C('momc','beg','worry',0,0,10,hr=(14,0,8),sw=[(.6,'beg','calm2')])
S('L12','n94.2',((0,-9.6,5.9),(0,0,5.6),46,0),b,(1.0,1.16,.5,.42))
def b(): arena_();C('momc','stand','talkc',0,0,4,m=talk,hr=(0,0,0))
S('L13','c06.1',((0,-8.2,6.0),(0,0,5.95),52,0),b,(1.0,1.14,.5,.45),[('hush',)],dark=.6)
# ================= 14 the fist
def b():
    arena_(DARKG);C('hero','look','focus',0,0,-30,sw=[(.30,dict(P['look'],h=('relax','relax')),'focus'),(.62,'lookf','focus')])
S('M01','n95.1',((-.75,-6.2,4.9),(-.72,0,4.5),46,-5),b,(1.0,1.24,.5,.5),[('pulse',),('trem',),('darken',.3)],blur=4)
def b(): arena_(DARKG);C('hero','fistdown','focus',-3,0,60);C('krag','kstand','mean',4.6,.6,-70)
S('M02','n96.1',((0,-24,5.4),(0,0,5.6),33,0),b,(1.0,1.08,.5,.5),[('blackout',),('rim',)],blur=1.5,dark=.8)
def b():
    G.update(DARKG);bg((.02,.015,.07));tag('b',lambda:(crowd(),));C('hero','fistdown','focus',0,0,0);r=[]
    for z,c in((2.0,'d8262f'),(3.7,'f4f0ea'),(5.4,'2450e6')):
        g=[tag('f',lambda:tb([(x,6+ (b_*4.5*math.exp(-(x/6)**2)),z+b_*1.2*math.exp(-(x/6)**2)) for x in np.linspace(-16,16,25)],[.17]*25,T('rp',c,True),10,.8)) for b_ in(0,.5,1)];r.append(g)
    tag('f',lambda:[box((x*2.7,0,-.25+.05*abs(x)**1.6),(2.65,16,.5),T('mt','e8dcc8',True),(0,-abs(x)*2.2*(1 if x>0 else -1),0),.7) for x in range(-6,7)])
    def go(t,u):
        w=0 if u<.25 else 1 if u<.45 else 2
        for g in r:
            for i,o in enumerate(g): o.hide_render=i!=w
    ACT.append(go);debris(24,(0,0,.6),8,'e8dcc8',5,.3,-3)
S('M03','n96.2',((0,-19,2.6),(0,0,4.6),32,-4),b,(1.0,1.14,.5,.5),[('shake',16),('rim',),('bolts',)],st=1,blur=1.5)
def b(): arena_(DARKG);C('krag','kstand','smug',0,0,14,sw=[(.45,'kstand','shock')])
S('M04','n96.3',gclo(0,4),b,(1.0,1.2,.5,.45),[('rim',)])
def b(): arena_(DARKG);C('hero','wind','angry',0,0,-30,s=1.0,sw=[(.24,'hit','angry')],m=lambda c,t,u:c.pos.__setitem__(1,0 if u<.24 else -1.6))
S('M05','n97.1',((-.5,-11.5,5.0),(-.2,0,5.3),34,-6),b,(1.0,1.2,.5,.48),[('lines',.5),('shake',12),('whiteout',.36)],st=1)
def b():
    arena_();K_=C('krag','kstand','shock',3.4,.0,-86,z=-3.7,sh=False);C('hero','hit','focus',-2.35,.0,86,rx=8,sh=False)
S('M06','n97.1+1.75',((.2,-11,5.6),(.35,0,5.55),42,2),b,(1.0,1.16,.55,.45),[('inch',.60,.48),('hush',)],blur=5,dark=.7)
D('M07','n99.1','clouds')
def b(): arena_();C('krag','kstand','shock',0,1.4,-10,sw=[(.38,'ksit','scared')],m=lambda c,t,u:c.pos.__setitem__(2,0 if u<.38 else -2.4*1.5*.9*eout((u-.38)/.15)));C('hero','lookf','calm2',-4.8,-1.4,60)
S('M08','n100.1',((-.6,-21,4.8),(-.4,0,5.0),34,0),b,(1.0,1.08,.55,.5),[('shakeat',.5,22),('skyglow',)],blur=2)
def b(): arena_();C('krag','ksit','scared',0,0,-10,z=-3.2,sh=False,m=trem(.03))
S('M09','n100.2',((-.2,-12,6.2),(0,0,6.4),44,3),b,(1.0,1.16,.5,.45),[('skyglow',)],blur=4)
def b(): arena_();C('hero','lookf','worry',0,0,-18,hr=(18,0,-10))
S('M10','n101.1',((-.2,-9.6,5.6),(-.1,0,5.2),42,0),b,(1.0,1.12,.5,.5),[('skyglow',)],blur=4)
def b(): arena_();C('hero','lookf','worry',0,0,-30,sw=[(.35,dict(P['look'],h=('relax','relax')),'worry'),(.6,'look','calm2')])
S('M11','n101.2',((-.75,-6.4,5.0),(-.72,0,4.55),46,4),b,(1.0,1.14,.5,.5),[('skyglow',),('spark',.52,.42)],blur=4)
def b(): arena_();C('hero','look','warm',-1.0,0,14);C('momc','beg','cryhappy',2.4,3,-20)
S('M12','n102.1',((.1,-10.5,5.9),(.2,0,5.6),42,0),b,(1.0,1.12,.42,.45),[('skyglow',)],blur=3)
# ================= 15 the end
def b(): square();mics(0,-2.0,4.5);C('brock','hurt','talk',0,0,0,m=talk,sw=[(.6,'hurt','calm2')])
S('N01','n103.1',mid(0,0,5.2),b,(1.0,1.1,.5,.45),[('flashes',)],blur=3)
def b():
    square();pedestal();c=statue(z=4.6,m=lambda c,t,u:(c.pos.__setitem__(2,lerp(2.7,6.0,io(u))),c.rot.__setitem__(1,7*math.sin(t*2.4)),c.rot.__setitem__(0,-6)));q=tag('f',lambda:tb([(0,0,0),(0,0,16)],[.09,.09],T('rpc','3a3350'),8,.8));mv(q,lambda o,t,u:setattr(o,'location',V((0,0,lerp(8.2,11.5,io(u))))));C('brock','wave','warm',5.0,-2.4,-24);C('hero','bag','bored',-5.0,-2.4,24)
S('N02','n103.2',((0,-24,4.0),(0,0,6.4),33,2),b,(1.0,1.08,.5,.4),blur=1.5)
def b():
    G.update(NIGHT);bg(lin('2a2a5e'));tag('f',lambda:(box((0,0,-.6),(9,9,1.2),T('sh','8f9ae0',True),ol=1),ellip((0,2.6,.25),(2.9,1.7,.75),T('pl','f7f3ff',True),1)));C('brock','lie','shut',0,-3.0,0,1.2,rx=-90,sh=False,hr=(0,0,10),m=lambda c,t,u:c.pos.__setitem__(2,1.2+.05*math.sin(t*2.4)));tag('f',lambda:box((0,-2.4,1.9),(6.6,6.2,.5),T('bl','d8535f',True),(0,0,2),1))
S('N03','n104.1',((.1,1.4,13),(.1,1.41,0),40,-10),b,(1.0,1.1,.5,.45),[('zzz',.62,.30)],blur=0)
def b(): hall();C('brock',dict(P['walk']),'mean',-4,0,82,sw=[(.17,'walk2','mean'),(.34,'walk','mean'),(.5,'stand','mean')],m=lambda c,t,u:c.pos.__setitem__(0,lerp(-6.4,-1.9,u/.5)));C('hero','stand','calm2',1.9,0,-80)
S('N04','n105.1',full(0,0,4.4,16),b,(1.0,1.12,.5,.45),blur=2)
def b(): hall();C('brock','wind','mean',-1.9,0,76);C('hero','stand','bored',1.9,0,-76,sw=[(.45,'stand','shut')],m=lambda c,t,u:c.h.__setitem__(0,lerp(0,16,eout((u-.45)/.3))))
S('N05','n105.2',((0,-11.5,5.4),(0,0,5.3),38,-3),b,(1.0,1.14,.5,.45),blur=3)
def b():
    hall();C('brock','givef','mean',-2.0,0,74,sw=[(.30,'give','warm')]);C('hero','stand','shut',2.1,0,-74,sw=[(.42,'stand','calm2'),(.62,'give','warm')]);s=sandwich();mv(s,lambda o,t,u:(setattr(o,'location',V((lerp(-.05,.35,(u-.6)/.15),-.75,4.55))),setattr(o,'scale',(.001 if u<.30 else .55*eout((u-.30)/.06),)*3)))
S('N06','n106.1',((0,-11.5,5.4),(0,0,5.1),38,0),b,(1.0,1.14,.5,.5),[('spark',.5,.42)],blur=3)
def crowdst(y=4.4):
    for i,x in enumerate((-7.6,-5,-2.4,2.6,5.2,7.8)): C('stu',('cheer','stand')[i%2],('laugh','happy')[i%2],x,y,0,seed=i,m=lambda c,t,u:c.pos.__setitem__(2,.2*abs(math.sin(t*7+c.seed))))
def armw(tilt,be='effort',he='bored',hm=None):
    cafe();table(0,-.2,3.6,3.2,3.2,'d9a05a');C('brock','arm','effort',-2.75,-.1,86,z=-.7,sh=False,m=trem(.02));C('hero','arm',he,2.75,-.1,-86,z=-.7,sh=False,**(hm or {}))
def b(): armw(0);crowdst()
S('N07','n107.1',((0,-15,6.0),(0,0,5.0),37,0),b,(1.0,1.1,.5,.45),[('bubble','GO GO GO!',.5,.10,.4,-2)],blur=2)
def b():
    cafe();table(0,-.2,3.6,3.2,3.2,'d9a05a')
    C('brock','arm','effort',-2.75,-.1,86,z=-.7,sh=False,sw=[(.62,'cheer','laugh')]);C('hero','arm','bored',2.75,-.1,-86,z=-.7,sh=False,sw=[(.45,'arm','smug'),(.62,'sit','smug')]);crowdst(5)
S('N08','n108.1',((0,-11.5,5.6),(0,0,4.9),38,-3),b,(1.0,1.12,.55,.45),[('shakeat',.62,18),('confetti',.62)],blur=3)
D('N09','n109.1','board')
def b():
    arena_();r=T('pp','f4e6c4',True);p=grp(lambda:box((0,0,0),(1.7,.05,2.3),r,ol=.9));C('krag','kwalk','worry',1.2,3,158,sw=kstep(4),m=lambda c,t,u:(c.pos.__setitem__(1,lerp(1,9,u)),c.pos.__setitem__(0,lerp(.6,3.4,u))));mv(p,lambda o,t,u:(setattr(o,'location',V((-1.6+1.0*math.sin(u*9),-1.5,max(.1,5.4-7.6*u)))),setattr(o,'rotation_euler',(rad(90*min(1,max(0,(u-.55)*7)))+.5*math.sin(u*12)*(u<.68),.5*math.sin(u*10)*(u<.68),u*2))))
S('N10','n110.1',((-.4,-18,4.6),(0,0,4.8),35,2),b,(1.0,1.1,.42,.6),blur=2)
D('N11','n110.2','list')
def b():
    G.update(dict(NIGHT,L=(0,.6,.6),KEY=(.9,.45,.40),SH=(.10,.07,.20)));bg(lin('c23a4a'));tag('b',lambda:cityfar(30,-8,('1a1030','22143a','160c2a'),.12,20,4,'ff9a5a','120a24'))
    C('krag','kstand','mean',0,16,0,z=-2,s=3.2,sh=False,cols=dict(KRAG,hairs='short',skin='4a4060',hood='1c1430',hoodd='120c22',sleeve='4a4060',fur='2a2046',hair='0c0818',pants='120c22'),lay='f',m=lambda c,t,u:c.pos.__setitem__(1,lerp(22,14,min(1,t/4))))
S('N12','n112.1',((0,-26,3.0),(0,10,11.5),31,-2),b,(1.0,1.14,.5,.4),[('eyes2',),('sub',),('stomp',4),('red',)],blur=1)
