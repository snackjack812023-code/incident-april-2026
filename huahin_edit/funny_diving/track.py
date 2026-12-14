import subprocess, numpy as np, json
F="/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/5f44e1e3-lv_0_20261214200120.mp4"
w,h=180,320
p=subprocess.run(["ffmpeg","-v","error","-i",F,"-t","19.5","-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
fr=np.frombuffer(p,np.uint8).reshape(-1,h,w)
out=[]
for i,f in enumerate(fr):
    m=(f<55); m[:int(h*0.35)]=False
    ys,xs=np.nonzero(m)
    if len(xs)<5: out.append(None); continue
    # densest cluster: median-based
    cx,cy=np.median(xs),np.median(ys)
    sel=(abs(xs-cx)<40)&(abs(ys-cy)<25)
    out.append((float(xs[sel].mean()/w),float(ys[sel].mean()/h),int(sel.sum())))
json.dump(out,open("track.json","w"))
for i in range(0,len(out),15): print(round(i/30,1),out[i])
