"""ARI8 B3 -> C1: three composed lived-in detail groups; preserves old project.
Run only from B3. No render, no remote machine, no external modifications.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;s=bpy.context.scene
assert bpy.data.filepath.endswith('ARI8_round2_b3.blend')
assert s.cycles.samples==1024
s.frame_set(1)
coll=bpy.data.collections.new('C1 LIFE / unchanged across the red transition');s.collection.children.link(coll)
def link(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 coll.objects.link(o);return o
def mat(name,c,rough=.6,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
def find(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
wood=find('Stained timber');steel=find('Oxidised grey-green');oldpaper=find('Aged uncoated');rope=find('Weathered cotton')
navy=mat('Cotton polyester school sports jacket / faded indigo',(.045,.10,.19),.89)
navy.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.22
white=mat('Off-white woven sports stripe',(.67,.67,.58),.9)
paper=mat('Ivory exercise paper / thin actual sheets',(.77,.745,.647),.93)
cover=mat('Faded blue card exercise cover',(.12,.24,.29),.84)
pencilmat=mat('Pencil lacquer, ochre yellow',(.48,.28,.07),.4)
raw=mat('Sharpened cedar',(.57,.38,.19),.79)
lead=mat('Graphite',(.07,.07,.065),.4)
green=mat('Olive polypropylene screw cap',(.12,.20,.135),.36)
glass=mat('Plain drinking glass, actual 2mm wall',(.94,.98,.96),.075)
b=glass.node_tree.nodes.get('Principled BSDF');b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.47
water=mat('Weak amber tea water',(.83,.76,.54),.07)
b=water.node_tree.nodes.get('Principled BSDF');b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.333
vol=water.node_tree.nodes.new('ShaderNodeVolumeAbsorption');vol.inputs['Color'].default_value=(.78,.63,.32,1);vol.inputs['Density'].default_value=1.6;water.node_tree.links.new(vol.outputs[0],water.node_tree.nodes.get('Material Output').inputs['Volume'])
def texmat(name,file):
 m=mat(name,(.7,.7,.65),.9);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/'assets'/file));m.node_tree.links.new(t.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);return m
pageink=texmat('Exercise page printed rules and sparse mathematics','exercise_page.png')
noticeink=texmat('Actual readable Chinese duty notice','duty_notice.png')
def mesh(name,verts,faces,ma,uv=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);coll.objects.link(o);me.materials.append(ma)
 if uv:
  layer=me.uv_layers.new(name='UV')
  for po in me.polygons:
   for li in po.loop_indices:layer.data[li].uv=uv[me.loops[li].vertex_index]
 return o
def cube(name,loc,dim,ma,bevel=.002):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=link(bpy.context.object);o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 if bevel:
  b=o.modifiers.new('Real softened manufacturing edge','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def rod(name,pts,r,ma):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);coll.objects.link(o);c.materials.append(ma);return o
def lathe(name,profile,loc,ma,n=96):
 vs=[]
 for radius,z in profile:
  for i in range(n):
   a=i*math.tau/n;vs.append((loc[0]+radius*math.cos(a),loc[1]+radius*math.sin(a),loc[2]+z))
 fs=[]
 for j in range(len(profile)-1):
  for i in range(n):fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 o=mesh(name,vs,fs,ma)
 for po in o.data.polygons:po.use_smooth=True
 return o
def cyl(name,loc,r,depth,ma):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth,location=loc);o=link(bpy.context.object);o.name=name;o.data.materials.append(ma);b=o.modifiers.new('Small rounded edge','BEVEL');b.width=.001;b.segments=3;o.modifiers.new('Smooth normals','WEIGHTED_NORMAL');return o
# 1: Foreground window still life. All within the 235mm-deep INSIDE sill, below glass.
# Support plane is the real 2-degree-sloping concrete sill at x~1.66, z1.0145.
cupbase=(1.665,-2.15,1.0145)
lathe('LIFE A / hollow glass tumbler with heavy base',[(.001,0),(.033,0),(.037,.005),(.039,.163),(.0388,.171),(.0368,.172),(.0364,.165),(.0345,.010),(.001,.008),(.001,0)],cupbase,glass)
lathe('LIFE A / physically contained tea and meniscus',[(.001,.009),(.0346,.009),(.0365,.103),(.0355,.104),(.001,.103),(.001,.009)],cupbase,water)
for y in [-.010,.009]:
 leaf=cube('Two tea leaves settled at glass base',(cupbase[0]+.005,cupbase[1]+y,cupbase[2]+.012),(.012,.003,.0007),green,.0003);leaf.rotation_euler.z=.6+y*30
# A slightly ribbed cap put down beside the cup, not floating on the book.
caploc=(1.665,-1.99,1.019)
lathe('LIFE A / screw lid laid face-down',[(.001,0),(.040,0),(.041,.003),(.041,.014),(.036,.014),(.036,.005),(.001,.005)],caploc,green)
for i in range(48):
 a=i*math.tau/48
 rod('Shallow moulded cap grip',[(caploc[0]+.041*math.cos(a),caploc[1]+.041*math.sin(a),caploc[2]+.002),(caploc[0]+.041*math.cos(a),caploc[1]+.041*math.sin(a),caploc[2]+.012)],.00045,green)
# Open notebook: 30cm across Y, 19cm X depth. Spine and multiple separate pages.
def book(name,center,w=.29,h=.185,angle=0):
 root=bpy.data.objects.new(name,None);coll.objects.link(root);root.location=center;root.rotation_euler.z=angle
 def par(o):o.parent=root;return o
 par(cube(name+' / card binding',(0,0,0),(h+.005,w+.008,.0018),cover,.0006))
 par(rod(name+' / stitched spine',[(-h*.49,0,.002),(h*.49,0,.002)],.0018,cover))
 for layer in range(9):
  for side in [-1,1]:
   nx,ny=12,22;vs=[];uv=[]
   for j in range(ny+1):
    q=j/ny;yy=side*(.001+(w*.5-.001)*q)
    for i in range(nx+1):
     v=i/nx;xx=(v-.5)*h
     zz=.002+layer*.00018+.006*math.sin(q*math.pi)*(.45+.55*v)+.003*q*q
     if layer==8:zz+=.012*(q**7)*(v**8)
     vs.append((xx,yy,zz));uv.append(((q if side==1 else 1-q),v))
   fs=[]
   for j in range(ny):
    for i in range(nx):a=j*(nx+1)+i;fs.append((a,a+1,a+nx+2,a+nx+1))
   o=par(mesh(name+' / separate curved leaf '+str(layer)+' '+str(side),vs,fs,pageink if layer==8 and side==1 else paper,uv))
   sol=o.modifiers.new('Actual 0.09mm paper','SOLIDIFY');sol.thickness=.00009
 return root
book('LIFE A / open mathematics exercise book',(1.665,-1.69,1.015),.285,.180,.018)
rod('LIFE A / yellow pencil resting across notebook',[(1.61,-1.75,1.030),(1.73,-1.69,1.030)],.0032,pencilmat)
rod('Pencil sharpened wood',[(1.73,-1.69,1.030),(1.746,-1.682,1.030)],.0024,raw)
rod('Pencil graphite tip',[(1.746,-1.682,1.030),(1.751,-1.6795,1.030)],.001,lead)
# 2: Notice at eye level, in the solid pier BETWEEN door and borrowed-light window.
# Curled paper lifts towards the corridor, not a flat alpha decal.
nx,ny=18,24;vs=[];uv=[]
for j in range(ny+1):
 v=j/ny
 for i in range(nx+1):
  u=i/nx;curl=.023*(u**9)*((1-v)**6)+.0015*math.sin(u*4+v*2)
  vs.append((-1.478+curl,-.26+(u-.5)*.46,1.72+(v-.5)*.61));uv.append((u,v))
fs=[]
for j in range(ny):
 for i in range(nx):a=j*(nx+1)+i;fs.append((a,a+1,a+nx+2,a+nx+1))
o=mesh('LIFE B / curled duty notice readable from corridor',vs,fs,noticeink,uv);q=o.modifiers.new('Uncoated 0.18mm paper','SOLIDIFY');q.thickness=.00018
for yy in [-.45,-.07]:cube('LIFE B / short paper tape fixing',(-1.474,yy,1.991),(.001,.028,.040),paper,.0003)
# 3: One classroom desk/chair deliberately displaced, with a jacket slung over chair.
# Move actual second row furniture, not overlay another block into the existing grid.
center=Vector((-2.8,1.15,0));delta=Vector((.10,.10,0));ang=math.radians(-5)
from mathutils import Matrix
rot=Matrix.Rotation(ang,3,'Z')
for o in list(s.objects):
 if o.name.startswith(('Student desk timber top','Desk tubular leg','Student chair seat','Student chair back','Chair support')):
  p=o.location
  if abs(p.x+2.8)<.38 and .40<p.y<1.41:
   o.location=center+rot@(p-center)+delta;o.rotation_euler.z+=ang
for o in list(s.objects):
 if o.name.startswith(('Student desk timber top','Desk tubular leg')) and abs(o.location.x+2.7)<.42 and .90<o.location.y<1.50:o.location.y-=.30
# The adjacent desk is 18cm off its row; creates a real sightline past its timber edge.
for o in list(s.objects):
 if o.name.startswith(('Student desk timber top','Desk tubular leg')) and abs(o.location.x+2.8)<.38 and -.14<o.location.y<.24:o.location.x-=.18
# Chair slipped back another 12cm and turned 9deg relative to desk.
for o in list(s.objects):
 if o.name.startswith(('Student chair seat','Student chair back','Chair support')) and abs(o.location.x+2.7)<.4 and .35<o.location.y<1.0:
  o.location.y-=.12;o.rotation_euler.z+=math.radians(9)
# Open desk work: visible through the first partly open classroom door.
book('LIFE C / interrupted exercise on near classroom desk',(-2.68,.95,.779),.31,.22,math.radians(-4))
rod('LIFE C / pencil left on school desk',[(-2.83,.83,.791),(-2.68,.85,.791)],.003,pencilmat)
# Real cloth thickness, gravity drape over chair top, varied folds; limited distant view.
cx,cy=-2.75,.57;nx,ny=36,46;vs=[];uv=[]
for j in range(ny+1):
 v=-1+2*j/ny;yy=cy+.085*math.sin(v*math.pi*.5);zz=.795-.32*abs(v)**1.75
 for i in range(nx+1):
  u=i/nx;x=cx+(u-.5)*.405*(1-.09*abs(v))
  fold=(.011*math.sin(u*math.pi*8+.65*math.sin(u*9)+v*2)+.006*math.sin(u*math.pi*15+v))*abs(v)**.65
  vs.append((x,yy+fold,zz+.007*math.sin(u*math.pi*3+v)*abs(v)));uv.append((u,(v+1)*.5))
fs=[]
for j in range(ny):
 for i in range(nx):a=j*(nx+1)+i;fs.append((a,a+1,a+nx+2,a+nx+1))
jacket=mesh('LIFE C / navy school sports jacket gravity drape',vs,fs,navy,uv);jacket.data.materials.append(white)
for po in jacket.data.polygons:
 po.use_smooth=True
 u=sum(uv[v][0] for v in po.vertices)/4
 if .10<u<.145 or .85<u<.895:po.material_index=1
q=jacket.modifiers.new('2mm folded fabric thickness','SOLIDIFY');q.thickness=.002
q=jacket.modifiers.new('Soft textile subdivision','SUBSURF');q.levels=1;q.render_levels=1
for edge in [0,ny]:rod('Jacket sewn lower hem',[vs[edge*(nx+1)+i] for i in range(nx+1)],.0015,navy)
# First door a little more ajar: enough to read a lived-in room from the main POV.
bpy.data.objects['Real classroom door pivot'].rotation_euler.z=math.radians(57)
# Break periodic pleat spacing only in the currently visible red drape.
veil=bpy.data.objects.get('Pleated red examination drape across all windows')
if veil:
 sets=[k.data for k in veil.data.shape_keys.key_blocks] if veil.data.shape_keys else [veil.data.vertices]
 for data in sets:
  for vert in data:
   x,y,z=vert.co;gap=min(abs(y-.24),abs(y-1.66));w=min(1,gap/.18)*max(0,min(1,(3.35-z)/.65))
   dx=.18*(math.sin(y*11.5+.85*math.sin(y*1.13)+.35*math.sin(y*.61+z*1.4))-math.sin(y*11.5))
   vert.co.x+=dx*w
# Actual rear classroom window: daylight for the visible classroom, not an unmotivated fill lamp.
wall=next(o for o in s.objects if o.name.startswith('Classroom far wall') and abs(o.location.y+.35)<.02)
wall.hide_render=True
plaster=wall.data.materials[0];oldglass=find('4mm old');filtermat=find('Heavy cotton veil')
for z,h in [(.45,.90),(2.85,.70)]:cube('LIFE C / rear classroom window wall',(-6.95,-.35,z),(.20,5.90,h),plaster,.004)
for lo,hi in [(-3.30,-.75),(1.65,2.60)]:cube('LIFE C / rear classroom window side pier',(-6.95,(lo+hi)/2,1.75),(.20,hi-lo,1.70),plaster,.004)
for yy in [-.75,.05,.85,1.65]:cube('LIFE C / rear old steel window upright',(-6.94,yy,1.75),(.065,.035,1.70),steel,.003)
for zz in [.90,2.15,2.60]:cube('LIFE C / rear old steel window rail',(-6.94,.45,zz),(.065,2.44,.035),steel,.003)
cube('LIFE C / real rear classroom glass',(-6.95,.45,1.75),(.004,2.36,1.63),oldglass,.0003)
# Same story transition also covers this new real light path; no white-light loophole in red phase.
vs=[];uv=[];faces=[]
for j in range(21):
 for i in range(49):
  u=i/48;v=j/20;yy=-.95+2.8*u;zz=.70+2.10*v
  vs.append((-7.25+.055*math.sin(yy*13+.6*math.sin(yy*3)+zz),yy,zz));uv.append((u,v))
for j in range(20):
 for i in range(48):a=j*49+i;faces.append((a,a+1,a+50,a+49))
o=mesh('LIFE C / red fabric outside real rear classroom window',vs,faces,filtermat,uv)
for po in o.data.polygons:po.use_smooth=True
q=o.modifiers.new('Thin sewn cloth','SOLIDIFY');q.thickness=.00065
for f,h in [(1,True),(168,True),(169,False),(600,False)]:o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
for fc in o.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'

# Recompose rather than hide the new details outside the picture.
cam=bpy.data.objects['POV WALK refined / same for day and red'];cam.location=(.35,-4.65,1.65);target=Vector((.40,8,1.52));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=26;s.camera=cam
# Optional closer POV still at normal eye height, no outside or god view.
dcam=cam.copy();dcam.data=cam.data.copy();s.collection.objects.link(dcam);dcam.name='POV LIFE detail / eye height 1.65m';dcam.location=(.05,-2.55,1.65);dcam.rotation_euler=(Vector((1.665,-1.76,1.09))-dcam.location).to_track_quat('-Z','Y').to_euler();dcam.data.lens=43
bpy.context.view_layer.update()
project={}
for name,p in {'cup':(1.665,-2.15,1.10),'notebook':(1.665,-1.69,1.03),'notice':(-1.47,-.26,1.72),'jacket':(-2.75,.57,.65),'desk_work':(-2.68,.95,.79)}.items():
 q=world_to_camera_view(s,cam,Vector(p));project[name]=[round(v,4) for v in q]
deps=bpy.context.evaluated_depsgraph_get()
for label,point in [('jacket',(-2.75,.57,.65)),('desk',(-2.68,.95,.79))]:
 hit=s.ray_cast(deps,cam.location,(Vector(point)-cam.location).normalized());print('VISIBILITY',label,hit[4].name if hit[0] else 'CLEAR',hit[1])
# Final production preset retained verbatim; no render invoked here.
s.frame_set(1);bpy.ops.file.pack_all();out=R/'scene/ARI8_life_c4.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out))
(R/'logs/build_c4.json').write_text(json.dumps({'blend':str(out),'screen_projection_normalized':project,'life_collection':coll.name,'life_objects_same_in_day_red':True,'rendered':False},indent=2))
print('LIFE_BUILD_SAVED',out,project)
