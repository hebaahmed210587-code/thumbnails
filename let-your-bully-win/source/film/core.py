from arena import *
import sys,json
rad=math.radians
DAY=dict(L=(-.45,-.65,.62),SH=(.50,.48,.70),KEY=(1,.98,.93),L2=(.75,.62,.25),RIM=(1,.9,.7),RIMK=.94,OUT=.05)
HALLG=dict(DAY,SH=(.50,.44,.66),KEY=(1,.97,.90))
NIGHT=dict(DAY,L=(-.55,-.6,.58),SH=(.34,.36,.66),KEY=(.74,.80,1.0),RIM=(1,.8,.45),RIMK=.90)
KITG=dict(DAY,L=(.15,-.70,.70),SH=(.42,.32,.50),KEY=(1,.87,.66),RIMK=.95)
DAWN=dict(DAY,L=(.65,-.55,.5),SH=(.56,.42,.66),KEY=(1,.88,.72),RIMK=.92,L2=(.85,.4,.3),RIM=(1,.75,.4))
ARG=dict(ARENA,RIMK=.94,L2=(.75,.62,.25));DARKG=dict(ARG,KEY=(.50,.55,.85),SH=(.22,.22,.48))
DUSTG=dict(DAY,KEY=(1,.86,.72),SH=(.52,.42,.58))
def ease(t,p=3): t=max(0,min(1,t));return t**p
def eout(t,p=3): t=max(0,min(1,t));return 1-(1-t)**p
def io(t): t=max(0,min(1,t));return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*max(0,min(1,t))
def tag(name,fn):
    a=set(bpy.data.objects);r=fn()
    for o in set(bpy.data.objects)-a: o['lay']=name
    return r
