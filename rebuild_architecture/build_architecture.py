"""ARI-8 substantial architectural reconstruction. BUILD ONLY unless --sample day|red.
Single critical POV composition only. No animation rendering and no Mark1 operations.
"""
import bpy,math,random,sys,argparse,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;random.seed(636)
p=argparse.ArgumentParser();p.add_argument('--sample',choices=['day','red']);p.add_argument('--version',default='a1');p.add_argument('--hero-quality',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=1024;s.cycles.adaptive_min_samples=256;s.cycles.adaptive_threshold=.003
s.cycles.use_adaptive_sampling=True;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='ACCURATE'
s.cycles.max_bounces=12;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=6;s.cycles.transmission_bounces=12;s.cycles.transparent_max_bounces=20
s.render.resolution_x=1440;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=600
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.35
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.35
s.world=bpy.data.worlds.new('Cool summer sky');s.world.use_nodes=True
n=s.world.node_tree.nodes;l=s.world.node_tree.links;sky=n.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=.65;sky.sun_rotation=2.7;sky.sun_disc=False;l.new(sky.outputs[0],n.get('Background').inputs['Color']);n.get('Background').inputs['Strength'].default_value=.38

def basic(name,col,rough=.6,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m

def proc(name,col,rough=.65,scale=8,bumpdist=.0015,metal=0):
 m=basic(name,col,rough,metal);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');geo=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],t.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.12;r.color_ramp.elements[0].color=(*(v*.83 for v in col),1);r.color_ramp.elements[1].position=.86;r.color_ramp.elements[1].color=(*col,1);l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=bumpdist;bu.inputs['Strength'].default_value=.22;l.new(t.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);return m

def pbr(asset,name,meters,tint=(1,1,1),strength=.2,roughmul=1):
 m=basic(name,(.5,.5,.5));n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=1/meters;l.new(tc.outputs['Object'],v.inputs[0])
 for suffix,inp in [('Color','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
  path=R/f'assets/{asset}/{asset}_2K-JPG_{suffix}.jpg';im=bpy.data.images.load(str(path),check_existing=True);t=n.new('ShaderNodeTexImage');t.image=im;t.projection='BOX';t.projection_blend=.15;l.new(v.outputs[0],t.inputs['Vector'])
  if suffix=='Color':
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);l.new(t.outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],b.inputs[inp])
  elif suffix=='NormalGL':
   im.colorspace_settings.name='Non-Color';normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=strength;l.new(t.outputs[0],normal.inputs['Color']);l.new(normal.outputs[0],b.inputs[inp])
  else:
   im.colorspace_settings.name='Non-Color';mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=roughmul;l.new(t.outputs[0],mult.inputs[0]);l.new(mult.outputs[0],b.inputs[inp])
 return m
plaster=pbr('Plaster004','Mineral lime plaster / CC0 / subtle',1.4,(.86,.82,.69),.12)
# Lime paint is an albedo coating over plaster, not bare grey cement.
n=plaster.node_tree.nodes;l=plaster.node_tree.links;b=n.get('Principled BSDF');old=b.inputs['Base Color'].links[0].from_socket;wash=n.new('ShaderNodeMixRGB');wash.name='Warm aged limewash';wash.inputs[0].default_value=.76;wash.inputs[2].default_value=(.68,.635,.51,1);l.new(old,wash.inputs[1]);l.new(wash.outputs[0],b.inputs['Base Color'])
# Painted lime wall uses a physically distinct coating, not the same noise in another color.
green=proc('Semi-matte school enamel paint',(.12,.225,.165),.42,22,.00035)
stone=pbr('Terrazzo001','Historic fine-chip terrazzo / CC0 / .65m repeat',.65,(.77,.78,.70),.13,.65)
wood=pbr('Wood051','Stained timber / CC0',.8,(.30,.22,.14),.23,.8)
steel=proc('Oxidised grey-green steel enamel',(.24,.30,.25),.32,45,.0003,.40)
putty=proc('Old linseed glazing putty',(.39,.40,.30),.75,75,.0006)
concrete=proc('Smooth cast concrete edge',(.45,.43,.36),.76,16,.001)
cap=proc('Pale polished cement sill cap',(.56,.54,.46),.37,35,.0008)
rubber=basic('Compressed seals',(.027,.033,.025),.87)
brass=proc('Dull brass divisions',(.31,.23,.10),.28,45,.0001,.72)
metal=basic('Latch and bolt worn zinc',(.40,.42,.37),.27,.77)
pvc=proc('Faded ivory PVC',(.55,.55,.43),.5,35,.0002)
black=basic('Blackboard',(.025,.065,.048),.85)
cream=basic('Unlit fluorescent glass',(.78,.79,.69),.3)
soil=proc('Dry soil',(.12,.10,.065),.96,35,.003)
pave=proc('Courtyard exposed concrete',(.36,.34,.28),.87,30,.0018)
redhem=proc('Folded scarlet cotton hem',(.36,.012,.016),.84,180,.0003)
rope=proc('Weathered cotton cord',(.43,.39,.25),.9,190,.0003)
# Visible thin panes keep reflections. Shadow approximation prevents lost direct sun from disabled caustics.
glass=basic('4mm old clear glass',(.99,.995,.99),.004);n=glass.node_tree.nodes;l=glass.node_tree.links;b=n.get('Principled BSDF');b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.46
lp=n.new('ShaderNodeLightPath');tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.975,.985,.974,1);mix=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Shadow Ray'],mix.inputs[0]);l.new(b.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
# Near-imperceptible dust changes roughness, not a milky layer obscuring poor modeling.
tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=95;l.new(tc.outputs['Object'],noise.inputs['Vector']);mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY_ADD';mul.inputs[1].default_value=.006;mul.inputs[2].default_value=.002;l.new(noise.outputs['Fac'],mul.inputs[0]);l.new(mul.outputs[0],b.inputs['Roughness'])

def cube(name,loc,dims,ma,bevel=.003):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 if bevel:
  mod=o.modifiers.new('Machined / cast edge radius','BEVEL');mod.width=bevel;mod.segments=3;mod.affect='EDGES';o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
 return o

def rod(name,pts,r,ma):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);s.collection.objects.link(o);o.data.materials.append(ma);return o

