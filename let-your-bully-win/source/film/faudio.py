import json,sys,os
src=open('../work/audio.py').read();P=json.load(open('planr.json' if os.path.exists('planr.json') else 'plan.json'));TOT=(P[-1]['f0']+P[-1]['n'])/24
head,rest=src.split("S={p['shot']",1);head=head.replace('D=20.0',f'D={TOT}');os.chdir('../work')
sfxpart=("S={p['shot']"+rest).split('# music')[0]
exec(head);exec(sfxpart.replace('riser(20-S','riser(20.-S'));os.chdir('../film')
import fcomp
S0=S;S={p['id']:p['f0']/24 for p in P};DU={p['id']:p['n']/24 for p in P};SH={s['id']:s for s in fcomp.SHL}
rv=rng.standard_normal(int(1.6*SR))*np.exp(-T(1.6)*3.2);rv=filt(rv,200,5000);rv/=np.sqrt((rv**2).sum())
def verb(x,w=.35): n=len(x)+len(rv);return (np.pad(x,(0,len(rv)))+w*np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(rv,n),n)).astype('float32')
def rumble(d,g=1): t=T(d);return (filt(rng.standard_normal(len(t)),25,160)*np.minimum(1,t/.1)*np.clip((d-t)/.4,0,1)*3*g).astype('float32')
def crash(d=1.6):
    t=T(d);x=filt(rng.standard_normal(len(t)),150,4500)*np.exp(-t*3);[x.__setitem__(slice(int(a*SR),None),x[int(a*SR):]+filt(rng.standard_normal(len(t)-int(a*SR)),200,3000)*np.exp(-T(d)[:len(t)-int(a*SR)]*18)*1.2) for a in rng.uniform(0,.9,12)];return np.tanh(x*1.4).astype('float32')
def glass():
    x=np.zeros(int(1.5*SR),'float32')
    for a in np.r_[0,rng.exponential(.18,34)]:
        if a<1.2: t=T(.3);f=rng.uniform(2200,7500);y=np.sin(2*np.pi*f*t)*np.exp(-t*rng.uniform(18,50))*rng.uniform(.2,1);i=int(a*SR);x[i:i+len(y)]+=y[:len(x)-i]
    return x/2.2
def crackle(): t=T(.5);return (filt(rng.standard_normal(len(t)),300,5000)*np.exp(-t*12)*(rng.random(len(t))>.0)*1.5+sum(np.r_[np.zeros(int(a*SR)),filt(rng.standard_normal(len(t)-int(a*SR)),900,6000)*np.exp(-T(.5)[:len(t)-int(a*SR)]*90)] for a in(.0,.05,.09,.17,.26))).astype('float32')
def heartb(): x=boom(.35,75,42,0);return np.r_[x[:int(.22*SR)],x].astype('float32')
def ding(f=880): t=T(1.0);return (sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(4+3*k))/(k+1) for k,h in enumerate((1,2.01,3.0)))*.5).astype('float32')
def ring(): t=T(.55);return ((np.sin(2*np.pi*880*t)+np.sin(2*np.pi*1108*t))*(np.sin(2*np.pi*22*t)>0)*.35).astype('float32')
def step(g=1): t=T(.12);return (filt(rng.standard_normal(len(t)),120,1400)*np.exp(-t*45)*2.2*g).astype('float32')
def engine(d): t=T(d);f=70+50*t/d;return np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR)+np.sin(4*np.pi*np.cumsum(f)/SR)+filt(rng.standard_normal(len(t)),100,900)*1.4)*np.minimum(1,t/.2+.3)*.6
def slide(): return whoosh(.55,300,2600,.6)
A=lambda id,x,u=0,g=.5,pan=0,dt=0: add(x,S[id]+u*DU[id]+dt,g,pan)
WHIP={}
for p in P: # from the picture's own effects
    id=p['id']
    for f in SH[id]['fx']:
        n,a=f[0],f[1:]
        if n in('burst','burstat'): u=0 if n=='burst' else a[2];A(id,punch(),u,.6);A(id,boom(.8,120,45,.3),u,.4)
        if n=='bwhit': A(id,boom(),a[0],.9);A(id,punch(),a[0],.6)
        if n=='shakeat' and a[1]>=18 and not any(q[0] in('burst','burstat','bwhit') for q in SH[id]['fx']): A(id,boom(1.2,110,36,.5),a[0],.65)
        if n=='shakeat' and a[1]<18: A(id,step(1.4),a[0],.7);A(id,boom(.4,90,50,.1),a[0],.3)
        if n=='stomp': [A(id,boom(.7,80,34,.2),k/a[0],.55) for k in range(a[0])]
        if n=='shake': add(rumble(DU[id]),S[id],.30+.02*a[0])
        if n in('crack',): A(id,crackle(),0,.45)
        if n in('allcrack',): A(id,crackle(),0,.4)
        if n=='glass': A(id,glass(),0,.7,dt=.05);A(id,crackle(),0,.5)
        if n=='lines' and id not in('B04','B06'): A(id,whoosh(.45),0,.25,dt=-.12)
        if n=='pulse': [A(id,heartb(),0,.7,dt=k*.59) for k in range(int(DU[id]/.59))]
        if n=='bubble': bed(S[id]+a[3]*DU[id],S[id]+DU[id],.10) if 'LIAR' not in a[0] else A(id,gasp,a[3],.45)
        if n=='confetti': bed(S[id]+(a[0]*DU[id] if a else 0),S[id]+DU[id],.13)
        if n in('count','tries'): A(id,tick(),0,.5);A(id,pop(500),0,.25)
        if n=='name': A(id,boom(1.6,90,30,.5),0,.8,dt=.12)
        if n=='daycard': A(id,boom(1.0,100,40,.4),0,.55)
        if n=='spark': [A(id,ding(f),0,.10,dt=.1+.09*k) for k,f in enumerate((1318,1568,2093))]
        if n=='flashes': [A(id,tick(),0,.35,rng.uniform(-.5,.5),dt=q) for q in np.arange(.1,DU[id],.27)]
        if n=='chalk': A(id,whoosh(.3,1500,6000,.5),0,.12);A(id,pop(900),0,.2,dt=.45)
        if n=='leaf': A(id,whoosh(.9,900,3500,.4),0,.10)
        if n=='wind': A(id,whoosh(1.0,400,2600,.4),0,.45)
        if n=='darken': add(rumble(DU[id],.7),S[id],.35)
        if n=='shadowgrow': A(id,riser(max(.4,DU[id]*.95)),0,.30)
        if n=='splash': A(id,crash(2.0),0,.55,dt=.25)
        if n=='pat': A(id,step(1.2),a[2],.6);A(id,pop(260),a[2],.25)
        if n=='eyes': A(id,boom(1.4,70,30,.1),a[2],.8)
        if n=='eyes2': A(id,boom(1.6,70,28,.1),.12,.8)
        if n=='zzz': pass
