from arena import *
import sys
FPS=24;rad=math.radians;GEYE={};OFF=0;TIP=(.2,-.3,5.6)
SHUT='shutscared'
src=open('hero_src.py').read()
st=lambda:[leg(-1,(-.5,0,0)),leg(1,(.5,0,0))]
def tag(name,fn):
    a=set(bpy.data.objects);r=fn();
    for o in set(bpy.data.objects)-a: o['lay']=name
    return r
def ease(t,p=3): t=max(0,min(1,t));return t**p
def eout(t,p=3): t=max(0,min(1,t));return 1-(1-t)**p
def mixv(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def setcam(c,pos,to,lens,roll=0):
    c.location=pos;q=(V(to)-V(pos)).to_track_quat('-Z','Y')@Euler((0,0,rad(roll))).to_quaternion();c.rotation_mode='QUATERNION';c.rotation_quaternion=q;c.data.lens=lens
HPOINT=dict(A=[(-1.10,.10,3.95),(-1.0,-.35,3.0)],B=[(1.02,-1.2,4.95),(.98,-2.5,5.30)],h=('relax','point'),L=st())
BSCARE=dict(A=[(-1.35,-.5,3.8),(-.62,-1.25,4.75)],B=[(1.35,-.5,3.8),(.62,-1.25,4.75)],h=('fist','fist'),L=[leg(-1,(-.5,.2,0)),leg(1,(.55,-.3,0))])
KPUNCH=dict(A=[(-1.95,-1.75,4.75),(-1.15,-3.35,4.95)],B=[(2.45,.9,4.1),(2.3,-.3,3.2)],h=('fist','fist'),L=[leg(-1,(-.8,-1.7,0)),leg(1,(.8,1.9,.25),35)])
def krag(x,y=-1.1,ex='angry',pose=KPUNCH,rz=-90,rx=10,hr=None): return person(pose,ex,(x,y,0),(rx,0,rz),1.5,KRAG,.90,6.42,hr)
def fight(ex_k='angry',ex_b=SHUT,ex_h='bored',kx=7.35,hero=True):
    tag('b',lambda:(crowd(),beams()));tag('m',ring)
    B=tag('f',lambda:person(BSCARE,ex_b,(-2.5,1.0,0),(-6,0,84),1.0,BROCK));H=None
    if hero: H=tag('f',lambda:person(HPOINT,ex_h,(-3.75,-1.25,0),(0,0,86),1.0,headrot=(0,0,-14)))
    K=tag('f',lambda:krag(kx,ex=ex_k))
    if hero:
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        def ext(R,s): # hand tip along x: hand objects of this root, the most advanced one
            best=None
            for o in bpy.data.objects:
                if o.name.startswith('hand') and o.parent==R:
                    e=o.evaluated_get(dg);P=[o.matrix_world@q.co for q in e.data.vertices];p=max(P,key=lambda q:s*q.x)
                    if best is None or s*p.x>s*best[0].x: best=(p,P)
            return best
        tip=ext(H,1)[0];kn,KP=ext(K,-1);zc=sum(p.z for p in KP)/len(KP);yc=sum(p.y for p in KP)/len(KP)
        global OFF,TIP
        K.location.y+=tip.y-yc;K.location.z+=tip.z-zc-.1;OFF=tip.x-kn.x+.10;TIP=tuple(tip)
        K.location.x+=OFF
    return B,H,K
def debris(n,c,seed,m='e8dcc8',sp=9):
    r=random.Random(seed);mt=TOONMAT('deb',m,shadow=False);L=[]
    for i in range(n):
        o=tag('f',lambda:box(c,(.12+.3*r.random(),.1+.2*r.random(),.15+.35*r.random()),mt));a=r.random()*6.28;L.append((o,V((math.cos(a)*r.uniform(.3,1),r.uniform(-1,.6),abs(math.sin(a))*1.2+.1))*sp*r.uniform(.5,1.2),V((r.uniform(-9,9),r.uniform(-9,9),r.uniform(-9,9)))))
    def go(t):
        for o,v,w in L:
            o.hide_render=t<=0;t2=max(0,t);k=(1-math.exp(-2.6*t2))/2.6;o.location=V(c)+v*k+V((0,0,-5*t2*t2));o.rotation_euler=tuple(a*k*1.4 for a in w)
    return go
# ---------------------------------------------------- shots: build, return fn(t,u) per frame
def s01():
    B,H,K=fight();c=camera((0,0,0),(1,1,1))
    def go(t,u):
        K.location.x=7.35+OFF+.25+5.6*(1-ease(u/.86,2.0));setcam(c,mixv((5.6,-17,4.0),(4.4,-14.6,4.3),u),mixv((-.2,0,5.3),(.6,0,5.5),u),30,-3)
    return go
def s02():
    tag('b',lambda:(crowd(),beams()));p=dict(KPUNCH,A=[(-2.3,-.2,4.6),(-1.5,-1.3,5.7)]);K=tag('f',lambda:krag(0,0,'roar2',p,0,14,(rad(0),0,rad(-4)) and (12,-3,5)));c=camera((0,0,0),(1,1,1))
    def go(t,u): setcam(c,mixv((.9,-11.5,5.0),(.5,-9.0,5.4),eout(u,2)),(-.1,-1.0,9.2),34,mixv((6,),(9,),u)[0])
    return go
def s03(): # insert: knuckle against fingertip
    B,H,K=fight(hero=True);c=camera((0,0,0),(1,1,1));d=debris(14,TIP,3)
    HIT=.20
    def go(t,u):
        K.location.x=7.35+OFF+ (7*(1-ease(t/HIT,1.5)) if t<HIT else .16*math.exp(-9*(t-HIT))*math.cos(60*(t-HIT)));d(t-HIT);k=0 if t<HIT else .5*math.exp(-7*(t-HIT))
        setcam(c,mixv((2.6,-7.0,5.9),(2.1,-5.9,5.9),u),(TIP[0]+.35+k*.4*math.sin(t*90),TIP[1],TIP[2]+.1+k*.3*math.cos(t*77)),36,5)
    return go
def s04(): # calm face over Brock's shoulder
    B,H,K=fight(kx=30);K.location.x=60;B.location=(-2.6,1.35,0);c=camera((0,0,0),(1,1,1));d=lambda t:None
    def go(t,u): d(t*.8+.05);setcam(c,mixv((3.6,-7.4,6.0),(2.5,-6.2,6.2),eout(u,2)),(-3.0,-.55,6.0),47,-4)
    return go
def s05(): # wide: shock wave across the arena
    B,H,K=fight(ex_k='shock');c=camera((0,0,0),(1,1,1));d=debris(26,TIP,21,sp=20)
    rings=[]
    m=flat('sw',(1,.97,.88),.75)
    for k in range(2):
        v=[];n=72
        for a in np.linspace(0,6.2832,n+1)[:-1]:
            for q in(1,.90-.03*k): v.append((math.cos(a)*q,math.sin(a)*q,0))
        o=tag('f',lambda:mesh('flat',v,[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],m,0));o.location=(.3,-.2,.12);rings.append(o)
    def go(t,u):
        d(t)
        for k,o in enumerate(rings): s=1+34*eout(max(0,t-.10*k)/1.5,2.2);o.scale=(s,s,1);o.hide_render=t<.1*k
        setcam(c,mixv((3,-29,13),(1.5,-32,15),eout(u,2)),(1,3,4.2),30,2)
    return go
def s06(): # Krag cannot believe it
    tag('b',lambda:(crowd(),beams()));K=tag('f',lambda:krag(0,0,'shock',dict(KPUNCH),0,0,(4,0,-4)));c=camera((0,0,0),(1,1,1))
    def go(t,u): setcam(c,mixv((-1.6,-15,8.2),(-1.1,-11.6,8.7),eout(u,3)),(0,-1.2,9.4),43,-6)
    return go
def s07(): # what the phones see: Brock, no hero
    tag('b',lambda:(crowd(),beams()));tag('m',ring);B=tag('f',lambda:person(BSCARE,SHUT,(0,0,0),(-6,0,40),1.0,BROCK))
    H=tag('f',lambda:person(HPOINT,'bored',(-6.4,1.6,0),(0,0,60),1.0));c=camera((0,0,0),(1,1,1))
    def go(t,u): setcam(c,(1.9+.10*math.sin(t*5),-12.5,5.2+.08*math.cos(t*4)),(1.05,0,5.0),50,1.5*math.sin(t*2.4))
    return go
def s08(): # Brock opens one eye
    tag('b',lambda:(crowd(),beams()));p=dict(BSCARE,A=[(-1.4,-.5,3.7),(-.85,-1.25,4.45)],B=[(1.4,-.5,3.7),(.85,-1.25,4.45)])
    a=tag('f',lambda:person(p,SHUT,(0,0,0),(-4,0,14),1.0,BROCK,headrot=(8,6,4)));
    A=[o for o in bpy.data.objects if o.get('lay')=='f'];b=tag('f',lambda:person(p,'peek',(0,0,0),(-4,0,14),1.0,BROCK,headrot=(5,2,6)));Bb=[o for o in bpy.data.objects if o.get('lay')=='f' and o not in A]
    b2=tag('f',lambda:person(p,'shock',(0,0,0),(-2,0,14),1.0,BROCK,headrot=(-4,0,0)));C=[o for o in bpy.data.objects if o.get('lay')=='f' and o not in A and o not in Bb]
    GR=[[o for o in g if not o.name.startswith('cut')] for g in (A,Bb,C)];c=camera((0,0,0),(1,1,1))
    def go(t,u):
        w=0 if u<.28 else 1 if u<.62 else 2
        for i,g in enumerate(GR):
            for o in g: o.hide_render=i!=w
        setcam(c,mixv((-.9,-9.6,5.7),(-.5,-8.4,5.8),u),(0,-.3,5.75),42,3)
    return go
def s09(): # face for the big screen
    bpy.context.scene.render.film_transparent=True;p=dict(BSCARE,A=[(-1.7,.1,3.9),(-1.2,-.7,3.3)],B=[(1.6,-.4,4.3),(1.55,-.9,5.5)],h=('fist','fist'))
    B=tag('f',lambda:person(p,'happy',(0,0,0),(0,0,-8),1.0,BROCK,headrot=(-3,-5,-4)));c=camera((0,0,0),(1,1,1))
    def go(t,u): setcam(c,(.6,-13+u,5.4),(0,0,5.4),43,-2)
    return go
def hall(wall='e9b35c',lock='2f9c95',seed=1,y=4.5):
    fa=TOONMAT('fa','d9cdb8');fb=TOONMAT('fb','c4b39b');dk=TOONMAT('lk2','1d6f6d' if lock=='2f9c95' else '7d2f3e' if lock=='c2485a' else '3c4a8f',shadow=False);lk=TOONMAT('lk',lock,shadow=False)
    for i in range(-9,10):
        for j in range(-5,3): box((i*3,j*3,-.1),(2.96,2.96,.2),fa if (i+j)%2 else fb,ol=0)
    box((0,y+1,9),(70,.4,20),TOONMAT('wl',wall,shadow=False),ol=0)
    for i in range(-10,11):
        box((i*2.5,y+.2,4.4),(2.42,1.4,8.4),lk if i%3 else dk,ol=.7)
        for k in range(3): box((i*2.5,y-.52,7.5-k*.35),(1.3,.06,.12),dk if i%3 else lk,ol=0)
        box((i*2.5+.8,y-.56,4.6),(.2,.14,.7),TOONMAT('hnd','f0e6d2',shadow=False),ol=.5)
    box((0,y+.2,8.9),(70,1.6,.5),TOONMAT('top','5a3f4f',shadow=False),ol=.7)
BHIT=dict(A=[(-1.6,.5,3.9),(-1.3,-.5,3.5)],B=[(1.35,-1.05,4.75),(.75,-2.3,5.0)],h=('fist','fist'),L=[leg(-1,(-.55,1.2,.1),25),leg(1,(.55,-1.2,0))])
HOUCH=dict(A=[(-1.75,.35,4.7),(-2.2,-.5,5.5)],B=[(1.75,.2,4.6),(2.3,-.6,5.2)],h=('open','open'),L=[leg(-1,(-.55,-1.0,.7),-30),leg(1,(.5,.7,.1),20)])
SCH=dict(ARENA,L=(-.4,-.65,.65),SH=(.50,.44,.66),KEY=(1,.97,.90),RIM=(1,.86,.55),RIMK=.76)
def punch(wall,lock,flip=1,hx='bored',cam=(0,-14,5.2),lens=30,roll=0):
    G.update(SCH);bg(lin('c98f3f'));tag('b',lambda:hall(wall,lock))
    B=tag('f',lambda:person(BHIT,'effort',(-2.5*flip,0,0),(10,0,78*flip),1.04,BROCK));H=tag('f',lambda:person(HOUCH,hx,(1.75*flip,0,.1),(-20,0,-66*flip),1.0,headrot=(-8,0,18*flip)));c=camera((0,0,0),(1,1,1))
    def go(t,u):
        k=eout(t/.35,3);B.location.x=(-3.6+1.2*k)*flip;H.location.x=(1.3+1.4*k)*flip;H.location.z=.1+.5*math.sin(min(1,t/.45)*3.14);H.rotation_euler.x=rad(-6-24*k)
        setcam(c,mixv(cam,tuple(a*.9 for a in cam),u),(0,0,5.35),lens,roll)
    return go
def s10a(): return punch('e9b35c','2f9c95',1,'bored',(1.5,-14.5,4.6),33,-4)
def s10b(): return punch('8fb8d8','c2485a',-1,'calm',(-2.5,-12.5,7.0),32,5)
def s10c(): return punch('d98a7a','5468c4',1,'bored',(3.4,-11.5,3.0),31,-7)
def s11(): # hero lies on the floor, unbothered; the camera is straight above
    G.update(SCH);bg(lin('c98f3f'));tag('f',lambda:hall('e9b35c','2f9c95',y=9))
    p=dict(A=[(-1.6,.2,4.5),(-1.9,.1,5.6)],B=[(1.6,.2,4.5),(1.9,.1,5.6)],h=('relax','relax'),L=[leg(-1,(-.8,.1,.2)),leg(1,(.8,.1,.1))])
    H=tag('f',lambda:person(p,'bored',(0,-4.2,.75),(-90,0,0),1.0,headrot=(0,0,-6)));c=camera((0,0,0),(1,1,1))
    def go(t,u):
        H.location.z=.75+.35*abs(math.cos(min(1,t/.4)*1.57*3))*math.exp(-6*t);a=rad(-52+10*u);c.data.lens=33;c.location=(.1,-.6,15.5-1.6*eout(u,2));c.rotation_mode='XYZ';c.rotation_euler=(0,0,a)
    return go
def s13(): # hand: a fist that opens
    G.update(SCH);bg(lin('c98f3f'));tag('b',lambda:hall('e9b35c','2f9c95'));g=[]
    for h in('fist','relax','open'):
        a=set(bpy.data.objects);p=dict(A=[(-1.12,.05,3.95),(-1.05,-.35,2.95)],B=[(1.2,-.25,4.0),(1.12,-1.05,3.55)],h=('relax',h),L=st());tag('f',lambda:person(p,'bored',(0,0,0),(0,0,-32),1.0));g.append(set(bpy.data.objects)-a)
    c=camera((0,0,0),(1,1,1))
    def go(t,u):
        w=0 if u<.40 else 1 if u<.52 else 2
        for i,x in enumerate(g):
            for o in x:
                if not o.name.startswith('cut'): o.hide_render=i!=w
        setcam(c,mixv((-.6,-7.2,4.3),(-.5,-6.2,4.1),u),(.35,-1.1,3.75),46,6)
    return go
def s14(): # eye, push in; board reflection is added in comp
    G.update(SCH);bg(lin('c98f3f'));tag('b',lambda:hall('e9b35c','2f9c95'));H=tag('f',lambda:person(dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.12,.05,3.95),(1.04,-.18,2.95)],h=('relax','relax'),L=st()),'calm2',(0,0,0),(0,0,0),1.0,headrot=(0,0,0)));c=camera((0,0,0),(1,1,1))
    bpy.context.view_layer.update();I=[]
    for o in bpy.data.objects:
        if o.name.startswith('cap'): P=[o.matrix_world@v.co for v in o.data.vertices];q=sum(P,V())/len(P);I.append((q.x<0,max(p.x for p in P)-min(p.x for p in P),q,P))
    EYE=max(I,key=lambda a:(a[0],a[1]));GEYE['c']=EYE[2];GEYE['P']=EYE[3];ex=tuple(EYE[2])
    def go(t,u): e=ease(u,1.7);setcam(c,mixv((-.1,-9.5,6.0),(ex[0]-.03,ex[1]-2.1,ex[2]+.03),e),mixv((0,0,5.9),ex,e),45,mixv((-3,),(0,),e)[0])
    return go
