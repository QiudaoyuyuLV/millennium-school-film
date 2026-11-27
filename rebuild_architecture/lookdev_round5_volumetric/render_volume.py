"""Exactly one isolated lookdev still. Never writes preview overrides back to the blend."""
import bpy, sys, argparse, time, json
from pathlib import Path
R = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument('--tag', required=True)
p.add_argument('--diagnostic', action='store_true')
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
s = bpy.context.scene
assert s.cycles.samples == 1024 and s.render.resolution_x == 1440 and s.render.resolution_y == 1080
assert s.cycles.adaptive_min_samples == 256
s.frame_set(1)
s.render.use_motion_blur = False
s.render.image_settings.color_depth = '8'
s.render.resolution_percentage = 100
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.cycles.denoising_prefilter = 'ACCURATE'
if a.diagnostic:
    s.render.resolution_x = 800
    s.render.resolution_y = 600
    s.cycles.samples = 128
    s.cycles.adaptive_min_samples = 48
    s.cycles.adaptive_threshold = 0.02
    s.cycles.volume_step_rate = 1.0
    label = '800x600_128spp'
else:
    # Volume needs more than the previous 256-surface budget or shafts turn into splotches.
    s.render.resolution_x = 1440
    s.render.resolution_y = 1080
    s.cycles.samples = 512
    s.cycles.adaptive_min_samples = 192
    s.cycles.adaptive_threshold = 0.008
    s.cycles.volume_step_rate = 0.6
    label = '1440x1080_512spp'
out = R / f'previews/{a.tag}_{label}.png'
assert not out.exists(), out
s.render.filepath = str(out)
t = time.monotonic()
bpy.ops.render.render(write_still=True)
(R / f'logs/{a.tag}_render.json').write_text(json.dumps({
    'input': bpy.data.filepath,
    'out': str(out),
    'resolution': [s.render.resolution_x, s.render.resolution_y],
    'samples': s.cycles.samples,
    'adaptive_min': s.cycles.adaptive_min_samples,
    'threshold': s.cycles.adaptive_threshold,
    'volume_step_rate': s.cycles.volume_step_rate,
    'denoiser': s.cycles.denoiser,
    'elapsed_seconds': round(time.monotonic() - t, 2),
    'overrides_saved': False,
    'animation_rendered': False,
    'threads': s.render.threads,
}, indent=2))
print('D5_STILL_WRITTEN', out)
