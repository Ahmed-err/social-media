# Original score + sound design for the "0.05s test" reel. Everything synthesized here, nothing sampled.
import sys,wave,numpy as np
SR=44100;J=__import__('json').load(open('warp.json'));WT=np.array(J['w']);W=lambda t:float(np.interp(t,np.arange(len(WT))*J['step'],WT));RAW=False;DUR=J['T'];N=int(SR*DUR);rng=np.random.default_rng(5);B=.6;G0=8.6
tt=lambda d:np.arange(int(d*SR))/SR
env=lambda x,a,d:np.where(x<a,x/max(a,1e-6),np.exp(-(x-a)/d))
def band(s,lo,hi):
    F=np.fft.rfft(s);f=np.fft.rfftfreq(len(s),1/SR)
    return np.fft.irfft(F/(1+(np.maximum(lo,1)/np.maximum(f,1e-3))**6)**.5/(1+(f/hi)**6)**.5,len(s))
nz=lambda n:rng.standard_normal(n)
class Bus:
    def __init__(s):s.b=np.zeros((2,N))
    def put(s,t,x,v=1,p=0):
        i=int((t if RAW else W(max(t,0)))*SR)
        if i<0:x=x[-i:];i=0
        n=min(len(x),N-i)
        if n>0:s.b[0,i:i+n]+=x[:n]*v*np.cos((p+1)*np.pi/4);s.b[1,i:i+n]+=x[:n]*v*np.sin((p+1)*np.pi/4)
def rev(b,secs,damp,mix,seed=1):
    r=np.random.default_rng(seed);o=np.empty_like(b);n=int(secs*SR)
    for c in(0,1):
        ir=band(r.standard_normal(n)*np.exp(-np.arange(n)/SR*damp),180,6500);ir/=np.sqrt((ir**2).sum());L=1<<(N+n).bit_length()
        o[c]=np.fft.irfft(np.fft.rfft(b[c],L)*np.fft.rfft(ir,L),L)[:N]
    return b+o*mix
hz=lambda m:440*2**((m-69)/12)
drum,bass,mus,fx,wet=Bus(),Bus(),Bus(),Bus(),Bus()
# ---- instruments
def kick(t,v=1):
    x=tt(.45);drum.put(t,np.sin(2*np.pi*(46*x+ (110/30)*(1-np.exp(-30*x))))*env(x,.002,.13)+band(nz(len(x)),1500,6000)*env(x,.0005,.006)*.35,v)
def clap(t,v=.4):
    x=tt(.3);n=band(nz(len(x)),900,6500);e=sum(np.where(x>=d,np.exp(-(x-d)/(.012 if d<.02 else .07)),0) for d in(0,.01,.021));wet.put(t,n*e,v,.05)
def hat(t,v=.1,d=.025):x=tt(.12);drum.put(t,band(nz(len(x)),7500,15000)*env(x,.001,d),v,rng.uniform(-.35,.35))
def sub(t,m,d,v=.5):
    x=tt(d);f=hz(m);bass.put(t,np.tanh(1.6*(np.sin(2*np.pi*f*x)+.22*np.sin(4*np.pi*f*x)))*np.minimum(1,x/.008)*np.clip((d-x)/.05,0,1)*np.exp(-x*.9),v)
def felt(t,m,v=.2,p=0,d=1.8):
    x=tt(d);f=hz(m);s=sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*x)*np.exp(-x*(1.6+k*1.3)) for k,a in((1,1),(2,.45),(3,.22),(4,.1),(5,.05)));wet.put(t,s*np.minimum(1,x/.004)+band(nz(len(x)),300,1800)*env(x,.001,.012)*.12,v,p)
def pad(t,ms,d,v=.05,cut=900):
    if not RAW:d=W(min(57,t+d))-W(t)
    x=tt(d);e=np.minimum(1,x/1.2)*np.clip((d-x)/1.0,0,1)
    for i,m in enumerate(ms):
        for q in(-1,1):
            f=hz(m)*(1+q*.0035);s=sum(np.sin(2*np.pi*f*k*x+rng.uniform(0,6))/k for k in range(1,8));wet.put(t,band(s,60,cut)*e,v,q*.75)
def drone(t,m,d,v=.12):
    d=W(min(57,t+d))-W(t)
    x=tt(d);f=hz(m);s=np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.004*x)+.3*np.sin(4*np.pi*f*x);bass.put(t,s*(.75+.25*np.sin(2*np.pi*.23*x))*np.minimum(1,x/.6)*np.clip((d-x)/.5,0,1),v)
# ---- effects
def heart(t,v=.7):
    for o,k in((0,1),(.23,.65)):x=tt(.35);fx.put(t+o,np.sin(2*np.pi*(44*x+2*(1-np.exp(-25*x))))*env(x,.006,.09),v*k)
