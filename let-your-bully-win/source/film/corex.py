# better buildings, drawn over the old ones in core.py
import bldg as B
from bldg import rc,mix,sh_,inter,cells
def feats(F,y,ox=0,oz=0,parent=None,lay=None,poly=None):
    D={}
    for c,p,k in F:
        if c=='AWN': continue
        q=inter(p,poly) if poly else p
        if len(q)<3 or (poly and B.area(q)<.004): continue
        v,f=D.setdefault(c,([],[]));b=len(v);v+=[(a-ox,y-.02-.014*k,z-oz) for a,z in q];f.append(tuple(range(b,b+len(q))))
    o=[]
    for c,(v,f) in D.items():
        g=lambda:mesh('flat',v,f,(flat('w'+c,lin(c[1:])) if c[0]=='*' else T('ft',c)),0);m=tag(lay,g) if lay else g()
        if parent: m.parent=parent
        o.append(m)
    return o
def bld(x,y,w,h,d,col,win='ffe9a8',lit=.4,seed=0,wd='8fb4d8',dx=1.5,dz=2.0,ol=1):
    r=random.Random(seed*7+3);near=y<24;F,trim,dk,gh=B.facade(w,h,col,r,near,wd,win,lit,dx,dz);o=[box((x,y,h/2),(w,d,h),T('bl',col),ol=ol)];f=y-d/2
    for m in feats(F,0): m.location=(x,f,0);o.append(m)
    o.append(box((x,y,h+.12),(w+.7,d+.7,.45),T('tr',trim),ol=ol));o.append(box((x,y,h+.62),(w+.25,d+.25,.6),T('bl',sh_(col,.86)),ol=ol))
    s=-1 if x>0 else 1;xs=x+s*w/2;V_={}
    for j in range(max(1,int((h-(gh or 1)-1)/2.6))):
        for i in range(max(1,int(d/2.4))):
            yy=y+(i-(max(1,int(d/2.4))-1)/2)*2.3;z=(gh or 1)+1.6+j*2.6
            for c,k,e in((trim,.62,.03),('*'+(win if r.random()<lit else wd),.48,.05)):
                v,fc=V_.setdefault(c,([],[]));b=len(v);q=[(xs+s*e,yy-k,z-k*1.35),(xs+s*e,yy+k,z-k*1.35),(xs+s*e,yy+k,z+k*1.35),(xs+s*e,yy-k,z+k*1.35)];v+=q if s>0 else q[::-1];fc.append((b,b+1,b+2,b+3))
    for c,(v,fc) in V_.items(): o.append(mesh('flat',v,fc,flat('w'+c,lin(c[1:])) if c[0]=='*' else T('ft',c),0))
    for a in F:
        if a[0]=='AWN':
            b0,b1,c1,c2=a[1];n=max(4,int((b1-b0)/.7))
            for c,k in((c1,0),(c2,1)):
                v=[];fc=[]
                for i in range(k,n,2):
                    p,q=x+b0+(b1-b0)*i/n,x+b0+(b1-b0)*(i+1)/n;b=len(v);v+=[(p,f-1.25,2.75),(q,f-1.25,2.75),(q,f-.05,3.75),(p,f-.05,3.75),(p,f-1.26,2.4),((p+q)/2,f-1.26,2.25),(q,f-1.26,2.4)];fc+=[(b,b+1,b+2,b+3),(b+4,b+5,b+6,b+1,b)]
                o.append(mesh('aw',v,fc,T('aw',c),0))
            o.append(box((x+(b0+b1)/2,f-1.27,2.75),(b1-b0+.05,.05,.07),T('aw',sh_(c1,.6)),ol=0))
    q=r.random();rx=x+r.uniform(-.2,.2)*w;g=T('rt',sh_(mix(col,'6a6478',.55),.8));z=h+.9
    if q<.4 and w>4.5: # water tank
        o.append(tb([(rx,y,z+.45),(rx,y,z+2.4)],[1.05,1.05],T('wt',mix(col,'8a5a4a',.6)),16,ol));o.append(tb([(rx,y,z+2.4),(rx,y,z+3.3)],[1.25,.06],g,16,ol))
        for a in(-1,1): o.append(box((rx+a*.7,y-.5,z+.5),(.24,.24,1.3),g,ol=.4))
    elif q<.75: o.append(box((rx,y,z+.7),(2.3,2,1.5),g,ol=ol));o.append(box((rx+.6,y-1.02,z+.65),(.7,.05,1.2),T('rd2',sh_(col,.5)),ol=0));o.append(box((rx-1.9,y-.4,z+.35),(1.1,1.1,.8),T('ac',mix(trim,'9a9ab0',.5)),ol=ol*.7))
    else: o.append(box((rx,y,z+1.9),(.13,.13,3.8),g,ol=.4));o.append(box((rx,y,z+2.8),(1.1,.1,.1),g,ol=.3));o.append(box((rx,y,z+2.2),(.7,.1,.1),g,ol=.3))
    return o
