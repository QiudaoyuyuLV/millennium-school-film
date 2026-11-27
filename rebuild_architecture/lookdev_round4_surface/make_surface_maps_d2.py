"""Authored metre-coordinate maintenance / use maps. NOT photographic scans.
No broad random grunge. Large variation is separate coating ages and bounded repairs.
"""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,math,random
from pathlib import Path
R=Path(__file__).resolve().parent;random.seed(642)
W,H=5120,768;Y0,Y1=-6,19;Z0,Z1=0,3.4
y=np.linspace(Y0,Y1,W)[None,:];z=np.linspace(Z1,Z0,H)[:,None]
def save(a,name):
 p=R/'assets_d2'/name
 if p.exists():return
 Image.fromarray(np.clip(a,0,255).astype('uint8')).save(p)
def smoothfield(w,h,seed):
 a=np.random.default_rng(seed).normal(127,24,(h,w)).clip(0,255).astype('uint8');return (np.array(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC),dtype='float32')-127)/24
macro=smoothfield(35,8,642);fine=smoothfield(500,100,643)
def patch(yc,zc,wy,hz,rag=.035):
 # Hand-rolled edge, not a perfect CG rectangle; the disturbance is 1–3cm, not wall-sized blotches.
 edge=rag*(np.sin(z*31+yc*2)+.45*np.sin(z*83+yc))
 a=(1-np.tanh((abs(y-yc)-wy/2+edge)/.014))*.5
 b=(1-np.tanh((abs(z-zc)-hz/2+.012*np.sin(y*39))/.012))*.5
 return a*b
for side in ['left','right']:
 # Neutral limestone paint avoids baking yellow light into every diffuse material.
 base=np.zeros((H,W,3),dtype='float32')+np.array([214,214,201],dtype='float32')
 base+=macro[:,:,None]*1.6+fine[:,:,None]*.45
 # Very subtle age gradient below paint returns and above frequently cleaned reach.
 base-=np.exp(-((z-1.30)/.22)**2)[:,:,None]*np.array([1.0,2.0,3.4])
 rough=np.zeros((H,W),dtype='float32')+192+macro*3
 patches=[(-2.05,2.05,.35,1.14,(-19,-17,-20)),(-.28,1.98,.56,1.39,(13,12,7)),(3.72,2.16,.60,.95,(-4,-3,-5))] if side=='left' else [(-1.25,1.98,.25,.68,(-16,-13,-17)),(-1.25,2.60,.27,.28,(12,11,6)),(2.05,1.45,.24,.33,(-19,-17,-20))]
 for yc,zc,wy,hz,tint in patches:
  m=patch(yc,zc,wy,hz);base+=m[:,:,None]*np.array(tint);rough+=m*8
 # Thin historic leak only beside a concrete/plaster construction joint, not across all walls.
 if side=='left':
  m=np.exp(-((y+1.90)/.022)**2)*np.exp(-((z-2.13)/.70)**4)
  base-=m[:,:,None]*np.array([9,10,11])
 save(base,'wall_'+side+'_color.png');save(rough,'wall_'+side+'_rough.png')
 # The green enamel has an older lower coat and one rolling maintenance lap at reach height.
 g=np.zeros((H,W,3),dtype='float32')+np.array([99,123,106])
 g+=macro[:,:,None]*1.4+fine[:,:,None]*.40
 upper=(1+np.tanh((z-(.90+.008*np.sin(y*13)))/.005))*.5
 g+=upper[:,:,None]*np.array([-4,3,-1])
 # Wet-mop and shoe contact is low and limited to corridor perimeter, not mildew.
 foot=np.exp(-((z-.13)/.105)**2)*(0.4+.2*np.sin(y*1.3+.7)**2)
 g+=foot[:,:,None]*np.array([7,5,2])
 for yc,zc,wy,hz in ([(-1.94,.73,.15,.27),(1.02,.70,.92,.30),(5.15,.34,.28,.17)] if side=='left' else [(-1.25,.69,.23,.28),(2.05,.43,.22,.20)]):
  m=patch(yc,zc,wy,hz,.01);g+=m[:,:,None]*np.array([18,17,8])
 # Three small impact scars on painted plaster, maximum centimetre-scale, not a distressed wall.
 for yc,zc in ([(-1.86,.28),(-1.91,.63),(-.51,.19)] if side=='left' else [(-1.37,.33),(-1.36,.76),(-1.34,.92)]):
  m=patch(yc,zc,.038,.12,.004);g=g*(1-m[:,:,None])+np.array([153,151,133])*m[:,:,None]
 
 if side=='left':
  stripe=np.exp(-((z-(.53+.004*np.sin(y*12)))/.0035)**2)*np.exp(-((y-1.1)/.62)**6)
  g=g*(1-stripe[:,:,None]*.6)+np.array([145,142,123])*stripe[:,:,None]*.6
 save(g,'enamel_'+side+'_color.png')
# Floor mask: localized drag marks, turn at door, perimeter residue; centre is NOT globally dirty.
FW,FH=768,5120
im=Image.new('L',(FW,FH),0);d=ImageDraw.Draw(im)
def xy(x,y):return ((x+1.7)/3.4*(FW-1),(19-y)/25*(FH-1))
for x,y0,length in [(-.85,-1.9,.48),(-.59,-1.6,.30),(.2,-3.0,.24),(-1.16,4.3,.42)]:
 x0,yy=xy(x,y0);x1,yy1=xy(x+.035,y0+length);d.line([(x0,yy),(x1,yy1)],fill=82,width=2)
for x,y0 in [(-.88,-1.10),(-.70,-1.00),(-1.03,4.92)]:
 px,py=xy(x,y0);d.arc((px-20,py-17,px+20,py+17),22,156,fill=95,width=2)
im=im.filter(ImageFilter.GaussianBlur(.65));p=R/'assets_d2/floor_contact_mask.png';assert not p.exists();im.save(p)
# Edge putty and steel bottom-rail dirt map: physical Z-based settlement plus maintained paint variation.
steel=np.zeros((H,W,3),dtype='float32')+np.array([134,145,132]);steel+=macro[:,:,None]*2.5
bottom=np.exp(-((z-1.06)/.038)**2)*(0.6+.4*np.sin(y*15)**2)
steel-=bottom[:,:,None]*np.array([23,25,26])
for yc in [-2.9,-1.92,-.58,.4,1.38,3.7]:
 m=np.exp(-((y-yc)/.022)**2)*np.exp(-((z-1.45)/.15)**2);steel-=m[:,:,None]*np.array([19,25,26])
save(steel,'steel_contact_color.png')
print('SURFACE_MAPS_READY',R/'assets_d2')
