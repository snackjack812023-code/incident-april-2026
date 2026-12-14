import subprocess, numpy as np, soundfile as sf
SRC="/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/5f44e1e3-lv_0_20261214200120.mp4"
SR=48000; N=int(20*SR)
def grab(ss, dur, af):
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(dur),"-i",SRC,"-vn","-af",af+",aresample=48000","-ac","2","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(p,np.float32).reshape(-1,2)
def place(buf,t,x,db,fi=0.08,fo=0.15,length=None):
    if length: x=x[:int(length*SR)]
    x=x.copy(); n=len(x); e=np.ones(n,np.float32)
    a=int(fi*SR); b=int(fo*SR); e[:a]=np.linspace(0,1,a); e[n-b:]=np.minimum(e[n-b:],np.linspace(1,0,b))
    rms=np.sqrt((x**2).mean())+1e-9; x=x/rms*10**(db/20)
    i=int(t*SR); m=min(n,N-i); buf[i:i+m]+=x[:m]*e[:m,None]
amb=np.zeros((N,2),np.float32)
place(amb,0.0,grab(1.6,2.8,"atempo=0.8,highpass=f=60"),-30,0.02,0.1,3.5)
place(amb,3.5,grab(0.25,1.6,"asetrate=19200,aresample=48000,lowpass=f=1400,highpass=f=40"),-27,0.1,0.05,4.0)   # 0.4x 'underwater'
place(amb,7.8,grab(6.0,4.7,"highpass=f=60"),-24,0.01,0.1,4.7)                                                  # real beach, real time
place(amb,13.0,grab(0.15,1.6,"asetrate=25600,aresample=48000,lowpass=f=2500"),-31,0.05,0.2,3.0)              # replay slow-mo
mus,_=sf.read("music_sfx.wav",dtype="float32")
vo=np.zeros((N,2),np.float32)
for f,t in (("v1",0.25),("v2",3.7),("v3",7.9),("v4",12.5),("v5",16.05)):
    x,sr=sf.read(f+".wav",dtype="float32"); x=np.stack([x,x],1)
    i=int(t*SR); m=min(len(x),N-i); vo[i:i+m]+=x[:m]
# duck music under VO (-6 dB, smooth)
env=np.sqrt(np.convolve(vo[:,0]**2,np.ones(4800)/4800,"same")); duck=1-0.5*np.clip(env/0.05,0,1)
duck=np.convolve(duck,np.ones(2400)/2400,"same")[:,None]
mix=mus[:N]*0.55*duck+amb+vo*1.0
sf.write("mix_raw.wav",mix,SR,subtype="FLOAT")