# ---- poses (body space, front is -y, A is screen left when facing the camera)
def lg(a=(-.5,0,0),b=(.5,0,0),pa=0,pb=0): return [leg(-1,a,pa),leg(1,b,pb)]
P=dict(
 stand=dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.12,.05,3.95),(1.04,-.18,2.95)],h=('relax','relax'),L=lg()),
 fistdown=dict(A=[(-1.12,.05,3.95),(-1.05,-.18,2.95)],B=[(1.12,.05,3.95),(1.05,-.18,2.95)],h=('fist','fist'),L=lg()),
 walk=dict(A=[(-1.10,.45,3.95),(-1.05,.55,3.0)],B=[(1.10,-.35,3.95),(1.05,-.95,3.2)],h=('relax','relax'),L=lg((-.45,-1.0,.05),(.45,.95,.25),0,30)),
 walk2=dict(A=[(-1.10,-.35,3.95),(-1.05,-.95,3.2)],B=[(1.10,.45,3.95),(1.05,.55,3.0)],h=('relax','relax'),L=lg((-.45,.95,.25),(.45,-1.0,.05),30,0)),
 run=dict(A=[(-1.15,.75,4.0),(-1.0,.35,3.1)],B=[(1.15,-.7,4.0),(.9,-1.4,4.7)],h=('fist','fist'),L=lg((-.4,-1.4,.7),(.4,1.3,.9),-10,60)),
 run2=dict(A=[(-1.15,-.7,4.0),(-.9,-1.4,4.7)],B=[(1.15,.75,4.0),(1.0,.35,3.1)],h=('fist','fist'),L=lg((-.4,1.3,.9),(.4,-1.4,.7),60,-10)),
 guard=dict(A=[(-1.35,-.5,3.8),(-.62,-1.25,4.75)],B=[(1.35,-.5,3.8),(.62,-1.25,4.75)],h=('fist','fist'),L=lg((-.5,.2,0),(.55,-.3,0))),
 hit=dict(A=[(-1.6,.5,3.9),(-1.3,-.5,3.5)],B=[(1.35,-1.05,4.75),(.75,-2.3,5.0)],h=('fist','fist'),L=lg((-.55,1.2,.1),(.55,-1.2,0),25)),
 wind=dict(A=[(-1.3,-.6,3.9),(-.7,-1.3,4.5)],B=[(1.5,.9,4.5),(1.35,.15,5.1)],h=('fist','fist'),L=lg((-.55,1.0,.1),(.55,-1.0,0),20)),
 shove=dict(A=[(-1.0,-1.1,4.5),(-.6,-2.3,4.7)],B=[(1.0,-1.1,4.5),(.6,-2.3,4.7)],h=('open','open'),L=lg((-.55,1.2,.1),(.55,-1.0,0),25)),
 ouch=dict(A=[(-1.75,.35,4.7),(-2.2,-.5,5.5)],B=[(1.75,.2,4.6),(2.3,-.6,5.2)],h=('open','open'),L=[leg(-1,(-.55,-1.0,.7),-30),leg(1,(.5,.7,.1),20)]),
 point=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.02,-1.2,4.95),(.98,-2.5,5.30)],h=('relax','point'),L=lg()),
 kpunch=dict(A=[(-1.95,-1.75,4.75),(-1.15,-3.35,4.95)],B=[(2.45,.9,4.1),(2.3,-.3,3.2)],h=('fist','fist'),L=[leg(-1,(-.8,-1.7,0)),leg(1,(.8,1.9,.25),35)]),
 kwind=dict(A=[(-2.3,1.0,4.9),(-2.6,.3,6.2)],B=[(2.2,-1.0,4.2),(1.3,-2.2,4.6)],h=('fist','relax'),L=[leg(-1,(-.9,1.6,.1),20),leg(1,(.9,-1.4,0))]),
 kstand=dict(A=[(-2.35,.1,4.0),(-2.35,-.5,2.7)],B=[(2.35,.1,4.0),(2.35,-.5,2.7)],h=('fist','fist'),L=lg((-.8,0,0),(.8,0,0))),
 kwalk=dict(A=[(-2.35,.6,4.0),(-2.3,.5,2.8)],B=[(2.35,-.6,4.0),(2.3,-1.4,3.0)],h=('fist','fist'),L=lg((-.8,-1.2,.05),(.8,1.0,.2),0,30)),
 kwalk2=dict(A=[(-2.35,-.6,4.0),(-2.3,-1.4,3.0)],B=[(2.35,.6,4.0),(2.3,.5,2.8)],h=('fist','fist'),L=lg((-.8,1.0,.2),(.8,-1.2,.05),30,0)),
 klift=dict(A=[(-2.6,-.5,5.4),(-2.5,-1.3,7.1)],B=[(2.35,.1,4.0),(2.35,-.5,2.7)],h=('open','fist'),L=lg((-.9,-.4,0),(.9,.4,0))),
 kpoint=dict(A=[(-1.9,-1.6,4.7),(-1.25,-3.2,4.8)],B=[(2.35,.1,4.0),(2.35,-.5,2.7)],h=('point','fist'),L=lg((-.8,0,0),(.8,0,0))),
 klean=dict(A=[(-2.5,.0,4.3),(-3.3,-.3,4.35)],B=[(2.3,-.2,3.9),(1.6,-1.0,3.3)],h=('relax','fist'),L=lg((-.6,0,0),(1.0,-.6,0))),
 ksit=dict(A=[(-2.2,-.7,3.6),(-1.5,-1.7,3.6)],B=[(2.2,-.7,3.6),(1.5,-1.7,3.6)],h=('relax','relax'),L=[leg(-1,(-1.0,-1.9,1.55),0,(0,-.6,1)),leg(1,(1.0,-1.9,1.55),0,(0,-.6,1))]),
 kbrush=dict(A=[(-1.7,-1.7,3.7),(.55,-2.1,4.0)],B=[(2.35,.1,4.0),(2.35,-.5,2.7)],h=('open','fist'),L=lg((-.8,0,0),(.8,0,0))),
 sit=dict(A=[(-1.25,-.55,3.75),(-.75,-1.35,3.55)],B=[(1.25,-.55,3.75),(.75,-1.35,3.55)],h=('relax','relax'),L=[leg(-1,(-.55,-1.55,1.45),0,(0,-.6,1)),leg(1,(.55,-1.55,1.45),0,(0,-.6,1))]),
 siteat=dict(A=[(-1.25,-.55,3.75),(-.75,-1.35,3.55)],B=[(1.35,-.65,3.85),(.55,-1.45,4.75)],h=('relax','fist'),L=[leg(-1,(-.55,-1.55,1.45),0,(0,-.6,1)),leg(1,(.55,-1.55,1.45),0,(0,-.6,1))]),
 sitwrap=dict(A=[(-1.2,-.7,3.8),(-.35,-1.55,3.95)],B=[(1.2,-.7,3.9),(.30,-1.60,4.2)],h=('fist','relax'),L=[leg(-1,(-.55,-1.55,1.45),0,(0,-.6,1)),leg(1,(.55,-1.55,1.45),0,(0,-.6,1))]),
 give=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.15,-1.0,4.2),(.85,-2.2,4.45)],h=('relax','open'),L=lg()),
 givef=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.15,-1.0,4.3),(.85,-2.1,4.75)],h=('relax','fist'),L=lg()),
 look=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.30,-.6,3.85),(.55,-1.45,4.35)],h=('relax','open'),L=lg()),
 lookf=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.30,-.6,3.85),(.55,-1.45,4.35)],h=('relax','fist'),L=lg()),
 pocket=dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.30,.10,3.85),(.80,-.55,3.25)],h=('relax','fist'),L=lg()),
 wave=dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.62,-.1,4.45),(1.72,-.40,5.65)],h=('relax','open'),L=lg()),
 cheer=dict(A=[(-1.55,-.1,5.0),(-1.6,-.3,6.3)],B=[(1.55,-.1,5.0),(1.6,-.3,6.3)],h=('fist','fist'),L=lg()),
 beg=dict(A=[(-1.25,-.6,3.8),(-.34,-1.40,4.05)],B=[(1.25,-.6,3.8),(.30,-1.50,4.30)],h=('fist','fist'),L=lg()),
 shake=dict(A=[(-1.40,-.5,3.8),(-1.0,-1.55,4.25)],B=[(1.40,-.5,3.8),(1.0,-1.55,4.25)],h=('open','open'),L=lg()),
 phone=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.55,-.35,4.4),(1.22,-.55,5.55)],h=('relax','fist'),L=lg()),
 film=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.35,-.8,4.6),(.85,-1.7,5.5)],h=('relax','fist'),L=lg()),
 bag=dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.35,.10,4.1),(1.10,.10,5.05)],h=('relax','fist'),L=lg((-.45,-.7,.05),(.45,.7,.2),0,20)),
 foot=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.10,.10,3.95),(1.0,-.35,3.0)],h=('relax','relax'),L=[leg(-1,(-.5,.2,0)),leg(1,(.45,-2.35,1.55),-62)]),
 kick=dict(A=[(-1.3,.3,4.1),(-1.5,-.3,3.4)],B=[(1.3,.3,4.1),(1.5,-.3,3.4)],h=('fist','fist'),L=[leg(-1,(-.5,.2,0)),leg(1,(.4,-1.9,1.0),-20)]),
 lie=dict(A=[(-1.6,.2,4.5),(-1.9,.1,5.6)],B=[(1.6,.2,4.5),(1.9,.1,5.6)],h=('relax','relax'),L=[leg(-1,(-.8,.1,.2)),leg(1,(.8,.1,.1))]),
 star=dict(A=[(-1.75,-.1,4.9),(-2.75,-.3,5.3)],B=[(1.75,-.1,4.9),(2.75,-.3,5.3)],h=('open','open'),L=lg((-1.1,-.2,.2),(1.1,.4,.3))),
 crouch=dict(A=[(-1.35,-.7,3.7),(-1.1,-1.6,2.8)],B=[(1.35,-.5,3.8),(.62,-1.25,4.75)],h=('open','fist'),L=[leg(-1,(-.7,.7,1.7),30,(0,-1,.4)),leg(1,(.7,-1.0,1.55),0,(0,-1,.6))]),
 kneel=dict(A=[(-1.15,-.9,4.0),(-.55,-1.9,3.7)],B=[(1.15,-.9,4.0),(.55,-1.9,3.7)],h=('relax','relax'),L=[leg(-1,(-.5,1.1,1.75),70),leg(1,(.5,-.9,1.45),0,(0,-1,.6))]),
 hurt=dict(A=[(-1.25,-.45,3.85),(-.15,-1.0,3.75)],B=[(1.30,-.45,3.75),(.30,-1.15,3.70)],h=('relax','relax'),L=lg((-.45,-.7,.05),(.45,.7,.2),0,20)),
 towel=dict(A=[(-1.2,-.4,3.8),(-.75,-1.35,3.85)],B=[(1.2,-.4,3.8),(.75,-1.35,3.85)],h=('fist','fist'),L=lg((-.45,-.7,.05),(.45,.7,.2),0,20)),
 arm=dict(A=[(-1.35,-.6,3.7),(-.8,-1.5,3.55)],B=[(1.15,-1.15,3.75),(.55,-1.75,4.75)],h=('relax','fist'),L=[leg(-1,(-.55,-1.0,1.45),0,(0,-.6,1)),leg(1,(.55,-1.0,1.45),0,(0,-.6,1))]),
 noodle=dict(A=[(-1.6,.5,3.9),(-1.3,-.5,3.5)],B=[(1.45,-.8,4.7),(.35,-2.05,4.15)],h=('fist','fist'),L=lg((-.55,1.0,.1),(.75,-.9,0),25)),
 press=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.10,.10,3.95),(1.0,-.35,3.0)],h=('relax','relax'),L=lg()),
 door=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.35,-.9,4.3),(1.2,-2.1,4.5)],h=('relax','open'),L=lg((-.55,.8,.1),(.55,-.7,0),20)))
