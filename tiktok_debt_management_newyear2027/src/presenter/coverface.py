# puts the head of the man on the cover (hair, face, neck) onto a generated pose: colours mapped to the cover, head registered by landmarks + ECC.
# coverface.py still_in.png still_out.png cx cy r [full]      full = the pose is the cover pose itself: keep the hand and the suit of the cover too
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from lp_lib import *; from matte_lib import RVM; import colorfit
i_,o_,cx,cy,r=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]); full=len(sys.argv)>6
rd=lambda f: cv2.imread(S+f)[:,:,::-1].copy(); C=np.load(S+'ref/color.npz')['C'].astype('f4')
cov=rd('ref/char_crop.png'); base=rd('still/cA_1.png'); st=rd(i_); lp=LP(threads=2); mat=RVM('resnet50',2)
for _ in range(4): am=mat(base,0.6)
mat.rec=[None]*4
for _ in range(4): sm=mat(st,0.6)
Lc=lp.boot(cov,488,320,200); Ls=lp.boot(st,cx,cy,r)
stc=colorfit.apply(st,C).astype('f4')
# similarity from the stable points (eyes, brows, nose, jaw), refined on the picture
src,dst=Lc.astype('f4'),Ls.astype('f4'); A,_=cv2.estimateAffinePartial2D(src,dst,method=cv2.LMEDS); s=np.hypot(A[0,0],A[1,0]); print('scale',round(float(s),4),'rot',round(float(np.degrees(np.arctan2(A[1,0],A[0,0]))),2))
h,w=st.shape[:2]; g=lambda x: cv2.GaussianBlur(cv2.cvtColor(x.clip(0,255).astype('u1'),7).astype('f4')/255,(0,0),1.2)
inv=cv2.invertAffineTransform(A).astype('f4'); fm=np.zeros((h,w),'u1'); cv2.fillConvexPoly(fm,cv2.convexHull(Ls.astype('f4')).astype('i4')[:,0],255); fm=cv2.dilate(fm,np.ones((25,25)))
try:
    cc,inv2=cv2.findTransformECC(g(stc),g(cov.astype('f4')),inv.copy(),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),fm,5); print('ecc',round(cc,4)); inv=inv2
except cv2.error as e: print('ecc failed',e)
W_=lambda x,b=cv2.BORDER_REPLICATE: cv2.warpAffine(x,inv,(w,h),flags=cv2.INTER_AREA*0+cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=b)
covw=cv2.GaussianBlur(cov.astype('f4'),(0,0),max(0.01,0.42*max(0,1/s-1))) if s<0.95 else cov.astype('f4'); covw=W_(covw)
# region of the cover that really shows the man
ok=(am>0.97).astype('f4')
if full: ok[:,712:]=0; ok[838:]=0
else:
    # head and neck down to the collar: everything above a line under the chin, without the pointing hand
    yy,xx=np.mgrid[0:cov.shape[0],0:cov.shape[1]]; chin=Lc[:,1].max(); ok[(yy>chin+48)]=0; ok[(xx>610)&(yy>520)]=0
ok=cv2.erode(ok,np.ones((3,3)),iterations=2 if s>0.95 else 3); m=W_(ok,cv2.BORDER_CONSTANT).clip(0,1)*cv2.erode((sm>0.9).astype('f4'),np.ones((3,3))); fe=7 if s>0.95 else 5
m=cv2.GaussianBlur(cv2.erode((m>0.6).astype('f4'),np.ones((fe,fe))),(0,0),fe*0.42)[...,None]
if full:   # long soft seams on the suit: the golden card light on the shoulder and the golden bar at the bottom of the cover are left out
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); m=m*np.clip((800-yy)/120,0,1)[...,None]; gl=np.exp(-(((xx-215)/120)**2+((yy-655)/62)**2)*1.2); m=m*(1-np.clip(gl*1.5,0,1))[...,None]
# small low-frequency colour match so the border cannot be seen
lo=lambda x,k=m[...,0]>0.5: np.array([x[...,c][k].mean() for c in range(3)]); d=lo(stc)-lo(covw); print('colour offset cover->still',d.round(1))
o=stc*(1-m)+covw*m; cv2.imwrite(S+o_,o.clip(0,255).astype('u1')[:,:,::-1]); cv2.imwrite(S+'mot/'+o_.split('/')[-1].replace('.png','_cmp.jpg'),np.concatenate([st,stc,o],1).clip(0,255).astype('u1')[:,:,::-1],[1,93])
