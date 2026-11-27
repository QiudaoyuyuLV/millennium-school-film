"""D9: bold near-foreground shafts + glance-readable wear. Input must be ARI8_surface_d3.blend."""
import bpy, math, json, sys, argparse, time
from pathlib import Path
from mathutils import Vector

R = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument('--diag'); p.add_argument('--medium'); p.add_argument('--hero'); p.add_argument('--save')
p.add_argument('--density', type=float, default=0.032)
p.add_argument('--aniso', type=float, default=0.72)
p.add_argument('--sun', type=float, default=42.0)
p.add_argument('--sky', type=float, default=0.006)
p.add_argument('--exposure', type=float, default=-0.40)
p.add_argument('--elev', type=float, default=20.0)
p.add_argument('--azim', type=float, default=40.0, help='0=+X windows, 90=+Y far end')
p.add_argument('--cam', default='0.20,-5.80,1.80')
p.add_argument('--view', default='0.29,0.93,0.22')
p.add_argument('--lens', type=float, default=40)
p.add_argument('--look', default='AgX - High Contrast')
p.add_argument('--albedo', type=float, default=0.55)
p.add_argument('--dust_scale', type=float, default=0.20)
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

def mesh(name, verts, faces, ma, uvs=None):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(ma)
    if uvs is not None:
        me.uv_layers.new(name='UVMap')
        for i,uv in enumerate(uvs):
            me.uv_layers.active.data[i].uv=uv
    else:
        me.uv_layers.new(name='UVMap')
        # default 0-1 on first face loops
        uv=me.uv_layers.active.data
        for i,u in enumerate(((0,0),(1,0),(1,1),(0,1))):
            if i<len(uv): uv[i].uv=u
    return o

def basic(name,col,rough=.8,alpha=1.0,spec=0.2):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Alpha'].default_value=alpha
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value=spec
    if alpha<1:
        m.blend_method='BLEND'
        if hasattr(m,'shadow_method'): m.shadow_method='NONE'
    return m

def load_img(fn, space='sRGB'):
    path=R/'assets'/fn
    assert path.exists(), path
    img=bpy.data.images.load(str(path)); img.pack()
    if space=='Non-Color':
        img.colorspace_settings.name='Non-Color'
    return img

SCALE=1.8  # official Poly Haven width in metres

def world_uv_quad(verts, axis_u='Y', axis_v='Z', scale=SCALE):
    # verts in order bl,br,tr,tl
    idx={'X':0,'Y':1,'Z':2}
    iu,iv=idx[axis_u],idx[axis_v]
    uvs=[]
    for v in verts:
        uvs.append((v[iu]/scale, v[iv]/scale))
    return uvs

