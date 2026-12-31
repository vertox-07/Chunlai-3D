"""Build the garage finishes after weather.py, install.py and the campus probes."""
def refinish():
 controls=assets.load_asset(folder+'/MPC_Drive')
 params=list(get(controls,'scalar_parameters'))
 if 'Brake' not in [str(get(p,'parameter_name')) for p in params]:
  p=u.CollectionScalarParameter()
  prop(p,'parameter_name','Brake');prop(p,'default_value',0.)
  prop(controls,'scalar_parameters',params+[p]);save(controls)
 paints={'Rosso':(.55,.004,.007),'Verde':(.17,.48,.006),'Bleu':(.003,.103,.49),'Navy':(.004,.009,.029)}
 def start(key,coat=False):
  m=assets.load_asset(folder+'/M_'+key)
  assert m,key
  ME.delete_all_material_expressions(m)
  prop(m,'two_sided',True)
  if coat:
   prop(m,'shading_model',u.MaterialShadingModel.MSM_CLEAR_COAT)
   scalar(m,'CUSTOM_DATA0',1.,615);scalar(m,'CUSTOM_DATA1',.115,745)
  return m
 def scalar(m,pin,value,y):finish(m,node(m,'Constant',-320,y,r=value),pin)
 def rgb(m,color):return node(m,'Constant3Vector',-1040,-500,constant=C(*color,1.))
 def uv(m):return node(m,'TextureCoordinate',-990,-215)
 def optics(m,glass=False):
  normal=node(m,'PixelNormalWS',-1090,60)
  eye=node(m,'CameraVectorWS',-1090,220)
  cubes={k:node(m,'TextureObject',-1570,330+290*j,texture=assets.load_asset('/Game/Finishes/Env_'+k),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR) for j,k in enumerate(('Court','Garden','Science'))}
  code="""
float3 p=World*.01;
float3 v=normalize(Eye);
float3 n=normalize(Facing);
float3 ray=reflect(-v,n);
float f=pow(1.-saturate(abs(dot(v,n))),5.);
float3 garden=TextureCubeSampleLevel(Garden,GardenSampler,ray,1.05).rgb;
float3 science=TextureCubeSampleLevel(Science,ScienceSampler,ray,1.05).rgb;
float3 court=TextureCubeSampleLevel(Court,CourtSampler,ray,1.05).rgb;
float3 env=lerp(garden,science,1.-smoothstep(-40.,-10.,p.x));
env=lerp(env,court,smoothstep(26.,61.,p.x)*(1.-smoothstep(-32.,-6.,p.y)));
float3 tint=Mode<.5?float3(1,1,1):Mode<1.5?float3(.79,.37,.18):Mode<2.5?float3(.014,.026,.051):float3(.60,.68,.77);
if(Mode>2.5)env=lerp(env,dot(env,float3(.27,.64,.09)).xxx,.78);
return min(env,2.8)*tint*""" + ("(.125+.44*f);" if glass else "(.046+.23*f);")
  finish(m,custom(m,'Off-screen campus reflections',code,-540,1000,World=node(m,'WorldPosition',-1070,550),Eye=eye,Facing=normal,Mode=param(m,y=745),**cubes))
  return dict(Eye=eye,Facing=normal)
 for key,color in paints.items():
  m=start(key,True)
  view=optics(m)
  finish(m,custom(m,'Pearlescent base coat',"""
float cosV=saturate(abs(dot(normalize(Eye),normalize(Facing))));
float edge=pow(1.-cosV,2.);
return Paint.rgb*(.62+.41*cosV)+sqrt(Paint.rgb)*(.12*edge);
""",-530,-340,Paint=rgb(m,color),**view),'BASE_COLOR')
  scalar(m,'METALLIC',.54,50)
  finish(m,custom(m,'Filtered metallic grain',"""
float2 s=Coord.xy*540.;
float blend=1.-smoothstep(.25,.95,max(fwidth(s.x),fwidth(s.y)));
float3 a=frac(float3(floor(s).xyx)*.1031);
a+=dot(a,a.yzx+33.33);
return .25+blend*(frac((a.x+a.y)*a.z)-.5)*.115;
""",-570,320,1,Coord=uv(m)),'ROUGHNESS')
  commit(m)
 for key in ('Tint','Glass'):
  m=start(key)
  view=optics(m,True)
  finish(m,rgb(m,(.009,.021,.029)),'BASE_COLOR')
  scalar(m,'ROUGHNESS',.082,335)
  scalar(m,'METALLIC',.14 if key=='Tint' else .53,150)
  if key=='Tint':
   prop(m,'blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
   prop(m,'translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
   prop(m,'output_translucent_velocity',True)
   prop(m,'opacity_mask_clip_value',.26)
   finish(m,custom(m,'Tint at oblique angles','return .39+.40*pow(1.-saturate(abs(dot(normalize(Eye),normalize(Facing)))),3.);',-510,-275,1,**view),'OPACITY')
  commit(m)
 m=start('Carbon',True)
 finish(m,custom(m,'Filtered carbon twill',"""
float2 s=float2(Coord.x+Coord.y,Coord.y-Coord.x)*123.;
float mask=1.-smoothstep(.24,.92,max(fwidth(s.x),fwidth(s.y)));
float k=frac((floor(s.x)-floor(s.y))*.25);
float thread=k<.5?s.x:s.y;
float val=(k<.5?.32:-.32)+.21*cos(6.2831853*thread);
return float3(.014,.017,.021)*(1.+val*mask);
""",-525,-260,3,Coord=uv(m)),'BASE_COLOR')
 scalar(m,'METALLIC',.29,45);scalar(m,'ROUGHNESS',.39,240)
 commit(m)
 for key,col,met,rough in [
  ('Gunmetal',(.069,.079,.098),.87,.21),('Chrome',(.51,.55,.61),.96,.145),
  ('Rotor',(.24,.23,.216),.83,.34),('Tire',(.010,.011,.012),0.,.61),
  ('Lens',(.108,.001,.002),.22,.16),('Gold',(.86,.43,.065),.84,.23),
  ('Tail',(.32,.002,.001),.18,.18),('Led',(.64,.79,.94),.32,.15)]:
  m=start(key,key in ('Lens','Tail','Led'))
  finish(m,rgb(m,col),'BASE_COLOR')
  scalar(m,'METALLIC',met,45);scalar(m,'ROUGHNESS',rough,255)
  if key=='Tail':
   finish(m,custom(m,'Running and brake lamps',"""
float back=1.-step(-1.,Coord.x);
return float3(1.,.003,.001)*lerp(.24,1.38+6.1*saturate(Brake),back);
""",-515,950,Brake=node(m,'CollectionParameter',-995,580,collection=controls,parameter_name='Brake'),Coord=uv(m)))
  if key=='Led':finish(m,node(m,'Constant3Vector',-375,960,constant=C(2.9,3.62,4.32,1.)))
  commit(m)