def cyl(name,loc,r,d,ma,axis='Z',verts=20):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(ma)
 if axis=='X':o.rotation_euler[1]=math.pi/2
 if axis=='Y':o.rotation_euler[0]=math.pi/2
 q=o.modifiers.new('Small edge roll','BEVEL');q.width=.001;q.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o

def frame_yz(name,x,y,z,w,h,ma,bar=.04,depth=.055):
 out=[]
 for sy in [-1,1]:out.append(cube(name+' jamb',(x,y+sy*(w-bar)/2,z),(depth,bar,h),ma,.002))
 for sz in [-1,1]:out.append(cube(name+' rail',(x,y,z+sz*(h-bar)/2),(depth,w-2*bar,bar),ma,.002))
 return out

def frame_xz(name,x,y,z,w,h,ma,bar=.035,depth=.055):
 out=[]
 for sx in [-1,1]:out.append(cube(name+' jamb',(x+sx*(w-bar)/2,y,z),(bar,depth,h),ma,.002))
 for sz in [-1,1]:out.append(cube(name+' rail',(x,y,z+sz*(h-bar)/2),(w-2*bar,depth,bar),ma,.002))
 return out

def hinge(x,y,z):
 out=[]
 for dz in [-.045,0,.045]:out.append(cyl('Window hinge barrel',(x,y,z+dz),.011,.042,metal))
 out.append(cyl('Hinge pin head',(x,y,z+.072),.014,.009,metal))
 for side in [-1,1]:
  out.append(cube('Hinge leaf',(x+.007,y+side*.026,z),(.009,.044,.11),steel,.0015))
  for dz in [-.03,.03]:out.append(cyl('Slotted hinge screw',(x+.014,y+side*.027,z+dz),.004,.005,metal,'X',12))
 return out

def sash(cx,cy,z,w,h,angle=0,detail=False):
 parts=frame_yz('40mm folded steel sash',cx,cy,z,w,h,steel,.028,.038)
 parts+=frame_yz('Back-fold of L profile',cx+.019,cy,z,w-.014,h-.014,steel,.011,.016)
 parts+=frame_yz('Recessed putty bead',cx-.007,cy,z,w-.051,h-.051,putty,.009,.009)
 parts.append(cube('Actual 4mm glass pane',(cx+.005,cy,z),(.004,w-.072,h-.072),glass,.0005))
 # Hinge knuckles, spindle boss and return handle are physical, not painted rectangles.
 if detail:
  for zz in [z-h*.29,z+h*.29]:parts+=hinge(cx-.026,cy-w/2+.018,zz)
  parts.append(cyl('Latch spindle',(cx-.043,cy+w*.34,z-.14),.014,.035,metal,'X'))
  parts.append(rod('Turned casement handle',[(cx-.06,cy+w*.34,z-.14),(cx-.085,cy+w*.34,z-.16),(cx-.085,cy+w*.34,z-.26)],.008,metal))
  parts.append(cube('Latch strike',(cx-.035,cy+w/2-.06,z-.2),(.018,.035,.055),steel,.003))
 if angle:
  hingept=Vector((cx,cy-w/2,0));rot=math.radians(angle)
  bpy.ops.object.empty_add(location=hingept);pivot=bpy.context.object;pivot.name='Casement hinge axis'
  for o in parts:o.parent=pivot;o.matrix_parent_inverse=pivot.matrix_world.inverted()
  pivot.rotation_euler[2]=rot
 return parts

