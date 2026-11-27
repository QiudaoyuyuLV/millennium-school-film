"""D8: keep D7l lighting/composition; countable near/mid air sheets + readable local wear.
Default does not save a blend. --diag / --medium / --hero / --save as in D7.
Input must be ARI8_surface_d3.blend. Does not stack on D5/D6/D7 blends.
"""
import bpy, math, json, sys, argparse, time
from pathlib import Path
from mathutils import Vector, Matrix

R = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument('--diag')
p.add_argument('--medium')
p.add_argument('--hero')
p.add_argument('--save')
p.add_argument('--density', type=float, default=0.014)
p.add_argument('--aniso', type=float, default=0.78)
p.add_argument('--sun', type=float, default=32.0)
p.add_argument('--sky', type=float, default=0.008)
p.add_argument('--exposure', type=float, default=-0.50)
p.add_argument('--elev', type=float, default=33.0)
p.add_argument('--azim', type=float, default=30.0, help='0=+X windows, 90=+Y far end')
p.add_argument('--cam', default='0.15,-2.40,1.55')
p.add_argument('--view', default='0.15,0.987,-0.04')
p.add_argument('--lens', type=float, default=45)
p.add_argument('--look', default='AgX - High Contrast')
p.add_argument('--albedo', type=float, default=0.50)
p.add_argument('--dust_scale', type=float, default=0.22)
p.add_argument('--nolink', action='store_true', help='disable volume light linking (debug)')
p.add_argument('--flat', action='store_true', help='use constant density, skip spatial mask')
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
s.cycles.volume_bounces=1
s.cycles.volume_step_rate=0.6; s.cycles.volume_max_steps=1024
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'
s.render.image_settings.color_mode='RGB'; s.render.use_motion_blur=True; s.render.motion_blur_shutter=0.35
s.view_settings.view_transform='AgX'
looks={item.name for item in s.view_settings.look_items} if hasattr(s.view_settings,'look_items') else set()
if a.look and (not looks or a.look in looks):
    s.view_settings.look=a.look
else:
    s.view_settings.look='AgX - Medium High Contrast'

# --- Localized, larger, readable wear (no global greying). ---
def mesh(name, verts, faces, ma):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(ma)
    return o

def basic(name,col,rough=.8):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    return m

def load_img(fn):
    path=R/'assets'/fn
    assert path.exists(), path
    img=bpy.data.images.load(str(path))
    img.pack()
    return img

def texmat(name, img, rough=0.85, hashed=True, spec=0.2):
    m=bpy.data.materials.new(name); m.use_nodes=True
    if hashed:
        m.blend_method='HASHED'
        if hasattr(m,'shadow_method'): m.shadow_method='HASHED'
    nt=m.node_tree; pbsdf=nt.nodes['Principled BSDF']
    tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=img; tex.interpolation='Smart'
    tex.location=(-280,0)
    nt.links.new(tex.outputs['Color'], pbsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], pbsdf.inputs['Alpha'])
    pbsdf.inputs['Roughness'].default_value=rough
    if 'Specular IOR Level' in pbsdf.inputs:
        pbsdf.inputs['Specular IOR Level'].default_value=spec
    return m

def wall_decal(name, y0,z0, dy,dz, ma, x=-1.478):
    # quad on the left corridor wall, facing +X
    v=[(x,y0,z0),(x,y0+dy,z0),(x,y0+dy,z0+dz),(x,y0,z0+dz)]
    o=mesh(name,v,[(0,1,2,3)],ma)
    # default cube UV is wrong; set simple unwrap
    me=o.data; me.uv_layers.new(name='UVMap')
    uv=me.uv_layers.active.data
    # one face, 4 loops
    for i,uvc in enumerate(((0,0),(1,0),(1,1),(0,1))):
        uv[i].uv=uvc
    return o

def horiz_decal(name, x0,y0,z, dx,dy, ma):
    v=[(x0,y0,z),(x0+dx,y0,z),(x0+dx,y0+dy,z),(x0,y0+dy,z)]
    o=mesh(name,v,[(0,1,2,3)],ma)
    me=o.data; me.uv_layers.new(name='UVMap')
    uv=me.uv_layers.active.data
    for i,uvc in enumerate(((0,0),(1,0),(1,1),(0,1))):
        uv[i].uv=uvc
    return o

