import json,re,sys,os,glob
sys.argv0=0
import fcomp
FPS=24;OFF=20.35
L=json.load(open('../vo2/script.json'));W=json.load(open('../vo2/words.json')) if os.path.exists('../vo2/words.json') else {}
real=os.path.exists('../vo2/timing.json') and '--est' not in sys.argv
if real: T={x['id']:(x['start']+OFF,x['end']+OFF) for x in json.load(open('../vo2/timing.json'))}
else:
    T={};t=OFF
    for l in L: s=len(re.findall(r'[.?!]',l['text']));d=.30*len(l['text'].split())+.32*s+.15;T[l['id']]=(t,t+d);t+=d+max(l['pause'],.3)
def sents(x): return [s for s in re.split(r'(?<=[.?!])\s+',x) if s]
ST={};TK={}
for l in L:
    a,b=T[l['id']];S=sents(l['text']);n=[len(s) for s in S];tot=sum(n);c=0;st=[]
    for s in S: st.append(a+(b-a)*c/tot);c+=len(s)
    if real:
        ps=[p for p in(f"../vo2/takes/{l['id']}_{l.get('seed',11)}.wav",f"../vo2/takes/{l['id']}.mp3") if os.path.exists(p)];w=W[ps[0].replace('../','')]['w'];w=[x for x in w if re.search(r'\w',x[0])]
        nw=[len(s.split()) for s in S]
        if len(w)==sum(nw):
            w0=w[0][1];sp=(b-a)/max(.2,w[-1][2]-w0);TK[l['id']]=[(a+(x[1]-w0)*sp,a+(x[2]-w0)*sp) for x in w];st=[];k=0
            for q in nw: st.append(TK[l['id']][k][0]);k+=q
            st[0]=a
        else: print('words differ',l['id'],len(w),sum(nw))
    ST[l['id']]=(st,a,b)
P=[];order=[l['id'] for l in L]
for s in fcomp.SHL:
    m=re.match(r'(\w+)\.(\d)(?:@([.\d]+))?(?:\+([.\d]+))?',s['cue']);st,a,b=ST[m[1]];k=int(m[2])-1
    if k>=len(st): print('BADCUE',s['id'],s['cue']);k=len(st)-1
    t=st[k]
    if m[3]: nx=st[k+1] if k+1<len(st) else b;t=t+(nx-t)*float(m[3])
    if m[4]: t+=float(m[4])
    elif not m[3]: t-=.22 if k==0 else .10
    P.append([s['id'],t])
end=T[L[-1]['id']][1]+2.6;P[0][1]=20.0;out=[]
for i,(id,t) in enumerate(P): f0=round(t*FPS);f1=round((P[i+1][1] if i+1<len(P) else end)*FPS);out.append(dict(id=id,f0=f0,n=f1-f0))
for p in out:
    if p['n']<14 or p['n']>104: print(p['id'],round(p['n']/24,2))
json.dump(out,open('plan.json' if '--est' in sys.argv else 'planr.json','w'));json.dump(dict(T=T,TK=TK,ST={k:v[0] for k,v in ST.items()},end=end),open('times.json','w'))
sh={s['id']:s for s in fcomp.SHL};print('end',round(end,1),'frames to render',sum(-(-p['n']//sh[p['id']]['st']) for p in out if 'st' in sh[p['id']]),'shots',len(out))