# A 2.9m clear hall, measured modular construction; architectural voids are genuinely open.
hall_left=-1.45;hall_right=1.7;start=-8.2;end=17.5
cube('Structural slab',(0,4.65,-.16),(3.7,25.7,.30),concrete,.006)
cube('Terrazzo wearing course',(0,4.65,-.008),(3.4,25.7,.025),stone,.001)
for x in [-1.45,-.3,.85,1.48]:cube('2mm brass terrazzo division',(x,4.65,.007),(.002,25.7,.003),brass,.0002)
for y in [start+i*1.15 for i in range(23)]:cube('Transverse brass division',(0,y,.007),(3.1,.002,.003),brass,.0002)
cube('Ceiling plaster',(0,4.65,3.38),(3.65,25.7,.18),plaster,.008)
# Door openings on classroom wall, with real reveals and interior depth.
doorcenters=[-1.25,5.15,11.55]
intervals=[(-8.2,-1.8),(-.70,4.6),(5.7,11),(12.1,17.5)]
for lo,hi in intervals:
 mid=(lo+hi)/2;length=hi-lo
 cube('240mm masonry left wall',(-1.63,mid,1.66),(.26,length,3.32),plaster,.005)
 cube('Separate enamel paint coating',(-1.492,mid,.59),(.014,length,1.18),green,.001)
 cube('Stone skirting base',(-1.474,mid,.075),(.033,length,.15),cap,.003)
 cube('Skirt cap paint lip',(-1.476,mid,1.18),(.022,length,.018),green,.002)
for idx,cy in enumerate(doorcenters):
 cube('Door opening lintel',(-1.63,cy,2.98),(.26,1.10,.68),plaster,.006)
 # Thick reveal returns and stepped timber jambs.
 for yy in [cy-.54,cy+.54]:
  cube('Timber jamb core',(-1.59,yy,1.20),(.18,.065,2.40),wood,.005)
  cube('Door stop rebate',(-1.49,yy,1.20),(.045,.023,2.35),wood,.002)
  cube('Architrave outer trim',(-1.455,yy,1.25),(.035,.10,2.49),wood,.004)
 cube('Door architrave head',(-1.455,cy,2.48),(.035,1.18,.10),wood,.004)
 cube('Stone threshold',(-1.63,cy,.024),(.34,1.10,.045),cap,.007)
 # Upper transom with an actual view through, wall above carries beam.
 frame_yz('Door transom',-1.60,cy,2.72,1.02,.40,wood,.045,.10)
 cube('Door transom glass',(-1.60,cy,2.72),(.006,.91,.28),glass,.001)
 parts=[]
 # Openable framed wooden leaf built from rails, stiles and raised panels.
 for dy in [-.465,.465]:parts.append(cube('Door solid timber stile',(-1.60,cy+dy,1.2),(.048,.075,2.33),wood,.004))
 for z,h in [(.09,.11),(.86,.15),(1.45,.13),(2.30,.13)]:parts.append(cube('Door timber rail',(-1.60,cy,z),(.048,.87,h),wood,.004))
 for z,h in [(.47,.62),(1.15,.43)]:
  parts.append(cube('Recessed wooden panel',(-1.60,cy,z),(.026,.82,h),wood,.008))
  parts+=frame_yz('Raised field moulding',-1.565,cy,z,.84,h+.015,wood,.018,.015)
 parts+=frame_yz('Door upper glazed field',-1.60,cy,1.88,.83,.70,wood,.025,.045)
 parts.append(cube('Door clear glass',(-1.60,cy,1.88),(.006,.77,.64),glass,.001))
 for dy in [-.135,.135]:parts.append(cube('Door glazing bars',(-1.57,cy+dy,1.88),(.025,.025,.65),wood,.002))
 parts.append(cube('Door escutcheon',(-1.56,cy+.36,1.03),(.013,.055,.18),metal,.006))
 parts.append(rod('Pressed metal lever',[(-1.54,cy+.36,1.07),(-1.50,cy+.36,1.07),(-1.50,cy+.25,1.07)],.008,metal))
 if idx==0:
  hp=Vector((-1.60,cy-.50,0));bpy.ops.object.empty_add(location=hp);pivot=bpy.context.object;pivot.name='Real classroom door pivot'
  for o in parts:o.parent=pivot;o.matrix_parent_inverse=pivot.matrix_world.inverted()
  pivot.rotation_euler[2]=math.radians(36)
 # Visible classroom, not a black rectangle on an unbroken wall.
 cube('Classroom floor',(-4.3,cy+.9,-.03),(5.1,5.9,.08),stone,.001)
 cube('Classroom far wall',(-6.95,cy+.9,1.6),(.20,5.9,3.2),plaster,.006)
 cube('Classroom ceiling',(-4.3,cy+.9,3.30),(5.3,6,.12),plaster,.005)
 for x in [-2.8,-4.0,-5.2]:
  for y in [cy+.2,cy+1.3,cy+2.4]:
   cube('Student desk timber top',(x,y,.76),(.72,.49,.032),wood,.008)
   for dx in [-.27,.27]:
    for dy in [-.17,.17]:cube('Desk tubular leg',(x+dx,y+dy,.37),(.025,.025,.74),steel,.004)
   cube('Student chair seat',(x,y-.42,.44),(.36,.34,.023),wood,.006)
   cube('Student chair back',(x,y-.57,.68),(.36,.022,.21),wood,.006)
   for dx in [-.13,.13]:cube('Chair support',(x+dx,y-.55,.39),(.022,.023,.72),steel,.003)
 cube('Classroom blackboard',(-5.2,cy+3.77,1.8),(2.6,.06,.95),black,.01)
