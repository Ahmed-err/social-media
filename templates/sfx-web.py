# Synthesized SFX + original music for the "what happens when you open a website" video.
# Usage: python3 sfx-web.py out.wav
import sys, wave, numpy as np
SR=44100; DUR=23.5; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(3)
sfx=np.zeros(N)
def put(t0,sig,v):
    i0=int(t0*SR); n=min(len(sig),N-i0)
    if n>0: sfx[i0:i0+n]+=sig[:n]*v
def tt(d): return np.arange(int(d*SR))/SR
def env(x,a,d): return np.where(x<a,x/a,np.exp(-(x-a)/d))
def click(t0,v=.3,f=1800): x=tt(.05); put(t0,(np.sin(2*np.pi*f*x)+.5*rng.uniform(-1,1,len(x)))*env(x,.0005,.012),v)
def key(t0,v=.22): x=tt(.06); put(t0,(np.sin(2*np.pi*(2600+rng.integers(-300,300))*x)*.6+rng.uniform(-1,1,len(x))*.4)*env(x,.0005,.01),v)
def thock(t0,v=.6): x=tt(.25); put(t0,(np.sin(2*np.pi*(90+200*np.exp(-x*40))*x)+.3*rng.uniform(-1,1,len(x))*env(x,.001,.01))*env(x,.002,.06),v)
def whoosh(t0,d=.5,v=.22,up=True):
    x=tt(d); n=rng.uniform(-1,1,len(x)); y=np.zeros_like(n); p=x/d
    c=(.02+.25*p) if up else (.27-.25*p); acc=0.0; acc2=0.0
    for i in range(len(n)): acc+=c[i]*(n[i]-acc); acc2+=c[i]*(acc-acc2); y[i]=acc2
    put(t0,y*4*np.sin(np.pi*np.clip(p,0,1))**1.5,v)
def ding(t0,v=.25,f=1318.5):
    x=tt(1.2); put(t0,(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2*f*x)+.2*np.sin(2*np.pi*1.5*f*x))*env(x,.002,.35),v)
def blip(t0,v=.18,f=1200,f2=1800): x=tt(.12); put(t0,np.sin(2*np.pi*(f+(f2-f)*x/.12)*x)*env(x,.002,.04),v)
def boom(t0,v=.55): x=tt(1.4); put(t0,np.sin(2*np.pi*(38+40*np.exp(-x*8))*x)*env(x,.005,.5)+.15*rng.uniform(-1,1,len(x))*env(x,.001,.05),v)
def lockclk(t0,v=.35):
    x=tt(.08); put(t0,(np.sin(2*np.pi*900*x)+rng.uniform(-1,1,len(x))*.6)*env(x,.0005,.015),v)
    put(t0+.06,(np.sin(2*np.pi*1400*x)+rng.uniform(-1,1,len(x))*.5)*env(x,.0005,.012),v*.8)
def riser(t0,d,v=.07): x=tt(d); put(t0,np.sin(2*np.pi*(200+700*(x/d)**2)*x)*(x/d)**2,v)
def tape_stop(t0,v=.3): x=tt(.4); put(t0,np.sin(2*np.pi*(300*np.exp(-x*6))*x)*np.exp(-x*5),v)
# typing
for i,c in enumerate(range(11)): key(0.35+i*0.073,.2)
thock(1.45,.7); boom(1.47,.5); tape_stop(1.5,.25)
riser(2.6,.5,.06); whoosh(3.0,.8,.3); 
for a in (3.5,3.7): blip(a,.12,700,1100)
whoosh(5.38,.6,.2); blip(6.45,.2,1500,2200)
blip(7.5,.12,1800,1800); whoosh(7.98,.6,.2); ding(9.05,.2,1568)
whoosh(9.8,.55,.16); 
for a in (10.5,10.7,10.9): blip(a,.08,900,1300)
lockclk(11.3,.4); ding(11.45,.18,1975.5)
for i in range(4): whoosh(12.7+i*.38,.5,.12); blip(13.7+i*.38,.13,1300+i*150,1700+i*150)
whoosh(15.0,.6,.24)
for i in range(6): blip(15.7+i*.3,.14,1000+i*120,1400+i*120)
whoosh(18.0,.6,.24,False); ding(18.35,.2,1318.5)
whoosh(20.25,.6,.28); boom(20.4,.45); blip(21.45,.18,1200,2000); ding(21.85,.15,1760)
sfx*=np.clip((DUR-t)/1.0,0,1)
# ---------- music: 110 bpm, D minor -> F major lift
BEAT=60/110
def hz(n):
    names={'C':-9,'C#':-8,'D':-7,'D#':-6,'E':-5,'F':-4,'F#':-3,'G':-2,'G#':-1,'A':0,'A#':1,'B':2}
    return 440*2**((names[n[:-1]]+12*(int(n[-1])-4))/12)
