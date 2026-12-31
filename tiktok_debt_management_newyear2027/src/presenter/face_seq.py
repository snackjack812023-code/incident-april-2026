# the talking, turning head for every frame of a shot: face_seq.py shot k0 k1 [threads] [step]
# LivePortrait moves the head of the sharp picture (never a video frame): lips from the voice, brows, blinks, smile and the head turns of pup_anim.py
import sys,time,json; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from lp_lib import *; from up_lib import Up; import pup_anim as an; from pathlib import Path
shot,k0,k1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); th=int(sys.argv[4]) if len(sys.argv)>4 else 4; step=int(sys.argv[5]) if len(sys.argv)>5 else 1
O=Path(S)/'pup'/'head'/shot; O.mkdir(parents=True,exist_ok=True); K=1.25; G=np.array([20,190,70],'f4'); PT,PS=90,60; cv2.setNumThreads(th)
s3=shot=='s3'; img=cv2.imread(S+('still/f2_s3.png' if s3 else 'still/f_B2.png'))[:,:,::-1].copy(); _z=np.load(S+('pup/body3.npz' if s3 else 'pup/matte_B2.npz')); z=dict(a=_z['a'].astype('f4'),fg=_z['rgb' if s3 else 'fg'].astype('f4')); H,W=z['a'].shape
lp=LP(threads=th); up=Up('anime',threads=th); l0=lp.boot(img,*((380,265,155) if s3 else (370,250,150)))
def pad(fg,a): im=fg*a[...,None]+G*(1-a[...,None]); return cv2.copyMakeBorder(im.clip(0,255).astype('u1'),PT,0,PS,PS,cv2.BORDER_CONSTANT,value=[int(v) for v in G])
P=pad(z['fg'],z['a']); lpad=(l0+np.array([PS,PT])).astype('f4'); c=lp.crop(P,lpad,scale=2.3); x=lp.prep(c['img_crop']); i0=lp.info(x); f0=lp.feat(x); xs=lp.kpts(i0); r0=lip_ratio(l0); e0=eye_ratio(l0); er=float(np.mean(e0))
Mc=np.array(c['M_c2o'],'f8')[:2].copy(); Mc[:,2]-=np.array([PS,PT])      # crop pixel -> picture pixel
Z=640; u2c=512/Z; A=np.eye(3); A[0,0]=A[1,1]=u2c; A[0,2]=A[1,2]=0.5*u2c-0.5; M3=np.vstack([Mc,[0,0,1]])@A; Hh=np.array([[K,0,0.5*K-0.5],[0,K,0.5*K-0.5],[0,0,1.0]])@M3      # 640 px crop -> sharp layer grid
ow,oh=int(round(W*K)),int(round(H*K))
# where the moving head replaces the still one: everywhere in the crop, soft towards the collar and the outer borders
yy,xx=np.mgrid[0:512,0:512].astype('f4'); ss=lambda v,a,b: np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1)); m=(1-ss(yy,448,500))*ss(xx,2,16)*(1-ss(xx,496,510))*ss(yy,1,10)
mask=cv2.warpAffine(cv2.resize(m,(Z,Z)),Hh[:2],(ow,oh),flags=cv2.INTER_LINEAR); ys,xs_=np.where(mask>0.002); bb=[int(xs_.min()),int(ys.min()),int(xs_.max())+1,int(ys.max())+1]
# below the chin the shoulders stay still: there the outline of the picture is used, above it the flat key colour gives the outline
sa=cv2.resize(z['a'],(ow,oh),interpolation=cv2.INTER_CUBIC).clip(0,1); yk=np.mgrid[0:oh,0:ow][0]/K; y1,y2=(432,452) if s3 else (404,424); low=ss(yk.astype('f4'),y1,y2)
np.savez(O.parent/f'{"s3" if s3 else "main"}_mask.npz',mask=mask,bb=np.array(bb),low=low)
MO=np.load(S+'mot/joy_s1.npz'); E=torch.from_numpy(MO['exp']).float(); ref=E[:3].mean(0)
def drv(t): a=min(max(t*25,0),len(E)-1.001); i=int(a); u=a-i; return E[i]*(1-u)+E[i+1]*u
def closef(t):
    e=lambda a,b: float(np.clip((t-a)/(b-a),0,1)); sm=lambda u: u*u*(3-2*u); return sm(e(0.0,0.17))*(1-0.85*sm(e(51.85,52.25)))
