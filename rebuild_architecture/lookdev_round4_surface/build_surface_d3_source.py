import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;s=bpy.context.scene
assert bpy.data.filepath.endswith('ARI8_life_c4.blend');s.frame_set(1)
oldmatrix=[list(r) for r in s.camera.matrix_world]
def find(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
def basic(name,col,rough=.6,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
def clearinput(m,inp):
 b=m.node_tree.nodes.get('Principled BSDF')
 for l in list(b.inputs[inp].links):m.node_tree.links.remove(l)
 return b.inputs[inp]
def coords(m,floor=False):
 n=m.node_tree.nodes;l=m.node_tree.links;geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);co=n.new('ShaderNodeCombineXYZ')
 axes=[('X',1/3.4,.5),('Y',1/25,6/25)] if floor else [('Y',1/25,6/25),('Z',1/3.4,0)]
 for target,(axis,scale,offset) in zip(['X','Y'],axes):
  a=n.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=scale;a.inputs[2].default_value=offset;l.new(sep.outputs[axis],a.inputs[0]);l.new(a.outputs[0],co.inputs[target])
 return co.outputs[0],geo.outputs['Position'],sep

def image(m,name,uv,noncolor=False):
 n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(R/'assets_d2'/name),check_existing=True)
 if noncolor:n.image.colorspace_settings.name='Non-Color'
 n.extension='EXTEND';m.node_tree.links.new(uv,n.inputs['Vector']);return n.outputs[0]
def noisy_bump(m,pos,dist=.00024,strength=.23,scale=550):
 n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2;l.new(pos,noise.inputs[0]);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=dist;bu.inputs['Strength'].default_value=strength;l.new(noise.outputs['Fac'],bu.inputs['Height'])
 if b.inputs['Normal'].links:l.new(b.inputs['Normal'].links[0].from_socket,bu.inputs['Normal'])
 l.new(bu.outputs[0],b.inputs['Normal'])
# Reuse genuine CC0 plaster normal microstructure, discard constant 76% colour wash.
base=find('Wall coat /')
wallmats={};greenmats={}
for side in ['left','right']:
 m=base.copy();m.name='D1 / metre-positioned '+side+' mineral paint maintenance';uv,pos,sep=coords(m);m.node_tree.links.new(image(m,'wall_'+side+'_color.png',uv),clearinput(m,'Base Color'));m.node_tree.links.new(image(m,'wall_'+side+'_rough.png',uv,True),clearinput(m,'Roughness'));noisy_bump(m,pos);wallmats[side]=m
 m=find('Semi-matte school enamel').copy();m.name='D1 / two-age '+side+' school enamel';uv,pos,sep=coords(m);m.node_tree.links.new(image(m,'enamel_'+side+'_color.png',uv),clearinput(m,'Base Color'));clearinput(m,'Roughness').default_value=.43;clearinput(m,'Metallic').default_value=0;noisy_bump(m,pos,.00011,.16,750);greenmats[side]=m
# Distinct older ceiling coat, subtle metre-scale mineral tone; no identical uniform cream blocks.
ceiling=base.copy();ceiling.name='D1 / older ceiling mineral coat';n=ceiling.node_tree.nodes;l=ceiling.node_tree.links;b=n.get('Principled BSDF');geo=n.new('ShaderNodeNewGeometry');no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.75;no.inputs['Detail'].default_value=1;l.new(geo.outputs['Position'],no.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.57,.585,.535,1);r.color_ramp.elements[1].color=(.64,.65,.595,1);l.new(no.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],clearinput(ceiling,'Base Color'));clearinput(ceiling,'Roughness').default_value=.84
for o in s.objects:
 if o.type!='MESH':continue
 for i,ma in enumerate(list(o.data.materials)):
  if not ma:continue
  if ma.name.startswith(('Wall coat /','Column limewash','Older beam coat')):
   if o.name.startswith(('Ceiling','Classroom ceiling','Lintel over internal')):o.data.materials[i]=ceiling
   elif o.location.x<-.9:o.data.materials[i]=wallmats['left']
   elif o.location.x<2.2:o.data.materials[i]=wallmats['right']
  elif ma.name.startswith('Semi-matte school enamel') and o.location.x<2.2:o.data.materials[i]=greenmats['left' if o.location.x<0 else 'right']
