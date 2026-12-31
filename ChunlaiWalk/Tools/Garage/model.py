"""Blender authoring, metric units. +X nose, Z up. Run in a fresh background Blender."""
import bpy, bmesh, pathlib, json, gzip, sys
from mathutils import Vector, Matrix
from math import *
D=pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
palette={
 'Suede':(.042,.048,.063,.08,.76),'Saddle':(.27,.084,.028,.08,.46),
 'Ivory':(.65,.58,.49,.07,.5),'LCD':(.008,.43,.74,.21,.17),
 'Tint':(.028,.065,.093,.3,.09),'Alloy':(.26,.29,.34,.82,.21),
 'Rosso':(.74,.009,.014,.34,.19),'Verde':(.28,.74,.012,.39,.2),'Bleu':(.008,.154,.72,.48,.18),
 'Navy':(.006,.012,.037,.49,.17),'Carbon':(.013,.016,.022,.32,.32),'Void':(.003,.004,.006,.07,.56),
 'Glass':(.015,.034,.058,.53,.1),'Chrome':(.68,.73,.8,.87,.17),'Gunmetal':(.095,.11,.14,.73,.25),
 'Tire':(.012,.014,.018,0,.68),'Rotor':(.29,.30,.33,.69,.43),'Gold':(.99,.51,.02,.36,.26),
 'Led':(.8,.94,1,.12,.15),'Tail':(.9,.005,.003,.28,.17),'Lens':(.16,.002,.005,.23,.21)}
mats={}
for k,(*c,met,r) in palette.items():
 m=mats[k]=bpy.data.materials.new(k);m.use_nodes=True;m.diffuse_color=(*c,1)
 bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 for pin,val in [('Base Color',(*c,1)),('Metallic',met),('Roughness',r),('Coat Weight',.54 if r<.23 else 0.)]:bs.inputs[pin].default_value=val
 if k=='Tint':
  bs.inputs['Alpha'].default_value=.57
 if k in ['Led','Tail','LCD']:
  bs.inputs['Emission Color'].default_value=(*c,1)
  bs.inputs['Emission Strength'].default_value=3