LIP=[6,12,14,17,19,20]; EYE=[11,13,15,16,18]; BROW=[1,2]; w=torch.zeros(21,1)+0.6; w[LIP]=1.0; w[EYE]=0.0; w[BROW]=0.5
with torch.no_grad(): lc=lp.Lip(torch.cat([xs.view(1,-1),torch.tensor([[float(r0),0.0]])],1)).reshape(1,21,3)
def lids(tl):
    v=1.0
    for b in an.BLINK[shot]: v=min(v,float(np.interp((tl-b)*30,[0,1,2,3,4,5,6.5],[1,.62,.2,.12,.35,.72,1])))
    return v
def face(k):
    T,q=an.pose(shot,k); d=(drv(T+0.02)-ref)[None]*w; ex=i0['exp']+d; cl=closef(T)
    b=float(np.clip(q['brow'],-1,1.3)); eb=16*b; ex=ex.clone()
    if eb>0: ex[0,1,1]+=eb*0.001; ex[0,2,1]-=eb*0.001
    else: ex[0,1,0]-=eb*0.001; ex[0,2,0]+=eb*0.001; ex[0,1,1]+=eb*0.0003; ex[0,2,1]-=eb*0.0003
    sm=0.35*q['smile']
    for a,j,v in ((20,1,-.01),(14,1,-.02),(17,1,.0065),(17,2,.003),(13,1,-.00275),(16,1,-.00275),(3,1,-.0035),(7,1,-.0035)): ex[0,a,j]+=sm*v
    lx=q.get('look',0.0)
    if lx: ex[0,11,0]+=lx*(0.0007 if lx>0 else 0.001); ex[0,15,0]+=lx*(0.001 if lx>0 else 0.0007)
    lm=lambda v,m_: m_*float(np.tanh(v/m_)); xd=lp.kpts(i0,exp=ex,pitch=i0['pitch']+lm(q['pitch'],9),yaw=i0['yaw']+lm(q['yaw'],13),roll=i0['roll']+lm(q['roll'],6))+lc*cl; v=lids(k/30)
    if v<0.99:
        with torch.no_grad(): xd=xd+lp.Eye(torch.cat([xs.view(1,-1),torch.tensor([[e0[0],e0[1],er*v]],dtype=torch.float32)],1)).reshape(1,21,3)
    return lp.draw(f0,xs,lp.stitch(xs,xd))
def key(o):
    # flat green -> transparent, without green on the hair
    d=o[...,1]-np.maximum(o[...,0],o[...,2]); a=1-np.clip((d-7)/(108-7),0,1); F=(o-(1-a[...,None])*G)/np.maximum(a[...,None],0.08); F=F.clip(0,255); F[...,1]=np.minimum(F[...,1],np.maximum(F[...,0],F[...,2])+2); return F,a
x0,y0,x1,y1_=bb; T3=np.float64([[1,0,-x0],[0,1,-y0],[0,0,1]])@Hh; t0=time.time(); n=0
if __name__=='__main__':
    for k in range(k0,k1,step):
        f=O/f'{k:04d}.png'
        if f.exists() and '--force' not in sys.argv: continue
        o=face(k); o=up(o,(Z,Z),0.7)
        h=cv2.warpAffine(o,T3[:2],(x1-x0,y1_-y0),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=[float(v) for v in G]).clip(0,255); F,a=key(h)
        lw=low[y0:y1_,x0:x1]; a2=a*(1-lw)+sa[y0:y1_,x0:x1]*lw; F=F*(1-lw[...,None])+h*lw[...,None]*1.0
        cv2.imwrite(str(f),np.dstack([F[...,::-1],a2*255]).clip(0,255).astype('u1'),[cv2.IMWRITE_PNG_COMPRESSION,1]); n+=1
        if n%10==1: print(shot,k,round((time.time()-t0)/n,2),'s/frame',flush=True)
    print('FACE DONE',shot,k0,k1,n,flush=True)
