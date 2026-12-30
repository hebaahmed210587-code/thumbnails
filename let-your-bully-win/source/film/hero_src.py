"""Lead character in 3D (Blender: pip install bpy). python3 hero3d.py <pose> <reaction> out.png [full|bust] [w h samples bgcolor]"""
import bpy,sys,os,math,numpy as np
FS=os.environ.get('FACE','C') # eye style: A eyeballs, B dark bean eyes, C large irises
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
U=1/78
S=bpy.context.scene;COL=S.collection
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))+(1,)
mat=TOONMAT
ST=C_.get('style','hero');BIG=ST=='krag';HK=C_.get('hand',1);SX=C_.get('sx',1);SY=C_.get('sy',1);AR=C_.get('arm',1)
SKIN=mat('skin',C_['skin'],.5,.12);EAR=SKIN;NOSE=mat('nose',C_['nose'],.5,.12);HAIR=mat('hair',C_['hair'],.52);WHITE=mat('streak',C_['streak'],.45);HOOD=mat('hood',C_['hood'],.85,sheen=.3,bump=.25,scale=45);HOODD=mat('hoodd',C_['hoodd'],.85,sheen=.3,bump=.3,scale=45)
PANT=mat('pants',C_['pants'],.8,bump=.2);CUFF=mat('cuff',C_['cuff'],.8);SHOE=mat('shoe',C_['shoe'],.4,coat=.2);SOLE=mat('sole','fbf8f1',.5);TEE=mat('tee','f7f1e6',.8);EYE=mat('eye','ffffff',.4);IRIS=mat('iris','6a3a1f',.6);PUP=mat('pup','0a0709',.6);GL=mat('gl','ffffff',.2,emit=2.5);INK=mat('ink','17111a',.5);MOUTH=mat('mouth','7a1a2a',.7);TOOTH=mat('tooth','ffffff',.3,emit=.28);TON=mat('tongue','e2596a',.45);LIP=mat('lip','a8583f',.5);LIPD=mat('lipd','7c2f2a',.5);SEAM=mat('seam','b9c3d6',.5);TEAR=mat('tear','8fdcff',.08,coat=1);LACE=mat('lace','ffffff',.6)
def add(n,verts,faces,m,smooth=True,parent=None):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(v) for v in verts],[],faces);me.update();me.materials.append(m);o=bpy.data.objects.new(n,me);COL.objects.link(o)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o.parent=parent or ROOT
    outline(o,n)
    return o
def ball(c,r,seg=32):
    r=(r,)*3 if np.isscalar(r) else r;v=[];f=[];n,k=seg//2,seg
    for i in range(n+1):
        a=math.pi*i/n
        for j in range(k): b=2*math.pi*j/k;v.append((c[0]+r[0]*math.sin(a)*math.cos(b),c[1]+r[1]*math.sin(a)*math.sin(b),c[2]+r[2]*math.cos(a)))
    for i in range(n):
        for j in range(k): f.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    return v,f
def spl(P,n=24):
    P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=i==len(P)-3): a,b,c,d=P[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def tube(P,R,k=18,flat=1,smoothed=True,up=(0,0,1)):
    """P control points, R radii at them; flat squashes the section"""
    if smoothed: Q=spl([list(p)+[r] for p,r in zip(P,R)],12);P=Q[:,:3];R=np.maximum(Q[:,3],.002)
    P=np.array(P,float);v=[];f=[];n=len(P);prev=None
    for i in range(n):
        t=P[min(n-1,i+1)]-P[max(0,i-1)];t/=np.linalg.norm(t)+1e-9
        if prev is None: a=np.cross(t,up);a=a if np.linalg.norm(a)>.05 else np.cross(t,(0,1,0))
        else: a=prev-t*np.dot(prev,t)
        a/=np.linalg.norm(a);prev=a;b=np.cross(t,a)
        for j in range(k): g=2*math.pi*j/k;v.append(P[i]+R[i]*(math.cos(g)*a+flat*math.sin(g)*b))
    for i in range(n-1):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    for e,i in((0,0),(1,n-1)):
        c=len(v);t=P[i]-P[1 if i==0 else n-2];t/=np.linalg.norm(t)+1e-9;v.append(P[i]+t*R[i]*.6)
        for j in range(k): q=(i*k+j,i*k+(j+1)%k,c);f.append(q if e else q[::-1])
    return v,f
def blend(n,parts,m,vox=.05,sm=8,parent=None):
    v=[];f=[]
    for a,b in parts: o=len(v);v+=list(a);f+=[tuple(i+o for i in q) for q in b]
    ob=add(n,v,f,m,parent=parent);r=ob.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True;s=ob.modifiers.new('s','SMOOTH');s.iterations=sm;s.factor=.5;return ob
def bvh(o): bpy.context.view_layer.update();return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())