WHO=dict(hero=HERO,brock=BROCK,krag=KRAG,mom=MOM,momc=MOMC,dad=DAD,boy=BOY,fig=FIG)
class Ch: pass
def hd(R): return next((o for o in bpy.data.objects if o.parent==R and o.name.startswith('head')),None)
def shadow(r,al=.42):
    n=36;return mesh('flat',[(r*1.25*math.cos(a),r*math.sin(a),0) for a in np.linspace(0,6.2832,n+1)[:-1]],[tuple(range(n))],flat('shd',(.05,.03,.10),al),0)
def C(who,pose='stand',ex='neutral',x=0,y=0,rz=0,z=0,s=None,rx=0,ry=0,hr=(0,0,0),m=None,sw=None,sh=True,lay='f',cols=None,seed=0):
    """sw: [(u,pose,ex)] pose swaps after the first one; m(c,t,u) moves c.R / c.H"""
    kid=who.endswith('7');k=who.rstrip('7');cols=cols or (STU(seed) if k=='stu' else WHO[k]);big=cols.get('style')=='krag';c=Ch();c.g=[];c.rs=[];c.hs=[]
    s=s or (1.5 if big else .62 if kid or k=='boy' else 1.0 if k!='dad' else 1.12);hs,hz=(.90,6.42) if big else (1.28,6.30) if kid or k=='boy' else (.97,6.02)
    for u0,p,e in [(0,pose,ex)]+list(sw or []):
        a=set(bpy.data.objects);R=tag(lay,lambda:person(P[p] if isinstance(p,str) else p,e,(x,y,z),(rx,ry,rz),s,cols,hs,hz,hr));c.g.append((u0,[o for o in bpy.data.objects if o not in a and o.type=='MESH' and not o.name.startswith('cut')]));c.rs.append(R);c.hs.append(hd(R))
    c.s=tag(lay,lambda:shadow((1.45 if big else 1.0)*s)) if sh and lay=='f' else None;c.x,c.y,c.z,c.rz,c.rx,c.ry,c.hr,c.sc=x,y,z,rz,rx,ry,hr,s;c.m=m;c.seed=random.random()*6
    def go(t,u):
        w=max(i for i,(a,_) in enumerate(c.g) if u>=a)
        for i,(a,L) in enumerate(c.g):
            for o in L: o.hide_render=i!=w
        c.R=c.rs[w];c.H=c.hs[w];c.pos=[c.x,c.y,c.z];c.rot=[c.rx,c.ry,c.rz];c.h=list(c.hr);c.sq=1+.006*math.sin(t*3.2+c.seed);c.h[2]+=1.2*math.sin(t*1.7+c.seed);c.hide=False
        if c.m: c.m(c,t,u)
        c.R.location=c.pos;c.R.rotation_euler=[rad(a) for a in c.rot];c.R.scale=(c.sc*(2-c.sq),c.sc*(2-c.sq),c.sc*c.sq);c.H.rotation_euler=[rad(a) for a in c.h]
        if c.s: c.s.location=(c.pos[0],c.pos[1],.04+min(0,c.z*0));c.s.hide_render=c.hide;f=1/(1+.25*max(0,c.pos[2]));c.s.scale=(f,f,1)
        if c.hide:
            for _,L in c.g:
                for o in L: o.hide_render=True
    c.go=go;ACT.append(go);return c