def boom(t,v=.9,d=1.1):
    x=tt(3);wet.put(t,np.tanh(1.5*np.sin(2*np.pi*(34*x+5*(1-np.exp(-9*x)))))*env(x,.003,d*.45)+band(nz(len(x)),70,900)*env(x,.002,.16)*.8+band(nz(len(x)),1500,8000)*env(x,.001,.05)*.35,v)
def whoosh(t,d=.4,v=.3,lo=350,hi=4200,a=-.7,b=.7):
    x=tt(d);p=x/d;n=band(nz(len(x)),lo,hi)*np.sin(np.pi*p**1.5)**2;i=int(W(t)*SR);m=min(len(n),N-i);pan=np.linspace(a,b,len(n))[:m];fx.b[0,i:i+m]+=n[:m]*v*np.cos((pan+1)*np.pi/4);fx.b[1,i:i+m]+=n[:m]*v*np.sin((pan+1)*np.pi/4)
def riser(t0,t1,v=.25,tone=True):
    d=W(t1)-W(t0);x=tt(d);p=x/d;s=band(nz(len(x)),1200,9000)*p**2.6
    if tone:s=s+.35*np.sin(2*np.pi*np.cumsum(180*2**(p*2.2))/SR)*p**2.4
    wet.put(t0,s*np.clip((d-x)/.012,0,1),v)
def suck(t,d=.7,v=.4):
    global RAW
    x=tt(d);q=W(t)-d;RAW=True;fx.put(q,band(nz(len(x)),500,9000)*(x/d)**4,v);RAW=False
