import bpy,sys,os,math,random,numpy as np,time
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
SRC=compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hero_src.py')).read(),'hero_src','exec')
G=dict(L=(-.5,-.6,.7),L2=(.7,.6,.3),SH=(.42,.36,.62),KEY=(1,1,1),RIM=(1,.62,.25),RIMK=.0,OUT=.045)
FLAT={'eye','iris','ir2','pup','gl','ink','mouth','tooth','tongue','tear','lip','lipd','streakx'}
def lin(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))
def reset(w,h,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    S.render.engine='CYCLES';S.cycles.samples=samples;S.cycles.use_denoising=False;S.cycles.max_bounces=2;S.cycles.transparent_max_bounces=32
    S.render.resolution_x=w;S.render.resolution_y=h;S.view_settings.view_transform='Standard';S.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    global INKM;INKM=None
def flat(n,rgb,alpha=1):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1);o=t.nodes.new('ShaderNodeOutputMaterial')
    if alpha<1:
        x=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');x.inputs[0].default_value=alpha;t.links.new(tr.outputs[0],x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
    else: t.links.new(e.outputs[0],o.inputs[0])
    return m
def ink():
    global INKM
    if INKM: return INKM
    m=bpy.data.materials.new('INK_');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new
    e=N('ShaderNodeEmission');e.inputs[0].default_value=(.012,.008,.02,1);tr=N('ShaderNodeBsdfTransparent');g=N('ShaderNodeNewGeometry');x=N('ShaderNodeMixShader');o=N('ShaderNodeOutputMaterial')
    t.links.new(g.outputs['Backfacing'],x.inputs[0]);t.links.new(e.outputs[0],x.inputs[1]);t.links.new(tr.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);INKM=m;return m
def TOONMAT(n,h,rough=.5,sss=0,sheen=0,bump=0,scale=60,coat=0,emit=0,shadow=True,L=None):
    if G.get('MONO'): q=lin(h);y=.35+.65*(.3*q[0]+.6*q[1]+.1*q[2])**.6;m0=lin(G['MONO']);h=None;c=tuple(min(1,a*y*1.15) for a in m0)
    else: c=lin(h)
    if n in FLAT: 
        k=1 if n in('gl',) else .97
        return flat(n,tuple(x*k*y for x,y in zip(c,G['KEY'])))
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;K=t.links.new
    g=N('ShaderNodeNewGeometry')
    def dot(l,th):
        d=N('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=V(l).normalized();K(g.outputs['Normal'],d.inputs[0]);q=N('ShaderNodeMath');q.operation='GREATER_THAN';q.inputs[1].default_value=th;K(d.outputs['Value'],q.inputs[0]);return q
    li=dot(L or G['L'],.12);out=li.outputs[0]
    if shadow:
        a=N('ShaderNodeVectorMath');a.operation='SCALE';a.inputs[3].default_value=.13;K(g.outputs['Normal'],a.inputs[0]);b=N('ShaderNodeVectorMath');K(g.outputs['Position'],b.inputs[0]);K(a.outputs[0],b.inputs[1])
        r=N('ShaderNodeRaycast');r.inputs['Direction'].default_value=V(L or G['L']).normalized();r.inputs['Length'].default_value=9;K(b.outputs[0],r.inputs['Position'])
        s=N('ShaderNodeMath');s.operation='SUBTRACT';s.use_clamp=True;K(out,s.inputs[0]);K(r.outputs[0],s.inputs[1]);out=s.outputs[0]
    mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*[x*y for x,y in zip(c,G['SH'])],1);mx.inputs[7].default_value=(*[x*y for x,y in zip(c,G['KEY'])],1);K(out,mx.inputs[0]);col=mx.outputs[2]
    if G['RIMK']:
        rr=dot(G['L2'],G['RIMK']);m2=N('ShaderNodeMix');m2.data_type='RGBA';K(rr.outputs[0],m2.inputs[0]);K(col,m2.inputs[6]);m2.inputs[7].default_value=(*[min(1.0,.45*a+.55*(.35+b)*a) for a,b in zip(G['RIM'],c)],1);col=m2.outputs[2]
    e=N('ShaderNodeEmission');K(col,e.inputs[0]);o=N('ShaderNodeOutputMaterial');K(e.outputs[0],o.inputs[0]);return m
NOLINE={'nose','eyeball','cap','lash','inside','teeth','tongue','ln','brow','cut','p','l','lc','earin','streak','flat'}
def outline(o,n,k=1):
    if n in NOLINE: return
    o['ol']=k*(.4 if n=='drop' else 1)
