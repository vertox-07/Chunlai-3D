"""Run in the UE 5.9 editor, with ChunlaiGarden loaded."""
import gzip
garage=root/'Tools/Garage'
folder='/Game/Garage'
def carasset(name,cls,fac):
 path=folder+'/'+name
 return assets.load_asset(path) if assets.does_asset_exist(path) else at.create_asset(name,folder,cls,fac)
def makecars():
 with gzip.open(garage/'Fleet.json.gz','rt') as f:palette,fleet=json.load(f)
 finishes={}
 for k,(r,g,b,metal,rough) in palette.items():
  m=finishes[k]=carasset('M_'+k,u.Material,u.MaterialFactoryNew())
  if ME.get_material_expressions(m) and k not in ('LCD','Suede','Saddle','Ivory','Alloy'):continue
  ME.delete_all_material_expressions(m)
  prop(m,'two_sided',True)
  finish(m,node(m,'Constant3Vector',-375,0,constant=C(r,g,b,1.)),'BASE_COLOR')
  for j,(pin,v) in enumerate([('METALLIC',metal),('ROUGHNESS',rough)]):finish(m,node(m,'Constant',-300,175+j*150,r=v),pin)
  if k in ['Tail','Led','LCD']:finish(m,node(m,'Constant3Vector',-310,555,constant=C(4*r,4*g,4*b,1.)))
  if k=='Tint':
   prop(m,'blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
   prop(m,'translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
   finish(m,node(m,'Constant',-300,510,r=.54),'OPACITY')
  commit(m)
 def bake(name,parts):
  path=folder+'/SM_'+name
  if assets.does_asset_exist(path):return assets.load_asset(path)
  dm=u.DynamicMesh()
  slots=[]
  for i,(key,(vs,ts)) in enumerate(parts.items()):
   buf=u.GeometryScriptSimpleMeshBuffers()
   buf.set_editor_properties(dict(vertices=[V(*p[:3]) for p in vs],normals=[V(*p[3:]) for p in vs],uv0=[u.Vector2D((p[0]+p[1]*.53)/100,(p[2]+p[1]*.43)/100) for p in vs],triangles=[u.IntVector(*t) for t in ts]))
   dm.append_buffers_to_mesh(buf,i)
   slot=u.StaticMaterial()
   slot.set_editor_properties(dict(material_interface=finishes[key],material_slot_name=key))
   slots.append(slot)
  opt=u.GeometryScriptCreateNewStaticMeshAssetOptions()
  opt.set_editor_properties(dict(enable_collision=False,enable_nanite=False,enable_recompute_normals=False,enable_recompute_tangents=True))
  sm,status=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opt)
  assert sm,status
  prop(sm,'static_materials',slots)
  save(sm)
  return sm
 def place(label,mesh,tags,pos,rot=R(),parent=None):
  a=ob(label)
  if not a:
   a=ed.spawn_actor_from_class(u.StaticMeshActor,V(0,0,0))
   a.set_actor_label(label,False);a.set_folder_path('Garage')
  c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
  c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision')
  prop(c,'affect_distance_field_lighting',False)
  prop(a,'tags',tags)
  if parent:
   ar=u.AttachmentRule.KEEP_RELATIVE
   if a.get_attach_parent_actor()!=parent:assert a.attach_to_actor(parent,'',ar,ar,ar,False)
   c.set_relative_location_and_rotation(V(*pos),rot,False,True)
  else:a.set_actor_location_and_rotation(V(*pos),rot,False,True)
  return a
 def brakes(parts,paint):
  # Only the hub and the stationary caliper use this finish. Coordinates
  # are relative to the axle, in cm. Keep the centre cap on the spinning mesh.
  vs,ts=parts.pop(paint)
  fixed={}
  for is_fixed,dst in [(False,parts),(True,fixed)]:
   ids={j:idx for idx,j in enumerate(j for j,v in enumerate(vs) if (v[0]<-10)==is_fixed)}
   if ids:
    dst[paint]=([vs[j] for j in ids],[[ids[j] for j in t] for t in ts if t[0] in ids])
  assert fixed and sum(len(d[paint][1]) for d in (parts,fixed) if paint in d)==len(ts)
  return fixed
 contact=carasset('M_Underbody',u.Material,u.MaterialFactoryNew())
 ME.delete_all_material_expressions(contact)
 prop(contact,'blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 prop(contact,'shading_model',u.MaterialShadingModel.MSM_UNLIT)
 prop(contact,'translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
 finish(contact,node(contact,'Constant3Vector',-290,-150,constant=C(0.,0.,0.,1.)))
 finish(contact,custom(contact,'Tyre and chassis contact',"""
float2 p=abs(Coord.xy-.5)*float2(5.9,2.94);
float2 d=max(p-float2(1.78,.59),0.);
float belly=1.-smoothstep(.12,.76,length(d));
float2 tyre=(p-float2(1.35,.846))/float2(.44,.32);
float foot=exp2(-3.3*dot(tyre,tyre));
return 1.-(1.-.62*belly)*(1.-.86*foot);
""",-380,130,1,Coord=node(contact,'TextureCoordinate',-820,125)),'OPACITY')
 commit(contact)
 for i,(name,src) in enumerate(fleet.items()):
  caliper=bake(name+'Caliper',brakes(src['wheel'],['Gold','Rosso','Bleu'][i]))
  chassis=bake(name+'Cockpit',src['body']);wheel=bake(name+'Rim',src['wheel'])
  body=place(name,chassis,['Supercar','Model'+str(i+1)],(-1100+350*i,4250,12),R(0,0,87))
  for j,p in enumerate(src['pivots']):
   place(name+' '+str(j),wheel,['Rim'+str(j)],p,R(0,0,180 if j%2 else 0),body)
   brake=place(name+' Caliper '+str(j),caliper,['Caliper','Rim'+str(j)],p,R(0,0,180 if j%2 else 0),body)
   brake.set_actor_scale3d(V(-1 if j%2 else 1,1,1))
  patch=place(name+' Contact',assets.load_asset('/Engine/BasicShapes/Plane'),['Contact'],(0,0,2.3),R(),body)
  patch.set_actor_scale3d(V(5.9,2.94,1))
  patch.static_mesh_component.set_cast_shadow(False)
  patch.static_mesh_component.set_material(0,contact)
  for side,d in zip(('Left','Right'),src['doors']):
   tag='Door'+side
   place(name+' '+tag,bake(name+tag,d['mesh']),['Scissor',tag],d['position'],R(),body)
  u.log('Garage installed '+name)
 ed.set_selected_level_actors([])
 assert lev.save_current_level()

def dashboard():
 se=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 for label in ('Ferrari488','AventadorSV','Chiron'):
  a=ob(label);c=a.static_mesh_component;sm=c.static_mesh
  if se.get_simple_collision_count(sm)==0:
   assert se.add_simple_collisions(sm,u.ScriptingCollisionShapeType.BOX)>=0
   save(sm)
  c.set_collision_profile_name('BlockAllDynamic')
  a.set_actor_enable_collision(False)
 controls=carasset('MPC_Drive',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
 fields=['Menu','Hover','Prompt','Speed']
 if not get(controls,'scalar_parameters'):
  params=[]
  for name in fields:
   p=u.CollectionScalarParameter()
   prop(p,'parameter_name',name);prop(p,'default_value',0.0)
   params.append(p)
  prop(controls,'scalar_parameters',params);save(controls)
 t=u.AssetImportTask()
 t.set_editor_properties(dict(filename=str(garage/'GarageUI.png'),destination_path=folder,automated=True,replace_existing=True,save=True))
 at.import_asset_tasks([t])
 tex=assets.load_asset(folder+'/GarageUI')
 prop(tex,'compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
 prop(tex,'srgb',False);prop(tex,'never_stream',True)
 prop(tex,'mip_gen_settings',u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
 save(tex)
 m=carasset('M_Dashboard',u.Material,u.MaterialFactoryNew())
 ME.delete_all_material_expressions(m)
 prop(m,'material_domain',u.MaterialDomain.MD_POST_PROCESS)
 prop(m,'blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
 prop(m,'blendable_priority',10)
 code=(garage/'Dashboard.hlsl').read_text()
 params={n:node(m,'CollectionParameter',-990,470+170*i,collection=controls,parameter_name=n) for i,n in enumerate(fields)}
 finish(m,custom(m,'Garage and digital speedometer',code,-250,0,Scene=(node(m,'SceneTexture',-890,-480,scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0),'Color'),Screen=(node(m,'ScreenPosition',-890,-200),'ViewportUV'),Size=node(m,'ViewSize',-890,0),Atlas=node(m,'TextureObject',-890,190,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),**params))
 commit(m)
 ob('Garden grade').add_or_update_blendable(m,1.)
 ed.set_selected_level_actors([]);assert lev.save_current_level()

