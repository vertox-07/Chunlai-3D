"""UE5 editor authoring. Load weather.py's helpers first. Run finish_campus after the reflection captures exist."""
detail='/Game/Finishes'
def cl(i):
 return next(a for a in ed.get_all_level_actors() if a.get_actor_label().startswith('CL%03d'%i))
def surface(k):return assets.load_asset('/Game/Surfaces/M_'+k)
def decor(name,cls,factory):
 path=detail+'/'+name
 return assets.load_asset(path) if assets.does_asset_exist(path) else at.create_asset(name,detail,cls,factory)
def refresh(name,unlit=False):
 m=decor('M_'+name,u.Material,u.MaterialFactoryNew())
 ME.delete_all_material_expressions(m)
 prop(m,'shading_model',u.MaterialShadingModel.MSM_UNLIT if unlit else u.MaterialShadingModel.MSM_DEFAULT_LIT)
 prop(m,'two_sided',True)
 return m
def scalar(m,key,value,y):
 finish(m,node(m,'Constant',-260,y,r=value),key)
def coat():
 for key,weight,strength in [('Plaster',.055,.23),('Stone',.39,.27),('Rock',.64,.33)]:
  m=surface(key)
  nodes=ME.get_material_expressions(m)
  previous=[n for n in nodes if get(n,'desc')=='Finish']
  vertex=next(n for n in nodes if isinstance(n,u.MaterialExpressionVertexColor))
  col=next(n for n in nodes if isinstance(n,u.MaterialExpressionTextureSample) and get(n,'sampler_type')==u.MaterialSamplerType.SAMPLERTYPE_COLOR)
  normal=next(n for n in nodes if isinstance(n,u.MaterialExpressionConstant3Vector))
  prop(normal,'constant',C(strength,strength,1.,1.))
  snow=next(n for n in nodes if isinstance(n,u.MaterialExpressionCustom) and get(n,'desc')=='Climate')
  pos=node(m,'WorldPosition',-1570,-690)
  # The finish is tinted in linear space. Don't stretch the old rain streaks over entire storeys.
  code="""float3 v=Paint.rgb;
float2 q=(World.xy+World.z*float2(.737,.923))*.97;
float grain=frac(52.982*frac(dot(floor(q),float2(.06711,.005837))))-.5;
float aa=1.-smoothstep(.45,1.7,length(fwidth(q)));
float3 t=lerp(float3(.75,.75,.75),TextureRGB.rgb,WEIGHT);
return v*t*(1.+.034*grain*aa);""".replace('WEIGHT',str(weight))
  if key=='Plaster':
   code=code.replace('float2 q=', '''float ochre=smoothstep(.28,.51,v.r-v.b)*smoothstep(.07,.16,v.g-v.b);
v*=lerp(float3(1.03,1.04,1.045),float3(1.02,1.01,.79),ochre);
float2 q=''')
  base=custom(m,'Fine mineral finish',code,-640,-400,Paint=vertex,TextureRGB=col,World=pos)
  for n in (pos,base):prop(n,'desc','Finish')
  wire(base,snow,'Albedo')
  for n in previous:ME.delete_material_expression(m,n)
  commit(m)
