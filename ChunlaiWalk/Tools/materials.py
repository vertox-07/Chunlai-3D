import unreal as u
ME=u.MaterialEditingLibrary
asset=u.EditorAssetLibrary
ats=u.AssetToolsHelpers.get_asset_tools()
def prop(o,k,v):o.set_editor_property(k,v)
def get(o,k):return o.get_editor_property(k)
def save(o):asset.save_loaded_asset(o,False)
def load(p):return asset.load_asset('/Game/'+p)
def optional(o,k,v):
 try:prop(o,k,v)
 except Exception as e:announce(str(e))
def surface(group,image,rough,k=1.,normal=.55,metal=0.):
 name='M_'+group
 path='/Game/Surfaces'
 exists=asset.does_asset_exist(path+'/'+name)
 mat=asset.load_asset(path+'/'+name) if exists else ats.create_asset(name,path,u.Material,u.MaterialFactoryNew())
 if exists: ME.delete_all_material_expressions(mat)
 prop(mat,'two_sided',True)
 def expr(kind,x,y,**p):
  a=ME.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
  for key,value in p.items():prop(a,key,value)
  return a
 def link(a,b,sock='',output=''):
  if not ME.connect_material_expressions(a,output,b,sock):raise RuntimeError(str((a,b,sock,output)))
 def put(a,sock):
  if not ME.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+sock)):raise RuntimeError(sock)
 def scalar(i,x,y):return expr('Constant',x,y,r=float(i))
 def mul(a,b,x,y):
  r=expr('Multiply',x,y)
  link(a,r,'A');link(b,r,'B')
  return r
 col=expr('VertexColor',-1220,-280)
 if image:
  def sample(nm,isnormal,y):
   tex=load('Textures/'+nm)
   assert tex,nm
   if isnormal and (get(tex,'srgb') or get(tex,'compression_settings')!=u.TextureCompressionSettings.TC_NORMALMAP):
    prop(tex,'compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
    prop(tex,'srgb',False)
    save(tex)
   st=u.MaterialSamplerType.SAMPLERTYPE_NORMAL if isnormal else u.MaterialSamplerType.SAMPLERTYPE_COLOR
   return expr('TextureSample',-1210,y,texture=tex,sampler_type=st)
  custom=image in ('Slate','Cedar','Blade','Satin','RenderCoat','DressedStone')
  albedo=sample(image if image in ('Laurel','Windows') else image+('_D' if custom else '_value'),False,0)
  if group=='Window':
   m=expr('Add',-940,142,const_b=.135)
   link(albedo,m,'A')
   albedo=m
  if group=='Paving':
   roughmap=sample('dirty_concrete_value',False,-630)
   coord=expr('TextureCoordinate',-1590,-550,u_tiling=.53,v_tiling=.53)
   link(coord,roughmap,'UVs')
   mix=expr('Power',-914,-595,const_exponent=2.05)
   link(roughmap,mix,'Base')
   albedo=mul(albedo,mix,-981,-177)
  col=mul(col,albedo,-830,-210)
  if normal:
   nt=sample(image+('_N' if custom else '_normal'),True,440)
   strength=expr('Constant3Vector',-880,710,constant=u.LinearColor(normal,normal,1,1))
   put(mul(nt,strength,-460,530),'NORMAL')
 base=mul(col,scalar(k,-755,95),-498,-155)
 put(base,'BASE_COLOR')
 put(scalar(rough,-405,75),'ROUGHNESS')
 put(scalar(metal,-396,185),'METALLIC')
 put(scalar(.32 if group!='Window' else .49,-390,285),'SPECULAR')
 if group in ['Leaf','Bud','Laurel','Botanical','Silk','Ruby']:
  prop(mat,'shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
  put(mul(base,expr('Constant3Vector',-610,-590,constant=u.LinearColor(.94,.81,.58,1)),-283,-475),'SUBSURFACE_COLOR')
 if group in ['Silk','Ruby']:
  put(mul(base,scalar(.14,-586,856),-305,820),'EMISSIVE_COLOR')
 ME.recompile_material(mat)
 save(mat)
 return mat
recipes={
'Plaster':('RenderCoat',.82,1.10,.67),
'Silk':('Satin',.57,1.24,.74),
'Cord':('Satin',.69,1.,.3),
'Bronze':('worn_concrete_floor',.34,1.01,.22,.69),
'Granite':('DressedStone',.71,1.44,.81),
'Tile':('DressedStone',.62,1.36,.57),
'Trim':('dirty_concrete',.46,1.,.13,.26),
'Ruby':(None,.29,.96,0),
'Botanical':('Blade',.52,1.27,.93),
'Paving':('Slate',.69,1.03,.65),
'Road':('asphalt_02',.85,.98,.6),
'Stone':('white_plaster_02',.69,1.04,.42),
'Brick':('dirty_concrete',.77,1.05,.55),
'Rock':('dirty_concrete',.67,1.05,.48),
'Timber':('Cedar',.55,1.18,.44),
'Plain':(None,.6,.88,0),
'Leaf':(None,.59,.90,0),
'Bud':('leafy_grass',.76,.71,.53),
'Grass':('leafy_grass',.81,.84,.63),
'Window':('Windows',.22,2.19,0,.33)}
def make_mats():
 global mats
 mats={}
 for key,args in recipes.items():
  mats[key]=surface(key,*args)
  announce('Surface '+key)
def existing():
 return {key:load('Surfaces/M_'+key) for key in recipes}
