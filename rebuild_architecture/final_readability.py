import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(397);changed=[]
for o in s.objects:
 if o.name=='Side wing long cloth':
  o.location.y+=1.5;m=o.data.materials[0].copy();m.name='Side hero / uniformly smaller print, no glyph distortion';o.data.materials[0]=m
  for n in m.node_tree.nodes:
   if n.type=='TEX_IMAGE':n.image=bpy.data.images.load(str(R/'assets/hero_side.png'),check_existing=True)
  changed.append(o.name);continue
 if o.type=='CURVE' and (o.name.startswith('Double-fold stitched banner hem') or o.name.startswith('Tensioned banner tying cord')):
  pts=[o.matrix_world@Vector(p.co[:3]) for sp in o.data.splines for p in sp.points]
  if pts and min(v.x for v in pts)>17.7 and max(v.x for v in pts)<18.3 and max(v.y for v in pts)<13 and min(v.z for v in pts)>3.4 and max(v.z for v in pts)<5.2:
   if o.name.startswith('Tensioned'):
    for sp in o.data.splines:
     sp.points[0].co.y+=1.5
     if sp.points[1].co.y>8:sp.points[1].co.y=15.5
   else:o.location.y+=1.5
   changed.append(o.name)
 if o.name.startswith('Banner brass eyelet') or o.name.startswith('Banner anchor bolt in concrete'):
  if 17.8<o.location.x<18.2 and o.location.y<13 and 3.4<o.location.z<5.2:
   if o.name.startswith('Banner anchor'):
    if o.location.y>8:o.location.y=15.5
   else:o.location.y+=1.5
   changed.append(o.name)
assert len(changed)==15,(len(changed),changed)
s.frame_set(1);bpy.ops.file.pack_all();out=R/'scene/ARI8_architecture_a6.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out))
s.frame_set(397);s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100;s.cycles.samples=128;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.02;s.render.use_motion_blur=False;s.render.image_settings.color_depth='8'
s.render.filepath=str(R/'previews/a6_red_960x720_128spp.png');assert not Path(s.render.filepath).exists();bpy.ops.render.render(write_still=True)
(R/'logs/a6_readability.json').write_text(json.dumps({'final_blend':str(out),'same_camera':True,'print_scale_uniform':.92,'red_only_cloth_adjustment':True,'animation_rendered':False,'changed_objects':changed},indent=2))
