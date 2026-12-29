import shots20 as X,sys
from shots20 import *
A=dict(a=((1.6,-10.2,4.6),(1.75,0,6.55),27,-3),b=((-.2,-9.0,4.9),(.85,0,6.45),25,-5))
def mk(k):
    def s():
        B,H,K=fight(ex_k='shock' if k=='a' else 'angry',ex_h='bored');
        c=camera((0,0,0),(1,1,1));p,to,l,r=A[k];return lambda t,u:setcam(c,p,to,l,r)
    return s
k=sys.argv[1];pc=int(sys.argv[2]);sm=int(sys.argv[3]);X.SHOTS['th']=mk(k);go,S=build('th',1920,1080,sm,2)
S.render.resolution_percentage=pc;S.cycles.samples=sm;frame(go,S,0,0,f'th_{k}','bf')