def win(a,b,att=.35,rel=.45):
    g=np.minimum(np.clip((t-a)/att,0,1),np.clip((b+rel-t)/rel,0,1)); return g*g*(3-2*g)
def saw(f,h,det=0,ph=0):
    o=np.zeros(N)
    for k in range(1,h+1): o+=np.sin(2*np.pi*k*f*(1+det)*t+ph*k)/k
    return o
ch=[(0,1.5,['D3','F3','A3'],None,[],2),
    (1.5,3.0,['D3','F3','A3'],None,[],2),           # freeze: pad only
    (3.0,5.0,['A#2','D3','F3'],'A#1',['A#4','D5','F5','D5'],4),
    (5.0,7.4,['D3','F3','A3'],'D2',['D5','F5','A5','F5'],4),
    (7.4,9.6,['C3','E3','G3'],'C2',['C5','E5','G5','E5'],4),
    (9.6,12.4,['A#2','D3','F3'],'A#1',['A#4','D5','F5','A5'],5),
    (12.4,15.0,['F3','A3','C4'],'F1',['F4','A4','C5','F5'],5),
    (15.0,18.0,['C3','E3','G3','A#3'],'C2',['C5','E5','G5','A#5'],5),
    (18.0,20.3,['F3','A3','C4','E4'],'F1',['F5','C5','A4','C5'],6),
    (20.3,23.5,['A#2','D3','F3','A3'],'A#1',[],4)]
L=np.zeros(N); R=np.zeros(N)
for a,b,notes,_,_,br in ch:
    g=win(a,b)*.09
    for nt in notes:
        f=hz(nt); L+=g*saw(f,br,-.004,.3)/len(notes)*2.2; R+=g*saw(f,br,.004,1.1)/len(notes)*2.2
bass=np.zeros(N)
for a,b,_,bn,_,_ in ch:
    if not bn: continue
    f=hz(bn); s=a
    while s<b-.01:
        i0=int(s*SR); i1=min(N,int((s+BEAT/2)*SR)); x=t[i0:i1]-s
        bass[i0:i1]+=np.exp(-x*8)*np.clip(x/.004,0,1)*(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2*f*x))
        s+=BEAT/2
L+=bass*.3; R+=bass*.3
al=np.zeros(N); ar=np.zeros(N)
for a,b,_,_,arp,br in ch:
    if not arp: continue
    s=a; i=0
    while s<b-.01:
        f=hz(arp[i%len(arp)]); i0=int(s*SR); i1=min(N,int((s+.4)*SR)); x=t[i0:i1]-s
        v=np.exp(-x*13)*np.clip(x/.002,0,1)*(np.sin(2*np.pi*f*x)+.25*np.sin(2*np.pi*3*f*x))*.06
        al[i0:i1]+=v*(1 if i%2==0 else .6); ar[i0:i1]+=v*(.6 if i%2==0 else 1)
        s+=BEAT/4; i+=1
d=int(BEAT*.75*SR)
L+=al; R+=ar; L[d:]+=ar[:-d]*.3; R[d:]+=al[:-d]*.3
# kick + hat (off during freeze 1.5-3.0)
for k in np.arange(3.0,DUR-1.2,BEAT):
    i0=int(k*SR); x=tt(.3); sig=np.sin(2*np.pi*(45+90*np.exp(-x*30))*x)*env(x,.003,.12)
    n=min(len(sig),N-i0); L[i0:i0+n]+=sig[:n]*.35; R[i0:i0+n]+=sig[:n]*.35
    j0=int((k+BEAT/2)*SR); h=rng.uniform(-1,1,int(.06*SR))*env(tt(.06),.001,.015); m=min(len(h),N-j0)
    if m>0: L[j0:j0+m]+=h[:m]*.05; R[j0:j0+m]+=h[:m]*.05
ph=((t-3.0)%BEAT)/BEAT; pump=np.where(t>3.0,1-.4*np.exp(-ph*7),1.0)
L*=pump; R*=pump
fade=np.clip(t/.2,0,1)*np.clip((DUR-t)/1.6,0,1); L*=fade; R*=fade
mus=np.stack([L,R],1); mus/=np.abs(mus).max()+1e-9
mix=np.stack([sfx,sfx],1)/(np.abs(sfx).max()+1e-9)*.85+mus*.42
mix*=.89/(np.abs(mix).max()+1e-9)
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
print('ok')