# ---- reactions. eye=(open top 0..1, open bottom 0..1, lid tilt), per eye (screen left, screen right); brow=(lift, tilt, bend)
RX={ # eye=(upper opening, lower opening, slant) per eye; hs=(width,height) stretch of the head
 'calm':  dict(eye=[(.70,.84,.07),(.70,.84,.07)],brow=[(.05,.14,.05),(.11,.10,.06)],pup=1.08,look=(.05,-.01),mouth='smile',head=(0,4,2)),
 'neutral':dict(eye=[(.84,.86,.02),(.84,.86,.02)],brow=[(.09,.02,.06),(.09,.02,.06)],pup=1.0,look=(0,0),mouth='rest',head=(0,0,0)),
 'happy': dict(eye=[(.90,.60,-.08),(.90,.60,-.08)],brow=[(.10,-.04,.10),(.15,-.08,.11)],pup=1.15,look=(.03,.01),mouth='happy',head=(4,3,7)),
 'sad':   dict(eye=[(.42,.74,-.30),(.42,.74,-.30)],brow=[(.02,-.58,-.02),(.05,-.64,-.02)],pup=1.1,look=(-.05,-.10),mouth='frown',head=(-9,-5,-8),onetear=1),
 'bored': dict(eye=[(.10,.62,.0),(.10,.62,.0)],brow=[(-.04,.03,.02),(.04,-.02,.03)],pup=.95,look=(-.13,-.03),mouth='flat',head=(-2,-6,-13)),
 'smug':  dict(eye=[(.22,.70,-.02),(.22,.70,-.02)],brow=[(-.03,.06,.02),(.27,-.06,.12)],pup=1.1,look=(.13,.0),mouth='grin',head=(8,6,12)),
 'angry': dict(eye=[(.55,.62,.50),(.55,.62,.50)],brow=[(-.04,.62,-.04),(-.04,.62,-.04)],pup=.50,look=(.0,.0),mouth='roar',head=(-8,0,4),hs=(1.05,1.0)),
 'scared':dict(eye=[(1,1,0),(1,1,0)],es=1.08,brow=[(.10,-.62,.02),(.13,-.70,.02)],pup=.34,look=(.10,.0),mouth='clench',head=(0,-8,-10),sweat=1,hs=(.95,1.04)),
 'shock': dict(eye=[(1,1,0),(1,1,0)],es=1.16,brow=[(.07,-.16,.10),(.13,-.20,.12)],pup=.12,look=(0,0),mouth='drop',head=(6,0,-5),hs=(.91,1.13)),
 'cry':   dict(shut='down',brow=[(-.02,-.62,-.04),(.0,-.66,-.04)],mouth='sob',head=(10,2,8),tears=1,hs=(1.04,.99)),
 'laugh': dict(shut='up',brow=[(.06,-.10,.10),(.11,-.14,.11)],mouth='laugh',head=(12,-4,-12),tearlet=1,hs=(1.05,.98)),
 'doubt': dict(eye=[(.20,.46,.12),(.92,.92,0)],brow=[(-.13,.36,-.02),(.24,-.10,.16)],pup=.85,look=(.13,.0),mouth='skew',head=(-3,8,-11)),
 'focus': dict(eye=[(.40,.62,.32),(.40,.62,.32)],brow=[(-.10,.50,-.02),(-.10,.50,-.02)],pup=.9,look=(0,0),mouth='line',head=(-9,0,0))}
RX['shock']=dict(eye=[(1,1,0),(1,1,0)],es=1.05,brow=[(.10,-.12,.10),(.14,-.16,.11)],pup=.62,look=(0,0),mouth='drop',head=(5,0,-5),hs=(.96,1.05))
RX['effort']=dict(eye=[(.50,.60,.42),(.50,.60,.42)],brow=[(-.05,.52,-.04),(-.05,.52,-.04)],pup=.85,look=(0,0),mouth='clench2',head=(-6,0,0))
RX['scared']=dict(RX['scared'],sweat=0,pup=.6)
RX['shutscared']=dict(shut='down',brow=[(-.02,-.50,-.04),(.0,-.54,-.04)],mouth='frown',head=(-4,2,4),hs=(.99,1.0))
RX['peek']=dict(eye=[(.16,.22,.0),(.85,.8,0)],brow=[(-.08,-.3,.0),(.16,-.3,.08)],pup=.8,look=(.06,.0),mouth='frown',head=(0,0,0))
RX['roar2']=dict(RX['angry'],pup=.62,mouth='roar2',head=(0,0,0))
RX['blow']=dict(RX['neutral'],eye=[(.45,.70,.02),(.45,.70,.02)],mouth='blow',head=(0,0,0))
RX['warm']=dict(RX['happy'],eye=[(.62,.60,-.12),(.62,.60,-.12)],mouth='smile',head=(0,0,0))
RX['worry']=dict(RX['sad'],onetear=0,eye=[(.62,.78,-.26),(.62,.78,-.26)],head=(0,0,0))
RX['tear']=dict(RX['sad'],head=(0,0,0))
RX['talk']=dict(RX['worry'],mouth='talk')
RX['talkc']=dict(RX['neutral'],eye=[(.60,.78,.02),(.60,.78,.02)],mouth='talk')
RX['talka']=dict(RX['neutral'],eye=[(.50,.66,.30),(.50,.66,.30)],brow=[(-.05,.42,-.03),(-.05,.42,-.03)],pup=.7,mouth='talk',head=(0,0,0))
RX['mean']=dict(RX['neutral'],eye=[(.45,.62,.36),(.45,.62,.36)],brow=[(-.05,.5,-.03),(-.05,.5,-.03)],pup=.8,mouth='line',head=(0,0,0))
RX['meang']=dict(RX['mean'],mouth='grin')
RX['cryhappy']=dict(RX['happy'],eye=[(.60,.60,-.25),(.60,.60,-.25)],brow=[(.05,-.45,.05),(.08,-.5,.05)],onetear=1,head=(0,0,0))
RX['shut']=dict(RX['shutscared'],brow=[(.02,-.1,.04),(.02,-.1,.04)],mouth='rest',head=(0,0,0))
RX['chew']=dict(RX['worry'],mouth='rest')
RX['calm2']=dict(RX['neutral'],eye=[(.62,.80,.02),(.62,.80,.02)],look=(0,0))
E=RX[EXN]
# ---- pose joints: shoulder->elbow->wrist, x right, y front(-), z up
P2={
 'stand':dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.12,.05,3.95),(1.04,-.18,2.95)],h=('relax','relax')),
 'hip':  dict(A=[(-1.62,.25,3.92),(-.92,-.30,3.40)],B=[(1.18,.05,3.92),(1.16,-.15,2.92)],h=('fist','relax')),
 'fists':dict(A=[(-1.45,-.2,3.75),(-1.12,-1.0,4.32)],B=[(1.45,-.2,3.75),(1.25,-1.0,4.42)],h=('fist','fist')),
 'cheeks':dict(A=[(-1.45,-.35,4.0),(-1.34,-1.00,4.98)],B=[(1.45,-.35,4.0),(1.34,-1.00,4.98)],h=('open','open')),
 'bite':dict(A=[(-1.35,-.45,3.75),(-.52,-1.30,4.66)],B=[(1.35,-.45,3.75),(.52,-1.30,4.66)],h=('fist','fist')),
 'reach':dict(A=[(-1.5,-.35,4.3),(-1.72,-1.35,5.05)],B=[(1.42,-.2,3.85),(1.30,-.9,4.55)],h=('open','open')),
 'wave': dict(A=[(-1.12,.05,3.95),(-1.02,-.18,2.95)],B=[(1.62,-.1,4.25),(1.62,-.60,5.15)],h=('relax','open')),
 'limp': dict(A=[(-1.0,.0,3.85),(-.95,-.15,2.85)],B=[(1.0,.0,3.85),(.95,-.15,2.85)],h=('relax','relax')),
 'belly':dict(A=[(-1.45,.0,3.85),(-.35,-1.02,3.72)],B=[(1.62,-.1,4.35),(1.72,-.55,5.2)],h=('relax','open')),
 'chin': dict(A=[(-1.30,-.25,3.75),(.25,-1.05,3.62)],B=[(1.30,-.65,3.72),(.62,-1.30,4.66)],h=('relax','fist'))}['stand']
