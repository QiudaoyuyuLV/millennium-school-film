from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parent;F=R/'assets/NotoSansSC.ttf'
chars='值日安排本周第二组擦净黑板离开关窗数学解：'
cmap=TTFont(F).getBestCmap();assert not [c for c in chars if ord(c) not in cmap]
def font(n):return ImageFont.truetype(str(F),n)
def save(im,name):
 p=R/'assets'/name
 if p.exists():print('Preserved existing',p)
 else:im.save(p)
im=Image.new('RGB',(900,1200),(225,220,199));d=ImageDraw.Draw(im)
d.rectangle((28,28,872,1172),outline=(87,110,98),width=5)
for y,t,n in [(115,'值日安排',142),(360,'本周：第二组',100),(650,'擦净黑板',100),(850,'离开关窗',100)]:d.text((450,y),t,font=font(n),anchor='mt',fill=(40,69,61))
save(im,'duty_notice.png')
im=Image.new('RGB',(1200,1600),(228,224,200));d=ImageDraw.Draw(im)
d.text((600,80),'数学',font=font(100),anchor='mt',fill=(71,81,81));d.line((140,250,140,1540),fill=(172,95,84),width=3)
for y in range(280,1550,90):d.line((60,y,1140,y),fill=(136,155,159),width=2)
d.text((210,350),'x² + y² = 1',font=font(82),fill=(53,73,103));d.text((210,540),'解：',font=font(70),fill=(53,73,103));d.line((220,760,790,760),fill=(64,80,104),width=3)
save(im,'exercise_page.png')
print('Chinese cmap PASS')