# Window wall: cast beam, masonry piers, returns and projecting sills.
centers=[-6.2,-2.9,.4,3.7,7,10.3,13.6,16.9]
for cy in centers:
 cube('Parapet masonry',(1.82,cy,.46),(.28,3.02,.92),plaster,.005)
 cube('Painted window apron',(1.67,cy,.46),(.014,3.02,.92),green,.001)
 cube('Window wall skirting',(1.647,cy,.075),(.025,3.02,.15),cap,.003)
 # Sloped sill, overhang, projecting nose; underside groove represented by a real gap.
 sill=cube('Sloped solid cement sill',(1.79,cy,.965),(.49,3.09,.09),cap,.006);sill.rotation_euler[1]=math.radians(-2)
 cube('Exterior sill drip nose',(2.05,cy,.933),(.052,3.09,.055),cap,.004)
 cube('Inner sill fine lip',(1.555,cy,.975),(.035,3.09,.045),cap,.003)
 cube('Sill underside outer drip edge',(2.034,cy,.900),(.014,3.08,.018),concrete,.001)
 cube('Window head masonry',(1.82,cy,3.17),(.28,3.03,.31),plaster,.005)
 frame_yz('Outer fixed steel channel',1.82,cy,2.015,2.98,2.05,steel,.048,.075)
 for dy in [-.49,.49]:cube('Window structural mullion',(1.82,cy+dy,2.015),(.068,.035,2.0),steel,.002)
 cube('Window fixed transom',(1.82,cy,2.325),(.07,2.91,.045),steel,.002)
 for k,dy in enumerate([-.98,0,.98]):
  detailed=cy in [-2.9,.4,3.7]
  sash(1.795,cy+dy,1.66,.945,1.255,(-13 if cy==.4 and k==2 else 0),detailed)
  sash(1.82,cy+dy,2.67,.945,.64,0,False)
 # Structural column has separate paint, corner returns, and a capital step.
 py=cy+1.65
 cube('Cast window pier',(1.79,py,1.66),(.38,.28,3.32),plaster,.007)
 cube('Pier paint return',(1.587,py,.59),(.018,.29,1.18),green,.002)
 cube('Pier enamel side',(1.79,py-.149,.59),(.39,.015,1.18),green,.001)
 cube('Pier cap shoulder',(1.76,py,3.08),(.45,.34,.12),plaster,.006)
# Ceiling cross beams, older fittings and routing that respect construction.
for cy in [-6.2,.4,7,13.6]:
 cube('Ceiling structural downstand',(0,cy,3.15),(3.42,.20,.28),plaster,.006)
 cube('Pressed fluorescent trough',(-.12,cy+1.3,3.20),(.29,1.25,.075),cream,.01)
 for dx in [-.07,.07]:
  cyl('Unlit T8 tube',(-.12+dx,cy+1.3,3.143),.013,1.10,cream,'Y')
  for dy in [-.56,.56]:cube('Tube bi-pin socket',(-.12+dx,cy+1.3+dy,3.145),(.041,.046,.055),cream,.005)
 for dx in [-.12,.12]:
  for dy in [-.53,.53]:cyl('Fixture mounting screws',(-.12+dx,cy+1.3+dy,3.155),.004,.004,metal)