plaster=basic('D8 chipped enamel, exposed lime plaster',(.64,.62,.54),.88)
cement=basic('D8 chipped skirting, exposed cement',(.42,.41,.38),.90)
touch_a=basic('D8 dado repaint, cooler green',(.14,.28,.22),.48)
touch_b=basic('D8 dado repaint, older yellower green',(.22,.30,.16),.58)

# Dado cap chips: long broken edge at z≈1.18, readable at 1440.
# Irregular strips, 5–8cm tall, 40–80cm long.
def cap_chip(name, y, length, z=1.16, h=0.07, jag=0.025):
    # 6-point irregular strip along Y
    y1=y+length
    zs=[z-h*0.15, z-h, z-h*0.4, z-h*0.85, z-h*0.2, z+0.02]
    ys=[y, y+length*0.18, y+length*0.4, y+length*0.62, y+length*0.82, y1]
    # bottom edge irregular, top almost at cap
    bot=[( -1.476, ys[i], z-h + ((-1)**i)*jag*0.4 ) for i in range(6)]
    top=[( -1.476, ys[i], z+0.015 + ((i%2)*0.008) ) for i in range(6)]
    verts=bot+top
    faces=[(0,1,7,6),(1,2,8,7),(2,3,9,8),(3,4,10,9),(4,5,11,10)]
    return mesh(name,verts,faces,plaster)

cap_chip('D8 dado cap flake A', 0.18, 0.72)
cap_chip('D8 dado cap flake B', 1.42, 0.58, h=0.08)
cap_chip('D8 dado cap flake C', -0.98, 0.42, h=0.06)

def skirt_chip(name, y, length, h=0.12):
    y1=y+length
    bot=[(-1.455,y,0.002),(-1.455,y1,0.002),(-1.455,y1,0.01),(-1.455,y,0.01)]
    # exposed cement rising from floor, irregular top
    verts=[
        (-1.455,y,0.002),(-1.455,y+length*0.3,0.002),(-1.455,y+length*0.65,0.002),(-1.455,y1,0.002),
        (-1.455,y,h*0.55),(-1.455,y+length*0.28,h),(-1.455,y+length*0.62,h*0.7),(-1.455,y1,h*0.4),
    ]
    faces=[(0,1,5,4),(1,2,6,5),(2,3,7,6)]
    return mesh(name,verts,faces,cement)

skirt_chip('D8 skirting cement exposure A', 0.08, 0.70)
skirt_chip('D8 skirting cement exposure B', 2.05, 0.62, h=0.11)
# Large, high-contrast chip sitting in the first sun slash on the left dado (after the first door).
plaster_hot=basic('D8 exposed lime, high contrast',(.74,.72,.64),.90)
mesh('D8 sunlit dado cap and face flake',[
    (-1.475,-0.42,0.92),(-1.475,0.18,0.90),(-1.475,0.22,1.20),
    (-1.475,0.05,1.22),(-1.475,-0.20,1.19),(-1.475,-0.42,1.08)
],[(0,1,2,3,4,5)],plaster_hot)
# A cooler, obviously later paint patch also in that sun slash.
mesh('D8 sunlit cooler green patch',[
    (-1.476,-0.08,0.42),(-1.476,0.28,0.42),(-1.476,0.28,0.70),(-1.476,-0.08,0.70)
],[(0,1,2,3)],touch_a)
skirt_chip('D8 skirting cement in first sun stripe', -0.40, 0.55, h=0.13)


# Touch-up blocks, clearly a different green, hand-sized to A4.
mesh('D8 cooler green touch-up',[
    (-1.477,0.98,0.38),(-1.477,1.36,0.38),(-1.477,1.36,0.66),(-1.477,0.98,0.66)
],[(0,1,2,3)],touch_a)
mesh('D8 yellower green touch-up',[
    (-1.477,2.28,0.34),(-1.477,2.58,0.34),(-1.477,2.58,0.56),(-1.477,2.28,0.56)
],[(0,1,2,3)],touch_b)

