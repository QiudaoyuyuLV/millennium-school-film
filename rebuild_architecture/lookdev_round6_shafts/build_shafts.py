"""D6 shafts + restored wear, loaded from preserved D3. Default: no blend save.
--diag TAG writes one small still. --save NAME writes one packed blend only.
Never renders animation. Never overwrites existing outputs.
"""
import bpy, math, json, sys, argparse, time
from pathlib import Path
from mathutils import Vector

R = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument('--diag')
p.add_argument('--save')
a = p.parse_args(argv)
s = bpy.context.scene
assert bpy.data.filepath.endswith('ARI8_surface_d3.blend'), bpy.data.filepath
INPUT = bpy.data.filepath
s.frame_set(1)

# Production preset remains the saved state; any still overrides stay in-memory.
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
s.cycles.volume_step_rate = 0.6
s.cycles.volume_max_steps = 1024
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_depth = '16'
s.render.image_settings.color_mode = 'RGB'
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.35
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'

def principled(mat):
    return mat.node_tree.nodes.get('Principled BSDF')

def contrast_maps(mat, amount, tex_substrings):
    """Boost authored maintenance maps already in the D3 graph; do not replace them."""
    nt = mat.node_tree
    targets = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and any(k in (n.image.name if n.image else '') for k in tex_substrings)]
    for tex in targets:
        links = [l for l in nt.links if l.from_node == tex and l.from_socket.name == 'Color']
        if not links:
            continue
        dests = [(l.to_node, l.to_socket) for l in links]
        for l in links:
            nt.links.remove(l)
        bc = nt.nodes.new('ShaderNodeBrightContrast')
        bc.name = 'D6 restore wear contrast'
        bc.inputs['Contrast'].default_value = amount
        bc.inputs['Bright'].default_value = -0.04
        nt.links.new(tex.outputs['Color'], bc.inputs['Color'])
        for node, sock in dests:
            nt.links.new(bc.outputs['Color'], sock)

for mat in bpy.data.materials:
    if mat.name.startswith('D1 / metre-positioned'):
        contrast_maps(mat, 0.55, ['wall_left_color', 'wall_right_color'])
    elif mat.name.startswith('D1 / two-age'):
        contrast_maps(mat, 0.70, ['enamel_left_color', 'enamel_right_color'])

