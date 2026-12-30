import numpy as np,json,subprocess
SR=48000;D=20.0;N=int(SR*D);rng=np.random.default_rng(3);mix=np.zeros((N,2),'float32');mus=np.zeros(N,'float32')
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'float32').copy()
def filt(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=1/(1+(f/hi)**6)*(1-1/(1+(f/max(lo,1))**6));return np.fft.irfft(X*g,len(x)).astype('float32')
def add(x,t,g=1,pan=0,buf=None):
    i=int(t*SR)
    if i<0: x=x[-i:];i=0
    x=x[:N-i];mix[i:i+len(x),0]+=x*g*min(1,1-pan);mix[i:i+len(x),1]+=x*g*min(1,1+pan)
T=lambda d:np.arange(int(d*SR))/SR
def whoosh(d,lo=300,hi=3500,pk=.7):
    t=T(d);x=rng.standard_normal(len(t));o=np.zeros(len(t));K=8
    for k in range(K): c=lo*(hi/lo)**(k/(K-1));b=filt(x,c*.7,c*1.4);p=(k+.5)/K*pk;o+=b*np.exp(-((t/d-p)/.16)**2)
    return (o/abs(o).max()*np.clip(t/.02,0,1)*np.clip((d-t)/.06,0,1)).astype('float32')
def boom(d=1.8,f0=130,f1=34,click=.7):
    t=T(d);f=f1+(f0-f1)*np.exp(-t*14);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6);n=filt(rng.standard_normal(len(t)),60,2600)*np.exp(-t*26);x=np.tanh(1.8*x+click*3*n);return (x*np.clip((d-t)/.2,0,1)).astype('float32')
def punch():
    t=T(.35);x=np.sin(2*np.pi*np.cumsum(55+170*np.exp(-t*40))/SR)*np.exp(-t*16);n=filt(rng.standard_normal(len(t)),500,5000)*np.exp(-t*60);return np.tanh(2*x+5*n).astype('float32')
def clang():
    t=T(.8);return (sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*(7+k)) for k,f in enumerate((310,523,811,1190,1730)))/5+filt(rng.standard_normal(len(t)),200,3000)*np.exp(-t*30)*.8).astype('float32')
def pop(f=700): t=T(.09);return (np.sin(2*np.pi*np.cumsum(f*(1+1.2*t/.09))/SR)*np.exp(-t*38)).astype('float32')
def tick(): t=T(.03);return (filt(rng.standard_normal(len(t)),1500,7000)*np.exp(-t*200)*2).astype('float32')
def riser(d): t=T(d);return (filt(rng.standard_normal(len(t)),700,6000)*(t/d)**2.5*.8+np.sin(2*np.pi*np.cumsum(90+260*(t/d)**2)/SR)*(t/d)**2*.35).astype('float32')
S={p['shot']:p['f0']/24 for p in json.load(open('plan.json'))};HIT=S['s03']+.20
cr=rd('../sfx/crowd.wav');cr/=abs(cr[:int(9*SR)]).max();seg=lambda a,b:cr[int(a*SR):int(b*SR)]*np.minimum(1,np.minimum(np.arange(int(b*SR)-int(a*SR))/2400,(int(b*SR)-int(a*SR)-np.arange(int(b*SR)-int(a*SR)))/9600))
cheer=seg(6.7,8.3);gasp=seg(0,1.9)
def bed(t0,t1,g): # many overlapped, detuned copies of the small crowd make a big one
    t=t0-.4
    while t<t1:
        r=rng.uniform(.75,1.25);x=np.interp(np.arange(0,len(cheer),r),np.arange(len(cheer)),cheer).astype('float32');w=np.hanning(len(x));x=x*w;m=np.arange(len(x))/SR+t;x=x*np.interp(m,[t0,t0+.25,t1-.12,t1],[0,1,1,0]).astype('float32');add(x,t,g,rng.uniform(-.6,.6));t+=.13
bed(0,HIT,.16);add(riser(HIT),0,.30);add(whoosh(.8,200,2500,.9),.75,.5,.4);add(whoosh(.45),S['s02']-.12,.45,-.3)
add(whoosh(.5,250,4500,.9),HIT-.42,.8,.3);add(boom(),HIT,1.0);add(punch(),HIT,.55);add(filt(rng.standard_normal(int(1.2*SR)),400,2500)*np.exp(-T(1.2)*5),HIT+.03,.10)
add(whoosh(1.3,120,900,.35),S['s05'],.45);add(gasp,S['s05']+.12,.38,-.3);add(gasp[::1],S['s06'],.20,.4)
add(tick(),S['s07'],.6);[add(pop(f),S['s07']+t,.22,p) for f,t,p in((620,.1,-.3),(760,.45,-.3),(900,.8,-.3))]
bed(S['s07'],S['s08'],.05);bed(S['s08'],S['s09'],.10);bed(S['s09'],S['s10a'],.26);add(boom(.9,110,45,.3),S['s09'],.5);add(pop(320),S['s08']+.28*2.1,.25)
for k,pn in(('s10a',.2),('s10b',-.2),('s10c',.2)): add(whoosh(.28,300,4000,.8),S[k]-.16,.45,pn);add(punch(),S[k]+.05,.75,pn);add(clang(),S[k]+.22,.20,pn)
add(whoosh(.5,150,900),S['s13']+.40*1.75,.22);add(punch(),S['s11']+.03,.45);[add(tick(),S['s11']+.02+.6*(q/22)**1.3,.35) for q in range(22)];add(boom(.8,120,45,.4),S['s11']+.62,.5)
add(riser(20-S['s14']),S['s14'],.28);[add(boom(.35,75,42,.0),S['s14']+t,.35) for t in(.2,.42,1.05,1.27)]
# music: low pulse, silent from the hit to the phone
bpm=112;b=60/bpm;t=T(D);root=lambda k:[36.71*2,36.71*2,29.14*2,32.70*2][k%4];st=int(D/(b/2))
for q in range(st):
    s=q*b/2
    if HIT-.05<s<S['s08'] or s>S['s14']: continue
    d=T(b/2*.95);f=root(int(s/(4*b)));e=np.exp(-d*7);x=np.tanh(1.5*sum(np.sin(2*np.pi*f*h*d)/h for h in(1,2,3,4)))*e*.5
    if q%4==0: x[:len(d)]+=np.sin(2*np.pi*np.cumsum(45+110*np.exp(-d*35))/SR)*np.exp(-d*9)*.8
    if q%2: x+=filt(rng.standard_normal(len(d)),5000,12000)*np.exp(-d*55)*.35
    nt=[1,1.5,2,1.2][q%4]*4;x+=np.sign(np.sin(2*np.pi*f*nt*d))*np.exp(-d*14)*.06
    i=int(s*SR);x=x[:N-i];mus[i:i+len(x)]+=x
vo=np.zeros(N,'float32');v=rd('../vo/narration.wav');i=int(.25*SR);v=v[:N-i];vo[i:i+len(v)]=v
env=np.convolve(abs(vo),np.ones(4800)/4800,'same');du=1-.55*np.clip(env/.03,0,1);du=np.convolve(du,np.ones(2400)/2400,'same')
sfx=mix*(1-.38*np.clip(env/.03,0,1))[:,None];o=sfx*.55+(mus*du*.17)[:,None]+(vo*2.6)[:,None];o*=np.minimum(1,(D-t)/.12)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','mix.wav'],input=o.astype('float32').tobytes(),check=True);print(abs(o).max())