def panel_solid(P,x,y,s=1,z=0,lay='b'):
    L=[]
    for p in P:
        q=[(a*s,b*s) for a,b in p['poly']];d=p['d'];n=len(q);v=[(a,-d/2,b) for a,b in q]+[(a,d/2,b) for a,b in q];f=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        o=tag(lay,lambda:mesh('sc',v,f,T('bl',p['col'],lay=='f'),1));F=[(c,[(a*s,b*s) for a,b in k],l) for c,k,l in p['F']];m=[o]+feats(F,-d/2,lay=lay,poly=q if p.get('roof') else None)
        for i in m: i.location=(x,y+p['y'],z)
        L+=m
    return L
def schoolsign(x,y,z,s=1,col='fff4dc',bgc='7a3040'):
    def f():
        a=box((0,0,0),(7.6*s,.3,1.15*s),T('sg',bgc),ol=1);cu=bpy.data.curves.new('t','FONT');cu.body='SCHOOL';cu.size=1.05*s;cu.align_x='CENTER';cu.align_y='CENTER';cu.offset=.02;cu.space_character=1.25;q=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(q);bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(q);me.materials.clear();me.materials.append(T('st',col));k=bpy.data.objects.new('flat',me);bpy.context.scene.collection.objects.link(k);k.rotation_euler=(math.pi/2,0,0);k.location=(0,-.17,0);k.parent=a;return a
    return f
