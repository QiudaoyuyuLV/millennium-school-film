"""One isolated 1440 lookdev still from a saved production-preset scene. Never writes overrides back."""
import bpy, sys, argparse, time, json
from pathlib import Path
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser(); p.add_argument('--tag', required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
assert s.cycles.samples==1024 and s.render.resolution_x==1440 and s.render.resolution_y==1080
assert s.render.image_settings.color_depth=='16'
s.frame_set(1)
s.render.use_motion_blur=False
s.render.image_settings.color_depth='8'
s.render.resolution_percentage=100
s.render.resolution_x=1440
s.render.resolution_y=1080
s.cycles.samples=512
s.cycles.adaptive_min_samples=192
s.cycles.adaptive_threshold=0.008
s.cycles.volume_step_rate=0.6
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_prefilter='ACCURATE'
out=R/f'previews/{a.tag}_1440x1080_512spp.png'
assert not out.exists(), out
s.render.filepath=str(out)
t=time.monotonic()
bpy.ops.render.render(write_still=True)
(R/f'logs/{a.tag}_render.json').write_text(json.dumps({
    'input': bpy.data.filepath, 'out': str(out),
    'resolution':[1440,1080],'samples':512,'adaptive_min':192,'threshold':0.008,
    'volume_step_rate':0.6,'denoiser':'OPENIMAGEDENOISE',
    'elapsed_seconds':round(time.monotonic()-t,2),
    'overrides_saved':False,'animation_rendered':False,'threads':s.render.threads,
}, indent=2))
print('D6_STILL_WRITTEN', out)