def mesh(name,k,vs,fs,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
 me.materials.append(mats[k])
 for f in me.polygons:f.use_smooth=smooth
 o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=parent
 return o
def strip(name,k,rows,loop=False,cap=False,smooth=True):
 n=len(rows[0]);v=sum(rows,[]);fs=[]
 for a in range(0,len(v)-n,n):
  for b in range(n if loop else n-1):
   i=a+b;j=a+(b+1)%n;fs.append((i,j,j+n,i+n))
 if cap:fs+=[tuple(range(n)),tuple(range(len(v)-n,len(v)))]
 return mesh(name,k,v,fs,smooth)
def panel(k,pts,name='Inlay',thick=(.003,0,0)):
 return strip(name,k,[pts,[Vector(p)+Vector(thick) for p in pts]],True,True,False)
def box(k,c,s,ang=0,bevel=0):
 v=Vector(c);rot=Matrix.Rotation(ang,3,'Y')
 ob=strip('Detail',k,[[v+rot@Vector((x*s[0],y*s[1],z*s[2]))*.5 for x,y in ((1,1),(1,-1),(-1,-1),(-1,1))] for z in [-1,1]],True,True,False)
 if bevel:
  mod=ob.modifiers.new('Milled','BEVEL');mod.width=bevel;mod.segments=3
 return ob
def pipe(k,pts,r=.01,n=8):
 rows=[];prev=None
 for i,p in enumerate(pts):
  f=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
  b=f.cross(prev or (Vector((0,0,1)) if abs(f.z)<.91 else Vector((1,0,0)))).normalized();a=b.cross(f);prev=a
  rows.append([Vector(p)+r*(a*cos(t*tau/n)+b*sin(t*tau/n)) for t in range(n)])
 strip('Trim',k,rows,True,True)
def ring(k,center,profile,ax=1,n=64):
 rows=[]
 for d,r in profile:
  rows.append([Vector(center)+Vector((r*cos(i*tau/n),d,r*sin(i*tau/n)) if ax==1 else (d,r*cos(i*tau/n),r*sin(i*tau/n))) for i in range(n)])
 strip('Turned',k,rows,True,not (ax==1 and len(profile)>2 and k in ('Gunmetal','Tire','Chrome') and profile[0][1]>.19 or ax==0 and k=='Tail'))
def empty(name,p,par=None):
 o=bpy.data.objects.new(name,None);col.objects.link(o);o.location=p;o.parent=par;o.empty_display_size=.08
 return o
def wheel():
 ring('Tire',(0,0,0),[(-.144,.267),(-.16,.30),(-.154,.332),(-.13,.35),(-.104,.355),(-.092,.355),(-.087,.35),(-.082,.355),(-.038,.355),(-.033,.35),(-.028,.355),(.028,.355),(.033,.35),(.038,.355),(.082,.355),(.087,.35),(.092,.355),(.13,.35),(.154,.332),(.16,.31),(.16,.279),(.145,.26)])
 ring('Gunmetal',(0,0,0),[(-.138,.262),(.145,.275),(.157,.271),(.157,.252),(.12,.249),(-.13,.25)])
 ring('Chrome',(0,0,0),[(.158,.273),(.16,.267),(.158,.264)])
 ring('Rotor',(0,0,0),[(.083,.218),(.095,.225),(.105,.218),(.106,.082)])
 ring('Carbon',(0,0,0),[(.106,.097),(.118,.093),(.12,.04)])
 for i in range(36):
  t=tau*i/36
  for r in [.177,.2]:
   ring('Void',(r*sin(t+r*4),.1065,r*cos(t+r*4)),[(0,.006),(.001,.006)],n=7)
 box(['Gold','Rosso','Bleu'][car],(-.181,.112,0),(.081,.036,.235),0,.016)
 for i in range([5,5,8][car]):
  for sign in [-1,1]:
   pts=[]
   for rad,wd in [(.039,.003),(.143,.013),(.269,[.042,.075,.034][car]),(.269,[.062,.104,.047][car]),(.143,.034),(.039,.026)]:
    t=i*tau/[5,5,8][car]+(.22*rad if car!=1 else 0)
    pts.append((sin(t)*rad+cos(t)*wd*sign,.144+rad*.06,cos(t)*rad-sin(t)*wd*sign))
   panel(['Chrome','Gunmetal','Chrome'][car],pts,'Forged spoke',(0,-.021,0))
 ring('Gunmetal',(0,0,0),[(.115,.062),(.162,.061),(.166,.052)])
 ring(['Gold','Gold','Bleu'][car],(0,0,0),[(.166,.033),(.17,.03)])
 for i in range(5):ring('Chrome',(.046*sin(i*tau/5),.166,.046*cos(i*tau/5)),[(0,.006),(.004,.006)],n=8)
def curve(arr,x):
 i=min(len(arr)-2,max(0,next((j for j,p in enumerate(arr) if p[0]>=x),len(arr)-1)-1))
 a,b=arr[i:i+2];p=arr[max(i-1,0)];q=arr[min(i+2,len(arr)-1)]
 d=b[0]-a[0];u=min(1,max(0,(x-a[0])/d))
 return [a[j]+(b[j]-a[j])*u*u*(3-2*u)+d*u*(1-u)*((1-u)*(b[j]-p[j])/(b[0]-p[0])-u*(q[j]-a[j])/(q[0]-a[0])) for j in range(1,len(a))]
def section(x):
 w,h,f=curve(profiles,x)
 dx=min(abs(x-rear),abs(x-front))
 arch=.355+sqrt(max(.0,.39**2-dx**2)) if dx<=.39 else .15
 return w,h,max(f,arch+.058),arch
def deck(x,y,offset=.0):
 w,h,f,l=section(x);v=abs(y)/w
 grid=[(0,h),(.36,h-.009),(.56,h-.019),(.66,h+.18*(f-h)),(.78,h+.78*(f-h)),(.87,f),(.935,f-.016),(.985,f-.065),(1,f-.14)]
 return (x,y,curve(grid,v)[0]+offset)
def hull():
 xs=sorted(set([round(-L+2*L*i/104,5) for i in range(105)]+[round(t+.39*cos(pi*i/36),5) for t in [front,rear] for i in range(37)]))
 rows=[]
 for x in sorted([v for v in xs if v<back or v>hinge]+[back,hinge]):
  w,h,f,l=section(x)
  row=[(x,0,.125),(x,.57,.125),(x,.59,l),(x,w-.06,l),(x,w-.009,l+.009),(x,w,l+.023),(x,w-.004,l+.46*(f-l)),(x,w,f-.055 if f-l>.11 else f-.027)]
  row += [deck(x,w*v) for v in [.985,.935,.87,.78,.66,.56,.36,0] if v<.98 or f-l>.0]
  rows.append(row+[(x,-y,z) for x,y,z in row[-2:0:-1]])
 form_body(rows)
 for side in [-1,1]:
  for t in [front,rear]:
   pts=[]
   for i in range(49):
    a=pi*i/48;x=t+.39*cos(a);pts.append((x,side*(section(x)[0]-.006),.355+.39*sin(a)))
   pipe(paint,pts,.012)
  pts=[(x,side*(section(x)[0]-.028),.147) for x in [rear+.42,-.56,.4,front-.42]]
  pipe('Carbon',pts,.05)
  pipe(paint,[(x,y*1.035,.167) for x,y,z in pts],.013)
def finish_body():
 # Splitter, masks, air curtains and diffuser
 def face(x,k,pts,s=1):
  panel(k,[(x,y*s,z) for y,z in pts],'Fascia',(.01 if x>0 else -.01,0,0))
 for s in [-1,1]:
  x=L+.006
  face(x,'Void',[[(0,.19),(.42,.19),(.64,.36),(.29,.369),(0,.34)],[(.02,.18),(.35,.18),(.50,.316),(.31,.334),(.02,.262)],[(.33,.172),(.78,.193),(.87,.437),(.40,.443)]][car],s)
  if car!=2:
   face(x,'Carbon',[(.465,.193),(.802,.174),(.87,.351),(.79,.414),(.669,.37)],s)
   for i in range(3):box('Gunmetal',(x+.021,s*(.68+.034*i),.224+.047*i),(.024,.218-.034*i,.014))
  else:
   for i in range(3):box('Navy',(x+.013,s*.60,.23+.064*i),(.035,.48,.021))
  for i in range(10):
   y=.065+.035*i if car!=2 else .412+.038*i
   box('Gunmetal',(x+.014,y*s,.251),(.011,.006,.105))
  pipe('Carbon',[(L+.046,0,.125),(L+.04,.6*s,.118),(L+.029,.86*s,.119),(L-.29,.947*s,.124)],.03)
  if car==2:
   box('Carbon',(L+.005,s*.626,.543),(.032,.492,.137),0,.028)
   for j in range(4):box('Led',(L+.025,s*(.443+.119*j),.55),(.026,.087,.047),0,.011)
  else:
   a=[(L-.025,.48),(L-.048,.776),(L-.23,.841),(1.48,.848),(1.69,.75)] if car==0 else [(L-.048,.399),(L-.113,.82),(L-.47,.845),(L-.436,.742)]
   pts=[deck(x,y*s,.014) for x,y in a]
   c=sum(map(Vector,pts),Vector())/len(pts)
   for i in range(len(a)):
    b,d=a[i-1],a[i]
    strip('Lamp pocket','Carbon',[[deck((1-t)*p[0]+t*c.x,(1-t)*p[1]*s+t*c.y,.015) for p in (b,d)] for t in [j/10 for j in range(10)]+[.999]],False)
   def led(x,y,X,Y,r):
    pipe('Led',[deck(x+(X-x)*i/16,s*(y+(Y-y)*i/16),.035) for i in range(17)],r)
   if car==0:
    led(L-.08,.574,L-.113,.784,.017);led(L-.113,.784,1.62,.83,.011)
    for i in range(6):led(1.73+.045*i,.772,1.724+.045*i,.805,.009)
   else:
    led(L-.11,.505,L-.23,.723,.014);led(L-.23,.723,L-.15,.796,.014);led(L-.23,.723,L-.406,.797,.014)
  pipe('Carbon',[deck(.99+i*.063,s*(.565-.014*i),.007) for i in range(18)],.005)
  face(-L-.007,'Carbon',[(0,.43),(.78,.43),(.91,.598),(.855,.741),(0,.733)],s)
  face(-L-.011,'Void',[(0,.136),(.85,.156),(.742,.362),(0,.405)],s)
  if car==0:
   ring('Lens',(-L-.018,s*.67,.623),[(.012,.126),(-.025,.125)],0)
   ring('Tail',(-L-.04,s*.67,.623),[(0,.106),(-.01,.102),(-.011,.085),(0,.081)],0)
   ring('Carbon',(-L-.048,s*.67,.623),[(-.002,.073),(-.006,.067)],0)
  elif car==1:
   for j in range(3):
    y=s*(.286+.189*j)
    for z in [.519,.678]:pipe('Tail',[(-L-.028,y+.073*s,z),(-L-.028,y,.6),(-L-.028,y-.085*s,.6)],.016)
  else:
   box('Tail',(-L-.028,s*.428,.623),(.026,.856,.038),0,.009)
  y=[.624,.092,.14][car]*s
  ring('Chrome',(-L,y,.283),[(.01,.086),(-.069,.085),(-.074,.074),(-.044,.069)],0)
  ring('Void',(-L,y,.283),[(-.068,.068),(-.069,.066)],0)
  for j in range(3):box('Carbon',(-L+.063,s*(.277+.136*j),.141),(.334,.02,.161),-.21)
  if car==1:
   box('Carbon',(-1.88,.506*s,.952),(.129,.038,.354),-.33)
   box('Carbon',(-2.021,.964*s,1.106),(.36,.029,.157),.082,.012)
  if car==2:
   for i in range(6):box('Navy',(-1.96+.078*i,.63*s,.838),(.037,.16,.023),.02)
 if car==1:box('Carbon',(-2.008,0,1.112),(.292,1.936,.062),.08,.021)
 else:box(paint,(-L+.035,0,.793),(.155,1.59,.047),.03,.016)
 if car==2:
  pts=[(L+.039,.282*cos(t),.414+.245*sin(t)) for t in [pi*i/32 for i in range(33)]]
  pts=[(L+.039,.233,.153)]+pts+[(L+.039,-.233,.153),(L+.039,.233,.153)]
  panel('Void',pts[:-1]);pipe('Chrome',pts,.021)
  for i in range(-6,7):box('Gunmetal',(L+.051,.034*i,.368),(.016,.009,.389-.003*i*i))
  box('Tail',(L+.062,0,.564),(.013,.115,.055),0,.006)
 else:box('Gold',(L+.013,0,.442 if car==0 else .382),(.019,.055,.063),0,.009)
 box('Carbon',(-L-.036,0,.504),(.024,.422,.105),0,.007)
 # Deck lettering as geometry
 font=bpy.data.curves.new('Script','FONT');font.body=['F E R R A R I','Lamborghini','B U G A T T I'][car];font.size=.06;font.align_x='CENTER';font.extrude=.001
 o=bpy.data.objects.new('Script',font);col.objects.link(o);o.parent=parent;o.location=(-L-.052,0,.491);o.rotation_euler=(pi/2,0,-pi/2);font.materials.append(mats['Chrome'])
def export(obj):
 graph=bpy.context.evaluated_depsgraph_get()
 slots={}
 for a in obj.children:
  if a.type not in ('MESH','FONT'):continue
  b=a.evaluated_get(graph);me=b.to_mesh();me.calc_loop_triangles();mat=a.matrix_local;rot=mat.to_3x3()
  for f in me.loop_triangles:
   k=me.materials[f.material_index].name
   cache,vs,ts=slots.setdefault(k,({},[],[]));ids=[]
   for j in f.loops:
    l=me.loops[j];x,y,z=mat@me.vertices[l.vertex_index].co;nx,ny,nz=rot@me.corner_normals[j].vector
    key=tuple(round(t,6) for t in [100*x,-100*y,100*z,nx,-ny,nz])
    if key not in cache:cache[key]=len(vs);vs.append(key)
    ids.append(cache[key])
   if len(set(ids))==3:ts.append(ids)
  b.to_mesh_clear()
 return {k:(vs,ts) for k,(_,vs,ts) in slots.items()}
exec(compile((D/'cabin.py').read_text(encoding='utf-8-sig'),str(D/'cabin.py'),'exec'))
data={};fleet=[];rigs=[]
for car,name in enumerate(['Ferrari488','AventadorSV','Chiron']):
 col=bpy.data.collections.new(name);sc.collection.children.link(col)
 parent=root=empty(name,(0,(car-1)*3.7,0));fleet.append(root)
 paint=['Rosso','Verde','Bleu'][car]
 L=[2.285,2.414,2.273][car];front=[1.315,1.35,1.336][car];rear=[-1.335,-1.35,-1.376][car]
 profiles=[(-L,.919,.777,.789),(-L+.25,1.01,.809,.829),(rear,1.016,.825,.873),(-.82,.966,.773,.817),(-.17,.922,.732,.773),(.59,.935,.724,.761),(front,.992,.673,.821),(1.8,.955,.574,.703),(L-.15,.914,[.504,.455,.629][car],[.565,.515,.655][car]),(L,.87,[.469,.403,.608][car],[.479,.45,.63][car])]
 cab=[
 [(-1.65,.72,.824,.73,.53),(-.88,.79,1.115,.744,.563),(-.43,.771,1.204,.723,.608),(.29,.782,1.191,.737,.591),(.87,.824,.915,.733,.692),(1.151,.781,.711,.666,.705)],
 [(-1.66,.71,.841,.733,.566),(-.666,.814,1.122,.744,.568),(-.42,.796,1.141,.723,.613),(.26,.781,1.132,.721,.592),(1.311,.785,.679,.646,.703)],
 [(-1.63,.725,.831,.731,.501),(-.824,.784,1.088,.735,.497),(-.236,.771,1.215,.721,.56),(.375,.791,1.191,.719,.58),(.886,.806,.943,.708,.646),(1.242,.798,.695,.661,.723)]][car]
 hull();finish_body();cabin();aero()
 doors=[make_door(s) for s in [1,-1]]
 rigs.append(doors)
 pivots=[]
 for t in [front,rear]:
  for s in [1,-1]:
   parent=empty(('Front' if t>0 else 'Rear')+('L' if s>0 else 'R'),(t,s*.846,.355),root)
   if s<0:parent.rotation_euler.z=pi
   if not pivots:wheel();master=parent
   else:
    for part in master.children:
     cp=part.copy();col.objects.link(cp);cp.parent=parent
   pivots.append([t*100,-s*84.6,35.5])
 bpy.context.view_layer.update()
 data[name]=dict(body=export(root),wheel=export(master),pivots=pivots,
  doors=[dict(position=[100*d.location.x,-100*d.location.y,100*d.location.z],mesh=export(d)) for d in doors])
 print(name,sum(len(t) for v,t in data[name]['body'].values()),flush=True)
with gzip.open(D/'Fleet.json.gz','wt') as f:json.dump([palette,data],f,separators=(',',':'))
animate()
sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True
bg=next(x for x in sc.world.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.38,.44,.56,1);bg.inputs[1].default_value=.56
for loc,pow,w,h in [((1,2,5),550,6,2),((-3,-3,3),460,5,1),((4,-2,2),280,3,1),((0,4,1.5),110,5,.4)]:
 a=bpy.data.lights.new('Softbox','AREA');a.energy=pow;a.shape='RECTANGLE';a.size=w;a.size_y=h
 o=bpy.data.objects.new('Softbox',a);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Portrait');sc.camera=camera=bpy.data.objects.new('Portrait',cd);sc.collection.objects.link(camera)
camera.location=(7,8,3.3);cd.lens=74
camera.rotation_euler=(Vector((.22,0,.55))-camera.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=14;sc.cycles.use_denoising=True;sc.render.film_transparent=True
sc.render.resolution_x=800;sc.render.resolution_y=420;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.use_file_extension=True
sc.view_settings.look='AgX - Medium High Contrast'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   s=area.spaces.active;s.overlay.show_overlays=False;s.shading.color_type='MATERIAL';s.shading.show_cavity=True
   s.region_3d.view_location=(0,0,.54);s.region_3d.view_distance=6.65
   s.region_3d.view_rotation=Vector((-12,-6,-5)).to_track_quat('-Z','Y')
bpy.context.view_layer.update()
single=camera.matrix_world.copy()
camera.location=(17,8,6)
camera.rotation_euler=(Vector((0,0,.55))-camera.location).to_track_quat('-Z','Y').to_euler()
cd.lens=51
sc.render.resolution_x=2200;sc.render.resolution_y=1155
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Supercars.blend'))
bpy.ops.export_scene.gltf(filepath=str(D/'Supercars.glb'),export_apply=True,export_cameras=False,export_lights=False,export_animation_mode='SCENE')
camera.matrix_world=single;cd.lens=74
sc.render.resolution_x=800;sc.render.resolution_y=420
for obj in fleet:
 for a in fleet:
  a.users_collection[0].hide_render=a!=obj
 obj.location=(0,0,0)
 for frame in [1,36]:
  sc.frame_set(frame)
  camera.matrix_world=single;cd.lens=74
  if frame>1:
   camera.location=(4.9,9.4,3.35);cd.lens=61
   camera.rotation_euler=(Vector((.12,0,1.02))-camera.location).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=str(D/(obj.name+('Open' if frame>1 else '')+'.png'))
  bpy.ops.render.render(write_still=True)






