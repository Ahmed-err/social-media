# cut the recording into its lines and lay each one on its shot. args: vo.wav out.wav
import sys,wave,numpy as np,subprocess
r=lambda f:(lambda w:np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768)(wave.open(f))
x=r(sys.argv[1]);SR=48000;h=480;e=np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same'))[::h];on=e>.022
#        rough start/end in the recording, start in the video, tempo
L=[(3.0,6.0,.10,1),(6.4,10.0,3.75,1),(10.2,14.1,7.2,1),(14.35,17.45,11.2,1.04),(17.55,19.95,13.98,1.04),(20.1,21.45,16.08,1),(21.9,24.75,17.6,1),(24.9,27.7,21.55,1),(27.9,31.2,25.45,1),(31.45,34.5,28.95,1.06),(34.8,37.7,31.6,1.06),(38.2,42.3,34.15,1)]
o=np.zeros(int(38.6*SR),np.float32);prev=0
for a,b,t,k in L:
    i=np.where(on[int(a*100):int(b*100)])[0];s=int((a+i[0]/100-.05)*SR);z=int((a+i[-1]/100+.12)*SR);c=x[s:z].copy();n=int(.03*SR);c[:n]*=np.linspace(0,1,n);c[-n*2:]*=np.linspace(1,0,n*2)
    if k!=1:
        p=subprocess.run(['ffmpeg','-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={k}','-f','f32le','-'],input=c.tobytes(),capture_output=True).stdout;c=np.frombuffer(p,np.float32)
    q=int(t*SR);print(f'rec {s/SR:.2f}-{z/SR:.2f}  -> video {t:.2f}-{t+len(c)/SR:.2f}','OVERLAP' if t<prev else '');prev=t+len(c)/SR;o[q:q+len(c)]+=c[:len(o)-q]
w=wave.open(sys.argv[2],'w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