P2=dict(P2,**POSE)
# ---- body
Z0=3.12
def lathe(prof,k=40):
    v=[];f=[]
    for z,rx,ry,y in prof:
        for j in range(k): a=2*math.pi*j/k;v.append((rx*math.cos(a),y+ry*math.sin(a),z))
    n=len(prof)
    for i in range(n-1):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    f.append(tuple(range(k))[::-1]);f.append(tuple(range((n-1)*k,n*k)));return v,f
up=.12 if EXN in('scared','cry','shock') else 0
sh=[(-.84*SX,.02,4.60+up),(.84*SX,.02,4.60+up)]
torso=lathe([(3.02,.80,.56,0),(3.2,.86,.60,0),(3.7,.84,.60,0),(4.2,.93,.58,0),(4.6,.92,.50,.02),(4.86,.55,.42,.04),(5.0,.34,.34,.05)]) if not BIG else lathe([(3.02,.95,.70,0),(3.3,1.0,.74,0),(3.8,1.18,.82,0),(4.3,1.50,.98,0),(4.7,1.52,.92,.02),(5.05,1.05,.75,.06),(5.3,.6,.55,.08)])
sl=[]
for s,q in zip(sh,(P2['A'],P2['B'])): sl.append(tube([s,q[0],q[1]],[.36*AR*(1.15 if BIG else 1),.33*AR,.29*AR*(.92 if BIG else 1)]))
hood=tube([(-.52,-.30,4.88),(-.72,.10,5.06),(-.45,.56,5.16),(0,.70,5.18),(.45,.56,5.16),(.72,.10,5.06),(.52,-.30,4.88)],[.13,.24,.32,.35,.32,.24,.13])
if ST=='hero': bodyo=blend('hoodie',[torso]+sl,HOOD,.045,9);blend('hood',[hood],HOOD,.045,5)
else:
    bodyo=blend('hoodie',[torso],HOOD,.045,7);SLV=mat('slv',C_['sleeve'],.8);blend('arms',sl+([ball((q[0]*1.02,0,q[2]+.02),(.62,.60,.60)) for q in sh] if BIG else []),SLV,.045,5)
    if BIG: blend('fur',[ball((1.30*math.cos(a),.05+1.0*math.sin(a),4.98-.14*(math.sin(a)<0)*abs(math.sin(a))+.06*math.sin(a*5)),(.36,.32,.27),16) for a in np.linspace(0,2*math.pi,15)[:-1]],mat('fur',C_['fur'],.9),.045,3)
tb=bvh(bodyo)
def front(x,z,d=.02):
    h=tb.ray_cast(V((x,-3,z)),V((0,1,0)));return (x,(h[0].y if h[0] else -.5)-d,z)
hq=1.2 if BIG else 1
add('hem',*tube([(.84*hq*math.cos(a),.60*hq*math.sin(a),3.06) for a in np.linspace(0,2*math.pi,33)],[.105*hq]*33,smoothed=False),HOODD)
pk=[front(x,z,.012) for x,z in[(-.50,3.24),(-.36,3.80),(.36,3.80),(.50,3.24)]]
def onbody(poly,r,m,n=14):
    q=[]
    for a,b in zip(poly,poly[1:]): q+=[front(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.0) for t in np.linspace(0,1,n)]
    return add('l',*tube(q,[r]*len(q),8,smoothed=False),m)
if ST=='hero': onbody([(-.52,3.18),(-.36,3.82),(.36,3.82),(.52,3.18)],.022,HOODD)
if C_.get('letter',ST=='brock'):
    onbody([(0,3.12),(0,4.85)],.035,HOODD)
    for z in(3.4,3.8,4.2,4.6): add('btn',*ball(front(.14,z,.02),(.05,.03,.05),12),WHITE)
    for a,b in(((.38,4.52),(.38,4.05)),((.38,4.52),(.60,4.46)),((.60,4.46),(.60,4.33)),((.60,4.33),(.38,4.29)),((.38,4.29),(.64,4.22)),((.64,4.22),(.64,4.09)),((.64,4.09),(.38,4.05))): onbody([a,b],.040,WHITE,6)
if BIG: add('belt',*tube([(1.06*math.cos(a),.80*math.sin(a),3.28) for a in np.linspace(0,2*math.pi,33)],[.17]*33,smoothed=False),mat('belt',C_['belt'],.5));add('buckle',*ball(front(0,3.28,.10),(.34,.14,.30),24),mat('buck','f2b632',.4))
if False:
    for s in(-1,1): onbody([(s*.20,4.72),(s*.235,4.18)],.030,LACE)
