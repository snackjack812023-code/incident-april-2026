# matting for a character on a plain gray studio background: RVM (temporal) + known-background refinement + clean foreground colours
import sys, numpy as np, cv2, torch; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; sys.path.insert(0,S+'repos/RobustVideoMatting')
class RVM:
    def __init__(s,variant='resnet50',threads=4):
        from model import MattingNetwork
        torch.set_num_threads(threads); s.m=MattingNetwork(variant).eval(); s.m.load_state_dict(torch.load(S+f'w/rvm/rvm_{variant}.pth',map_location='cpu',weights_only=True)); s.rec=[None]*4
    @torch.no_grad()
    def __call__(s,rgb,ratio=0.6):
        x=torch.from_numpy(rgb.astype('f4')/255).permute(2,0,1)[None]; h,w=rgb.shape[:2]; ph,pw=(-h)%32,(-w)%32
        x=torch.nn.functional.pad(x,(0,pw,0,ph),mode='replicate'); f,a,*s.rec=s.m(x,*s.rec,downsample_ratio=ratio); return a[0,0,:h,:w].numpy()
def smooth_bg(rgb,a,k=61):
    # local background colour (the gray wall has soft gradients and shadows): normalised blur of the sure-background pixels, pushed under the character
    m=(a<0.02).astype('f4'); m=cv2.erode(m,np.ones((9,9)))[...,None]; I=rgb.astype('f4'); num=I*m; den=m.copy(); out=None; w=None
    for s_ in (15,41,121,301):
        n=cv2.GaussianBlur(num,(0,0),s_/3,borderType=cv2.BORDER_REFLECT); d=cv2.GaussianBlur(den,(0,0),s_/3,borderType=cv2.BORDER_REFLECT)[...,None]; est=n/np.maximum(d,1e-6); c=np.clip(d*8,0,1)
        if out is None: out=est*c; w=c
        else: out=out+est*(1-w)*c; w=w+(1-w)*c
    return out/np.maximum(w,1e-6)
def refine(rgb,a_net,band=7):
    """alpha + clean foreground colour. inside/outside from the network, the narrow band solved against the known background"""
    from pymatting import estimate_foreground_ml
    I=rgb.astype('f4'); B=smooth_bg(rgb,a_net); d=np.abs(I-B).max(2)
    fg=(a_net>0.95)&(cv2.erode((a_net>0.5).astype('u1'),np.ones((band,band)))>0); bg=(a_net<0.03)&(cv2.dilate((a_net>0.3).astype('u1'),np.ones((band,band)))==0)
    # nearest sure-foreground colour for each band pixel
    n=np.where(fg,0,1).astype('u1'); _,lab=cv2.distanceTransformWithLabels(n,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); idx=np.zeros(lab.max()+1,'i8'); ff=np.flatnonzero(fg); idx[lab.ravel()[ff]]=ff
    F=cv2.blur(I,(3,3)).reshape(-1,3)[idx[lab]]
    v=F-B; al=((I-B)*v).sum(2)/np.maximum((v*v).sum(2),60.0); al=np.clip(al,0,1); al=np.where(d<5,0,al)
    a=np.where(fg,1,np.where(bg,0,0.5*al+0.5*np.clip(a_net,0,1))).astype('f4'); a=np.where((~fg)&(~bg)&(al<0.04),0,a)
    f=estimate_foreground_ml((I/255).astype('f8'),a.astype('f8')).astype('f4')*255
    return a,np.clip(f,0,255),B
def clean(rgb,a_net,choke=0.9,lo=0.12,hi=0.92):
    """network alpha pulled in by about a pixel, and foreground colours without the gray wall"""
    from pymatting import estimate_foreground_ml
    a=np.clip((a_net-lo)/(hi-lo),0,1).astype('f4')
    if choke>0:
        e=cv2.erode(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))); a=a*(1-choke)+e*choke; a=cv2.GaussianBlur(a,(0,0),0.6)
    f=estimate_foreground_ml((rgb/255).astype('f8'),np.clip(a,0,1).astype('f8')).astype('f4')*255
    return a,np.clip(f,0,255)
def rim(fg,a,d=(5,3),w=7,col=(120,180,255),k=0.5):
    """soft light on one side of the outline (like the edge light on the cover): d = direction the light comes from (x to the left when positive), w = softness"""
    h,wd=a.shape; M=np.float32([[1,0,d[0]],[0,1,d[1]]]); sh=cv2.warpAffine(a,M,(wd,h),borderMode=cv2.BORDER_REPLICATE); sh=cv2.GaussianBlur(sh,(0,0),w*0.5)
    e=np.clip(a-sh,0,1); e=cv2.GaussianBlur(e,(0,0),w*0.18)*k; e=np.clip(e*1.6,0,1)[...,None]; c=np.array(col,'f4'); f=fg/255; return (1-(1-f)*(1-e*c/255))*255