# World-positioned steel: painted metal is not 40% metallic plastic everywhere.
oldsteel=find('Oxidised grey-green');steel=oldsteel.copy();steel.name='D1 / maintained steel paint, local contact oxidisation';uv,pos,sep=coords(steel);steel.node_tree.links.new(image(steel,'steel_contact_color.png',uv),clearinput(steel,'Base Color'));clearinput(steel,'Metallic').default_value=.025;clearinput(steel,'Roughness').default_value=.39
for o in s.objects:
 if o.type=='MESH':
  for i,m in enumerate(o.data.materials):
   if m==oldsteel and o.location.x<2.2:o.data.materials[i]=steel
# Floor: real terrazzo retained; reflectance responds to years of traffic and localized shoe drag.
floor=bpy.data.objects['Terrazzo wearing course'];m=floor.data.materials[0].copy();m.name='D1 / terrazzo central walking polish and edge history';floor.data.materials[0]=m;uv,pos,sep=coords(m,True);n=m.node_tree.nodes;l=m.node_tree.links
ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';l.new(sep.outputs['X'],ab.inputs[0]);ran=n.new('ShaderNodeMapRange');ran.clamp=True;ran.inputs['From Min'].default_value=.55;ran.inputs['From Max'].default_value=1.5;ran.inputs['To Min'].default_value=.22;ran.inputs['To Max'].default_value=.58;l.new(ab.outputs[0],ran.inputs[0]);mask=image(m,'floor_contact_mask.png',uv,True);a=n.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=.30;l.new(mask,a.inputs[0]);l.new(ran.outputs[0],a.inputs[2]);l.new(a.outputs[0],clearinput(m,'Roughness'))
b=m.node_tree.nodes.get('Principled BSDF');old=b.inputs['Base Color'].links[0].from_socket;mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';l.new(mask,mix.inputs[0]);l.new(old,mix.inputs[1]);mix.inputs[2].default_value=(.78,.78,.74,1);l.new(mix.outputs[0],b.inputs['Base Color'])
# Fine normal is enough: not relief-stone pebbles or noise used as a dirty overlay.
for node in n:
 if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.22
# Existing dark timber was over-tinted. Lift physical wood reflectance, not screen shadows.
woodold=find('Stained timber');wood=woodold.copy();wood.name='D1 / used timber with readable grain in shade';n=wood.node_tree.nodes;l=wood.node_tree.links;b=n.get('Principled BSDF');old=b.inputs['Base Color'].links[0].from_socket;mu=n.new('ShaderNodeMixRGB');mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;mu.inputs[2].default_value=(1.45,1.32,1.15,1);l.new(old,mu.inputs[1]);l.new(mu.outputs[0],b.inputs['Base Color']);clearinput(wood,'Roughness').default_value=.43
for o in s.objects:
 if o.type=='MESH' and o.location.x<0:
  for i,m in enumerate(o.data.materials):
   if m==woodold:o.data.materials[i]=wood
# Sill surface: cast cement variance is softer and greyer, not smooth wax.
oldcap=find('Pale polished');cap=oldcap.copy();cap.name='D1 / cement sill worn top and softer aggregate';n=cap.node_tree.nodes;l=cap.node_tree.links;b=n.get('Principled BSDF');geo=n.new('ShaderNodeNewGeometry');no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.2;no.inputs['Detail'].default_value=2;l.new(geo.outputs['Position'],no.inputs['Vector']);ra=n.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(.43,.44,.39,1);ra.color_ramp.elements[1].color=(.58,.58,.51,1);l.new(no.outputs['Fac'],ra.inputs[0]);l.new(ra.outputs[0],clearinput(cap,'Base Color'));clearinput(cap,'Roughness').default_value=.49
for o in s.objects:
 if o.type=='MESH' and o.name.startswith(('Sloped solid cement sill','Inner sill fine lip','Exterior sill drip')):
  for i,m in enumerate(o.data.materials):
   if m==oldcap:o.data.materials[i]=cap
