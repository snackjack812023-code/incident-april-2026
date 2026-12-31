# the performance: for every shot and time, the pose of the body, the arms and the head, timed to the spoken lines
import json,numpy as np,os; S=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
rad=np.deg2rad; pi=np.pi
c01=lambda x: min(max(x,0.0),1.0)
def ss(t,a,b): u=c01((t-a)/(b-a)); return u*u*(3-2*u)
def outb(t,a,b,k=1.3): u=c01((t-a)/(b-a)); v=u-1; return 1+(k+1)*v**3+k*v**2 if u>0 else 0.0
def rise(t,a,b,o=0.055):      # raise a hand: soft start, small overshoot, settle
    return ss(t,a,b)**0.92+o*np.sin(pi*c01((t-(b-0.10))/0.42))*(1-0.35*c01((t-b)/0.3))*(1 if t>b-0.10 else 0)
def inn(t,a,b): u=c01((t-a)/(b-a)); return u*u*u*0.55+u*u*0.45
def bump(t,a,b):  u=c01((t-a)/(b-a)); return np.sin(pi*u)**2
def hit(t,t0,f=2.6,d=5.5):      # quick accent that swings out softly
    x=t-t0; return 0.0 if x<=0 else np.sin(2*pi*f*x)*np.exp(-d*x)
def ramp(t,a,b,c,d): return ss(t,a,b)*(1-ss(t,c,d))
SHOT={'s1':(0,152),'s2':(343,130),'s3':(883,141),'s4':(1330,121),'s5':(1451,145)}      # first video frame, number of frames (30 fps)
BLINK={'s1':[1.08,2.52,4.12],'s2':[0.62,2.02,3.62],'s3':[0.92,2.55,4.02],'s4':[0.78,2.2,3.45],'s5':[0.95,2.6,4.05]}      # seconds inside the shot
_j=np.load(S+'mot/joy_s1.npz'); from scipy.ndimage import gaussian_filter1d as gs
JP={k:gs(_j[k][:,0].astype('f8'),2.2,mode='nearest') for k in ('pitch','yaw','roll')}; JM={k:float(np.median(v)) for k,v in JP.items()}
def joy(k,t):
    v=JP[k]; a=min(max(t*25,0),len(v)-1.001); i=int(a); return float(v[i]*(1-(a-i))+v[i+1]*(a-i)-JM[k])
if os.path.exists(S+'mot/vo_env.npy'): ENV=np.load(S+'mot/vo_env.npy')
else: ENV=np.zeros(1700)
def env(t): a=min(max(t*30,0),len(ENV)-1.001); i=int(a); return float(ENV[i]*(1-(a-i))+ENV[i+1]*(a-i))
lim=lambda x,m: m*np.tanh(x/m)
def base(shot,t,seed):
    u=t; o=lambda f,p: np.sin(2*pi*f*u+p+seed)
    e=env(t)-0.38
    q=dict(phi=rad(0.42*o(0.19,0.3)+0.20*o(0.43,1.1)),br=0.5+0.5*np.sin(2*pi*0.31*u+seed),shrug=1.6*e,sx=2.6*o(0.23,0.9)+1.2*o(0.51,2.0),sy=1.0*o(0.37,0.2)+1.8*e,
           neck=rad(0.9*o(0.27,1.7)+0.5*o(0.61,0.4)),hx=1.4*o(0.33,2.2),hy=2.4*e+0.8*o(0.47,1.0),arms=[],cutL=0.0,cutR=0.0,
           pitch=lim(0.95*joy('pitch',t),4.5)+2.6*e+0.5*o(0.4,0.6),yaw=lim(0.75*joy('yaw',t),4.5)+0.8*o(0.21,1.4),roll=lim(0.8*joy('roll',t),2.5)+0.5*o(0.29,0.2),brow=0.35*e,look=0.0,smile=0.0)
    return q
