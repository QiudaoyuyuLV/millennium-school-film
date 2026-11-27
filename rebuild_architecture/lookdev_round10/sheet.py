import sys,glob
from PIL import Image, ImageDraw
pat,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3])
fs=sorted(glob.glob(pat)); w,h=480,360
rows=(len(fs)+cols-1)//cols
c=Image.new('RGB',(w*cols,h*rows))
d=ImageDraw.Draw(c)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB').resize((w,h))
    x,y=(i%cols)*w,(i//cols)*h; c.paste(im,(x,y)); d.text((x+6,y+6),f.split('/')[-1][:24],fill=(255,255,0))
c.save(out,quality=90)
