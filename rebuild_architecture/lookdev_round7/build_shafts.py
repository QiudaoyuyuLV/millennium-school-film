"""D7: low-density single-scatter shafts in the closed D3/D5e corridor.
Default does not save a blend. --diag TAG writes one small still. --save NAME writes one packed blend.
--hero TAG writes one 1440x1080 still from the in-memory scene (does not save preview settings).
"""
import bpy, math, json, sys, argparse, time
from pathlib import Path
from mathutils import Vector

R = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument('--diag')
p.add_argument('--medium')
p.add_argument('--hero')
p.add_argument('--save')
p.add_argument('--density', type=float, default=0.008)
p.add_argument('--aniso', type=float, default=0.70)
p.add_argument('--sun', type=float, default=12.0)
p.add_argument('--sky', type=float, default=0.03)
p.add_argument('--exposure', type=float, default=-0.40)
p.add_argument('--elev', type=float, default=25.0)
p.add_argument('--azim', type=float, default=110.0, help='azimuth degrees: 0=+X (windows), 90=+Y (far end)')
p.add_argument('--cam', default='0.45,-3.20,1.55')
p.add_argument('--view', default='0.28,0.96,-0.04')
p.add_argument('--lens', type=float, default=38)
p.add_argument('--look', default='AgX - High Contrast')
p.add_argument('--albedo', type=float, default=0.22, help='volume scatter albedo (low kills bounce fog)')
a = p.parse_args(argv)

s = bpy.context.scene
assert bpy.data.filepath.endswith('ARI8_surface_d3.blend'), bpy.data.filepath
INPUT = bpy.data.filepath
s.frame_set(1)

s.render.resolution_x=1440; s.render.resolution_y=1080; s.render.resolution_percentage=100
s.render.fps=24; s.frame_start=1; s.frame_end=600
s.cycles.device='CPU'
s.cycles.samples=1024; s.cycles.adaptive_min_samples=256; s.cycles.adaptive_threshold=0.003
s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.denoising_prefilter='ACCURATE'
s.cycles.max_bounces=12; s.cycles.diffuse_bounces=4; s.cycles.glossy_bounces=6
s.cycles.transmission_bounces=12; s.cycles.transparent_max_bounces=24
s.cycles.volume_bounces=1  # single scatter: direct sun, not multi-scatter fog
s.cycles.volume_step_rate=0.6; s.cycles.volume_max_steps=1024
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'
s.render.image_settings.color_mode='RGB'; s.render.use_motion_blur=True; s.render.motion_blur_shutter=0.35
s.view_settings.view_transform='AgX'
# Fall back if a look name is missing in this Blender build.
looks={item.name for item in s.view_settings.look_items} if hasattr(s.view_settings,'look_items') else set()
if a.look and (not looks or a.look in looks):
    s.view_settings.look=a.look
else:
    s.view_settings.look='AgX - Medium High Contrast'

# --- Localized, caused wear; no global greying of the dado. ---
# Handle-adjacent contact already exists in D3. Add only a few readable chips and patches
# on surfaces that a D5e-like shot actually sees.
def mesh(name, verts, faces, ma):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(ma); return o
def basic(name,col,rough=.8):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; return m
plaster_chip=basic('D7 chipped enamel, exposed lime',(.55,.54,.46),.86)
touch=basic('D7 small repaint patch, slightly different green',(.16,.26,.19),.52)
boot=basic('D7 skirting boot scuff',(.20,.19,.15),.90)
# Chip the dado near a door the mid-corridor camera can see (door at y=5.15 was in D5e left wall).
# A 6–10cm flaked corner, not a stained wall.
chip_y,chip_z,chip_w,chip_h=4.72,0.95,0.09,0.11
mesh('D7 dado flake exposing plaster',[
    (-1.476,chip_y-chip_w/2,chip_z-chip_h/2),(-1.476,chip_y+chip_w/2,chip_z-chip_h/2),
    (-1.476,chip_y+chip_w/2,chip_z+chip_h/3),(-1.476,chip_y+chip_w*0.1,chip_z+chip_h/2),
    (-1.476,chip_y-chip_w/2,chip_z+chip_h/4)
],[(0,1,2,3,4)],plaster_chip)
# Two modest paint-age rectangles at hand/impact height.
for y,z,w,h in [(3.35,0.48,0.22,0.16),(-0.85,0.42,0.18,0.13)]:
    mesh('D7 localized dado touch-up',[
        (-1.477,y-w/2,z-h/2),(-1.477,y+w/2,z-h/2),(-1.477,y+w/2,z+h/2),(-1.477,y-w/2,z+h/2)
    ],[(0,1,2,3)],touch)