def tick(t,v=.3,f=2300,p=0):x=tt(.09);fx.put(t,(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.51*x))*env(x,.0005,.009)+band(nz(len(x)),2500,9000)*env(x,.0004,.004),v,p)
def shutter(t,v=.6):
    for o,k in((0,1),(.055,.7)):x=tt(.1);fx.put(t+o,band(nz(len(x)),900,9000)*env(x,.0006,.012)+np.sin(2*np.pi*150*x)*env(x,.001,.02)*.7,v*k)
    x=tt(.17);fx.put(t+.066,np.round(nz(len(x)//12+1).repeat(12)[:len(x)])*np.clip((.17-x)/.05,0,1),v*.1)
def pop(t,f=520,v=.32,p=0):x=tt(.2);fx.put(t,np.sin(2*np.pi*(f*x+f*.018*(1-np.exp(-45*x))))*env(x,.002,.04),v,p)
def bell(t,ms,v=.16,gap=.07):
    for i,m in enumerate(ms):x=tt(1.6);f=hz(m);wet.put(t+i*gap,(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*7))*env(x,.002,.38),v,(-1)**i*.3)
def beep(t,f,v=.12,d=.05):x=tt(d);fx.put(t,np.sign(np.sin(2*np.pi*f*x))*.5*np.clip((d-x)/.008,0,1)*np.minimum(1,x/.002),v)
def buzz(t,v=.2):x=tt(.32);fx.put(t,band(np.sign(np.sin(2*np.pi*98*x))+np.sign(np.sin(2*np.pi*103*x)),80,1600)*np.clip((.32-x)/.05,0,1)*np.minimum(1,x/.004),v)
# ===== score (D minor)
drone(0,26,8.5,.16);drone(15.8,26,10.8,.11);drone(47.7,26,9.3,.15)
CH=[(38,[50,57,60,65]),(34,[46,53,62,65]),(41,[53,57,60,69]),(36,[48,55,64,67])]
def groove(a,b,lvl,full):
    global RAW
    a,b=W(a),W(b);RAW=True
    k=0;t=a
    while t<b-.01:
        bar=int((t-a)/B/8)%4;r,c=CH[bar];s=k%4
        kick(t,.8*lvl if s in(0,2) else 0)
        if full and k%8==7:kick(t+B*.5,.5*lvl)
        if s in(1,3):clap(t,.24*lvl)
        for h in(0,.5):hat(t+h*B,(.11 if h else .06)*lvl)
        if full:hat(t+.75*B,.05*lvl)
        for o,l in((0,.42),(.75,.18)):sub(t+o*B,r-(0 if r<37 else 12)+12,l*B*1.5,.34*lvl)
        for j,o in enumerate((0,.5)):felt(t+o*B,c[(k*2+j*3)%4]+12,(.11 if full else .08)*lvl,(-.45,.45)[j])
        k+=1;t=a+k*B
    n=int(round((b-a)/B/8+.49))
    for i in range(n):
        q=a+i*8*B;d=min(8*B,b-q)
        if d>1:pad(q,CH[i%4][1],d+.5,.035*lvl,1100 if full else 700)
    RAW=False
groove(8.6,15.8,1,True);groove(17.0,22.4,.6,False);groove(26.6,33.2,.85,True);groove(35,45.2,1.0,True)
pad(23.1,[50,57,62,65],3.7,.05,900);pad(48.5,[46,53,62,65],4.2,.055,900);pad(52.4,[50,56,62],4.4,.04,700)
for t,m in((23.4,74),(24.0,69),(24.5,72),(25.05,62),(48.6,70),(49.3,65),(50.5,69),(51.35,74),(51.95,62)):felt(t,m,.3,0,2.6)
# ===== hits, locked to the picture
boom(.0,.55);[heart(t) for t in(.55,1.35)];whoosh(1.72,.2,.25,200,1500);suck(2.7,.5,.4);boom(2.7,.5,.6)
[tick(t,.16,1800) for t in(3.1,3.55)];shutter(4.0,.75);tick(4.65,.16,1800);shutter(5.1,.75);boom(5.65,.45,.6);whoosh(5.45,.35,.25)
pop(5.95,480,.4,.4);pop(6.05,620,.4,-.4)
for i in range(7):tick(6.4+i*.3,.2+.03*i,2300 if i%2 else 1700,.3-.6*(i%2))
riser(7.2,8.58,.22);boom(8.6,1.0)
for t in(9,10.35,11.5):tick(t,.3,3000);pop(t+.02,880,.16)
for t in(9.85,11.15):whoosh(t,.3,.14)
whoosh(12.95,.4,.34,a=.7,b=-.7);bell(13.6,[74,81],.13);whoosh(14.2,.4,.34);buzz(14.4,.13);whoosh(15.5,.6,.45,250,5000);boom(16.1,.6)
f=474
while f<678:
    if f/30<22.6:x=f/30;fx.put(x,band(nz(1500),2500,9000)*np.exp(-np.arange(1500)/260),.13)
    f+=16
whoosh(18.1,.4,.3);boom(18.75,.5,.5);riser(19.3,20.03,.16,False);boom(20.05,.95)
pop(20.35,520,.35,.4);pop(20.6,440,.35,-.4);bell(21.3,[69,74,81],.12)
riser(22.0,23.15,.3);whoosh(22.8,.8,.4,200,5000);boom(23.2,.7);[heart(t,.6) for t in(24.1,25.05)]
whoosh(25.88,.2,.2,200,1500);whoosh(26.25,.45,.5,300,6500);boom(26.6,.6)
for i in range(26):beep(27.5+i*3.3/26,[880,988,1175,1319][i%4],.05);tick(27.5+i*3.3/26,.14,2600,(-1)**i*.4)
whoosh(28.85,.35,.25);buzz(30.85,.2);bell(31.35,[74,78,81,86],.16);whoosh(32.75,.7,.45)
[felt(t,m_,.26,0,2) for t,m_ in((33.3,62),(33.65,69),(34.2,74))];[tick(33.4+i*.3,.16,1800) for i in range(5)];drone(33.2,38,1.8,.12);riser(33.6,34.98,.24);boom(35,.75)
for i in range(20):pop(35.55+i*.055,300+rng.uniform(0,700),.13,rng.uniform(-.8,.8))
whoosh(35.5,1.2,.35,300,6000,.8,-.8)
for t in(38.0,38.12,38.24):pop(t,700,.16,-.4)
tick(38.35,.4,1500);bell(38.45,[74,81],.13);whoosh(40.8,.9,.32,250,3500,-.8,.8);bell(41.95,[69,74,78,81],.17);boom(42,.45,.5);whoosh(43.2,.4,.3)
for i in range(5):tick(45.1+i*.5,.42,2000 if i%2 else 1500);heart(45.1+i*.5,.35)
riser(45.9,47.63,.14)
x=tt(.5);fx.put(47.65,np.sin(2*np.pi*np.cumsum(1400*np.exp(-x*11)+40)/SR)*env(x,.002,.13),.5);boom(47.66,.5,.4)
suck(52.4,.6,.35);boom(52.4,.6);[heart(t,.6) for t in(53.0,53.8,55.2,56.0,56.6)];whoosh(54.32,.2,.25,200,1500);boom(54.65,.7);riser(55.7,56.97,.16)
# ===== mix
sc=np.ones(N)
for a,b in((8.6,15.8),(17,22.4),(26.6,33.2),(35,45.2)):
    a,b=W(a),W(b);t=a;k=0
    while t<b-.01:
        if k%2==0:i=int(t*SR);x=tt(.3);sc[i:i+len(x)]*=1-.45*np.exp(-x/.09)
        k+=1;t=a+k*B
# hard stops: silence around the two flashes and the screen switching off
g=np.ones(N);ti=np.arange(N)/SR
for a,b in((15.75,15.9),(33.2,35.0)):pass
mu=rev(wet.b,2.2,3.0,.42,2)
m=drum.b*.9+bass.b*sc*.85+mu*(.35+.65*sc)+rev(fx.b,1.2,5,.16,3)*.95
m-=m.mean(1,keepdims=True);m/=np.abs(m).max();m=np.tanh(m*2.1)/np.tanh(2.1)
m[:,-300:]*=np.linspace(1,0,300);m*=.89
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m.T*32767).astype('<i2').tobytes());w.close()
