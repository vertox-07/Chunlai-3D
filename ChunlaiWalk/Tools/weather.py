"""Run with UE 5.9 Editor Python while ChunlaiGarden is open."""
import unreal as u, random, math, pathlib, json
root=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
lev=u.get_editor_subsystem(u.LevelEditorSubsystem)
assets=u.EditorAssetLibrary
at=u.AssetToolsHelpers.get_asset_tools()
weather='/Game/Weather'
prop=lambda o,k,v:o.set_editor_property(k,v)
get=lambda o,k:o.get_editor_property(k)
V,R,C=u.Vector,u.Rotator,u.LinearColor
ME=u.MaterialEditingLibrary
MP=u.MaterialProperty
def ob(n):return next((a for a in ed.get_all_level_actors() if a.get_actor_label()==n),None)
def newasset(name,cls,factory):
 path=weather+'/'+name
 return assets.load_asset(path) if assets.does_asset_exist(path) else at.create_asset(name,weather,cls,factory)
def save(o):assert assets.save_loaded_asset(o,False),o
def spawnweather(cls,name,loc=V(0,0,0),rot=R(0,0,0)):
 a=ob(name)
 if not a:
  a=ed.spawn_actor_from_class(cls,loc,rot)
  a.set_actor_label(name,False)
  a.set_folder_path('Weather')
 return a
mpc=newasset('MPC_Weather',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
if not get(mpc,'scalar_parameters'):
 ps=[]
 for key in ['Weather','Guide','StartedAt']:
  p=u.CollectionScalarParameter()
  prop(p,'parameter_name',key);prop(p,'default_value',0.)
  ps.append(p)
 prop(mpc,'scalar_parameters',ps); save(mpc)
def build_control():
 fac=u.BlueprintFactory()
 prop(fac,'parent_class',u.Actor)
 control=newasset('BP_CampusWeather',u.Blueprint,fac)
 ds=u.get_default_object(u.load_class(None,'/Script/BlueprintToolsets.BlueprintDslToolset'))
 path='"'+mpc.get_path_name()+'"'
 setter='(~KismetMaterialLibrary.SetScalarParameterValue~ '+path+' '
 now='(~KismetSystemLibrary.GetGameTimeInSeconds~)'
 hint=setter+'"Guide" 1.0) '+setter+'"StartedAt" '+now+')'
 entries=['(event ~self.ReceiveBeginPlay~ (cast ~MoviePipelineGameMode~ (~GameplayStatics.GetGameMode~) (:~CastFailed~ '+hint+')))','(event ~Key|H~ (:~Pressed~ '+hint+'))']
 for i,key in enumerate(['One','Two','Three','Four']):
  parts=['(event ~Key|'+key+'~ (:~Pressed~',setter+'"Weather" '+str(i)+'.0)']
  for j in range(5):
   active=(i==j or j==4 and i in (1,2))
   parts+=['(bind group%d (~GameplayStatics.GetAllActorsWithTag~ "Climate%d"))'%(j,j),
   '(for item%d group%d (~SceneComponent.SetVisibility~ (~Actor.K2_GetRootComponent~ item%d) %s true))'%(j,j,j,str(active).lower())]
  parts+=[hint,'(~KismetSystemLibrary.PrintString~ "CampusWeather %d" false true) ))'%i]
  entries.append('\n'.join(parts))
 code='\n'.join(entries).replace('~',chr(96))
 result=ds.call_method('Write',(control.get_path_name(),code,''))
 u.BlueprintEditorLibrary.compile_blueprint(control)
 assert get(control,'status')==u.BlueprintStatus.BS_UP_TO_DATE,get(control,'status')
 save(control)
 a=spawnweather(control.generated_class(),'Campus weather controls')
 prop(a,'auto_receive_input',u.AutoReceiveInput.PLAYER0)
 return result

def mat(name,unlit=True):
 m=newasset(name,u.Material,u.MaterialFactoryNew())
 ME.delete_all_material_expressions(m)
 if unlit:prop(m,'shading_model',u.MaterialShadingModel.MSM_UNLIT)
 prop(m,'two_sided',True)
 return m
def node(m,t,x,y,**kv):
 n=ME.create_material_expression(m,getattr(u,'MaterialExpression'+t),x,y)
 for k,v in kv.items():prop(n,k,v)
 return n
def wire(a,b,k='',pin=''):
 assert ME.connect_material_expressions(a,pin,b,k),(a,b,k,pin)
def finish(m,a,socket='EMISSIVE_COLOR'):
 assert ME.connect_material_property(a,'',getattr(MP,'MP_'+socket)),socket
def commit(m):
 ME.recompile_material(m);save(m)
def param(m,key='Weather',x=-970,y=0):return node(m,'CollectionParameter',x,y,collection=mpc,parameter_name=key)
def custom(m,title,code,x=-310,y=0,num=3,**inputs):
 pins=[]
 for k in inputs:
  p=u.CustomInput()
  prop(p,'input_name',k)
  pins.append(p)
 c=node(m,'Custom',x,y,description=title,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(num)),inputs=pins)
 for k,v in inputs.items():
  if isinstance(v,tuple):wire(v[0],c,k,v[1])
  else:wire(v,c,k)
 return c