def capture_views():
 # Each cube is captured from the actual level. No scene capture runs during play.
 rt=decor('RT_Survey',u.TextureRenderTargetCube,u.TextureRenderTargetCubeFactoryNew())
 prop(rt,'size_x',512);prop(rt,'hdr',True)
 cam=ed.spawn_actor_from_class(u.SceneCaptureCube,V(0,0,500),R(),transient=True)
 try:
  c=cam.capture_component_cube
  prop(c,'capture_every_frame',False);prop(c,'capture_on_movement',False)
  prop(c,'texture_target',rt)
  prop(c,'capture_source',u.SceneCaptureSource.SCS_SCENE_COLOR_HDR_NO_ALPHA)
  for k,loc in [('Court',(7310,-3690,540)),('Garden',(3280,-2960,480)),('Entry',(284,3970,250)),('Inner',(284,2950,320)),('Science',(-6510,660,640))]:
   if assets.does_asset_exist(detail+'/Env_'+k):continue
   cam.set_actor_location(V(*loc),False,True)
   c.capture_scene()
   probe=u.RenderingLibrary.render_target_create_static_texture_cube_editor_only(rt,detail+'/Env_'+k,u.TextureCompressionSettings.TC_HDR_COMPRESSED,u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
   assert probe,k
   save(probe)
 finally:
  ed.destroy_actor(cam)
 ed.set_selected_level_actors([])

def glazing():
 m=surface('Window')
 previous=[n for n in ME.get_material_expressions(m) if get(n,'desc')=='Reflection']
 old=set(ME.get_material_expressions(m))
 glow=next(n for n in old if isinstance(n,u.MaterialExpressionCustom) and get(n,'desc')=='Climate')
 base=ME.get_material_property_input_node(m,MP.MP_BASE_COLOR)
 for k,v in [('ROUGHNESS',.082),('METALLIC',.47),('SPECULAR',.78)]:
  prop(ME.get_material_property_input_node(m,getattr(MP,'MP_'+k)),'r',v)
 for n in ME.get_inputs_for_material_expression(m,base):
  if isinstance(n,u.MaterialExpressionConstant):prop(n,'r',.86)
 cubes={k:node(m,'TextureObject',-1420,1950+285*j,texture=assets.load_asset(detail+'/Env_'+k),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR) for j,k in enumerate(['Court','Garden','Entry','Inner','Science'])}
 code=(root/'Tools/Glass.hlsl').read_text(encoding='utf-8-sig')
 c=custom(m,'Fresnel and campus reflections',code,-390,2060,Glow=glow,World=node(m,'WorldPosition',-860,2020),Facing=node(m,'PixelNormalWS',-860,2190),ViewDir=node(m,'CameraVectorWS',-860,2350),Mode=param(m,y=2520),**cubes)
 finish(m,c)
 for n in set(ME.get_material_expressions(m))-old:prop(n,'desc','Reflection')
 for n in previous:ME.delete_material_expression(m,n)
 commit(m)

def piece(dm,index,vertices,normals,uv,colors,tri):
 buf=u.GeometryScriptSimpleMeshBuffers()
 buf.set_editor_properties(dict(vertices=vertices,triangles=tri,normals=normals,uv0=uv,vertex_colors=colors))
 dm.append_buffers_to_mesh(buf,index)
def bake(name,dm,solid=False):
 path=detail+'/SM_'+name
 if assets.does_asset_exist(path):return assets.load_asset(path)
 options=u.GeometryScriptCreateNewStaticMeshAssetOptions()
 prop(options,'enable_collision',solid)
 prop(options,'enable_nanite',False)
 if solid:prop(options,'collision_mode',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
 mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,options)
 assert mesh,result
 save(mesh)
 return mesh
def dry_gate():
 # Build CL069 and CL208 from the original geometry without frozen streams or splash rings.
 import struct
 data=(root/'Tools/Source/GateDry.glb').read_bytes()
 length=struct.unpack_from('<I',data,12)[0]
 doc=json.loads(data[20:20+length])
 def array(i):
  a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
  start=28+length+b['byteOffset']
  fmt={'VEC2':'ff','VEC3':'fff','VEC4':'ffff','SCALAR':'III'}[a['type']]
  return struct.iter_unpack('<'+fmt,data[start:start+b['byteLength']])
 for src,i in zip(doc['meshes'],[69,208]):
  dm=u.DynamicMesh()
  names=[]
  for j,q in enumerate(src['primitives']):
   names.append(doc['materials'][q['material']]['name'][4:])
   attr=q['attributes']
   verts=[V(100*x,100*z,100*y) for x,y,z in array(attr['POSITION'])]
   norms=[V(x,z,y) for x,y,z in array(attr['NORMAL'])]
   uv=[u.Vector2D(*t) for t in array(attr['TEXCOORD_0'])]
   colors=[C(*t) for t in array(attr['COLOR_0'])]
   tri=[u.IntVector(*t) for t in array(q['indices'])]
   piece(dm,j,verts,norms,uv,colors,tri)
  mesh=bake('Gate'+str(i),dm,i==69)
  assert len(get(mesh,'static_materials'))==len(names),(names,len(get(mesh,'static_materials')))
  a=cl(i);c=a.root_component
  a.modify();c.modify()
  c.set_static_mesh(mesh)
  for j,name in enumerate(names):
   m=assets.load_asset(detail+'/M_'+name) if name in ('Basin','Lamp','Metal') else surface(name)
   assert m,name
   c.set_material(j,m)
  if i==69:assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_collision_complexity(mesh)==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
def pool():
 m=refresh('Metal')
 finish(m,node(m,'VertexColor',-480,0),'BASE_COLOR')
 scalar(m,'ROUGHNESS',.26,170);scalar(m,'METALLIC',.84,320)
 commit(m)
 m=refresh('Lamp',True)
 finish(m,custom(m,'Basin lights','return float3(.46,.86,1.)*(Mode>1.5&&Mode<2.5?3.6:.66);',Mode=param(m)))
 commit(m)
 m=refresh('Basin')
 code=(root/'Tools/Pool.hlsl').read_text()
 pos=node(m,'WorldPosition',-1150,-180,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
 tick=node(m,'Time',-1150,80)
 prop(m,'tangent_space_normal',False)
 for k,y,expression in [('NORMAL',0,'normalize(float3(-slope,1.))'),('WORLD_POSITION_OFFSET',380,'float3(0.,0.,height)'),('BASE_COLOR',760,'lerp(float3(.012,.069,.083),float3(.56,.79,.83),foam)')]:
  finish(m,custom(m,'Impact ripples',code+'\nreturn '+expression+';',-540,y,World=pos,Tick=tick),k)
 scalar(m,'SPECULAR',.75,1120);scalar(m,'ROUGHNESS',.095,1290)
 scalar(m,'METALLIC',.32,1430)
 finish(m,custom(m,'Underwater light pools','''float2 p=World.xy-float2(284.,3771.);
 p.x=frac(p.x/125.+.5)*125.-62.5;
 float d=length(p);
 return (Mode>1.5&&Mode<2.5?1.35:.11)*float3(.17,.68,.88)*exp(-.0025*d*d)*(.85+.15*sin(Tick*9.+World.x*.26));''',-540,1640,World=pos,Tick=tick,Mode=param(m,y=1490)))
 commit(m)
def jets_geometry(nozzles):
 # Surface swept along a ballistic centreline. Each ring lies normal to its tangent.
 verts=[];uv=[];normals=[];colors=[];faces=[]
 rng=random.Random(739)
 def stream(x,y,z,dx,dy,h,r,low,phase):
  sides=8;steps=24 if low else 66
  offset=len(verts)
  d=math.hypot(dx,dy)
  for j in range(steps+1):
   t=j/steps
   slope=4*h*(1-2*t)+35-z
   norm=math.hypot(d,slope)
   for k in range(sides):
    a=math.tau*k/sides
    ca,sa=math.cos(a),math.sin(a)
    nx,ny,nz=dy/d*ca+dx/d*slope/norm*sa,-dx/d*ca+dy/d*slope/norm*sa,-d/norm*sa
    radius=r*(.92+.34*math.sin(t*math.pi))*(.90+.21*rng.random())
    verts.append(V(x+t*dx+radius*nx,y+t*dy+radius*ny,z+(35-z)*t+4*h*t*(1-t)+radius*nz))
    normals.append(V(nx,ny,nz))
    colors.append(C(phase,float(low),0.,1.))
    uv.append(u.Vector2D(t,k/sides))
    if j<steps:
     b=offset+j*sides;v=b+k;w=b+(k+1)%sides
     faces.extend([u.IntVector(v,w,v+sides),u.IntVector(w,w+sides,v+sides)])
 for j,(x,y,z) in enumerate(nozzles):
  stream(x,y,z,0.,57.,222.+9*math.cos(j*1.22),1.04,False,j/34)
 for j in range(7):
  for k in range(9):
   theta=k*math.tau/9
   stream(125*(j-3),371.,37.,math.sin(theta)*15.,math.cos(theta)*12.,rng.uniform(17.,31.),.78,True,rng.random())
 dm=u.DynamicMesh()
 piece(dm,0,verts,normals,uv,colors,faces)
 return bake('JetRibbons',dm)
def drops_geometry(nozzles):
 verts=[];uv=[];normals=[];colors=[];faces=[]
 rng=random.Random(222)
 def drops(x,y,z,low,count):
  for j in range(count):
   a,b,c=rng.random(),rng.random(),rng.random()
   spray=a>=.4
   cx=x+rng.uniform(-3.,3.) if spray else x
   cy=y+(57. if spray and not low else 0.)
   cz=36. if spray else z
   base=len(verts)
   for u1,v in ((0,0),(1,0),(1,1),(0,1)):
    verts.append(V(cx+2*u1-1,cy+2*v-1,cz))
    uv.append(u.Vector2D(u1,v));normals.append(V(0,0,1))
    colors.append(C(a,b,float(low),c))
   faces.extend([u.IntVector(base,base+1,base+2),u.IntVector(base,base+2,base+3)])
 for x,y,z in nozzles:drops(x,y,z,False,73)
 for j in range(7):drops(125*(j-3),371.,37.,True,115)
 dm=u.DynamicMesh()
 piece(dm,0,verts,normals,uv,colors,faces)
 return bake('JetSpray',dm)
def water_effects():
 nozzles=json.loads((root/'Tools/Source/Nozzles.json').read_text())
 for isdrop in (False,True):
  name='Drops' if isdrop else 'Jet'
  m=refresh(name,True)
  prop(m,'blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
  tick=node(m,'Time',-1370,420)
  seed=node(m,'VertexColor',-1370,230)
  uv=node(m,'TextureCoordinate',-1370,0)
  code=(root/'Tools'/(name+'.hlsl')).read_text()
  pins=dict(Tick=tick,Tex=uv,Seed=seed)
  if isdrop:
   # VertexColor's primary output is RGB. The alpha channel is the drop size.
   pins.update(World=node(m,'WorldPosition',-1370,630,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),Eye=node(m,'CameraPositionWS',-1370,820),SizeSeed=(seed,'A'))
   code=code.replace('Seed.a','SizeSeed')
  finish(m,custom(m,'Ballistic motion',code,-670,520,**pins),'WORLD_POSITION_OFFSET')
  inputs=dict(Tick=tick,Tex=uv,Seed=seed,Mode=param(m,y=-420))
  common="""float lamp=Mode<.5?1.0:Mode<1.5?.84:Mode<2.5?.61:.84;
 float3 cool=Mode<.5?float3(.78,.94,1.):Mode<1.5?float3(1.,.77,.58):Mode<2.5?float3(.34,.81,1.):float3(.82,.93,1.);"""
  if isdrop:
   common+="""
 float rad=length(Tex.xy-.5);
 float shine=.5+.5*cos(Tick*14.+Seed.g*25.);
 float opacity=(1.-smoothstep(.22,.5,rad))*(.59+shine*.37);
 float3 col=cool*lamp*(.64+shine*1.22);"""
  else:
   inputs.update(Facing=node(m,'PixelNormalWS',-1350,-540),EyeRay=node(m,'CameraVectorWS',-1350,-760))
   common+="""
 float p=Tick-Tex.x*lerp(1.36,.45,Seed.g);
 float rip=.5+.5*sin(p*66.+Seed.r*41.+1.56*sin(p*19.+Seed.r*17.));
 float edge=pow(1.-saturate(abs(dot(Facing,EyeRay))),2.);
 float breakUp=smoothstep(.24,.63,Tex.x);
 float sparkle=pow(rip,5.);
 float opacity=lerp(.65,.28,breakUp)+edge*.25+.27*sparkle;
 float3 col=cool*lamp*(.26+.63*edge+1.18*sparkle+.14*sin(p*44.+Seed.r*62.));"""
  finish(m,custom(m,'Moving glints',common+'\nreturn col;',-670,-600,**inputs))
  finish(m,custom(m,'Water clarity',common+'\nreturn saturate(opacity);',-670,-50,1,**inputs),'OPACITY')
  commit(m)
  label='Fountain spray' if isdrop else 'Fountain streams'
  a=ob(label)
  if not a:
   a=ed.spawn_actor_from_class(u.StaticMeshActor,cl(69).get_actor_location())
   a.set_actor_label(label,False);a.set_folder_path('Campus/Fountain')
  c=a.static_mesh_component
  c.set_mobility(u.ComponentMobility.MOVABLE)
  if not c.static_mesh:c.set_static_mesh(drops_geometry(nozzles) if isdrop else jets_geometry(nozzles))
  c.set_material(0,m)
  c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
  prop(c,'bounds_scale',3.);prop(c,'affect_distance_field_lighting',False)
  prop(c,'translucency_sort_priority',2 if isdrop else 1)
 ed.set_selected_level_actors([])

def entrance():
 # The illuminated LED face and the dark stone are in CL068's shared colour slot.
 path=detail+'/M_Entrance'
 m=assets.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset('/Game/Surfaces/M_Plain',path)
 for n in ME.get_material_expressions(m):
  if get(n,'desc')=='Entrance':ME.delete_material_expression(m,n)
 old=set(ME.get_material_expressions(m))
 original=next(n for n in old if isinstance(n,u.MaterialExpressionCustom) and get(n,'desc')=='Climate')
 pos=node(m,'WorldPosition',-1320,-690)
 stone="""float3 p=World;
float2 q=float2(p.x+p.y,p.z);
float g=frac(52.982*frac(dot(floor(q*1.31),float2(.06711,.005837))));
float micro=(g-.5)*.24*(1.-smoothstep(.3,2.,length(fwidth(q))));
float seam=1.-smoothstep(.04,.24,abs(frac((p.z-12.)/92.+.5)-.5)*92.);
float k=1.+micro+.023*sin(q.x*.21+q.y*.23)+.03*cos(q.x*.065-q.y*.04)-.15*seam;
float mask=(1.-smoothstep(.11,.2,Paint.r))*step(.041,Paint.r)*step(Paint.g,Paint.r);
return Base.rgb*lerp(float3(1.,1.,1.),float3(1.24,1.08,1.04)*k,mask);"""
 paint=next(n for n in old if isinstance(n,u.MaterialExpressionVertexColor))
 finish(m,custom(m,'Gate granite',stone,-340,-820,World=pos,Base=original,Paint=paint),'BASE_COLOR')
 led="""if (abs(World.x-284.)>438. || World.y<3705.9 || World.y>3710. || World.z<558. || World.z>745.) return float3(0.,0.,0.);
float3 light=Paint.r>.26 && Paint.g<.03 ? float3(1.,.024,.017): Paint.g>.6 ? Paint.rgb*.55 : float3(0.,0.,0.);
return light*(Mode<.5?.62:Mode<1.5?.88:Mode<2.5?1.42:.69);"""
 finish(m,custom(m,'LED lettering',led,-340,-1210,World=pos,Paint=paint,Mode=param(m,y=-1440)))
 for n in set(ME.get_material_expressions(m))-old:prop(n,'desc','Entrance')
 commit(m)
 c=cl(68).root_component
 c.modify()
 slot=list(map(str,c.get_material_slot_names())).index('SlotPlain')
 c.set_material(slot,m)
def finish_campus():
 assert lev.get_current_level().get_path_name().startswith('/Game/Maps/ChunlaiGarden.')
 coat()
 if any(not assets.does_asset_exist(detail+'/Env_'+k) for k in ['Court','Garden','Entry','Inner','Science']):capture_views()
 glazing()
 entrance()
 pool()
 dry_gate()
 water_effects()
 assert lev.save_current_level()