if not BIG: add('collar',*tube([(.37*math.cos(a),.05+.36*math.sin(a),4.98+.10*math.sin(a)) for a in np.linspace(0,2*math.pi,33)],[.075 if ST=='hero' else .12]*33,smoothed=False),HOODD if ST=='hero' else WHITE)
add('neck',*tube([(0,.05,4.8),(0,.05,5.6)],[.25*(2.1 if BIG else 1)]*2),SKIN)
B0,T0=ball,tube
def hand(w,d,kind,side):
    """w wrist, d direction; thumb toward the body's middle or up"""
    d=V(d).normalized();fw=V((0,-1,0));n=(fw-d*fw.dot(d));n=n.normalized() if n.length>.2 else V((0,0,1));x=d.cross(n)*(-side)
    if kind=='open': pass
    p=lambda a,b,c:tuple(V(w)+x*a*HK+d*b*HK+n*c*HK)
    hb=lambda c,r:B0(c,r*HK)
    ht=lambda P,R:T0(P,[q*HK for q in R])
    o=[hb(p(0,.26,0),.215)];o.append(ht([p(0,-.1,0),p(0,.25,0)],[.17,.2]))
    F={'open':[(-.15,-.34,.66,0),(-.055,-.13,.80,0),(.06,.10,.79,0),(.155,.32,.64,0)],'relax':[(-.14,-.17,.56,.10),(-.05,-.06,.64,.12),(.05,.05,.64,.12),(.14,.15,.57,.10)]}.get(kind)
    if F:
        for a,b,l,c in F: o.append(ht([p(a,.30,0),p((a+b)/2*1.05,(.3+l)/2+.02,c*.3),p(b,l,c)],[.082,.080,.070]))
        o.append(ht([p(.14,.12,.04),p(.32,.30,.08),p(.42,.47,.10) if kind=='open' else p(.27,.44,.16)],[.09,.085,.075]))
    else:
        if kind=='point': o.append(ht([p(.13,.32,.0),p(.14,.62,.01),p(.14,.98,.0)],[.095,.088,.074]))
        for i,a in enumerate((-.155,-.052,.052) if kind=='point' else (-.155,-.052,.052,.155)): o.append(ht([p(a,.34,-.06),p(a,.50,.04),p(a,.40,.20),p(a*.95,.24,.17)],[.078,.088,.086,.07]))
        o.append(ht([p(.17,.14,.06),p(.20,.32,.20),p(.02,.36,.27)],[.09,.085,.075]))
    blend('hand',o,SKIN if not BIG else SKIN,.022*(1 if HK<1.3 else 1.6),3)
for i,(q,k) in enumerate(zip((P2['A'],P2['B']),P2['h'])):
    e,w=np.array(q[0]),np.array(q[1]);d=(w-e)/np.linalg.norm(w-e);hand(w+d*.10,d,k,(-1,1)[i])
    a=np.cross(d,(0,1,0));a/=np.linalg.norm(a);b=np.cross(d,a);c=w+d*.02;add('cuff',*tube([c-d*(.12 if BIG else 0)+.265*AR*(.95 if BIG else 1)*(math.cos(t)*a+math.sin(t)*b) for t in np.linspace(0,2*math.pi,25)],[.085*(2.0 if BIG else 1)]*25,smoothed=False),HOODD)
# ---- legs

LG=P2['L'];LK=1.35 if BIG else 1
blend('pants',[tube([(sg*.36,0,3.15),l[0],l[1]],[.43*LK,.34*LK,.27*LK]) for sg,l in zip((-1,1),LG)]+[ball((0,0,3.12),(.76,.52,.36))],PANT,.05,6)
for sg,l in zip((-1,1),LG):
    k_,a_=np.array(l[0]),np.array(l[1]);d=(a_-k_)/np.linalg.norm(a_-k_);a=np.cross(d,(1,0,0));a/=np.linalg.norm(a);b=np.cross(d,a)
    add('pc',*tube([a_+.29*(math.cos(t)*a+math.sin(t)*b) for t in np.linspace(0,2*math.pi,25)],[.10]*25,smoothed=False),CUFF)
    g=bpy.data.objects.new('ft',None);COL.objects.link(g);g.parent=ROOT;R=Matrix.Rotation(math.radians(l[2]),4,'X')@Matrix.Rotation(sg*.15,4,'Z');g.matrix_local=Matrix.Translation(V(a_))@R@Matrix.Translation((0,0,-.52))
    blend('shoe',[ball((0,.05,.36),(.30,.36,.30)),ball((0,-.42,.26),(.31,.42,.21)),ball((0,.10,.22),(.30,.40,.18))],SHOE,.03,5,g)
    blend('sole',[ball((0,-.42,.10),(.345,.47,.10)),ball((0,.08,.10),(.33,.43,.10))],SOLE,.025,3,g)
# ---- head (own empty, so the head can tilt)
HP=bpy.data.objects.new('head',None);COL.objects.link(HP);HP.parent=ROOT;HP.location=(0,-.10,HEADZ);hw,hh=E.get('hs',(1,1));HP.scale=(HS*hw,HS*hw,HS*hh);rx,ry,rz=E['head'];HP.rotation_euler=HEADROT if HEADROT else (math.radians(-rx*.9),math.radians(rz),math.radians(ry))
def H(n,g,m): return add(n,*g,m,parent=HP)
hx,hy,hz=1.0,.94,.98
jaw=lambda p:(p[0]*(1-.10*max(0,-p[2])),p[1],p[2])
v,f=ball((0,0,0),(hx,hy,hz),64);SCULPT=[([jaw(p) for p in v],f)]
def sf(x,z,d=0):
    q=max(.02,1-(x/(hx*(1-.10*max(0,-z))))**2-(z/hz)**2);p=np.array((x,-hy*math.sqrt(q),z));n=np.array((x/hx**2,p[1]/hy**2,z/hz**2));return p+n/np.linalg.norm(n)*d
