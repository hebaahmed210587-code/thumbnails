import shots20 as X,sys,json,os,time
from shots20 import *
plan=json.load(open('plan.json'));os.makedirs('fr',exist_ok=True)
def run(n,only=None,th=1,scale=1.0):
    N=next(p['n'] for p in plan if p['shot']==n);go,S=build(n,1920,1080,4,th);A={};ts=time.time()
    has_b=any(o.get('lay')=='b' for o in bpy.data.objects)
    for i in (only or range(N)):
        t=i/FPS;u=i/max(1,N-1);out=f'fr/{n}_{i:03d}'
        if os.path.exists(out+'_f.png') and not only: 
            pass
        for p in 'bf':
            if p=='b' and not has_b: continue
            S.render.resolution_percentage=int((50 if p=='b' else 75)*scale)
            S.cycles.samples=2 if p=='b' else 4
            if not only and os.path.exists(f'{out}_{p}.png'): go(t,u);continue
            frame(go,S,t,u,out,p)
        if n in('s01','s03','s05'): A[f'{n}_{i:03d}']=anchor(S,X.TIP)
        if n[:3]=='s10': A[f'{n}_{i:03d}']=anchor(S,(1.0 if n!='s10b' else -1.0,-.7,5.6))
        if n=='s14':
            q=[anchor(S,p) for p in X.GEYE['P']];cc=anchor(S,X.GEYE['c']);A[f'{n}_{i:03d}']=(cc[0],cc[1],(max(y for _,y in q)-min(y for _,y in q))/2)
        print(n,i,N,round(time.time()-ts,1),flush=True)
    json.dump(A,open(f'fr/an_{n}.json','w'))
if __name__=='__main__':
    only=[int(x) for x in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else None
    for n in sys.argv[1:]: run(n,only,int(os.environ.get('TH','1')))
