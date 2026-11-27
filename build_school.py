"""Blender 4.5 LTS. Build only by default. No animation render is ever invoked.
blender -b -t 8 --python build_school.py -- [--preview FRAME] [--preview-tag r1]
Preview is deliberately separate from the packed FINAL .blend settings.
"""
import bpy, math, random, sys, argparse, json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser(); p.add_argument('--preview',type=int);p.add_argument('--preview-tag',default='r1');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
random.seed(807)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU'
s.render.resolution_x=1440;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1;s.frame_end=600
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
s.render.filepath=str(R/'frames/frame_');s.render.film_transparent=False
s.cycles.samples=1024;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.003;s.cycles.adaptive_min_samples=256
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='ACCURATE'
s.cycles.max_bounces=12;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=6;s.cycles.transmission_bounces=12;s.cycles.transparent_max_bounces=16;s.cycles.volume_bounces=2
s.render.use_persistent_data=True
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.35
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0.0
s.world=bpy.data.worlds.new('Summer sky — unchanged before/after');s.world.use_nodes=True
wn=s.world.node_tree.nodes;wl=s.world.node_tree.links;bg=wn.get('Background');bg.inputs['Strength'].default_value=.40
sky=wn.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=.78;sky.sun_rotation=2.1;sky.sun_disc=False
wl.new(sky.outputs[0],bg.inputs['Color'])
def mat(name,col,rough=.6,metal=0,noise=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if noise:
  pos=n.new('ShaderNodeNewGeometry');t=n.new('ShaderNodeTexNoise');l.new(pos.outputs['Position'],t.inputs['Vector']);t.inputs['Scale'].default_value=noise;t.inputs['Detail'].default_value=3
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.025;l.new(t.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*(v*.75 for v in col),1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(*col,1);l.new(t.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Base Color'])
 return m
plaster=mat('Aged warm lime plaster',(.61,.53,.37),.88,noise=6)
green=mat('Oxide green wall skirt, chalky wear',(.075,.16,.12),.72,noise=18)
wood=mat('Old stained timber',(.13,.072,.035),.66,noise=5)
metal=mat('Dull grey painted steel',(.16,.19,.18),.46,.55,noise=35)
dark=mat('Unlit classroom depth',(.015,.023,.021),.9)
cream=mat('Old enamel',(.58,.59,.49),.56)
concrete=mat('Sunbleached concrete',(.36,.34,.28),.9,noise=8)
floor=mat('Worn terrazzo',(.32,.32,.25),.32,noise=110)
# Multiscale stone flecks, not a flat floor.
n=floor.node_tree.nodes;l=floor.node_tree.links;b=n.get('Principled BSDF');vor=n.new('ShaderNodeTexVoronoi');vor.inputs['Scale'].default_value=180;position=n.new('ShaderNodeNewGeometry');l.new(position.outputs['Position'],vor.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.10;ramp.color_ramp.elements[0].color=(.07,.085,.065,1);ramp.color_ramp.elements[1].position=.29;ramp.color_ramp.elements[1].color=(.39,.38,.29,1);l.new(vor.outputs['Distance'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Base Color'])
glass=mat('Old clear glass',(.985,.99,.985),.003);g=glass.node_tree.nodes.get('Principled BSDF');g.inputs['Transmission Weight'].default_value=1;g.inputs['IOR'].default_value=1.45
# Thin-window shadow approximation: preserve visible Fresnel/refraction but avoid losing direct sun to disabled refractive caustics.
ng=glass.node_tree.nodes;lg=glass.node_tree.links;path=ng.new('ShaderNodeLightPath');sh=ng.new('ShaderNodeBsdfTransparent');sh.inputs[0].default_value=(.98,.99,.98,1);mx=ng.new('ShaderNodeMixShader');lg.new(path.outputs['Is Shadow Ray'],mx.inputs[0]);lg.new(g.outputs[0],mx.inputs[1]);lg.new(sh.outputs[0],mx.inputs[2]);lg.new(mx.outputs[0],ng.get('Material Output').inputs['Surface'])
red=mat('Cotton red hems',(.31,.009,.012),.9,noise=45)
leaf=mat('Plane tree foliage',(.1,.17,.045),.95)
def cube(name,loc,dim,ma,bev=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if ma:o.data.materials.append(ma)
 if bev:
  q=o.modifiers.new('Worn light-catching edges','BEVEL');q.width=bev;q.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cylinder(name,loc,r,depth,ma):
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(ma);return o
def texmat(name,path):
 m=mat(name,(.4,.01,.01),.88);n=m.node_tree.nodes;l=m.node_tree.links;t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path),check_existing=True);l.new(t.outputs['Color'],n.get('Principled BSDF').inputs['Base Color']);return m
bannermats={k:texmat('Printed cloth / '+k,R/f'assets/{k}.png') for k in ['hero','study','surpass']}
classmat=texmat('Real Chinese classroom plaque',R/'assets/classroom.png')
# The same daylight illuminates both worlds; no red lamps and no compositor color wash.
filtermat=bpy.data.materials.new('Thin red cotton transmitting actual white sunlight');filtermat.use_nodes=True
n=filtermat.node_tree.nodes;n.clear();l=filtermat.node_tree.links;out=n.new('ShaderNodeOutputMaterial');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.18
tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.88,.045,.028,1)
df=n.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.35,.006,.009,1);df.inputs[1].default_value=.85
l.new(tr.outputs[0],mix.inputs[1]);l.new(df.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
transition=[];cloth=[]
def appear(o):
 for f,val in [(1,True),(168,True),(169,False),(600,False)]:
  o.hide_render=val;o.keyframe_insert('hide_render',frame=f)
 if o.animation_data:
  for fc in o.animation_data.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
 transition.append(o)
# Corridor axis Y; windows on X+, classroom doors on X-.
cube('Continuous terrazzo slab',(0,3,-.13),(4.1,40,.26),floor,.018)
cube('Ceiling',(0,3,3.5),(4.1,40,.24),plaster,.018)
cube('Left wall',(-2.03,3,1.76),(.22,40,3.5),plaster)
cube('Left green skirt',(-1.9,3,.61),(.05,40,1.22),green)
cube('Left dark stone skirting',(-1.86,3,.07),(.07,40,.14),dark)
cube('End corridor wall',(0,23,1.7),(4.1,.2,3.4),plaster)
for yy in [-14,-10,-6,-2,2,6,10,14,18,22]:
 cube('Window pier',(1.94,yy,1.7),(.32,.32,3.4),plaster,.018)
 cube('Pier green paint',(1.755,yy,.61),(.035,.34,1.22),green)
for yy in [-12,-8,-4,0,4,8,12,16,20]:
 cube('Window apron',(1.94,yy,.52),(.3,3.68,1.04),green)
 cube('Window head',(1.94,yy,3.22),(.3,3.68,.36),plaster)
 cube('Deep worn window sill',(1.77,yy,1.06),(.61,3.76,.11),concrete,.022)
 for zz in [1.16,2.22,3.03]:cube('Steel window horizontal',(1.94,yy,zz),(.09,3.7,.048),metal,.008)
 for dy in [-1.79,-.6,.6,1.79]:cube('Steel window mullion',(1.94,yy+dy,2.09),(.09,.04,1.86),metal,.006)
 # Thin glass; exact thickness supports physical transmission without a heavy green tint.
 cube('Old window glass',(1.97,yy,2.08),(.008,3.56,1.8),glass)
 for dy in [-.9,.9]:cube('Window latch',(1.87,yy+dy,2.12),(.09,.12,.025),metal,.008)
 # School doors placed over wall with deep dark glazed recess illusion.
 cube('Door timber surround',(-1.83,yy,1.24),(.18,1.43,2.48),wood,.025)
 cube('Door painted leaf',(-1.71,yy,1.20),(.10,1.23,2.32),green,.016)
 cube('Door dark upper glazing',(-1.65,yy,1.83),(.022,.93,.67),dark,.008)
 for dy in [-.48,0,.48]:cube('Door glass divider',(-1.63,yy+dy,1.83),(.027,.025,.68),wood)
 cube('Door lower inset',(-1.64,yy,.65),(.02,.98,.76),wood,.01)
 cube('Door handle',(-1.57,yy+.43,1.04),(.09,.14,.035),metal,.01)
 # Ceiling fixture and visible tube; lights OFF in summer daylight.
 cube('Fluorescent housing',(0,yy,3.32),(.28,1.25,.09),metal,.01)
 for xx in [-.075,.075]:cube('Unlit old fluorescent tube',(xx,yy,3.255),(.04,1.12,.04),cream,.018)
# Small classroom plaque plane with correct orientation for left-wall reading.
def panel_yz(name,x,y,z,w,h,ma,animated=False,amp=.07):
 # At camera looking +X, screen right is -Y. UV text must follow that direction.
 nx,nz=80,8;verts=[];uvs=[]
 for j in range(nz+1):
  v=j/nz
  for i in range(nx+1):
   u=i/nx;verts.append((x+amp*math.sin(u*math.pi*7)*math.sin(v*math.pi),y+(0.5-u)*w,z+(v-.5)*h));uvs.append((u,v))
 faces=[]
 for j in range(nz):
  for i in range(nx):
   q=j*(nx+1)+i;faces.append((q,q+1,q+nx+2,q+nx+1))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(ma)
 uv=me.uv_layers.new(name='Readable Chinese UV')
 for poly in me.polygons:
  poly.use_smooth=True
  for li in poly.loop_indices:uv.data[li].uv=uvs[me.loops[li].vertex_index] if name!='Classroom plaque' else (1-uvs[me.loops[li].vertex_index][0],uvs[me.loops[li].vertex_index][1])
 if animated:
  o.shape_key_add(name='Basis');key=o.shape_key_add(name='Wind wave')
  for idx,co in enumerate(verts):
   u,v=uvs[idx];key.data[idx].co.x+=.13*math.sin(u*math.pi*9+v*2)*(1-v)
  key.value=.5;drv=key.driver_add('value').driver;drv.expression='0.5+0.5*sin((frame-169)*0.105)';cloth.append(o)
 return o
# Placard on the left wall should face +X: backside remains readable (no backface culling).
panel_yz('Classroom plaque',-1.6,-1.05,2.62,.58,.145,classmat,amp=0)
# Ground / across-courtyard school block.
cube('Dry courtyard paving',(16,3,-.24),(29,65,.25),concrete,.01)
for y in range(-28,33,4):cube('Paving expansion joints',(12,y,-.102),(22,.018,.007),dark)
# Opposite ordinary teaching block: facade at x=24, NOT a luxury glass campus.
cube('Opposite teaching building',(26,2,7.4),(4,54,15),plaster,.04)
for z in [.5,3.9,7.3,10.7,14.1]:
 cube('Concrete horizontal floor band',(23.72,2,z),(.5,54,.22),concrete,.02)
for y in range(-23,28,3):
 for z in [2,5.4,8.8,12.2]:
  cube('Classroom shadow window',(23.68,y,z),(.06,2.08,1.9),dark)
  for dy in [-1.06,0,1.06]:cube('Opposite steel frames',(23.6,y+dy,z),(.10,.055,1.98),metal)
  cube('Opposite transom',(23.57,y,z+.28),(.1,2.13,.045),metal)
# Wing at far end establishes enclosure.
cube('Return teaching block',(13,28,6),(26,3,12),plaster,.03)
for x in range(4,25,3):
 for z in [2,5.3,8.6]:cube('Wing dark windows',(x,26.45,z),(1.8,.05,1.7),dark)
# Red fabric appears in ONE frame. Many layers of the SAME physical phenomenon.
for i,(z,yy,w,h,k) in enumerate([(4.35,1,24,1.45,'hero'),(7.8,1,24,1.45,'study'),(11.3,1,25,1.40,'surpass'),(14.1,2,49,1.05,'hero'),(1.15,3,35,1.05,'surpass')]):
 o=panel_yz('Facade slogan '+k,23.25,yy,z,w,h,bannermats[k],True,.12);appear(o)
 # Horizontal supporting cord and sewn dark-red hems travel with the cloth.
for y in [-22,-15,17,24]:
 o=panel_yz('Vertical red pennant',23.0,y,8.5,.8,11,red,True,.18);appear(o)
# Closer diagonal strips / edge of the great red canopy: blocks most white sky rays.
# Filters are directly OUTSIDE each window, not colored fill lights.
for yy in [-12,-8,-4,0,4,8,12,16,20]:
 # Tall strip edges leave a clear central sight-line for the reveal, but tint the sun-facing upper panes.
 for dy in [-1.35,1.35]:
  o=panel_yz('Near red cloth jamb',2.17,yy+dy,2.16,.48,2.7,filtermat,True,.065);appear(o)
 o=panel_yz('Red cloth upper window filter',2.23,yy,3.0,3.8,1.20,filtermat,True,.05);appear(o)
 # A loose ribbon under the sill frames the reveal; does not occlude the hero lettering.
 o=panel_yz('Loose lower red ribbon',2.5,yy,1.19,3.7,.25,red,True,.12);appear(o)
# Canopy overhead, transparent red cloth filters direct angled sunlight onto corridor.
canopy=cube('Red exam cloth canopy',(3.65,1,6.0),(3.3,54,.012),filtermat);appear(canopy)
# A few distant schoolyard trees; their shadows break the sunny grid.
for x,y in [(8,-24),(10,-27),(17,-25)]:
 cylinder('Tree trunk',(x,y,2),.16,4,wood)
 for j in range(7):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x+random.uniform(-1.5,1.5),y+random.uniform(-1.6,1.6),4.7+random.uniform(-.5,.9)));o=bpy.context.object;o.name='Sparse plane-tree canopy';o.scale=(1.8,1.5,1.2);o.data.materials.append(leaf)
  for poly in o.data.polygons:poly.use_smooth=True
# White sun, constant energy and color across the event.
bpy.ops.object.light_add(type='SUN',location=(12,-8,18));sun=bpy.context.object;sun.name='One constant white summer sun';sun.data.energy=3.5;sun.data.angle=.035;sun.rotation_euler=Vector((-12,8,-18)).to_track_quat('-Z','Y').to_euler()
# Eye-height subjective single take; no drone, reverse shot, or protagonist model.
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='FIRST PERSON — 1.64m eye height';s.camera=cam;cam.data.lens=28;cam.data.sensor_width=36;cam.data.clip_end=180;cam.data.dof.use_dof=False
# Each frame is explicitly sampled to avoid Bezier overshoot into a wall or an unnatural head swing.
# t=0 is frame1; transition occurs frame169 at exactly 7s.
keys=[(0,(0,-11,1.64),(.2,6,1.58),28),(5.8,(.05,-6,1.64),(.12,11,1.59),28),(7,(.05,-5,1.64),(.12,12,1.59),28),(8.3,(.08,-4.7,1.64),(.4,12,1.62),28),(10.8,(.15,-3.8,1.64),(2,8,1.9),28),(14,(.66,-1.0,1.64),(20,7,4.2),28),(16.5,(1.15,.10,1.64),(23.2,2,5.0),29),(19,(1.21,.12,1.64),(23.2,1,5.15),30),(22.5,(1.21,.12,1.64),(23.2,1,7.1),30),(24.958333,(1.19,.10,1.64),(23.2,1,7.5),30)]
def lerp(a,b,t):return Vector(a).lerp(Vector(b),t)
for f in range(1,601):
 t=(f-1)/24
 for idx in range(len(keys)-1):
  if keys[idx][0]<=t<=keys[idx+1][0]+1e-5:break
 q0,q1=keys[idx],keys[idx+1];u=max(0,min(1,(t-q0[0])/(q1[0]-q0[0])));u=u*u*(3-2*u)
 pos=lerp(q0[1],q1[1],u);target=lerp(q0[2],q1[2],u)
 # Restrained gait disappears as the protagonist stops. No artificial shake after reveal.
 walk=1 if t<7 else .5 if 9<t<16.5 else 0
 pos.z+=walk*.012*math.sin(t*math.pi*3.1);pos.x+=walk*.006*math.sin(t*math.pi*1.55)
 cam.location=pos;cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler();cam.data.lens=q0[3]+(q1[3]-q0[3])*u
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.keyframe_insert('lens',frame=f)
for action in bpy.data.actions:
 for fc in action.fcurves:
  if fc.data_path!='hide_render':
   for kp in fc.keyframe_points:kp.interpolation='LINEAR'
# Markers / metadata are not on-screen text.
for name,fr in [('SUNNY ORDINARY',1),('ONE FRAME RED / AUDIO VACUUM',169),('APPROACH',241),('FIRST LEGIBLE SLOGAN',397),('ENTIRE SCHOOL',481),('HOLD / HARD CUT END',577)]:s.timeline_markers.new(name,frame=fr)
s['ARI8_FINAL']='1440x1080 4:3 24fps 600 frames 25s; Cycles 1024 min256 threshold.003; OIDN accurate'
s['ARI8_SAFETY']='BUILD ONLY. No Mark1 scheduling. No automatic full render. No files deleted.'
s['ARI8_EVENT_FRAME']=169
s.frame_set(1)
# Pack Chinese textures into portable blend. Save final-quality file BEFORE preview overrides.
bpy.ops.file.pack_all();out=R/'scene/ARI8_school_FINAL.blend'
# Avoid overwriting a pre-existing file on subsequent builds.
if out.exists():
 k=2
 while (R/f'scene/ARI8_school_FINAL_r{k}.blend').exists():k+=1
 out=R/f'scene/ARI8_school_FINAL_r{k}.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
report={'blender':bpy.app.version_string,'blend':str(out),'objects':len(s.objects),'cloth_objects':len(cloth),'event_frame':169,'resolution':[1440,1080],'frames':600,'samples':1024,'camera_bounds':{'x':[min(k[1][0] for k in keys),max(k[1][0] for k in keys)],'eye_height':1.64},'font_glyphs':'verified by make_assets.py','rendered_animation':False}
(R/f'logs/build_{a.preview_tag}.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if a.preview:
 assert a.preview in [1,120,168,169,240,336,397,432,480,528,576,600], 'Only approved isolated keyframes, not animation'
 s.frame_set(a.preview);s.render.resolution_percentage=50;s.cycles.samples=64;s.cycles.adaptive_min_samples=16;s.cycles.adaptive_threshold=.035;s.render.use_motion_blur=False;s.cycles.device='CPU'
 s.render.image_settings.color_depth='8';s.render.filepath=str(R/f'previews/{a.preview_tag}_f{a.preview:04d}_720x540_64spp.png')
 bpy.ops.render.render(write_still=True)
print('ARI8_BUILD_COMPLETE',out)
