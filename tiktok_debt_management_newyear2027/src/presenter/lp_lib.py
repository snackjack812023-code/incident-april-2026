# LivePortrait (MIT) building blocks on CPU: landmarks, face crop, lip/eye/pose editing, paste-back
import sys, json, time, math, yaml, numpy as np, torch, cv2, onnxruntime as ort
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; R=S+'repos/LivePortrait/'; sys.path.insert(0,R)
from src.modules.appearance_feature_extractor import AppearanceFeatureExtractor
from src.modules.motion_extractor import MotionExtractor
from src.modules.warping_network import WarpingNetwork
from src.modules.spade_generator import SPADEDecoder
from src.modules.stitching_retargeting_network import StitchingRetargetingNetwork
from src.utils.camera import get_rotation_matrix, headpose_pred_to_degree
from src.utils.crop import crop_image, _transform_pts
CFG=yaml.safe_load(open(R+'src/config/models.yaml'))['model_params']
W=S+'w/lp/'
def _load(net,p,key=None):
    sd=torch.load(W+p,map_location='cpu',weights_only=True); sd=sd[key] if key else sd
    net.load_state_dict({k.replace('module.',''):v for k,v in sd.items()}); return net.eval()
class LP:
    def __init__(s,threads=4,bf16=True):
        torch.set_num_threads(threads); s.bf=bf16
        s.F=_load(AppearanceFeatureExtractor(**CFG['appearance_feature_extractor_params']),'base_models/appearance_feature_extractor.pth')
        s.M=_load(MotionExtractor(**CFG['motion_extractor_params']),'base_models/motion_extractor.pth')
        s.Wn=_load(WarpingNetwork(**CFG['warping_module_params']),'base_models/warping_module.pth')
        s.G=_load(SPADEDecoder(**CFG['spade_generator_params']),'base_models/spade_generator.pth')
        c=CFG['stitching_retargeting_module_params']; ck=torch.load(W+'retargeting_models/stitching_retargeting_module.pth',map_location='cpu',weights_only=True)
        def st(n,k):
            m=StitchingRetargetingNetwork(**c[n]); m.load_state_dict({a.replace('module.',''):v for a,v in ck[k].items()}); return m.eval()
        s.St=st('stitching','retarget_shoulder'); s.Lip=st('lip','retarget_mouth'); s.Eye=st('eye','retarget_eye')
        o=ort.SessionOptions(); o.intra_op_num_threads=threads; s.lm=ort.InferenceSession(W+'landmark.onnx',o,providers=['CPUExecutionProvider'])
    # --- landmarks (203 points) from an approximate previous set of points
    def landmarks(s,img,lmk,n=1):
        for _ in range(n):
            c=crop_image(img,lmk,dsize=224,scale=1.5,vy_ratio=-0.1); x=(c['img_crop'].astype('f4')/255).transpose(2,0,1)[None]
            lmk=_transform_pts(s.lm.run(None,{'input':x})[2][0].reshape(-1,2)*224,M=c['M_c2o'])
        return lmk
    def boot(s,img,cx,cy,r,n=4):
        # start from a rough circle: 101-point style layout is not needed, landmark.onnx only needs a rough crop
        x0,y0,x1,y1=[int(v) for v in (cx-1.5*r,cy-1.5*r,cx+1.5*r,cy+1.5*r)]; pad=int(2*r); I=cv2.copyMakeBorder(img,pad,pad,pad,pad,cv2.BORDER_REPLICATE)
        c=cv2.resize(I[y0+pad:y1+pad,x0+pad:x1+pad],(224,224),interpolation=cv2.INTER_AREA); k=3*r/224
        l=s.lm.run(None,{'input':(c.astype('f4')/255).transpose(2,0,1)[None]})[2][0].reshape(-1,2)*224*k+np.array([x0,y0])
        return s.landmarks(img,l.astype('f4'),n)
    @staticmethod
    def crop(img,lmk,dsize=512,scale=2.3,vy=-0.125,rot=True):
        return crop_image(img,lmk,dsize=dsize,scale=scale,vx_ratio=0,vy_ratio=vy,flag_do_rot=rot)
    @staticmethod
    def prep(crop512): return torch.from_numpy(cv2.resize(crop512,(256,256),interpolation=cv2.INTER_AREA).astype('f4')/255).permute(2,0,1)[None]
    def ctx(s): return torch.autocast('cpu',dtype=torch.bfloat16,enabled=s.bf)
    @torch.no_grad()
    def info(s,x):
        k=s.M(x); b=x.shape[0]
        for a in ('pitch','yaw','roll'): k[a]=headpose_pred_to_degree(k[a])[:,None]
        k['kp']=k['kp'].reshape(b,-1,3); k['exp']=k['exp'].reshape(b,-1,3); return {a:(v.float() if torch.is_tensor(v) else v) for a,v in k.items()}
    @torch.no_grad()
    def feat(s,x):
        with s.ctx(): return s.F(x).float()
    @staticmethod
    def kpts(i,exp=None,pitch=None,yaw=None,roll=None,scale=None,t=None):
        g=lambda v,k: i[k] if v is None else v
        Rm=get_rotation_matrix(g(pitch,'pitch'),g(yaw,'yaw'),g(roll,'roll')); x=(i['kp']@Rm+g(exp,'exp'))*g(scale,'scale')[...,None]
        x[:,:,:2]+=g(t,'t')[:,None,:2]; return x
    @torch.no_grad()
    def stitch(s,xs,xd):
        b=xs.shape[0]; d=s.St(torch.cat([xs.view(b,-1),xd.view(b,-1)],1)); o=xd+d[:,:63].reshape(b,21,3); o[...,:2]+=d[:,63:65].reshape(b,1,2); return o
    @torch.no_grad()
    def draw(s,f,xs,xd):
        with s.ctx():
            o=s.Wn(f,kp_source=xs,kp_driving=xd)['out']; o=s.G(feature=o)
        return (o.float().clamp(0,1)[0].permute(1,2,0).numpy()*255+.5).astype('uint8')
def paste(img,out512,M_c2o,mask):
    h,w=img.shape[:2]; k=out512.shape[0]/512; A=np.array(M_c2o,dtype='f8')[:2].copy(); A[:,:2]/=k
    a=cv2.warpAffine(mask,A,(w,h),flags=cv2.INTER_LINEAR)[...,None]; o=cv2.warpAffine(out512.astype('f4'),A,(w,h),flags=cv2.INTER_CUBIC)
    return np.clip(img*(1-a)+o*a,0,255)
def _ratio(l,a,b,c,d,eps=1e-6): return float(np.linalg.norm(l[a]-l[b])/(np.linalg.norm(l[c]-l[d])+eps))
def lip_ratio(l): return _ratio(l,90,102,48,66)     # inner-lip gap / mouth width (203-point layout)
def eye_ratio(l): return [_ratio(l,6,18,0,12),_ratio(l,30,42,24,36)]
def lip_close(s,xs,l,target=0.0):
    with torch.no_grad(): return s.Lip(torch.cat([xs.view(1,-1),torch.tensor([[lip_ratio(l),target]],dtype=torch.float32)],1)).reshape(1,21,3)
LP.lip_close=lip_close
