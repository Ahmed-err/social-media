# Original score + sound design for the "Meroe letters" reel. Everything synthesized here, nothing sampled.
import sys,wave,numpy as np
SR=44100;J=__import__('json').load(open('warp.json'));WT=np.array(J['w']);W=lambda t:float(np.interp(t,np.arange(len(WT))*J['step'],WT));RAW=False;DUR=J['T'];N=int(SR*DUR);rng=np.random.default_rng(8);B=.6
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
    if not RAW:d=W(min(J['ST'],t+d))-W(t)
    x=tt(d);e=np.minimum(1,x/1.2)*np.clip((d-x)/1.0,0,1)
    for i,m in enumerate(ms):
        for q in(-1,1):
            f=hz(m)*(1+q*.0035);s=sum(np.sin(2*np.pi*f*k*x+rng.uniform(0,6))/k for k in range(1,8));wet.put(t,band(s,60,cut)*e,v,q*.75)
def drone(t,m,d,v=.12):
    d=W(min(J['ST'],t+d))-W(t)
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
def groove(a,b,lvl,full):
    global RAW
    a,b=W(a),W(b);RAW=True;k=0;t=a
    while t<b-.01:
        r,c=CH[int((t-a)/B/8)%4];s=k%8
        if s in(0,3,4):kick(t,.8*lvl)
        if full and s==6:kick(t+B*.5,.5*lvl)
        if s in(2,6):clap(t,.26*lvl)
        for h in(0,.25,.5,.75) if full else (0,.5):hat(t+h*B,(.09 if h==.5 else .045)*lvl)
        for o in(0,.5):sub(t+o*B,r+12,B*.42,.36*lvl)
        felt(t+(0 if k%2 else .5)*B,c[(k*3)%4]+12,(.1 if full else .08)*lvl,(-.45,.45)[k%2])
        k+=1;t=a+k*B
    for i in range(int(np.ceil((b-a)/B/8))):
        q=a+i*8*B;d=min(8*B,b-q)
        if d>1:pad(q,CH[i%4][1],d+.5,.034*lvl,1000 if full else 650)
    RAW=False
def click(t,v=.55):
    for o,f,k in((0,2600,1),(.07,1900,.6)):x=tt(.05);fx.put(t+o,(band(nz(len(x)),1500,9000)+.7*np.sin(2*np.pi*f*x))*env(x,.0004,.0045),v*k)
def stamp(t,p):x=tt(.5);wet.put(t,np.sin(2*np.pi*(70*x+3*(1-np.exp(-30*x))))*env(x,.002,.08)+band(nz(len(x)),400,3500)*env(x,.0008,.02)*.7,.6,p)
def alarm(t,v=.16):
    for i in(0,1):
        for f in(622,830):x=tt(.2);wet.put(t+i*.19,np.sin(2*np.pi*f*(1 if i else 1.19)*x)*np.minimum(1,x/.004)*np.exp(-x*7),v)
def flutter(t,d,v=.16):
    x=tt(d);n=band(nz(len(x)),1800,8500)*(.35+.65*np.abs(np.sin(2*np.pi*(9+3*np.sin(x*2.3))*x))**3)*np.minimum(1,x/.1)*np.clip((d-x)/.4,0,1);fx.put(t,n,v,-.3);fx.put(t+.013,n,v,.3)
def groove(a,b,lvl,full):
    global RAW
    a,b=W(a),W(b);RAW=True;k=0;t=a
    while t<b-.01:
        r,c=CH[int((t-a)/B/8)%4];s=k%8
        if s in(0,3,4):kick(t,.8*lvl)
        if full and s==6:kick(t+B*.5,.5*lvl)
        if s in(2,6):clap(t,.26*lvl)
        for h in(0,.25,.5,.75) if full else (0,.5):hat(t+h*B,(.09 if h==.5 else .045)*lvl)
        for o in(0,.5):sub(t+o*B,r+12,B*.42,.36*lvl)
        felt(t+(0 if k%2 else .5)*B,c[(k*3)%4]+12,(.1 if full else .08)*lvl,(-.45,.45)[k%2])
        k+=1;t=a+k*B
    for i in range(int(np.ceil((b-a)/B/8))):
        q=a+i*8*B;d=min(8*B,b-q)
        if d>1:pad(q,CH[i%4][1],d+.5,.034*lvl,1000 if full else 650)
    RAW=False
def click(t,v=.55):
    for o,f,k in((0,2600,1),(.07,1900,.6)):x=tt(.05);fx.put(t+o,(band(nz(len(x)),1500,9000)+.7*np.sin(2*np.pi*f*x))*env(x,.0004,.0045),v*k)
