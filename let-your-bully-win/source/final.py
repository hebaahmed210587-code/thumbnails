import json,glob,sys,os
from multiprocessing import Pool
A={};[A.update(json.load(open(f))) for f in glob.glob('fr/an_*.json')];json.dump(A,open('fr/anchor.json','w'))
import comp;from comp import *
PL=json.load(open('plan.json'));TM={x['id']:x for x in json.load(open('../vo/timing.json'))}
CAP=[]
def cap(i,parts):
    s,e=TM[i]['start']+.25,TM[i]['end']+.25;n=sum(len(p) for p in parts);t=s
    for p in parts: d=(e-s)*len(p)/n;CAP.append((t,t+d,p));t+=d
    CAP[-1]=(CAP[-1][0],e+.18,CAP[-1][2])
cap('a1',['The strongest man alive','just threw his hardest punch']);cap('a2',['You stopped it','with one finger']);cap('a3',['Nobody saw you']);cap('a4',['They think the boy','in front of you did it']);cap('a5',['His name is Brock']);cap('a6',['He has beaten you up','for ten years']);cap('a7',['And you let him']);cap('a8',['Every single time'])
WH={'s02':-1,'s08':1,'s10a':-1,'s10b':1,'s10c':-1,'s13':1}  # whip cuts
def one(g):
    p=next(p for p in PL if p['f0']<=g<p['f0']+p['n']);i=g-p['f0'];N=p['n'];im=compose(p['shot'],i,N,i/24,i/(N-1))
    if p['shot'] in WH and i<3: im=whip(im,WH[p['shot']]*[620,300,110][i])
    nx=next((q for q in PL if q['f0']==p['f0']+N),None)
    if nx and nx['shot'] in WH and N-i<=2: im=whip(im,WH[nx['shot']]*[420,170][N-i-1])
    t=g/24
    for a,b,s in CAP:
        if a<=t<b: im=caption(im,s,t-a)
    im.save(f'out/{g:04d}.jpg',quality=95);return g
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    with Pool(4) as P: print(len(P.map(one,range(480) if len(sys.argv)<2 else eval(sys.argv[1]),chunksize=6)))