def shatter(P,x,y,t0=.4,seed=1,g=15,lean=0,s=1,core_='cdbfae',spread=1.0,pile=2.2,pre=.35,W=None):
    r=random.Random(seed);S=panel_solid(P,x,y,s,0,'f');L=[];W=W or max(abs(a) for p in P for a,_ in p['poly'])*s;cc=T('cc',core_,True)
    for p in P:
        poly=[(a*s,b*s) for a,b in p['poly']];F=[(c,[(a*s,b*s) for a,b in k],l+1) for c,k,l in p['F']];F=[(p['col'],poly,0)]+F;d=p['d']
        for q in cells(poly,p['n'],r):
            ox=sum(a for a,_ in q)/len(q);oz=sum(b for _,b in q)/len(q);n=len(q);k=.988;v=[((a-ox)*k,e*d/2,(b-oz)*k) for e in(-1,1) for a,b in q];f=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
            o=tag('f',lambda:mesh('sh',v,f,cc,.7));feats(F,-d/2,ox,oz,o,'f',q);rad_=max(math.hypot(a-ox,b-oz) for a,b in q)
            ch=round((ox/W)*2);st=t0+.10*abs(ch-1)*.8+r.uniform(0,.03);edge=r.random()<.16;hp=pile*max(.15,1-(ox/W)**2*.7)*r.uniform(.1,1)
            dr=(ox/W)*r.uniform(.5,4)*spread+r.uniform(-1.3,1.3);L.append(dict(o=o,c=(ox,p['y'],oz),st=st-(.12 if edge else 0),edge=edge,hp=max(.25,min(hp,oz*.8)),dx=dr,dy=r.uniform(-4.2,.4),w=(r.uniform(-1,1)*2.2,r.uniform(-1,1)*1.6,r.uniform(-1,1)),ln=lean+ch*.05,j=r.random()*6,fl=r.choice((-1.45,-1.2,-.5,.3))))
    kids=lambda o:[o]+list(o.children)
    def go(t,u):
        on=t>t0-pre
        for o in S: o.hide_render=on
        for e in L:
            o=e['o']
            for k in kids(o): k.hide_render=not on
            if not on: continue
            cx,cy,cz=e['c'];k=max(0,t-e['st']);q=min(1,(t-t0+pre)/pre);sx=.05*q*math.sin(t*70+e['j']*.2) if k<=0 else 0;gg=g*(.75 if e['edge'] else 1);T_=math.sqrt(max(.01,2*(cz-e['hp'])/gg));a=e['ln']*min(k,T_)**2*2.2
            if k<T_: z=cz-gg*k*k/2;px=cx+a*cz*.45+(e['dx']*k*.9 if e['edge'] else 0);rot=(e['w'][0]*k if e['edge'] else 0,a+(e['w'][1]*k if e['edge'] else 0),0);py=cy+(e['dy']*.5*k if e['edge'] else 0)
            else:
                m=B.math.exp(-(k-T_)*5.0);n=1-m;b0=(e['w'][0]*T_ if e['edge'] else 0);px=cx+a*cz*.45+(e['dx']*T_*.9 if e['edge'] else 0)+e['dx']*n;py=cy+(e['dy']*.5*T_ if e['edge'] else 0)+e['dy']*n;z=e['hp']+.7*abs(math.sin((k-T_)*9))*m;rot=(b0+(e['fl']-b0)*n,a+(e['w'][1]*T_ if e['edge'] else 0)+e['w'][1]*n,e['w'][2]*n)
            o.location=(x+px+sx,y+py,z);o.rotation_euler=rot
    ACT.append(go);return S,L
def puff1(r,m): # a lump of cartoon smoke: many balls in one mesh
    v=[];f=[];S,Fc=sph(1,9,16)
    for i in range(9):
        a=6.2832*i/8;k=r.uniform(.42,.62) if i<8 else .85;c=(math.cos(a)*.78*r.uniform(.8,1.1),r.uniform(-.25,.25),math.sin(a)*.5+.1) if i<8 else (0,0,0);b=len(v);v+=[(c[0]+p[0]*k,c[1]+p[1]*k,c[2]+p[2]*k) for p in S];f+=[tuple(b+j for j in q) for q in Fc]
    return mesh('pf',v,f,m,.35,True)
def puffs(n,x0,x1,y0,y1,t0,seed=1,col='e4d3ba',R=2.6,rise=1.6,grow=.9,edge=0,hz=0):
    r=random.Random(seed);m=TOONMAT('pf',col,shadow=False);m2=TOONMAT('pf2',mix(col,'ffffff',.35),shadow=False);L=[]
    for i in range(n):
        q=r.random();x=lerp(x0,x1,(i+r.random())/n);k=R*r.uniform(.6,1.15)*(1-.35*abs(2*(x-x0)/(x1-x0)-1));o=tag('f',lambda:puff1(r,m if i%3 else m2));L.append((o,x,r.uniform(y0,y1),k,t0+r.uniform(0,.22),r.uniform(.4,1.2),r.random()*6))
    def go(t,u):
        for o,x,y,k,s,v,p in L:
            a=max(0,t-s);o.hide_render=a<=0;e=k*(1-math.exp(-a/grow*2.6))*(1+.05*math.sin(t*3+p));o.scale=(e,)*3;o.location=(x+(x-(x0+x1)/2)*.10*min(a,2),y,e*.42+rise*v*(1-math.exp(-a*1.1))+hz)
    ACT.append(go)
