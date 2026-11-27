import bpy,json,csv
from pathlib import Path
s=bpy.context.scene;R=Path(__file__).resolve().parent
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1440,1080,100)
assert s.render.fps==24 and s.frame_end-s.frame_start+1==600
assert s.cycles.samples==1024 and s.cycles.adaptive_min_samples==256
assert s.cycles.adaptive_threshold<.0031
assert len([o for o in s.objects if o.type=='CAMERA'])==1
filters=[o for o in s.objects if o.name.startswith('Red exam cloth canopy') or o.name.startswith('Facade slogan')]
assert len(filters)>=6
camera_rows=[]
for f in range(1,601):
 s.frame_set(f)
 assert all(o.hide_render==(f<169) for o in filters),(f,'event visibility')
 p=s.camera.location
 camera_rows.append([f,(f-1)/24,*p[:],s.camera.data.lens])
 assert -1.4<p.x<1.5 and -16<p.y<23 and 1.5<p.z<1.8,(f,p[:])
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
lights=[{'name':o.name,'color':list(o.data.color),'energy':o.data.energy} for o in s.objects if o.type=='LIGHT']
assert all(x['color']==[1.,1.,1.] for x in lights)
result={'status':'PASS','blend':bpy.data.filepath,'final_resolution':[1440,1080],'frame_count':600,'fps':24,'event':'168 clear;169 red cloth visible','camera_eye_height_range':'1.5–1.8m checked ALL 600 frames','lights':lights,'textures':'all packed','full_animation_rendered':False}
print('VALIDATION',json.dumps(result,ensure_ascii=False))
stem=Path(bpy.data.filepath).stem
with (R/f'logs/{stem}_camera_path.csv').open('w',newline='') as fh:
 w=csv.writer(fh);w.writerow(['frame','time_s','x_m','y_m','z_m','lens_mm']);w.writerows(camera_rows)
out=R/f'logs/{stem}_validation.json'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