def finish_outlines():
    for o in bpy.data.objects:
        if o.type=='MESH' and o.get('ol'):
            sc=o.matrix_world.to_scale();q=o.modifiers.new('ol','SOLIDIFY');q.thickness=G['OUT']*o['ol']/max(.05,sum(sc)/3);q.offset=1;q.use_flip_normals=True;q.use_rim=False;o.data.materials.append(ink());q.material_offset=len(o.data.materials)-1
def ik(hip,foot,l1=1.42,l2=1.36,pole=(0,-1,0)):
    a,b=np.array(hip,float),np.array(foot,float);d=b-a;D=min(np.linalg.norm(d),(l1+l2)*.995);u=d/np.linalg.norm(d);b=a+u*D;x=(l1*l1-l2*l2+D*D)/(2*D);h=math.sqrt(max(0,l1*l1-x*x));p=np.array(pole,float);p-=u*p.dot(u);p/=np.linalg.norm(p)+1e-9;return a+u*x+p*h,b
HERO=dict(skin='efb088',nose='e08a66',hair='2a2136',streak='fff2dc',hood='2450e6',hoodd='183aa8',pants='343850',cuff='4d5370',shoe='ff6a10')
KID=dict(skin='c98a5e',nose='b26c48',hair='5a2f1c',streak='5a2f1c',hood='ffc93c',hoodd='e09a1c',pants='7bc6c0',cuff='5aa8a4',shoe='ffffff')
def person(pose,ex,loc=(0,0,0),rot=(0,0,0),scale=1,cols=HERO,hs=.97,headz=6.02,headrot=None):
    """pose: A,B arms [(elbow),(wrist)], h hands, L legs [(knee),(ankle),pitch] in body space (front is -y)"""
    R=bpy.data.objects.new('root',None);bpy.context.scene.collection.objects.link(R);R.location=loc;R.rotation_euler=[math.radians(a) for a in rot];R.scale=(scale,)*3
    ns=dict(TOONMAT=TOONMAT,outline=outline,ROOT=R,POSE=pose,EXN=ex,POSEN='x',C_=cols,HS=hs,HEADZ=headz,HEADROT=[math.radians(a) for a in headrot] if headrot else None);exec(SRC,ns);return R
def leg(side,foot,pitch=0,pole=(0,-1,0)): k,a=ik((side*.36,0,3.15),foot,pole=pole);return (tuple(k),tuple(a),pitch)
def mesh(n,v,f,m,ol=1,smooth=False,loc=(0,0,0),rot=(0,0,0)):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(p) for p in v],[],f);me.update();me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=[math.radians(a) for a in rot]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if ol: o['ol']=ol
    return o
def box(c,s,m,rot=(0,0,0),ol=1):
    x,y,z=[a/2 for a in s];v=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];return mesh('box',v,f,m,ol,False,c,rot)
def camera(pos,to,lens=35,roll=0):
    d=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',d);bpy.context.scene.collection.objects.link(o);o.location=pos;q=(V(to)-V(pos)).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion();o.rotation_mode='QUATERNION';o.rotation_quaternion=q;d.lens=lens;d.clip_start=.05;bpy.context.scene.camera=o;return o
FLM=None
def flame(pos,h,w,cam,seed=0,dark=False):
    """layered drawn flame that faces the camera"""
    rnd=random.Random(seed);cp=V(cam);p=V(pos);f=(cp-p);f.z=0;f.normalize();r=V((-f.y,f.x,0))
    tips=[(-.8,.45+rnd.random()*.2),(-.32,.72+rnd.random()*.2),(.1+rnd.random()*.1,1.0),(.52,.62+rnd.random()*.2),(.88,.35+rnd.random()*.2)]
    for k,(sc,c) in enumerate(((1,(.86,.085,.02)),(.76,(1,.30,.02)),(.50,(1,.66,.08)),(.26,(1,.95,.55)))):
        pts=[(-1*sc,0)]
        for i,(x,y) in enumerate(tips):
            pts+= [((x+(.18*math.sin(seed+i)))*sc,y*sc)]
            if i<4: xm=(x+tips[i+1][0])/2;pts.append((xm*sc,min(y,tips[i+1][1])*sc*(.45+.2*rnd.random())))
        pts.append((1*sc,0));sm=[]
        for i in range(len(pts)-1): # curl each tongue
            a,b=np.array(pts[i]),np.array(pts[i+1]);n=8;up=b[1]>a[1]
            for t in np.linspace(0,1,n,endpoint=False): sm.append((a[0]+(b[0]-a[0])*(t**(1.9 if up else .55)),a[1]+(b[1]-a[1])*t))
        sm.append(pts[-1]);base=[(math.cos(a)*sc,-.16*math.sin(a)*sc) for a in np.linspace(0,math.pi,12)][1:-1]
        P=sm+base;vs=[p+r*(x*w/2)+V((0,0,y*h))+f*(.03*(k+1)) for x,y in P];mm=flat('fl%d'%k,c);c0=p+V((0,0,h*sc*.12))+f*(.03*(k+1));n=len(vs);mesh('flat',vs+[c0],[(i,(i+1)%n,n) for i in range(n)],mm,0)