# Decals
mat_poster=texmat('D8 faded notice ghost', load_img('poster_ghost.png'), rough=0.90)
mat_poster2=texmat('D8 smaller notice ghost', load_img('poster_ghost_small.png'), rough=0.90)
mat_water=texmat('D8 wall water stain', load_img('water_stain.png'), rough=0.92, spec=0.08)
mat_hand=texmat('D8 door hand grime', load_img('hand_grime.png'), rough=0.70, spec=0.12)
mat_sill=texmat('D8 worn dirty sill film', load_img('sill_stain.png'), rough=0.80)
mat_glass=texmat('D8 glass dust and fingerprints', load_img('glass_smudge.png'), rough=0.35, spec=0.3)
mat_dust=texmat('D8 corner floor dust', load_img('floor_dust.png'), rough=0.95, spec=0.05)

# A2-ish poster ghost on the white wall, eye height, after the first door.
wall_decal('D8 notice ghost A2', 0.28, 1.48, 0.52, 0.74, mat_poster)
wall_decal('D8 notice ghost smaller', 2.05, 1.42, 0.38, 0.52, mat_poster2)
# Water stain down from the beam / upper wall, mid-near left wall.
wall_decal('D8 left-wall water stain', 1.52, 1.95, 0.38, 1.15, mat_water)

# Big hand dirt: first-door jamb (y≈-0.71) and door leaf around the handle.
wall_decal('D8 jamb hand dirt', -0.82, 0.72, 0.24, 0.70, mat_hand)
# Door leaf is set back; place a slightly inset plane on the visible door face.
door_hand=wall_decal('D8 door-leaf hand dirt', -1.58, 0.78, 0.30, 0.62, mat_hand, x=-1.505)

# Sill films on the two nearest inner sills (tops at z≈1.019, inner x≈1.54–1.78).
horiz_decal('D8 sill dirt near', 1.55, -2.20, 1.021, 0.22, 0.85, mat_sill)
horiz_decal('D8 sill dirt mid', 1.55, -1.10, 1.021, 0.22, 2.90, mat_sill)

# Floor: dusty edges + a slightly darker glossier walking strip. Thin, no shadow.
mat_polish=basic('D8 worn walking polish',(.46,.44,.40),.16)
mat_polish.blend_method='BLEND'
if hasattr(mat_polish,'shadow_method'): mat_polish.shadow_method='NONE'
# Lower alpha via principled
mat_polish.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=0.28
if 'Specular IOR Level' in mat_polish.node_tree.nodes['Principled BSDF'].inputs:
    mat_polish.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0.55
polish=horiz_decal('D8 central walking polish', -0.45, -3.0, 0.0016, 1.05, 14.0, mat_polish)
polish.visible_shadow=False
# Dust bands along both skirtings (left: tex u=0 at wall).
dust_l=horiz_decal('D8 left corner dust', -1.45, -3.0, 0.0018, 0.28, 14.0, mat_dust)
dust_l.visible_shadow=False
# Right edge dust: same mesh, uv flipped by rotating verts so wall is at +X
dust_r=horiz_decal('D8 right corner dust', 1.22, -3.0, 0.0018, 0.28, 14.0, mat_dust)
# flip U so the dense edge sits at the window-wall
uv=dust_r.data.uv_layers.active.data
for loop in uv:
    loop.uv[0]=1.0-loop.uv[0]
dust_r.visible_shadow=False

# Glass dirt just inside the nearest lower panes (x=1.798).
# Skip the opened pane at y 0.94:1.79 (rotated).
for i,(y0,y1) in enumerate([(-2.36,-1.48),(-1.02,-0.14),(-0.04,0.84),(2.28,3.16)]):
    o=mesh(f'D8 glass soil {i}',[
        (1.793,y0,1.08),(1.793,y1,1.08),(1.793,y1,2.24),(1.793,y0,2.24)
    ],[(0,1,2,3)],mat_glass)
    me=o.data; me.uv_layers.new(name='UVMap')
    uv=me.uv_layers.active.data
    for j,uvc in enumerate(((0,0),(1,0),(1,1),(0,1))):
        uv[j].uv=uvc
    o.visible_shadow=False

