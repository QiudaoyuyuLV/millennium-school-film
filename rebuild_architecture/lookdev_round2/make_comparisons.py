"""Review layouts only: resize actual Blender stills, no retouch/color changes."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
F=R/'assets/NotoSansSC.ttf'
font=ImageFont.truetype(str(F),26)
small=ImageFont.truetype(str(F),20)
old=R.parent/'previews'
new=R/'previews'
def image(path):
    return Image.open(path).convert('RGB').resize((720,540),Image.Resampling.LANCZOS)
def label(im,xy,text):
    ImageDraw.Draw(im).text(xy,text,font=font,fill=(235,232,225))
def note(im,xy,text):
    ImageDraw.Draw(im).text(xy,text,font=small,fill=(192,190,184))
def save(im,name):
    out=new/name
    assert not out.exists(),out
    im.save(out,quality=96,subsampling=0)
    print(out)
day=new/'b3_day_1440x1080_256spp.png'
red=new/'b3_red_1440x1080_256spp.png'
reveal=new/'b3_reveal_1440x1080_256spp.png'
for p in (day,red,reveal): assert p.exists(),p
c=Image.new('RGB',(1440,694),(24,25,25))
label(c,(18,16),'B3 日光｜同一相机 / 太阳 / 曝光')
label(c,(738,16),'B3 骤红｜软布遮光 / 透射与反弹')
c.paste(image(day),(0,60));c.paste(image(red),(720,60))
note(c,(18,614),'原始审看帧均为1440×1080 / Cycles 256spp；此图仅缩放拼接，不调色。')
note(c,(18,648),'静态美术对照，非600帧动画完成证明，未经终审。')
save(c,'b3_day_red_same_camera.jpg')
c=Image.new('RGB',(1440,1292),(24,25,25))
label(c,(18,12),'上一轮 A3 日光')
label(c,(738,12),'本轮 B3 日光')
c.paste(image(old/'a3_day_1440x1080_256spp.png'),(0,58));c.paste(image(day),(720,58))
label(c,(18,616),'上一轮 A6 红变')
label(c,(738,616),'本轮 B3 红变')
c.paste(image(old/'a6_red_960x720_128spp.png'),(0,664));c.paste(image(red),(720,664))
note(c,(18,1218),'旧新机位略有调整，不作为严格光度AB；新B3日/红才为同机位对照。')
note(c,(18,1252),'仅实际Blender图像缩放拼接；未补画、未调色。窗边揭示见独立原图。')
save(c,'a3_a6_vs_b3_review.jpg')
