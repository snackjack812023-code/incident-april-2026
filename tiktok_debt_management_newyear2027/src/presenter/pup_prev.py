# quick look at the movement with a still face: pup_prev.py shot out.jpg first last step [K] [cols]
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from pup_lib import *; import pup_anim as an
from concurrent.futures import ThreadPoolExecutor
shot,out,a,b,step=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); K=float(sys.argv[6]) if len(sys.argv)>6 else 0.32; cols=int(sys.argv[7]) if len(sys.argv)>7 else 10
BOX=[int(v) for v in sys.argv[sys.argv.index('--box')+1].split(',')] if '--box' in sys.argv else None; p=Puppet(shot,K); ks=list(range(a,b,step)); bg=np.array([150,170,185],'f4') if '--light' in sys.argv else np.array([34,60,48],'f4')
def one(k):
    t,q=an.pose(shot,k); o=p.frame(q); im=(o[...,:3]+bg*(1-o[...,3:])).clip(0,255).astype('u1').copy(); im=(im[int(BOX[1]*K):int(BOX[3]*K),int(BOX[0]*K):int(BOX[2]*K)].copy() if BOX else im); cv2.putText(im,f'{k} {t:.2f}',(6,20),0,0.55,(255,230,80),1,cv2.LINE_AA); return im
with ThreadPoolExecutor(4) as ex: ims=list(ex.map(one,ks))
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(S+out,np.concatenate([np.concatenate(ims[i:i+cols],1) for i in range(0,len(ims),cols)],0)[:,:,::-1],[1,90]); print(len(ks),'frames',ims[0].shape)