# --- Lighting: keep D7l framework. ---
elev=math.radians(a.elev); az=math.radians(a.azim)
travel=Vector((-math.cos(az)*math.cos(elev), -math.sin(az)*math.cos(elev), -math.sin(elev))).normalized()
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=travel.to_track_quat('-Z','Y').to_euler()
sun.data.energy=a.sun
sun.data.color=(1.0,0.88,0.72)
sun.data.angle=math.radians(0.32)  # slightly sharper window-cut intervals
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
vis=getattr(s.world,'cycles_visibility',None)
if vis is not None and hasattr(vis,'scatter'):
    vis.scatter=False
if any('Volume' in n.bl_idname for n in s.world.node_tree.nodes):
    raise RuntimeError('world volume present')

# Corridor volume: low-frequency dusty air, strong falloff toward the far end
# so mid-hall does not fill with a uniform haze.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.12, 4.8, 1.66))
vol=bpy.context.object
vol.name='D8 corridor dusty air / sun-only single scatter'
vol.dimensions=(3.20, 24.0, 3.22)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
vol.display_type='WIRE'
vol.data.materials.clear()
mat=bpy.data.materials.new('D8 low-frequency dusty air')
mat.use_nodes=True; nt=mat.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out=nt.nodes.new('ShaderNodeOutputMaterial'); out.location=(820,0)
pv=nt.nodes.new('ShaderNodeVolumePrincipled'); pv.location=(540,0)
alb=max(0.02,min(0.95,a.albedo))
pv.inputs['Color'].default_value=(alb, alb*0.95, alb*0.88,1)
pv.inputs['Anisotropy'].default_value=a.aniso
pv.inputs['Emission Strength'].default_value=0
# Mesh cubes have no 'density' grid; an empty attribute name is required or density stays 0.
pv.inputs['Density Attribute'].default_value=''
coord=nt.nodes.new('ShaderNodeNewGeometry'); coord.location=(-720,80)
sep=nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location=(-520,200)
nt.links.new(coord.outputs['Position'], sep.inputs['Vector'])
# Y: full density until mid hall, then drop so the far air stays clear.
yfall=nt.nodes.new('ShaderNodeMapRange'); yfall.clamp=True; yfall.location=(-280,320)
yfall.inputs['From Min'].default_value=5.0
yfall.inputs['From Max'].default_value=10.5
yfall.inputs['To Min'].default_value=1.0
yfall.inputs['To Max'].default_value=0.08
nt.links.new(sep.outputs['Y'], yfall.inputs['Value'])
# Z: a dust layer through the window mid-height, not a full-height fog slab.
zlo=nt.nodes.new('ShaderNodeMapRange'); zlo.clamp=True; zlo.location=(-280,140)
zlo.inputs['From Min'].default_value=0.05; zlo.inputs['From Max'].default_value=0.30
zlo.inputs['To Min'].default_value=0.0; zlo.inputs['To Max'].default_value=1.0
zhi=nt.nodes.new('ShaderNodeMapRange'); zhi.clamp=True; zhi.location=(-280,20)
zhi.inputs['From Min'].default_value=2.65; zhi.inputs['From Max'].default_value=3.15
zhi.inputs['To Min'].default_value=1.0; zhi.inputs['To Max'].default_value=0.0
nt.links.new(sep.outputs['Z'], zlo.inputs['Value'])
nt.links.new(sep.outputs['Z'], zhi.inputs['Value'])
zmul=nt.nodes.new('ShaderNodeMath'); zmul.operation='MULTIPLY'; zmul.location=(-80,80)
nt.links.new(zlo.outputs['Result'], zmul.inputs[0])
nt.links.new(zhi.outputs['Result'], zmul.inputs[1])
# X: a little denser toward the windows, still present at the left wall.
xmul=nt.nodes.new('ShaderNodeMapRange'); xmul.clamp=True; xmul.location=(-280,-140)
xmul.inputs['From Min'].default_value=-1.4
xmul.inputs['From Max'].default_value=1.7
xmul.inputs['To Min'].default_value=0.75
xmul.inputs['To Max'].default_value=1.15
nt.links.new(sep.outputs['X'], xmul.inputs['Value'])
# Low-frequency dust clumps; can go nearly clear between them.
noise=nt.nodes.new('ShaderNodeTexNoise'); noise.location=(-280,-300)
noise.noise_dimensions='3D'
noise.inputs['Scale'].default_value=a.dust_scale
noise.inputs['Detail'].default_value=2.0
if 'Roughness' in noise.inputs: noise.inputs['Roughness'].default_value=0.45
nt.links.new(coord.outputs['Position'], noise.inputs['Vector'])
nrng=nt.nodes.new('ShaderNodeMapRange'); nrng.clamp=True; nrng.location=(-80,-300)
nrng.inputs['From Min'].default_value=0.30
nrng.inputs['From Max'].default_value=0.72
nrng.inputs['To Min'].default_value=0.18
nrng.inputs['To Max'].default_value=1.45
nt.links.new(noise.outputs['Fac'], nrng.inputs['Value'])
m1=nt.nodes.new('ShaderNodeMath'); m1.operation='MULTIPLY'; m1.location=(120,80)
nt.links.new(yfall.outputs['Result'], m1.inputs[0])
nt.links.new(zmul.outputs['Value'], m1.inputs[1])
m2=nt.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.location=(280,40)
nt.links.new(m1.outputs['Value'], m2.inputs[0])
nt.links.new(xmul.outputs['Result'], m2.inputs[1])
m3=nt.nodes.new('ShaderNodeMath'); m3.operation='MULTIPLY'; m3.location=(280,-80)
nt.links.new(m2.outputs['Value'], m3.inputs[0])
nt.links.new(nrng.outputs['Result'], m3.inputs[1])
m4=nt.nodes.new('ShaderNodeMath'); m4.operation='MULTIPLY'; m4.location=(400,-40)
m4.inputs[1].default_value=a.density
nt.links.new(m3.outputs['Value'], m4.inputs[0])
if a.flat:
    pv.inputs['Density'].default_value=a.density
    print('D8_FLAT_DENSITY', a.density)
