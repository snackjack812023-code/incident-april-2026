# keeps a generated pose true to its reference picture: colours fitted back, head taken from the reference.  fitref.py st.png ref.png out.png headx heady r [neck]
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from lp_lib import *; from matte_lib import RVM; from colorfit import basis
i_,r_,o_=sys.argv[1:4]; cx,cy,r=map(float,sys.argv[4:7]); neck=float(sys.argv[7]) if len(sys.argv)>7 else 0
rd=lambda f: cv2.imread(S+f)[:,:,::-1].copy(); st,rf=rd(i_),rd(r_); h,w=st.shape[:2]; lp=LP(threads=2); mat=RVM('resnet50',2)
def matte(x):
    mat.rec=[None]*4
    for _ in range(4): a=mat(x,0.55)
    return a
am,sm=matte(rf),matte(st); Lr,Ls=lp.boot(rf,cx,cy,r),lp.boot(st,cx,cy,r)
A,_=cv2.estimateAffinePartial2D(Lr.astype('f4'),Ls.astype('f4'),method=cv2.LMEDS); print('head moved',np.round(Ls.mean(0)-Lr.mean(0),1),'scale',round(float(np.hypot(A[0,0],A[1,0])),4),'shape diff px',round(float(np.linalg.norm((Lr@A[:,:2].T+A[:,2])-Ls,axis=1).mean()),2))
g=lambda x: cv2.GaussianBlur(cv2.cvtColor(x,7).astype('f4')/255,(0,0),1.2); inv=cv2.invertAffineTransform(A).astype('f4'); fm=np.zeros((h,w),'u1'); cv2.fillConvexPoly(fm,cv2.convexHull(Ls.astype('f4')).astype('i4')[:,0],255); fm=cv2.dilate(fm,np.ones((21,21)))
try: cc,inv=cv2.findTransformECC(g(st),g(rf),inv,cv2.MOTION_EUCLIDEAN,(3,200,1e-6),fm,5); print('ecc',round(cc,4))
except cv2.error as e: print('ecc failed')
W_=lambda x,b=cv2.BORDER_REPLICATE: cv2.warpAffine(x,inv,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=b)
rw=W_(rf.astype('f4')).clip(0,255); aw=W_(am.astype('f4'),cv2.BORDER_CONSTANT)
# colour fit where both pictures show the same thing
ga,gb=[cv2.GaussianBlur(i.astype('f4'),(0,0),2.2) for i in (st,rw)]; gr=lambda i: np.hypot(cv2.Sobel(cv2.cvtColor(i.astype('u1'),7),5,1,0),cv2.Sobel(cv2.cvtColor(i.astype('u1'),7),5,0,1)); ok=(cv2.erode((np.minimum(aw,sm)>0.98).astype('u1'),np.ones((7,7)))>0)&(gr(ga)<14)&(gr(gb)<14)
x,y=ga[ok]/255,gb[ok]/255; q=(x*7.99).astype(int); key=q[:,0]*64+q[:,1]*8+q[:,2]; cnt=np.bincount(key,minlength=512); wt=1/np.sqrt(cnt[key]); wt/=wt.mean(); B=basis(x); L=0.003*np.eye(13)*len(x); C0=np.zeros((13,3)); C0[1,0]=C0[2,1]=C0[3,2]=1; ww=wt*(np.abs(x-y).max(1)<0.16)
for _ in range(4): C=C0+np.linalg.solve(B.T@(B*ww[:,None])+L,B.T@((y-B@C0)*ww[:,None])); e=np.abs(B@C-y).max(1); ww=wt*(e<0.08)
print('colour diff before',(np.abs(x-y)[ww>0].mean(0)*255).round(1),'after',(np.abs(B@C-y)[ww>0].mean(0)*255).round(1))
z=st.reshape(-1,3).astype('f4')/255; stc=((basis(z)@C).clip(0,1)*255).reshape(st.shape).astype('f4')
# head from the reference
chin=Ls[:,1].max(); yy,xx=np.mgrid[0:h,0:w].astype('f4'); hw=(Ls[:,0].max()-Ls[:,0].min()); hc=(Ls[:,0].max()+Ls[:,0].min())/2
m=(aw>0.97)&(sm>0.9); hull=np.zeros((h,w),'u1'); jaw=cv2.convexHull(Ls.astype('f4'))[:,0]; cv2.fillConvexPoly(hull,jaw.astype('i4'),1); m&=((yy<Ls[:,1].mean())|(hull>0)); m&=np.abs(xx-hc)<hw*0.95
m=cv2.erode(m.astype('f4'),np.ones((5,5))); m=cv2.GaussianBlur(m,(0,0),2.4)[...,None]
o=stc*(1-m)+rw*m; cv2.imwrite(S+o_,o.clip(0,255).astype('u1')[:,:,::-1]); cv2.imwrite(S+'mot/fit_'+o_.split('/')[-1].replace('.png','.jpg'),np.concatenate([st,o],1).clip(0,255).astype('u1')[:,:,::-1],[1,93])
