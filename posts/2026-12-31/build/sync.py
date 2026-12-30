# Lay the recorded lines out in time and bend the picture's clock to follow them -> warp.json + voice track
import sys,json,wave,subprocess,numpy as np
from scipy.interpolate import PchipInterpolator as P
src,out=sys.argv[1:3];K=1.09;SR=48000
w=wave.open(src);x=np.frombuffer(w.readframes(-1),'<i2').astype(np.float32)/32768
# recording in/out | gap before | caption clock: [(share of the line, scene time)]
L=[(4.08,5.92,None,[]),(6.20,7.15,.10,[(0,.95),(.6,1.3)]),
('F',),
(8.74,11.11,None,[(0,5.75),(.32,6.1),(.5,6.6),(.8,7.4)]),(11.80,14.75,.55,[(0,8.75),(.34,10.2),(.67,11.35)]),(15.00,15.90,.16,[(0,12.0)]),
(16.57,18.52,.25,[(0,13.05),(.42,13.45),(.85,13.9)]),(18.92,19.87,.18,[(0,14.35),(.6,14.7)]),
(20.60,24.27,.45,[(0,15.95),(.3,16.6),(.5,17.05),(.88,17.45)]),(24.86,27.18,.28,[(0,18.2),(.42,18.75),(.8,19.05)]),
(27.69,28.45,.28,[(0,20.05)]),(29.05,32.36,.2,[(0,21.05),(.12,21.2),(.28,21.4),(.4,21.6)]),
(33.28,35.96,.62,[(0,23.4),(.38,23.9),(.55,24.5),(.8,25.05)]),
('C',),
(36.88,37.58,None,[(0,26.75)]),(37.90,38.81,.12,[(0,26.95)]),(39.21,41.46,.18,[(0,27.5),(.8,27.95)]),(41.98,44.62,.25,[(0,29),(.2,29.2),(.5,29.7),(.85,30.05)]),
(45.32,45.96,.25,[(0,30.85)]),(46.57,47.88,.32,[(0,31.5),(.6,31.95)]),
(48.64,49.54,.72,[(0,33.3),(.6,33.65)]),(50.42,51.36,.3,[(0,34.2),(.5,34.4)]),(51.90,52.74,.32,[(0,35.35),(.4,35.6)]),
(53.68,55.80,1.0,[(0,37.95),(.55,38.7),(.72,38.85)]),(56.91,58.89,.5,[(0,40.6),(.45,40.95),(.7,41.15)]),
(59.94,63.36,.85,[(0,43.35),(.42,44.1),(.72,45.1)]),(63.77,64.30,.55,[(0,47.65)]),
(65.08,66.96,.45,[(0,48.6),(.42,48.95),(.75,49.3)]),(67.72,69.57,.35,[(0,50.5),(.35,50.75),(.5,51.15),(.8,51.5)]),
(70.50,72.58,.55,[(0,52.55),(.4,53.2),(.8,53.6)]),(73.29,73.84,.3,[(0,54.65)]),(74.73,76.38,.65,[(0,55.8),(.65,56.35)])]
A=[(0,0)];o=np.zeros(80*SR,np.float32);t=.08;log=[];lin=[]
def lay(a,b,t):
    i,j=int((a-.045)*SR),int((b+.10)*SR);c=x[i:j].copy();c[:1400]*=np.linspace(0,1,1400);c[-3600:]*=np.linspace(1,0,3600)
    c=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={K}','-f','f32le','-'],input=c.tobytes(),capture_output=True).stdout,np.float32)
    q=int(max(0,t-.041)*SR);o[q:q+len(c)]+=c;return t+(b-a)/K
end=0
for l in L:
    if l[0]=='F':      # eye dive, then the flash test runs on an unbent, frame-locked clock
        v=np.ceil((end+.42)*10)/10;A+=[(2.25,v-.42),(2.7,v),(5.65,v+2.95)];lin.append((2.7,5.65));off=v-2.7
        lay(7.59,8.20,2.85+off);t=5.75+off+.02;end=None;continue
    if l[0]=='C':      # hidden frames: also unbent
        v=np.ceil((end+.32)*10)/10;A+=[(26.2,v),(26.6,v+.4)];lin.append((26.2,26.6));t=v+.62;end=None;continue
    a,b,g,m=l
    if end is not None and g is not None:t=end+g
    d=(b-a)/K;A+=[(s,t+f*d) for f,s in m];end=lay(a,b,t);log.append((round(a,2),round(t,2),round(end,2)))
A+=[(57,end+.4)]
# scene beats that should land shortly after/before a line
D=dict(A)
A+=[(8.6,D[8.75]-.14),(15.5,D[15.95]-.42),(15.8,D[15.95]-.14),(22.6,D[23.4]-.68),(23.15,D[23.4]-.16),(31.35,D[31.5]-.12),(32.7,D[33.3]-.6),(33.15,D[33.3]-.14),(35.2,D[35.35]-.12),(36.7,D[37.95]-.45),(37.75,D[37.95]-.16),(40.35,D[40.6]-.2),(42,D[43.35]-.62),(43.25,D[43.35]-.1),(47.6,D[47.65]-.05),(52.4,D[52.55]-.15)]
A=sorted(set((round(a,3),float(b)) for a,b in A));s=np.array([a for a,_ in A]);v=np.array([b for _,b in A])
assert (np.diff(v)>0).all(),[(A[i],A[i+1]) for i in np.where(np.diff(v)<=0)[0]]
g=np.arange(0,57.0001,.005);W=P(s,v)(g)
for a,b in lin:m=(g>=a-1e-9)&(g<=b+1e-9);W[m]=np.interp(g[m],s,v)
T=float(np.ceil(W[-1]*30)/30);W[-1]=T
json.dump({'step':.005,'T':T,'w':[round(float(q),5) for q in W]},open('warp.json','w'));open('warp.js','w').write('window.WARP='+open('warp.json').read())
o=o[:int(T*SR)];q=wave.open(out,'wb');q.setnchannels(1);q.setsampwidth(2);q.setframerate(SR);q.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
print('T',T);print(log);print('slopes',[(round(a,2),round((v[i+1]-v[i])/(s[i+1]-s[i]),2)) for i,a in enumerate(s[:-1]) if not .4<(v[i+1]-v[i])/(s[i+1]-s[i])<3.2])