ACT=[]
def grp(fn,lay='f'):
    a=set(bpy.data.objects);tag(lay,fn);E=bpy.data.objects.new('grp',None);bpy.context.scene.collection.objects.link(E)
    for o in set(bpy.data.objects)-a-{E}:
        if o.parent is None: o.parent=E
    return E
def tb(P_,R_,m,k=12,ol=.6,lay=None): # tube mesh in the world
    v=[];f=[];P_=[np.array(p,float) for p in P_];n=len(P_)
    for i in range(n):
        t=P_[min(n-1,i+1)]-P_[max(0,i-1)];t/=np.linalg.norm(t);a=np.cross(t,(0,0,1));a=a if np.linalg.norm(a)>.05 else np.cross(t,(0,1,0));a/=np.linalg.norm(a);b=np.cross(t,a)
        for j in range(k): g=6.2832*j/k;v.append(tuple(P_[i]+R_[i]*(math.cos(g)*a+math.sin(g)*b)))
    for i in range(n-1):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    f+=[tuple(range(k))[::-1],tuple(range((n-1)*k,n*k))];return mesh('tb',v,f,m,ol,True)
def ellip(c,r,m,ol=.6,n=10,k=20):
    v,f=sph(1,n,k);return mesh('el',[(c[0]+a*r[0],c[1]+b*r[1],c[2]+d*r[2]) for a,b,d in v],f,m,ol,True)
T=lambda n,c,sh=False:TOONMAT(n+c,c,shadow=sh)
# ---- places. every one goes to the blurred back layer unless told otherwise
def floor(col='d9cdb8',col2='c4b39b',n=9,s=3,y0=-6,y1=4):
    a=T('fa',col,True);b=T('fb',col2,True)
    for i in range(-n,n+1):
        for j in range(y0,y1): box((i*s,j*s,-.1),(s-.04,s-.04,.2),a if (i+j)%2 else b,ol=0)
def lockers(y=4.5,lock='2f9c95',dk='1d6f6d',wall='e9b35c'):
    box((0,y+1,9),(70,.4,20),T('wl',wall),ol=0)
    for i in range(-10,11):
        box((i*2.5,y+.2,4.4),(2.42,1.4,8.4),T('lk',lock if i%3 else dk),ol=.7)
        for k in range(3): box((i*2.5,y-.52,7.5-k*.35),(1.3,.06,.12),T('lk',dk if i%3 else lock),ol=0)
        box((i*2.5+.8,y-.56,4.6),(.2,.14,.7),T('hn','f0e6d2'),ol=.5)
    box((0,y+.2,8.9),(70,1.6,.5),T('top','5a3f4f'),ol=.7)