def cols(X,top,bot,d,m,k=10,dome=0):
    v=[];f=[];n=len(X)
    for i,(x,t,b) in enumerate(zip(X,top,bot)):
        for j in range(k+1): u=j/k;v.append(sf(x,b+(t-b)*u,d+dome*max(0,1-(2*i/(n-1)-1)**2)*4*u*(1-u)))
    for i in range(n-1):
        for j in range(k): a=i*(k+1)+j;f.append((a,a+k+1,a+k+2,a+1))
    return H('p',(v,f),m)
def line(pts,r,m,d=.012,taper=False):
    q=spl(pts,10);n=len(q);R=[r*(1-(.55*abs(2*i/(n-1)-1)**2.5 if taper else 0)) for i in range(n)];return H('ln',tube([sf(x,z,d) for x,z in q],R,10,smoothed=False),m)
for s in(-1,1): SCULPT.append(ball((s*1.0,.10,-.14),(.17,.12,.23)));H('earin',ball((s*1.09,.0,-.14),(.07,.07,.12),16),NOSE)
SCULPT.append(ball(tuple(sf(0,-.33,.02)),(.095,.10,.08),24))
EX0,EZ=.37,-.13;es=E.get('es',1)
def shell(P,lo,hi,k0,k1,m=22,n=12):
    """closed eyelid between elevation curves lo(az) and hi(az)"""
    v=[];f=[];az=np.linspace(-1.75,1.75,m)
    for a in az:
        for j in range(n): v.append(P(a,lo(a)+(hi(a)-lo(a))*j/(n-1),k1))
        for j in range(n-1,-1,-1): v.append(P(a,lo(a)+(hi(a)-lo(a))*j/(n-1),k0))
    R=2*n
    for i in range(m-1):
        for j in range(R): f.append((i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j))
    f.append(tuple(range(R))[::-1]);f.append(tuple(range((m-1)*R,m*R)));return v,f
for i,s in enumerate((-1,1)):
    cx=s*EX0;bl,bt,bb=E['brow'][i];bz=EZ+.37+bl;bean=FS=='B';R=np.array((.265,.23,.30))*(1+(es-1)*.8)
    if bean: R=np.array((.165,.14,.235))*(1+(es-1)*1.4)
    p0=sf(cx,EZ,0);n=p0/np.array((hx**2,hy**2,hz**2));n/=np.linalg.norm(n);Fw=n*.55+np.array((0,-1,0))*.45;Fw/=np.linalg.norm(Fw);Xw=np.cross((0,0,1),Fw);Xw/=np.linalg.norm(Xw);Zw=np.cross(Fw,Xw);C0=p0-Fw*(R[1]-(.05 if bean or E.get('shut') else .095))
    PT=lambda az,el,k=1,C0=C0,R=R,Fw=Fw,Xw=Xw,Zw=Zw:C0+k*(R[0]*math.cos(el)*math.sin(az)*Xw+R[1]*math.cos(el)*math.cos(az)*Fw+R[2]*math.sin(el)*Zw)
    if Xw[0]<0: pass
    v,f=ball((0,0,0),1,40);EB=([C0+R[0]*p[0]*Xw-R[1]*p[1]*Fw+R[2]*p[2]*Zw for p in v],f)
    if E.get('shut'): SCULPT.append(EB)
    else: H('eyeball',EB,PUP if bean else EYE)
    sh=E.get('shut')
    if sh: g=1 if sh=='up' else -1;lu=ll=lambda a,g=g:g*(.42*math.cos(min(1.57,abs(a)))-.16)
    else:
        o,b_,t=E['eye'][i];lu=lambda a,o=o,t=t,s=s:min(1.45,(math.asin(min(1,o))*.92 if o<.98 else 1.25)*(.35+.65*math.cos(min(1.57,abs(a)*.8)))+t*1.0*math.sin(a)*s)
        ll=lambda a,b_=b_,t=t,s=s:max(-1.45,min(lu(a)-.03,-(math.asin(min(1,b_))*.88 if b_<.98 else 1.2)*(.35+.65*math.cos(min(1.57,abs(a)*.8)))+t*.35*math.sin(a)*s))
    SCULPT.append(shell(PT,lu,lambda a:1.57,.96,1.13));SCULPT.append(shell(PT,lambda a:-1.57,ll,.96,1.03))
    A_=np.linspace(-1.12,1.12,26)
    if sh or E['eye'][i][0]<.98: H('lash',tube([PT(a,lu(a),1.115) for a in A_],[(.036 if sh else .026 if o<.98 else .016)*(1-.6*abs(a/1.12)**3) for a in A_],10,smoothed=False),INK)
    if not sh:
        lx,lz=E['look'];ay=lx*3.0-(0 if bean else s*.06);mid=(lu(0)+ll(0))/2;ez=mid*.55+lz;rad={'A':.62,'C':.86}.get(FS,.6)*(E['pup']**.55)
        def cap(az0,el0,r,m,k,ry=1.0):
            v=[];f=[];K=30
            for q in range(8):
                for j in range(K): a=az0+r*q/7*math.cos(2*math.pi*j/K);e=el0+r*ry*q/7*math.sin(2*math.pi*j/K);v.append(PT(a,e,k))
            for q in range(7):
                for j in range(K): f.append((q*K+j,(q+1)*K+j,(q+1)*K+(j+1)%K,q*K+(j+1)%K))
            H('cap',(v,f),m)
        if not bean:
            cap(ay,ez,rad,INK,1.012);cap(ay,ez,rad*.90,IRIS,1.017);
            if FS=='C': cap(ay,ez-rad*.36,rad*.50,mat('ir2','c47a3a',.6),1.020,.62)
            cap(ay,ez,rad*.56,PUP,1.024)
        q=rad if not bean else .55;cap(ay-q*.34 if not bean else -.30,(ez if not bean else .15)+q*.40,q*(.27 if not bean else .42),GL,1.030);cap(ay+q*.36 if not bean else .22,(ez if not bean else -.2)-q*.36,q*.12,GL,1.030)
    q=[(cx+u*.27,bz+bt*u*s*.27+bb*(1-u*u)) for u in(-1,-.5,0,.5,1)];BR=spl(q,8);n=len(BR);H('brow',tube([sf(x,z,.035+.13*max(0,min(1,(z-.42)/.2))) for x,z in BR],[.066*(1-.45*(abs(2*k/(n-1)-1))**3)*(1) for k in range(n)],12,.75,False),HAIR)