def peel_band_mat(name, paint_col, plaster_col):
    """School paint vs exposed plaster, masked by the Poly Haven peel mask."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    p=nt.nodes['Principled BSDF']
    tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=IMG_DIFF; tex.interpolation='Smart'; tex.location=(-700,200)
    mask=nt.nodes.new('ShaderNodeTexImage'); mask.image=IMG_MASK; mask.interpolation='Smart'; mask.location=(-700,0)
    mask.image.colorspace_settings.name='Non-Color'
    rough=nt.nodes.new('ShaderNodeTexImage'); rough.image=IMG_ROUGH; rough.interpolation='Smart'; rough.location=(-700,-200)
    rough.image.colorspace_settings.name='Non-Color'
    nor=nt.nodes.new('ShaderNodeTexImage'); nor.image=IMG_NOR; nor.interpolation='Smart'; nor.location=(-700,-400)
    nor.image.colorspace_settings.name='Non-Color'
    coord=nt.nodes.new('ShaderNodeTexCoord'); coord.location=(-920,0)
    # UV already set on mesh; also offer object window if needed
    for node in (tex,mask,rough,nor):
        nt.links.new(coord.outputs['UV'], node.inputs['Vector'])
    # High-contrast mix: mask white = plaster, black = tinted school paint
    paint=nt.nodes.new('ShaderNodeRGB'); paint.outputs[0].default_value=(*paint_col,1); paint.location=(-400,240)
    plas=nt.nodes.new('ShaderNodeRGB'); plas.outputs[0].default_value=(*plaster_col,1); plas.location=(-400,80)
    # Crackle from the photo stays visible on the paint, not only in the 2% raw mask.
    tint=nt.nodes.new('ShaderNodeMixRGB'); tint.blend_type='MULTIPLY'; tint.inputs['Fac'].default_value=0.55
    tint.location=(-220,240)
    nt.links.new(paint.outputs[0], tint.inputs['Color1'])
    nt.links.new(tex.outputs['Color'], tint.inputs['Color2'])
    mix_pl=nt.nodes.new('ShaderNodeMixRGB'); mix_pl.blend_type='MIX'; mix_pl.inputs['Fac'].default_value=0.7
    mix_pl.location=(-220,80)
    nt.links.new(plas.outputs[0], mix_pl.inputs['Color1'])
    nt.links.new(tex.outputs['Color'], mix_pl.inputs['Color2'])
    mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MIX'; mix.location=(-40,160)
    nt.links.new(mask.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(tint.outputs['Color'], mix.inputs['Color1'])
    nt.links.new(mix_pl.outputs['Color'], mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'], p.inputs['Base Color'])
    # Rough: peeled is rougher
    rmix=nt.nodes.new('ShaderNodeMixRGB'); rmix.blend_type='MIX'; rmix.location=(-40,-80)
    rmix.inputs['Color1'].default_value=(0.45,0.45,0.45,1)
    nt.links.new(mask.outputs['Color'], rmix.inputs['Fac'])
    nt.links.new(rough.outputs['Color'], rmix.inputs['Color2'])
    nt.links.new(rmix.outputs['Color'], p.inputs['Roughness'])
    nmap=nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value=1.2; nmap.location=(-40,-280)
    nt.links.new(nor.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], p.inputs['Normal'])
    return m

IMG_DIFF=load_img('peeling_painted_wall_diff_2k.jpg')
IMG_MASK=load_img('peeling_painted_wall_peel_mask.png','Non-Color')
IMG_ROUGH=load_img('peeling_painted_wall_rough_2k.jpg','Non-Color')
IMG_NOR=load_img('peeling_painted_wall_nor_gl_2k.jpg','Non-Color')

green=(0.20,0.34,0.24)
plaster=(0.78,0.75,0.66)
cement=(0.50,0.49,0.45)
mat_dado=peel_band_mat('D9 dado cap peeling enamel / PH peel mask', green, plaster)
mat_skirt=peel_band_mat('D9 skirting peeling enamel / PH peel mask', (0.28,0.30,0.27), cement)

def band(name, x, y0,y1, z0,z1, ma, flip_x=False):
    # quad on a wall, facing into the hall
    v=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]
    uvs=world_uv_quad(v)
    if flip_x:
        uvs=[(-u,v) for u,v in uvs]
    o=mesh(name,v,[(0,1,2,3)],ma,uvs)
    return o

# Long, tall, glance-readable peel bands on the LEFT wall (full visible run).
band('D9 left dado cap peel', -1.474, -7.2, 12.0, 0.96, 1.26, mat_dado)
band('D9 left skirting peel', -1.454, -7.2, 12.0, 0.00, 0.18, mat_skirt)
# Right / window-wall dado under the sills, also in every frame.
band('D9 right window dado peel', 1.62, -7.4, 12.0, 0.22, 0.92, mat_dado, flip_x=True)
band('D9 right skirting peel', 1.64, -7.4, 12.0, 0.00, 0.16, mat_skirt, flip_x=True)

# Lower white-wall dirt sock-line, strong and obvious.
mat_dirt=basic('D9 lower wall splash and hand dirt',(.46,.43,.38),.88)
# darker blotchy: use peel mask as dirt variation on a dirty brown
def dirt_mat():
    m=bpy.data.materials.new('D9 lower limewash dirt band'); m.use_nodes=True; nt=m.node_tree
    p=nt.nodes['Principled BSDF']
    mask=nt.nodes.new('ShaderNodeTexImage'); mask.image=IMG_MASK; mask.interpolation='Smart'
    mask.image.colorspace_settings.name='Non-Color'
    coord=nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(coord.outputs['UV'], mask.inputs['Vector'])
    clean=nt.nodes.new('ShaderNodeRGB'); clean.outputs[0].default_value=(0.62,0.60,0.54,1)
    dirty=nt.nodes.new('ShaderNodeRGB'); dirty.outputs[0].default_value=(0.32,0.30,0.26,1)
    mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MIX'; mix.inputs['Fac'].default_value=0.85
    nt.links.new(mask.outputs['Color'], mix.inputs['Fac'])
    # invert: cracks/flakes darker dirt; also lift fac so the whole band is already dirty
    inv=nt.nodes.new('ShaderNodeInvert')
    nt.links.new(mask.outputs['Color'], inv.inputs['Color'])
    # mix 0.55 of dirty base + mask
    add=nt.nodes.new('ShaderNodeMixRGB'); add.blend_type='MIX'; add.inputs['Fac'].default_value=0.7
    add.inputs['Color1'].default_value=(0.40,0.37,0.32,1)
    nt.links.new(inv.outputs['Color'], add.inputs['Fac'])
    nt.links.new(dirty.outputs[0], add.inputs['Color2'])
    nt.links.new(add.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=0.9
    return m
mat_dirt=dirt_mat()
band('D9 left wall lower dirt', -1.478, -7.2, 12.0, 1.22, 1.85, mat_dirt)

# Door / jamb hand grime: large, almost black, must read at 480.
hand=basic('D9 heavy door-handle and jamb grime',(.07,.06,.05),.75,spec=0.08)
# first door y≈-1.25, jambs ≈-1.79 and -0.71; also a more backward door if visible
mesh('D9 first-door leaf grime',[
    (-1.505,-1.70,0.70),(-1.505,-1.05,0.70),(-1.505,-1.05,1.45),(-1.505,-1.70,1.45)
],[(0,1,2,3)],hand)
mesh('D9 first-door jamb grime',[
    (-1.476,-0.86,0.55),(-1.476,-0.58,0.55),(-1.476,-0.58,1.55),(-1.476,-0.86,1.55)
],[(0,1,2,3)],hand)
# second door around y=5.15, still in a pulled-back shot
mesh('D9 second-door jamb grime',[
    (-1.476,4.95,0.55),(-1.476,5.35,0.55),(-1.476,5.35,1.50),(-1.476,4.95,1.50)
],[(0,1,2,3)],hand)

# Floor: obvious centre polish vs dusty edges.
mat_pol=basic('D9 worn centre aisle polish',(.38,.36,.32),.10,alpha=0.42,spec=0.7)
pol=mesh('D9 central walking polish',[
    (-0.50,-8.0,0.0017),(0.60,-8.0,0.0017),(0.60,16.0,0.0017),(-0.50,16.0,0.0017)
],[(0,1,2,3)],mat_pol)
pol.visible_shadow=False
mat_dust=basic('D9 heavy edge dust',(.55,.52,.45),.95,alpha=0.55,spec=0.04)
for name,x0,x1 in [('D9 left edge dust',-1.45,-1.05),('D9 right edge dust',1.15,1.55)]:
    o=mesh(name,[(x0,-8.0,0.0018),(x1,-8.0,0.0018),(x1,16.0,0.0018),(x0,16.0,0.0018)],[(0,1,2,3)],mat_dust)
    o.visible_shadow=False

# --- Lighting ---
elev=math.radians(a.elev); az=math.radians(a.azim)
travel=Vector((-math.cos(az)*math.cos(elev), -math.sin(az)*math.cos(elev), -math.sin(elev))).normalized()
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=travel.to_track_quat('-Z','Y').to_euler()
sun.data.energy=a.sun
sun.data.color=(1.0,0.88,0.72)
sun.data.angle=math.radians(0.32)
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

# Expanded volume: include pulled-back camera, near glass, air just above the floor.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.20, 4.2, 1.65))
vol=bpy.context.object
vol.name='D9 corridor dusty air / sun-only single scatter'
vol.dimensions=(3.60, 26.0, 3.40)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
vol.display_type='WIRE'
vol.data.materials.clear()
mat=bpy.data.materials.new('D9 low-frequency dusty air')
mat.use_nodes=True; nt=mat.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out=nt.nodes.new('ShaderNodeOutputMaterial'); out.location=(820,0)
pv=nt.nodes.new('ShaderNodeVolumePrincipled'); pv.location=(540,0)
alb=max(0.02,min(0.95,a.albedo))
pv.inputs['Color'].default_value=(alb, alb*0.95, alb*0.88,1)
pv.inputs['Anisotropy'].default_value=a.aniso
pv.inputs['Emission Strength'].default_value=0
pv.inputs['Density Attribute'].default_value=''  # critical: mesh has no density grid
coord=nt.nodes.new('ShaderNodeNewGeometry'); coord.location=(-720,80)
sep=nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location=(-520,200)
nt.links.new(coord.outputs['Position'], sep.inputs['Vector'])
# Y falloff: keep density through the new foreground (y -6..6), fade after mid hall.
yfall=nt.nodes.new('ShaderNodeMapRange'); yfall.clamp=True; yfall.location=(-280,320)
yfall.inputs['From Min'].default_value=6.0
yfall.inputs['From Max'].default_value=12.0
yfall.inputs['To Min'].default_value=1.0
yfall.inputs['To Max'].default_value=0.10
nt.links.new(sep.outputs['Y'], yfall.inputs['Value'])
zlo=nt.nodes.new('ShaderNodeMapRange'); zlo.clamp=True; zlo.location=(-280,140)
zlo.inputs['From Min'].default_value=0.05; zlo.inputs['From Max'].default_value=0.25
zlo.inputs['To Min'].default_value=0.0; zlo.inputs['To Max'].default_value=1.0
zhi=nt.nodes.new('ShaderNodeMapRange'); zhi.clamp=True; zhi.location=(-280,20)
zhi.inputs['From Min'].default_value=2.85; zhi.inputs['From Max'].default_value=3.25
zhi.inputs['To Min'].default_value=1.0; zhi.inputs['To Max'].default_value=0.0
nt.links.new(sep.outputs['Z'], zlo.inputs['Value'])
nt.links.new(sep.outputs['Z'], zhi.inputs['Value'])
zmul=nt.nodes.new('ShaderNodeMath'); zmul.operation='MULTIPLY'; zmul.location=(-80,80)
nt.links.new(zlo.outputs['Result'], zmul.inputs[0])
nt.links.new(zhi.outputs['Result'], zmul.inputs[1])
xmul=nt.nodes.new('ShaderNodeMapRange'); xmul.clamp=True; xmul.location=(-280,-140)
xmul.inputs['From Min'].default_value=-1.4
xmul.inputs['From Max'].default_value=1.8
xmul.inputs['To Min'].default_value=0.80
xmul.inputs['To Max'].default_value=1.15
nt.links.new(sep.outputs['X'], xmul.inputs['Value'])
noise=nt.nodes.new('ShaderNodeTexNoise'); noise.location=(-280,-300)
noise.noise_dimensions='3D'
noise.inputs['Scale'].default_value=a.dust_scale
noise.inputs['Detail'].default_value=2.0
if 'Roughness' in noise.inputs: noise.inputs['Roughness'].default_value=0.40
nt.links.new(coord.outputs['Position'], noise.inputs['Vector'])
nrng=nt.nodes.new('ShaderNodeMapRange'); nrng.clamp=True; nrng.location=(-80,-300)
nrng.inputs['From Min'].default_value=0.28
nrng.inputs['From Max'].default_value=0.70
nrng.inputs['To Min'].default_value=0.25
nrng.inputs['To Max'].default_value=1.35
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
nt.links.new(m4.outputs['Value'], pv.inputs['Density'])
nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
vol.data.materials.append(mat)

ll=bpy.data.collections.new('D9 volume receives only sun')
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

# world bounds of volume for the log
wn=[vol.matrix_world @ Vector(c) for c in vol.bound_box]
mins=[min(v[i] for v in wn) for i in range(3)]
maxs=[max(v[i] for v in wn) for i in range(3)]
inside=all(mins[i]-0.01<=cam.location[i]<=maxs[i]+0.01 for i in range(3))
print('D9_VOL', [round(v,2) for v in mins], '->', [round(v,2) for v in maxs], 'cam_inside', inside, 'angle', round(angle,1))

meta={
    'input':INPUT,'density':a.density,'aniso':a.aniso,'sun':a.sun,'sky':a.sky,
    'exposure':a.exposure,'elev':a.elev,'azim':a.azim,'dust_scale':a.dust_scale,
    'camera':list(cam.location),'view':list(view),'lens':a.lens,
    'camera_sun_angle_deg':round(angle,2),'look':s.view_settings.look,
    'world_volume_scatter': bool(getattr(vis,'scatter',None)) if vis else 'unknown',
    'volume_bounces':1,'closed_end_intended':True,'volume_light_link':'sun_only',
    'volume_albedo':[alb, alb*0.95, alb*0.88],
    'volume_world_min':[round(v,2) for v in mins],'volume_world_max':[round(v,2) for v in maxs],
    'cam_inside_volume':inside,
    'wear_texture':'Poly Haven peeling_painted_wall CC0 Dimitrios Savva 1.8m',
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
    print('D9_STILL', path.name, 'angle', round(angle,1), 's', rec['elapsed_seconds'])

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
    print('D9_SAVED', outp, 'angle', round(angle,2))

if a.diag:
    render_still(R/f'previews/{a.diag}_480x360_32spp.png',480,360,32,8,0.05,1.0,'diag')
if a.medium:
    render_still(R/f'previews/{a.medium}_800x600_64spp.png',800,600,64,16,0.03,0.8,'medium')
if a.hero:
    render_still(R/f'previews/{a.hero}_1440x1080_512spp.png',1440,1080,512,192,0.008,0.6,'hero')
