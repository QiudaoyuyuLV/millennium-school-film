"""Exactly one isolated lookdev still from a saved production-preset scene; never saves overrides."""
import bpy,sys,argparse,json,time
from pathlib import Path
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--phase',choices=['day','red','detail'],required=True);p.add_argument('--tag',required=True);p.add_argument('--diagnostic',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s=bpy.context.scene
assert s.cycles.samples==1024 and s.render.resolution_x==1440 and s.render.resolution_y==1080
s.camera=bpy.data.objects['POV LIFE detail / eye height 1.65m'] if a.phase=='detail' else bpy.data.objects['POV WALK refined / same for day and red']
s.frame_set(397 if a.phase=='red' else 1);s.render.use_motion_blur=False;s.render.image_settings.color_depth='8';s.render.resolution_percentage=100
if a.diagnostic:s.render.resolution_x=800;s.render.resolution_y=600;s.cycles.samples=96;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.025;label='800x600_96spp'
else:s.render.resolution_x=1440;s.render.resolution_y=1080;s.cycles.samples=256;s.cycles.adaptive_min_samples=64;s.cycles.adaptive_threshold=.01;label='1440x1080_256spp'
out=R/f'previews/{a.tag}_{a.phase}_{label}.png';assert not out.exists();s.render.filepath=str(out);t=time.monotonic();bpy.ops.render.render(write_still=True)
(R/f'logs/{a.tag}_{a.phase}_render.json').write_text(json.dumps({'input':bpy.data.filepath,'out':str(out),'phase':a.phase,'resolution':[s.render.resolution_x,s.render.resolution_y],'samples':s.cycles.samples,'camera':s.camera.name,'elapsed_seconds':round(time.monotonic()-t,2),'overrides_saved':False,'animation_rendered':False},indent=2))