if E.get('gather'):
    for k,z in((0,.30),(1,.37)): line([(-.09,EZ+z),(0,EZ+z+.03),(.09,EZ+z)],.012,LIP,.004,True)
if E.get('vein'):
    for a in([(.52,.52),(.60,.58),(.57,.68)],[(.72,.50),(.68,.58),(.76,.62)]): line(a,.020,mat('v','c0392b',.5),.01)
# mouths: (centre x, z, half width, top curve, bottom curve, upper teeth, lower teeth, tongue)
# mouth: centre x, z, half width, top curve, bottom curve, upper teeth, lower teeth, tongue (shares of the opening)
M={'blow':(0,-.55,.085,'O',.08,.05,0,0),'talk':(0,-.54,.17,[.0,.04,.05,.04,.0],[-.02,-.10,-.13,-.10,-.02],.36,0,.40),'clench2':(0,-.55,.23,[-.02,.055,.06,.055,-.02],[-.05,-.075,-.08,-.075,-.05],.50,.49,0),'smile':(.02,-.52,.235,[.055,.0,-.02,.0,.055],[.045,-.055,-.085,-.055,.045],.99,0,0),
 'happy':(.01,-.50,.29,[.06,.01,-.005,.01,.06],[.05,-.13,-.19,-.13,.05],.46,0,.44),
 'grin':(.09,-.52,.28,[-.03,-.02,.0,.05,.13],[-.05,-.12,-.155,-.09,.11],.99,0,0),
 'laugh':(0,-.44,.34,[.07,.02,.0,.02,.07],[.06,-.17,-.26,-.17,.06],.40,0,.46),
 'roar2':(0,-.50,.34,[.02,.10,.12,.10,.02],[-.02,-.20,-.27,-.20,-.02],.30,.0,.40),
 'roar':(0,-.55,.29,[-.07,.075,.09,.075,-.07],[-.10,-.135,-.12,-.135,-.10],.50,.49,0),
 'clench':(.01,-.55,.20,[-.075,.035,.055,.035,-.075],[-.10,-.125,-.11,-.125,-.10],.34,0,.40),
 'drop':(0,-.58,.125,'O',.135,.20,0,.42),
 'sob':(.0,-.56,.27,[-.09,.05,.08,.05,-.09],[-.11,-.14,-.12,-.14,-.11],.36,0,.42)}
def sy(x,z,d=0): p=sf(x,z,0);return p+np.array((0,-d,0)) # straight into the head, whatever the slope of the chin
k=E['mouth']
if k in M:
    mx,mz,w,t,b,ut,lt,tg=M[k];X=np.sin(np.linspace(-1,1,45)*math.pi/2);cu=lambda c:np.interp(X,*spl(list(zip(np.linspace(-1,1,5),c)),16).T);T,B=(np.sqrt(np.maximum(0,1-X**2))*b,-np.sqrt(np.maximum(0,1-X**2))*b*1.25) if t=='O' else (cu(t),cu(b));B=np.minimum(B,T-.004)
    X_=mx+X*w;T_,B_=mz+T,mz+np.minimum(B,T-.012);k_=8;m_=len(X)
    def vol(d0,d1,gx=1):
        v=[];f=[];o=list(zip(X_,T_))+list(zip(X_[::-1],B_[::-1]));cxm,czm=mx,float(np.mean((T_+B_)/2));N=len(o)
        for d in np.linspace(d0,d1,8): v+=[sy(cxm+(x-cxm)*gx,czm+(z-czm)*gx,d) for x,z in o]
        for q in range(7):
            for j in range(N): f.append((q*N+j,q*N+(j+1)%N,(q+1)*N+(j+1)%N,(q+1)*N+j))
        return v,f,N
    v,f,N=vol(.30,-.36);f+=[tuple(range(N))[::-1],tuple(range(7*N,8*N))];CUT=add('cut',v,f,MOUTH,False,HP);CUT.hide_render=True
    v,f,N=vol(-.03,-.40,1.0);f+=[tuple(range(7*N,8*N))];H('inside',(v,f),MOUTH)
    def solid(o,t): q=o.modifiers.new('s','SOLIDIFY');q.thickness=t;q.offset=0;z=o.modifiers.new('b','BEVEL');z.width=.012;z.segments=2
    D=(T-B).max()
    def teeth(top,bot):
        v=[];f=[];e_=.70 if k in('laugh','happy') else .62 if k=='sob' else .93;XX=np.linspace(-e_,e_,45);tp=np.interp(XX,X,top);bt=np.interp(XX,X,bot)
        for x,t_,b_ in zip(XX,tp,bt):
            for j in range(9): z=b_+(t_-b_)*j/8;v.append(sy(mx+x*w,z,-.095-.07*x*x))
        for i in range(44):
            for j in range(8): a=i*9+j;f.append((a,a+9,a+10,a+1))
        solid(H('teeth',(v,f),TOOTH),.05)
    if ut: teeth(T_-.014,np.minimum(T_-.018,T_-ut*(T-B) if ut<.9 and lt else T_-ut*D if ut<.9 else B_+.014))
    if lt: teeth(np.minimum(T_-ut*(T-B)-.050,T_-.02),np.minimum(B_+.014,T_-.022))
    if tg: c=sy(mx,mz+B.min()+tg*D*.34,-.20);H('tongue',ball(tuple(c),(w*.62,.15,tg*D*.62),32),TON)
