from toon import *
import bmesh
ARENA=dict(L=(-.45,-.6,.65),L2=(.8,.35,.35),SH=(.36,.32,.62),KEY=(1,.97,.92),RIM=(.55,.75,1),RIMK=.72,OUT=.05)
R0=13 # ring half size
def sph(r,n=8,k=14):
    v=[(r*math.sin(math.pi*i/n)*math.cos(6.2832*j/k),r*math.sin(math.pi*i/n)*math.sin(6.2832*j/k),r*math.cos(math.pi*i/n)) for i in range(n+1) for j in range(k)]
    return v,[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]
def crowd(seed=0,phones=True,side='all'):
    r=random.Random(seed);cols=['7b4fa8','4a5cc0','b8487a','3f8fae','c97b3f','5a4a8a','a33f55','4d7f6a'];sk=['f0bd94','c98a5e','8f5a3c','e6a57c']
    bod=[];hed=[]
    for i,c in enumerate(cols):
        v,f=sph(1);v=[(x*1.15,y*.8,z*1.5) for x,y,z in v];m=bpy.data.meshes.new('b');m.from_pydata(v,[],f);m.materials.append(TOONMAT('cb%d'%i,c,shadow=False));m.polygons.foreach_set('use_smooth',[True]*len(f));bod.append(m)
    for i,c in enumerate(sk):
        v,f=sph(.82);m=bpy.data.meshes.new('h');m.from_pydata(v,[],f);m.materials.append(TOONMAT('ch%d'%i,c,shadow=False));m.polygons.foreach_set('use_smooth',[True]*len(f));hed.append(m)
    hv,hf=sph(.92);hv=[(x,y,z*.9+.16) if z>-.1 else (x*.85,y*.85,z*.2) for x,y,z in hv];hm=[]
    for i,c in enumerate(('2a2030','5a3322','c9973f','181420')):
        m=bpy.data.meshes.new('hr');m.from_pydata(hv,[],hf);m.materials.append(TOONMAT('cr%d'%i,c,shadow=False));hm.append(m)
    pm=flat('ph',(.75,.92,1));S=bpy.context.scene.collection.objects
    for row in range(9):
        y=R0+7+row*3.0;z=.5+row*2.0
        box((0,y,z-2.1),(110,2.9,1.6),TOONMAT('st%d'%row,'2b2756',shadow=False),ol=.5)
        for k in range(-24,25):
            x=k*2.35+(row%2)*1.1+r.uniform(-.3,.3)
            zz=z+r.uniform(-.2,.5)
            for me,dz in((r.choice(bod),0),(r.choice(hed),2.0),(r.choice(hm),2.0)):
                o=bpy.data.objects.new('cr',me);o.location=(x,y-(0 if dz==0 else .05),zz+dz);S.link(o);o['ol']=.8
                if me in hm: o.location.y+=.12
            if phones and r.random()<.16: box((x+.8,y-1.1,zz+2.2),(.55,.1,.95),pm,(0,r.uniform(-12,12),0),ol=.6)
def ring(back=True,ropes=True):
    box((0,0,-.25),(2*R0+4,2*R0+4,.5),TOONMAT('mat','e8dcc8'),ol=1);box((0,0,-1.6),(2*R0+4.4,2*R0+4.4,2.2),TOONMAT('apr','b32436',shadow=False),ol=1)
    v=[(6.2*math.cos(a),6.2*math.sin(a),.03) for a in np.linspace(0,6.2832,61)[:-1]];mesh('flat',v,[tuple(range(60))],flat('circ',lin('d64550')),0)
    v=[(5.4*math.cos(a),5.4*math.sin(a),.05) for a in np.linspace(0,6.2832,61)[:-1]];mesh('flat',v,[tuple(range(60))],TOONMAT('circ2','f3e8d4'),0)
    box((0,0,-3.2),(130,130,.4),TOONMAT('fl','241f4a',shadow=False),ol=0)
    if ropes:
        for sx in(-1,1):
            box((sx*R0,R0,3.2),(.9,.9,6.6),TOONMAT('post','f2b632',shadow=False),ol=1)
        for i,z in enumerate((2.0,3.7,5.4)):
            c=TOONMAT('rope%d'%i,('d8262f','f4f0ea','2450e6')[i],shadow=False);box((0,R0,z),(2*R0,.28,.28),c,ol=.7)
            for sx in(-1,1): box((sx*R0,0,z),(.28,2*R0,.28),c,ol=.7)
def beams():
    for i,(x,c) in enumerate(((-26,(.45,.5,1)),(-10,(.95,.8,.55)),(9,(.55,.6,1)),(25,(1,.55,.7)))):
        m=flat('bm%d'%i,c,.10);mesh('flat',[(x-1,40,46),(x+1,40,46),(x*.5+9,38,0),(x*.5-9,38,0)],[(0,1,2,3)],m,0)
        box((x,40,46),(4,1.5,1.6),flat('lt%d'%i,(1,1,.95)),ol=1)
def alpha(on=True): bpy.context.scene.render.film_transparent=on;bpy.context.scene.render.image_settings.color_mode='RGBA' if on else 'RGB'
def arena(cam,to,lens,roll=0,w=1920,h=1080,sp=6,extra=None,out='bg.png'):
    reset(w,h,sp);G.update(ARENA);bg((.045,.04,.14));crowd();ring();beams()
    if extra: extra()
    camera(cam,to,lens,roll);render(out)
if __name__=='__main__':
    t=time.time();arena((0,-20,5),(0,4,6),32,out='bg_wide.png',w=960,h=540);print(time.time()-t)