# Manufacturing/paint edge damage with actual altered silhouette at one near-camera sill.
raw=basic('D1 / exposed fine cement at a used sill chip',(.29,.295,.25),.89)
for prefix in ['Sloped solid cement sill','Inner sill fine lip']:
 obj=min([o for o in s.objects if o.name.startswith(prefix)],key=lambda o:abs(o.location.y+2.9));obj.data.materials.append(raw)
 for j,(yy,w) in enumerate([(-2.42,.055),(-1.53,.036)]):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(1.548,yy,1.007));cut=bpy.context.object;cut.name='D1 physical chip cutter / hidden '+prefix+str(j);cut.scale=(.018,w*.5,.014);cut.rotation_euler=(.2,.4,.14);cut.data.materials.append(cap);cut.data.materials.append(raw)
  for p in cut.data.polygons:p.material_index=1
  cut.hide_render=True;cut.hide_set(True);mod=obj.modifiers.new('Real 3–6cm isolated sill nose chip '+str(j),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
# Dust settles only in a narrow wall/frame rebate, no full glass-opacity grime.
def rod(name,pts,r,ma):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);s.collection.objects.link(o);c.materials.append(ma);return o
dust=basic('D1 / light grey grit at protected sill rebate',(.235,.23,.19),.95)
for cy in [-2.9,.4,3.7]:rod('D1 settled frame-to-sill joint',[(1.756,cy-1.47,1.010),(1.756,cy+1.47,1.010)],.0018,dust)
# Slightly finer downstand, TOP bearing elevation unchanged; no random leaning architecture.
for o in s.objects:
 if o.name.startswith('Ceiling structural downstand'):
  o.dimensions.z=.24;o.location.z=3.17
# D3 method change: licensed painted-plaster PBR plus authored maintenance, not uniform wash.
# Official source does not specify acquisition method; do not call it a photographic scan.
for ma in list(wallmats.values())+list(greenmats.values())+[ceiling]:
 n=ma.node_tree.nodes;l=ma.node_tree.links;b=n.get('Principled BSDF');geo=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=.5;l.new(geo.outputs['Position'],scale.inputs[0])
 def phtex(file,noncolor=False):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/'assets'/file),check_existing=True);t.projection='BOX';t.projection_blend=.12;l.new(scale.outputs['Vector'],t.inputs['Vector'])
  if noncolor:t.image.colorspace_settings.name='Non-Color'
  return t.outputs[0]
 tex=phtex('painted_plaster_wall_diff_2k.jpg');norm=n.new('ShaderNodeMixRGB');norm.blend_type='MULTIPLY';norm.inputs[0].default_value=1;norm.inputs[2].default_value=(2.4642386436462402, 2.722012758255005, 2.8252315521240234, 1);l.new(tex,norm.inputs[1])
 old=b.inputs['Base Color'].links[0].from_socket;mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.58 if ma in wallmats.values() else (.27 if ma in greenmats.values() else .15);l.new(old,mix.inputs[1]);l.new(norm.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Base Color'])
 height=phtex('painted_plaster_wall_disp_2k.png',True);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0012 if ma in wallmats.values() else .00065;bu.inputs['Strength'].default_value=.45 if ma in wallmats.values() else .30;l.new(height,bu.inputs['Height']);l.new(bu.outputs[0],clearinput(ma,'Normal'))
 # Real roughness variation modulates the coating, does not turn every material into rough chalk.
 rt=phtex('painted_plaster_wall_rough_2k.jpg',True);old=b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else None
 mx=n.new('ShaderNodeMixRGB');mx.inputs[0].default_value=.27 if ma in wallmats.values() else .12
 if old:l.new(old,mx.inputs[1])
 else:mx.inputs[1].default_value=(*([b.inputs['Roughness'].default_value]*3),1)
 l.new(rt,mx.inputs[2]);l.new(mx.outputs[0],b.inputs['Roughness'])

# Photography: a single low-oblique warm sun from the open courtyard end.
dir=Vector((.82,-.42,.39)).normalized();sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN');sun.rotation_euler=(-dir).to_track_quat('-Z','Y').to_euler();sun.data.energy=3.15;sun.data.color=(1,.88,.72);sun.data.angle=math.radians(.53)
for node in s.world.node_tree.nodes:
 if node.type=='TEX_SKY':node.sun_elevation=math.asin(dir.z);node.sun_rotation=math.atan2(dir.y,dir.x);node.sun_disc=False;node.air_density=1.0;node.dust_density=.6
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.55
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.20
assert oldmatrix==[list(r) for r in s.camera.matrix_world], 'Locked C4 main camera for actual same-camera comparison'
s.render.resolution_x=1440;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=600;s.cycles.samples=1024;s.cycles.adaptive_min_samples=256;s.cycles.adaptive_threshold=.003;s.render.image_settings.color_depth='16';s.render.use_motion_blur=True
bpy.ops.file.pack_all();out=R/'scene/ARI8_surface_d3.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out))
(R/'logs/build_d3.json').write_text(json.dumps({'input':'C4','output':str(out),'camera_unchanged_from_C4':True,'sun_direction':list(dir),'world_strength':.55,'exposure':.20,'full_sequence_started':False,'threads_budget':2},indent=2))
