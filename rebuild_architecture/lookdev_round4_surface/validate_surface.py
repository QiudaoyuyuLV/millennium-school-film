import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parent
new=Path(bpy.data.filepath);old=R.parent/'lookdev_round3_life/scene/ARI8_life_c4.blend'
def camera(s):return {'matrix':[list(row) for row in s.camera.matrix_world],'lens':s.camera.data.lens,'sensor':s.camera.data.sensor_width,'dof':s.camera.data.dof.use_dof}
bpy.ops.wm.open_mainfile(filepath=str(old));a=camera(bpy.context.scene)
bpy.ops.wm.open_mainfile(filepath=str(new));s=bpy.context.scene;b=camera(s);assert a==b
assert [s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]==[1440,1080,100]
assert s.render.fps==24 and s.frame_start==1 and s.frame_end==600
assert s.cycles.samples==1024 and s.cycles.adaptive_min_samples==256 and abs(s.cycles.adaptive_threshold-.003)<.00001
assert s.render.image_settings.color_depth=='16' and s.render.use_motion_blur
assert not [i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
rep={'status':'PASS technical checks ONLY; not cinematic/art approval','saved_scene':str(new),'same_camera_transform_lens_sensor_dof_as_C4':True,'camera':b,'all_images_packed':True,'production':{'resolution':[1440,1080],'fps':24,'frames':600,'samples':1024,'minimum':256,'adaptive_threshold':.003,'bit_depth':16,'motion_blur':True,'shutter':s.render.motion_blur_shutter},'sun':[{'name':o.name,'type':o.data.type,'energy':o.data.energy,'color':list(o.data.color)} for o in s.objects if o.type=='LIGHT'],'compositor_nodes':[n.bl_idname for n in s.node_tree.nodes] if s.use_nodes else [],'day_only_lookdev':True,'red_state_revalidated':False,'new_25_second_motion_completed':False,'full_sequence_started':False}
p=R/'logs/d3_validation.json';assert not p.exists();p.write_text(json.dumps(rep,ensure_ascii=False,indent=2));print('SURFACE_VALIDATION_PASS',p)
