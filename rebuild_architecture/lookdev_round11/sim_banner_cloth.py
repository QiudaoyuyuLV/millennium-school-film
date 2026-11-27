"""R11: settle real cloth for the window banners (Blender cloth sim, box CPU). Exports displacement fields.
Each variant: a 2.90 m wide cotton banner tied through brass grommets; cloth grows 4-6% so the ties pull V-folds and the hem sags."""
import bpy, json, sys, math, random
from pathlib import Path
from mathutils import Vector
OUT=Path(sys.argv[sys.argv.index('--')+1])
VARIANTS={
 'lowA':dict(W=2.90,H=0.84,top=[0,0.34,0.66,1],bot=[0,1],grow=-0.05,seed=1),
 'lowB':dict(W=2.90,H=0.84,top=[0,0.5,1],bot=[1],grow=-0.06,seed=2),
 'lowC':dict(W=2.90,H=0.84,top=[0,0.25,0.5,0.75,1],bot=[0,0.5,1],grow=-0.04,seed=3),
 'upA':dict(W=2.90,H=0.80,top=[0,0.33,0.67,1],bot=[0,1],grow=-0.05,seed=4),
 'upB':dict(W=2.90,H=0.80,top=[0.3,0.67,1],bot=[0,1],grow=-0.05,seed=5),      # failed top tie at u=0: corner folds down
 'upC':dict(W=2.90,H=0.80,top=[0,0.25,0.5,0.75,1],bot=[],grow=-0.05,seed=6),  # bottom ties gone: hem hangs free
}
NX,NZ=72,21
res={}
for name,V in VARIANTS.items():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    rnd=random.Random(V['seed'])
    verts=[];faces=[]
    for iz in range(NZ+1):
        for ix in range(NX+1):
            u=ix/NX; v=iz/NZ
            verts.append((rnd.uniform(-0.002,0.002), u*V['W'], v*V['H']))
    for iz in range(NZ):
        for ix in range(NX):
            a=iz*(NX+1)+ix; faces.append((a,a+1,a+NX+2,a+NX+1))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    vg=ob.vertex_groups.new(name='pin')
    pins=[]
    for u in V['top']:
        ix=round(u*NX); pins.append((ix,NZ))
    for u in V['bot']:
        ix=round(u*NX); pins.append((ix,0))
    idx=[iz*(NX+1)+ix for ix,iz in pins]
    vg.add(idx,1.0,'REPLACE')
    md=ob.modifiers.new('cloth','CLOTH'); cs=md.settings
    cs.quality=10; cs.mass=0.25; cs.air_damping=2.0
    cs.tension_stiffness=12; cs.compression_stiffness=12; cs.shear_stiffness=4; cs.bending_stiffness=0.15
    cs.pin_stiffness=50; cs.vertex_group_mass='pin'
    cs.shrink_min=V['grow']
    md.collision_settings.use_collision=False; md.collision_settings.use_self_collision=False
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=140
    md.point_cache.frame_start=1; md.point_cache.frame_end=140
    for f in range(1,141): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg)
    P=[tuple(ev.data.vertices[i].co) for i in range(len(verts))]
    disp=[(round(p[0]-r[0],5),round(p[1]-r[1],5),round(p[2]-r[2],5)) for p,r in zip(P,verts)]
    xs=[d[0] for d in disp]; zs=[d[2] for d in disp]
    print('SIM',name,'x range',round(min(xs),3),round(max(xs),3),'z range',round(min(zs),3),round(max(zs),3))
    res[name]=dict(W=V['W'],H=V['H'],nx=NX,nz=NZ,pins=[[ix/NX,iz/NZ] for ix,iz in pins],disp=disp)
OUT.write_text(json.dumps(res))
print('WROTE',OUT)