def s1(t):
    q=base('s1',t,0.0); A=q['arms']
    # hello: three waves, then the hand comes down
    ev=1-ss(t,1.12,1.55); ph=2*pi*2.05*t+0.6; dn=inn(t,1.5,1.96); q['cutR']=1-ss(t,1.76,1.9)
    if t<1.96: A.append(('R_wave',dict(rot=rad(0.5+8.0*np.sin(ph)*ev+10*dn),wr=rad(7.0*np.sin(ph-1.0)*ev-10*dn),dx=1.6*np.sin(ph)*ev-26*dn,dy=800*dn-4*ev)))
    q['phi']+=rad(-0.45*(1-dn)+0.35*np.sin(ph-0.5)*ev); q['shrug']+=2.5*(1-dn)
    q['roll']+=-1.6*(1-ss(t,1.3,1.9)); q['pitch']+=4.2*bump(t,0.12,0.75)-1.0*(1-ss(t,1.3,1.9)); q['smile']=0.6*(1-ss(t,1.4,1.9)); q['brow']+=0.5*bump(t,0.1,1.0)
    # the question: open palm in front of the chest, lifts on the last word
    if t>=1.895:
        up=rise(t,1.92,2.46); q['cutL']=1.0; tw=ss(t,3.0,3.35)*(1-ss(t,4.05,4.3))
        wt=bump(t,3.26,3.98); rot=66-93*up+2.6*bump(t,2.62,3.05)+2.2*tw-6.0*wt-5.0*ss(t,4.20,4.5)+2.0*hit(t,4.5)
        A.append(('L_palm',dict(rot=rad(rot+40*(1-ss(t,1.885,2.05))),wr=rad(-26+43*ss(t,1.98,2.42)-4*tw+3.4*bump(t,3.16,3.6)-3.0*bump(t,3.62,4.12)+3.2*bump(t,4.12,4.46)+3*ss(t,4.24,4.56)),dx=6*tw,dy=-6*ss(t,4.22,4.5)+3*bump(t,2.62,3.05))))
        q['phi']+=rad(0.55*ss(t,1.95,2.5)-0.35*tw); q['shrug']+=3*up+8.5*ramp(t,4.2,4.45,4.8,5.05); q['neck']+=rad(-1.6*ramp(t,4.2,4.5,5.2,5.6)+1.0*ramp(t,2.1,2.5,3.0,3.3)); q['pitch']+=2.6*bump(t,2.6,3.1)-2.4*ramp(t,3.05,3.35,3.8,4.15)+1.5*bump(t,4.25,4.75); q['roll']+=2.2*ramp(t,4.2,4.5,5.2,5.6)
        q['yaw']+=-3.0*ramp(t,3.05,3.35,3.8,4.15); q['brow']+=0.75*ramp(t,4.1,4.35,5.2,5.6)+0.3*ramp(t,2.1,2.4,2.9,3.2)
    return q
def s2(t):
    q=base('s2',t,1.3); A=q['arms']
    sh=ramp(t,12.42,12.62,13.2,13.45); q['yaw']+=5.2*np.sin(2*pi*1.45*(t-12.5))*sh; q['shrug']+=8.5*ramp(t,12.4,12.7,13.05,13.4); q['neck']+=rad(-1.4*ramp(t,11.5,11.9,12.4,12.8)+1.6*ramp(t,12.45,12.8,13.1,13.5)); q['pitch']+=2.4*bump(t,11.55,12.05)+1.6*ramp(t,12.4,12.7,13.1,13.4); q['brow']+=0.55*ramp(t,11.6,11.9,12.3,12.6)-0.25*sh
    if t>=13.43:
        up=rise(t,13.45,14.0); q['cutL']=1.0; bob=np.sin(2*pi*0.75*(t-14.0))*ss(t,14.0,14.4); lift=ss(t,14.5,15.5)
        A.append(('L_palm',dict(rot=rad(66-66*up+40*(1-ss(t,13.42,13.58))+1.3*bob+2.4*bump(t,14.4,14.8)-2.6*lift),wr=rad(-24+24*ss(t,13.5,14.05)+1.5*bob-1.6*bump(t,14.42,14.85)),dy=2.5*bob-5*lift)))
        q['phi']+=rad(0.6*ss(t,13.45,14.0)); q['shrug']+=3.5*ss(t,13.5,14.0); q['smile']=0.4*ss(t,13.6,14.1)
        lk=ramp(t,14.18,14.5,14.95,15.2); q['yaw']+=-7.0*lk; q['pitch']+=4.0*lk+2.4*bump(t,13.75,14.2)-1.5*ss(t,15.1,15.5); q['roll']+=-1.2*lk; q['brow']+=0.5*ss(t,14.3,14.7); q['neck']+=rad(1.2*lk)
    return q
def s3(t):
    q=base('s3',t,2.4); A=q['arms']; up=rise(t,29.36,29.86,0.10)
    b=1.0*bump(t,30.3,30.78)+1.25*bump(t,31.44,31.95)+0.8*bump(t,32.62,33.0)+0.9*bump(t,33.12,33.55); idle=np.sin(2*pi*0.62*t)
    A.append(('P_point',dict(rot=rad(15-15*up-4.4*b+0.8*idle),wr=rad(9-9*up+4.5*bump(t,30.2,30.5)-4.0*b+5.5*bump(t,31.34,31.62)+0.9*np.sin(2*pi*0.62*t-0.8)),dx=2.6*b,dy=-1.6*b)))
    q['phi']+=rad(0.45*up+0.4*b); q['sx']+=2.5*b; q['shrug']+=1.5*b
    lk=ramp(t,29.42,29.75,30.45,30.8)+0.85*ramp(t,32.55,32.85,33.2,33.5); q['yaw']+=-7.5*lk; q['pitch']+=1.2*lk+2.2*bump(t,31.4,31.95)+1.8*bump(t,33.3,33.8); q['roll']+=-1.0*lk; q['neck']+=rad(1.2*lk-0.8*ramp(t,31.0,31.4,32.2,32.6)); q['brow']+=0.55*ramp(t,31.35,31.6,32.1,32.5)
    return q
