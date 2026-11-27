"""R11 (Mark1 GPU; derived from lookdev_round10/build_r10.py, which is untouched)
R10 (Mark1 GPU): bright sunny shot-separated lookdev. Shaft shot / wear shot / red flip / slogan reveal.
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
p.add_argument('--tag', default='r11')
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
p.add_argument('--density', type=float, default=0.08)
p.add_argument('--aniso', type=float, default=0.72)
p.add_argument('--sun', type=float, default=50.0)
p.add_argument('--sky', type=float, default=0.30)
p.add_argument('--exposure', type=float, default=-0.55)
p.add_argument('--elev', type=float, default=33.0)
p.add_argument('--azim', type=float, default=40.0, help='0=+X windows, 90=+Y far end')
p.add_argument('--cam', default='')
p.add_argument('--view', default='')
p.add_argument('--lens', type=float, default=0)
p.add_argument('--look', default='AgX - Medium High Contrast')
p.add_argument('--albedo', type=float, default=0.55)
p.add_argument('--dust_scale', type=float, default=0.20)
p.add_argument('--sky_cam', type=float, default=0.8, help='R11: sky strength for camera/straight-through-glass rays only')
p.add_argument('--floors', type=int, default=4)
p.add_argument('--storey', type=float, default=3.6)
p.add_argument('--fin_depth', type=float, default=0.45)
p.add_argument('--ext_fill', type=float, default=2.0, help='R11: sky-dome fill linked to exterior surfaces only')
p.add_argument('--no_fins', action='store_true')
p.add_argument('--probe', action='store_true')
p.add_argument("--shift_y", type=float, default=0.19)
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

noise_fn=noise   # R11: the volume section later rebinds `noise` to a node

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
        # R11: chips cluster where chair backs / bags / the door actually hit; long stretches stay intact.
        below=math_(nt,'SUBTRACT',ztop,sep.outputs['Z'])
        edge=maprange(nt,below,depth,0.0)
        n1=noise(nt,pos,15.0,8.0,0.66)
        n2=noise(nt,pos,4.0,2.0,0.5)
        chip_field=math_(nt,'ADD',math_(nt,'MULTIPLY',n1,0.78),math_(nt,'MULTIPLY',n2,0.22))
        clus=maprange(nt,noise(nt,pos,0.55,1.0,0.5),0.44,0.60)
        bias=math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',edge,clus),0.40),math_(nt,'MULTIPLY',door_proximity(nt,sep,0.45),0.24))
        v=math_(nt,'ADD',chip_field,bias)
        core=maprange(nt,v,0.83,0.845)          # grey cement render
        layer=maprange(nt,v,0.805,0.82)         # older cream paint layer exposed in a ring
        rim=maprange(nt,v,0.79,0.80)            # lifted dirty enamel lip
        m1=nt.nodes.new('ShaderNodeMixRGB'); m1.blend_type='MIX'
        m1.inputs['Color1'].default_value=(0.085,0.10,0.08,1); m1.inputs['Color2'].default_value=(0.70,0.69,0.58,1)
        nt.links.new(layer,m1.inputs['Fac'])
        m2=nt.nodes.new('ShaderNodeMixRGB'); m2.blend_type='MIX'
        nt.links.new(m1.outputs[0],m2.inputs['Color1']); m2.inputs['Color2'].default_value=(0.46,0.45,0.41,1)
        nt.links.new(core,m2.inputs['Fac'])
        nt.links.new(m2.outputs[0],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=0.92
        hgt=math_(nt,'ADD',math_(nt,'MULTIPLY',layer,0.5),math_(nt,'MULTIPLY',core,0.5))
        bump=nt.nodes.new('ShaderNodeBump'); bump.invert=True; bump.inputs['Strength'].default_value=0.8; bump.inputs['Distance'].default_value=0.002
        nt.links.new(hgt,bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
        return rim
    return b

def scuff_build(nt,pos,sep,bsdf):
    # R11: short black rubber dashes (5-15 cm), toe height, clustered at doors; not long brush strokes
    n=noise(nt,pos,16.0,2.0,0.5,stretch=(1.0,0.55,4.5))
    hz=math_(nt,'MULTIPLY',maprange(nt,sep.outputs['Z'],0.32,0.10),maprange(nt,sep.outputs['Z'],0.0,0.05))
    dens=math_(nt,'ADD',math_(nt,'MULTIPLY',hz,0.16),math_(nt,'MULTIPLY',door_proximity(nt,sep,0.7),0.10))
    v=math_(nt,'ADD',n,dens)
    f=maprange(nt,v,0.66,0.70)
    bsdf.inputs['Base Color'].default_value=(0.03,0.027,0.025,1); bsdf.inputs['Roughness'].default_value=0.5
    return math_(nt,'MULTIPLY',f,0.9)

def damp_base_build(nt,pos,sep,bsdf):
    # ground-floor rising damp: wavy tide line, darkened paint below, white salt bloom at the line, blistered paint
    tide=math_(nt,'ADD',0.17,math_(nt,'MULTIPLY',noise(nt,pos,1.3,3.0,0.55),0.22))
    h=math_(nt,'SUBTRACT',tide,sep.outputs['Z'])
    damp=maprange(nt,h,-0.015,0.05)
    near=maprange(nt,math_(nt,'ABSOLUTE',h),0.07,0.0)
    salt=math_(nt,'MULTIPLY',near,maprange(nt,noise(nt,pos,9.0,6.0,0.65),0.46,0.56))
    salt=math_(nt,'MAXIMUM',salt,math_(nt,'MULTIPLY',damp,maprange(nt,noise(nt,pos,30.0,6.0,0.7),0.66,0.72)))
    peel=math_(nt,'MULTIPLY',maprange(nt,h,0.02,0.07),maprange(nt,noise(nt,pos,4.0,7.0,0.65),0.56,0.59))
    c1=nt.nodes.new('ShaderNodeMixRGB'); c1.inputs['Color1'].default_value=(0.055,0.085,0.065,1); c1.inputs['Color2'].default_value=(0.80,0.79,0.72,1)
    nt.links.new(salt,c1.inputs['Fac'])
    c2=nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(c1.outputs[0],c2.inputs['Color1']); c2.inputs['Color2'].default_value=(0.40,0.39,0.35,1)
    nt.links.new(peel,c2.inputs['Fac']); nt.links.new(c2.outputs[0],bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value=0.85
    bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.7; bump.inputs['Distance'].default_value=0.003
    nt.links.new(math_(nt,'ADD',salt,math_(nt,'MULTIPLY',peel,-1.0)),bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
    return math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',damp,0.6),math_(nt,'MAXIMUM',salt,peel),clamp=True)

def lean_build(nt,pos,sep,bsdf):
    # shoulder/back smudge just above the dado line, soft and continuous, plus hand zones at doors
    above=math_(nt,'SUBTRACT',sep.outputs['Z'],1.19)
    band=math_(nt,'MULTIPLY',maprange(nt,above,0.0,0.03),maprange(nt,above,0.30,0.05))
    lowf=maprange(nt,noise(nt,pos,0.9,2.0,0.5),0.35,0.65,0.35,1.0)
    hand_z=math_(nt,'MULTIPLY',maprange(nt,sep.outputs['Z'],0.80,1.00),maprange(nt,sep.outputs['Z'],1.70,1.35))
    hand=math_(nt,'MULTIPLY',door_proximity(nt,sep,0.42),hand_z)
    hand_n=maprange(nt,noise(nt,pos,7.0,4.0,0.6),0.3,0.7,0.55,1.0)
    a1=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',band,lowf),0.34)
    a2=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',hand,hand_n),0.95)
    bsdf.inputs['Base Color'].default_value=(0.12,0.10,0.08,1); bsdf.inputs['Roughness'].default_value=0.45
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
    bsdf.inputs['Base Color'].default_value=(0.33,0.30,0.25,1); bsdf.inputs['Roughness'].default_value=0.97
    if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value=0.05
    return math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',edge,n),0.72),math_(nt,'MULTIPLY',corner,0.92),clamp=True)

mat_chip_left=overlay_material('R10 dado top-edge chips (chair backs, bags)',chips_build(1.19,0.10))
mat_chip_right=overlay_material('R10 window apron chips under sill',chips_build(0.93,0.08))
mat_scuff=overlay_material('R10 shoe scuffs on lower dado',scuff_build)
mat_lean=overlay_material('R10 shoulder smudge + door hand grime',lean_build)
mat_pol=overlay_material('R10 terrazzo centre path polish',floor_polish_build)
mat_dust=overlay_material('R10 wall-edge dust',floor_dust_build)
mat_damp=overlay_material('R11 rising damp, salt bloom, blistered paint',damp_base_build)

def patch_mat(name,col,seed):
    # R11: brushed repaint patch over old damage: fresher, glossier, slightly different green; ragged brush edge
    def b(nt,pos,sep,bsdf):
        uv=N(nt,'ShaderNodeTexCoord'); su=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'],su.inputs['Vector'])
        def edge(c,lo,hi): return math_(nt,'MULTIPLY',maprange(nt,c,lo,lo+0.06),maprange(nt,c,hi,hi-0.06))
        br=noise(nt,pos,6.0+seed,3.0,0.6,stretch=(1,0.3,6.0))
        jag=math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',br,0.5),0.18)
        u_=math_(nt,'ADD',su.outputs['X'],jag); v_=math_(nt,'ADD',su.outputs['Y'],math_(nt,'MULTIPLY',jag,0.5))
        m=math_(nt,'MULTIPLY',edge(u_,0.05,0.95),edge(v_,0.05,0.95))
        streak=maprange(nt,br,0.3,0.7,0.85,1.0)
        cm=N(nt,'ShaderNodeMixRGB'); cm.blend_type='MULTIPLY'; cm.inputs['Fac'].default_value=1.0; cm.inputs['Color1'].default_value=(*col,1)
        nt.links.new(streak,cm.inputs['Color2']); nt.links.new(cm.outputs[0],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=0.33
        return m
    return overlay_material(name,b)

def ghost_notice_mat(name,seed):
    # R11: a removed notice: cleaner unfaded rectangle, yellowed tape strips at the corners, torn paper bits
    def b(nt,pos,sep,bsdf):
        uv=N(nt,'ShaderNodeTexCoord'); su=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'],su.inputs['Vector'])
        U=su.outputs['X']; Vv=su.outputs['Y']
        inner=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',maprange(nt,U,0.06,0.075,smooth=False),maprange(nt,U,0.94,0.925,smooth=False)),
                    math_(nt,'MULTIPLY',maprange(nt,Vv,0.06,0.075,smooth=False),maprange(nt,Vv,0.94,0.925,smooth=False)))
        def corner(cu,cv):
            # a strip of tape laid ACROSS the corner (perpendicular to the diagonal), ~0.12 x 0.04 in uv
            su_=math_(nt,'SUBTRACT',U,cu); sv_=math_(nt,'SUBTRACT',Vv,cv)
            sgn=1.0 if (cu<0.5)==(cv<0.5) else -1.0
            along=math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',su_,math_(nt,'MULTIPLY',sv_,sgn)))
            across=math_(nt,'ABSOLUTE',math_(nt,'ADD',su_,math_(nt,'MULTIPLY',sv_,sgn)))
            return math_(nt,'MULTIPLY',maprange(nt,along,0.10,0.085,smooth=False),maprange(nt,across,0.035,0.025,smooth=False))
        tape=None
        for cu,cv in ((0.07,0.07),(0.93,0.07),(0.07,0.93),(0.93,0.93)):
            t_=corner(cu,cv); tape=t_ if tape is None else math_(nt,'MAXIMUM',tape,t_)
        rough=maprange(nt,noise(nt,pos,40.0+seed,4.0,0.6),0.35,0.55)
        tape=math_(nt,'MULTIPLY',tape,rough)
        cm=N(nt,'ShaderNodeMixRGB'); cm.inputs['Color1'].default_value=(0.83,0.82,0.77,1); cm.inputs['Color2'].default_value=(0.58,0.47,0.27,1)
        nt.links.new(tape,cm.inputs['Fac']); nt.links.new(cm.outputs[0],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=0.7
        return math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',inner,0.45),tape,clamp=True)
    return overlay_material(name,b)

def quad_x(name,x,y0,y1,z0,z1,ma,face_pos=True):
    v=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)] if face_pos else [(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)]
    o=mesh(name,v,[(0,1,2,3)],ma); o.visible_shadow=False
    if hasattr(o,'cycles_visibility'): pass
    return o
for k,(y0,y1) in enumerate(LEFT):
    quad_x(f'R10 left chips {k}',-1.481,y0,y1,1.02,1.195,mat_chip_left)
    quad_x(f'R10 left scuffs {k}',-1.480,y0,y1,0.02,0.50,mat_scuff)
    quad_x(f'R10 left smudge {k}',-1.479,y0,y1,0.70,1.80,mat_lean)
    quad_x(f'R11 left rising damp {k}',-1.4805,y0,y1,0.0,0.62,mat_damp)
    rr=__import__('random').Random(31+k)
    for j in range(2):
        L_=rr.uniform(0.45,0.95); yc=rr.uniform(y0+L_/2+0.1,y1-L_/2-0.1); z0_=rr.uniform(0.25,0.55); z1_=min(1.18,z0_+rr.uniform(0.30,0.60))
        if k==0 and j==0: L_,yc,z0_,z1_=0.62,-2.80,0.32,0.86     # in the S2 frame: repaint over an old kick dent
        o_=quad_x(f'R11 left repaint patch {k}.{j}',-1.4795,yc-L_/2,yc+L_/2,z0_,z1_,patch_mat(f'R11 repaint {k}.{j}',(0.085,0.21+0.02*j,0.16+0.02*(k%2)),k*2+j))
    gw=rr.uniform(0.55,0.85); gy=rr.uniform(y0+0.5,y1-gw-0.4)
    if k==0: gw,gy=0.60,-3.05      # removed class notice beside the door, in the S2 frame
    quad_x(f'R11 ghost notice {k}',-1.4793,gy,gy+gw,1.42,1.42+gw*1.3,ghost_notice_mat(f'R11 ghost notice {k}',k))
for k,(y0,y1) in enumerate(RIGHT):
    quad_x(f'R10 right apron chips {k}',1.658,y0,y1,0.70,0.93,mat_chip_right,face_pos=False)
    quad_x(f'R10 right scuffs {k}',1.659,y0,y1,0.02,0.45,mat_scuff,face_pos=False)
    quad_x(f'R11 right rising damp {k}',1.6595,y0,y1,0.0,0.62,mat_damp,face_pos=False)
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
# R11 fix 1: a believable bright midday sky for the eye, without lighting the interior with it.
# Camera rays (also straight through glass / transparent) with no diffuse or glossy bounce see sky_cam;
# all lighting paths (diffuse/glossy bounces, shadow rays to the sky) keep a.sky. Volume scatter never sees the world.
wnt=s.world.node_tree
lpw=wnt.nodes.new('ShaderNodeLightPath')
def wmath(op,x,y):
    n=wnt.nodes.new('ShaderNodeMath'); n.operation=op
    for i_,v_ in enumerate((x,y)):
        if isinstance(v_,(int,float)): n.inputs[i_].default_value=v_
        else: wnt.links.new(v_,n.inputs[i_])
    return n.outputs[0]
see=wmath('MULTIPLY',wmath('LESS_THAN',lpw.outputs['Diffuse Depth'],0.5),wmath('LESS_THAN',lpw.outputs['Glossy Depth'],0.5))
see=wmath('MULTIPLY',see,wmath('SUBTRACT',1.0,lpw.outputs['Is Shadow Ray']))
strength=wmath('ADD',wmath('MULTIPLY',see,a.sky_cam-a.sky),a.sky)
wnt.links.new(strength,bg.inputs['Strength'])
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
        bsdf=N(nt,'ShaderNodeBsdfPrincipled',(-300,200)); geob=N(nt,'ShaderNodeNewGeometry',(-600,400))
        backc=N(nt,'ShaderNodeMixRGB',(-450,350)); backc.inputs['Color1'].default_value=(0.40,0.032,0.024,1); backc.inputs['Color2'].default_value=(0.17,0.022,0.016,1)
        nt.links.new(paint,backc.inputs['Fac'])     # R11: corridor side = back of the cotton; paint soaked through reads darker red
        side=N(nt,'ShaderNodeMixRGB',(-300,350)); nt.links.new(geob.outputs['Backfacing'],side.inputs['Fac'])
        nt.links.new(tex.outputs['Color'],side.inputs['Color1']); nt.links.new(backc.outputs[0],side.inputs['Color2'])
        nt.links.new(side.outputs[0],bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value=0.88
        if 'Sheen Weight' in bsdf.inputs: bsdf.inputs['Sheen Weight'].default_value=0.35
        def mixcol(c1,c2,fac,loc):
            mc=N(nt,'ShaderNodeMixRGB',loc); mc.blend_type='MIX'
            mc.inputs['Color1'].default_value=(*c1,1); mc.inputs['Color2'].default_value=(*c2,1)
            nt.links.new(fac,mc.inputs['Fac']); return mc.outputs[0]
        trans_col=mixcol((0.42,0.022,0.016),(0.040,0.006,0.004),paint,(-300,-150))   # glow from behind: cloth bright, paint dim
        tl=N(nt,'ShaderNodeBsdfTranslucent',(-100,-100)); nt.links.new(trans_col,tl.inputs['Color'])
        surf=N(nt,'ShaderNodeMixShader',(100,100)); surf.inputs['Fac'].default_value=0.24
        nt.links.new(bsdf.outputs[0],surf.inputs[1]); nt.links.new(tl.outputs[0],surf.inputs[2])
        weave=mixcol((0.26,0.028,0.018),(0.010,0.0025,0.0015),paint,(-100,-300))       # light through the weave
        tr=N(nt,'ShaderNodeBsdfTransparent',(100,-250)); nt.links.new(weave,tr.inputs['Color'])
        lp=N(nt,'ShaderNodeLightPath',(100,350))
        outm=N(nt,'ShaderNodeMixShader',(320,0)); nt.links.new(lp.outputs['Is Shadow Ray'],outm.inputs['Fac'])
        nt.links.new(surf.outputs[0],outm.inputs[1]); nt.links.new(tr.outputs[0],outm.inputs[2])
        o_=N(nt,'ShaderNodeOutputMaterial',(520,0)); nt.links.new(outm.outputs[0],o_.inputs['Surface'])
        return m
    SIM=_json.loads((R/'assets/banner_cloth_sim.json').read_text())
    FIN=0.0 if a.no_fins else a.fin_depth
    BX=2.00+FIN+0.035            # R11: banners hang on a wire across the fin fronts (or tile face if no fins)
    HS=a.storey; NF=a.floors
    import random as _rnd
    ACC={}
    def acc(kind): return ACC.setdefault(kind,([],[]))
    def add_ring(kind,c,r=0.012,t=0.0035,seg=10,sseg=5):
        V_,F_=acc(kind); b=len(V_)
        for i in range(seg):
            th=2*math.pi*i/seg
            for j in range(sseg):
                ph=2*math.pi*j/sseg; R_=r+t*math.cos(ph)
                V_.append((c[0]+t*math.sin(ph), c[1]+R_*math.cos(th), c[2]+R_*math.sin(th)))
        for i in range(seg):
            for j in range(sseg):
                a_=b+i*sseg+j; b_=b+((i+1)%seg)*sseg+j; c_=b+((i+1)%seg)*sseg+(j+1)%sseg; d_=b+i*sseg+(j+1)%sseg
                F_.append((a_,b_,c_,d_))
    def add_rod(kind,p,q,r=0.0028,seg=5):
        V_,F_=acc(kind); b=len(V_); p=Vector(p); q=Vector(q); d=(q-p)
        if d.length<1e-5: return
        ax=d.normalized(); ref=Vector((0,0,1)) if abs(ax.z)<0.9 else Vector((1,0,0))
        u_=ax.cross(ref).normalized(); w_=ax.cross(u_)
        for e in (p,q):
            for i in range(seg):
                th=2*math.pi*i/seg; V_.append(tuple(e+(u_*math.cos(th)+w_*math.sin(th))*r))
        for i in range(seg):
            F_.append((b+i,b+(i+1)%seg,b+seg+(i+1)%seg,b+seg+i))
    def banner_mesh(name,y0,y1,z0,z1,ma,var,seed,xoff=0.0):
        Vd=SIM[var]; nx,nz=Vd['nx'],Vd['nz']; W,H=Vd['W'],Vd['H']; sy=(y1-y0)/W; sz=(z1-z0)/H
        rnd=_rnd.Random(seed); ph=[rnd.uniform(0,6.3) for _ in range(6)]
        verts=[]; faces=[]; uvs=[]
        for iz in range(nz+1):
            for ix in range(nx+1):
                i=iz*(nx+1)+ix; d=Vd['disp'][i]; u=ix/nx; v=iz/nz
                y=y0+(u*W+d[1])*sy; z=z0+v*H*sz+d[2]; x=BX+0.09+d[0]+xoff
                # irregular, hand-hemmed edges (not a ruler line): low-frequency wander + small nicks
                if iz in (0,nz):
                    z+=0.007*math.sin(u*17.0+ph[0+(iz>0)])+0.004*math.sin(u*53.0+ph[2])
                if ix in (0,nx):
                    y+=(0.006*math.sin(v*11.0+ph[3])+0.003*math.sin(v*41.0+ph[4]))*(1 if ix else -1)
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
        # brass grommets + nylon ties to the steel wire strung across the fin fronts
        wx=BX-0.01
        tops=[p_ for p_ in Vd['pins'] if p_[1]>0.5]; bots=[p_ for p_ in Vd['pins'] if p_[1]<0.5]
        for (pu,pv) in Vd['pins']:
            ix=round(pu*nx); iz=round(pv*nz); gx,gy,gz=verts[iz*(nx+1)+ix]
            gy+= 0.03 if ix==0 else (-0.03 if ix==nx else 0.0); gz+= -0.03 if pv>0.5 else 0.03
            add_ring('grommet',(gx+0.004,gy,gz))
            wz=gz+0.07 if pv>0.5 else gz-0.07
            add_rod('tie',(gx,gy,gz),(wx,gy+rnd.uniform(-0.02,0.02),wz))
            add_rod('tie',(gx+0.006,gy,gz),(gx+0.02,gy+rnd.uniform(-0.03,0.03),gz-rnd.uniform(0.06,0.13)),r=0.0024)   # loose tail
        add_rod('wire',(wx,y0-0.05,z1+0.07+0.0),(wx,y1+0.05,z1+0.07),r=0.0022)
        if bots: add_rod('wire',(wx,y0-0.05,z0-0.04),(wx,y1+0.05,z0-0.04),r=0.0022)
        return o
    MATC={}
    def bmat(entry,part):
        key=entry['file']
        if key not in MATC: MATC[key]=banner_mat(entry['file'],f"R10 banner cloth {entry['bay']} {part}")
        return MATC[key]
    for fl in range(NF):
        for bi,(y0,y1) in enumerate(openings):
            k=(bi+7+3*fl) % 8   # floor 0 bay 1 (the S4 hero window) carries slogan set 0
            lo=next(b for b in BJ['banners'] if b['bay']==k and b['part']=='lo')
            up=next(b for b in BJ['banners'] if b['bay']==k and b['part']=='up')
            lv=['lowA','lowC','lowB'][(bi+fl)%3]; uv_=['upA','upC','upA','upB'][(bi*3+fl)%4]
            if fl==0 and bi==1: lv,uv_='lowA','upA'
            zo=fl*HS
            banner_mesh(f'R10 window banner {bi} lower' if fl==0 else f'R11 F{fl+1} banner {bi} lower',y0-0.08,y1+0.08,1.22+zo,2.06+zo,bmat(lo,'lower'),lv,fl*100+bi*2)
            banner_mesh(f'R10 window banner {bi} upper' if fl==0 else f'R11 F{fl+1} banner {bi} upper',y0-0.08,y1+0.08,2.00+zo,(2.86 if bi%2 else 2.94)+zo,bmat(up,'upper'),uv_,fl*100+bi*2+1,xoff=0.035)
            # R11: plain red valance from the window head up to the slab cornice, so no sky shows above the slogans
            vm=MATC.setdefault(f'val{(bi+fl)%2}',banner_mat(f'valance_plain_{(bi+fl)%2}.png',f'R11 plain red valance {(bi+fl)%2}'))
            banner_mesh(f'R11 F{fl+1} valance {bi}',y0-0.09,y1+0.09,(2.80 if bi%2 else 2.88)+zo,3.92+zo,vm,['upA','upC'][(bi+fl)%2],fl*100+bi*2+50,xoff=0.07)
            BANNER_INFO.append({'floor':fl+1,'bay':bi,'y':[round(y0,2),round(y1,2)],'lower':lo['text'],'upper':up['text'],'cloth':[lv,uv_]})
    hw=basic('R11 brass grommet',(0.50,0.38,0.18),0.35); hw.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.0
    tiem=basic('R11 grey nylon tie cord',(0.55,0.53,0.48),0.85)
    wirem=basic('R11 galvanised wire',(0.30,0.30,0.29),0.45); wirem.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.0
    for kind,ma in (('grommet',hw),('tie',tiem),('wire',wirem)):
        V_,F_=ACC.get(kind,([],[]))
        if not V_: continue
        o=mesh(f'R11 banner {kind}s',V_,F_,ma); key_hide(o,True,False)
    print('R11_WINDOW_BANNERS', len(BANNER_INFO)*2, 'floors', a.floors)

# Exterior: the D3 corridor block had no roof above the ceiling plaster (z 3.47) and is seen from the courtyard in S6.
roofm=basic('R10 roof slab / exterior render',(0.62,0.60,0.55),0.9)
def box(name,x0,x1,y0,y1,z0,z1,ma):
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return mesh(name,v,f,ma)
# ================= R11 fix 2: the corridor is the ground floor of a 4-storey 1990s teaching block =================
HS=a.storey; NF=a.floors; FX=2.00; FIN=0.0 if a.no_fins else a.fin_depth; TOP=NF*HS; PAR=0.62
try: openings
except NameError: openings=[(-7.9,-4.7),(-4.4,-1.4),(-1.1,1.9),(2.2,5.2),(5.5,8.5),(8.8,11.8),(12.1,15.1),(15.4,17.52)]
box('R11 storey-2 floor slab over corridor',-7.6,FX,-8.4,18.2,3.48,HS,roofm)

def facade_tile_mat(name,c1,c2,mortar,tw=0.20,th=0.05):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    geo=N(nt,'ShaderNodeNewGeometry'); sp=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'],sp.inputs['Vector'])
    along=math_(nt,'ADD',sp.outputs['Y'],sp.outputs['X'])
    cmb=N(nt,'ShaderNodeCombineXYZ'); nt.links.new(along,cmb.inputs['X']); nt.links.new(sp.outputs['Z'],cmb.inputs['Y'])
    br=N(nt,'ShaderNodeTexBrick'); br.offset=0.5; br.offset_frequency=2; br.squash=1.0
    br.inputs['Scale'].default_value=1.0; br.inputs['Mortar Size'].default_value=0.0045; br.inputs['Mortar Smooth'].default_value=0.2
    br.inputs['Brick Width'].default_value=tw; br.inputs['Row Height'].default_value=th; br.inputs['Bias'].default_value=-0.3
    br.inputs['Color1'].default_value=(*c1,1); br.inputs['Color2'].default_value=(*c2,1); br.inputs['Mortar'].default_value=(*mortar,1)
    nt.links.new(cmb.outputs['Vector'],br.inputs['Vector'])
    Z=sp.outputs['Z']
    fr=math_(nt,'FRACT',math_(nt,'DIVIDE',math_(nt,'SUBTRACT',Z,1.05),HS))
    ds=math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',1.0,fr),HS)                # distance below the nearest sill line
    fall=maprange(nt,ds,1.5,0.0)
    streak=maprange(nt,noise_fn(nt,geo.outputs['Position'],2.2,5.0,0.62,stretch=(1,5.5,0.16)),0.46,0.70)
    rain=math_(nt,'MULTIPLY',fall,streak)
    topd=math_(nt,'MULTIPLY',maprange(nt,Z,TOP-2.2,TOP+0.3),maprange(nt,noise_fn(nt,geo.outputs['Position'],1.6,4.0,0.6,stretch=(1,4.0,0.2)),0.40,0.66))
    base=math_(nt,'MULTIPLY',maprange(nt,Z,0.8,0.0),maprange(nt,noise_fn(nt,geo.outputs['Position'],3.0,4.0,0.6),0.3,0.7,0.5,1.0))
    patchy=maprange(nt,noise_fn(nt,geo.outputs['Position'],0.35,3.0,0.5),0.35,0.75,0.0,0.25)
    dirt=math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',rain,0.80),math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',topd,0.75),math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',base,0.6),patchy)),clamp=True)
    cm=N(nt,'ShaderNodeMixRGB'); cm.blend_type='MIX'; nt.links.new(dirt,cm.inputs['Fac'])
    nt.links.new(br.outputs['Color'],cm.inputs['Color1']); cm.inputs['Color2'].default_value=(0.20,0.19,0.165,1)
    nt.links.new(cm.outputs[0],b.inputs['Base Color'])
    rgh=math_(nt,'ADD',math_(nt,'MULTIPLY',br.outputs['Fac'],0.65),math_(nt,'ADD',0.24,math_(nt,'MULTIPLY',dirt,0.45)),clamp=True)
    nt.links.new(rgh,b.inputs['Roughness'])
    bump=N(nt,'ShaderNodeBump'); bump.invert=True; bump.inputs['Strength'].default_value=0.5; bump.inputs['Distance'].default_value=0.003
    nt.links.new(br.outputs['Fac'],bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m
def painted_concrete_mat(name,col,streaky=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    geo=N(nt,'ShaderNodeNewGeometry'); P=geo.outputs['Position']; sp=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(P,sp.inputs['Vector'])
    st=maprange(nt,noise_fn(nt,P,2.6,5.0,0.62,stretch=(5.0,5.0,0.15)),0.45,0.75)
    blot=maprange(nt,noise_fn(nt,P,0.8,4.0,0.6),0.4,0.75)
    base=maprange(nt,sp.outputs['Z'],0.9,0.0)
    dirt=math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',st,0.55*streaky),math_(nt,'MAXIMUM',math_(nt,'MULTIPLY',blot,0.25),math_(nt,'MULTIPLY',base,0.55)),clamp=True)
    cm=N(nt,'ShaderNodeMixRGB'); nt.links.new(dirt,cm.inputs['Fac']); cm.inputs['Color1'].default_value=(*col,1); cm.inputs['Color2'].default_value=(0.24,0.23,0.20,1)
    nt.links.new(cm.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.88
    bump=N(nt,'ShaderNodeBump'); bump.inputs['Strength'].default_value=0.25; bump.inputs['Distance'].default_value=0.004
    nt.links.new(noise_fn(nt,P,60.0,6.0,0.7),bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m
tile=facade_tile_mat('R11 white strip tile facade 45x195, rain-streaked',(0.80,0.79,0.745),(0.73,0.72,0.68),(0.48,0.47,0.43))
plinth=facade_tile_mat('R11 grey granite-chip plinth tile',(0.40,0.39,0.36),(0.34,0.335,0.31),(0.26,0.25,0.23),tw=0.30,th=0.15)
finm=painted_concrete_mat('R11 painted concrete fins / cornice, weathered',(0.76,0.74,0.69))
copm=painted_concrete_mat('R11 cement coping / parapet',(0.55,0.54,0.50),1.3)
EXT=[]   # exterior surfaces that receive the sky fill
def xbox(name,x0,x1,y0,y1,z0,z1,ma):
    o=box(name,x0,x1,y0,y1,z0,z1,ma); EXT.append(o); return o
# 1) upper storeys reuse the real ground-floor window wall (steel sashes, glass, sills, hinges...) as instances
ww=bpy.data.collections.new('R11 window wall, one storey (instanced upward)')
skipp=('LIFE','R10','R11','D physical chip cutter','Two tea leaves','POV','Pleated red','Weighted cross')
nww=0
for o in list(bpy.data.objects):
    if o.type not in ('MESH','CURVE') or o.hide_render: continue
    if any(o.name.startswith(p_) for p_ in skipp): continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
    if min(xs)>1.35 and max(xs)<2.4 and max(zs)<3.6 and min(zs)>-0.2 and min(ys)>-9 and max(ys)<18.3:
        ww.objects.link(o); nww+=1
for k in range(1,NF):
    e=bpy.data.objects.new(f'R11 storey {k+1} window wall instance',None); e.instance_type='COLLECTION'; e.instance_collection=ww
    e.location=(0,0,k*HS); s.collection.objects.link(e)
print('R11_WINDOW_WALL_OBJECTS',nww)
# 2) tiled facade skin around the openings, on every storey
pier_y=[]; prev=-8.4
for (y0,y1) in openings: pier_y.append((prev,y0)); prev=y1
pier_y.append((prev,18.2))
skin_v=[]; skin_f=[]; pl_v=[]; pl_f=[]
def rect(V_,F_,y0,y1,z0,z1,x=FX):
    b=len(V_); V_ += [(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; F_.append((b,b+1,b+2,b+3))
rect(pl_v,pl_f,-8.4,18.2,-0.07,1.05)
for k in range(NF):
    zb=k*HS
    if k>0: rect(skin_v,skin_f,-8.4,18.2,zb-HS+3.05,zb+1.05)
    for (p0,p1) in pier_y: rect(skin_v,skin_f,p0,p1,zb+1.05,zb+3.05)
rect(skin_v,skin_f,-8.4,18.2,(NF-1)*HS+3.05,TOP+PAR)
EXT.append(mesh('R11 facade tile skin (4 storeys)',skin_v,skin_f,tile)); EXT.append(mesh('R11 plinth',pl_v,pl_f,plinth))
# 3) vertical concrete sun fins: on the pier centres and on the mullion lines (1990s school facade rhythm).
#    They are what slices the low sun into separate shafts inside the corridor (fix 4).
mull=sorted({round((lambda bb:(min(v.y for v in bb)+max(v.y for v in bb))/2)([o.matrix_world @ Vector(c) for c in o.bound_box]),3)
             for o in bpy.data.objects if o.name.startswith('Window structural mullion') and not o.hide_render})
fin_y=[(p0+p1)/2 for (p0,p1) in pier_y[1:-1]]+[-8.3,18.1]+list(mull)
if not a.no_fins:
    for i,yy in enumerate(sorted(fin_y)):
        xbox(f'R11 concrete sun fin {i}',FX,FX+FIN,yy-0.06,yy+0.06,-0.05,TOP+PAR+0.05,finm)
print('R11_FINS',len(fin_y) if not a.no_fins else 0,'mullions',mull)
# 4) floor-line cornices (slab edges) and window hoods
for k in range(NF):
    xbox(f'R11 slab-edge cornice {k+1}',FX,FX+0.12,-8.4,18.2,k*HS+3.30,k*HS+3.46,finm)
# 5) dark rooms behind the upper windows (seen only through banner slits)
inm=basic('R11 upper storey interior plaster (unlit)',(0.42,0.40,0.36),0.9)
for k in range(1,NF):
    box(f'R11 storey {k+1} corridor shell',-1.5,1.78,-8.4,18.2,k*HS+0.02,k*HS+3.30,inm)
# 6) end walls, roof slab, parapet, coping, guard rail
xbox('R11 end wall south',-7.6,FX,-8.62,-8.4,-0.07,TOP+PAR,tile)
xbox('R11 end wall north',-7.6,FX,18.2,18.42,-0.07,TOP+PAR,tile)
box('R11 roof slab',-7.6,FX,-8.4,18.2,TOP-0.25,TOP,roofm)
xbox('R11 parapet',FX-0.20,FX,-8.4,18.2,TOP,TOP+PAR,tile)
xbox('R11 parapet coping',FX-0.24,FX+0.06,-8.45,18.25,TOP+PAR,TOP+PAR+0.08,copm)
railm=basic('R11 guard rail, faded green paint',(0.10,0.20,0.15),0.55)
yy=-8.3
while yy<18.2:
    xbox('R11 guard rail post',FX-0.13,FX-0.09,yy-0.02,yy+0.02,TOP+PAR+0.08,TOP+PAR+0.62,railm); yy+=1.6
for zz in (TOP+PAR+0.34,TOP+PAR+0.60):
    xbox('R11 guard rail bar',FX-0.135,FX-0.085,-8.35,18.15,zz,zz+0.045,railm)
# 7) PVC rainwater downpipes with steel brackets, hopper heads and shoes
pvc=painted_concrete_mat('R11 PVC downpipe, yellowed',(0.70,0.68,0.60),0.6); pvc.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.5
brk=basic('R11 rusted pipe bracket',(0.22,0.12,0.07),0.7)
def cyl_z(name,x,y,z0,z1,r,ma,seg=16):
    V_=[];F_=[]
    for z in (z0,z1):
        for i in range(seg): th=2*math.pi*i/seg; V_.append((x+r*math.cos(th),y+r*math.sin(th),z))
    for i in range(seg): F_.append((i,(i+1)%seg,seg+(i+1)%seg,seg+i))
    F_.append(tuple(range(seg))[::-1]); F_.append(tuple(range(seg,2*seg)))
    o=mesh(name,V_,F_,ma); EXT.append(o)
    for p_ in o.data.polygons: p_.use_smooth=True
    return o
for j,(p0,p1) in enumerate(pier_y[1:-1]):
    if j%2: continue
    py=(p0+p1)/2+0.20; px=FX+0.085
    cyl_z(f'R11 downpipe {j}',px,py,0.10,TOP+0.25,0.055,pvc)
    xbox(f'R11 hopper head {j}',px-0.10,px+0.10,py-0.13,py+0.13,TOP+0.25,TOP+0.55,pvc)
    xbox(f'R11 pipe shoe {j}',px-0.06,px+0.16,py-0.06,py+0.06,0.02,0.14,pvc)
    zz=1.2
    while zz<TOP:
        xbox(f'R11 pipe bracket {j}',FX,px+0.065,py-0.07,py+0.07,zz,zz+0.035,brk); zz+=1.8
# 8) red steel rooftop slogan on a braced frame (reads from the courtyard)
fnt=bpy.data.fonts.load(str(R/'assets/NotoSansSC-Black-static.ttf'))
cu=bpy.data.curves.new('R11 rooftop slogan','FONT'); cu.body='决战高考  金榜题名'; cu.font=fnt; cu.size=2.6; cu.extrude=0.05
cu.align_x='CENTER'; cu.align_y='BOTTOM'; cu.space_character=1.05
slog=bpy.data.objects.new('R11 rooftop slogan, red painted steel',cu); s.collection.objects.link(slog)
slog.location=(FX-0.45,4.9,TOP+PAR+0.95); slog.rotation_euler=(math.radians(90),0,math.radians(90))
redm=painted_concrete_mat('R11 red painted steel letters, sun-faded',(0.52,0.035,0.025),0.5); redm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.45
cu.materials.append(redm); EXT.append(slog)
stl=basic('R11 angle-steel frame',(0.12,0.11,0.10),0.6)
for zz in (TOP+PAR+1.15,TOP+PAR+2.95):
    xbox('R11 slogan frame rail',FX-0.58,FX-0.53,-7.6,17.4,zz,zz+0.05,stl)
yy=-7.5
while yy<17.5:
    xbox('R11 slogan frame post',FX-0.58,FX-0.53,yy-0.025,yy+0.025,TOP,TOP+PAR+3.25,stl)
    add=bpy.data.objects
    yy+=1.7
# 9) stray rigging from the old cross-courtyard sails (hidden sails) is removed
for o_ in bpy.data.objects:
    if o_.name.startswith(('Sail load cable','Curtain suspension from actual pier','Catenary sail hem','Rig post diagonal brace')):
        o_.animation_data_clear(); o_.hide_render=True
# 10) exterior sky fill (light-linked to exterior surfaces only; the corridor and its dusty air never see it)
for o_ in bpy.data.objects:
    if o_.type in ('MESH','CURVE','FONT') and not o_.name.startswith(('R10 left','R10 right','R10 floor','R11 left','R11 right','D9 corridor')):
        bb=[o_.matrix_world @ Vector(c) for c in o_.bound_box]
        if min(v.x for v in bb)>FX-0.05: EXT.append(o_)
for o_ in bpy.data.objects:
    if o_.name.startswith(('R10 window banner','R11 F','R11 banner')): EXT.append(o_)  # banners incl. valances
if a.ext_fill>0:
    fc=bpy.data.collections.new('R11 exterior receives sky fill')
    for o_ in set(EXT):
        if o_.name not in fc.objects: fc.objects.link(o_)
    fl_=bpy.data.lights.new('R11 sky-dome fill (exterior only)','SUN'); fl_.energy=a.ext_fill; fl_.angle=math.radians(160); fl_.color=(0.60,0.74,1.0)
    flo=bpy.data.objects.new('R11 sky-dome fill (exterior only)',fl_); s.collection.objects.link(flo)
    flo.rotation_euler=Vector((-0.35,0.0,-0.94)).normalized().to_track_quat('-Z','Y').to_euler()
    flo.light_linking.receiver_collection=fc
    for co in fc.collection_objects: co.light_linking.link_state='INCLUDE'
    if hasattr(flo,'visible_volume_scatter'): flo.visible_volume_scatter=False
    print('R11_EXT_FILL receivers',len(fc.objects))
dep2=bpy.context.evaluated_depsgraph_get()
for yy in (-4,4.9,12):
    h_,loc_,n_,i_,ob_,_=s.ray_cast(dep2,Vector((FX+FIN+0.5,yy,1.6)),Vector((1,0,0)))
    print('R11_COURTYARD_RAY',yy,round(loc_.x,2) if h_ else None, ob_.name if h_ else None)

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
 'S6':dict(f0=505,f1=600,p0=V(16.2,3.4,1.6),p1=V(16.9,3.5,1.6),v0=V(-0.985,0.05,0.17),v1=V(-0.985,0.05,0.17),lens=(21,21),gait=False),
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
if a.shot=='S6':
    cam.data.shift_y=a.shift_y; cam.data.shift_x=0.0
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
    'r11':{'sky_cam':a.sky_cam,'floors':a.floors,'storey':a.storey,'fin_depth':(0 if a.no_fins else a.fin_depth),'ext_fill':a.ext_fill},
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

if a.probe:
    from collections import Counter
    s.frame_set(frames[0]); dg=bpy.context.evaluated_depsgraph_get()
    tosun=-travel; esc=[]; hits=Counter()
    for yy in [i*0.25 for i in range(-28,60)]:
        for zz in (0.4,1.0,1.6,2.2,2.8):
            for xx in (-1.0,0.0,1.0):
                o_=Vector((xx,yy,zz)); h_,loc_,n_,i_,ob_,_=s.ray_cast(dg,o_,tosun)
                # step through glass panes
                guard=0
                while h_ and (ob_.hide_render or any(k_ in ob_.name.lower() for k_ in ('glass','pane','dusty air'))) and guard<12:
                    h_,loc_,n_,i_,ob_,_=s.ray_cast(dg,loc_+tosun*0.002,tosun); guard+=1
                if not h_:
                    # where did it cross the window plane x=1.8 and banner plane x=2.6?
                    t1=(1.8-xx)/tosun.x; t2=(2.6-xx)/tosun.x
                    esc.append((round(yy,2),zz,xx,round((o_+tosun*t1).y,2),round((o_+tosun*t1).z,2),round((o_+tosun*t2).y,2),round((o_+tosun*t2).z,2)))
                else: hits[ob_.name.split('.')[0][:40]]+=1
    print('PROBE_ESCAPES',len(esc))
    for e in esc[:60]: print('ESC',e)
    for k,v in hits.most_common(25): print('HIT',k,v)
    raise SystemExit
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
