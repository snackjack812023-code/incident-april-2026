# body + arms + moving head -> transparent picture per frame: pup_render.py shot k0 k1 outdir [threads] [step]
import sys,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from pup_lib import *; from matte_lib import rim; from up_lib import Up; import pup_anim as an; from PIL import Image; from pathlib import Path
shot,k0,k1,O=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),Path(sys.argv[4]); th=int(sys.argv[5]) if len(sys.argv)>5 else 4; step=int(sys.argv[6]) if len(sys.argv)>6 else 1; O.mkdir(parents=True,exist_ok=True); cv2.setNumThreads(th)
f=Path(P)/f'hi_{"s3" if shot=="s3" else "main"}.npz'
if f.exists():
    p=Puppet(shot,1.25); z=np.load(f); p.body=z['body'].astype('f4'); p.L={n:z[n].astype('f4') for n in p.names}
else:
    p=Puppet(shot,1.25,Up('anime',threads=th)); np.savez(f,body=p.body.astype('f2'),**{n:p.L[n].astype('f2') for n in p.names})
M=np.load(P+('head/s3_mask.npz' if shot=='s3' else 'head/main_mask.npz')); mk=M['mask'][...,None]; x0,y0,x1,y1=M['bb']; ba=(p.body[...,3]>0.985).astype('u1'); kk=np.ones((3,3),'u1'); rim_=1-cv2.erode(ba,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)),borderValue=1).astype('f4'); rim_=cv2.GaussianBlur(rim_,(0,0),2.0)*M['low']; mm=(mk*(1-np.clip(rim_*1.15,0,1))[...,None])[y0:y1,x0:x1]
lowc=M['low'][y0:y1,x0:x1]
def frame(k,prev=None):
    t,q=an.pose(shot,k); h=cv2.imread(P+f'head/{shot}/{k:04d}.png',cv2.IMREAD_UNCHANGED).astype('f4'); a=h[...,3:]/255
    h[...,:3]=cv2.bilateralFilter(h[...,:3].copy(),7,7,2.6)      # the face model leaves a very fine grid on the skin; edges stay sharp
    # the last trace of the key colour in the shine of the dark hair
    lm=h[...,:3].mean(2); wd=(1-st(lm,105,165))*(1-lowc); h[...,1]+=(np.minimum(h[...,1],0.5*(h[...,0]+h[...,2])+2)-h[...,1])*wd; hp=np.dstack([h[...,2::-1]*a,a]); B=p.body.copy(); B[y0:y1,x0:x1]=B[y0:y1,x0:x1]*(1-mm)+hp*mm
    # fast hands get a real shutter: average of sub-frames
    _,qa=an.pose(shot,k-0.5) if k>0 else (0,q); _,qb=an.pose(shot,k+0.5); sp=0
    for n,a_ in q['arms']:
        J=ARM[n]; tip=np.array(J['W'],'f8')+(np.array(J['W'],'f8')-np.array(J['E'],'f8'))*0.6; da=dict(qa['arms']).get(n); db=dict(qb['arms']).get(n)
        if da is not None and db is not None: sp=max(sp,float(np.hypot(*(np.array(p.arm_pt(n,tip,da,qa))-np.array(p.arm_pt(n,tip,db,qb))))))
    if sp<34: return p.frame(q,B),sp
    n=int(np.clip(sp*0.4*1.25/1.5,8,30)); acc=0; ns={x for x,_ in q['arms']}
    for u in np.linspace(-0.2,0.2,n): _,qs=an.pose(shot,k+u); qs['arms']=[z_ for z_ in qs['arms'] if z_[0] in ns]; acc=acc+p.frame(qs,B)
    return acc/n,sp
if __name__=='__main__':
    t0=time.time(); n=0
    for k in range(k0,k1,step):
        g=O/f'{k:04d}.webp'
        if g.exists() and '--force' not in sys.argv: continue
        o,sp=frame(k); A=o[...,3].clip(0,1); F=np.where(A[...,None]>0.004,o[...,:3]/np.maximum(A[...,None],0.004),0).clip(0,255)
        F=rim(rim(F,A,(7,5),10,(130,190,255),0.55),A,(-6,5),9,(255,214,150),0.25)
        Image.fromarray(np.dstack([F,A*255]).clip(0,255).astype('u1'),'RGBA').save(g,quality=93,method=1,exact=False); n+=1
        if n%20==1: print(shot,k,'speed',round(sp,1),round((time.time()-t0)/n,2),'s/frame',flush=True)
    print('RENDER DONE',shot,k0,k1,n,'size',p.ow,p.oh,flush=True)
