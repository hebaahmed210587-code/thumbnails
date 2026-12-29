import json,sys,os,re,math
import fcomp
from fcomp import *
PR=json.load(open('plan.json'));NR={p['id']:p['n'] for p in PR};P=json.load(open('planr.json' if os.path.exists('planr.json') else 'plan.json'));DUR={p['id']:p['n'] for p in P};TM=json.load(open('times.json'));L=json.load(open('../vo2/script.json'))
_f=fcomp.fgl.__wrapped__
@functools.lru_cache(3)
def fgl(id,i): return _f(id,i)
def pick(id,i,N): # the render was planned with estimated lengths; map by position in the shot
    st=SHD[id]['st'];n=NR[id];j=round(i/max(1,N-1)*(n-1)/st)*st;return min(j,(n-1)//st*st)
fcomp.PICK=pick
WHO=dict(mom='#ffb3c7',brock='#ffb27a',krag='#ff8a7a');CAP=[]
def chunks(ws):
    cl=[];cur=[]
    for w in ws:
        cur.append(w)
        if re.search(r'[.?!]$',w) or (w.endswith(',') and len(cur)>1): cl.append(cur);cur=[]
    out=[]
    for c in cl+([cur] if cur else []):
        n=len(' '.join(c));k=-(-n//30)
        if k<2: out.append(c);continue
        best=None
        import itertools
        for cut in itertools.combinations(range(1,len(c)),k-1):
            pr=[c[x:y] for x,y in zip((0,)+cut,cut+(len(c),))];q=max(len(' '.join(z)) for z in pr)+.5*sum(z[-1].lower() in('the','a','of','and','his','your','to','in','on','for','he','you') for z in pr[:-1])*6
            if best is None or q<best[0]: best=(q,pr)
        out+=best[1]
    return out
for l in L:
    ws=l['text'].split();a,b=TM['T'][l['id']];tk=TM['TK'].get(l['id']);
    if not tk: n=[len(w)+1 for w in ws];c=[sum(n[:k])/sum(n) for k in range(len(n)+1)];tk=[(a+(b-a)*c[k],a+(b-a)*c[k+1]) for k in range(len(ws))]
    k=0;C=[]
    for q in chunks(ws): C.append([tk[k][0]-.04,tk[k+len(q)-1][1],' '.join(q),l.get('who')]);k+=len(q)
    for x,y in zip(C,C[1:]): x[1]=y[0] if y[0]-x[1]<.5 else x[1]+.15
    C[-1][1]+=.22;CAP+=C
for x,y in zip(CAP,CAP[1:]): x[1]=min(x[1],y[0])
NAMES=['VORR','ISKA'];ORD=[p['id'] for p in P]
WH={x['id'] for x in SHL if int(x['id'][1:3])%4==0 and not any(f[0] in('hush','bwhit') for f in x['fx'])}-{'M08','K08','K04'}
def cap2(im,s,age,who):
    s=re.sub(r'[.,]$','',s).upper();f=fnt('l',int(62*(1.12-.12*min(1,age/.08))));w=f.getlength(s)
    if w>1650: f=fnt('l',int(62*1650/w))
    text(im,(W/2,H*.915),s,f,WHO.get(who,'white'),10);return im
def one(g):
    if g<480: im=Image.open(f'../work/out/{g:04d}.jpg');return im
    p=next(p for p in P if p['f0']<=g<p['f0']+p['n']);i=g-p['f0'];N=p['n'];im=comp2(p['id'],i,N,DUR)
    k=ORD.index(p['id'])
    if p['id'] in WH and i<3: im=whip(im,(1 if k%2 else -1)*[620,300,110][i])
    if k+1<len(ORD) and ORD[k+1] in WH and N-i<=2: im=whip(im,(1 if (k+1)%2 else -1)*[420,170][N-i-1])
    t=g/24
    for a,b,s,w in CAP:
        if a<=t<b: cap2(im,s,t-a,w)
    return im
if __name__=='__main__':
    from multiprocessing import Pool
    import subprocess
    mode=sys.argv[1]
    if mode=='pv':
        os.makedirs('cpv',exist_ok=True)
        def f(id):
            try:
                for u in(.15,.55,.92): i=int(u*(DUR[id]-1));one(next(p['f0'] for p in P if p['id']==id)+i).resize((480,270)).save(f'cpv/{id}_{int(u*100)}.jpg')
            except Exception as e: import traceback;print('ERR',id,traceback.format_exc()[-400:],flush=True)
        ids=[x for x in sys.argv[2:]]
        with Pool(3) as Q: Q.map(f,ids,chunksize=1)
    else: # part k of n: encodes its own segment
        k,n=int(sys.argv[2]),int(sys.argv[3]);TOT=P[-1]['f0']+P[-1]['n'];a,b=TOT*k//n,TOT*(k+1)//n;os.makedirs('seg',exist_ok=True)
        q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','ultrafast','-pix_fmt','yuv420p',f'seg/{k:03d}.tmp.mp4'],stdin=subprocess.PIPE)
        for g in range(a,b): q.stdin.write(one(g).convert('RGB').tobytes())
        q.stdin.close();q.wait();os.rename(f'seg/{k:03d}.tmp.mp4',f'seg/{k:03d}.mp4');print('seg',k,a,b,flush=True)
