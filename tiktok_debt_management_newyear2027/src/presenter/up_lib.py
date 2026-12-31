# light upscaler (Real-ESRGAN compact network, BSD-3): used to restore fine edges when the 768 px picture goes to 1080 px
import torch, torch.nn as nn, torch.nn.functional as F, numpy as np, cv2; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
class SRVGG(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.body=nn.ModuleList(b); s.up=up
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return F.pixel_shuffle(o,s.up)+F.interpolate(x,scale_factor=s.up,mode='nearest')
class Up:
    def __init__(s,model='general',denoise=0.5,threads=4,bf16=True):
        torch.set_num_threads(threads); s.bf=bf16
        if model=='general':
            a=torch.load(S+'w/up/realesr-general-x4v3.pth',map_location='cpu',weights_only=True)['params']; b=torch.load(S+'w/up/realesr-general-wdn-x4v3.pth',map_location='cpu',weights_only=True)['params']
            sd={k:a[k]*denoise+b[k]*(1-denoise) for k in a}; s.m=SRVGG(64,32)
        else: sd=torch.load(S+'w/up/realesr-animevideov3.pth',map_location='cpu',weights_only=True)['params']; s.m=SRVGG(64,16)
        s.m.load_state_dict(sd); s.m.eval()
    @torch.no_grad()
    def __call__(s,rgb,size,mix=1.0):
        x=torch.from_numpy(rgb.astype('f4')/255).permute(2,0,1)[None]
        with torch.autocast('cpu',dtype=torch.bfloat16,enabled=s.bf): o=s.m(x)
        o=(o.float().clamp(0,1)[0].permute(1,2,0).numpy()*255); o=cv2.resize(o,size,interpolation=cv2.INTER_AREA)
        if mix<1: o=o*mix+cv2.resize(rgb.astype('f4'),size,interpolation=cv2.INTER_LANCZOS4)*(1-mix)
        return o.clip(0,255)
