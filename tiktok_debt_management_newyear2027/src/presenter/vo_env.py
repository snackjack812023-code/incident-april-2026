# loudness of the voice per video frame (0..1, smoothed) -> mot/vo_env.npy; pup_anim.py uses it for the small body accents
import sys,soundfile as sf,numpy as np; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from scipy.ndimage import gaussian_filter1d as gs
S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; x,sr=sf.read(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/vo/vo.wav'); x=x.mean(1) if x.ndim>1 else x; h=sr/30; n=int(len(x)/h)
r=np.array([np.sqrt((x[int(i*h):int((i+1)*h)]**2).mean()) for i in range(n)]); np.save(S+'mot/vo_env.npy',gs(np.clip((20*np.log10(r+1e-5)+48)/34,0,1),2.0))