else: line({'frown':[(-.15,-.64),(-.06,-.585),(.05,-.585),(.14,-.65)],'flat':[(-.14,-.60),(0,-.605),(.15,-.585)],'rest':[(-.15,-.55),(-.05,-.575),(.05,-.575),(.15,-.55)],'smirk':[(-.12,-.55),(.05,-.55),(.20,-.49),(.31,-.40)],'line':[(-.17,-.61),(0,-.59),(.17,-.61)],'skew':[(-.10,-.64),(.04,-.60),(.18,-.61),(.33,-.52)]}[k],.021,LIPD,.004,True)
vv=[];ff=[]
for a,b in SCULPT: o=len(vv);vv+=list(a);ff+=[tuple(i+o for i in q) for q in b]
SK_=H('skull',(vv,ff),SKIN)
def rm(vs): q=SK_.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=vs;q.use_smooth_shade=True
rm(.017)
z=SK_.modifiers.new('s0','SMOOTH');z.iterations=5;z.factor=.5
if E['mouth'] in M and SK_.get('ol'):
    SO_=SK_.copy();SO_.data=SK_.data.copy();SO_.name='skullo';SO_['ol']=SK_['ol'];SK_['ol']=0;bpy.context.scene.collection.objects.link(SO_);SO_.data.materials.clear();CL_=bpy.data.materials.get('CLEAR_')
    if not CL_: CL_=bpy.data.materials.new('CLEAR_');CL_.use_nodes=True;tt=CL_.node_tree;tt.nodes.clear();a_=tt.nodes.new('ShaderNodeBsdfTransparent');b_=tt.nodes.new('ShaderNodeOutputMaterial');tt.links.new(a_.outputs[0],b_.inputs[0])
    SO_.data.materials.append(CL_)
if E['mouth'] in M: z=SK_.modifiers.new('c','BOOLEAN');z.operation='DIFFERENCE';z.object=CUT;z.solver='EXACT';rm(.015);z=SK_.modifiers.new('s','SMOOTH');z.iterations=5;z.factor=.5
def drop(x,z,r,d=.05): p=sf(x,z,d);H('drop',([(q[0],q[1],q[2]) for q in [(p[0]+a[0]*(1 if a[2]<0 else max(.02,1-a[2]/(2.0*r))),p[1]+a[1],p[2]+a[2]*(1 if a[2]<0 else 2.0)) for a in ball((0,0,0),r,24)[0]]],ball((0,0,0),r,24)[1]),TEAR)
if E.get('sweat'): drop(-.78,.26,.085);drop(.80,.05,.06)
if E.get('tears'):
    for s in(-1,1):
        drop(s*.43,-.30,.055,.02);drop(s*.56,-.52,.080,.025)
if E.get('onetear',0): drop(.50,-.50,.062,.02)
if E.get('tearlet'): drop(-.70,-.06,.055);drop(.70,-.06,.055)
# ---- hair: cap + clumps melted together, the white streak on top
def dirp(az,el,r=1): a,e=math.radians(az),math.radians(el);return np.array((r*hx*math.cos(e)*math.sin(a),-r*hy*math.cos(e)*math.cos(a),r*hz*math.sin(e)))
cap=[];v,f=ball((0,.03,.03),(1.075,1.02,1.06),64)
def hl(x,y,z): a=math.degrees(math.atan2(x,-y));a=abs(a);return .72 if a<48 else .72-(a-48)/30*.78 if a<78 else -.06-(a-78)/50*.55 if a<128 else -.62
v2=[p if p[2]>hl(*p) else tuple(np.array(p)*(.90 if p[2]>hl(*p)-.16 else .45)) for p in v];cap=[(v2,f)]
def clump(az,el,az2,el2,l,r,lift=.25,bend=0):
    a=dirp(az,el,1.0);b=dirp((az+az2)/2,(el+el2)/2,1.12+lift*.55);c=dirp(az2,el2,1.06+l);return tube([a*.9,a*1.05+(b-a)*.35,b,c],[r*.9,r*1.05,r*.72,.015],14,.62)
if ST=="hero":
    C=[ # az el -> az2 el2 length radius lift: crown swept up and to screen right, back spikes, sides, fringe
     (140,60,150,40,.40,.38,.3),(180,60,180,38,.42,.40,.3),(-140,60,-150,40,.40,.38,.3),(150,20,155,-6,.30,.36,.2),(-150,20,-155,-6,.30,.36,.2),(180,15,180,-14,.30,.38,.2),(-120,55,-130,38,.4,.36,.3),(110,55,118,36,.4,.36,.3)]
    def F(p,r,d=(.02,.13,.17,.03)): return tube([sf(x,z,e) for (x,z),e in zip(p,d)],r,14,.6)
    T=[([(-.75,0,.55),(-.45,-.1,1.10),(.25,-.15,1.38),(1.0,-.1,1.58)],[.42,.46,.38,.02]),([(-.5,.4,.6),(-.1,.4,1.22),(.6,.35,1.30),(1.32,.2,.98)],[.45,.48,.38,.02]),([(.1,-.35,.8),(.6,-.3,1.06),(1.02,-.15,.92),(1.30,-.05,.55)],[.36,.36,.27,.02]),
     ([(-.2,.1,.85),(-.75,.1,1.02),(-1.2,.1,1.26)],[.42,.35,.02]),([(-.5,.1,.6),(-1.0,.1,.66),(-1.45,.12,.70)],[.40,.30,.02]),([(-.7,.25,.3),(-1.04,.25,.12),(-1.22,.25,-.25)],[.32,.25,.02]),([(.7,.25,.4),(1.03,.25,.2),(1.2,.25,-.2)],[.32,.25,.02])]
    R4=[.26,.27,.20,.015]
    FR=[F([(-.05,.93),(-.30,.80),(-.50,.74),(-.68,.52)],R4),F([(.0,.93),(-.10,.80),(-.22,.76),(-.30,.62)],R4),F([(.25,.90),(.45,.78),(.58,.74),(.72,.52)],R4),F([(-.52,.76),(-.74,.52),(-.86,.24),(-.86,-.06)],[.2,.2,.15,.015],(.02,.1,.1,.05)),F([(.52,.76),(.74,.52),(.86,.24),(.86,-.06)],[.2,.2,.15,.015],(.02,.1,.1,.05))]
    blend('hair',cap+[clump(*c) for c in C]+[tube(p,q,16,.8) for p,q in T]+FR,HAIR,.030,5,HP)
    blend('streak',[tube([(-.12,-.50,.98),(.18,-.50,1.28),(.62,-.40,1.52),(1.06,-.2,1.70)],[.17,.22,.18,.015],16,.8),F([(.08,.95),(.16,.82),(.22,.76),(.18,.60)],[.17,.24,.18,.015],(.10,.20,.21,.05))],WHITE,.026,4,HP)