def wallrest(x,y,w,h,col,seed,z=0,jag=3.0,d=1.1,lay='b'): # what is left of a wall: jagged top, window holes, bent bars
    r=random.Random(seed);poly=rc(-w/2,0,w/2,h);q=cells(poly,int(w*h/2.2)+5,r);n_=max(2,int(w/2.4));tops=[h*r.uniform(.45,1) for _ in range(n_+1)]
    top=lambda a:(lambda i,f:tops[i]*(1-f)+tops[min(n_,i+1)]*f)(min(n_-1,int((a/w+.5)*n_)),(a/w+.5)*n_%1)
    trim=mix(col,'fff4dc',.5);ho=[(cx,cz) for cx in[(i-(n_-1)/2)*2.4 for i in range(n_)] for cz in(2.4,5.8,9.2) if cz+1.1<h];F=[(c,p,0) for c,p in B.bricks(-w/2,.2,w/2,h,col,r,int(w*h*.16))]
    for cx,cz in ho: F+=[(trim,rc(cx-.85,cz-1.15,cx+.85,cz+1.15),2),(sh_(col,.36),rc(cx-.62,cz-.92,cx+.62,cz+.92),3),(trim,rc(cx-1.0,cz-1.35,cx+1.0,cz-1.12),4),('*'+'bcdcea',[(cx-.62,cz-.92),(cx+.1,cz-.92),(cx-.62,cz-.1)],4)]
    for c in q:
        ox=sum(a for a,_ in c)/len(c);oz=sum(b for _,b in c)/len(c)
        if oz>top(ox): continue
        n=len(c);v=[(a,e*d/2,b) for e in(-1,1) for a,b in c];f=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        # keep ink only on the broken outline: no line between neighbours that both stand
        o=tag(lay,lambda:mesh('wr',v,f,T('wc','cdbda6',True),0));m=[o]+feats([(col,c,0)]+[(a,b,k+1) for a,b,k in F],-d/2,lay=lay,poly=c)
        for i in m: i.location=(x,y,z)
    for i in range(n_):
        a=(i-(n_-1)/2)*2.2+r.uniform(-.4,.4);h0=top(a)-.4;tag(lay,lambda:tb([(x+a,y,z+h0),(x+a+.1,y,z+h0+1.0),(x+a+.45*r.choice((-1,1)),y,z+h0+1.7)],[.06,.06,.05],T('rbx','6a4a48'),6,.3))
def slab(x,y,z,s,seed,col,rot,lay='b',win=True): # one broken piece of wall
    r=random.Random(seed);n=r.randint(5,7);c=[(s*r.uniform(.75,1.1)*math.cos(6.2832*i/n),s*.72*r.uniform(.75,1.1)*math.sin(6.2832*i/n)) for i in range(n)];d=.55*s**.5;v=[(a,e*d/2,b) for e in(-1,1) for a,b in c];f=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    F=[(col,c,0)]+[(a,b,1) for a,b in B.bricks(-s,-s*.7,s,s*.7,col,r,int(5*s))]
    if win and r.random()<.45: F+=[(a,b,2+i) for i,(a,b) in enumerate(B.window(.1,0,s*.8,s*.9,mix(col,'fff4dc',.55),'8fb4cc',sh_(col,.6)))]
    def g():
        o=mesh('sl',v,f,T('wc','cdbda6',True),.8);feats(F,-d/2,parent=o,poly=c);return o
    o=tag(lay,g);o.location=(x,y,z);o.rotation_euler=[math.radians(a) for a in rot];return o
def school_night():
    P=B.school_panels('6a5a92','7565a0','a79fd0','2a2f68','ffd97a',.16,'3d3566',5,'463c70');panel_solid(P,0,14.6,1.3,4.4);a=tag('b',schoolsign(0,0,0,1.15,'ffe9b0','352b58'));a.location=(0,11.75,12.1)