def s4(t):
    q=base('s4',t,3.7); A=q['arms']; q['cutR']=ss(t,44.42,44.54)
    up=rise(t,44.30,44.80,0.03); dip=ramp(t,45.66,45.86,45.86,46.1); sw=1.0 if t>=45.85 else 0.0; fold=ss(t,45.70,45.87); idle=np.sin(2*pi*0.8*(t-44.8))*ss(t,44.8,45.1)*(1-ss(t,45.5,45.8))
    a=dict(rot=rad(9-6*up+2.6*idle+5*dip),wr=rad(-8+8*up+2.2*np.sin(2*pi*0.8*(t-44.8)-0.9)*ss(t,44.8,45.1)*(1-ss(t,45.5,45.8))-7*dip),dy=470*(1-up)+92*dip,dx=-10*(1-up))
    if sw<1: A.append(('R_wave',dict(a,fold=fold)))
    if sw>0:
        b=1.0*bump(t,46.52,46.92)+0.75*bump(t,47.02,47.42)+0.6*bump(t,47.72,48.1); r=outb(t,45.88,46.18,1.5)-ss(t,45.88,46.18)
        A.append(('R_finger',dict(rot=rad(3.0+5*dip+1.0*np.sin(2*pi*0.55*t)-2.6*b),wr=rad(-7*dip+3.5*b+1.0*np.sin(2*pi*0.55*t-0.8)),dy=92*dip-14*b-26*r,dx=0,al=sw)))
        q['shrug']+=3.0*b; q['pitch']+=-1.2*b
    q['phi']+=rad(-0.5*up); q['shrug']+=2.5*up-3.5*dip; q['neck']+=rad(1.3*ramp(t,44.45,44.8,45.4,45.8)-1.0*ramp(t,45.9,46.2,47.2,47.6)); q['brow']+=0.6*ramp(t,44.4,44.65,45.3,45.7)+0.45*ramp(t,46.4,46.6,47.1,47.5); q['smile']=0.4
    lk=ramp(t,45.95,46.15,46.5,46.8); q['pitch']+=-4.0*lk+2.8*bump(t,47.55,48.05)+2.2*bump(t,44.45,44.9); q['yaw']+=-3.0*lk
    return q
def s5(t):
    q=base('s5',t,5.1); A=q['arms']; q['cutR']=ss(t,48.52,48.64)
    up=rise(t,48.38,48.88,0.03); p=1.0*bump(t,49.56,49.92)+0.8*bump(t,50.2,50.52)+0.7*bump(t,50.86,51.14); idle=np.sin(2*pi*0.6*t)
    A.append(('R_fist',dict(rot=rad(8-7*up+0.9*idle+5.0*p),wr=rad(-6+6*up-6.0*p+0.8*np.sin(2*pi*0.6*t-0.8)),dy=470*(1-up)-42*p+14*bump(t,49.34,49.62),dx=0)))
    q['shrug']+=2.5*up+4.0*p; q['phi']+=rad(-0.4*up); q['pitch']+=2.8*bump(t,48.6,49.1)+2.0*p
    if t>=50.495:
        u2=rise(t,50.52,51.06); q['cutL']=1.0; k=1.0*bump(t,51.2,51.62)
        A.insert(0,('L_thumb',dict(rot=rad(74-74*u2+58*(1-ss(t,50.485,50.68))-4.2*k+0.9*np.sin(2*pi*0.52*t+1.0)),wr=rad(-22+22*ss(t,50.6,51.15)-3.0*k+0.8*np.sin(2*pi*0.52*t+0.2)),dy=-8*k)))
        q['phi']+=rad(0.35*u2); q['shrug']+=3.0*u2+3.0*k; q['neck']+=rad(1.4*ss(t,50.7,51.3))
    q['smile']=0.35+0.65*ss(t,51.4,51.9); q['pitch']+=3.0*bump(t,51.2,51.75)+1.8*bump(t,52.1,52.7); q['roll']+=1.4*ss(t,51.3,51.9); q['brow']+=0.4*ramp(t,48.5,48.75,49.2,49.5)+0.45*ss(t,51.3,51.7)
    return q
F=dict(s1=s1,s2=s2,s3=s3,s4=s4,s5=s5)
def pose(shot,k): t=(SHOT[shot][0]+k)/30; return t,F[shot](t)