# Boot marks only at skirting, two steps of a walking line.
for y in (0.15,0.52,2.85):
    mesh('D7 boot scuff on skirting',[
        (-1.455,y-0.06,0.02),(-1.455,y+0.08,0.02),(-1.455,y+0.07,0.11),(-1.455,y-0.05,0.09)
    ],[(0,1,2,3)],boot)
# First door (y≈-1.25, jamb ≈-0.71) is in the D7l/m foreground; add caused marks there.
hand=basic('D7 door-latch hand dirt',(.11,.12,.10),.82)
mesh('D7 hand dirt beside first door latch',[
    (-1.478,-0.84,0.88),(-1.478,-0.62,0.86),(-1.478,-0.60,1.16),
    (-1.478,-0.72,1.22),(-1.478,-0.86,1.10)
],[(0,1,2,3,4)],hand)
# Flake at the first-door dado corner (jamb meets dado cap).
mesh('D7 dado flake at first door',[
    (-1.476,-0.80,0.88),(-1.476,-0.66,0.88),(-1.476,-0.66,1.05),
    (-1.476,-0.72,1.10),(-1.476,-0.80,0.99)
],[(0,1,2,3,4)],plaster_chip)
# One more small touch-up on the near dado, in open wall after the first door.
y,z,w,h=0.95,0.50,0.20,0.14
mesh('D7 localized dado touch-up',[
    (-1.477,y-w/2,z-h/2),(-1.477,y+w/2,z-h/2),(-1.477,y+w/2,z+h/2),(-1.477,y-w/2,z+h/2)
],[(0,1,2,3)],touch)
# A couple of boot scuffs just after the first door, still on the skirting only.
for y in (-0.50,-0.18):
    mesh('D7 boot scuff on skirting',[
        (-1.455,y-0.06,0.02),(-1.455,y+0.08,0.02),(-1.455,y+0.07,0.11),(-1.455,y-0.05,0.09)
    ],[(0,1,2,3)],boot)

# --- Lighting: low sky, world does not scatter into the volume, sun only. ---
elev=math.radians(a.elev); az=math.radians(a.azim)
# Azimuth 0 = from +X (windows). Travel is downward from that azimuth.
travel=Vector((-math.cos(az)*math.cos(elev), -math.sin(az)*math.cos(elev), -math.sin(elev))).normalized()
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=travel.to_track_quat('-Z','Y').to_euler()
sun.data.energy=a.sun
sun.data.color=(1.0,0.88,0.72)
sun.data.angle=math.radians(0.35)
# Sun must be visible to volume scatter.
if hasattr(sun,'cycles_visibility'):
    sun.cycles_visibility.scatter=True
for node in s.world.node_tree.nodes:
    if node.type=='TEX_SKY':
        node.sun_elevation=math.asin(max(-1,min(1,-travel.z)))
        node.sun_rotation=math.atan2(-travel.y,-travel.x)
        node.sun_disc=False
        node.air_density=1.0; node.dust_density=0.2
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=a.sky
s.view_settings.exposure=a.exposure
# Critical: environment light does not illuminate the volume, so air stays clear in shadow.
vis=getattr(s.world,'cycles_visibility',None)
if vis is not None and hasattr(vis,'scatter'):
    vis.scatter=False
if any('Volume' in n.bl_idname for n in s.world.node_tree.nodes):
    raise RuntimeError('world volume present')

