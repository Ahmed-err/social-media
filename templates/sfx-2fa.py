# Synthesized sound design for the 2FA video (no samples, no licensing). Usage: python3 sfx-2fa.py out.wav
import math, random, wave, struct, sys
SR=44100; DUR=23.0; N=int(SR*DUR)
L=[0.0]*N
random.seed(7)
def add(t0, gen, n, vol):
    i0=int(t0*SR)
    for k in range(n):
        i=i0+k
        if 0<=i<N: L[i]+=gen(k/SR)*vol
def env(t, a, d):  # attack/decay envelope
    return (t/a if t<a else math.exp(-(t-a)/d))
def kick(t0,v=.55):
    add(t0, lambda t: math.sin(2*math.pi*(45+90*math.exp(-t*30))*t)*env(t,.003,.12), int(.35*SR), v)
def hat(t0,v=.05):
    add(t0, lambda t: (random.random()*2-1)*env(t,.001,.02), int(.08*SR), v)
def click(t0,v=.35):
    add(t0, lambda t: (math.sin(2*math.pi*1800*t)+.5*(random.random()*2-1))*env(t,.0005,.012), int(.05*SR), v)
def tick(t0,v=.18,f=2400):
    add(t0, lambda t: math.sin(2*math.pi*f*t)*env(t,.0005,.03), int(.08*SR), v)
def ding(t0,v=.3):
    for f,a in ((1318.5,1),(2637,.35),(1975.5,.25)):
        add(t0, lambda t,f=f,a=a: a*math.sin(2*math.pi*f*t)*env(t,.002,.35), int(1.2*SR), v)
def chime(t0,v=.28):
    ding(t0,v*.8); ding(t0+.12,v)
    add(t0+.12, lambda t: math.sin(2*math.pi*1760*t)*env(t,.002,.4), int(1.2*SR), v*.6)
def whoosh(t0,dur=.45,v=.22,up=True):
    st={'y':0.0,'y2':0.0}
    def g(t):
        p=t/dur; c=(.02+.25*p) if up else (.27-.25*p)
        x=random.random()*2-1
        st['y']+=c*(x-st['y']); st['y2']+=c*(st['y']-st['y2'])
        return st['y2']*4*math.sin(math.pi*min(1,p))**1.5
    add(t0, g, int(dur*SR), v)
def boom(t0,v=.6):
    add(t0, lambda t: math.sin(2*math.pi*(38+40*math.exp(-t*8))*t)*env(t,.005,.5)+.15*(random.random()*2-1)*env(t,.001,.05), int(1.4*SR), v)
def buzz(t0,v=.16):
    add(t0, lambda t: (1 if math.sin(2*math.pi*110*t)>0 else -1)*.6*env(t,.003,.25)*(1 if (t%0.12)<0.09 else 0.2), int(.45*SR), v)
def riser(t0,dur,v=.08):
    add(t0, lambda t: math.sin(2*math.pi*(200+600*(t/dur)**2)*t)*(t/dur)**2, int(dur*SR), v)

# beat (120 bpm), drops out on the solution reveal and the outro
beat=.5
t=0.0
while t<DUR-1.5:
    quiet = 6.1<t<7.6
    if not quiet:
        kick(t, .32 if t<7.6 else .26)
        hat(t+beat/2, .045)
    t+=beat
# hook
boom(0.12,.55); ding(0.6,.28)
# attack scene
whoosh(2.75,.5,.2); whoosh(3.0,.55,.24)
whoosh(3.72,.6,.2); 
for i in range(6): tick(4.3+i*.017,.12,1800+i*120)
boom(4.38,.5); buzz(4.42,.12)
# solution wipe
riser(5.4,.75,.06); whoosh(6.1,.6,.3); boom(6.45,.45); whoosh(7.3,.5,.22,up=False)
# app flow
for ta in (8.45,9.55,10.65,11.85): click(ta,.32)
for te in (8.75,9.85,10.95,12.15,14.05,15.55): whoosh(te-.02,.32,.11)
for i in range(6): tick(12.6+i*.2,.16,2100+i*90)
k=0
while 14.5+k*.062<15.3: tick(14.5+k*.062,.07,3000+random.randint(-300,300)); k+=1
chime(15.95,.3)
# second attack
whoosh(16.3,.5,.2); whoosh(16.5,.55,.22); whoosh(16.92,.6,.2)
buzz(17.85,.18); boom(17.88,.35)
# outro
whoosh(19.2,.6,.26); boom(19.5,.5); whoosh(20.02,.35,.18)
for i in range(4): tick(20.45+i*.2,.08,1600)
ding(21.3,.18)

# fade out + normalise to -1 dBFS
fo=int(1.2*SR)
for i in range(fo): L[N-fo+i]*=1-i/fo
pk=max(abs(x) for x in L) or 1
g=.89/pk
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<hh',int(x*g*32767),int(x*g*32767)) for x in L))
print('ok', DUR)