def sky():
 m=mat('M_Cloudscape')
 prop(m,'is_sky',True)
 code=(root/'Tools'/'CampusSky.hlsl').read_text(encoding='utf-8-sig')
 finish(m,custom(m,'Cloud layers and sky radiance',code,Ray=node(m,'CameraVectorWS',-970,-200),Mode=param(m),Tick=node(m,'Time',-970,235)))
 commit(m)
 a=spawnweather(u.StaticMeshActor,'Weather sky dome',V(0,-10500,0))
 c=a.static_mesh_component
 c.set_mobility(u.ComponentMobility.MOVABLE)
 c.set_static_mesh(assets.load_asset('/Engine/BasicShapes/Sphere'))
 c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
 prop(c,'affect_distance_field_lighting',False)
 prop(c,'visible_in_real_time_sky_captures',True)
 a.set_actor_scale3d(V(3500,3500,3500))
 c.set_material(0,m)
 ob('High clouds').root_component.set_visibility(False)
def group(a,i):
 prop(a,'tags',['Climate%d'%i])
 a.root_component.set_mobility(u.ComponentMobility.MOVABLE)
 a.root_component.set_visibility(i==0,True)
 return a.root_component
def lighting():
 fog_config={'__name__':'campus_fog'}
 exec((root/'Tools/campus_fog.py').read_text(encoding='utf-8-sig'),fog_config)
 skyc=ob('Skylight').root_component
 skyc.set_intensity(.92)
 ob('Atmosphere').root_component.set_visibility(False)
 presets=[
 ('Sun',-35,-56,4.7,(1,.895,.761),2.3,.46,(.69,.82,1),(.36,.52,.75)),
 ('Evening',-10,-134,4.5,(1,.411,.146),2.2,.39,(.94,.66,.65),(.62,.235,.11)),
 ('Moon',-21,-169,.26,(.39,.59,1),3.1,.078,(.39,.59,1),(.014,.024,.061)),
 ('Snowfall',-33,-57,1.42,(1,.963,.903),16.,.41,(.74,.853,1),(.565,.655,.76))]
 for i,(name,pitch,yaw,power,tint,diam,fill,secondary,haze) in enumerate(presets):
  for label,rotation,strength,rgb,angle,shadows in [(name,R(0,pitch,yaw),power,tint,diam,True),('Soft skylight bounce' if not i else name+' fill',R(0,-61,148),fill,secondary,12.,False)]:
   a=spawnweather(u.DirectionalLight,label,V(0,0,5600))
   d=group(a,i)
   a.set_actor_rotation(rotation,False)
   d.set_intensity(strength);d.set_light_color(C(*rgb,1));d.set_cast_shadows(shadows)
   prop(d,'atmosphere_sun_light',False)
   prop(d,'light_source_angle',angle)
   prop(d,'indirect_lighting_intensity',1.08)
  label='Aerial haze' if not i else name+' haze'
  fog=group(spawnweather(u.ExponentialHeightFog,label),i)
  fog_config['apply_fog'](fog,label)
  fog.set_fog_height_falloff(.19)
  fog.set_fog_inscattering_color(C(*haze,1))
  fog.set_volumetric_fog(False)
 skyc.recapture_sky()
 grade=ob('Garden grade')
 settings=get(grade,'settings')
 for k,v in dict(auto_exposure_bias=.50,color_saturation=u.Vector4(1.,1.,1.,.93),color_contrast=u.Vector4(1.,1.,1.,.963),color_gamma=u.Vector4(1.,1.,1.,1.025),bloom_intensity=.31,vignette_intensity=.19).items():
  prop(settings,'override_'+k,True);prop(settings,k,v)
 prop(grade,'settings',settings)