# Corridor volume only, stopping before any open end; hall y is about -8 to 17.5, closed wall ~17.8.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.12, 4.8, 1.66))
vol=bpy.context.object
vol.name='D7 corridor air volume / sun-only single scatter'
vol.dimensions=(3.20, 24.0, 3.22)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
vol.display_type='WIRE'
vol.data.materials.clear()
mat=bpy.data.materials.new('D7 low-density forward-scatter air')
mat.use_nodes=True; nt=mat.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out=nt.nodes.new('ShaderNodeOutputMaterial'); out.location=(500,0)
pv=nt.nodes.new('ShaderNodeVolumePrincipled'); pv.location=(220,0)
alb=max(0.02,min(0.95,a.albedo))
pv.inputs['Color'].default_value=(alb, alb*0.95, alb*0.88,1)  # low albedo: bounce fill dies, sun still reads
pv.inputs['Anisotropy'].default_value=a.aniso
pv.inputs['Emission Strength'].default_value=0
coord=nt.nodes.new('ShaderNodeNewGeometry')
noise=nt.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=0.35; noise.inputs['Detail'].default_value=1.0
nt.links.new(coord.outputs['Position'], noise.inputs['Vector'])
rng=nt.nodes.new('ShaderNodeMapRange'); rng.clamp=True
rng.inputs['From Min'].default_value=0.25; rng.inputs['From Max'].default_value=0.75
# Mild variation around the chosen base density, still in the 0.005–0.015 class if base is.
rng.inputs['To Min'].default_value=max(0.003, a.density*0.75)
rng.inputs['To Max'].default_value=a.density*1.25
nt.links.new(noise.outputs['Fac'], rng.inputs[0])
nt.links.new(rng.outputs[0], pv.inputs['Density'])
nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
vol.data.materials.append(mat)
# Volume is lit only by the Sun lamp (not world, not other lamps). Direct+indirect
# from included lights still exist, so low scatter albedo is also required.
ll=bpy.data.collections.new('D7 volume receives only sun')
vol.light_linking.receiver_collection=ll
if sun.name not in ll.objects:
    ll.objects.link(sun)
for co in ll.collection_objects:
    co.light_linking.link_state='INCLUDE'

cam=bpy.data.objects['POV WALK refined / same for day and red']
cam.location=Vector(float(x) for x in a.cam.split(','))
view=Vector(float(x) for x in a.view.split(',')).normalized()
cam.rotation_euler=view.to_track_quat('-Z','Y').to_euler()
cam.data.lens=a.lens; cam.data.sensor_width=36; cam.data.dof.use_dof=False
s.camera=cam
s.frame_set(1)
toward=(-travel).normalized()
angle=math.degrees(math.acos(max(-1,min(1, view.dot(toward)))))

meta={
    'input':INPUT,'density':a.density,'aniso':a.aniso,'sun':a.sun,'sky':a.sky,
    'exposure':a.exposure,'elev':a.elev,'azim':a.azim,
    'camera':list(cam.location),'view':list(view),'lens':a.lens,
    'camera_sun_angle_deg':round(angle,2),'look':s.view_settings.look,
    'world_volume_scatter': bool(getattr(vis,'scatter',None)) if vis else 'unknown',
    'volume_bounces':1,'closed_end_intended':True,'volume_light_link':'sun_only','volume_albedo':[alb, alb*0.95, alb*0.88],
}

def render_still(path, w,h, samples, mini, thr, step, label):
    assert not path.exists(), path
    s.render.use_motion_blur=False
    s.render.image_settings.color_depth='8'
    s.render.resolution_percentage=100
    s.render.resolution_x=w; s.render.resolution_y=h
    s.cycles.samples=samples; s.cycles.adaptive_min_samples=mini
    s.cycles.adaptive_threshold=thr; s.cycles.volume_step_rate=step
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_prefilter='ACCURATE'
    s.render.filepath=str(path)
    t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    rec={**meta,'out':str(path),'resolution':[w,h],'samples':samples,
         'elapsed_seconds':round(time.monotonic()-t,2),'overrides_saved':False,
         'blend_saved':bool(a.save),'label':label}
    (R/f'logs/{path.stem}_render.json').write_text(json.dumps(rec,indent=2))
    print('D7_STILL', path.name, 'angle', round(angle,1), 's', rec['elapsed_seconds'])

if a.save:
    outp=R/f'scene/ARI8_shafts_{a.save}.blend'
    assert not outp.exists(), outp
    # Restore production settings before saving.
    s.render.resolution_x=1440; s.render.resolution_y=1080
    s.cycles.samples=1024; s.cycles.adaptive_min_samples=256; s.cycles.adaptive_threshold=0.003
    s.cycles.volume_step_rate=0.6
    s.render.image_settings.color_depth='16'; s.render.use_motion_blur=True
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(outp))
    meta['output']=str(outp)
    (R/f'logs/build_{a.save}.json').write_text(json.dumps(meta,indent=2))
    print('D7_SAVED', outp, 'angle', round(angle,2))

if a.diag:
    render_still(R/f'previews/{a.diag}_480x360_32spp.png',480,360,32,8,0.05,1.0,'diag')
if a.medium:
    render_still(R/f'previews/{a.medium}_800x600_64spp.png',800,600,64,16,0.03,0.8,'medium')
if a.hero:
    render_still(R/f'previews/{a.hero}_1440x1080_512spp.png',1440,1080,512,192,0.008,0.6,'hero')