for id,x,u,g in (('A06',crash(2),0,.4),('A07',crash(2.6),0,.7),('A08',rumble(1.5),0,.2),('A14',whoosh(1.4,80,900,.3),0,.5),('A16',boom(1.2,60,30,.1),0,.7),('B01',whoosh(.3),.1,.3),('B03',slide(),.05,.25),('B06',whoosh(.7,300,2500,.5),0,.35),('B07',crackle(),.3,.5),('C04',ding(1175),.0,.2),('C04',ding(1175),.45,.2),('C08',whoosh(.8,500,2500,.5),.1,.25),('C08',pop(300),.62,.25),('C10',whoosh(.3),-.1,.4),('D01',engine(DU['D01']),0,.5),('D02',engine(DU['D02']),0,.4),('D04',engine(DU['D04']),0,.55),('D05',crash(2.2),0,.75),('D05',clang(),0,.5),('D06',crackle(),.2,.2),('E03',pop(400),0,.1),('E06',crash(2.8),.2,.7),('E07',tick(),.10,.6),('E09',boom(1.6,80,30,.4),.4,.7),('F01',step(),.1,.7),('F01',step(),.25,.7),('F01',step(),.4,.7),('F08',slide(),.1,.25),('F10',slide(),0,.25),('F11',slide(),0,.25),('F12',slide(),0,.25),('F13',slide(),0,.35),('F13',ding(1046),.7,.18),('G02',engine(DU['G02']),0,.4),('G03',clang(),.42,.8),('G03',boom(1,90,40,.6),.42,.5),('G05',clang(),.32,.6),('G05',crackle(),.34,.5),('G11',whoosh(1.0,80,700,.5),.1,.3),('G13',step(),.1,.4),('G13',step(),.3,.4),('G13',step(),.5,.4),('G13',step(),.7,.4),('H01',crash(2.6),.05,.75),('H02',boom(1.2,70,30,.2),0,.4),('I07',whoosh(.6,120,900,.6),.1,.35),('I07',boom(.8,130,50,.8),.62,.7),('J06',pop(240),.52,.3),('J08',crash(2.8),0,.9),('J08',boom(),.22/DU['J08'],.9),('J08',boom(1.2),.63/DU['J08'],.8),('J08',boom(1.2),1.04/DU['J08'],.8),('J13',step(),.3,.4),('J13',step(),.6,.4),('K01',step(),.3,.7),('K02',step(1.6),.55,.7),('K08',step(),.75,.4),('K10',clang(),.42,.5),('K13',ding(440),0,.12),('K15',whoosh(.8,150,2500,.7),.1,.5),('L01',riser(max(.5,DU['L01'])),0,.45),('L01',whoosh(.7,200,3500,.6),.1,.5),('L05',whoosh(.8),0,.5),('L07',slide(),.1,.4),('M02',boom(1.6,70,26,.3),.28,.8),('M02',clang(),.55,.3),('M03',rumble(DU['M03'],1.5),0,.7),('M03',crackle(),.25,.6),('M05',riser(max(.4,DU['M05']*.36)),0,.7),('M07',boom(3.0,60,22,.5),.08,1.1),('M07',rumble(max(2,DU['M07']),1.5),.1,.6),('N04',step(),.1,.4),('N04',step(),.27,.4),('N04',step(),.44,.4),('N05',whoosh(.3),0,.3),('N08',boom(.7,130,55,.7),.62,.6),('N09',tick(),.5,.8),('N09',ding(784),.55,.25),('N10',whoosh(1.2,700,3000,.5),.1,.14),('N11',whoosh(.4,400,3000,.5),0,.2),('N11',boom(1.6,80,28,.4),.62,.8),('N12',pop(1200),.0,.4)): A(id,x,u,g)
A('N12',tick(),0,.9,dt=1.15);[A('D11',ring(),0,.35,dt=k*.9) for k in range(int(DU['D11']/.9)+1) if k*.9+.5<DU['D11']+.4]
for k in range(9): A('E03',pop(420+45*k),0,.22,dt=(.06+.085*k*.9)*DU['E03'])
for a in('A15','A17','B14','D07','D13','D14','E04','J09','J10','K05','N07','N08'): bed(S[a],S[a]+DU[a],.09)
bed(S['J01'],S['J02']+DU['J02'],.12)
A('J01',whoosh(.8,200,2500,.9),0,.5);A('J03',boom(),0,1.0,dt=.10);A('J03',punch(),0,.55,dt=.10)
[A(x,whoosh(.28,400,3500,.8),0,.16,dt=-.14) for x in S if x!='A01' and (int(x[1:3])%4==0) and not any(f[0]=='hush' for f in SH[x]['fx'])]
# silences: the hold before a surprise
mus=np.zeros((N,),'float32')
def note(f,d,kind):
    t=T(d)
    if kind=='pl': return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*3)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*6))*np.exp(-t*2.6)*np.minimum(1,t/.004)
    if kind=='pad': return sum(np.sin(2*np.pi*f*q*t+q)+.4*np.sin(4*np.pi*f*q*t) for q in(.997,1,1.004))/3*np.sin(np.pi*np.clip(t/d,0,1))**.6
