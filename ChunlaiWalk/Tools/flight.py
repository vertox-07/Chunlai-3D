"""Build the runtime camera with the original v30 screen direction and key times.
Run in the UE editor after loading Tools/weather.py definitions."""
def route_curves():
 keys=json.loads((root/'Tools/Source/Route.json').read_text())
 loc=[];lens=[]
 for frame in range(661):
  t=frame/30
  i=next(j for j in range(len(keys)-1) if t<=keys[j+1][0])
  a,b=keys[i:i+2];p=keys[max(0,i-1)];q=keys[min(len(keys)-1,i+2)]
  d=b[0]-a[0];v=(t-a[0])/d
  def sample(k):
   s=d*(b[k]-p[k])/(b[0]-p[0])
   e=0 if b==q else d*(q[k]-a[k])/(q[0]-a[0])
   return a[k]+(b[k]-a[k])*v*v*(3-2*v)+s*v*(1-v)**2-e*(1-v)*v*v
  x,y,z,h,tilt,fov=map(sample,range(1,7))
  loc.append((t,x*100,-y*100,z*100))
  lens.append((t,-tilt,h-90,math.degrees(2*math.atan(math.tan(math.radians(fov)/2)*16/9))))
 for name,data in [('FlightPath',loc),('FlightLens',lens)]:
  file=root/'Saved'/(name+'.csv')
  file.write_text(''.join('%.7f,%.6f,%.6f,%.6f\n'%row for row in data))
  f=u.CSVImportFactory()
  settings=u.CSVImportSettings()
  prop(settings,'import_type',u.CSVImportType.ECSV_CURVE_VECTOR)
  prop(f,'automated_import_settings',settings)
  task=u.AssetImportTask()
  task.set_editor_properties(dict(factory=f,filename=str(file),destination_path=weather,automated=True,replace_existing=True,save=True))
  at.import_asset_tasks([task])
  curve=assets.load_asset(weather+'/'+name)
  assert curve and abs(curve.get_vector_value(22.).z-data[-1][-1])<.01,name

def flight_blueprint():
 factory=u.BlueprintFactory()
 prop(factory,'parent_class',u.CameraActor)
 bp=newasset('BP_CampusFlight',u.Blueprint,factory)
 B=u.BlueprintEditorLibrary
 for key,kind in [('NavMode','int'),('Elapsed','double')]:
  if key not in list(map(str,B.list_member_variable_names(bp))):
   assert B.add_member_variable(bp,key,B.get_basic_type_by_name(kind))
 B.compile_blueprint(bp)
 return bp