HAIRS=C_.get('hairs',ST)
if HAIRS=='brock':
    T=[tube([(x*.8,y,.70),(x,y-.05,1.10),(x*1.08,y-.12,1.36+.10*math.cos(x*5))],[.30,.27,.05],14,.9) for x in(-.62,-.32,0,.32,.62) for y in(-.42,0,.42)]
    blend('hair',cap+T+[tube([sf(x,.60,.02),sf(x*1.02,.80,.12),sf(x*1.04,.98,.22)],[.10,.19,.20],12,.8) for x in(-.60,-.36,-.12,.12,.36,.60)],HAIR,.032,3,HP)
if ST=='krag':
    B=[]
    for a in np.linspace(-1.25,1.25,11):
        x=math.sin(a)*.86;z0=-.42-.36*math.cos(a);q=sf(x*.98,z0+.02,-.02);B.append(tube([q,q+np.array((x*.10,-.10,-.20)),q+np.array((x*.16,-.04,-.52-.22*math.cos(a)))],[.24,.22,.03],12,.9))
    for sg in(-1,1): B.append(tube([sf(sg*.86,.10,-.02),sf(sg*.90,-.18,.03),sf(sg*.80,-.45,.03)],[.10,.14,.18],10,.8));B.append(tube([sf(sg*.04,-.40,.03),sf(sg*.20,-.41,.06),sf(sg*.42,-.52,.03)],[.07,.10,.03],10,.8))
    blend('beard',B,HAIR,.032,2,HP)
    blend('hair',[tube([(0,-.80,.62),(0,-.62,1.12),(0,-.10,1.42),(0,.55,1.30),(0,.98,.80),(0,1.10,.25)],[.10,.26,.32,.32,.28,.06],14,1.1)],HAIR,.03,2,HP)
    line([(.20,.52),(.32,.22),(.44,-.14),(.52,-.36)],.030,mat('scar','e9b49a',.5),.02)

if HAIRS=='long':
    T=[tube([sf(sg*.70,.55,.02),(sg*1.12,.10,.05),(sg*1.10,.22,-.75),(sg*.86,.10,-1.35)],[.26,.36,.34,.05],14,.8) for sg in(-1,1)]+[tube([(x,.55,.6),(x*1.2,.98,.0),(x*1.15,.85,-.9),(x,.6,-1.45)],[.45,.45,.40,.08],14,.9) for x in(-.5,0,.5)]
    FR=[tube([sf(.10,.93,.02),sf(-.28,.82,.13),sf(-.62,.60,.13),sf(-.86,.18,.04)],[.18,.24,.20,.05],14,.6),tube([sf(.10,.93,.02),sf(.40,.80,.13),sf(.70,.52,.13),sf(.88,.10,.04)],[.18,.24,.20,.05],14,.6)]
    blend('hair',cap+T+FR,HAIR,.032,5,HP)
    blend('streak',[tube([sf(.12,.95,.05),sf(.34,.84,.20),sf(.62,.60,.20),sf(.80,.24,.10)],[.05,.10,.09,.015],14,.6)],WHITE,.024,3,HP)
if HAIRS=='short': blend('hair',cap+[tube([sf(x,.62,.02),sf(x*1.05,.84,.10),sf(x*1.02,.98,.12)],[.12,.20,.20],12,.8) for x in(-.55,-.2,.2,.55)],HAIR,.034,4,HP)
if C_.get('stache'): blend('st',[tube([sf(sg*.03,-.42,.04),sf(sg*.18,-.43,.07),sf(sg*.36,-.50,.03)],[.07,.09,.03],10,.8) for sg in(-1,1)],HAIR,.03,2,HP)
if C_.get('tie'):
    add('tie',*tube([front(0,4.85,.05),front(0,4.4,.06),front(0,3.7,.06),front(0,3.5,.05)],[.06,.10,.15,.03],10,.4),mat('tiem','c0392b',.5))
if C_.get('cast'):
    e,w=np.array(P2['A'][0]),np.array(P2['A'][1]);add('gyp',*tube([tuple(e*.55+w*.45),tuple(w*1.0+(w-e)*.16)],[.37,.35],18,smoothed=False),WHITE)
if C_.get('mask'):
    ms=mat('msk','ffe3c4',.5);v,f=ball((0,0,0),1,32);H('mask',([ (p[0]*1.06,-.93+p[1]*.16,-.10+p[2]*.98) for p in v],f),ms)
    for sg in(-1,1): H('mey',ball((sg*.36,-1.09,-.05),(.15,.04,.20),20),INK)
    H('mm',tube([(-.25,-1.10,-.48),(0,-1.11,-.56),(.25,-1.10,-.48)],[.03]*3,8),INK)
    blend('mh',[tube([(x*.8,-.98,.45),(x,-1.0,.85),(x*1.1,-.95,1.15)],[.22,.24,.03],10,.5) for x in(-.75,-.38,0,.38,.75)],mat('mhr','d9581f',.5),.03,2,HP)
