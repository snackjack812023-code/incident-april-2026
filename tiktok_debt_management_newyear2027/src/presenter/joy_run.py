# audio -> LivePortrait motion (JoyVASA, MIT). usage: joy_run.py vo.wav out.npz seed cfg
import sys, math, pickle, argparse, torch, numpy as np, soundfile as sf, time
import torch.nn.functional as F
from pathlib import PosixPath
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; sys.path.insert(0,S+'repos/JoyVASA')
torch.set_num_threads(int(sys.argv[5]) if len(sys.argv)>5 else 2)
import src.modules.common as C
_m=C.enc_dec_mask; C.enc_dec_mask=lambda T,S_,frame_width=2,expansion=0,device='cpu': _m(T,S_,frame_width,expansion,'cpu')
import src.modules.dit_talking_head as D; D.enc_dec_mask=C.enc_dec_mask
from transformers import HubertModel
class Hub(HubertModel):
    def forward(self,x,output_fps=25,frame_num=None,**k):
        f=self.feature_extractor(x)
        if frame_num is not None: f=f[:,:,:round(frame_num*50/output_fps)]
        f=F.interpolate(f,size=frame_num,align_corners=True,mode='linear').transpose(1,2)
        h=self.encoder(self.feature_projection(f))
        return type('O',(),{'last_hidden_state':h[0]})
class DTH(D.DitTalkingHead):
    pass
# build the network without its own (path-bound) audio encoder loader
torch.serialization.add_safe_globals([argparse.Namespace,PosixPath])
ck=torch.load(S+'w/joy/motion_generator_hubert_chinese.pt',map_location='cpu',weights_only=True); a=ck['args']; sd=ck['model']
class Fake:
    @staticmethod
    def from_pretrained(p): return Hub.from_pretrained(S+'w/joy/hubert')
import src.modules.hubert as H; H.HubertModel=Fake
net=D.DitTalkingHead(device='cpu',target=a.target,architecture=a.architecture,motion_feat_dim=a.motion_feat_dim,fps=a.fps,n_motions=a.n_motions,n_prev_motions=a.n_prev_motions,audio_model=a.audio_model,feature_dim=a.feature_dim,n_diff_steps=a.n_diff_steps,diff_schedule=a.diff_schedule,cfg_mode=a.cfg_mode,guiding_conditions=a.guiding_conditions)
r=net.load_state_dict({k.replace('module.',''):v for k,v in sd.items()},strict=False); print('missing',[k for k in r.missing_keys][:6],'unexpected',[k for k in r.unexpected_keys][:6])
net.eval()
class RU(pickle.Unpickler):
    def find_class(self,m,n):
        if (m,n) in {('numpy.core.multiarray','_reconstruct'),('numpy','ndarray'),('numpy','dtype'),('numpy._core.multiarray','_reconstruct')}: return super().find_class(m.replace('numpy.core','numpy._core'),n)
        raise pickle.UnpicklingError((m,n))
T=RU(open(S+'w/joy/motion_template.pkl','rb')).load()
x,sr=sf.read(sys.argv[1],dtype='float32'); x=x.mean(1) if x.ndim>1 else x
from scipy.signal import resample_poly
g=math.gcd(sr,16000); x=resample_poly(x,16000//g,sr//g).astype('float32'); dur=len(x)/16000
seed=int(sys.argv[3]); cfg=float(sys.argv[4]); torch.manual_seed(seed)
A=F.pad(torch.from_numpy(x),(1280,640)); unit=16000/a.fps; nS=round(unit*a.n_motions); clip=int(len(A)/16000*a.fps); nsub=1 if clip<=a.n_motions else math.ceil(clip/a.n_motions)
pad=nS*nsub-len(A); pf=math.ceil(pad/unit); A=F.pad(A,(0,max(pad,0))); out=[]; pm=pa=noise=None; t0=time.time()
for i in range(nsub):
    ind=torch.ones(1,a.n_motions)
    if i==nsub-1 and pf>0: ind[:,-pf:]=0
    au=A[round(i*a.n_motions*unit):round((i+1)*a.n_motions*unit)][None]
    m,noise,af=net.sample(au,pm,pa,noise,indicator=ind,cfg_mode='incremental',cfg_cond=['audio'],cfg_scale=cfg,dynamic_threshold=0)
    pm=m[:,-a.n_prev_motions:].clone(); pa=af[:,-a.n_prev_motions:]; out.append(m if not(i==nsub-1 and pf>0) else m[:,:-pf])
m=torch.cat(out,1)[0].numpy(); m=m[2:]  # the 1280-sample lead-in is 2 frames
exp=(m[:,:63]*T['std_exp']+T['mean_exp']).reshape(-1,21,3)
sc=lambda c,n: m[:,c:c+1]*(T['max_'+n]-T['min_'+n])+T['min_'+n]
np.savez(sys.argv[2],exp=exp.astype('f4'),pitch=sc(67,'pitch'),yaw=sc(68,'yaw'),roll=sc(69,'roll'),t=m[:,64:67]*(T['max_t']-T['min_t'])+T['min_t'],scale=sc(63,'scale'),fps=25,extra=m[:,70:])
print('motion',exp.shape,'dur',round(dur,2),'took',round(time.time()-t0,1))