def sheltered(file):
 return '\n'.join((root/'Tools'/name).read_text(encoding='utf-8-sig') for name in ['Shelter.hlsl',file])
def surfaces():
 code=sheltered('Snow.hlsl')
 for file in sorted((root/'Content'/'Surfaces').glob('M_*.uasset')):
  key=file.stem[2:]
  m=assets.load_asset('/Game/Surfaces/'+file.stem)
  workers=[n for n in ME.get_material_expressions(m) if get(n,'desc')=='Climate']
  if workers:
   old=next(x for x in workers if isinstance(x,u.MaterialExpressionCustom))
   base=ME.get_inputs_for_material_expression(m,old)[0]
   for n in workers:ME.delete_material_expression(m,n)
  else:base=ME.get_material_property_input_node(m,MP.MP_BASE_COLOR)
  assert base,key
  before=set(ME.get_material_expressions(m))
  mode=param(m,x=-1050,y=1120)
  pos=node(m,'WorldPosition',-1050,1350)
  if key in ('Silk','Ruby','Window'):
   if key=='Window':
    glow="""if(Mode<.5||Mode>2.5) return float3(0,0,0);
float3 v=floor((World+float3(0,0,20))/float3(375,375,340));
float r=frac(52.982*frac(dot(v,float3(.06711,.057837,.04157))));
float stripe=.77+.23*smoothstep(.04,.18,frac((World.x+World.y)/67.));
float3 light=lerp(float3(1,.481,.187),float3(1,.83,.579),r);
return light*step(.59,r)*(.43+.82*r)*stripe*(Mode>1.5?.74:.15)*saturate(1.-abs(Facing.z)*2.)*saturate((World.z-85.)*.05);"""
   else:
    glow="""float amount=Mode<.5?.095:Mode<1.5?.95:Mode<2.5?2.52:.62;
return amount*(Albedo.rgb*float3(1.,1.42,.84)+float3(.018,.009,.001));"""
   c=custom(m,'Warm interiors' if key=='Window' else 'Lantern fabric',glow,-260,1060,Albedo=base,Mode=mode,World=pos,Facing=node(m,'PixelNormalWS',-1030,1510))
   finish(m,c)
  else:
   fol=key in ('Botanical','Bud','Leaf','Laurel','Grass')
   grd=key in ('Paving','Road','Granite')
   c=custom(m,'Snow on exposed surfaces',code,-245,1020,Albedo=base,Mode=mode,World=pos,Facing=node(m,'PixelNormalWS',-1030,1510),Foliage=node(m,'Constant',-1020,1690,r=float(fol)+(key=='Grass')),Ground=node(m,'Constant',-1020,1810,r=float(grd)+(key=='Road')))
   finish(m,c,'BASE_COLOR')
   if fol:
    tint=node(m,'Multiply',-240,1410,const_b=.54)
    wire(c,tint,'A')
    finish(m,tint,'SUBSURFACE_COLOR')
  for n in ME.get_material_expressions(m):
   if n not in before:prop(n,'desc','Climate')
  commit(m)