SHOTS=dict(s01=s01,s02=s02,s03=s03,s04=s04,s05=s05,s06=s06,s07=s07,s08=s08,s09=s09,s10a=s10a,s10b=s10b,s10c=s10c,s11=s11,s13=s13,s14=s14)
def bake():
    dg=bpy.context.evaluated_depsgraph_get();N={};c={}
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not o.modifiers: continue
        k=(o.data.name,round(o.modifiers[-1].thickness,5) if o.modifiers[-1].type=='SOLIDIFY' else 0) if o.name.startswith('cr') else o.name
        if k not in c: c[k]=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=False,depsgraph=dg)
        N[o]=c[k]
    for o,m in N.items(): o.modifiers.clear();o.data=m
    for o in list(bpy.data.objects):
        if o.name.startswith('cut'): bpy.data.objects.remove(o)
def build(name,w,h,sp=4,threads=0):
    reset(w,h,sp);G.update(ARENA);bg((.045,.04,.14));go=SHOTS[name]();bpy.context.view_layer.update();finish_outlines();bake();S=bpy.context.scene
    if threads: S.render.threads_mode='FIXED';S.render.threads=threads
    S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG';S.render.image_settings.compression=15;return go,S
def anchor(S,p):
    from bpy_extras.object_utils import world_to_camera_view as w
    bpy.context.view_layer.update();q=w(S,S.camera,V(p));return (round(q.x,4),round(1-q.y,4))
def frame(go,S,t,u,out,passes='bf'):
    go(t,u);obs=[o for o in bpy.data.objects if o.type=='MESH' and o.get('lay')];hid={o:o.hide_render for o in obs}
    for p in passes:
        if p=='b' and not any(o['lay']=='b' for o in obs): continue
        for o in obs: o.hide_render=hid[o] or (o['lay']!='b')==(p=='b')
        S.render.film_transparent=p=='f';S.render.image_settings.color_mode='RGBA' if p=='f' else 'RGB';S.render.filepath=out+'_'+p+'.png';bpy.ops.render.render(write_still=True)
    for o in obs: o.hide_render=hid[o]
if __name__=='__main__':
    os.makedirs('st',exist_ok=True)
    for a in sys.argv[1:]:
        n,_,u=a.partition(':');u=float(u or .8);t0=time.time();go,S=build(n,960,540,4,1);t1=time.time();frame(go,S,u*1.4,u,f'st/{n}');print(n,round(t1-t0,1),round(time.time()-t1,1),flush=True)