rod('Surface conduit along ceiling',[(-1.39,start,3.29),(-1.39,end,3.29)],.009,pvc)
for cy in [-4,3,10,16]:cube('Conduit saddle',(-1.39,cy,3.283),(.04,.022,.025),pvc,.003)
# Hall end turns into another passage, not a blunt wall at the vanishing point.
cube('Far return wall',(-.65,17.8,1.65),(2.3,.20,3.3),plaster,.006)
cube('End green skirt',(-.65,17.68,.58),(2.3,.018,1.16),green,.002)

# REAL external teaching block: three-dimensional open balconies, classroom walls set back.
# Return block front at y18.3; rooms behind y20.1. Storey 3.30m, balcony depth1.8m.
for z in [-.13,3.17,6.47,9.77,13.07]:
 cube('Exposed balcony floor slab',(12.1,19.2,z),(23.4,2.2,.23),concrete,.01)
 cube('Balcony beam fascia',(12.1,18.18,z-.05),(23.45,.20,.34),plaster,.008)
 cube('Slab drip trim',(12.1,18.04,z-.15),(23.45,.025,.025),concrete,.003)
for x in [.6,4.0,7.4,10.8,14.2,17.6,21.0,23.8]:
 cube('RC balcony column',(x,18.40,6.55),(.30,.32,13.25),plaster,.012)
 cube('Column footing',(x,18.40,.12),(.43,.46,.25),concrete,.01)
for floor,z in enumerate([0,3.30,6.60,9.90]):
 # Back classroom wall segmented around window openings, with reveal depths.
 for i,x in enumerate([2.3,5.7,9.1,12.5,15.9,19.3,22.3]):
  cube('Classroom wall base',(x,20.16,z+.53),(3.28,.24,1.06),plaster,.005)
  cube('Classroom window head',(x,20.16,z+2.91),(3.28,.24,.59),plaster,.005)
  for dx in [-1.40,1.40]:cube('Window masonry return',(x+dx,20.16,z+1.84),(.48,.24,1.56),plaster,.004)
  frame_xz('Recessed classroom window',x,20.20,z+1.84,2.30,1.52,steel,.045,.06)
  for dx in [-.76,0,.76]:
   cube('Far classroom pane',(x+dx,20.22,z+1.84),(.70,.006,1.39),glass,.001)
   cube('Far window mullion',(x+dx-.37,20.15,z+1.84),(.025,.055,1.47),steel,.001)
  # Floor and back wall give occluded depth through glass instead of black decals.
  cube('Far room deep floor',(x,22.0,z-.015),(3.25,3.8,.10),stone,.001)
  cube('Far room shadow back wall',(x,24.02,z+1.55),(3.25,.12,3.1),green,.004)
  if (i+floor)%2==0:
   cube('Far student desk',(x,21.0,z+.76),(.8,.5,.04),wood,.004)
  # Balcony parapet with actual recessed infill panel and concrete coping.
  if floor>0:
   cube('Balcony parapet infill',(x,18.30,z+.46),(3.05,.14,.80),green,.006)
   cube('Inset stucco parapet panel',(x,18.214,z+.46),(2.84,.025,.58),plaster,.004)
   cube('Cast coping',(x,18.28,z+.91),(3.20,.25,.075),cap,.006)
   rod('Round steel safety top rail',[(x-1.55,18.27,z+1.11),(x+1.55,18.27,z+1.11)],.015,steel)
   for dx in [-1.52,0,1.52]:rod('Rail supports',[(x+dx,18.27,z+.93),(x+dx,18.27,z+1.12)],.012,steel)
# Roof parapet/coping and rainwater route.
cube('Roof parapet',(12.1,20.2,13.48),(23.5,.20,.64),plaster,.009)
cube('Roof coping',(12.1,20.2,13.82),(23.7,.35,.07),cap,.008)
for x in [4.13,17.73]:
 pts=[(x,18.7,13.18),(x,18.7,12.85),(x,18.58,12.67),(x,18.58,.42),(x,18.35,.20),(x,18.0,.20)]
 rod('Rainwater pipe with offset bends',pts,.045,pvc)
 for z in [1,3.8,7,10.2,12.5]:
  cyl('Pipe socket',(x,18.58,z),.050,.12,pvc)
  cube('Pipe clamp bracket',(x,18.64,z),(.14,.11,.035),steel,.003)