def mput(x,s,g): i=int(s*SR);x=x[:max(0,N-i)];mus[i:i+len(x)]+=(x*g).astype('float32')
H=lambda s:55*2**(s/12)
CHD=dict(sad=[(5,[17,20,24]),(1,[13,17,20]),(8,[15,20,24]),(3,[15,19,22])],warm=[(8,[20,24,27]),(3,[19,22,27]),(5,[17,20,24]),(1,[17,20,25])],dread=[(5,[17,20,23])]*4)
def section(kind,a,b,g=1):
    if kind in('sad','warm','dread'):
        B=60/(76 if kind!='dread' else 60);n=0;s=a;buf0=mus.copy() if 0 else None
        while s<b:
            r,c=CHD[kind][n%4];d=min(4*B*1.15,b-s+.4)
            if d<.5: break
            mput(note(H(r),d,'pad'),s,.34*g);[mput(note(H(q),d,'pad'),s,.13*g) for q in c]
            if kind!='dread':
                for k,q in enumerate((0,1,2,1,2,1,0,1) if kind=='sad' else (0,2,1,2,0,2,1,2)):
                    if s+k*B/2<b: mput(verb(note(H(c[q]+12),1.4,'pl').astype('float32'),.5),s+k*B/2,.20*g)
            else:
                for k in(0,2):
                    if s+k*B<b: mput(boom(.9,60,32,0),s+k*B,.5*g)
            s+=4*B;n+=1
    else:
        bpm=dict(pulse=112,fight=136)[kind];b8=30/bpm;k=0;s=a
        while s<b:
            d=T(b8*.95);f=[73.42,73.42,58.27,65.41][int(k/8)%4];e=np.exp(-d*7);x=np.tanh(1.5*sum(np.sin(2*np.pi*f*h*d)/h for h in(1,2,3,4)))*e*.5
            if k%4==0 or (kind=='fight' and k%8==6): x+=np.sin(2*np.pi*np.cumsum(45+110*np.exp(-d*35))/SR)*np.exp(-d*9)*.9
            if k%2: x+=filt(rng.standard_normal(len(d)),5000,12000)*np.exp(-d*55)*.35
            if k%8==4 and kind=='fight': x+=filt(rng.standard_normal(len(d)),400,6000)*np.exp(-d*22)*.9
            x+=np.sign(np.sin(2*np.pi*f*[1,1.5,2,1.2][k%4]*4*d))*np.exp(-d*14)*.06
            mput(x,s,g);s+=b8;k+=1
