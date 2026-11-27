"""Load the preserved a6 architectural asset. Add localized lived-in detail and a real cloth light envelope.
BUILD + at most ONE requested diagnostic sample; no animation render, no Mark1 operations.
"""
import bpy,math,random,json,sys,argparse
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;random.seed(637)
p=argparse.ArgumentParser();p.add_argument('--version',default='b1');p.add_argument('--sample',choices=['day','red','reveal']);p.add_argument('--diagnostic',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
s=bpy.context.scene
assert 'ARI8_architecture' in bpy.data.filepath, 'Open preserved a6 first'
# Final production settings remain separate from all sample overrides.
s.render.resolution_x=1440;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=600
s.cycles.samples=1024;s.cycles.adaptive_min_samples=256;s.cycles.adaptive_threshold=.003;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_prefilter='ACCURATE';s.cycles.device='CPU';s.cycles.max_bounces=12;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=6;s.cycles.transmission_bounces=12;s.cycles.transparent_max_bounces=24
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.render.use_motion_blur=True;s.render.motion_blur_shutter=.35
base_mats={m.name:m for m in bpy.data.materials}
def find(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
plaster=find('Mineral lime plaster');green=find('Semi-matte school enamel');steel=find('Oxidised grey-green');metal=find('Latch and bolt');wood=find('Stained timber');stone=find('Historic fine-chip');concrete=find('Smooth cast');cap=find('Pale polished');rope=find('Weathered cotton');glass=find('4mm old');redhem=find('Folded scarlet')
def basic(name,c,rough=.65,metallic=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metallic;return m
def copywash(src,name,color):
 m=src.copy();m.name=name
 n=m.node_tree.nodes.get('Warm aged limewash')
 if n:n.inputs[2].default_value=(*color,1)
 return m
beamwash=copywash(plaster,'Older beam coat / cooler cream',(.56,.565,.49))
columnwash=copywash(plaster,'Column limewash / slightly olive',(.61,.595,.48))
wallwash=copywash(plaster,'Wall coat / faded warm eggshell',(.65,.608,.493))
repairwash=basic('Small limewash repair, not global dirt',(.55,.54,.455),.88)
paintrepair=basic('Old green paint touch-up at impact height',(.138,.218,.162),.49)
chalkgreen=basic('Chalked enamel at sill runoff',(.196,.264,.191),.7)
dust=basic('Settled pale mineral dust in rebates',(.285,.266,.211),.94)
raw=basic('Exposed cement at a few sill chips',(.28,.275,.226),.87)
paper=basic('Aged uncoated paper edges',(.62,.58,.46),.88)
bookblue=basic('Sun-faded blue exercise-book cloth',(.18,.27,.29),.83)
bookbrown=basic('Schoolbook brown cover',(.29,.21,.115),.83)
crackmat=basic('Submillimetre plaster joint, taupe not black',(.27,.26,.217),.9)

def mesh_obj(name,verts,faces,ma,uvs=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(ma)
 if uvs is not None:
  uv=me.uv_layers.new(name='UV')
  for poly in me.polygons:
   for li in poly.loop_indices:uv.data[li].uv=uvs[me.loops[li].vertex_index]
 return o

def cube(name,loc,dim,ma,bev=.002):
 x,y,z=[v*.5 for v in dim]
 vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 o=mesh_obj(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ma);o.location=loc
 uv=o.data.uv_layers.new(name='Box tangent UV')
 for poly in o.data.polygons:
  for li,val in zip(poly.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):uv.data[li].uv=val
 if bev:
  q=o.modifiers.new('Small physical edge radius','BEVEL');q.width=bev;q.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o

def rod(name,pts,r,ma):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,c);s.collection.objects.link(o);o.data.materials.append(ma);return o

def texmat(name,file,alpha=False):
 m=basic(name,(.6,.6,.5),.83);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(R/'assets'/file),check_existing=True);l.new(t.outputs['Color'],b.inputs['Base Color'])
 if alpha:
  tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(t.outputs['Alpha'],mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(b.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
 return m
patina={k:texmat('Localized '+k,k+'.png',True) for k in ['hand','dust','rust','tape','scuff']}
plaquemat=texmat('School class plaque','class_plaque.png');chartmat=texmat('Actual Chinese timetable','timetable.png')
def panel_yz(name,x,y,z,w,h,ma,faceplus=False):
 # On a left wall the reading direction is +Y; on a right wall it is -Y.
 sign=1 if faceplus else -1
 return mesh_obj(name,[(x,y-sign*w/2,z-h/2),(x,y+sign*w/2,z-h/2),(x,y+sign*w/2,z+h/2),(x,y-sign*w/2,z+h/2)],[(0,1,2,3)],ma,[(0,0),(1,0),(1,1),(0,1)])
def panel_xy(name,x,y,z,w,h,ma):return mesh_obj(name,[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],[(0,1,2,3)],ma,[(0,0),(1,0),(1,1),(0,1)])
def patch_yz(name,x,y,z,w,h,ma):
 shape=[(-.49,-.37),(-.38,-.49),(.28,-.48),(.48,-.30),(.49,.25),(.30,.49),(-.29,.46),(-.5,.24)]
 return mesh_obj(name,[(x,y+u*w,z+v*h) for u,v in shape],[tuple(range(8))],ma)

# ----- A lived-in school is a hierarchy of causes, not one procedural dirt wash. -----
for o in list(s.objects):
 if o.type!='MESH':continue
 if o.name.startswith(('Ceiling structural downstand','Ceiling plaster','Classroom window head','Balcony beam fascia')):
  for i,m in enumerate(o.data.materials):
   if m==plaster:o.data.materials[i]=beamwash
 elif o.name.startswith(('Cast window pier','RC balcony column','Side passage columns','Pier cap shoulder')):
  for i,m in enumerate(o.data.materials):
   if m==plaster:o.data.materials[i]=columnwash
 else:
  for i,m in enumerate(o.data.materials):
   if m==plaster:o.data.materials[i]=wallwash
# Finish the classroom enclosure so white skylight cannot leak through missing side walls.
for cy in [-1.25,5.15,11.55]:
 for yy in [cy-2.1,cy+3.9]:cube('Actual classroom cross wall',(-4.28,yy,1.58),(5.35,.14,3.18),wallwash,.004)
# A true interior glazed opening, not a dark decal on the wall.
for o in s.objects:
 if o.name.startswith('240mm masonry left wall') and abs(o.location.y-1.95)<.02:o.hide_render=True
cube('Under internal class window',(-1.63,1.95,.60),(.26,5.30,1.20),wallwash,.004)
cube('Lintel over internal class window',(-1.63,1.95,2.91),(.26,5.30,.97),wallwash,.004)
for lo,hi in [(-.7,.20),(2.30,4.60)]:cube('Internal window masonry return',(-1.63,(lo+hi)/2,1.80),(.26,hi-lo,1.20),wallwash,.004)
for yy in [.20,2.30]:cube('Class window hardwood jamb',(-1.475,yy,1.8),(.085,.046,1.22),wood,.003)
for zz in [1.20,2.40]:cube('Class window wood rail',(-1.475,1.25,zz),(.085,2.15,.05),wood,.003)
for yy in [.4625,.9875,1.5125,2.0375]:
 cube('Classroom borrowed-light glass',(-1.52,yy,1.8),(.004,.485,1.10),glass,.0003)
 cube('Borrowed light glazing bar',(-1.475,yy+.25,1.8),(.045,.025,1.12),wood,.002)
# Small stacks positioned on actual desks behind that opening.
for x,y in [(-2.8,-1.05),(-2.8,.05),(-4.0,.05),(-2.8,6.45)]:
 for i in range(4):
  cube('Stacked schoolbook paper',(x,y,.784+i*.0185),(.19,.265,.015),paper,.001)
  cover=cube('Worn exercise-book cover',(x,y,.7935+i*.0185),(.195,.27,.0025),bookblue if i%2 else bookbrown,.0006);cover.rotation_euler.z=math.radians((i%3-1)*2)
# Signage belongs by a classroom door, not floating as a film subtitle.
cube('Class plaque mounting board',(-1.48,5.90,2.48),(.04,.36,.095),wood,.002)
pl=panel_yz('High-three class plaque',-1.458,5.90,2.48,.35,.0875,plaquemat,True)
chart=panel_yz('Timetable paper on a thin backing',-1.4803,3.95,1.71,.30,.40,chartmat,True)
cube('Timetable backing',(-1.490,3.95,1.71),(.018,.315,.415),wood,.002)
for yy in [3.81,4.09]:
 for zz in [1.52,1.90]:cube('Old small paper fixing tab',(-1.479,yy,zz),(.002,.025,.035),paper,.0005)
# Oily hand contact belongs immediately around the latch, not across the whole door.
for cy in [5.15,11.55]:
 panel_yz('Handle-height hand patina',-1.5748,cy+.34,1.06,.24,.32,patina['hand'],True)
 panel_xy('Shoe scuff by threshold',-1.02,cy,.0051,.18,.36,patina['scuff'])
# A removed notice leaves four tape marks and a slightly unworn central rectangle.
patch_yz('Old notice protected paint',-1.4992,7.75,1.69,.50,.66,repairwash)
for dy in [-.22,.22]:
 for dz in [-.29,.29]:panel_yz('Old tape residue at notice corner',-1.4988,7.75+dy,1.69+dz,.04,.07,patina['tape'],True)
# Localized paint repair: an impact-height corner, and a beam/masonry contact.
for py,z,w,h in [(-1.25,.43,.20,.30),(5.35,.38,.18,.20)]:patch_yz('Small green repaint at impact corner',1.5774,py,z,w,h,paintrepair)
for py in [-1.25,8.65]:
 patch_yz('Limewash repair beside old column joint',1.5993,py,2.98,.19,.15,repairwash)
 rod('Hairline at plaster-to-RC junction',[(1.5988,py-.13,3.03),(1.5988,py-.13,2.97),(1.5988,py-.115,2.94)],.00035,crackmat)
# Rebate dust and rust concentrate where water settles: a few nearby windows only.
for cy in [-2.9,.4,3.7]:
 panel_xy('Dust in window rebate',1.91,cy,1.014,.105,2.89,patina['dust'])
 for dy in [-1.43,-.49,.49,1.43]:
  panel_yz('Rust at lower steel joint',1.775,cy+dy,1.085,.026,.055,patina['rust'])
  panel_yz('Chalked paint below a wet joint',1.6625,cy+dy,.84,.044,.15,patina['dust'])
 # A replacement gasket on one pane, not modern black seals on every historic window.
 if cy==-.4:pass
 for zz in [1.07,2.27]:rod('Dark replacement glazing mastic',[(1.778,cy-.42,zz),(1.778,cy+.42,zz)],.0018,basic('Old replacement glazing mastic',(.027,.033,.025),.87))
# Three small exposed sill edge chips, placed at actual corners.
for y,w in [(-1.52,.028),(-1.73,.018),(1.78,.023)]:
 verts=[(1.538,y-w,.992),(1.538,y+w,.992),(1.538,y+w*.3,.978),(1.549,y-w*.5,.982)]
 mesh_obj('Small old sill nose chip',verts,[(0,1,2,3)],raw)
# Clear central glazing, rough/dusty edges only. This cannot blur away the exterior reveal.
n=glass.node_tree.nodes;l=glass.node_tree.links;b=n.get('Principled BSDF');tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0])
mins=[]
for axis in ['Y','Z']:
 inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;l.new(sep.outputs[axis],inv.inputs[1]);mn=n.new('ShaderNodeMath');mn.operation='MINIMUM';l.new(sep.outputs[axis],mn.inputs[0]);l.new(inv.outputs[0],mn.inputs[1]);mins.append(mn)
mn=n.new('ShaderNodeMath');mn.operation='MINIMUM';l.new(mins[0].outputs[0],mn.inputs[0]);l.new(mins[1].outputs[0],mn.inputs[1]);edge=n.new('ShaderNodeMath');edge.operation='LESS_THAN';edge.inputs[1].default_value=.045;l.new(mn.outputs[0],edge.inputs[0]);rough=n.new('ShaderNodeMath');rough.operation='MULTIPLY_ADD';rough.inputs[1].default_value=.032;rough.inputs[2].default_value=.004;l.new(edge.outputs[0],rough.inputs[0]);l.new(rough.outputs[0],b.inputs['Roughness'])
# Copper strips are dull with age, not a polished luxury-hotel grid.
find('Dull brass divisions').node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.42
# Floor foot-traffic polish: rougher wall margins, slightly polished centre, not global dirt.
n=stone.node_tree.nodes;l=stone.node_tree.links;b=n.get('Principled BSDF');old=b.inputs['Roughness'].links[0].from_socket;geo=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sp.inputs[0]);ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';l.new(sp.outputs['X'],ab.inputs[0]);ma=n.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.045;ma.inputs[2].default_value=.02;l.new(ab.outputs[0],ma.inputs[0]);add=n.new('ShaderNodeMath');add.operation='ADD';l.new(old,add.inputs[0]);l.new(ma.outputs[0],add.inputs[1]);l.new(add.outputs[0],b.inputs['Roughness'])
# Courtyard repairs have a reason: around drains and at downpipe splash zones.
for x,y in [(14,16.5),(4.2,17.35)]:
 cube('Old re-cast drain surround',(x,y,-.068),(1.15,.68,.008),repairwash,.003)
for x in [4.13,17.73]:
 panel_xy('Dry splash residue at pipe foot',x,18.0,-.062,.55,.65,patina['dust'])
# Enclose external classrooms so missing roofs/side partitions cannot become white sky portals.
for yy in [-.35,3.15,6.65,10.15,13.65,17.15]:
 for zz in [0,3.3,6.6]:
  cube('Side room complete ceiling',(22.25,yy,zz+3.22),(3.75,3.50,.16),beamwash,.003)
  for ey in [yy-1.75,yy+1.75]:cube('Side classroom cross partition',(22.25,ey,zz+1.60),(3.75,.12,3.28),wallwash,.003)
  cube('Side back-wall head closure',(24.0,yy,zz+3.13),(.16,3.50,.30),columnwash,.003)
for xx in [2.3,5.7,9.1,12.5,15.9,19.3,22.3]:
 for zz in [0,3.3,6.6,9.9]:
  cube('Return room complete ceiling',(xx,22,zz+3.22),(3.38,3.95,.16),beamwash,.003)
  for ex in [xx-1.67,xx+1.67]:cube('Return classroom cross partition',(ex,22,zz+1.60),(.12,3.95,3.28),wallwash,.003)
  cube('Return back-wall head closure',(xx,24.02,zz+3.13),(3.36,.12,.30),columnwash,.003)

# Take away the hard red-glass box. Preserved a6 files remain untouched.
for o in s.objects:
 if o.name.startswith(('Tied canopy, physical red-filter source','Awning suspension cable','Awning cable masonry anchor','Red ribbon genuinely anchored across courtyard','Ribbon anchor eye')):
  o.animation_data_clear();o.hide_render=True

# ----- All new light-modifying cloth appears in ONE frame. -----
newcloth=[]
def appear(o):
 for f,hid in [(1,True),(168,True),(169,False),(600,False)]:o.hide_render=hid;o.keyframe_insert('hide_render',frame=f)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
 newcloth.append(o)

def cotton(name,color=(.48,.009,.014),shadow=(.92,.014,.009),printfile=None):
 m=basic(name,color,.91);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Sheen Weight'].default_value=.35;b.inputs['Specular IOR Level'].default_value=.25
 if printfile:
  tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(R/'assets'/printfile),check_existing=True);l.new(tex.outputs['Color'],b.inputs['Base Color'])
 # Interlaced yarn relief is subtle and metre-scaled; no glass transmission weight.
 tc=n.new('ShaderNodeTexCoord');wave=n.new('ShaderNodeTexNoise');wave.inputs['Scale'].default_value=1800;wave.inputs['Detail'].default_value=1;l.new(tc.outputs['Object'],wave.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.22;bu.inputs['Distance'].default_value=.00015;l.new(wave.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
 tl=n.new('ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(*color,1)
 if printfile:l.new(tex.outputs['Color'],tl.inputs[0])
 mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.38;l.new(b.outputs[0],mix.inputs[1]);l.new(tl.outputs[0],mix.inputs[2])
 # Thin cloth shadow approximation: all direct sun/sky samples are spectrally filtered, not white.
 lp=n.new('ShaderNodeLightPath');tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*shadow,1);mx=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);l.new(mix.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs[0]);return m
filtercloth=cotton('Heavy cotton veil / not glass',(.48,.012,.018),(.94,.018,.012))
sailcloth=cotton('Deep scarlet sail cotton / diffuse woven face',(.43,.008,.012),(.96,.025,.016))
printed={k:cotton('Woven examination slogan '+k,(.5,.01,.014),(.88,.025,.014),'banner_'+k+'.png') for k in ['hero','study','surpass','effort','vertical']}

def clothmesh(name,verts,faces,ma,uvs=None,wind=.06):
 o=mesh_obj(name,verts,faces,ma,uvs)
 for poly in o.data.polygons:poly.use_smooth=True
 if wind:
  o.shape_key_add(name='Gravity rest shape');k=o.shape_key_add(name='Free cloth edge breathing')
  for i,v in enumerate(verts):
   u,vt=uvs[i] if uvs else ((v[1]+8)/30,.5);k.data[i].co.x+=wind*math.sin(u*math.pi*13+vt*3)*math.sin(math.pi*vt)
  k.value=.5;k.driver_add('value').driver.expression='0.5+0.5*sin(frame*0.075)'
 sol=o.modifiers.new('Woven cloth physical thickness','SOLIDIFY');sol.thickness=.00065
 appear(o);return o
# Vertical curtain spans the WHOLE glazing path, with one real oblique viewing opening.
# WALK looks into cloth at Y~4.7. REVEAL moves to a gap at Y~1.0, not through a disappearing wall.
ny,nz=180,42;ys=[-9+29*j/ny for j in range(ny+1)];zs=[.18+3.42*j/nz for j in range(nz+1)];vs=[];uv=[]
for j,z in enumerate(zs):
 for i,y in enumerate(ys):
  x=2.70+.18*math.sin(y*11.5)+.075*math.sin(y*21+z*1.2)+.10*math.sin(z*.8+y*2.0)
  zz=z-.12*(j/nz)*math.sin((y+1.25)*math.pi/3.3)**2+.035*(1-j/nz)*math.sin(y*3)
  vs.append((x,y,zz));uv.append((i/ny,j/nz))
fs=[]
for j in range(nz):
 for i in range(ny):
  ym=(ys[i]+ys[i+1])/2;zm=(zs[j]+zs[j+1])/2
  if .24<ym<1.66 and 1.18<zm<2.73:continue
  q=j*(ny+1)+i;fs.append((q,q+1,q+ny+2,q+ny+1))
veil=clothmesh('Pleated red examination drape across all windows',vs,fs,filtercloth,uv,.035)
# Hem strips make the gap a weighted sewn opening, not a Boolean hole with razor edges.
for yy in [.24,1.66]:
 pts=[]
 for j in range(41):
  z=1.18+1.55*j/40;x=2.70+.18*math.sin(yy*11.5)+.075*math.sin(yy*21+z*1.2)+.10*math.sin(z*.8+yy*2.0);pts.append((x,yy,z))
 appear(rod('Sewn weighted edge of viewing gap',pts,.012,redhem))
# Fixing ropes start at real piers and hold the curtain top; free lower folds remain soft.
for yy in [-4.55,-1.25,2.05,5.35,8.65,11.95,15.25,18.55]:
 far_y=min([-2,1.5,5,8.5,12,15.5,18.4],key=lambda y:abs(y-yy))
 appear(rod('Curtain suspension from actual pier to high roof',[(1.85,yy,3.30),(18.18,far_y,11.33)],.006,rope))
# Layered soft sails: deep catenaries, unsupported edges droop, NOT a planar red roof.
for si,(y0,y1,phase) in enumerate([(-4.55,2.4,.2),(1.65,9.1,1.1),(8.35,15.5,2.1),(14.7,19.5,3.2)]):
 nx,ny2=64,40;v=[];uv=[]
 for j in range(ny2+1):
  vv=j/ny2;y=y0+(y1-y0)*vv
  for i in range(nx+1):
   u=i/nx;x=1.90+16.25*u
   # 1.9m cross-span sag plus a 0.6m soft free-end belly and 8cm broad wrinkles.
   z=3.60+7.7*u-1.60*math.sin(math.pi*u)-.60*math.sin(math.pi*vv)*math.sin(math.pi*u)+.08*math.sin(u*math.pi*11+vv*3+phase)*math.sin(math.pi*u)
   y2=y+.12*math.sin(u*6+phase)*math.sin(math.pi*vv);v.append((x,y2,z));uv.append((u,vv))
 f=[]
 for j in range(ny2):
  for i in range(nx):q=j*(nx+1)+i;f.append((q,q+1,q+nx+2,q+nx+1))
 clothmesh('Weighted cross-courtyard red sail '+str(si),v,f,sailcloth,uv,.045)
 for edge in [0,ny2]:
  pts=[v[edge*(nx+1)+i] for i in range(nx+1)];appear(rod('Catenary sail hem',pts,.010,redhem))
 # Long roof ties reach the actual side-wing structure at X18.18.
 for yy in [y0+.3,y1-.3]:
  near_y=min([-4.55,-1.25,2.05,5.35,8.65,11.95,15.25,18.55],key=lambda y:abs(y-yy));far_y=min([-2,1.5,5,8.5,12,15.5,18.4],key=lambda y:abs(y-yy))
  appear(rod('Sail load cable',[(1.85,near_y,3.30),(18.18,far_y,11.33)],.006,rope))
# Temporary cloth-rig posts stand on real roof slabs; they appear with the impossible exam cloth.
for yy in [-2,1.5,5,8.5,12,15.5,18.4]:
 post=cube('Cloth rig mast on roof slab',(18.18,yy,10.59),(.065,.065,1.52),steel,.006);appear(post)
 appear(cube('Bolted rig base plate',(18.18,yy,9.885),(.23,.24,.018),metal,.003))
 for dy in [-.34,.34]:appear(rod('Rig post diagonal brace',[(18.18,yy+dy,9.89),(18.18,yy,10.72)],.017,steel))

# Deep corridor opening also receives a weighted fabric screen, so the end is not a white portal.
v=[];uv=[];f=[]
for j in range(17):
 for i in range(49):
  u=i/48;vv=j/16;x=-.55+2.25*u;z=.05+3.25*vv;y=17.60+.08*math.sin(u*math.pi*9)*math.sin(math.pi*vv);v.append((x,y,z));uv.append((u,vv))
for j in range(16):
 for i in range(48):q=j*49+i;f.append((q,q+1,q+50,q+49))
clothmesh('Red fabric over far passage light leak',v,f,filtercloth,uv,.03)

# ----- Dense, architecturally tied banners at near / middle / far distances. -----
def banner(name,origin,w,h,key,rot=0,sag=.13,anchors=None):
 nx,nv=70,12;v=[];uv=[]
 for j in range(nv+1):
  vv=j/nv
  for i in range(nx+1):
   u=i/nx;v.append(((u-.5)*w,.045*math.sin(u*math.pi*8+vv*2)*math.sin(math.pi*u),(vv-.5)*h-sag*math.sin(math.pi*u)));uv.append((u,vv))
 f=[]
 for j in range(nv):
  for i in range(nx):q=j*(nx+1)+i;f.append((q,q+1,q+nx+2,q+nx+1))
 o=clothmesh(name,v,f,printed[key],uv,.04);o.location=origin;o.rotation_euler.z=rot;bpy.context.view_layer.update()
 for edge in [0,nv]:
  pts=[o.matrix_world@Vector(v[edge*(nx+1)+i]) for i in range(nx+1)];appear(rod('Rolled cloth banner hem',pts,.006,redhem))
 for u in [0,1]:
  for vv in [0,1]:
   co=o.matrix_world@Vector(((u-.5)*w,0,(vv-.5)*h))
   if anchors:tip=Vector(anchors[u]);tip.z=co.z+.015
   else:tip=co+o.matrix_world.to_3x3()@Vector((0,.23,.02))
   appear(rod('Banner cord tied to column',[(co.x,co.y,co.z),tuple(tip)],.0045,rope))
 return o
# On return block, endpoints coincide with its measured RC grid.
for idx,(floor,x,w,key,hh) in enumerate([(1,3.9,6.8,'effort',.85),(1,20.7,6.2,'study',.78),(2,14.2,6.8,'surpass',.85),(2,21.0,5.5,'hero',.70),(3,6.8,10.2,'study',1.28),(3,19.3,9.0,'effort',1.13),(0,14.2,6.8,'surpass',.85)]):
 z=floor*3.3+1.02+(idx%2)*.17;banner('Return facade secondary exam cloth '+str(idx),(x,18.04,z),w,hh,key,0,.11+.03*(idx%3),[(x-w/2,18.235,z),(x+w/2,18.235,z)])
# Side wing is the final POV focal plane. Main a6 hero at y10.5,z4.42 remains unobstructed.
for idx,(y,z,w,key) in enumerate([(1.5,1.20,6.8,'effort'),(11.75,1.12,6.5,'surpass'),(3.25,7.73,6.5,'study'),(11.75,7.55,6.5,'effort'),(3.2,10.82,6.4,'surpass'),(11.7,10.95,6.3,'study'),(1.4,4.34,5.8,'effort')]):
 banner('Side wing layered exam cloth '+str(idx),(17.99,y,z),w,w/8,key,-math.pi/2,.14,[(18.04,y+w/2,z),(18.04,y-w/2,z)])
# Tall strips wrap columns, not another perfectly evenly spaced row.
for idx,(x,y,z,rot) in enumerate([(7.4,18.03,6.5,0),(17.6,18.02,8.6,0),(17.98,5.0,7.6,-math.pi/2),(17.98,15.5,5.8,-math.pi/2)]):
 banner('Tall vertical examination cloth '+str(idx),(x,y,z),.72,4.32,'vertical',rot,.13)

# Roof-height slogans occupy the gap between the old roof and the cloth canopy, not blue empty sky.
for idx,(yy,key) in enumerate([(5.0,'study'),(12.0,'effort')]):
 banner('Rooftop rigged exam banner '+str(idx),(18.00,yy,10.66),7.0,.875,key,-math.pi/2,.18,[(18.14,yy+3.5,10.66),(18.14,yy-3.5,10.66)])

# ----- Two eye-level key positions, NOT a finished 25-second motion path. -----
walk=bpy.data.objects.get('POV architectural hero / eye1.65m');assert walk
walk.location=(-.75,-3.70,1.65);walk.rotation_euler=(Vector((4.50,9.0,1.85))-walk.location).to_track_quat('-Z','Y').to_euler();walk.data.lens=25;walk.name='POV WALK refined / same for day and red'
camdata=bpy.data.cameras.new('Reveal lens');reveal=bpy.data.objects.new('POV REVEAL through real cloth gap',camdata);s.collection.objects.link(reveal);reveal.location=(1.25,.05,1.65);reveal.rotation_euler=(Vector((18.0,10.5,4.42))-reveal.location).to_track_quat('-Z','Y').to_euler();reveal.data.lens=40;reveal.data.sensor_width=36;reveal.data.dof.use_dof=False;reveal.data.clip_end=150
s.camera=walk
s['ROUND2']='Localized use traces + cloth-enclosed lighting + dedicated reveal. Static key compositions only, no 25s camera animation claimed.'
s.frame_set(1);bpy.ops.file.pack_all();out=R/f'scene/ARI8_round2_{a.version}.blend';assert not out.exists();bpy.ops.wm.save_as_mainfile(filepath=str(out))
(R/f'logs/build_{a.version}.json').write_text(json.dumps({'blend':str(out),'new_cloth_objects':len(newcloth),'final_resolution':[1440,1080],'samples':1024,'adaptive_min':256,'threshold':.003,'walk_camera':list(walk.location),'reveal_camera':list(reveal.location),'rendered_animation':False},indent=2))
if a.sample:
 s.camera=reveal if a.sample=='reveal' else walk;s.frame_set(1 if a.sample=='day' else 397);s.render.use_motion_blur=False;s.render.image_settings.color_depth='8'
 if a.diagnostic:s.render.resolution_x=800;s.render.resolution_y=600;s.cycles.samples=96;s.cycles.adaptive_min_samples=24;s.cycles.adaptive_threshold=.025;tag='800x600_96spp'
 else:s.render.resolution_x=1200;s.render.resolution_y=900;s.cycles.samples=192;s.cycles.adaptive_min_samples=48;s.cycles.adaptive_threshold=.012;tag='1200x900_192spp'
 s.render.filepath=str(R/f'previews/{a.version}_{a.sample}_{tag}.png');bpy.ops.render.render(write_still=True)
print('ROUND2_SAVED',out)