def stamp(t,p):x=tt(.5);wet.put(t,np.sin(2*np.pi*(70*x+3*(1-np.exp(-30*x))))*env(x,.002,.08)+band(nz(len(x)),400,3500)*env(x,.0008,.02)*.7,.6,p)
def alarm(t,v=.16):
    for i in(0,1):
        for f in(622,830):x=tt(.2);wet.put(t+i*.19,np.sin(2*np.pi*f*(1 if i else 1.19)*x)*np.minimum(1,x/.004)*np.exp(-x*7),v)
def flutter(t,d,v=.16):
    x=tt(d);n=band(nz(len(x)),1800,8500)*(.35+.65*np.abs(np.sin(2*np.pi*(9+3*np.sin(x*2.3))*x))**3)*np.minimum(1,x/.1)*np.clip((d-x)/.4,0,1);fx.put(t,n,v,-.3);fx.put(t+.013,n,v,.3)
from scipy.signal import lfilter
CH=[(29,[53,57,60,65]),(36,[52,55,60,64]),(33,[52,57,60,64]),(31,[50,55,59,62])]
def krar(t,m,v=.3,p=0,d=1.6):
    f=hz(m);n=int(SR/f);e=np.zeros(int(d*SR));b=rng.uniform(-1,1,n);b=np.convolve(b,np.ones(3)/3,'same');e[:n]=b;c=np.zeros(n+2);c[0]=1;c[n]=-.4982;c[n+1]=-.4982
    s=lfilter([1],c,e);s=band(s,110,5200);s/=np.abs(s).max()+1e-9;wet.put(t,s*np.clip((d-tt(d)[:len(s)])/.1,0,1),v,p)
def daluka(t,v=.5,hi=False):
    x=tt(.35);f=190 if hi else 92;fx.put(t,np.sin(2*np.pi*(f*x+(f*.012)*(1-np.exp(-40*x))))*env(x,.001,.05 if hi else .11)+band(nz(len(x)),500,4500)*env(x,.0005,.012)*.4,v,.25 if hi else -.2)
PH=[72,74,76,79,76,74,72,69, 67,69,72,74,76,74,72,69, 72,76,79,81,79,76,74,72, 74,72,69,67,69,72,74,76]
def tune(a,b,v=.26,step=.3,o=0):
    global RAW
    a,b=W(a),W(b);RAW=True;k=0
    while a+k*step<b-.05:
        if k%8 not in(3,6):krar(a+k*step+rng.uniform(-.006,.006),PH[k%32]+o,v*(1 if k%4==0 else .72),(-.3,.3)[k%2])
        k+=1
    RAW=False
def beat(a,b,v=.5):
    global RAW
    a,b=W(a),W(b);RAW=True;k=0
    while a+k*.3<b-.05:
        s=k%8
        if s in(0,3,6):daluka(a+k*.3,v)
        if s in(2,4,5,7):daluka(a+k*.3,v*.55,True)
        k+=1
    RAW=False
# ===== score: torchlight in a tomb, then a groove on hand drums and lyre
CQ=[(33,[45,52,57,60]),(29,[41,53,57,60]),(31,[43,50,55,59]),(33,[45,52,57,64])]
def bed(a,b,v=.05,cut=800):
    q=a;i=0
    while q<b-.3:d=min(4.8,b-q);pad(q,CQ[i%4][1],d+.6,v,cut);q+=4.8;i+=1
def torch(a,b,v=.16):
    d=W(b)-W(a);x=tt(d);n=band(nz(len(x)),60,900)*(.5+.5*band(nz(len(x)),.5,9)/.02*.02);c=np.zeros(len(x))
    for k in range(int(d*9)):q=rng.integers(0,max(1,len(x)-900));c[q:q+900]+=nz(900)*np.exp(-np.arange(900)/110)*rng.uniform(.2,1)
    fx.put(a,(n/np.abs(n).max()+band(c,900,7000)*.5)*np.minimum(1,x/.3)*np.clip((d-x)/.4,0,1),v)
def chisel(t,v=.4,p=0):
    x=tt(.4);wet.put(t,(np.sin(2*np.pi*2950*x)+.6*np.sin(2*np.pi*4730*x))*env(x,.0006,.035)*.35+band(nz(len(x)),600,5000)*env(x,.0006,.02)*.8,v,p)
    y=tt(.35);fx.put(t+.05,band(nz(len(y)),1500,6000)*env(y,.01,.09)*.12,v,p)