E_=lambda id:S[id]+DU[id]
HIT=S0['s03']+.2
MS=[('pulse',0,HIT),('pulse',S0['s08'],S0['s14']),('pulse',S['A02'],S['A04'],.8),('dread',S['A07'],S['A08']),('sad',S['A08'],S['A14']),('dread',S['A14'],E_('A18')),('pulse',S['B01'],S['B11'],.8),('sad',S['B11'],S['C04']),('sad',S['C04'],S['C07']),('warm',S['C08'],S['C10']),('pulse',S['C10'],S['C11'],.8),('fight',S['D01'],S['D05'],.9),('pulse',S['D07'],S['D09'],.8),('sad',S['D09'],S['E01']),('dread',S['E01'],S['E02']),('dread',S['E02'],E_('E09')),('sad',S['F01'],S['F07']),('warm',S['F07'],E_('F15')),('dread',S['G01'],S['G06']),('dread',S['G07'],S['G08']),('sad',S['G12'],E_('G15')),('dread',S['H01'],S['H03']),('sad',S['H03'],S['H08']),('pulse',S['H08'],S['I01'],.8),('sad',S['I01'],S['I05']),('pulse',S['I05'],S['I07'],.8),('pulse',S['I08'],S['J01'],1),('fight',S['J01'],S['J03']),('warm',S['J05'],S['J08'],.8),('pulse',S['J09'],S['J11'],.9),('dread',S['J12'],S['K03']),('sad',S['K05'],S['K07']),('dread',S['K07'],S['K08']),('dread',S['K10'],S['K15']),('fight',S['K15'],S['K16'],.8),('fight',S['L01'],S['L04']),('sad',S['L08'],S['L11']),('dread',S['M01'],S['M02']),('fight',S['M02'],S['M05'],1.1),('sad',S['M08'],S['M10']),('warm',S['M10'],S['N04']),('pulse',S['N04'],S['N05']+.8,.6),('warm',S['N06'],S['N09']+.55*DU['N09']),('dread',S['N10'],E_('N12'),1.2)]
for m in MS: section(*m)
vo=np.zeros(N,'float32')
for f,o in (('../vo/narration.wav',.25),('../vo2/narration.wav',20.35)):
    if os.path.exists(f): v=rd(f);i=int(o*SR);v=v[:N-i];vo[i:i+len(v)]+=v
env=np.convolve(abs(vo),np.ones(4800)/4800,'same') if N<3e6 else (lambda c:(c[4800:]-c[:-4800])/4800)(np.cumsum(np.pad(abs(vo).astype('float64'),(2400,2400+0))))[:N]
env=np.pad(env,(0,N-len(env)));du=1-.55*np.clip(env/.03,0,1);c=np.cumsum(np.pad(du,(1200,1200),'edge'));du=(c[2400:]-c[:-2400])/2400;du=du[:N]
mix[int(20*SR):]*=1
t=np.arange(N)/SR
sfx=mix*(1-.38*np.clip(env/.03,0,1))[:,None];o=sfx*.55+(mus*du*.17)[:,None]+(vo*2.6)[:,None];o*=np.minimum(1,(D-t)/.5)[:,None]
o=np.nan_to_num(o).astype('float32')
def ff(af,out):
    return subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',af]+out,input=o.tobytes(),capture_output=True).stderr.decode()
import re
rm=filt(np.random.default_rng(5).standard_normal(N),60,900);rm=rm/np.sqrt((rm**2).mean())*10**(-44/20);o=o+np.stack([rm,np.roll(rm,4801)],1).astype('float32')
C='acompressor=threshold=-14dB:ratio=3:attack=8:release=160'
L=lambda r:float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
g=0
for _ in range(3): g+=-14-L(ff(f'{C},volume={g}dB,alimiter=limit=.80:attack=4:release=80:level=0,ebur128',['-f','null','-']))
ff(f'{C},volume={g}dB,alimiter=limit=.80:attack=4:release=80:level=0',['-ar','48000','-y','mix.wav']);print('gain',g,D)