else:
    nt.links.new(m4.outputs['Value'], pv.inputs['Density'])
nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
vol.data.materials.append(mat)

if not a.nolink:
    ll=bpy.data.collections.new('D8 volume receives only sun')
    vol.light_linking.receiver_collection=ll
    if sun.name not in ll.objects:
        ll.objects.link(sun)
    for co in ll.collection_objects:
        co.light_linking.link_state='INCLUDE'
else:
    print('D8_NOLINK volume receives all lights')

print('D8_VOL', tuple(vol.location), tuple(vol.dimensions), 'hide_render', vol.hide_render,
      'bounds', [round(c,2) for c in vol.bound_box[0]], [round(c,2) for c in vol.bound_box[6]])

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
    'exposure':a.exposure,'elev':a.elev,'azim':a.azim,'dust_scale':a.dust_scale,
    'camera':list(cam.location),'view':list(view),'lens':a.lens,
    'camera_sun_angle_deg':round(angle,2),'look':s.view_settings.look,
    'world_volume_scatter': bool(getattr(vis,'scatter',None)) if vis else 'unknown',
    'volume_bounces':1,'closed_end_intended':True,'volume_light_link':'none' if a.nolink else 'sun_only',
    'volume_albedo':[alb, alb*0.95, alb*0.88],
    'volume_spatial':'y_falloff_after_6.5m + z_band + low-freq dust',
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
    print('D8_STILL', path.name, 'angle', round(angle,1), 's', rec['elapsed_seconds'])

if a.save:
    outp=R/f'scene/ARI8_shafts_{a.save}.blend'
    assert not outp.exists(), outp
    s.render.resolution_x=1440; s.render.resolution_y=1080
    s.cycles.samples=1024; s.cycles.adaptive_min_samples=256; s.cycles.adaptive_threshold=0.003
    s.cycles.volume_step_rate=0.6
    s.render.image_settings.color_depth='16'; s.render.use_motion_blur=True
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(outp))
    meta['output']=str(outp)
    (R/f'logs/build_{a.save}.json').write_text(json.dumps(meta,indent=2))
    print('D8_SAVED', outp, 'angle', round(angle,2))

if a.diag:
    render_still(R/f'previews/{a.diag}_480x360_32spp.png',480,360,32,8,0.05,1.0,'diag')
if a.medium:
    render_still(R/f'previews/{a.medium}_800x600_64spp.png',800,600,64,16,0.03,0.8,'medium')
if a.hero:
    render_still(R/f'previews/{a.hero}_1440x1080_512spp.png',1440,1080,512,192,0.008,0.6,'hero')
