import subprocess, numpy as np, soundfile as sf
SRC="/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/5f44e1e3-lv_0_20261214200120.mp3".replace("mp3","mp4")
USER="/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/b212a569-3590f07f99aec1d6de227d1b40b71d47.mp3"
SR=48000; N=int(20*SR)
def dec(args):
    p=subprocess.run(["ffmpeg","-v","error"]+args+["-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(p,np.float32).reshape(-1,2).copy()
# user's sound: 0-19.5 s (ends on its natural pause), short fade at the end
u=dec(["-t","19.5","-i",USER]); n=len(u)
u[-int(0.35*SR):]*=np.linspace(1,0,int(0.35*SR))[:,None]
track=np.zeros((N,2),np.float32); track[:n]=u
t=np.arange(N)/SR
# brief dip under the record scratch so the gag reads, then the sound carries on
dip=1-0.75*np.clip(np.minimum((t-7.45)/0.05,(7.95-t)/0.15),0,1)
track*=dip[:,None]
# real ambience (waves) underneath
amb=np.fromfile("amb_stem.f32",np.float32).reshape(-1,2)[:N]
sfx,_=sf.read("sfx_only.wav",dtype="float32"); sfx=sfx[:N]
def rms(x): return np.sqrt((x**2).mean())+1e-9
track/= rms(track[:n]); track*=10**(-18/20)
sfxg=10**(-3/20)/max(1e-9,np.abs(sfx).max())*0.6
mix=track+sfx*sfxg+amb*10**(-5/20)
sf.write("mix_user_raw.wav",mix,SR,subtype="FLOAT")
print("ok", 20*np.log10(rms(track)), 20*np.log10(rms(sfx*sfxg)))
