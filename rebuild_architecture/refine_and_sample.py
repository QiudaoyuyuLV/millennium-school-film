"""Open a3 architectural asset, lift the small ribbon above the reading line, save a4.
One isolated red-state sample only. No Mark1. No file or object deletion.
"""
import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parent;s=bpy.context.scene
ri=bpy.data.objects.get('Red ribbon genuinely anchored across courtyard');assert ri
for v in ri.data.vertices:
 t=(v.co.x-1.85)/(18.18-1.85);v.co.z+=.20+3.40*t
for o in s.objects:
 if o.name.startswith('Ribbon anchor eye'):o.location.z+=3.6 if o.location.x>10 else .2
assert s.cycles.samples==1024 and s.render.resolution_x==1440 and s.render.resolution_y==1080
assert s.render.resolution_percentage==100 and s.cycles.adaptive_min_samples==256
s.frame_set(1);out=R/'scene/ARI8_architecture_a4.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out))
# Same camera and same summer sun for day/red. Only red cloth state changes.
checks={}
for f in [168,169]:
 s.frame_set(f);o=bpy.data.objects['Tied canopy, physical red-filter source'];checks[str(f)]={'red_cloth_hidden':o.hide_render,'exposure':s.view_settings.exposure,'sun_energy':bpy.data.objects['Constant summer sunlight'].data.energy}
assert checks['168']['red_cloth_hidden'] and not checks['169']['red_cloth_hidden']
assert checks['168']['sun_energy']==checks['169']['sun_energy']
s.frame_set(397);s.render.resolution_x=960;s.render.resolution_y=720;s.cycles.samples=128;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.02;s.render.use_motion_blur=False;s.render.image_settings.color_depth='8'
s.render.filepath=str(R/'previews/a4_red_960x720_128spp.png');assert not Path(s.render.filepath).exists();bpy.ops.render.render(write_still=True)
(R/'logs/a4_validation.json').write_text(json.dumps({'status':'PASS construction settings and transition only','blend':str(out),'final_resolution':[1440,1080],'final_samples':1024,'fps':24,'frames':600,'camera_static':'one critical composition, not rebuilt 25s path','phase_checks':checks,'preview_resolution':[960,720],'preview_samples':128,'rendered_animation':False},indent=2))
