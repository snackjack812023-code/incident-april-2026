# layered presenter: joints for the arms, breathing / sway / neck for the body, everything sampled once from the sharp layers
import sys,json,numpy as np,cv2; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; P=S+'pup/'
ML,MR,MT=130,200,70                      # room around the picture (picture pixels), so raised hands are never cut
R=lambda a: np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
ss=lambda x: np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); st=lambda x,a,b: ss((x-a)/(b-a))
# joints: E = elbow, W = wrist, ax = direction of the forearm, ww = soft zone of the wrist bend (along the forearm)
ARM={'R_wave':dict(E=(624,822),W=(618,600),ww=(-14,26)),'R_finger':dict(E=(630,824),W=(612,598),ww=(-14,26)),'R_fist':dict(E=(622,858),W=(640,640),ww=(-14,26)),
     'L_palm':dict(E=(88,893),W=(330,798),ww=(-18,34),so=(-64,14)),'L_thumb':dict(E=(88,890),W=(262,690),ww=(-14,26),so=(-66,8)),'P_point':dict(E=(168,792),W=(400,640),ww=(-14,30),U=(100,560))}
_RT=[(745,1040),(548,1040),(541,990),(534,940),(523,900),(520,850),(521,800)]
_LT=[(163,1040),(-9,1040)]
CUT={'R_wave':[(526,783),(545,819),(563,843),(580,856),(600,862),(640,866),(745,866)]+_RT,'R_finger':[(526,783),(545,819),(563,843),(580,856),(600,862),(640,866),(745,866)]+_RT,
     'R_fist':[(519,838),(537,868),(556,888),(576,898),(600,902),(745,902)]+_RT[:-2]+[(520,868)],
     'L_palm':[(-9,893),(24,893),(28,917),(40,937),(58,951),(80,957),(104,954),(126,942),(142,922),(151,897),(153,868),(160,838),(168,812),(169,800),(173,840),(163,900),(160,950)]+_LT,
     'L_thumb':[(-9,893),(24,893),(28,917),(40,937),(58,951),(80,957),(104,954),(126,942),(142,922),(151,897),(153,868),(160,838),(168,812),(169,800),(173,840),(163,900),(160,950)]+_LT}
def polymask(pts,hw,ss_=4,soft=1.0):
    m=np.zeros((hw[0]*ss_,hw[1]*ss_),'u1'); cv2.fillPoly(m,[np.round(np.array(pts)*ss_).astype('i4')],255); m=cv2.resize(m,(hw[1],hw[0]),interpolation=cv2.INTER_AREA).astype('f4')/255; return cv2.GaussianBlur(m,(0,0),soft)
