"""D5: add bounded Cycles volume to the preserved D3 day school. Build only.
Never overwrites an existing blend. Does not render animation.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
R = Path(__file__).resolve().parent
s = bpy.context.scene
assert bpy.data.filepath.endswith('ARI8_surface_d3.blend')
INPUT=bpy.data.filepath
s.frame_set(1)

# Production preset stays saved; preview overrides live only in render_volume.py.
s.render.resolution_x = 1440
s.render.resolution_y = 1080
s.render.resolution_percentage = 100
s.render.fps = 24
s.frame_start = 1
s.frame_end = 600
s.cycles.device = 'CPU'
s.cycles.samples = 1024
s.cycles.adaptive_min_samples = 256
s.cycles.adaptive_threshold = 0.003
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.cycles.denoising_prefilter = 'ACCURATE'
s.cycles.max_bounces = 12
s.cycles.diffuse_bounces = 4
s.cycles.glossy_bounces = 6
s.cycles.transmission_bounces = 12
s.cycles.transparent_max_bounces = 24
s.cycles.volume_bounces = 1
# Finer steps reduce wood-grain volume noise without replacing sample count.
s.cycles.volume_step_rate = 0.6
s.cycles.volume_max_steps = 1024
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_depth = '16'
s.render.image_settings.color_mode = 'RGB'
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.35
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'

# Stronger direct sun, cooler and weaker sky: contrast comes from the scene, not a LUT.
travel = Vector((-0.80, 0.18, -0.47)).normalized()
sun = next(o for o in s.objects if o.type == 'LIGHT' and o.data.type == 'SUN')
sun.rotation_euler = travel.to_track_quat('-Z', 'Y').to_euler()
sun.data.energy = 13.0
sun.data.color = (1.0, 0.87, 0.70)
sun.data.angle = math.radians(0.35)
for node in s.world.node_tree.nodes:
    if node.type == 'TEX_SKY':
        # Sun travel is (-X, +Y, -Z); elevation and rotation must match the lamp.
        node.sun_elevation = math.asin(-travel.z)
        node.sun_rotation = math.atan2(-travel.y, -travel.x)
        node.sun_disc = False
        node.air_density = 1.05
        node.dust_density = 0.35
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = 0.09
s.view_settings.exposure = -0.25
# No world volume: that would haze the courtyard and flatten shafts.
if s.world.node_tree.nodes.get('Volume Scatter') or s.world.node_tree.nodes.get('Principled Volume'):
    raise RuntimeError('World already has a volume shader; abort to avoid double fog')

# Bounded corridor air only. Hall is roughly x[-1.45, 1.70], y[-8.2, 17.5], z[0, 3.3].
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.12, 4.6, 1.68))
vol = bpy.context.object
vol.name = 'D5 corridor air volume / principled, not world fog'
vol.dimensions = (3.28, 25.4, 3.28)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
vol.display_type = 'WIRE'
vol.hide_viewport = False
# Volume must not write a surface; a solid cube would occlude the entire hall.
vol.data.materials.clear()
mat = bpy.data.materials.new('D5 low-density corridor air / principled volume')
mat.use_nodes = True
nt = mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (520, 0)
pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.location = (260, 0)
pv.inputs['Color'].default_value = (0.98, 0.97, 0.94, 1)
pv.inputs['Anisotropy'].default_value = 0.66
pv.inputs['Emission Strength'].default_value = 0
# Base density is deliberately low; noise only modulates it gently in metres, not as fog blobs.
coord = nt.nodes.new('ShaderNodeNewGeometry'); coord.location = (-520, 0)
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (-280, 0)
noise.inputs['Scale'].default_value = 0.55
noise.inputs['Detail'].default_value = 2
noise.inputs['Roughness'].default_value = 0.45
nt.links.new(coord.outputs['Position'], noise.inputs['Vector'])
rng = nt.nodes.new('ShaderNodeMapRange'); rng.location = (-40, 0)
rng.inputs['From Min'].default_value = 0.25
rng.inputs['From Max'].default_value = 0.75
rng.inputs['To Min'].default_value = 0.018
rng.inputs['To Max'].default_value = 0.032
nt.links.new(noise.outputs['Fac'], rng.inputs[0])
nt.links.new(rng.outputs[0], pv.inputs['Density'])
nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
vol.data.materials.append(mat)

# First-person but no longer a 26mm axial architectural view.
cam = bpy.data.objects['POV WALK refined / same for day and red']
cam.location = (-0.78, -1.85, 1.54)
target = Vector((1.95, 3.55, 1.28))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 40
cam.data.sensor_width = 36
cam.data.dof.use_dof = False
s.camera = cam
# Keep the unused detail camera from C4 but do not render it here.

s.frame_set(1)
bpy.ops.file.pack_all()
outp = R / 'scene/ARI8_volume_d5c.blend'
assert not outp.exists(), outp
bpy.ops.wm.save_as_mainfile(filepath=str(outp))
(R / 'logs/build_d5c.json').write_text(json.dumps({
    'input': INPUT,
    'output': str(outp),
    'sun_energy': sun.data.energy,
    'sun_color': list(sun.data.color),
    'sun_travel': list(travel),
    'sky_strength': 0.09,
    'exposure': -0.25,
    'volume': {
        'object': vol.name,
        'bounds_xyz': [3.28, 25.4, 3.28],
        'density_range': [0.018, 0.032],
        'anisotropy': 0.66,
        'world_volume': False,
        'compositor_beams': False,
    },
    'camera': {
        'name': cam.name,
        'location': list(cam.location),
        'lens': cam.data.lens,
        'eye_height': cam.location.z,
        'same_as_D3': False,
    },
    'production': [1440, 1080, 24, 600, 1024, 256, 0.003],
    'volume_step_rate': 0.6,
    'volume_bounces': 1,
    'full_sequence_started': False,
    'red_version_rendered': False,
}, indent=2))
print('D5_BUILD_SAVED', outp)