def hall(y=4.5,**k): G.update(HALLG);bg(lin('c98f3f'));tag('b',lambda:(floor(),lockers(y,**k)))
def bld(x,y,w,h,d,col,win='ffe9a8',lit=.4,seed=0,wd='8fb4d8',dx=1.5,dz=2.0,ol=1):
    r=random.Random(seed);o=[box((x,y,h/2),(w,d,h),T('bl',col),ol=ol),box((x,y,h+.2),(w+.5,d+.5,.5),T('bl',col),ol=ol)];V0=([],[]);V1=([],[])
    nx=max(1,int((w-.8)/dx));nz=max(1,int((h-1.5)/dz))
    for i in range(nx):
        for j in range(nz):
            cx=x+(i-(nx-1)/2)*dx;cz=1.7+j*dz;v,f=V1 if r.random()<lit else V0;b=len(v);yy=y-d/2-.03;v+=[(cx-dx*.3,yy,cz-dz*.28),(cx+dx*.3,yy,cz-dz*.28),(cx+dx*.3,yy,cz+dz*.28),(cx-dx*.3,yy,cz+dz*.28)];f.append((b,b+1,b+2,b+3))
    for (v,f),cc in((V0,wd),(V1,win)):
        if f: o.append(mesh('flat',v,f,flat('w'+cc,lin(cc)),0))
    return o
def street(day=True,g=DAY,sky='8fc4ec',lit=.15,y=11,cols=('e2a06a','c9776a','8f9ccf','d9b77a','7fae9f'),wd='7fa8cf'):
    G.update(g);bg(lin(sky))
    def f():
        box((0,0,-.3),(160,17,.6),T('rd','6b6880',True),ol=0);box((0,y-1.5,-.1),(160,4.6,.8),T('sw','c9c2cf',True),ol=.6);box((0,-11,-.1),(160,6,.8),T('sw','c9c2cf',True),ol=.6)
        for i in range(-8,9): box((i*6,0,.02),(3,.45,.04),T('ln','f4f0e2'),ol=0)
        r=random.Random(5);x=-56
        for i in range(12): w=r.uniform(8,11);bld(x+w/2,y+4.5,w-.4,r.uniform(11,22),7,cols[i%len(cols)],lit=lit,seed=i,wd=wd);x+=w
    tag('b',f)
def cityfar(y=40,z=-16,cols=('2b2f66','343a7a','262a5a'),lit=.5,n=16,seed=1,win='ffd97a',wd='1d2050'):
    r=random.Random(seed)
    for i in range(n): 
        for o in bld((i-n/2)*7+r.uniform(-1,1),y+r.uniform(0,14),r.uniform(5,8),r.uniform(16,34),5,cols[i%3],win,lit,seed*50+i,wd,1.4,2.0,.8): o.location.z+=z
def roof(g=NIGHT,sky='1a1c4a',lit=.5,cc=('2b2f66','343a7a','262a5a')):
    G.update(g);bg(lin(sky))
    def f():
        box((0,0,-.5),(44,18,1),T('rf','6a6488' if g is NIGHT else 'b08a86',True),ol=.6);box((0,8.6,.7),(44,.9,1.6),T('pp','7d769e' if g is NIGHT else 'c99a8c',True),ol=1)
        for x in(-15,14): 
            tb([(x,6,2.2),(x,6,6.2)],[2.0,2.0],T('wt','8a5a4a',True),20,1);tb([(x,6,6.2),(x,6,7.6)],[2.3,.1],T('wt2','5f3b38',True),20,1)
            for a in(-1,1): box((x+a*1.3,6,1),(.25,.25,2.4),T('lgx','3a3350'),ol=.6)
        cityfar(lit=lit,cols=cc)
    tag('b',f)
def kitchen(dark=False,window=True):
    G.update(KITG if not dark else dict(KITG,KEY=(1,.80,.56),SH=(.26,.22,.42)));bg(lin('3a2c48' if dark else 'c98f5f'))
    def f():
        floor('b98a66','a87a58',8,2.6);box((0,6,8),(50,.4,18),T('kw','6a5078' if dark else 'f0c98a'),ol=0);box((0,5.7,.6),(50,.3,1.4),T('kb','4a3858' if dark else 'c98f6a'),ol=.5)
        for i in(-3,-2,-1,1,2,3): 
            box((i*3.1+(1.5 if i<0 else -1.5)+ (2.2 if i>0 else -2.2),5,2),(2.95,1.8,4),T('cb','3f6f78' if dark else '6fb0a4'),ol=.8);box((i*3.1+(1.5 if i<0 else -1.5)+(2.2 if i>0 else -2.2),5.3,9.6),(2.95,1.2,2.8),T('cb','3f6f78' if dark else '6fb0a4'),ol=.8)
        if window:
            box((0,5.72,7),(5.6,.3,5.4),T('wf','f4ead8'),ol=.8);mesh('flat',[(-2.5,5.5,4.6),(2.5,5.5,4.6),(2.5,5.5,9.4),(-2.5,5.5,9.4)],[(0,1,2,3)],flat('wn',lin('26306e' if dark else '9fd4f4')),0)
            box((0,5.45,7),(.2,.1,4.9),T('wf','f4ead8'),ol=0);box((0,5.45,7),(5,.1,.2),T('wf','f4ead8'),ol=0)
        for x in(-7,7): tb([(x,5.2,4),(x,5.2,5.2)],[.45,.55],T('pt','d8653f'),14,.7)
    tag('b',f)
