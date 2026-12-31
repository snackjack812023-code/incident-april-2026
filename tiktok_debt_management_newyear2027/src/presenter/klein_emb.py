# prompt embeddings for FLUX.2 klein (Qwen3 text encoder), saved to disk so the transformer can be loaded alone later
import sys, json, time, torch
from pathlib import Path
S=Path(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); K=S/'w/klein'
prompts=json.load(open(sys.argv[1])); out=S/'emb_klein'; out.mkdir(exist_ok=True)
todo={k:v for k,v in prompts.items() if not (out/f'{k}.pt').exists() or torch.load(out/f'{k}.pt')['text']!=v}
if not todo: print('nothing to do'); sys.exit()
from transformers import AutoTokenizer, Qwen3ForCausalLM
from diffusers import Flux2KleinPipeline
t=time.time(); tok=AutoTokenizer.from_pretrained(K/'tokenizer'); te=Qwen3ForCausalLM.from_pretrained(K/'text_encoder',dtype=torch.bfloat16,low_cpu_mem_usage=True).eval(); print('load',round(time.time()-t,1))
pipe=Flux2KleinPipeline(scheduler=None,vae=None,text_encoder=te,tokenizer=tok,transformer=None,is_distilled=True)
with torch.no_grad():
    for k,v in todo.items():
        t=time.time(); e,ids=pipe.encode_prompt(v,device='cpu'); torch.save(dict(text=v,e=e.to(torch.bfloat16)),out/f'{k}.pt'); print(k,tuple(e.shape),round(time.time()-t,1),'s',flush=True)
