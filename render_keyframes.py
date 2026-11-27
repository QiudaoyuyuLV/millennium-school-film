"""Only up to four isolated composition previews. Never saves preview settings to FINAL."""
import bpy,sys,argparse
from pathlib import Path
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--frames',nargs='+',type=int,required=True);p.add_argument('--tag',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert len(a.frames)<=4 and len(set(a.frames))==len(a.frames)
assert all(1<=f<=600 for f in a.frames)
s=bpy.context.scene;s.render.resolution_percentage=50;s.cycles.device='CPU';s.cycles.samples=64;s.cycles.adaptive_min_samples=16;s.cycles.adaptive_threshold=.035;s.render.use_motion_blur=False;s.render.image_settings.color_depth='8'
for f in a.frames:
 out=R/f'previews/{a.tag}_f{f:04d}_720x540_64spp.png'
 assert not out.exists(),f'Will not overwrite {out}'
 s.frame_set(f);s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
