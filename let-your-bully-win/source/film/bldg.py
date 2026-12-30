import math,random
def hx(c): return [int(c[i:i+2],16) for i in(0,2,4)]
def th(v): return ''.join('%02x'%max(0,min(255,int(round(a)))) for a in v)
def sh_(c,k): return th([a*k for a in hx(c)])
def mix(a,b,k): return th([x+(y-x)*k for x,y in zip(hx(a),hx(b))])
def lum(c): r,g,b=hx(c);return (.3*r+.59*g+.11*b)/255
def rc(x0,z0,x1,z1): return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def clip(P,n,c): # keep the side where n.p<=c
    o=[]
    for i,p in enumerate(P):
        q=P[(i+1)%len(P)];a=n[0]*p[0]+n[1]*p[1]-c;b=n[0]*q[0]+n[1]*q[1]-c
        if a<=0: o.append(p)
        if a*b<0: k=a/(a-b);o.append((p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1])))
    return o
def inter(P,Q): # both convex and anticlockwise
    for i,a in enumerate(Q):
        b=Q[(i+1)%len(Q)];n=(b[1]-a[1],-(b[0]-a[0]));P=clip(P,n,n[0]*a[0]+n[1]*a[1])
        if len(P)<3: return []
    return P
def area(P): return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1])))/2
def cells(P,n,r):
    x=[p[0] for p in P];z=[p[1] for p in P];S=[]
    while len(S)<n:
        q=max(((r.uniform(min(x),max(x)),r.uniform(min(z),max(z))) for _ in range(6)),key=lambda a:min([math.dist(a,b) for b in S],default=9));S.append(q)
    o=[]
    for a in S:
        c=P
        for b in S:
            if b is a: continue
            m=((b[0]-a[0]),(b[1]-a[1]));c=clip(c,m,m[0]*(a[0]+b[0])/2+m[1]*(a[1]+b[1])/2)
            if len(c)<3: break
        if len(c)>2 and area(c)>.05: o.append(c)
    return o
def window(cx,cz,w,h,trim,glass,dark,lit=False,sill=True):
    a,b,c,d=cx-w/2,cz-h/2,cx+w/2,cz+h/2;t=min(w,h)*.10;F=[(trim,rc(a-t,b-t,c+t,d+t)),(glass,rc(a,b,c,d))]
    if not lit: F+=[(mix(glass,'ffffff',.38),[(a+w*.10,b+h*.08),(a+w*.30,b+h*.08),(a+w*.72,b+h*.94),(a+w*.52,b+h*.94)])]
    F+=[(sh_(glass,.74),rc(a,d-h*.12,c,d)),(trim,rc(cx-t*.35,b,cx+t*.35,d)),(trim,rc(a,cz+h*.06,c,cz+h*.06+t*.7))]
    if sill: F+=[(trim,rc(a-t*2.2,b-t*2.4,c+t*2.2,b-t*.9)),(dark,rc(a-t*1.8,b-t*3.3,c+t*1.8,b-t*2.4))]
    return F
def bricks(x0,z0,x1,z1,col,r,n):
    F=[];c=sh_(col,.86)
    for _ in range(n):
        x=r.uniform(x0+.3,x1-1.4);z=round(r.uniform(z0,z1)/.34)*.34;F.append((c,rc(x,z,x+.5,z+.15)))
        if r.random()<.7: F.append((c,rc(x+.62,z,x+1.12,z+.15)))
        if r.random()<.6: F.append((c,rc(x+.3,z+.22,x+.8,z+.37)))
    return F
def facade(w,h,col,r,near,glass,win,lit,dx,dz):
    L=lum(col);trim=mix(col,'fff4dc',.58 if L>.33 else .24);dk=sh_(col,.70);F=[];st=r.randrange(4);x0,x1=-w/2,w/2;gh=0
    if near and h>9 and w>7: gh=4.0
    n=0
    if st in(0,2): F+=[(c,p,0) for c,p in bricks(x0+.3,gh+.3,x1-.3,h-.8,col,r,int(w*h*.10))]
    if st==0:
        k=0;z=gh+.1
        while z<h-.9: q=.95 if k%2 else .6;F+=[(trim,rc(x0,z,x0+q,z+.5),1),(trim,rc(x1-q,z,x1,z+.5),1)];z+=.62;k+=1
    if st==1: F+=[(mix(col,'ffffff',.16),rc(x0,gh,x0+.75,h),1),(mix(col,'ffffff',.16),rc(x1-.75,gh,x1,h),1)]
    z0=(gh+1.25 if gh else 1.9);nz=max(1,int((h-z0-.4)/dz));dz=(h-z0-.1)/nz if nz>1 else dz;ww=w-(2.0 if st in(0,1) else 1.2);nx=max(1,int(ww/(dx*1.25)));dx=ww/nx
    for j in range(nz):
        z=z0+(j+.36)*dz-.25
        if st in(1,3): F.append((trim if st==1 else dk,rc(x0,z-dz*.52,x1,z-dz*.52+.16),1))
        for i in range(nx):
            x=(i-(nx-1)/2)*dx;on=r.random()<lit;g='*'+(win if on else glass);W=min(1.35,dx*.62);H=min(dz*.62,1.9)
            if st==3: W=dx*.78
            for q,(c,p) in enumerate(window(x,z,W,H,trim,g[1:],dk,on)): F.append((('*' if c in(g[1:],mix(g[1:],'ffffff',.38),sh_(g[1:],.74)) else '')+c,p,2+q))
            if st==2 and near and (i+j)%2==0: F+=[(dk,rc(x-W*.85,z-H*.72,x+W*.85,z-H*.60),9)]+[(dk,rc(x-W*.85+k*W*1.7/7-.03,z-H*.6,x-W*.85+k*W*1.7/7+.03,z-H*.18),9) for k in range(8)]+[(dk,rc(x-W*.85,z-H*.2,x+W*.85,z-H*.13),9)]
    if gh:
        a=r.choice(('c8434f','2f8c86','3a63b8','d8903a','7a4fa0'));a=mix(a,col,.25) if L>.33 else sh_(a,.55);fr=sh_(col,.55);F+=[(fr,rc(x0,0,x1,gh),1),(trim,rc(x0,gh-.05,x1,gh+.28),3)]
        s=1 if r.random()<.5 else -1;dxx=s*(w/2-1.5);F+=[(trim,rc(dxx-.95,0,dxx+.95,3.05),2),(sh_(a,.8),rc(dxx-.75,0,dxx+.75,2.85),3),('*'+glass,rc(dxx-.5,1.2,dxx+.5,2.55),4),(trim,rc(dxx+.45,1.0-.15,dxx+.6,1.15),5)]
        b0,b1=(x0+.5,dxx-1.3) if s>0 else (dxx+1.3,x1-.5);F+=[(trim,rc(b0,.7,b1,3.05),2),('*'+(win if lit>.05 else mix(glass,'ffffff',.12)),rc(b0+.18,.88,b1-.18,2.9),3)]
        for q in(.12,.55): F.append(('*'+mix(glass,'ffffff',.42),[(b0+(b1-b0)*q,.9),(b0+(b1-b0)*q+.35,.9),(b0+(b1-b0)*q+1.0,2.88),(b0+(b1-b0)*q+.65,2.88)],4))
        F.append((trim,rc((b0+b1)/2-.07,.88,(b0+b1)/2+.07,2.9),5));F=[x for x in F]+[('AWN',(b0-.15,b1+.15,a,trim),0)]
    F.append((dk,rc(x0,h-.75,x1,h-.42),1));return F,trim,dk,gh
