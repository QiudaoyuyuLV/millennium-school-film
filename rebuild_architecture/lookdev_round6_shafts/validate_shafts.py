import bpy, json
from pathlib import Path
R=Path(__file__).resolve().parent
s=bpy.context.scene
vol=bpy.data.objects['D6 corridor air volume / principled, not world fog']
mat=vol.data.materials[0]
world_has_volume=any('Volume' in n.bl_idname for n in s.world.node_tree.nodes)
comp=[n.bl_idname for n in s.node_tree.nodes] if s.use_nodes and s.node_tree else []
assert s.render.resolution_x==1440 and s.render.resolution_y==1080 and s.render.resolution_percentage==100
assert s.render.fps==24 and s.frame_start==1 and s.frame_end==600
assert s.cycles.samples==1024 and s.cycles.adaptive_min_samples==256
assert s.render.image_settings.color_depth=='16' and s.render.use_motion_blur
assert not vol.hide_render
assert mat.node_tree.nodes['Material Output'].inputs['Volume'].links
assert not mat.node_tree.nodes['Material Output'].inputs['Surface'].links
assert not world_has_volume
unpacked=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
assert not unpacked, unpacked
cam=s.camera
rep={'status':'PASS technical checks ONLY; not cinematic/art approval',
 'blend':bpy.data.filepath,
 'production':{'resolution':[1440,1080],'fps':24,'frames':600,'samples':1024,'minimum':256,'bit_depth':16,'volume_bounces':s.cycles.volume_bounces,'volume_step_rate':s.cycles.volume_step_rate},
 'volume':{'object':vol.name,'world_volume':False,'compositor_nodes':comp,'surface_shader':False},
 'camera':{'name':cam.name,'location':list(cam.location),'lens':cam.data.lens,'eye_height':cam.location.z,'dof':cam.data.dof.use_dof},
 'sun':[{'name':o.name,'energy':o.data.energy,'color':list(o.data.color)} for o in s.objects if o.type=='LIGHT'],
 'exposure':s.view_settings.exposure,
 'all_images_packed':True,'full_sequence_started':False,'red_version_rendered':False}
p=R/'logs/d6e_validation.json'; assert not p.exists(); p.write_text(json.dumps(rep,ensure_ascii=False,indent=2)); print('D6_VALIDATION_PASS',p)