def arena_(g=ARG,front=False,crowdon=True): G.update(g);bg((.045,.04,.14) if g is not DARKG else (.02,.015,.07));tag('b',lambda:(crowd() if crowdon else None,beams() if g is not DARKG else None));tag('m' if front else 'b',ring)
def steps_night():
    G.update(NIGHT);bg(lin('171a45'))
    def f():
        box((0,0,-.3),(80,30,.6),T('gd','4a5480',True),ol=0)
        for i in range(5): box((0,5+i*1.5,.45+i*.9),(24,1.5,.9),T('stp','8088b8' if i%2 else '7880b0',True),ol=.8)
        for o in bld(0,17,40,17,6,'6a5a92','ffd97a',.12,3,'2a2f68',2.8,3.2): o.location.z+=3.8
        box((0,13.8,8),(5.4,.5,8),T('dr','3a2f5e'),ol=1);box((0,13.5,8),(.2,.2,8),T('dr2','ffd97a'),ol=0)
        for x in(-9,9): tb([(x,3.6,0),(x,3.6,9.5)],[.22,.18],T('lp','2a2646'),10,.8);ellip((x,3.6,10),(.8,.8,.8),flat('lb',(1,.86,.5)),.8)
    tag('b',f)
def bedroom():
    G.update(NIGHT);bg(lin('2a2a5e'))
    def f():
        for x in(-14.1,14.1): box((x,5,8),(20.4,.4,18),T('bw','4a5296'),ol=0)
        box((0,5,1.2),(8,.4,2.9),T('bw','4a5296'),ol=0);box((0,5,13.6),(8,.4,6.4),T('bw','4a5296'),ol=0);floor('5f5a8c','565182',8,2.6)
        box((0,4.7,2.5),(8.6,.6,.45),T('wf','e8e2f4'),ol=1);box((0,4.7,10.3),(8.6,.6,.45),T('wf','e8e2f4'),ol=1)
        for x in(-4.1,4.1): box((x,4.7,6.4),(.45,.6,8.2),T('wf','e8e2f4'),ol=1)
        cityfar(30,-6)
        box((10,4,2.2),(7,3,3),T('bd','8a4a5a'),ol=1);box((-10,4.3,4),(5,1.6,8),T('sh','7a5a48'),ol=1)
        for i in range(8): box((-11.6+i*.46,3.4,5.6),(.36,.5,1.6),T('bk',('d8653f','3f9c95','e0b04a','7b5ab0')[i%4]),ol=.5)
    tag('b',f)
def lockerroom(door=True,last=3):
    G.update(dict(NIGHT,KEY=(.86,.88,1.0),SH=(.38,.36,.62)));bg(lin('23244f'))
    def f():
        floor('6f7398','666a90',8,2.6);box((0,7,8),(60,.4,18),T('lw','5a5f94'),ol=0)
        for i in range(-8,last): box((i*2.6,6,4.2),(2.5,1.5,8),T('lk','b8434f' if i%2 else 'a13a48'),ol=.7);box((i*2.6+.8,5.2,4.4),(.18,.12,.7),T('hn','f0e6d2'),ol=.4)
        box((-6,1.9,1.35),(9,1.6,.35),T('bn','c99a62',True),ol=.8)
        for x in(-9.5,-2.5): box((x,1.9,.6),(.4,1.2,1.2),T('bl2','3a3350'),ol=.6)
    tag('b',f)
def cafe():
    G.update(HALLG);bg(lin('f0c98a'))
    def f():
        floor('cfe0dc','b4ccc8',9,2.6);box((0,9,9),(70,.4,20),T('cw','f2c27a'),ol=0);box((0,8.7,1.6),(70,.3,3.2),T('cw2','d8653f'),ol=.6)
        for x in(-14,0,14): box((x,8.6,8.6),(7,.3,5),T('wf','fff6e4'),ol=.8);mesh('flat',[(x-3.1,8.4,6.5),(x+3.1,8.4,6.5),(x+3.1,8.4,10.7),(x-3.1,8.4,10.7)],[(0,1,2,3)],flat('wn',lin('9fd4f4')),0)
    tag('b',f)
def table(x=0,y=-1.2,w=6,d=2.6,h=3.2,col='c9874f',lay='f'):
    def f(): box((x,y,h),(w,d,.3),T('tt',col,True),ol=1);[box((x+a*(w/2-.4),y+b*(d/2-.35),h/2-.1),(.3,.3,h-.2),T('tl',col),ol=.7) for a in(-1,1) for b in(-1,1)]
    return tag(lay,f)