def school_panels(col='c9704e',col2='dc9560',trim='f6e6c6',glass='86b6d8',win='ffe9a8',lit=0,roof='6a4660',seed=3,dk=None):
    r=random.Random(seed);P=[];dk=dk or sh_(col,.66);W=lambda x,z,w,h:[(('*' if c in(g,mix(g,'ffffff',.38),sh_(g,.74)) else '')+c,p,2+q) for g in[win if r.random()<lit else glass] for q,(c,p) in enumerate(window(x,z,w,h,trim,g,dk,g==win))]
    for s in(-1,1):
        a,b=(4.6,16.5) if s>0 else (-16.5,-4.6);F=[(c,p,0) for c,p in bricks(a,1.2,b,8.8,col,r,26)]+[(dk,rc(a,0,b,1.0),1),(trim,rc(a,1.0,b,1.22),1),(trim,rc(a,4.95,b,5.2),1),(trim,rc(a,8.9,b,9.5),1)]
        for i in range(4):
            x=(a+b)/2+(i-1.5)*2.8
            for z in(3.0,7.0): F+=W(x,z,1.7,2.4)
        P.append(dict(poly=rc(a,0,b,9.5),col=col,F=F,d=2.2,y=0,n=26));P.append(dict(poly=[(a-.4,9.5),(b+.4,9.5),(b+(-1.6 if s>0 else .4),12.0),(a+(-.4 if s>0 else 1.6),12.0)],col=roof,F=[(sh_(roof,.80),rc(a,z,b,z+.12),1) for z in(10.1,10.7,11.3)],d=2.6,y=0,n=9,roof=1))
    F=[(c,p,0) for c,p in bricks(-4.6,6,4.6,12.4,col2,r,16)]+[(trim,rc(-4.6,12.4,4.6,13.0),1),(trim,rc(-5.0,5.7,5.0,6.1),5),(dk,rc(-4.6,0,4.6,.5),1)]
    for x in(-2.9,0,2.9): F+=W(x,8.0,1.6,2.5)
    F+=[(trim,rc(-1.9,.3,1.9,4.9),2),(sh_(col,.50),rc(-1.6,.3,-.06,4.6),3),(sh_(col,.50),rc(.06,.3,1.6,4.6),3)]+[('*'+(win if lit else glass),rc(a,2.0,a+.95,4.1),4) for a in(-1.3,.35)]+[(trim,rc(a,1.55,a+.12,2.2),5) for a in(-.35,.23)]
    for x in(-4.1,-2.6,2.6,4.1): F+=[(trim,rc(x-.28,.5,x+.28,5.7),4),(mix(trim,'000000',.16),rc(x+.10,.5,x+.28,5.7),5),(trim,rc(x-.42,.3,x+.42,.62),6),(trim,rc(x-.42,5.35,x+.42,5.7),6)]
    P.append(dict(poly=rc(-4.6,0,4.6,13.0),col=col2,F=F,d=3.4,y=-.7,n=26))
    circ=lambda R,n=20:[(R*math.cos(6.2832*i/n),14.55+R*math.sin(6.2832*i/n)) for i in range(n)]
    F=[(trim,[(-5.2,13.0),(5.2,13.0),(5.2,13.35),(-5.2,13.35)],1),(dk,circ(1.12),2),('*fff8e6',circ(.92),3),('*2a2030',rc(-.06,14.5,.06,15.2),4),('*2a2030',rc(-.05,14.48,.5,14.6),4)]
    P.append(dict(poly=[(-5.2,13.0),(5.2,13.0),(0,17.2)],col=col2,F=F,d=3.8,y=-.7,n=9));return P
