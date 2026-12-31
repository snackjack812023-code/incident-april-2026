# FLUX.2 klein 4B image editing on CPU (bf16). usage: klein_gen.py jobs.json ; job: {out, emb, refs:[..], w, h, seed, steps}
import sys, json, time, torch, numpy as np
from pathlib import Path
from PIL import Image
S=Path(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); K=S/'w/klein'
from diffusers import Flux2KleinPipeline, Flux2Transformer2DModel, AutoencoderKLFlux2, FlowMatchEulerDiscreteScheduler
jobs=json.load(open(sys.argv[1])); t=time.time(); torch.set_num_threads(4)
tr=Flux2Transformer2DModel.from_pretrained(K/'transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True).eval()
vae=AutoencoderKLFlux2.from_pretrained(K/'vae',torch_dtype=torch.float32).eval()
pipe=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K/'scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True)
pipe.set_progress_bar_config(disable=True); print('load',round(time.time()-t,1),flush=True)
for j in jobs:
    out=S/'still'/j['out']
    if out.exists() and not j.get('force'): continue
    t=time.time(); e=torch.load(S/'emb_klein'/f"{j['emb']}.pt")['e']
    refs=[Image.open(S/r).convert('RGB') for r in j.get('refs',[])]
    if j.get('refmp'):
        for i,r in enumerate(refs):
            k=(j['refmp']*1e6/(r.width*r.height))**.5
            if k<1: refs[i]=r.resize((round(r.width*k),round(r.height*k)),Image.LANCZOS)
    g=torch.Generator().manual_seed(j['seed'])
    with torch.no_grad():
        # text_encoder is not loaded, so give the pipe its device/dtype through the embeddings
        im=pipe(image=refs or None,prompt_embeds=e,height=j['h'],width=j['w'],num_inference_steps=j.get('steps',4),guidance_scale=1.0,generator=g,output_type="latent").images; t1=time.time()
        x=vae.decode(im.float(),return_dict=False)[0][0].clamp(-1,1).permute(1,2,0).numpy(); im=Image.fromarray(((x+1)*127.5+.5).clip(0,255).astype("uint8"))
    im.save(out); print(j['out'],round(time.time()-t,1),'s, decode',round(time.time()-t1,1),flush=True)
