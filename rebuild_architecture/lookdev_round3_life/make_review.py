from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;P=R/'previews';B=R.parent/'lookdev_round2/previews'
def font(n):
 f=ImageFont.truetype(str(R/'assets/NotoSansSC.ttf'),n)
 try:f.set_variation_by_axes([600])
 except Exception:pass
 return f
F=font(26);S=font(20)
def pic(p):return Image.open(p).convert('RGB').resize((720,540),Image.Resampling.LANCZOS)
c=Image.new('RGB',(1440,1292),(23,25,25));d=ImageDraw.Draw(c)
for xy,text in [((18,12),'B3 日光｜上轮'),((738,12),'C4 日光｜生活细节'),((18,616),'B3 骤红｜上轮'),((738,616),'C4 骤红｜同批生活物件仍在')]:d.text(xy,text,font=F,fill=(234,232,225))
for p,xy in [(B/'b3_day_1440x1080_256spp.png',(0,58)),(P/'c4_day_1440x1080_256spp.png',(720,58)),(B/'b3_red_1440x1080_256spp.png',(0,664)),(P/'c4_red_1440x1080_256spp.png',(720,664))]:c.paste(pic(p),xy)
d.text((18,1218),'为纳入门口与窗台生活细节，新旧机位已调整；仅C4日／红为严格同机位。',font=S,fill=(193,191,185))
d.text((18,1252),'只拼接实际Blender帧，不补画、不调色。原图另存，静帧不是全片或终审证明。',font=S,fill=(193,191,185))
p=P/'b3_vs_c4_life_review.jpg';assert not p.exists();c.save(p,quality=96,subsampling=0);print(p)