# Side wing on right produces depth, not one flat billboard facade.
for z in [-.12,3.18,6.48,9.78]:
 cube('Side wing open passage slab',(19.5,7.5,z),(2.6,21.5,.23),concrete,.008)
for y in [-2,1.5,5,8.5,12,15.5]:
 cube('Side passage columns',(18.18,y,4.95),(.28,.30,10.0),plaster,.009)
 for z in [3.3,6.6]:
  cube('Side balcony balustrade',(18.25,y+1.65,z+.46),(.16,3.0,.83),green,.006)
  cube('Side coping',(18.23,y+1.65,z+.91),(.26,3.15,.07),cap,.005)
 # Classroom wall on side is set back 2m.
 for zz in [0,3.3,6.6]:
  cube('Side classroom window apron',(20.75,y+1.65,zz+.50),(.20,3.45,1.0),plaster,.005)
  cube('Side classroom lintel',(20.75,y+1.65,zz+2.9),(.20,3.45,.60),plaster,.005)
  for dy in [-1.37,1.37]:cube('Side masonry opening return',(20.75,y+1.65+dy,zz+1.80),(.20,.71,1.60),plaster,.004)
  cube('Side room back wall',(24.0,y+1.65,zz+1.5),(.16,3.4,3.0),green,.004)
  cube('Side classroom room floor',(22.2,y+1.65,zz-.04),(3.5,3.4,.10),stone,.002)
 for z in [1.8,5.1,8.4]:
  frame_yz('Side wing real frame',20.61,y+1.65,z,2.1,1.5,steel,.05,.08)
  cube('Side deep glass',(20.60,y+1.65,z),(.006,1.97,1.36),glass,.001)
# Courtyard: low steps, drains and a concrete table establish human scale.
cube('Courtyard paving',(10,7.0,-.19),(17,23,.23),pave,.002)
for x in [2+i*1.5 for i in range(12)]:cube('Fine courtyard expansion joint',(x,7,-.070),(.005,23,.005),soil,.0005)
for y in [-4+i*1.5 for i in range(17)]:cube('Fine courtyard expansion joint',(10,y,-.070),(17,.005,.005),soil,.0005)
for y,z,w in [(17.7,-.04,.45),(17.25,-.08,.45)]:cube('Teaching block low steps',(12,y,z),(23,w,.12),cap,.008)
for x in [5,14]:
 cube('Storm drain rebate',(x,16.7,-.055),(.51,.36,.025),concrete,.003)
 for j in range(9):cube('Drain grate',(x-.22+j*.055,16.7,-.035),(.018,.31,.014),metal,.001)
# Old cast-cement ping-pong table, not a prop clutter pile.
cube('Concrete ping pong table',(10,9.5,.76),(2.74,1.525,.075),concrete,.015)
for dx in [-.84,.84]:cube('Table concrete pedestal',(10+dx,9.5,.33),(.22,.80,.70),concrete,.008)
cube('Concrete table net',(10,9.5,.89),(.025,1.525,.20),concrete,.005)
for y in [8.76,10.24]:cube('Faded table painted boundary',(10,y,.800),(2.65,.018,.001),cream,.0002)
# Small ordinary fixed bench, away from focal sightline.
cube('Concrete bench seat',(15,12,.43),(1.65,.45,.08),cap,.015)
for dx in [-.55,.55]:cube('Bench legs',(15+dx,12,.19),(.15,.32,.40),concrete,.006)

# Cloth—not red planks. UV follows physical metre proportions; seams, ropes and grommets are real.
transition=[]
def appear(o):
 for f,val in [(1,True),(168,True),(169,False),(600,False)]:o.hide_render=val;o.keyframe_insert('hide_render',frame=f)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
 transition.append(o)
