# start picture for a wider framing: pad2.py in.png out.png W H scale headx top [body]   (head centre 490,38 in the input picture)
import sys,numpy as np,cv2; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
a=cv2.imread(S+sys.argv[1]).astype('f4'); W,H=int(sys.argv[3]),int(sys.argv[4]); f,hx,top=map(float,sys.argv[5:8])
h0,w0=a.shape[:2]; bg=np.median(np.concatenate([a[:80,:80].reshape(-1,3),a[300:420,20:200].reshape(-1,3)]),0)
M=np.float32([[f,0,hx-490*f],[0,f,top-38*f]]); s=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),0.35/f),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); ins=cv2.warpAffine(np.ones((h0,w0),'f4'),M,(W,H),flags=cv2.INTER_LINEAR)
x0,x1=int(hx-490*f),int(hx+(w0-490)*f); y1=int(top+(h0-38)*f)
o=np.ones((H,W,3),'f4')*bg
# wall: soft transition from the picture wall to a flat one
ed=np.ones((H,W),'f4'); xx=np.arange(W,dtype='f4'); r=np.clip((xx-x0)/40,0,1)*np.clip((x1-xx)/26,0,1); al=(ins>0.99)*r[None]; al=cv2.GaussianBlur(al.astype('f4'),(0,0),4)*(ins>0.5)
# the man himself is never faded
import sys as _s; _s.path.insert(0,S); from matte_lib import RVM
m=RVM('resnet50',2); im=a[:,:,::-1].copy()
for _ in range(4): am=m(im.astype('u1'),0.6)
mw=cv2.warpAffine(am.astype('f4'),M,(W,H),flags=cv2.INTER_LINEAR); al=np.maximum(al,mw)*(ins>0.5); o=o*(1-al[...,None])+s*al[...,None]
if len(sys.argv)>8:   # simple dark navy body below the cut so the model knows where the body goes
    navy=np.median(a[720:900,60:160].reshape(-1,3),0); b=np.zeros((H,W),'f4'); L0,R0=hx+(30-490)*f,hx+(748-490)*f
    P=np.array([[L0,y1-2],[R0,y1-2],[R0+6*f,H],[L0-4*f,H]],'f4'); cv2.fillPoly(b,[P.astype('i4')],1.0); b=cv2.GaussianBlur(b,(0,0),2.5); b[:y1-2]=0; b=b[...,None]; o=o*(1-b)+navy*b
cv2.imwrite(S+sys.argv[2],o.clip(0,255).astype('u1')); print('picture',x0,x1,'cut at',y1,'finger tip',round(hx+(710-490)*f),round(top+(545-38)*f))
