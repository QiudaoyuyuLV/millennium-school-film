import bpy,sys,argparse,time,json
from pathlib import Path
R=Path(__file__).resolve().parent;p=argparse.ArgumentParser();p.add_argument('--tag',required=True);p.add_argument('--diagnostic',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s=bpy.context.scene;assert s.cycles.samples==1024;s.frame_set(1)
s.render.use_motion_blur=False;s.render.image_settings.color_depth='8';s.render.resolution_percentage=100
if a.diagnostic:s.render.resolution_x=800;s.render.resolution_y=600;s.cycles.samples=128;s.cycles.adaptive_min_samples=32;s.cycles.adaptive_threshold=.02;label='800x600_128spp'
else:s.render.resolution_x=1440;s.render.resolution_y=1080;s.cycles.samples=256;s.cycles.adaptive_min_samples=128;s.cycles.adaptive_threshold=.006;label='1440x1080_256spp'
p=R/f'previews/{a.tag}_{label}.png';assert not p.exists();s.render.filepath=str(p);t=time.monotonic();bpy.ops.render.render(write_still=True);(R/f'logs/{a.tag}_render.json').write_text(json.dumps({'input':bpy.data.filepath,'output':str(p),'elapsed_seconds':time.monotonic()-t,'preview_overrides_saved':False,'threads':s.render.threads,'full_sequence_started':False},indent=2))