class Puppet:
    def __init__(s,shot,K=1.25,up=None):
        s.s3=shot=='s3'; s.K=K; b=np.load(P+('body3.npz' if s.s3 else 'body.npz')); s.H,s.W=b['a'].shape; s.up=up; s.L={}
        s.body=s.big(b['rgb'],b['a']); s.names=['P_point'] if s.s3 else ['R_wave','R_finger','R_fist','L_palm','L_thumb']
        for n in s.names: z=np.load(P+n+'.npz'); s.L[n]=s.big(z['rgb'],z['a'])
        s.ow,s.oh=int(round((s.W+ML+MR)*K/2)*2),int(round((s.H+MT)*K/2)*2)
        yy,xx=np.mgrid[0:s.oh,0:s.ow].astype('f4'); s.px=(xx+0.5)/K-0.5-ML; s.py=(yy+0.5)/K-0.5-MT
        s.N=(362.0,455.0) if s.s3 else (348.0,440.0); s.piv=(320.0,1420.0) if s.s3 else (368.0,1300.0)
        if not s.s3:
            s.cut={}
            for k,v in CUT.items():
                m=polymask(v,(s.H,s.W)) if k[0]=='R' else s.under(k)
                s.cut[k]=cv2.resize(m,(s.body.shape[1],s.body.shape[0]),interpolation=cv2.INTER_LINEAR)
    def under(s,n):
        a=np.load(P+n+'.npz')['a'].astype('f4'); yy,xx=np.mgrid[0:s.H,0:s.W].astype('f8'); keep=np.ones((s.H,s.W),'f4')
        for r in ((-30,-25,-20,-15,-10,-5,0,2) if n=='L_palm' else (-8,-5,-2,0,2)):
            x,y=xx.copy(),yy.copy()
            for _ in range(14): fx,fy,ang,_w=s.arm_fwd(n,x,y,dict(rot=np.deg2rad(r))); ex=xx-fx; ey=yy-fy; c,sn=np.cos(-ang),np.sin(-ang); x=x+c*ex-sn*ey; y=y+sn*ex+c*ey
            keep=np.minimum(keep,cv2.remap(a,x.astype('f4'),y.astype('f4'),cv2.INTER_LINEAR))
        keep=cv2.erode(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); has=(a>0.5).any(0); top=np.where(has,np.argmax(a>0.5,axis=0),0).astype('f4'); i0=int(np.argmax(has)); top[:i0]=top[i0]; top=cv2.GaussianBlur(top[None],(0,0),3)[0]
        # the hanging lower arm of the plate: from a little below the upper edge of the forearm downwards, never into the jacket
        x=np.arange(s.W,dtype='f8'); y0=top+20+40*st(x,45,90); z=st(yy,y0[None]-1.5,y0[None]+1.5)*polymask([(-9,840),(174,840),(166,880),(157,915),(157,940),(159,960),(162,990),(163,1040),(-9,1040)],(s.H,s.W),soft=0.5); return cv2.GaussianBlur(np.clip(z*(1-keep),0,1).astype('f4'),(0,0),0.8)
    def big(s,rgb,a):
        sz=(int(round(rgb.shape[1]*s.K)),int(round(rgb.shape[0]*s.K)))
        F=s.up(rgb,sz,0.7) if s.up else cv2.resize(rgb,sz,interpolation=cv2.INTER_AREA if s.K<1 else cv2.INTER_CUBIC).astype('f4')
        A=cv2.resize(a.astype('f4'),sz,interpolation=cv2.INTER_AREA if s.K<1 else cv2.INTER_CUBIC).clip(0,1); return np.dstack([F.clip(0,255)*A[...,None],A]).astype('f4')      # premultiplied
    # smooth body movement: displacement of a body point (picture pixels) at pose q
    def dbody(s,x,y,q):
        top=560 if not s.s3 else 575; low=880 if not s.s3 else 900
        w=1-st(y,top,low)                                             # shoulders, chest, head: move with breathing and shrug
        hw=1-st(y,s.N[1]-52,s.N[1]+22); f=q['phi']; px,py=s.piv
        cx=s.N[0]; sh=np.clip(np.abs(x-cx)/230,0,1)*(1-hw)            # the outer shoulders rise more than the neck
        ux=q['br']*0.0022*(x-cx)*w*(1-hw); uy=-(q['br']*1.5+q['shrug']*(0.45+0.55*sh))*w*(1-0.45*hw)
        for n,a in q['arms']:
            if n[0] not in 'LR': continue
            at=float(1-st(np.hypot(a.get('dx',0.0),a.get('dy',0.0)),34,90)); 
            if at<=0: continue
            wa=(st(x,522,552) if n[0]=='R' else st(-x,-192,-150))*st(y,575,800)*at*(1-st(y,905,990)); ux=ux+wa*a.get('dx',0.0); uy=uy+wa*a.get('dy',0.0)
        X=x+ux; Y=y+uy; c,sn=np.cos(f)-1,np.sin(f); ux=ux+c*(X-px)-sn*(Y-py)+q['sx']; uy=uy+sn*(X-px)+c*(Y-py)+q['sy']
        # neck: the head tilts and leans a little more than the body
        r=q['neck']; c,sn=np.cos(r)-1,np.sin(r); ux=ux+hw*(c*(x-s.N[0])-sn*(y-s.N[1])+q['hx']); uy=uy+hw*(sn*(x-s.N[0])+c*(y-s.N[1])+q['hy']); return ux,uy
    def inv_body(s,q,it=5):
        k=4; X=s.px[::k,::k]; Y=s.py[::k,::k]; x,y=X.copy(),Y.copy()
        for _ in range(it): ux,uy=s.dbody(x,y,q); x,y=X-ux,Y-uy
        dx=cv2.resize(x-X,(X.shape[1]*k,X.shape[0]*k),interpolation=cv2.INTER_CUBIC); dy=cv2.resize(y-Y,(X.shape[1]*k,X.shape[0]*k),interpolation=cv2.INTER_CUBIC)
        # cv2.resize treats samples as cell centres: shift the coarse grid back to the pixel grid
        M=np.float32([[1,0,-(k-1)/2],[0,1,-(k-1)/2]]); dx=cv2.warpAffine(dx,M,(s.ow,s.oh),borderMode=cv2.BORDER_REPLICATE); dy=cv2.warpAffine(dy,M,(s.ow,s.oh),borderMode=cv2.BORDER_REPLICATE); return s.px+dx,s.py+dy
    def samp(s,im,x,y,interp=cv2.INTER_CUBIC):
        return cv2.remap(im,((x+0.5)*s.K-0.5).astype('f4'),((y+0.5)*s.K-0.5).astype('f4'),interp,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    def arm_fwd(s,n,x,y,a):
        J=ARM[n]; E=np.array(J['E'],'f8'); W=np.array(J['W'],'f8'); ax=(W-E)/np.linalg.norm(W-E); fo=a.get('fold',0.0)
        d=(x-W[0])*ax[0]+(y-W[1])*ax[1]; w=st(d,*J['ww']); r=a.get('wr',0.0); c,sn=np.cos(r)-1,np.sin(r); u=x-W[0]; v=y-W[1]; x1=x+w*(c*u-sn*v); y1=y+w*(sn*u+c*v); ang=w*r
        if fo>0:
            yk=438+0.10*(x-640); up=np.clip(yk-y,0,None); lat=st(x-0.12*(438-y),596,612); y1=y1+0.80*fo*lat*up; th=np.clip((540-x)/45,0,1)*st(y,540,470); x1=x1+fo*18*th; y1=y1-fo*4*th
        t=a.get('rot',0.0); k=a.get('sc',1.0)
        if 'U' in J:      # soft elbow: the upper arm stays, the forearm turns
            U=np.array(J['U'],'f8'); uu=(U-E)/np.linalg.norm(U-E); dd=ax-uu; dd/=np.linalg.norm(dd); we=st((x-E[0])*dd[0]+(y-E[1])*dd[1],-46,52)
        elif 'so' in J: g=float(1-st(abs(t),np.deg2rad(32),np.deg2rad(60))); we=1-(1-st((x-E[0])*ax[0]+(y-E[1])*ax[1],*J['so']))*g
        else: we=1.0
        c,sn=np.cos(t)-1,np.sin(t); u=x1-E[0]; v=y1-E[1]; x2=x1+we*(c*u-sn*v); y2=y1+we*(sn*u+c*v); return x2,y2,ang+we*t,we
    def arm_inv(s,n,X,Y,a,q,it=7):
        # output point -> point of the arm layer. first the rigid part (body at the elbow + shift), then a few exact correction steps for the joints
        J=ARM[n]; E=np.array(J['E'],'f8'); ux,uy=s.dbody(np.array([[E[0]]]),np.array([[E[1]]]),dict(q,arms=[])); f=q['phi']; tx=float(ux[0,0])+a.get('dx',0.0); ty=float(uy[0,0])+a.get('dy',0.0)
        c,sn=np.cos(-f),np.sin(-f); u=X-E[0]-tx; v=Y-E[1]-ty; x0=E[0]+c*u-sn*v; y0=E[1]+sn*u+c*v
        if 'U' in J: x,y=x0.copy(),y0.copy()
        else: t=-(a.get('rot',0.0)); c,sn=np.cos(t),np.sin(t); u=x0-E[0]; v=y0-E[1]; x=E[0]+c*u-sn*v; y=E[1]+sn*u+c*v
        for _ in range(it):
            fx,fy,ang,_w=s.arm_fwd(n,x,y,a); ex=x0-fx; ey=y0-fy; c,sn=np.cos(-ang),np.sin(-ang); x=x+c*ex-sn*ey; y=y+sn*ex+c*ey
        return x,y
    def arm_pt(s,n,p,a,q):
        # where a point of an arm layer ends up in the output (picture pixels)
        J=ARM[n]; E=np.array(J['E'],'f8'); x,y,_,_=s.arm_fwd(n,np.array([[float(p[0])]]),np.array([[float(p[1])]]),a); ux,uy=s.dbody(np.array([[E[0]]]),np.array([[E[1]]]),dict(q,arms=[])); f=q['phi']; c,sn=np.cos(f),np.sin(f); u=x-E[0]; v=y-E[1]
        return float((E[0]+c*u-sn*v+ux+a.get('dx',0.0))[0,0]),float((E[1]+sn*u+c*v+uy+a.get('dy',0.0))[0,0])
    def layer(s,n,a,q):
        # only the part of the picture the arm can reach
        x,y=None,None; k=6; X=s.px[::k,::k]; Y=s.py[::k,::k]; gx,gy=s.arm_inv(n,X.astype('f8'),Y.astype('f8'),a,q)
        dx=(gx).astype('f4'); dy=(gy).astype('f4'); M=np.float32([[1/k,0,0],[0,1/k,0]])
        # bilinear upsampling of the smooth map with exact alignment
        yy,xx=np.mgrid[0:s.oh,0:s.ow].astype('f4'); x=cv2.remap(dx,xx/k,yy/k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); y=cv2.remap(dy,xx/k,yy/k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        o=s.samp(s.L[n],x,y); o[...,3]=o[...,3].clip(0,1); o[...,:3]=np.minimum(o[...,:3].clip(0,None),255*o[...,3:])
        return o*a.get('al',1.0)
    def frame(s,q,head=None):
        """q: pose dict, head: optional replacement for the body layer (premultiplied, same size) with the moving face"""
        B=s.body if head is None else head
        if not s.s3:
            c=1.0
            for n,a in q['arms']:
                if n in s.cut: c=np.minimum(c,1-s.cut[n]*q.get('cut'+n[0],0))
            if not np.isscalar(c): B=B*c[...,None]
        x,y=s.inv_body(q); o=s.samp(B,x,y); o[...,3]=o[...,3].clip(0,1); o[...,:3]=np.minimum(o[...,:3].clip(0,None),255*o[...,3:])
        for n,a in q['arms']:
            if a.get('al',1.0)<=0.003: continue
            l=s.layer(n,a,q); g=float(st(a.get('rot',0.0),np.deg2rad(42),np.deg2rad(66))) if n[0]=='L' else 0.0
            if g>0:      # arm still hanging: its upper end melts into the sleeve of the body (not where there is only background behind it)
                E=ARM[n]['E']; ux,uy=s.dbody(np.array([[float(E[0])]]),np.array([[float(E[1])]]),dict(q,arms=[])); near=1-st(s.px-float(E[0]+ux[0,0]+a.get('dx',0.0)),105,160)      # only next to the elbow, never the hand
                l=l*(1-g*(1-st(s.py-float(E[1]+uy[0,0]+a.get('dy',0.0)),-52,2))*st(o[...,3],0.2,0.9)*near)[...,None].astype('f4')
            al=l[...,3]
            # soft contact shadow of the arm on the suit
            k=4; m=cv2.resize(al,(s.ow//k,s.oh//k),interpolation=cv2.INTER_AREA); sg=15*s.K/k; m=cv2.GaussianBlur(m,(0,0),sg); mv=np.float32([[1,0,-5*s.K],[0,1,20*s.K]]); m=cv2.warpAffine(cv2.resize(m,(s.ow,s.oh),interpolation=cv2.INTER_LINEAR),mv,(s.ow,s.oh)); o[...,:3]*=(1-0.42*m*(1-al))[...,None]
            o=l+o*(1-al[...,None])
        return o
