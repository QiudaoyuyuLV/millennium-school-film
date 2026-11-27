"""R10 (Mark1 GPU): bright sunny shot-separated lookdev. Shaft shot / wear shot / red flip / slogan reveal.
Input must be ARI8_surface_d3.blend. Never saves over anything; never renders the sequence unless --sequence is passed."""
import bpy, math, json, sys, argparse, time
from pathlib import Path
from mathutils import Vector

R = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument('--save')
p.add_argument('--shot', default='S1', choices=['S1','S2','S3','S4','S5','S6','S6I'])
p.add_argument('--no_window_banners', action='store_true')
p.add_argument('--frames', default='', help='comma list of frames to render')
p.add_argument('--tag', default='r10')
p.add_argument('--res', default='720x540')
p.add_argument('--spp', type=int, default=128)
p.add_argument('--final', action='store_true', help='1440x1080 1024/min256/0.003 16bit MB0.35')
p.add_argument('--device', default='OPTIX')
p.add_argument('--sun_col', default='1.0,0.80,0.58')
p.add_argument('--sky_tint', default='1.0,1.0,1.0')
p.add_argument('--sequence', action='store_true')
p.add_argument('--no_volume', action='store_true')
p.add_argument('--cloth_shadow', default='0.62,0.11,0.07')
p.add_argument('--s4_exposure_end', type=float, default=0.5)
p.add_argument('--density', type=float, default=0.012)
p.add_argument('--aniso', type=float, default=0.72)
p.add_argument('--sun', type=float, default=9.0)
p.add_argument('--sky', type=float, default=0.30)
p.add_argument('--exposure', type=float, default=0.0)
p.add_argument('--elev', type=float, default=20.0)
p.add_argument('--azim', type=float, default=40.0, help='0=+X windows, 90=+Y far end')
p.add_argument('--cam', default='')
p.add_argument('--view', default='')
p.add_argument('--lens', type=float, default=0)
p.add_argument('--look', default='AgX - Medium High Contrast')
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
if a.device in ('OPTIX','CUDA'):
    cp=bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type=a.device
    cp.get_devices()
    used=[]
    for d in cp.devices:
        d.use = (d.type==a.device)
        if d.use: used.append(d.name)
    assert used, 'no GPU device'
    s.cycles.device='GPU'
    print('R10_DEVICE', a.device, used)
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


# ---------------- R10 causal wear (replaces the D9 global bands) ----------------
# Every mark has a cause: chair-backs / bags chip the dado top edge, shoes scuff the skirting,
# hands blacken the wall beside door architraves, shoulders smudge the wall just above the dado,
# feet polish the centre of the terrazzo and dust settles against the walls.
dep=bpy.context.evaluated_depsgraph_get()
def wall_segments(x_probe_dir, x_expect, z, y0, y1, tol=0.03, step=0.04):
    segs=[]; cur=None; y=y0
    while y<=y1:
        h,loc,n,i_,ob,_=s.ray_cast(dep,Vector((0,y,z)),Vector((x_probe_dir,0,0)))
        ok = h and abs(loc.x-x_expect)<tol
        if ok and cur is None: cur=y
        if not ok and cur is not None:
            if y-cur>0.3: segs.append((cur+0.01,y-step-0.01))
            cur=None
        y+=step
    if cur is not None and y1-cur>0.3: segs.append((cur+0.01,y1))
    return segs
LEFT=wall_segments(-1,-1.485,1.0,-7.6,17.4)
RIGHT=wall_segments(1,1.663,0.5,-7.6,17.4)
print('R10_WALL_SEGMENTS left',[(round(a_,2),round(b_,2)) for a_,b_ in LEFT],'right',[(round(a_,2),round(b_,2)) for a_,b_ in RIGHT])
DOOR_EDGES=[]
for (a0,b0),(a1,b1) in zip(LEFT,LEFT[1:]):
    DOOR_EDGES += [b0, a1]

def N(nt,t,loc=(0,0),**kw):
    n=nt.nodes.new(t); n.location=loc
    for k,v in kw.items(): setattr(n,k,v)
    return n