def build_flight():
 nav=newasset('MPC_Navigation',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
 if not get(nav,'scalar_parameters'):
  params=[]
  for name in ('CameraMode','Progress'):
   p=u.CollectionScalarParameter()
   prop(p,'parameter_name',name)
   prop(p,'default_value',0.)
   params.append(p)
  prop(nav,'scalar_parameters',params)
  save(nav)
 bp=flight_blueprint()
 ds=u.get_default_object(u.load_class(None,'/Script/BlueprintToolsets.BlueprintDslToolset'))
 # 0 walking, 1 free camera, 2 playing, 3 paused. Keep the pawn where it was.
 start="""(~Actor.DisableInput~ :~self~ pawn :~PlayerController~ pc)
 (~PlayerController.SetViewTargetWithBlend~ :~self~ pc :~NewViewTarget~ self)"""
 walk="""(~PlayerController.SetViewTargetWithBlend~ :~self~ pc :~NewViewTarget~ pawn)
 (~Actor.EnableInput~ :~self~ pawn :~PlayerController~ pc)
 (set ~self.NavMode~ 0)"""
 restart=start+"""
 (set ~self.Elapsed~ 0.0)
 (set ~self.NavMode~ 2)"""
 common="""(bind pc (~GameplayStatics.GetPlayerController~ 0))
 (bind pawn (~GameplayStatics.GetPlayerPawn~ 0))
 (bind mode (~self.NavMode~))"""
 keys={
 'F':"""(if (== mode 1) """+walk+"""
 (else
  (if (== mode 0)
    (bind mgr (~GameplayStatics.GetPlayerCameraManager~ 0))
    (~self.K2_SetActorLocationAndRotation~ (~PlayerCameraManager.GetCameraLocation~ :~self~ mgr) (~PlayerCameraManager.GetCameraRotation~ :~self~ mgr) false true)
    (~CameraComponent.SetFieldOfView~ :~self~ (~self.CameraComponent~) :~InFieldOfView~ (~PlayerCameraManager.GetFOVAngle~ :~self~ mgr))
    """+start+""")
  (set ~self.NavMode~ 1)))""",
 'R':'(if (!= mode 0) '+walk+')',
 'G':"""(~self.K2_SetActorLocationAndRotation~ (173.0 4340.0 153.0) (~KismetMathLibrary.MakeRotator~ 0.0 1.8 -80.16) false true)
 (~CameraComponent.SetFieldOfView~ :~self~ (~self.CameraComponent~) :~InFieldOfView~ 78.0)
 """+start+"""
 (set ~self.NavMode~ 1)""",
 'T':restart,
 'SpaceBar':"""(if (== mode 2) (set ~self.NavMode~ 3)
 (elif (and (== mode 3) (< (~self.Elapsed~) 22.0)) (set ~self.NavMode~ 2)
 (else """+restart+""")))"""}
 for k,delta in [('Left',-1),('Right',1)]:
  keys[k]='(if (>= mode 2) (set ~self.NavMode~ 3) (set ~self.Elapsed~ (~KismetMathLibrary.FClamp~ (+ (~self.Elapsed~) %d.0) 0.0 22.0)))'%delta
 setter='(~KismetMaterialLibrary.SetScalarParameterValue~ "/Game/Weather/MPC_Navigation.MPC_Navigation" '
 update=setter+'"CameraMode" (~KismetMathLibrary.Conv_IntToDouble~ (~self.NavMode~)))'
 progress=setter+'"Progress" (/ (~self.Elapsed~) 22.0))'
 events=[]
 for k,body in keys.items():
  hint='(~KismetMaterialLibrary.SetScalarParameterValue~ "/Game/Weather/MPC_Weather.MPC_Weather" "StartedAt" (~KismetSystemLibrary.GetGameTimeInSeconds~))'
  events.append('(event ~Key|'+k+'~ :consume false (:~Pressed~ '+common+'\n'+body+'\n'+hint+'\n'+update+'))')
 def down(key):
  return '(~PlayerController.IsInputKeyDown~ :~self~ pc :~Key~ (struct :~KeyName~ "'+key+'"))'
 def axis(a,b):
  return '(- (~KismetMathLibrary.SelectFloat~ 1.0 0.0 '+down(a)+') (~KismetMathLibrary.SelectFloat~ 1.0 0.0 '+down(b)+'))'
 events.append("""(event ~self.ReceiveTick~ (params (DeltaSeconds))
 """+common+"""
 (if (== mode 1)
   (bind (mx my) (~PlayerController.GetInputMouseDelta~ :~self~ pc))
   (bind rot (~self.K2_GetActorRotation~))
   (bind (roll0 pitch0 yaw0) (~KismetMathLibrary.BreakRotator~ rot)) (bind yaw (+ yaw0 (* mx 2.3)))
   (bind pitch (~KismetMathLibrary.FClamp~ (+ pitch0 (* my 2.3)) -88.0 88.0))
   (bind heading (~KismetMathLibrary.MakeRotator~ 0.0 0.0 yaw))
   (bind dir (~KismetMathLibrary.MakeVector~ """+axis('W','S')+' '+axis('D','A')+' '+axis('E','Q')+"""))
   (bind speed (~KismetMathLibrary.SelectFloat~ 2700.0 900.0 (or """+down('LeftShift')+' '+down('RightShift')+""")))
   (bind step (~KismetMathLibrary.Multiply_VectorFloat~ (~KismetMathLibrary.Normal~ dir) (* speed DeltaSeconds)))
   (bind pos (~KismetMathLibrary.Add_VectorVector~ (~self.K2_GetActorLocation~) (~KismetMathLibrary.GreaterGreater_VectorRotator~ step heading))) (bind (px0 py0 pz0) (~KismetMathLibrary.BreakVector~ pos))
   (~self.K2_SetActorLocationAndRotation~
     (~KismetMathLibrary.MakeVector~ (~KismetMathLibrary.FClamp~ px0 -39000.0 39000.0) (~KismetMathLibrary.FClamp~ py0 -50000.0 20000.0) (~KismetMathLibrary.FClamp~ pz0 120.0 37000.0))
     (~KismetMathLibrary.MakeRotator~ 0.0 pitch yaw) false true)
 (elif (>= mode 2)
   (if (== mode 2)
     (set ~self.Elapsed~ (~KismetMathLibrary.FMin~ 22.0 (+ (~self.Elapsed~) DeltaSeconds)))
     (if (>= (~self.Elapsed~) 22.0) (set ~self.NavMode~ 3) """+update+"""))
   """+progress+"""
   (bind point (~CurveVector.GetVectorValue~ :~self~ "/Game/Weather/FlightPath.FlightPath" :~InTime~ (~self.Elapsed~)))
   (bind lens (~CurveVector.GetVectorValue~ :~self~ "/Game/Weather/FlightLens.FlightLens" :~InTime~ (~self.Elapsed~)))
   (bind (lp ly lf) (~KismetMathLibrary.BreakVector~ lens)) (~self.K2_SetActorLocationAndRotation~ point (~KismetMathLibrary.MakeRotator~ 0.0 lp ly) false true)
   (~CameraComponent.SetFieldOfView~ :~self~ (~self.CameraComponent~) :~InFieldOfView~ lf))))""")
 garage_defs=globals().copy()
 exec((root/'Tools/Garage/drive.py').read_text(encoding='utf-8-sig'),garage_defs)
 garage_defs['garage_events'](bp,events,common,down,axis)
 code='\n'.join(events).replace('~',chr(96))
 result=ds.call_method('Write',(bp.get_path_name(),code,''))
 u.BlueprintEditorLibrary.compile_blueprint(bp)
 assert get(bp,'status')==u.BlueprintStatus.BS_UP_TO_DATE,get(bp,'status')
 save(bp)
 actor=spawnweather(bp.generated_class(),'Flight camera',V(300,8100,640))
 prop(actor,'auto_receive_input',u.AutoReceiveInput.PLAYER0)
 prop(actor.camera_component,'constrain_aspect_ratio',False)
 actor.root_component.set_mobility(u.ComponentMobility.MOVABLE)
 ed.set_selected_level_actors([])
 assert lev.save_current_level()
 return result

