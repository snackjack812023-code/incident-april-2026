import json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
SRC="/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/5f44e1e3-lv_0_20261214200120.mp4"
W,H=1080,1920; T=16.9
raw=subprocess.run(["ffmpeg","-v","error","-ss",str(T),"-i",SRC,"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
img=Image.frombuffer("RGB",(720,1280),raw)
tr=json.load(open("track.json")); px,py=tr[int(T*30)][:2]
z=1.55; bw=720/z; bh=bw*16/9
cx,cy=(px+0.04)*720,(py-0.05)*1280
x0=min(max(cx-bw/2,0),720-bw); y0=min(max(cy-bh/2,0),1280-bh)
bg=img.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+bw,y0+bh))
bg=ImageEnhance.Color(bg).enhance(1.12); bg=ImageEnhance.Contrast(bg).enhance(1.08); bg=ImageEnhance.Brightness(bg).enhance(1.04)
bg=bg.filter(ImageFilter.UnsharpMask(3,60,2))
# diver position in output
dx=(cx-x0)/bw*W; dy=(py*1280-y0)/bh*H
# darken top for headline legibility
a=np.asarray(bg,np.float32); yy=np.arange(H)[:,None,None]
a*=1-0.55*np.clip((820-yy)/620,0,1)**1.3
a*=1-0.45*np.clip((yy-1450)/470,0,1)**1.3
bg=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert("RGBA")
FXB="fonts/Kanit-ExtraBold.ttf"; FB="fonts/Kanit-Bold.ttf"
def text(im,xy,s,font,size,fill,stroke=10,rot=0,anchor="mm"):
    f=ImageFont.truetype(font,size)
    layer=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.text(xy,s,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0),anchor=anchor,language="th")
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((xy[0]+6,xy[1]+10),s,font=f,fill=(0,0,0,170),stroke_width=stroke,stroke_fill=(0,0,0,170),anchor=anchor,language="th")
    sh=sh.filter(ImageFilter.GaussianBlur(8))
    if rot: layer=layer.rotate(rot,Image.BICUBIC,center=xy); sh=sh.rotate(rot,Image.BICUBIC,center=xy)
    return Image.alpha_composite(Image.alpha_composite(im,sh),layer)
im=bg
im=text(im,(W/2,410),"ครั้งแรก",FXB,200,(255,255,255),12,rot=2)
im=text(im,(W/2,625),"ของโลกใบนี้!",FXB,138,(255,214,64),11,rot=2)
# meme red circle fitted to the actual dark wetsuit pixels (body + fins)
g=np.asarray(bg.convert("L"),np.float32); m=g<60; m[:int(dy-260)]=False; m[int(dy+200):]=False
ys,xs=np.nonzero(m); x1,x2=np.percentile(xs,1),np.percentile(xs,99.5); y1,y2=np.percentile(ys,2),np.percentile(ys,98)
ex,ey,rx,ry=600,1118,395,125  # fitted by eye to body+fins in the preview
print("body",x1,x2,y1,y2)
ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
d.ellipse([ex-rx,ey-ry,ex+rx,ey+ry],outline=(235,35,35,255),width=13)
ov=ov.rotate(-3,Image.BICUBIC,center=(ex,ey))
im=Image.alpha_composite(im,ov)
# bottom label
lab="ดำน้ำ... ในน้ำตื้น 😅".replace(" 😅","")
f=ImageFont.truetype(FB,76); bb=ImageDraw.Draw(im).textbbox((0,0),lab,font=f,language="th")
lw,lh=bb[2]-bb[0]+90,bb[3]-bb[1]+60; ly=1530
pill=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(pill).rounded_rectangle([W/2-lw/2,ly-lh/2,W/2+lw/2,ly+lh/2],radius=lh/2,fill=(255,255,255,240))
im=Image.alpha_composite(im,pill)
d=ImageDraw.Draw(im); d.text((W/2,ly),lab,font=f,fill=(20,20,20),anchor="mm",language="th")
im.convert("RGB").save("/home/user/incident-april-2026/HuaHin_Funny_Diving_Cover.jpg",quality=95)
# preview with TikTok 3:4 grid crop guides
p=im.convert("RGB").copy(); d=ImageDraw.Draw(p); top=(H-1440)//2
d.rectangle([0,top,W-1,top+1440],outline=(0,255,0),width=4)
p.resize((540,960)).save("cover_preview.jpg")
print(dx,dy)