def math_(nt,op,a_,b_=None,clamp=False):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for idx,v in enumerate((a_,b_)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[idx].default_value=v
        else: nt.links.new(v,n.inputs[idx])
    return n.outputs[0]
def maprange(nt,v,fmin,fmax,tmin=0.0,tmax=1.0,smooth=True):
    n=nt.nodes.new('ShaderNodeMapRange'); n.clamp=True
    if smooth: n.interpolation_type='SMOOTHSTEP'
    n.inputs['From Min'].default_value=fmin; n.inputs['From Max'].default_value=fmax
    n.inputs['To Min'].default_value=tmin; n.inputs['To Max'].default_value=tmax
    nt.links.new(v,n.inputs['Value']); return n.outputs['Result']
def noise(nt,vec,scale,detail=4.0,rough=0.55,stretch=(1,1,1)):
    if stretch!=(1,1,1):
        mp=nt.nodes.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY'
        mp.inputs[1].default_value=stretch; nt.links.new(vec,mp.inputs[0]); vec=mp.outputs[0]
    n=nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='3D'
    n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    if 'Roughness' in n.inputs: n.inputs['Roughness'].default_value=rough
    nt.links.new(vec,n.inputs['Vector']); return n.outputs['Fac']

def overlay_material(name, build):
    """Alpha-masked decal: transparent where mask=0, so the D3 surface stays underneath."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out=N(nt,'ShaderNodeOutputMaterial',(900,0))
    geo=N(nt,'ShaderNodeNewGeometry',(-900,0))
    sep=N(nt,'ShaderNodeSeparateXYZ',(-700,0)); nt.links.new(geo.outputs['Position'],sep.inputs['Vector'])
    bsdf=N(nt,'ShaderNodeBsdfPrincipled',(400,100))
    tr=N(nt,'ShaderNodeBsdfTransparent',(400,-200))
    mix=N(nt,'ShaderNodeMixShader',(700,0))
    fac=build(nt,geo.outputs['Position'],sep,bsdf)
    nt.links.new(fac,mix.inputs['Fac']); nt.links.new(tr.outputs[0],mix.inputs[1]); nt.links.new(bsdf.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs['Surface'])
    m.blend_method='HASHED' if hasattr(m,'blend_method') else None
    return m

def door_proximity(nt,sep,width=0.28):
    # 1 next to an architrave edge, 0 beyond `width`
    acc=None
    for e in DOOR_EDGES:
        d=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',sep.outputs['Y'],e))
        p=maprange(nt,d,width,0.0)
        acc=p if acc is None else math_(nt,'MAXIMUM',acc,p)
    return acc if acc is not None else math_(nt,'MULTIPLY',sep.outputs['Y'],0.0)

def chips_build(ztop, depth):
    def b(nt,pos,sep,bsdf):
        # distance below the painted top edge (dado line or sill underside)
        below=math_(nt,'SUBTRACT',ztop,sep.outputs['Z'])
        edge=maprange(nt,below,depth,0.0)                       # 1 at edge
        n1=noise(nt,pos,26.0,6.0,0.62)
        n2=noise(nt,pos,5.0,2.0,0.5)
        chip_field=math_(nt,'ADD',math_(nt,'MULTIPLY',n1,0.75),math_(nt,'MULTIPLY',n2,0.25))
        bias=math_(nt,'ADD',math_(nt,'MULTIPLY',edge,0.36),math_(nt,'MULTIPLY',door_proximity(nt,sep,0.40),0.22))
        v=math_(nt,'ADD',chip_field,bias)
        core=maprange(nt,v,0.80,0.815)                          # exposed plaster
        rim=maprange(nt,v,0.765,0.78)                           # thin dirty paint rim around each chip
        mixc=nt.nodes.new('ShaderNodeMixRGB'); mixc.blend_type='MIX'
        mixc.inputs['Color1'].default_value=(0.10,0.12,0.095,1)   # rim: lifted dirty enamel edge
        mixc.inputs['Color2'].default_value=(0.74,0.71,0.63,1)    # lime plaster under the paint
        nt.links.new(core,mixc.inputs['Fac'])
        nt.links.new(mixc.outputs[0],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=0.92
        bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.6; bump.inputs['Distance'].default_value=0.002
        nt.links.new(core,bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
        return rim
    return b

def scuff_build(nt,pos,sep,bsdf):
    # black rubber shoe scuffs, long horizontal streaks low on the wall, denser at doors
    n=noise(nt,pos,9.0,3.0,0.6,stretch=(1.0,0.25,3.2))
    hz=maprange(nt,sep.outputs['Z'],0.42,0.06)
    dens=math_(nt,'ADD',math_(nt,'MULTIPLY',hz,0.14),math_(nt,'MULTIPLY',door_proximity(nt,sep,0.6),0.08))
    v=math_(nt,'ADD',n,dens)
    f=maprange(nt,v,0.61,0.68)
    bsdf.inputs['Base Color'].default_value=(0.035,0.03,0.028,1); bsdf.inputs['Roughness'].default_value=0.55
    return math_(nt,'MULTIPLY',f,0.85)

def lean_build(nt,pos,sep,bsdf):
    # shoulder/back smudge just above the dado line, soft and continuous, plus hand zones at doors
    above=math_(nt,'SUBTRACT',sep.outputs['Z'],1.19)
    band=math_(nt,'MULTIPLY',maprange(nt,above,0.0,0.03),maprange(nt,above,0.30,0.05))
    lowf=maprange(nt,noise(nt,pos,0.9,2.0,0.5),0.35,0.65,0.35,1.0)
    hand_z=math_(nt,'MULTIPLY',maprange(nt,sep.outputs['Z'],0.75,1.0),maprange(nt,sep.outputs['Z'],1.75,1.40))
    hand=math_(nt,'MULTIPLY',door_proximity(nt,sep,0.32),hand_z)
    hand_n=maprange(nt,noise(nt,pos,7.0,4.0,0.6),0.3,0.7,0.55,1.0)
    a1=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',band,lowf),0.24)
    a2=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',hand,hand_n),0.80)
    bsdf.inputs['Base Color'].default_value=(0.20,0.17,0.13,1); bsdf.inputs['Roughness'].default_value=0.62
    return math_(nt,'MAXIMUM',a1,a2,clamp=True)

def floor_polish_build(nt,pos,sep,bsdf):
    cx=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',sep.outputs['X'],0.05))
    path=maprange(nt,cx,0.62,0.18)
    n=maprange(nt,noise(nt,pos,1.6,3.0,0.5,stretch=(1,0.35,1)),0.3,0.7,0.6,1.0)
    bsdf.inputs['Base Color'].default_value=(0.30,0.28,0.25,1); bsdf.inputs['Roughness'].default_value=0.06
    if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value=0.8
    return math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',path,n),0.55)

def floor_dust_build(nt,pos,sep,bsdf):
    dl=math_(nt,'SUBTRACT',sep.outputs['X'],-1.485)
    dr=math_(nt,'SUBTRACT',1.545,sep.outputs['X'])
    d=math_(nt,'MINIMUM',dl,dr)
    edge=maprange(nt,d,0.42,0.0)
    corner=maprange(nt,d,0.07,0.0)
    n=maprange(nt,noise(nt,pos,3.5,5.0,0.62),0.30,0.70,0.45,1.0)
    bsdf.inputs['Base Color'].default_value=(0.56,0.53,0.47,1); bsdf.inputs['Roughness'].default_value=0.97
    if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value=0.05
    return math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',edge,n),0.62),math_(nt,'MULTIPLY',corner,0.85),clamp=True)

mat_chip_left=overlay_material('R10 dado top-edge chips (chair backs, bags)',chips_build(1.19,0.10))
mat_chip_right=overlay_material('R10 window apron chips under sill',chips_build(0.93,0.08))
mat_scuff=overlay_material('R10 shoe scuffs on lower dado',scuff_build)
mat_lean=overlay_material('R10 shoulder smudge + door hand grime',lean_build)
mat_pol=overlay_material('R10 terrazzo centre path polish',floor_polish_build)
mat_dust=overlay_material('R10 wall-edge dust',floor_dust_build)

def quad_x(name,x,y0,y1,z0,z1,ma,face_pos=True):
    v=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)] if face_pos else [(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)]
    o=mesh(name,v,[(0,1,2,3)],ma); o.visible_shadow=False
    if hasattr(o,'cycles_visibility'): pass
    return o
for k,(y0,y1) in enumerate(LEFT):
    quad_x(f'R10 left chips {k}',-1.481,y0,y1,1.02,1.195,mat_chip_left)
    quad_x(f'R10 left scuffs {k}',-1.480,y0,y1,0.02,0.50,mat_scuff)
    quad_x(f'R10 left smudge {k}',-1.479,y0,y1,0.70,1.80,mat_lean)
for k,(y0,y1) in enumerate(RIGHT):
    quad_x(f'R10 right apron chips {k}',1.658,y0,y1,0.70,0.93,mat_chip_right,face_pos=False)
    quad_x(f'R10 right scuffs {k}',1.659,y0,y1,0.02,0.45,mat_scuff,face_pos=False)
for nm,ma,z in [('R10 floor polish',mat_pol,0.0052),('R10 floor dust',mat_dust,0.0056)]:
    o=mesh(nm,[(-1.48,-8.0,z),(1.54,-8.0,z),(1.54,17.6,z),(-1.48,17.6,z)],[(0,1,2,3)],ma); o.visible_shadow=False

# --- Lighting ---
elev=math.radians(a.elev); az=math.radians(a.azim)
travel=Vector((-math.cos(az)*math.cos(elev), -math.sin(az)*math.cos(elev), -math.sin(elev))).normalized()
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=travel.to_track_quat('-Z','Y').to_euler()
sun.data.energy=a.sun
sun.data.color=tuple(float(x) for x in a.sun_col.split(','))
sun.data.angle=math.radians(0.32)
if hasattr(sun,'cycles_visibility'):
    sun.cycles_visibility.scatter=True
for node in s.world.node_tree.nodes:
    if node.type=='TEX_SKY':
        node.sun_elevation=math.asin(max(-1,min(1,-travel.z)))
        node.sun_rotation=math.atan2(-travel.y,-travel.x)
        node.sun_disc=False
        node.air_density=1.0; node.dust_density=0.2
bg=s.world.node_tree.nodes['Background']
bg.inputs['Strength'].default_value=a.sky
tint=tuple(float(x) for x in a.sky_tint.split(','))
if tint!=(1.0,1.0,1.0):
    sky=next(n for n in s.world.node_tree.nodes if n.type=='TEX_SKY')
    mixn=s.world.node_tree.nodes.new('ShaderNodeMixRGB'); mixn.blend_type='MULTIPLY'; mixn.inputs['Fac'].default_value=1.0
    mixn.inputs['Color2'].default_value=(*tint,1)
    s.world.node_tree.links.new(sky.outputs['Color'], mixn.inputs['Color1'])
    s.world.node_tree.links.new(mixn.outputs['Color'], bg.inputs['Color'])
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
pv.inputs['Color'].default_value=(alb, alb, alb*0.97,1)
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


if a.no_volume:
    vol.hide_render=True

# Red cloth: the D3 shadow-ray pass let 94-96% of red through (pure RGB red light). Heavy cotton
# transmits far less and not a spectral-pure red, so the red phase becomes deep, dark, slightly orange red.
CLOTH_SHADOW=tuple(float(x) for x in a.cloth_shadow.split(','))
n_cloth=0
for m in bpy.data.materials:
    if not m.node_tree: continue
    for nd in m.node_tree.nodes:
        if nd.bl_idname=='ShaderNodeBsdfTransparent' and nd.inputs['Color'].default_value[0]>0.9 and nd.inputs['Color'].default_value[1]<0.05:
            nd.inputs['Color'].default_value=(*CLOTH_SHADOW,1); n_cloth+=1
print('R10_CLOTH_SHADOW', n_cloth, CLOTH_SHADOW)

# ---------------- Red phase: slogan banners cover the window openings (user t683u) ----------------
def key_hide(o, hidden_before, hidden_after, frame=169):
    o.animation_data_clear()
    o.hide_render=hidden_before; o.keyframe_insert('hide_render',frame=1); o.keyframe_insert('hide_render',frame=frame-1)
    o.hide_render=hidden_after; o.keyframe_insert('hide_render',frame=frame); o.keyframe_insert('hide_render',frame=600)
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation='CONSTANT'
BANNER_INFO=[]
if not a.no_window_banners:
    drape=bpy.data.objects.get('Pleated red examination drape across all windows')
    if drape:  # replaced by the interior window banners; never rendered
        drape.animation_data_clear(); drape.hide_render=True
    # The cross-courtyard sails sat in the sun path and turned ALL sunlight red (checked by ray cast at f200).
    # With the windows covered, they are not seen; hide them so the slits between banners leak warm white sun.
    HIDDEN_SAILS=[]
    for o_ in bpy.data.objects:
        if o_.name.startswith('Weighted cross-courtyard red sail'):
            o_.animation_data_clear(); o_.hide_render=True; HIDDEN_SAILS.append(o_.name)
    print('R10_HIDDEN_SAILS', HIDDEN_SAILS)
    # find window openings along the window wall at eye height
    openings=[]; cur=None; y=-7.9
    while y<=17.6:
        h,loc,n_,i_,ob,_=s.ray_cast(dep,Vector((0,y,1.6)),Vector((1,0,0)))
        op = h and loc.x>1.70
        if op and cur is None: cur=y
        if (not op) and cur is not None:
            if y-cur>1.0: openings.append((cur,y-0.02))
            cur=None
        y+=0.02
    if cur is not None and 17.6-cur>1.0: openings.append((cur,17.6))
    print('R10_WINDOW_OPENINGS',[(round(a_,2),round(b_,2)) for a_,b_ in openings])
    FACADE_X=1.98   # exterior face of the cast window piers (ray-cast)
    import json as _json
    BJ=_json.loads((R/'assets/window_banners_v2/banners.json').read_text())
    def banner_mat(fn, name):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
        for n_ in list(nt.nodes): nt.nodes.remove(n_)
        img=bpy.data.images.load(str(R/'assets/window_banners_v2'/fn)); img.pack()
        tex=N(nt,'ShaderNodeTexImage',(-800,0)); tex.image=img; tex.interpolation='Cubic'
        uv=N(nt,'ShaderNodeTexCoord',(-1000,0)); nt.links.new(uv.outputs['UV'],tex.inputs['Vector'])
        sepc=N(nt,'ShaderNodeSeparateColor',(-600,-200)); nt.links.new(tex.outputs['Color'],sepc.inputs['Color'])
        paint=maprange(nt,sepc.outputs[1],0.08,0.40)   # G channel: painted characters
        bsdf=N(nt,'ShaderNodeBsdfPrincipled',(-300,200)); nt.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=0.88
        if 'Sheen Weight' in bsdf.inputs: bsdf.inputs['Sheen Weight'].default_value=0.35
        def mixcol(c1,c2,fac,loc):
            mc=N(nt,'ShaderNodeMixRGB',loc); mc.blend_type='MIX'
            mc.inputs['Color1'].default_value=(*c1,1); mc.inputs['Color2'].default_value=(*c2,1)
            nt.links.new(fac,mc.inputs['Fac']); return mc.outputs[0]
        trans_col=mixcol((0.50,0.030,0.022),(0.07,0.045,0.012),paint,(-300,-150))   # glow from behind: cloth bright, paint dim
        tl=N(nt,'ShaderNodeBsdfTranslucent',(-100,-100)); nt.links.new(trans_col,tl.inputs['Color'])
        surf=N(nt,'ShaderNodeMixShader',(100,100)); surf.inputs['Fac'].default_value=0.36
        nt.links.new(bsdf.outputs[0],surf.inputs[1]); nt.links.new(tl.outputs[0],surf.inputs[2])
        weave=mixcol((0.40,0.045,0.03),(0.04,0.03,0.01),paint,(-100,-300))       # light through the weave
        tr=N(nt,'ShaderNodeBsdfTransparent',(100,-250)); nt.links.new(weave,tr.inputs['Color'])
        lp=N(nt,'ShaderNodeLightPath',(100,350))
        outm=N(nt,'ShaderNodeMixShader',(320,0)); nt.links.new(lp.outputs['Is Shadow Ray'],outm.inputs['Fac'])
        nt.links.new(surf.outputs[0],outm.inputs[1]); nt.links.new(tr.outputs[0],outm.inputs[2])
        o_=N(nt,'ShaderNodeOutputMaterial',(520,0)); nt.links.new(outm.outputs[0],o_.inputs['Surface'])
        return m
    def banner_mesh(name, y0,y1,z0,z1, ma, seed, drop=0.0):
        nx,nz=48,10; verts=[]; faces=[]; uvs=[]
        rnd=__import__('random').Random(seed); ph=rnd.uniform(0,6.28); ph2=rnd.uniform(0,6.28)
        for iz in range(nz+1):
            for ix in range(nx+1):
                u=ix/nx; v=iz/nz
                y=y0+(y1-y0)*u                       # t697u: banners hang OUTSIDE; text reads correctly from the courtyard, mirrored from the corridor
                sag=0.018*math.sin(math.pi*u)*(1-v)  # bottom hem bows down and in
                z=z0+(z1-z0)*v - sag*0.8
                z-= drop*max(0.0,(0.45-u)/0.45)**1.6*v   # failed tie at the near (-Y) top corner: cloth folds down
                x=FACADE_X+0.05 + 0.012*math.sin(2*math.pi*u*3.1+ph)*(0.4+0.6*(1-v)) + 0.008*math.sin(2*math.pi*u*7.3+ph2) + sag*1.4
                verts.append((x,y,z)); uvs.append((u,v))
        for iz in range(nz):
            for ix in range(nx):
                a0=iz*(nx+1)+ix; faces.append((a0,a0+1,a0+nx+2,a0+nx+1))
        me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
        me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                me.uv_layers.active.data[li].uv=uvs[me.loops[li].vertex_index]
        for poly in me.polygons: poly.use_smooth=True
        o=bpy.data.objects.new(name,me); s.collection.objects.link(o); me.materials.append(ma)
        key_hide(o, True, False)
        return o
    for bi,(y0,y1) in enumerate(openings):
        k=(bi+7) % 8   # bay 1 (the S4 hero window) carries slogan set 0: 提高一分，干掉千人
        lo=next(b for b in BJ['banners'] if b['bay']==k and b['part']=='lo')
        up=next(b for b in BJ['banners'] if b['bay']==k and b['part']=='up')
        # 4cm side slits + 3cm slit between the two banners + slit under the window head: sun leaks white/pink
        banner_mesh(f'R10 window banner {bi} lower',y0+0.045,y1-0.045,1.22,2.06,banner_mat(lo['file'],f'R10 banner cloth {bi} lower'),bi*2)
        banner_mesh(f'R10 window banner {bi} upper',y0+0.045,y1-0.045,2.09,2.80 if bi%2 else 2.94,banner_mat(up['file'],f'R10 banner cloth {bi} upper'),bi*2+1,drop=0.38 if bi%3==2 else 0.0)
        BANNER_INFO.append({'bay':bi,'y':[round(y0,2),round(y1,2)],'lower':lo['text'],'upper':up['text']})
    print('R10_WINDOW_BANNERS', len(BANNER_INFO)*2)

# Exterior: the D3 corridor block had no roof above the ceiling plaster (z 3.47) and is seen from the courtyard in S6.
roofm=basic('R10 roof slab / exterior render',(0.62,0.60,0.55),0.9)
def box(name,x0,x1,y0,y1,z0,z1,ma):
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return mesh(name,v,f,ma)
box('R10 roof slab',-7.6,2.12,-8.4,18.2,3.48,3.70,roofm)
box('R10 roof parapet / fascia',1.98,2.16,-8.4,18.2,3.05,4.05,roofm)

# ---------------- Shot cameras (shot-separated plan, R10) ----------------
cam=bpy.data.objects['POV WALK refined / same for day and red']
rev=bpy.data.objects['POV REVEAL through real cloth gap']
rev_fwd=(rev.matrix_world.to_quaternion() @ Vector((0,0,-1))).normalized()
rev_loc=rev.matrix_world.translation.copy()
rev_lens=rev.data.lens
cam.data.sensor_width=36; cam.data.dof.use_dof=False
cam.animation_data_clear()
def smooth(t):
    t=max(0.0,min(1.0,t)); return t*t*(3-2*t)
def lerp(a_,b_,t): return a_+(b_-a_)*t
V=lambda *c: Vector(c)
SHOTS={
 # v2 (docs/R10_分镜拆分_v2.md). Same sun, same exposure in every shot.
 'S1':dict(f0=1,f1=96,p0=V(0.10,-7.00,1.66),p1=V(0.16,-4.60,1.66),v0=V(0.02,0.99,-0.06),v1=V(0.02,0.99,-0.05),lens=(35,35),gait=True),
 'S2':dict(f0=97,f1=144,p0=V(-0.45,-3.45,1.48),p1=V(-0.50,-3.20,1.46),v0=V(-0.55,0.80,-0.24),v1=V(-0.60,0.76,-0.25),lens=(32,32),gait=True),
 'S3':dict(f0=145,f1=240,p0=V(0.15,-2.55,1.62),p1=V(0.16,-2.42,1.62),v0=V(0.15,0.987,-0.04),v1=V(0.16,0.986,-0.03),lens=(32,32),gait=False),
 # S4 hero: hard cut, facing the nearest covered window, first slogan readable at once; tiny push-in only.
 'S4':dict(f0=241,f1=336,p0=V(-0.95,-3.25,1.60),p1=V(-0.70,-3.15,1.60),v0=V(1.0,0.14,0.05),v1=V(1.0,0.14,0.06),lens=(30,30),gait=False),
 # S5 escalation: same spot, head turns down the hall, window after window of slogans.
 'S5':dict(f0=337,f1=504,p0=V(-0.70,-3.15,1.60),p1=V(-0.62,-3.05,1.61),v0=V(1.0,0.14,0.06),v1=V(0.52,0.85,0.06),lens=(30,30),gait=False),
 # S6 payoff: wide, the whole corridor's windows are covered; closed end; hold to the last frame.
 'S6I':dict(f0=505,f1=600,p0=V(-0.95,-6.60,1.66),p1=V(-0.93,-6.45,1.66),v0=V(0.30,0.95,0.00),v1=V(0.30,0.95,0.01),lens=(24,24),gait=False),
 # S6 (t697u) exterior wide from the courtyard: the same banners read correctly; slow pull back.
 'S6':dict(f0=505,f1=600,p0=V(7.0,-2.6,1.55),p1=V(7.8,-2.9,1.55),v0=V(-0.93,0.34,0.10),v1=V(-0.93,0.34,0.11),lens=(24,24),gait=False),
}
def _vec(s_): return Vector(float(x) for x in s_.split(','))
if a.view:
    vv=a.view.split(';'); SHOTS[a.shot]['v0']=_vec(vv[0]); SHOTS[a.shot]['v1']=_vec(vv[-1])
if a.cam:
    cc=a.cam.split(';'); SHOTS[a.shot]['p0']=_vec(cc[0]); SHOTS[a.shot]['p1']=_vec(cc[-1])
if a.lens:
    SHOTS[a.shot]['lens']=(a.lens,a.lens)
for k,sh in SHOTS.items():
    sh['v0']=sh['v0'].normalized(); sh['v1']=sh['v1'].normalized()
def cam_at(sh,f):
    span=max(1,sh['f1']-sh['f0'])
    u=(f-sh['f0'])/span
    t_=u*0.85+smooth(u)*0.15 if sh['gait'] else smooth(u)
    loc=sh['p0'].lerp(sh['p1'],t_)
    v=sh['v0'].slerp(sh['v1'],t_)
    if sh['gait']:
        ph=(f/24.0)/0.64*2*math.pi
        loc=loc+Vector((0.006*math.sin(ph*0.5),0,0.012*abs(math.sin(ph*0.5))-0.006))
    lens=lerp(sh['lens'][0],sh['lens'][1],t_)
    return loc,v.normalized(),lens
shot=SHOTS[a.shot]
for f in range(shot['f0'],shot['f1']+1):
    loc,v,lens=cam_at(shot,f)
    cam.location=loc; cam.rotation_euler=v.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    cam.data.keyframe_insert('lens',frame=f)
for fc in list(cam.animation_data.action.fcurves)+list(cam.data.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
s.camera=cam
# v2: no exposure ride (LIT-003). Exposure is a.exposure in every shot.

frames=[int(x) for x in a.frames.split(',') if x.strip()] or [shot['f0']]
for f in frames:
    assert shot['f0']<=f<=shot['f1'], (f, a.shot)

wn=[vol.matrix_world @ Vector(c) for c in vol.bound_box]
mins=[min(v[i] for v in wn) for i in range(3)]
maxs=[max(v[i] for v in wn) for i in range(3)]

meta={
    'input':INPUT,'shot':a.shot,'shot_range':[shot['f0'],shot['f1']],'density':a.density,'aniso':a.aniso,'sun':a.sun,'sun_col':a.sun_col,
    'sky':a.sky,'sky_tint':a.sky_tint,'exposure':a.exposure,'elev':a.elev,'azim':a.azim,'dust_scale':a.dust_scale,
    'window_banners':BANNER_INFO,'look':s.view_settings.look,'cloth_shadow':a.cloth_shadow,'s4_exposure_end':a.s4_exposure_end,'device':a.device,'no_volume':a.no_volume,
    'world_volume_scatter': bool(getattr(vis,'scatter',None)) if vis else 'unknown',
    'volume_bounces':1,'volume_light_link':'sun_only','volume_albedo':[alb, alb, alb*0.97],
    'volume_world_min':[round(v,2) for v in mins],'volume_world_max':[round(v,2) for v in maxs],
    'wear_texture':'Poly Haven peeling_painted_wall CC0 Dimitrios Savva 1.8m (mask), not a Chinese-school scan',
}

def production():
    s.render.resolution_x=1440; s.render.resolution_y=1080; s.render.resolution_percentage=100
    s.cycles.samples=1024; s.cycles.adaptive_min_samples=256; s.cycles.adaptive_threshold=0.003
    s.cycles.use_adaptive_sampling=True
    s.render.use_persistent_data=True
    s.cycles.volume_step_rate=0.6
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=0.35
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.denoising_prefilter='ACCURATE'

if a.save:
    production()
    outp=R/f'scene/ARI8_r10_{a.save}.blend'
    (R/'scene').mkdir(exist_ok=True)
    assert not outp.exists(), outp
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(outp), copy=True)
    print('R10_SAVED', outp)

for f in frames:
    s.frame_set(f)
    loc=cam.matrix_world.translation; fwd=(cam.matrix_world.to_quaternion() @ Vector((0,0,-1))).normalized()
    toward=(-travel).normalized()
    angle=math.degrees(math.acos(max(-1,min(1,fwd.dot(toward)))))
    if a.final:
        production(); label='final1440_1024'
        w,h=1440,1080
    else:
        w,h=(int(x) for x in a.res.split('x'))
        s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
        s.cycles.samples=a.spp; s.cycles.adaptive_min_samples=max(16,a.spp//4); s.cycles.adaptive_threshold=0.01
        s.cycles.volume_step_rate=1.0
        s.render.image_settings.color_depth='8'; s.render.use_motion_blur=False
        s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
        label=f'lookdev{w}_{a.spp}'
    out=R/'previews'/f'{a.tag}_{a.shot}_f{f:04d}_{label}.png'
    assert not out.exists(), out
    s.render.filepath=str(out)
    t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    el=round(time.monotonic()-t,2)
    rec={**meta,'frame':f,'out':str(out),'resolution':[w,h],'samples':s.cycles.samples,'min_samples':s.cycles.adaptive_min_samples,
         'adaptive_threshold':s.cycles.adaptive_threshold,'persistent_data':s.render.use_persistent_data,'motion_blur':s.render.use_motion_blur,'color_depth':s.render.image_settings.color_depth,
         'elapsed_seconds':el,'camera':[round(x,3) for x in loc],'view':[round(x,3) for x in fwd],'lens':round(cam.data.lens,2),
         'camera_sun_angle_deg':round(angle,2),'exposure_at_frame':round(s.view_settings.exposure,3),'red_phase':f>=169,'label':label}
    (R/'logs'/f'{out.stem}.json').write_text(json.dumps(rec,indent=2))
    print('R10_FRAME', out.name, 'sec', el, 'angle', round(angle,1))