def lamps():
 # Separate luminous lamp fixtures from their own nearby point sources.
 lamp=next(a for a in ed.get_all_level_actors() if a.get_actor_label().startswith('CL268'))
 lamp.modify()
 lamp.root_component.set_lighting_channels(False,True,False)
 for a in ed.get_all_level_actors():
  if isinstance(a,u.DirectionalLight):
   a.modify();a.root_component.set_lighting_channels(True,True,False)
 def warm(name,loc,power,reach,color):
  a=spawnweather(u.PointLight,name,V(*loc))
  a.set_actor_location(V(*loc),False,True)
  c=group(a,4)
  c.set_light_color(C(*color,1));c.set_intensity(power/43.)
  c.set_attenuation_radius(reach)
  c.set_cast_shadows(False)
  prop(c,'source_radius',17.)
  prop(c,'indirect_lighting_intensity',.66)
  prop(c,'max_draw_distance',6200.)
 for i,(x,y) in enumerate([(2380,-4836),(3435,-4662),(2610,-3125)]):
  warm('Path light %02d'%i,(x,y,336),768.,816.,(1,.55,.205))
 for j in range(6):
  t=j*math.pi/3
  warm('Silk pool %02d'%j,(2895+235*math.cos(t),-4228+235*math.sin(t),206),97.,320.,(1,.267,.067))
 warm('Pavilion interior',(2895,-4228,245),315.,493.,(1,.518,.19))

 # Preserve the coordinates of the original v30 lamps, converted from metres to centimetres.
 sites=[(x,-y,5.5) for x in (-4,9) for y in (-7,17,29,56,74,91,122) if (x,y)!=(9,91)]
 sites+=[(x,z,12.7) for x in (-93,-7) for z in (-127,-173,-221)]
 sites+=[(x,38,4.2) for x in (-10,16)]
 sites+=[(x,z,3.1) for x in (13,40) for z in (-20,-50,-80)]
 sites+=[(x,z,4.3) for x in (9,47,89) for z in (-120,-158,-190)]
 sites+=[(-46.257,7.702,3.85),(-48.91,11.022,3.41),(-48.91,3.04,3.41)]
 for i,(x,y,h) in enumerate(sites):
  warm('Campus light %02d'%i,(100*x,100*y,h*100-35),h*h*39,(h+4.95)*100,(1,.596,.317) if h<9 and i!=len(sites)-2 else (.56,.737,1.))
def garden_drift():
 # Sample CL269's four planting outlines. The outside normal points to the path.
 verts=[];normals=[];tri=[]
 for bed in json.loads((root/'Tools/Source/Beds.json').read_text()):
  rings=[]
  for (x,y),(ex,ey) in zip(bed,bed[1:]+bed[:1]):
   count=math.ceil(math.hypot(ex-x,ey-y)/.095)
   rings.extend((x+(ex-x)*k/count,y+(ey-y)*k/count) for k in range(count))
  for j,(x,y) in enumerate(rings):
   x0,y0=rings[j-1];x1,y1=rings[(j+1)%len(rings)]
   l=math.hypot(x1-x0,y1-y0)
   nx,ny=(y0-y1)/l,(x1-x0)/l
   wobble=.5+.23*math.sin(x*2.17+y*.94)+.16*math.cos(y*4.2-x*1.8)+.09*math.sin(x*13.7+y*8.4)
   h=.035+.081*wobble
   w=.12+.29*wobble
   # Cross-sections for the bank against the kerb and the lip on top of it.
   profiles=[[(.06,.14+h,.01),(.11,.14+h*.95,.15),(.11+.32*w,.14+h*.56,.37),(.11+.74*w,.14+h*.14,.20),(.11+w,.131,.07)],
             [(-.11,.43,-.92),(-.085,.468,-.48),(-.045,.476+h*.32,-.12),(.032,.474+h*.34,.06),(.083,.467+h*.14,.46),(.098,.446,.90)]]
   for cross in profiles:
    b=len(verts)
    for k,(offset,z,s) in enumerate(cross):
     verts.append(V(100*(x+offset*nx),100*(y+offset*ny),z*100))
     normals.append(V(s*nx,s*ny,math.sqrt(1.-s*s)))
     if k:
      a=b+k-1
      n=a+11 if j+1<len(rings) else a-11*j
      tri.extend((a,a+1,n,n,a+1,n+1))
 return verts,tri,normals
