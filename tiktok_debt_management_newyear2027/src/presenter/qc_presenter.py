# check the presenter on the finished video: qc_presenter.py final.mp4 [threads]
# lips against the voice, movement, blinks, picture sheets every 0.2 s, and the man on the cover next to the presenter of every scene
# lips: the opening of the mouth in the picture against the open vowels in the voice (energy at 480-1100 Hz over 80-420 Hz, during speech only).
# Loudness is not used: a loud "oo" or "ee" has a nearly closed mouth, so it says little about the lips.
import sys,subprocess,json; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from lp_lib import *; from PIL import Image,ImageDraw,ImageFont
V=sys.argv[1]; th=int(sys.argv[2]) if len(sys.argv)>2 else 4; D=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'; lp=LP(threads=th); W,H=1080,1920
# scene: first frame, frame count, rough face centre + radius on the 1080x1920 picture
SC=json.load(open(S+'qc_scenes.json')); F=ImageFont.truetype(D+'web/fonts/Kanit-Medium.ttf',24)
vo=np.load(D+'vo/vo48.npy').astype('f4'); vo=vo if vo.ndim==1 else vo.mean(-1); vo/=np.abs(vo).max()
from scipy.signal import stft; from scipy.ndimage import gaussian_filter1d as gs
_f,_t,_Z=stft(vo,48000,nperseg=1536,noverlap=1056); _P=np.abs(_Z)**2; _b=lambda a,b: 10*np.log10(_P[(_f>=a)&(_f<b)].sum(0)+1e-9)
_all=_b(80,5000); OPEN=np.clip(_b(480,1100)-_b(80,420)+20,0,30)*(_all>_all.max()-38)
PARTS=[(q['t0'],q['t1']) for q in json.JSONDecoder().raw_decode(open(D+'web/vo_data.js').read().split('window.VO=',1)[1])[0]['parts']]
AHEAD=list(range(-250,251,10)); pool=[]
def timing(series):
    # correlation of the mouth with the voice for each offset; positive = the lips are ahead of the sound
    r=[]
    for ms in AHEAD:
        A,B=[],[]
        for q,l in series:
            k=np.array([any(a-.08<=x<=b+.08 for a,b in PARTS) for x in q]); a=gs(l,.8)[k]; b=gs(np.interp(q+ms/1000,_t,OPEN),.8)[k]; A.append((a-a.mean())/a.std()); B.append((b-b.mean())/(b.std()+1e-6))
        r.append(float(np.corrcoef(np.concatenate(A),np.concatenate(B))[0,1]))
    i=int(np.argmax(r)); return AHEAD[i],r[i]
def tile(im,l,w=460,h=620):
    # head and shoulders at the same head size in every tile; l = face landmarks
    c=(l.min(0)+l.max(0))/2; k=286/np.ptp(l[:,1]); x,y=c[0]-w/k*.5,c[1]-h/k*.42; return Image.fromarray(im).crop((round(x),round(y),round(x+w/k),round(y+h/k))).resize((w,h),Image.LANCZOS)
cv=cv2.imread(S+'ref/char_crop.png')[:,:,::-1].copy(); SIDE=[('คนในภาพหน้าปก',tile(cv,lp.boot(cv,488,320,200)))]; AT=dict(s1=.6,s2=14.2,s3=33.8,s4=47.3,s5=52.3); out=[]
for n,(f0,cnt,cx,cy,r) in SC['scenes'].items():
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,f0/30-0.0005):.4f}','-i',V,'-frames:v',str(cnt),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; fr=np.frombuffer(p,np.uint8).reshape(-1,H,W,3); assert len(fr)==cnt,(len(fr),cnt)
    l=lp.boot(fr[0].copy(),cx,cy,r); lip=[];eye=[];cen=[]
    for i in range(cnt):
        l=lp.landmarks(fr[i],l,1); lip.append(lip_ratio(l)); eye.append(np.mean(eye_ratio(l))); cen.append(l.mean(0))
        if f0+i==round(AT[n]*30): SIDE.append((f'คลิป v2 · {AT[n]} วิ',tile(fr[i],l)))
    lip=np.array(lip); cen=np.array(cen); eye=np.array(eye); pool.append(((f0+np.arange(cnt))/30,lip)); ahead,corr=timing(pool[-1:])
    big=np.stack([cv2.resize(f,(135,240),interpolation=cv2.INTER_AREA) for f in fr]).astype('f4'); mv=np.abs(np.diff(big,axis=0)).mean((1,2,3))
    out.append(dict(scene=n,frames=cnt,lip_voice_corr=round(corr,2),lips_ahead_ms=ahead,lip_range=[round(float(lip.min()),2),round(float(lip.max()),2)],head_travel_px=[round(float(np.ptp(cen[:,0])),1),round(float(np.ptp(cen[:,1])),1)],blinks=int(((eye[1:]<0.12)&(eye[:-1]>=0.12)).sum()),max_jump=round(float(mv.max()),2),median_change=round(float(np.median(mv)),2),still_frames=int((mv<0.03).sum())))
    print(out[-1],flush=True)
    ix=list(range(0,cnt,6)); cols=9; tw=210; x0,y0,x1,y1=SC['box'][n]; thh=int((y1-y0)*tw/(x1-x0)); sh=Image.new('RGB',(cols*tw,((len(ix)+cols-1)//cols)*(thh+28)),(14,16,22)); d=ImageDraw.Draw(sh)
    for q,i in enumerate(ix):
        X,Y=(q%cols)*tw,(q//cols)*(thh+28); sh.paste(Image.fromarray(fr[i][y0:y1,x0:x1]).resize((tw,thh),Image.LANCZOS),(X,Y+28)); d.text((X+6,Y+1),f'{(f0+i)/30:.2f}s',fill=(255,214,90),font=F)
    sh.save(D+f'qc/presenter_{n}.jpg',quality=87)
ahead,corr=timing(pool); out.append(dict(scene='all',frames=sum(len(l) for _,l in pool),lip_voice_corr=round(corr,2),lips_ahead_ms=ahead)); print(out[-1])
json.dump(out,open(D+'qc/presenter_check.json','w'),indent=1)
sh=Image.new('RGB',(460*len(SIDE),668),(14,16,22)); d=ImageDraw.Draw(sh)
for i,(n,im) in enumerate(SIDE): sh.paste(im,(i*460,48)); d.text((i*460+14,8),n,fill=(255,214,90),font=F)
sh.save(D+'qc/presenter_vs_cover.jpg',quality=90)