def clothmat(key):
 m=basic('Printed woven cotton '+key,(.5,.015,.02),.85);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(R/f'assets/{key}.png'));l.new(tex.outputs['Color'],b.inputs['Base Color']);b.inputs['Sheen Weight'].default_value=.22
 tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=650;l.new(tc.outputs['Generated'],noise.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.00035;bu.inputs['Strength'].default_value=.15;l.new(noise.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
 trans=n.new('ShaderNodeBsdfTranslucent');l.new(tex.outputs['Color'],trans.inputs['Color']);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.12;l.new(b.outputs[0],mx.inputs[1]);l.new(trans.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs[0]);return m
mats={k:clothmat(k) for k in ['hero','study','surpass','hero_side']}
def banner(name,origin,w,h,key,rot=0,sag=.18):
 nx,nz=100,16;verts=[];uvs=[];faces=[]
 # Plane XZ, normal -Y; u is true left-to-right when viewed from courtyard.
 for j in range(nz+1):
  v=j/nz
  for i in range(nx+1):
   u=i/nx;z=(v-.5)*h-sag*math.sin(math.pi*u);yy=.055*math.sin(8*math.pi*u+v*2)*math.sin(math.pi*u)+.028*math.sin(31*math.pi*u)*(1-v)
   verts.append(((u-.5)*w,yy,z));uvs.append((u,v))
 for j in range(nz):
  for i in range(nx):q=j*(nx+1)+i;faces.append((q,q+1,q+nx+2,q+nx+1))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.location=origin;o.rotation_euler[2]=rot;o.data.materials.append(mats[key]);uv=me.uv_layers.new(name='Square Chinese glyph proportions')
 for poly in me.polygons:
  poly.use_smooth=True
  for li in poly.loop_indices:uv.data[li].uv=uvs[me.loops[li].vertex_index]
 sol=o.modifiers.new('0.7mm physical cloth thickness','SOLIDIFY');sol.thickness=.0007
 o.shape_key_add(name='Rest tension');k=o.shape_key_add(name='Wind lower free hem')
 for idx,co in enumerate(verts):
  u,v=uvs[idx];k.data[idx].co.y+=.09*math.sin(u*math.pi*9+v)*(1-v)*math.sin(math.pi*u)
 k.value=.5;k.driver_add('value').driver.expression='0.5+0.5*sin(frame*0.12)';appear(o)
 def world(local):return o.matrix_world@Vector(local)
 # Evaluate matrix before using rope world coordinates.
 bpy.context.view_layer.update()
 for edgev in [0,1]:
  pts=[]
  for i in range(nx+1):
   co=verts[edgev*nz*(nx+1)+i] if edgev else verts[i];pts.append(world((co[0],co[1]-.002,co[2])))
  hem=rod('Double-fold stitched banner hem',pts,.007,redhem);appear(hem)
 for u in [0,1]:
  x=(u-.5)*w
  for v in [0,1]:
   co=world((x,0,(v-.5)*h));tip=Vector((18.04,(5 if co.y<origin[1] else 15.5),co.z+.025)) if abs(rot+math.pi/2)<.1 else Vector((co.x,18.235,co.z+.025))
   appear(rod('Tensioned banner tying cord',[co,tip],.005,rope))
   # Metal grommet at tie point with visible aperture.
   bpy.ops.mesh.primitive_torus_add(major_radius=.014,minor_radius=.003,major_segments=16,minor_segments=6,location=co);g=bpy.context.object;g.name='Banner brass eyelet';g.rotation_euler=(math.pi/2,0,rot);g.data.materials.append(brass);appear(g)
   anchor=cyl('Banner anchor bolt in concrete',tip,.012,.018,metal,'Y');anchor.rotation_euler[2]=rot;appear(anchor)
 return o
banner('Hero cloth, tied to first balcony',(12.5,18.02,4.10),10.2,1.30,'hero',math.radians(-1),.15)
banner('High second-floor cloth',(7.4,18.10,7.48),6.8,.90,'study',math.radians(1.5),.23)
banner('Upper off-centre cloth',(17.6,18.08,10.72),6.8,.88,'surpass',math.radians(-1.2),.20)
# Side banner at a different distance and perpendicular direction.
banner('Side wing long cloth',(17.99,10.5,4.42),7.0,.90,'hero_side',-math.pi/2,.26)
banner('Lower distant red cloth',(5.7,18.0,1.23),3.4,.45,'surpass',0,.16)
# Low near ribbon grazes foreground, without obstructing every sightline.
# A real suspended red ribbon, anchored to a window pier and side-wing column.
startpt=Vector((1.85,5.35,3.05));endpt=Vector((18.18,8.5,7.80));vtx=[];fcs=[]
for i in range(121):
 u=i/120;pt=startpt.lerp(endpt,u);pt.z-=.55*math.sin(math.pi*u)
 for v in [0,1]:vtx.append((pt.x,pt.y+.035*math.sin(u*math.pi*20)*(1-v),pt.z-.23*(1-v)))
for i in range(120):q=i*2;fcs.append((q,q+2,q+3,q+1))
me=bpy.data.meshes.new('Tensioned diagonal ribbon mesh');me.from_pydata(vtx,[],fcs);me.update();ri=bpy.data.objects.new('Red ribbon genuinely anchored across courtyard',me);s.collection.objects.link(ri);ri.data.materials.append(redhem);appear(ri)
for pt in [startpt,endpt]:appear(cyl('Ribbon anchor eye',pt,.017,.025,metal,'X'))
# Overhead physical red filter: only exists after the event. No red lights, no exposure change.
filtermat=basic('Thin scarlet awning transmits white sun',(.40,.008,.012),.86)
n=filtermat.node_tree.nodes;l=filtermat.node_tree.links;b=n.get('Principled BSDF');out=n.get('Material Output');t=n.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.86,.05,.025,1);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.19;l.new(t.outputs[0],mx.inputs[1]);l.new(b.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0])
verts=[];faces=[];nx,ny=40,100
for j in range(ny+1):
 y=-1.25+j*16.5/ny
 for i in range(nx+1):
  u=i/nx;x=1.9+u*7;z=3.28+u*1.67-.45*math.sin(math.pi*u)+.07*math.sin(y*2.3)*math.sin(math.pi*u);verts.append((x,y,z))