# ---- things
def truck(crush=False):
    def f():
        red='e8edf4';cab='f08a24'
        box((7.6,0,5.2),(11,6.4,7.4),T('tc',red,True),ol=1.2);box((7.6,-3.25,5.2),(8,.1,2.2),T('ts','2450a6'),ol=0);box((6,0,1.4),(15,5.6,.8),T('tf','3a3350'),ol=1)
        box((-.4,0,4.0),(3.8,6.2,5.4),T('tk',cab,True),ol=1.2);box((-2.2,0,2.6),(1.2,6.0,2.6),T('tk',cab,True),ol=1.2)
        box((-2.33,0,5.4),(.12,5.0,1.9),flat('tg',lin('7fd0f0')),ol=.8);box((-.6,-3.13,5.3),(2.0,.1,1.7),flat('tg',lin('7fd0f0')),ol=.6)
        box((-2.95,0,1.5),(.5,6.4,.8),T('tb','c9ccd8'),ol=1)
        for a in(-1,1): ellip((-2.85,a*2.2,2.9),(.22,.55,.55),flat('hl',(1,.93,.6)),.8)
        for k in range(4): box((-2.86,0,2.35+k*.35),(.1,2.8,.16),T('gr','3a3350'),ol=0)
        for x in(-.8,6,11):
            for a in(-1,1): tb([(x,a*3.3-.3,1.25),(x,a*3.3+.3,1.25)],[1.3,1.3],T('wh','2a2636'),20,1);tb([(x,a*3.65-.05*a,1.25),(x,a*3.7,1.25)],[.55,.55],T('hb','c9ccd8'),14,.5)
    return grp(f)
def tank():
    def f():
        g='7c8a52';d='5f6b3f'
        box((0,0,2.4),(8.6,6.4,1.9),T('tk',g,True),ol=1.2);box((0,0,3.6),(6.6,5.4,.9),T('tk',g,True),ol=1.2)
        for a in(-1,1):
            box((0,a*2.9,1.4),(9.4,1.5,2.3),T('td',d,True),ol=1.2)
            for x in(-3.4,-1.7,0,1.7,3.4): tb([(x,a*3.7-.1,1.2),(x,a*3.7+.1,1.2)],[.75,.75],T('wh','3a3f2c'),16,.8)
        tb([(.4,0,3.9),(.4,0,5.3)],[2.1,1.8],T('tk',g,True),22,1.2);ellip((.4,0,5.4),(1.0,1.0,.4),T('td',d),1)
    return grp(f)
def barrel(bend=0):
    return tag('f',lambda:tb([(-1.4-i*.72,0,4.6-bend*(i/8)**2*4.4) for i in range(9)],[.42]*8+[.52],T('tk','7c8a52',True),14,1.1))
def sandwich(half=True):
    def f():
        v=[(-1,0,0),(1,0,0),(-1,0,1.7)]
        def pr(z0,z1,m,g=1): 
            P_=[(-1*g,z0,-.1*(g-1)),(1.15*g,z0,-.1*(g-1)),(-1*g,z0,1.75*g)];return mesh('sw',P_+[(a,z1,c) for a,_,c in P_],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m,.6)
        pr(-.42,-.16,T('br','f2cf94',True));pr(-.16,-.04,T('ltc','7cc04f'),1.07);pr(-.04,.08,T('chs','ffc43a'),1.03);pr(.08,.18,T('ham','e8857a'),1.05);pr(.18,.42,T('br','f2cf94',True))
    return grp(f)
def pedestal(): return grp(lambda:(box((0,0,1.1),(5.2,5.2,2.2),T('pd','b9b2c6',True),ol=1.1),box((0,0,2.35),(4.4,4.4,.5),T('pd2','d4cede',True),ol=1),box((0,-2.65,1.1),(3.4,.1,1.1),flat('pl',lin('ffd84a')),ol=.7)))
def statue(pose='cheer',ex='happy',x=0,y=0,z=2.6,rz=0,s=1.0,**k): G['MONO']='ffc02e';c=C('brock',pose,ex,x,y,rz,z,s,sh=False,cols=dict(BROCK),**k);G['MONO']=None;return c
def bagprop(): return grp(lambda:(ellip((0,0,0),(1.15,.85,1.35),T('bg','8a5ac0',True),1),box((0,-.75,-.25),(1.3,.4,1.0),T('bg2','6a3f9c',True),ol=.8)))
def rubble(n,x0,x1,y0,y1,seed=1,col='b9aebf',lay='f',s=1):
    r=random.Random(seed)
    def f():
        for i in range(n): q=s*r.uniform(.3,1.1);box((r.uniform(x0,x1),r.uniform(y0,y1),q*.3),(q,q*r.uniform(.6,1),q*r.uniform(.5,1)),T('rb',col,True),(r.uniform(-25,25),r.uniform(-25,25),r.uniform(0,90)),.7)
    tag(lay,f)
