# cut the pose pictures into layers for the presenter puppet: body without lower arms, and one forearm+hand layer per gesture.
# all 736x1024 pictures share the same body pixel for pixel, so the arms-down picture is a true clean plate behind every arm.  pup_assets.py [K] [names...]
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from matte_lib import *; from pathlib import Path; from pymatting import estimate_foreground_ml
O=Path(S)/'pup'; O.mkdir(exist_ok=True)
def spline(p,n=24):
    p=np.array(p,'f8'); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); r=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; r.append(0.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(r+[p[-1:]])
def poly(pts,hw,soft=0.8,ss=4):
    m=np.zeros((hw[0]*ss,hw[1]*ss),'u1'); cv2.fillPoly(m,[np.round(np.array(pts)*ss).astype('i4')],255); m=cv2.resize(m,(hw[1],hw[0]),interpolation=cv2.INTER_AREA).astype('f4')/255; return cv2.GaussianBlur(m,(0,0),soft) if soft else m
def matte(img,key):
    f=O/f'matte_{key}.npz'
    if not f.exists():
        r=RVM('resnet50',4)
        for _ in range(4): al=r(img,0.55)
        a,fg=clean(img,al); np.savez(f,a=a.astype('f4'),fg=fg.astype('f4'),raw=al.astype('f4'))
    z=np.load(f); return z['a'],z['fg'],z['raw']
def over_known(I,B,zone,th=26,wz=None):
    """alpha of a hand in front of the known body picture: core = clearly different from the plate, edge solved against the plate"""
    I=I.astype('f4'); B=B.astype('f4'); d=np.abs(I-B).max(2)*(zone>0.5); g=cv2.GaussianBlur(I,(0,0),0.8); skin=((g[...,0]-g[...,2])>24)&(g[...,0]>70); white=(g.min(2)>118)&((wz>0.5) if wz is not None else True); core=((cv2.GaussianBlur(d,(0,0),0.7)>th)&(skin|white)).astype('u1'); core=cv2.morphologyEx(core,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); core=cv2.morphologyEx(core,cv2.MORPH_CLOSE,np.ones((5,5))); n,lab,st,_=cv2.connectedComponentsWithStats(core); keep=np.zeros_like(core)
    for i in range(1,n):
        if st[i,4]>400: keep[lab==i]=1
    # holes inside the hand
    inv=(1-keep).astype('u1'); n,lab,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<600: keep[lab==i]=1
    fgc=cv2.erode(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); band=cv2.dilate(keep,np.ones((5,5)))
    _,lb=cv2.distanceTransformWithLabels((1-fgc).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); idx=np.zeros(lb.max()+1,'i8'); ff=np.flatnonzero(fgc); idx[lb.ravel()[ff]]=ff; F=cv2.blur(I,(3,3)).reshape(-1,3)[idx[lb]]
    v=F-B; al=((I-B)*v).sum(2)/np.maximum((v*v).sum(2),200.0); al=np.clip(al,0,1); a=np.where(fgc>0,1,np.where(band>0,al,0)).astype('f4'); return a
if __name__=='__main__':
    B=cv2.imread(S+'still/f_B2.png')[:,:,::-1].copy(); aB,fB,_=matte(B,'B2'); H,W=aB.shape
    lay={}
    # ---- right-hand side of the picture (his left arm)
    R={ 'wave':('f2_s1',[(577,560),(576,580),(575.5,612),(577,650),(578,700),(573,748),(567,795),(570,838),(588,866)],[(588,866),(620,880),(700,880),(736,800),(736,300),(480,300),(480,470),(520,520),(560,575)],(470,300,736,625)),
        'finger':('f2_s4',[(566,560),(567,580),(568,612),(571,650),(573,700),(571,760),(570,815),(580,845),(600,866)],[(600,866),(640,884),(736,884),(736,240),(490,240),(490,470),(530,520),(555,575)],(490,240,736,640)),
        'fist':('f2_s5',[(601,590),(599,615),(598,640),(595,668),(588,712),(573,765),(561,820),(562,868),(580,902)],[(580,902),(620,925),(736,925),(736,430),(535,430),(535,520),(575,575)],(535,430,736,690))}
    for k,(f,line,rest,hz) in R.items():
        I=cv2.imread(S+f'still/{f}.png')[:,:,::-1].copy(); aP,fP,_=matte(I,f); sl=poly(np.vstack([spline(line),np.array(rest)]),(H,W),0.9)
        zone=np.zeros((H,W),'f4'); zone[hz[1]:hz[3],hz[0]:hz[2]]=1; wz=np.zeros((H,W),'f4'); wz[line[0][1]-12:]=1; hand=over_known(I,B,zone,wz=wz)
        yy=np.mgrid[0:H,0:W][0]; hand*=(yy<line[2][1]+6)      # below the cuff the cut follows the sleeve line
        # above the cuff line the outline of the hand decides, below it the sleeve line
        s_only=sl*np.clip((yy-(line[1][1]-4))/6.0,0,1); a=np.minimum(np.maximum(np.minimum(hand,1),s_only),aP); lay['R_'+k]=(I,a)
    # ---- left-hand side of the picture (his right arm)
    Lp={'palm':('f2_s2',[(20,872),(48,884),(58,858),(75,832),(108,812),(165,800),(232,781),(297,751)],[(300,750),(318,800),(332,866),(346,876)],[(346,876),(250,914),(165,940),(100,963),(66,972),(20,975)],(292,680,736,905)),
        'thumb':('f2_s5',[(18,850),(36,838),(50,806),(80,776),(130,742),(162,712),(207,658)],[(222,640),(250,700),(272,748)],[(282,768),(232,822),(182,880),(130,927),(82,960),(18,962)],(196,490,400,760))}
    CUFF={'palm':[(298,752),(318,743),(330,738),(337,790),(352,812),(366,803),(374,805),(373,820),(361,837),(350,850),(332,864),(311,832),(297,790)],'thumb':[(223,641),(211,657),(235,697),(268,746),(293,717),(288,699),(280,694),(262,702),(240,672)]}
    for k,(f,top,cuff,bot,hz) in Lp.items():
        I=cv2.imread(S+f'still/{f}.png')[:,:,::-1].copy(); aP,fP,_=matte(I,f); sl=poly(np.vstack([spline(top),np.array(cuff),spline(bot)]),(H,W),0.9)
        zone=np.zeros((H,W),'f4'); zone[hz[1]:hz[3],hz[0]:hz[2]]=1; wz=np.zeros((H,W),'f4'); c0=CUFF[k]; wz=poly(c0,(H,W),0); wz=cv2.dilate(wz,np.ones((7,7))); hand=over_known(I,B,zone,wz=wz); a=np.minimum(np.maximum(np.maximum(sl,hand),poly(c0,(H,W),0.7)),aP); lay['L_'+k]=(I,a)
    for k,(I,a) in lay.items():
        fg=estimate_foreground_ml((I/255).astype('f8'),a.astype('f8')).astype('f4')*255; np.savez(O/f'{k}.npz',rgb=np.clip(fg,0,255).astype('u1'),a=a.astype('f4'))
    np.savez(O/'body.npz',rgb=np.clip(fB,0,255).astype('u1'),a=aB)
    I3=cv2.imread(S+'still/f2_s3.png')[:,:,::-1].copy(); P3=cv2.imread(S+'still/c_s3plate_1.png')[:,:,::-1].copy(); a3,f3,_=matte(I3,'f2_s3'); ap,fp,_=matte(P3,'s3plate'); h3,w3=a3.shape
    d=(P3.astype('f4')-I3.astype('f4')); far=(a3>0.98)&(ap>0.98); far[:470]=False; far[:,:230]=False; far[470:760,300:600]=False; off=np.median(d[far],axis=0); print('plate colour offset',off.round(2)); P3=np.clip(P3-off,0,255); fp=np.clip(fp-off,0,255)
    top=[(150,846),(118,812),(120,775),(140,748),(168,722),(205,703),(235,695),(262,679),(292,652),(326,624),(354,603)]; bot=[(431,722),(434,706),(428,694)]; low=[(431,706),(416,716),(396,729),(372,747),(340,771),(303,798),(258,822),(212,842),(172,851)]
    sl=poly(np.vstack([spline(top),np.array([(372,612),(402,646),(426,684),(433,704)]),spline(low)]),(h3,w3),0.9); zone=np.zeros((h3,w3),'f4'); zone[410:700,345:575]=1; cu=[(355,604),(376,589),(400,620),(430,652),(438,662),(418,687),(384,642)]; wz=cv2.dilate(poly(cu,(h3,w3),0),np.ones((5,5)))
    hand=over_known(I3,P3,zone,wz=wz); fore=np.minimum(np.maximum(np.maximum(sl,hand),poly(cu,(h3,w3),0.7)),a3)
    # the arm layer also carries the shoulder and the upper arm (they stay still, the bend happens smoothly at the elbow)
    up=poly(np.vstack([spline([(128,520),(160,552),(186,600),(203,655),(212,690),(215,712)]),np.array([(215,760),(205,838),(170,852),(140,846),(0,846),(0,505),(100,505)])]),(h3,w3),1.0); arm=np.minimum(np.maximum(up,fore),a3)
    fg=estimate_foreground_ml((I3/255).astype('f8'),arm.astype('f8')).astype('f4')*255; np.savez(O/'P_point.npz',rgb=np.clip(fg,0,255).astype('u1'),a=arm.astype('f4'))
    # body behind the arm: the plate where the forearm and the hand were
    di=cv2.distanceTransform((fore<=0.02).astype('u1'),cv2.DIST_L2,5); u=np.clip((di-5)/42.0,0,1); hole=(1-u*u*(3-2*u)).astype('f4'); hole=np.where((np.mgrid[0:h3,0:w3][0]<470),np.clip(1-(di-4)/6.0,0,1),hole).astype('f4'); yy,xx=np.mgrid[0:h3,0:w3]; keepL=np.clip((xx-176)/14.0,0,1)
    rgb=f3*(1-hole[...,None])+fp*hole[...,None]; al=a3*(1-hole)+np.minimum(ap,np.where(xx<190,np.minimum(a3,keepL),1))*hole; np.savez(O/'body3.npz',rgb=np.clip(rgb,0,255).astype('u1'),a=al.astype('f4'))
    z=al[...,None]; q=np.concatenate([(rgb*z+np.array([255,0,200])*(1-z)),(fg*arm[...,None]+np.array([255,0,200])*(1-arm[...,None]))],1).clip(0,255).astype('u1'); cv2.imwrite(S+'mot/layers3.jpg',q[:,:,::-1],[1,92])
    # check sheet on magenta
    out=[]
    for k in lay:
        z=np.load(O/f'{k}.npz'); a=z['a'][...,None]; out.append((z['rgb']*a+np.array([255,0,200])*(1-a)).astype('u1')[(260 if k[0]=='R' else 480):(940 if k[0]=='R' else 1000),(470 if k[0]=='R' else 0):(736 if k[0]=='R' else (660 if k=='L_palm' else 400))]); out[-1]=cv2.resize(out[-1],None,fx=760/out[-1].shape[0],fy=760/out[-1].shape[0],interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(S+'mot/layers.jpg',np.concatenate(out,1)[:,:,::-1],[1,92])