for j in range(ny):
 for i in range(nx):q=j*(nx+1)+i;faces.append((q,q+1,q+nx+2,q+nx+1))
me=bpy.data.meshes.new('Red cotton awning');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('Tied canopy, physical red-filter source',me);s.collection.objects.link(o);o.data.materials.append(filtermat)
for poly in me.polygons:poly.use_smooth=True
sol=o.modifiers.new('Cloth thickness','SOLIDIFY');sol.thickness=.0005;appear(o)
for y0,y1 in [(-1.25,-2),(2.05,1.5),(5.35,5),(8.65,8.5),(11.95,12),(15.25,15.5)]:
 appear(rod('Awning suspension cable from pier to RC column',[(1.85,y0,3.28),(18.18,y1,7.20)],.0055,rope))
 for pt in [(1.85,y0,3.28),(18.18,y1,7.20)]:appear(cyl('Awning cable masonry anchor',pt,.018,.028,metal,'X'))
# Constant warm white direct sun and cool sky; camera never becomes an RGB-lit stage.
bpy.ops.object.light_add(type='SUN',location=(14,-4,12));sun=bpy.context.object;sun.name='Constant summer sunlight';sun.data.energy=3.3;sun.data.color=(1.0,.91,.77);sun.data.angle=.014;sun.rotation_euler=Vector((-14,4,-12)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(-.55,-3.7,1.65));cam=bpy.context.object;cam.name='POV architectural hero / eye1.65m';cam.rotation_euler=(Vector((7.0,9.0,2.05))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=24;cam.data.sensor_width=36;cam.data.dof.use_dof=False;cam.data.clip_end=150;s.camera=cam
s['PURPOSE']='Single critical architectural lookdev composition. Not approved final shot; original 25s script retained separately.'
s['FINAL']='1440x1080 / 24fps /600frames /1024min256 / .003. No animation render invoked.'
s.frame_set(1);bpy.ops.file.pack_all();out=R/f'scene/ARI8_architecture_{a.version}.blend'
assert not out.exists(),f'Refusing overwrite {out}'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
(R/f'logs/build_{a.version}.json').write_text(json.dumps({'blend':str(out),'objects':len(s.objects),'phase':'architectural reconstruction, not final film','camera_height':1.65,'camera_lens':24,'final_resolution':[1440,1080],'final_samples':1024,'rendered_animation':False},ensure_ascii=False,indent=2))
if a.sample:
 s.frame_set(1 if a.sample=='day' else 397);s.render.resolution_percentage=math.floor(100*960/1440);s.render.resolution_x=1440;s.render.resolution_y=1080
 # Exact 960x720 preview, separate from saved final specs.
 s.render.resolution_percentage=100;s.render.resolution_x=960;s.render.resolution_y=720;s.cycles.samples=128;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.02;s.render.use_motion_blur=False;s.render.image_settings.color_depth='8'
 quality='960x720_128spp'
 if a.hero_quality:
  s.render.resolution_x=1440;s.render.resolution_y=1080;s.cycles.samples=256;s.cycles.adaptive_min_samples=64;s.cycles.adaptive_threshold=.01;quality='1440x1080_256spp'
 s.render.filepath=str(R/f'previews/{a.version}_{a.sample}_{quality}.png');bpy.ops.render.render(write_still=True)
print('ARCHITECTURAL_REBUILD_SAVED',out)
