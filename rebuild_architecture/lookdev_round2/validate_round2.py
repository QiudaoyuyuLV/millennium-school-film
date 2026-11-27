"""Read-only production-preset and phase validation; this is NOT an art-quality certificate."""
import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parent;s=bpy.context.scene
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1440,1080,100)
assert s.render.fps==24 and s.frame_start==1 and s.frame_end==600
assert s.cycles.samples==1024 and s.cycles.adaptive_min_samples==256 and s.cycles.adaptive_threshold<.0031
assert s.render.image_settings.color_depth=='16'
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
walk=bpy.data.objects['POV WALK refined / same for day and red'];reveal=bpy.data.objects['POV REVEAL through real cloth gap']
assert abs(walk.location.z-1.65)<.001 and abs(reveal.location.z-1.65)<.001
sun=next(o for o in s.objects if o.type=='LIGHT');assert len([o for o in s.objects if o.type=='LIGHT'])==1
ph={}
for f in [1,168,169,397]:
 s.frame_set(f);ph[f]={'veil_hidden':bpy.data.objects['Pleated red examination drape across all windows'].hide_render,'far_screen_hidden':bpy.data.objects['Red fabric over far passage light leak'].hide_render,'sun_color':list(sun.data.color),'sun_energy':sun.data.energy,'exposure':s.view_settings.exposure,'walk_matrix':[v for row in walk.matrix_world for v in row]}
 assert ph[f]['veil_hidden']==(f<169)
assert ph[1]['sun_color']==ph[397]['sun_color'] and ph[1]['sun_energy']==ph[397]['sun_energy']
assert ph[1]['exposure']==ph[397]['exposure'] and ph[1]['walk_matrix']==ph[397]['walk_matrix']
assert bpy.data.objects['Tied canopy, physical red-filter source'].hide_render
report={'status':'PASS preset/phase/source-light checks; NOT visual approval','blend':bpy.data.filepath,'production':[1440,1080,24,600,1024,256,.003],'all_file_images_packed':True,'day_red_same_camera':True,'lights':'one constant warm-white sun, unchanged sky; no red lamps','phase':ph,'reveal_eye_height':reveal.location.z,'new_25s_camera_motion_complete':False,'full_animation_rendered':False}
(R/f'logs/{Path(bpy.data.filepath).stem}_validation.json').write_text(json.dumps(report,indent=2));print('ROUND2_VALIDATION_PASS')
