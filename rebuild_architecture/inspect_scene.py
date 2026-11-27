"""Read-only geometry + final-preset inspection. Writes a JSON report only in this project."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;s=bpy.context.scene
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1440,1080,100)
assert s.cycles.samples==1024 and s.cycles.adaptive_min_samples==256
assert s.render.image_settings.color_depth=='16' and s.render.fps==24 and s.frame_end==600
assert s.cycles.adaptive_threshold<.0031
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
raytests={}
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
for name,origin,direction in [('return_block_window_depth',(12.5,17,1.84),(0,1,0)),('side_block_window_depth',(17,3.15,5.1),(1,0,0))]:
 p=Vector(origin);v=Vector(direction);hits=[]
 for i in range(8):
  hit,loc,n,idx,obj,matrix=s.ray_cast(dg,p,v,distance=12)
  if not hit:break
  hits.append({'object':obj.name,'point':[round(a,4) for a in loc]});p=loc+v*.02
 raytests[name]=hits
# The report lists actual hits, not a visual-quality certification.
phase={}
for f in [168,169]:
 s.frame_set(f);phase[f]={'canopy_hidden':bpy.data.objects['Tied canopy, physical red-filter source'].hide_render,'sun_energy':bpy.data.objects['Constant summer sunlight'].data.energy,'exposure':s.view_settings.exposure}
assert phase[168]['canopy_hidden'] and not phase[169]['canopy_hidden']
assert phase[168]['sun_energy']==phase[169]['sun_energy'] and phase[168]['exposure']==phase[169]['exposure']
out={'status':'PASS final-preset / packed-PBR / one-frame cloth-state checks','not_visual_certification':True,'blend':bpy.data.filepath,'final':[1440,1080,24,600,1024,256,.003],'ray_hits':raytests,'phase':phase,'camera':'static 1.65m eye height; new 25s camera path NOT rebuilt','rendered_animation':False}
(R/f'logs/{Path(bpy.data.filepath).stem}_geometry.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