# Darker, older ceiling: less bounce fill, less new-plaster glare.
ceil = next(m for m in bpy.data.materials if m.name.startswith('D1 / older ceiling'))
nt, b = ceil.node_tree, principled(ceil)
# The ramp or mix feeding base color is darkened without deleting D3 nodes.
if b.inputs['Base Color'].links:
    src = b.inputs['Base Color'].links[0].from_socket
    nt.links.remove(b.inputs['Base Color'].links[0])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
    mix.inputs[2].default_value = (0.72, 0.74, 0.70, 1)
    nt.links.new(src, mix.inputs[1]); nt.links.new(mix.outputs[0], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.92

# Floor: stronger centre polish vs edge/traffic history already encoded in the mask.
floor_mat = next(m for m in bpy.data.materials if m.name.startswith('D1 / terrazzo'))
nt, b = floor_mat.node_tree, principled(floor_mat)
# Slightly raise the contact-mask multiply if present; otherwise leave the D3 graph.
for n in nt.nodes:
    if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD' and n.inputs[1].default_value == 0.30:
        n.inputs[1].default_value = 0.42

# Timber doors: keep readable grain in shade (already lifted in D3).
# Extra low skirting contact: a thin world-Z dirt band on the enamel only, not a global grunge.
for mat in bpy.data.materials:
    if not mat.name.startswith('D1 / two-age'):
        continue
    nt, b = mat.node_tree, principled(mat)
    if not b.inputs['Base Color'].links:
        continue
    src = b.inputs['Base Color'].links[0].from_socket
    nt.links.remove(b.inputs['Base Color'].links[0])
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    # Peak around 8cm, fades by 18cm — mop/shoe line, not mildew.
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.08
    nt.links.new(sep.outputs['Z'], sub.inputs[0])
    div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.inputs[1].default_value = 0.07
    nt.links.new(sub.outputs[0], div.inputs[0])
    absn = nt.nodes.new('ShaderNodeMath'); absn.operation = 'ABSOLUTE'
    nt.links.new(div.outputs[0], absn.inputs[0])
    pwr = nt.nodes.new('ShaderNodeMath'); pwr.operation = 'POWER'; pwr.inputs[1].default_value = 2.0
    nt.links.new(absn.outputs[0], pwr.inputs[0])
    one = nt.nodes.new('ShaderNodeMath'); one.operation = 'SUBTRACT'; one.inputs[0].default_value = 1
    nt.links.new(pwr.outputs[0], one.inputs[1])
    clamp = nt.nodes.new('ShaderNodeClamp'); clamp.inputs['Min'].default_value = 0; clamp.inputs['Max'].default_value = 0.85
    nt.links.new(one.outputs[0], clamp.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs[2].default_value = (0.48, 0.47, 0.40, 1)
    nt.links.new(clamp.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(mix.outputs[0], b.inputs['Base Color'])

# Centimetre-to-decimetre repairs on the classroom wall that D6e framed (x~-1.48, y 5→-2).
# These are placed, irregular coatings — not a global dirt overlay.
def patch_yz(name,x,y,z,w,h,ma):
    import random
    rngp=random.Random(642+int(y*10)+int(z*10))
    shape=[]
    for i,ang in enumerate([i*3.14159/4 for i in range(8)]):
        jit=0.72+0.28*rngp.random()
        shape.append((x, y+jit*(w/2)*__import__('math').cos(ang), z+jit*(h/2)*__import__('math').sin(ang)))
    me=bpy.data.meshes.new(name); me.from_pydata(shape,[], [tuple(range(8))]); me.update()
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(ma)
    return o
rep_old=bpy.data.materials.new('D6 visible older lime patch')
rep_old.use_nodes=True; b=rep_old.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.46,0.45,0.38,1); b.inputs['Roughness'].default_value=0.88
rep_green=bpy.data.materials.new('D6 visible dado touch-up')
rep_green.use_nodes=True; b=rep_green.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(0.22,0.30,0.23,1); b.inputs['Roughness'].default_value=0.55
# Upper plaster repairs, mid-tone so they survive backlight.
for y,z,w,h in [(3.15,2.25,.42,.55),(1.40,2.05,.28,.38),(-0.15,1.92,.36,.48),(2.20,2.55,.22,.26)]:
    patch_yz('D6 in-frame plaster repair',-1.492,y,z,w,h,rep_old)
# Dado maintenance at hand/mop height, next to the visible door.
for y,z,w,h in [(2.55,0.55,.38,.28),(0.85,0.38,.30,.22),(-0.40,0.62,.26,.20)]:
    patch_yz('D6 in-frame dado repair',-1.478,y,z,w,h,rep_green)

# --- Lighting: backlight shafts along the hall, dark fill ---

# Travel toward the camera from the far window side so shafts recede into / approach the lens.
travel = Vector((-0.55, 0.75, -0.36)).normalized()
sun = next(o for o in s.objects if o.type == 'LIGHT' and o.data.type == 'SUN')
sun.rotation_euler = travel.to_track_quat('-Z', 'Y').to_euler()
sun.data.energy = 15.0
sun.data.color = (1.0, 0.86, 0.68)
sun.data.angle = math.radians(0.32)
for node in s.world.node_tree.nodes:
    if node.type == 'TEX_SKY':
        node.sun_elevation = math.asin(-travel.z)
        node.sun_rotation = math.atan2(-travel.y, -travel.x)
        node.sun_disc = False
        node.air_density = 1.05
        node.dust_density = 0.25
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value = 0.055
s.view_settings.exposure = -0.32
if any('Volume' in n.bl_idname for n in s.world.node_tree.nodes):
    raise RuntimeError('World volume present; abort')

# Bounded corridor air only.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.10, 5.5, 1.66))
vol = bpy.context.object
vol.name = 'D6 corridor air volume / principled, not world fog'
vol.dimensions = (3.22, 14.0, 3.24)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
vol.display_type = 'WIRE'
vol.data.materials.clear()
mat = bpy.data.materials.new('D6 corridor dust air / forward scatter')
mat.use_nodes = True
nt = mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (560, 0)
pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.location = (280, 0)
pv.inputs['Color'].default_value = (0.98, 0.96, 0.92, 1)
pv.inputs['Anisotropy'].default_value = 0.78
pv.inputs['Emission Strength'].default_value = 0
coord = nt.nodes.new('ShaderNodeNewGeometry'); coord.location = (-560, 0)
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (-320, 40)
noise.inputs['Scale'].default_value = 0.42
noise.inputs['Detail'].default_value = 1.5
noise.inputs['Roughness'].default_value = 0.35
nt.links.new(coord.outputs['Position'], noise.inputs['Vector'])
rng = nt.nodes.new('ShaderNodeMapRange'); rng.location = (0, 40)
rng.clamp = True
rng.inputs['From Min'].default_value = 0.20
rng.inputs['From Max'].default_value = 0.80
rng.inputs['To Min'].default_value = 0.020
rng.inputs['To Max'].default_value = 0.0385
nt.links.new(noise.outputs['Fac'], rng.inputs[0])
nt.links.new(rng.outputs[0], pv.inputs['Density'])
nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
vol.data.materials.append(mat)

# First-person, in the left shadow, looking toward the sun / far window side.
cam = bpy.data.objects['POV WALK refined / same for day and red']
cam.location = (0.22, 5.00, 1.53)
view = Vector((0.18, -0.96, -0.04)).normalized()
# Keep a modest camera–sun angle for forward scatter (sun toward-camera is -travel).
cam.rotation_euler = view.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 36
cam.data.sensor_width = 36
cam.data.dof.use_dof = False
s.camera = cam
s.frame_set(1)

toward = (-travel).normalized()
angle = math.degrees(math.acos(max(-1, min(1, view.dot(toward)))))

meta = {
    'input': INPUT,
    'sun_energy': sun.data.energy,
    'sun_travel': list(travel),
    'sky_strength': 0.055,
    'exposure': -0.32,
    'camera_sun_angle_deg': round(angle, 2),
    'camera': {'location': list(cam.location), 'lens': 36, 'eye_height': cam.location.z, 'same_as_D5e': False},
    'volume': {'density_range': [0.020, 0.038], 'anisotropy': 0.78, 'world_volume': False, 'compositor_beams': False},
}

if a.save:
    outp = R / f'scene/ARI8_shafts_{a.save}.blend'
    assert not outp.exists(), outp
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(outp))
    meta['output'] = str(outp)
    (R / f'logs/build_{a.save}.json').write_text(json.dumps(meta, indent=2))
    print('D6_SAVED', outp, 'angle', angle)

if a.diag:
    out = R / f'previews/{a.diag}_800x600_96spp.png'
    assert not out.exists(), out
    s.render.use_motion_blur = False
    s.render.image_settings.color_depth = '8'
    s.render.resolution_x = 800
    s.render.resolution_y = 600
    s.cycles.samples = 96
    s.cycles.adaptive_min_samples = 32
    s.cycles.adaptive_threshold = 0.03
    s.cycles.volume_step_rate = 1.0
    s.render.filepath = str(out)
    t = time.monotonic()
    bpy.ops.render.render(write_still=True)
    (R / f'logs/{a.diag}_render.json').write_text(json.dumps({
        **meta,
        'out': str(out),
        'samples': 96,
        'elapsed_seconds': round(time.monotonic() - t, 2),
        'overrides_saved': False,
        'blend_saved': bool(a.save),
    }, indent=2))
    print('D6_DIAG', out, 'angle', round(angle, 2), 's', round(time.monotonic() - t, 1))