def debris(n,c,seed,m='e8dcc8',sp=9,t0=0,g=5):
    r=random.Random(seed);mt=T('deb',m);L=[]
    for i in range(n):
        o=tag('f',lambda:box(c,(.12+.3*r.random(),.1+.2*r.random(),.15+.35*r.random()),mt));a=r.random()*6.28;L.append((o,V((math.cos(a)*r.uniform(.3,1),r.uniform(-1,.6),abs(math.sin(a))*1.2+.1))*sp*r.uniform(.5,1.2),V((r.uniform(-9,9),r.uniform(-9,9),r.uniform(-9,9)))))
    def go(t,u):
        t-=t0
        for o,v,w in L:
            o.hide_render=t<=0;t2=max(0,t);k=(1-math.exp(-2.6*t2))/2.6;o.location=V(c)+v*k+V((0,0,-g*t2*t2));o.rotation_euler=tuple(a*k*1.4 for a in w)
    ACT.append(go)
def blocks(x,y,w,h,nx,nz,col,t0=0,seed=1,win=True,dirx=0,d=3,win_c='7fa8cf'): # a wall of blocks that falls
    r=random.Random(seed);L=[];bw_,bh=w/nx,h/nz;a=T('bk',col,True);b=flat('bw',lin(win_c))
    for i in range(nx):
        for j in range(nz):
            c=(x+(i-(nx-1)/2)*bw_,y,bh*(j+.5));o=tag('f',lambda:box(c,(bw_*.99,d,bh*.99),a,ol=.7));q=None
            if win: q=tag('f',lambda:mesh('flat',[(-bw_*.28,-d/2-.02,-bh*.28),(bw_*.28,-d/2-.02,-bh*.28),(bw_*.28,-d/2-.02,bh*.28),(-bw_*.28,-d/2-.02,bh*.28)],[(0,1,2,3)],b,0));q.parent=o
            L.append((o,V(c),t0+.09*(nz-j)*r.uniform(.5,1.2)+.05*abs(i-nx/2)*r.random(),V((r.uniform(-2.5,2.5)+dirx*r.uniform(2,6),r.uniform(-6,0),r.uniform(-1,3))),V((r.uniform(-3,3),r.uniform(-3,3),r.uniform(-3,3)))))
    def go(t,u):
        for o,c,s,v,w in L:
            k=max(0,t-s);p=c+v*k+V((0,0,-11*k*k));fl=bh*.3;hit=p.z<fl
            o.location=(p.x,p.y,max(fl,p.z));kk=min(k,(v.z+math.sqrt(v.z**2+44*max(0,c.z-fl)))/22);o.rotation_euler=tuple(a*kk for a in w)
            if hit: q=c+v*kk;o.location=(q.x,q.y,fl)
    ACT.append(go)
def mv(o,f): ACT.append(lambda t,u:f(o,t,u))
def bake():
    dg=bpy.context.evaluated_depsgraph_get();N={};c={}
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not o.modifiers: continue
        k=(o.data.name,round(o.modifiers[-1].thickness,5) if o.modifiers[-1].type=='SOLIDIFY' else 0) if o.name.startswith('cr') else o.name
        if k not in c: c[k]=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=False,depsgraph=dg)
        N[o]=c[k]
    import bmesh
    for o,me in N.items(): # no ink inside the face round the eyes: it broke up into whiskers
        if not o.name.startswith('skull') or len(me.materials)<2: continue
        n=len(me.polygons);ce=np.empty(n*3,'float32');mi=np.empty(n,'int32');me.polygons.foreach_get('center',ce);me.polygons.foreach_get('material_index',mi);ce=ce.reshape(-1,3);bad=(mi==len(me.materials)-1)&(abs(ce[:,0])>.10)&(abs(ce[:,0])<.86)&(ce[:,2]>-.55)&(ce[:,2]<.38)&(ce[:,1]<-.35)
        if bad.any(): b=bmesh.new();b.from_mesh(me);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[i] for i in np.where(bad)[0]],context='FACES_ONLY');b.to_mesh(me);b.free()
    for o,m in N.items(): o.modifiers.clear();o.data=m
    for o in list(bpy.data.objects):
        if o.name.startswith('cut'): bpy.data.objects.remove(o)
def anchor(p):
    from bpy_extras.object_utils import world_to_camera_view as w
    S=bpy.context.scene;q=w(S,S.camera,V(p));return (round(q.x,4),round(1-q.y,4))
def framepass(S,p,out,pct,sm):
    obs=[o for o in bpy.data.objects if o.type=='MESH' and o.get('lay')];hid={o:o.hide_render for o in obs}
    if p=='b' and not any(o['lay']=='b' for o in obs): return
    for o in obs: o.hide_render=hid[o] or (o['lay']!='b')==(p=='b')
    S.render.resolution_percentage=pct;S.cycles.samples=sm
    S.render.film_transparent=p=='f';S.render.image_settings.color_mode='RGBA' if p=='f' else 'RGB';S.render.filepath=out+'_'+p+'.png';bpy.ops.render.render(write_still=True)
    for o in obs: o.hide_render=hid[o]

def tumble(c,th,px,pz=2.4,h=2.4): # turn over about the middle of the body, not the feet
    a=rad(th);z=rad(c.rot[2]);k=math.sin(a)*h;c.rot[0]=th;c.pos[0]=px-k*math.sin(z);c.pos[1]+=k*math.cos(z);c.pos[2]=pz-h*math.cos(a)
