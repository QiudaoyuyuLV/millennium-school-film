import bpy,json
from pathlib import Path
s=bpy.context.scene;R=Path(__file__).resolve().parent
ordinary=[o for o in s.objects if o.name.startswith(('LIFE A /','LIFE B /','LIFE C /')) and 'red fabric outside' not in o.name]
def state(o):return [list(row) for row in o.matrix_world],o.hide_render,[m.name for m in o.data.materials] if o.type=='MESH' else []
records={}
for f in [1,168,169,397]:
 s.frame_set(f);bpy.context.view_layer.update()
 records[f]={'objects':{o.name:state(o) for o in ordinary},'sun':[(o.name,o.data.energy,list(o.data.color)) for o in s.objects if o.type=='LIGHT'],'exposure':s.view_settings.look+' / '+str(s.view_settings.exposure),'camera':[list(row) for row in s.camera.matrix_world],'rear_filter_hidden':bpy.data.objects['LIFE C / red fabric outside real rear classroom window'].hide_render}
assert records[1]['objects']==records[397]['objects']
assert records[1]['sun']==records[397]['sun']
assert records[1]['camera']==records[397]['camera']
assert records[1]['exposure']==records[397]['exposure']
assert records[168]['rear_filter_hidden'] and not records[169]['rear_filter_hidden']
assert s.render.resolution_x==1440 and s.render.resolution_y==1080 and s.render.resolution_percentage==100
assert s.render.fps==24 and s.frame_start==1 and s.frame_end==600
assert s.cycles.samples==1024 and s.cycles.adaptive_min_samples==256 and abs(s.cycles.adaptive_threshold-.003)<.00001
assert s.render.image_settings.color_depth=='16' and s.render.use_motion_blur
unpacked=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file];assert not unpacked,unpacked
report={'status':'PASS settings/packing/prop invariance; NOT artistic approval','input':bpy.data.filepath,'production':{'resolution':[1440,1080],'fps':24,'frames':600,'samples':1024,'minimum':256,'adaptive_threshold':.003,'bit_depth':16},'ordinary_prop_transforms_visibility_materials_identical_day_red':True,'ordinary_objects_checked':len(ordinary),'all_images_packed':True,'sun_camera_exposure_identical_day_red':True,'rear_classroom_filter_changes_in_one_frame':True,'camera_motion_25s_completed':False,'full_sequence_started':False,'states':records}
p=R/'logs/c4_validation.json';assert not p.exists();p.write_text(json.dumps(report,ensure_ascii=False,indent=2));print('LIFE_VALIDATION_PASS',p)