def puff(c,r,h,seed=0,n=7):
    rnd=random.Random(seed);m=TOONMAT('puff',h,shadow=False)
    for i in range(n):
        a=rnd.random()*6.28;q=(c[0]+r*.8*math.cos(a)*rnd.random(),c[1]+r*.8*math.sin(a)*rnd.random(),c[2]+r*.7*(rnd.random()-.4));R=r*(.45+.4*rnd.random());v=[];f=[]
        for u in range(13):
            for w in range(24): v.append((R*math.sin(math.pi*u/12)*math.cos(w*math.pi/12),R*math.sin(math.pi*u/12)*math.sin(w*math.pi/12),R*math.cos(math.pi*u/12)))
        for u in range(12):
            for w in range(24): f.append((u*24+w,(u+1)*24+w,(u+1)*24+(w+1)%24,u*24+(w+1)%24))
        mesh('puff',v,f,m,1,True,q)
def shard(c,s,m,seed):
    r=random.Random(seed);return box(c,(s*(.15+.1*r.random()),s*.12,s*(.7+.6*r.random())),m,(r.random()*360,r.random()*360,r.random()*360))
def render(out):
    bpy.context.view_layer.update();finish_outlines();bpy.context.scene.render.filepath=out;bpy.context.scene.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
def bg(rgb):
    W=bpy.data.worlds.new('w');bpy.context.scene.world=W;W.use_nodes=True;n=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');n.inputs[0].default_value=(*rgb,1)

BROCK=dict(style='brock',skin='f6c9a4',nose='e59a7c',hair='d9581f',streak='ffffff',hood='d8262f',hoodd='941521',sleeve='fff1dc',pants='3d4663',cuff='59638a',shoe='ffffff',arm=1.12,sx=1.08)
KRAG=dict(style='krag',skin='b9714d',nose='96502f',hair='2b1c22',streak='ffffff',hood='4a2f52',hoodd='2a1a35',sleeve='b9714d',fur='c9b08a',belt='2a1a1f',pants='3a3140',cuff='5a4a5c',shoe='2a2028',arm=1.75,sx=1.75,hand=1.9)

HERO=dict(HERO);KIDH=dict(HERO,arm=1.0)
MOM=dict(style='mom',hairs='long',skin='efb088',nose='e08a66',hair='2a2136',streak='fff2dc',hood='3f8f86',hoodd='2b6a64',sleeve='3f8f86',pants='4a3f5e',cuff='6a5d80',shoe='c9705a',sx=.92,arm=.88)
MOMC=dict(MOM,cast=1)
DAD=dict(style='dad',hairs='short',stache=1,tie=1,skin='f0bd94',nose='dd9470',hair='b5481c',streak='ffffff',hood='454b66',hoodd='2e3350',sleeve='454b66',pants='2e3350',cuff='2e3350',shoe='3a2a22',arm=1.15,sx=1.22)
BOY=dict(style='boy',hairs='short',letter=1,mask=1,skin='c98a5e',nose='b26c48',hair='3a2418',streak='ffffff',hood='d8262f',hoodd='941521',sleeve='fff1dc',pants='3d4663',cuff='59638a',shoe='ffffff')
def STU(i):
    H=['3a2418','c9973f','181420','8a3f22','5a3322'];S=['f0bd94','c98a5e','8f5a3c','e6a57c','f6c9a4'];C=['7b4fa8','3f8fae','c97b3f','4d7f6a','b8487a']
    return dict(style='stu',hairs='long' if i%2 else 'short',skin=S[i%5],nose=S[(i+1)%5],hair=H[i%5],streak=H[i%5],hood=C[i%5],hoodd=C[(i+2)%5],sleeve=C[i%5],pants='3d4663',cuff='59638a',shoe='ffffff')
FIG=dict(style='fig',hairs='short',skin='d9a27a',nose='b87a54',hair='2a2030',streak='ffffff',hood='2f9c95',hoodd='1d6f6d',sleeve='d9a27a',pants='c9973f',cuff='8a6a2f',shoe='2a2028',arm=1.3,sx=1.3)
