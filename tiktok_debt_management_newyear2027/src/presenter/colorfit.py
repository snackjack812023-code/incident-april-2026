# colours of the generated man -> colours of the cover man (smooth polynomial fit on aligned flat areas) -> ref/color.npz ; also applies it: colorfit.py apply in.png out.png
import sys,numpy as np,cv2; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
def basis(x):   # x in 0..1, n x 3
    r,g,b=x[:,0],x[:,1],x[:,2]; o=np.ones_like(r); return np.stack([o,r,g,b,r*r,g*g,b*b,r*g,r*b,g*b,r**3,g**3,b**3],1)
def apply(img,C,k=1.0,chunk=1<<20):
    x=img.reshape(-1,3).astype('f4')/255; y=np.concatenate([basis(x[i:i+chunk])@C for i in range(0,len(x),chunk)]); return ((x*(1-k)+y*k).clip(0,1)*255).reshape(img.shape)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='apply':
        C=np.load(S+'ref/color.npz')['C'].astype('f4'); im=cv2.imread(S+sys.argv[2])[:,:,::-1].copy(); k=float(sys.argv[4]) if len(sys.argv)>4 else 1.0; cv2.imwrite(S+sys.argv[3],apply(im,C,k).astype('u1')[:,:,::-1]); sys.exit()
    from matte_lib import RVM
    a=cv2.imread(S+'still/cA_1.png')[:,:,::-1].copy(); b=cv2.imread(S+'ref/char_crop.png')[:,:,::-1].copy(); r=RVM('resnet50',2)
    for _ in range(3): m=r(a,0.6)
    m=cv2.erode((m>0.98).astype('u1'),np.ones((9,9)))>0; m[:,715:]=False; m[830:]=False     # the phone edge and the golden bar cover the man there
    ga,gb=[cv2.GaussianBlur(i,(0,0),2.2).astype('f4') for i in (a,b)]; gr=lambda i: np.hypot(cv2.Sobel(cv2.cvtColor(i.astype('u1'),7),5,1,0),cv2.Sobel(cv2.cvtColor(i.astype('u1'),7),5,0,1)); ok=m&(gr(ga)<14)&(gr(gb)<14)
    x,y=ga[ok]/255,gb[ok]/255; print('pixels',len(x),'mean abs diff before',np.abs(x-y).mean(0).round(4)*255)
    # equal weight for skin, hair, suit, shirt, tie: weight by inverse density in a coarse colour grid
    q=(x*7.99).astype(int); key=q[:,0]*64+q[:,1]*8+q[:,2]; cnt=np.bincount(key,minlength=512); w=1/np.sqrt(cnt[key]); w/=w.mean()
    B=basis(x); L=0.0015*np.eye(B.shape[1])*len(x); C0=np.zeros((B.shape[1],3)); C0[1,0]=C0[2,1]=C0[3,2]=1; C=C0+np.linalg.solve(B.T@(B*w[:,None])+L,B.T@((y-B@C0)*w[:,None])); e=B@C-y
    for _ in range(3):   # robust refit: leave out places that differ in drawing, not in colour
        ww=w*(np.abs(e).max(1)<0.09); C=C0+np.linalg.solve(B.T@(B*ww[:,None])+L,B.T@((y-B@C0)*ww[:,None])); e=B@C-y
    print('after',np.abs(e[ww>0]).mean(0).round(4)*255); np.savez(S+'ref/color.npz',C=C); o=apply(a,C); cv2.imwrite(S+'mot/color_cmp.jpg',np.concatenate([b,a,o],1).clip(0,255).astype('u1')[:,:,::-1],[1,92])