def wind(a,b,v=.1):
    d=W(b)-W(a);x=tt(d);fx.put(a,band(nz(len(x)),180,1100)*(.55+.45*np.sin(2*np.pi*.35*x+1))*np.minimum(1,x/.6)*np.clip((d-x)/.6,0,1),v)
whoosh(-.05,.5,.35,120,1500);torch(0,4.4,.17);drone(0,33,4.5,.17);boom(.05,.8);
for t,p in((.9,-.3),(1.25,.2),(1.5,-.1)):chisel(t,.34,p)
riser(1.5,2.5,.2);boom(2.52,1.15);bell(2.88,[69,76,81],.13)
for i,m in enumerate((69,72,74,76,79)):krar(2.9+i*.12,m,.34,(-1)**i*.3)
whoosh(4.1,.6,.4);wind(4.4,9.3,.13);boom(4.45,.8);groove(4.5,9.25,.75,False);tune(4.5,9.25,.3);beat(4.5,9.25,.5)
whoosh(9.05,.6,.35);torch(9.3,23,.1);drone(9.3,33,7,.12);beat(9.5,16,.42);tune(9.5,16,.22);bed(9.3,16,.045)
for i in range(23):chisel(9.5+i*.039,.13+.004*i,(-1)**i*.5)
boom(10.4,.9);bell(10.42,[72,76,81],.13)
whoosh(11.85,.5,.2);chisel(12.5,.3);whoosh(13.45,.5,.28)
pen_=lambda t,d,v:[fx.put(t+k*d/12,band(nz(int(.06*SR)),2200,8500)*np.sin(np.pi*np.linspace(0,1,int(.06*SR))),v*rng.uniform(.5,1)) for k in range(12)]
pen_(13.95,1.05,.22)
suck(16.05,.6,.4);boom(16.1,1.2);drone(16,28,7,.2);bed(16.3,23,.05,650)
for i in range(5):t=17.5+i*.3;pop(t,420+i*70,.25);krar(t,(69,72,74,76,79)[i],.3)
for t,m in((19.4,64),(19.9,60),(20.7,59),(21.0,57)):felt(t,m,.3,0,2.6)
for i in range(4):heart(19.5+i*.85,.55)
boom(21.0,.7);riser(21.9,23.02,.24)
whoosh(22.7,.6,.45,250,5000);boom(23.1,1.0);groove(23.2,30.4,.9,True);tune(23.2,30.4,.28);beat(23.2,30.4,.4)
for i,t in enumerate((24.6,25.3,26.7,27.9)):tick(t,.3,1900);pop(t+.02,520+i*60,.24)
bell(26.5,[72,76,79,84],.12)
whoosh(30.2,.6,.4);torch(30.5,36,.13);boom(30.6,.9);drone(30.5,33,5.5,.14);bed(30.6,36,.05,900);tune(30.8,36,.24,.6)
for j in range(4):t=31.3+j*.28;chisel(t,.42,(.4,.15,-.15,-.4)[j]);krar(t+.02,(76,79,81,84)[j],.3)
bell(32.45,[69,76,81],.12);riser(34.9,36.05,.24);whoosh(35.7,.6,.45,250,5000)
boom(36.1,1.1);groove(36.1,42.6,1.0,True);tune(36.1,42.6,.3);beat(36.1,42.6,.45)
for t,f in((36.5,620),(38.3,480),(39.3,620),(40.4,480)):pop(t,f,.34)
chisel(38.45,.3);chisel(40.55,.3);bell(38.9,[72,76,79,84],.14)
bell(42.6,[69,76,81,84],.14);pad(42.3,[45,52,57,60,64],1.6,.07,1300)
# ===== mix
sc=np.ones(N)
for a,b in((4.5,9.25),(23.2,30.4),(36.1,42.6)):
    a,b=W(a),W(b);t=a;k=0
    while t<b-.01:
        if k%2==0:i=int(t*SR);x=tt(.3);sc[i:i+len(x)]*=1-.45*np.exp(-x/.09)
        k+=1;t=a+k*B
# hard stops: silence around the two flashes and the screen switching off
g=np.ones(N);ti=np.arange(N)/SR
mu=rev(wet.b,2.2,3.0,.42,2)
m=drum.b*.9+bass.b*sc*.85+mu*(.35+.65*sc)+rev(fx.b,1.2,5,.16,3)*.95
m-=m.mean(1,keepdims=True);m/=np.abs(m).max();m=np.tanh(m*2.1)/np.tanh(2.1)
m[:,-300:]*=np.linspace(1,0,300);m*=.89
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m.T*32767).astype('<i2').tobytes());w.close()