def winter():
 def wintermesh(label,m,vertices,indices,uv=[],seed=[],normals=[]):
  path=weather+'/SM_'+m.get_name()[2:]
  if assets.does_asset_exist(path):mesh=assets.load_asset(path)
  else:
   buf=u.GeometryScriptSimpleMeshBuffers()
   prop(buf,'vertices',vertices)
   prop(buf,'triangles',[u.IntVector(x,y,z) for x,y,z in zip(*[iter(indices)]*3)])
   prop(buf,'normals',normals or [V(0,0,1)]*len(vertices))
   prop(buf,'uv0',uv or [u.Vector2D(v.x/110.,v.y/110.) for v in vertices])
   if seed:prop(buf,'vertex_colors',[C(v.x,v.y,0,1) for v in seed])
   dm=u.DynamicMesh()
   dm.append_buffers_to_mesh(buf)
   opt=u.GeometryScriptCreateNewStaticMeshAssetOptions()
   prop(opt,'enable_collision',False);prop(opt,'enable_nanite',False)
   mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opt)
   assert mesh,result
   save(mesh)
  a=spawnweather(u.StaticMeshActor,label)
  c=group(a,3)
  c.set_static_mesh(mesh)
  c.set_material(0,m)
  c.set_collision_profile_name('NoCollision')
  c.set_cast_shadow(False)
  prop(c,'affect_distance_field_lighting',False)
  return c
 m=mat('M_SnowBank',False)
 finish(m,node(m,'Constant3Vector',-275,0,constant=C(.71,.82,.94,1.)),'BASE_COLOR')
 finish(m,node(m,'Constant',-275,175,r=.88),'ROUGHNESS')
 commit(m)
 bank=json.loads((root/'Tools'/'Source'/'SnowBanks.json').read_text())
 def coords(key,k):
  seq=bank[key]
  return [V(x*k,z*k,y*k) for x,y,z in zip(*[iter(seq)]*3)]
 wintermesh('Snowdrifts along the pergola',m,coords('xyz',100),bank['idx'],normals=coords('norm',1))
 curb=mat('M_GardenSnow',False)
 detail='float2 p=World.xy; float g=frac(52.982*frac(dot(floor(p*1.64),float2(.06711,.005837)))); return float3(.76,.835,.91)*(.91+.072*g+.028*sin(p.x*.16+p.y*.23))*lerp(.65,1.,smoothstep(13.,18.,World.z));'
 finish(curb,custom(curb,'Wind packed snow',detail,World=node(curb,'WorldPosition',-850,0)),'BASE_COLOR')
 finish(curb,node(curb,'Constant',-275,175,r=.91),'ROUGHNESS')
 commit(curb)
 vs,idx,no=garden_drift()
 wintermesh('Garden kerb snow',curb,vs,idx,normals=no)
 m=mat('M_Snowfall')
 prop(m,'blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 pos=node(m,'WorldPosition',-1210,50,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
 uv=node(m,'TextureCoordinate',-1140,320)
 seed=node(m,'VertexColor',-1140,500)
 code=sheltered('Flurries.hlsl')
 wpo=custom(m,'Airborne snow',code,-510,155,World=pos,Tex=uv,Rand=seed,Tick=node(m,'Time',-1140,700),Eye=node(m,'CameraPositionWS',-1140,880))
 finish(m,wpo,'WORLD_POSITION_OFFSET')
 finish(m,custom(m,'Feathered ice crystal','return (1.-smoothstep(.06,.51,length(Tex.xy-.5)))*(.71+.27*Rand.r);',-515,-120,1,Tex=uv,Rand=seed),'OPACITY')
 finish(m,node(m,'Constant3Vector',-509,-335,constant=C(1.18,1.31,1.46,1)))
 commit(m)
 rng=random.Random(90)
 vs=[];uvs=[];seeds=[];ind=[]
 for j in range(7500):
  p=V(rng.uniform(-1320,1320),rng.uniform(-1320,1320),rng.uniform(-775,775))
  seed=u.Vector2D(rng.random(),rng.random())
  for x,y in ((0,0),(1,0),(1,1),(0,1)):
   vs.append(p+V(2*x-1,2*y-1,0));uvs.append(u.Vector2D(x,y));seeds.append(seed)
  ind.extend([4*j+k for k in (0,1,2,0,2,3)])
 c=wintermesh('Windborne flakes',m,vs,ind,uvs,seeds)
 prop(c,'bounds_scale',35.)

def guide():
 if (root/'Tools'/'Source'/'CampusGuide.png').exists():
  t=u.AssetImportTask()
  t.set_editor_properties(dict(filename=str(root/'Tools'/'Source'/'CampusGuide.png'),destination_path=weather,automated=True,replace_existing=True,save=True))
  at.import_asset_tasks([t])
 tex=assets.load_asset(weather+'/CampusGuide')
 prop(tex,'compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
 prop(tex,'srgb',False)
 prop(tex,'never_stream',True)
 prop(tex,'mip_gen_settings',u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
 save(tex)
 m=mat('M_WeatherGuide')
 prop(m,'material_domain',u.MaterialDomain.MD_POST_PROCESS)
 prop(m,'blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
 code="""float fade=Enabled*(1.-smoothstep(5.5,6.3,Tick-Start));
float w=min(Size.x*.90,clamp(Size.y*.72,530.,1190.));
float2 dims=float2(w,w*.125);
float2 uv=(Screen.xy-float2(.5,.958))*Size.xy/dims+float2(.5,1.);
bool upper=uv.y<0.;
if(upper) uv.y+=.87;
if(fade<=0. || any(uv<0.) || any(uv>1.)) return Scene.rgb;
float row=upper?round(Mode):4.+round(Navigation);
float4 bar=Texture2DSampleLevel(Atlas,AtlasSampler,float2(uv.x,(uv.y+row)*.125),max(0.,log2(2048./w)-.28));
if(!upper && Navigation>1.5 && abs(uv.y-.783)<.015 && abs(uv.x-.5)<.45)
 bar.rgb=(uv.x-.05<.90*Progress)?float3(1.,.88,.64):float3(.28,.33,.39);
return lerp(Scene.rgb,bar.rgb,bar.a*fade);"""
 nav=assets.load_asset(weather+'/MPC_Navigation')
 def info(k,y):return node(m,'CollectionParameter',-970,y,collection=nav,parameter_name=k)
 c=custom(m,'Weather legend',code,-300,0,Navigation=info('CameraMode',1140),Progress=info('Progress',1340),Scene=(node(m,'SceneTexture',-860,-600,scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0),'Color'),Screen=(node(m,'ScreenPosition',-860,-280),'ViewportUV'),Size=node(m,'ViewSize',-860,-100),Atlas=node(m,'TextureObject',-860,70,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),Tick=node(m,'Time',-860,390),Mode=param(m,y=560),Enabled=param(m,'Guide',y=760),Start=param(m,'StartedAt',y=950))
 finish(m,c);commit(m)
 ob('Garden grade').add_or_update_blendable(m,1.)
def build_weather():
 assert lev.get_current_level().get_path_name().startswith('/Game/Maps/ChunlaiGarden.')
 build_control()
 flight={**globals(),'__name__':'flight'}
 exec((root/'Tools/flight.py').read_text(encoding='utf-8-sig'),flight)
 flight['route_curves']()
 flight['build_flight']()
 sky();lighting();lamps();surfaces();winter();guide()
 finishes={**globals(),'__name__':'finish'}
 exec((root/'Tools/finish.py').read_text(encoding='utf-8-sig'),finishes)
 finishes['finish_campus']()
 ed.set_selected_level_actors([])
 assert lev.save_current_level()
if __name__=='__main__' and 'tickweather' not in globals():build_weather()
