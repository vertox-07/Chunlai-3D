"""Extend the campus navigation Blueprint. All distances are in centimetres."""
def garage_events(bp,events,common,down,axis):
 B=u.BlueprintEditorLibrary
 for kind,keys in [('bool','MenuOpen OnRoad Trapped HeldV HeldE HeldC HeldX'),('int','Choice HoverCard ViewIndex DoorState'),('double','VelocityCar Steering WheelAngle Orbit DoorTime'),('actor','CarRef')]:
  for key in keys.split():
   if key not in list(map(str,B.list_member_variable_names(bp))):
    typ=B.get_object_reference_type(u.Actor) if kind=='actor' else B.get_basic_type_by_name(kind)
    assert B.add_member_variable(bp,key,typ),key
 B.compile_blueprint(bp)
 setp='(~KismetMaterialLibrary.SetScalarParameterValue~ "/Game/Garage/MPC_Drive.MPC_Drive" '
 cue=lambda x:setp+'"Prompt" '+x+')'
 common+="""
 (bind menu (~self.MenuOpen~))
 (bind car (~self.CarRef~))
 (bind active (~self.Choice~))
 (bind driving (== mode 4))
 (bind phase (~self.DoorState~))
 (bind animating (or (== phase 1) (== phase 2)))
 (bind atcar (~Actor.K2_GetActorLocation~ :~self~ car))
 (bind facing (~Actor.K2_GetActorRotation~ :~self~ car))
 (bind walker (~Actor.K2_GetActorLocation~ :~self~ pawn))
 (bind near (< (~KismetMathLibrary.Vector_Distance~ walker atcar) 470.0))"""
 def key(k,code):
  # One action per press, including when changing mouse capture mode or holding the key.
  release=''
  if k!='LeftMouseButton':
   held='~self.Held'+k+'~'
   code='(if (not ('+held+')) (set '+held+' true) '+code+')'
   release=' (:~Released~ (set '+held+' false))'
  events.append('(event ~Key|'+k+'~ :consume false (:~Pressed~ '+common+code+')'+release+')')
 def trace(n,p,q=None,size=None,rot='(~KismetMathLibrary.MakeRotator~ 0.0 0.0 0.0)'):
  if size:call='BoxTraceSingle~ '+p+' '+(q or p)+' '+size+' '+rot
  else:call='LineTraceSingle~ '+p+' '+q
  return '(bind ('+n+'Res '+n+'Hit) (~KismetSystemLibrary.'+call+' "TraceTypeQuery1" false (~|MakeArray~ pawn self) "None"))'
 def location(n):
  return '(bind ('+' '.join(n+t for t in ['B','P','T','D','Loc'])+') (~GameplayStatics.BreakHitResult~ '+n+'Res))'
 def add(p,q):return '(~KismetMathLibrary.Add_VectorVector~ '+p+' '+q+')'
 def rel(p,q,r):return add(p,'(~KismetMathLibrary.GreaterGreater_VectorRotator~ '+q+' '+r+')')
 def move(a,p,r,teleport=True):return '(~Actor.K2_SetActorLocationAndRotation~ :~self~ '+a+' :~NewLocation~ '+p+' :~NewRotation~ '+r+' :~bSweep~ false :~bTeleport~ '+str(teleport).lower()+')'
 close="""(set ~self.MenuOpen~ false) (~Controller.SetIgnoreLookInput~ pc false)
 (set ~PlayerController.bShowMouseCursor~ pc false)
 (~WidgetBlueprintLibrary.SetInputMode_GameOnly~ pc false)
 (if (== mode 0) (~Actor.EnableInput~ :~self~ pawn :~PlayerController~ pc))
 """+setp+'"Menu" 0.0)'
 key('V',"""(if menu """+close+"""
 (elif (and (or (== mode 0) driving) (not animating))
 (set ~self.MenuOpen~ true) (~Controller.SetIgnoreLookInput~ pc true) (set ~self.HoverCard~ 0)
 (~Actor.DisableInput~ :~self~ pawn :~PlayerController~ pc)
 (set ~PlayerController.bShowMouseCursor~ pc true)
 (~WidgetBlueprintLibrary.SetInputMode_GameAndUIEx~ :~PlayerController~ pc :~bHideCursorDuringCapture~ false)
 (bind (vw vh) (~PlayerController.GetViewportSize~ pc))
 (~PlayerController.SetMouseLocation~ pc (~KismetMathLibrary.Divide_IntInt~ vw 2) (~KismetMathLibrary.Divide_IntInt~ vh 2))
 """+setp+'"Menu" 1.0)))')
 hide="""(bind allcars (~GameplayStatics.GetAllActorsWithTag~ "Supercar"))
 (for obj allcars
  (~SceneComponent.SetVisibility~ (~Actor.K2_GetRootComponent~ :~self~ obj) false true)
  (~Actor.SetActorEnableCollision~ :~self~ obj :~bNewActorEnableCollision~ false))"""
 events.append('(event ~self.ReceiveBeginPlay~ '+hide+' '+cue('1.0')+')')
 # Individual cards have a 16 px gap, matching the material atlas.
 mouse="""(bind (mxu myu mouseok) (~PlayerController.GetMousePosition~ pc))
 (bind (vpw vph) (~PlayerController.GetViewportSize~ pc))
 (bind sw (~KismetMathLibrary.Conv_IntToDouble~ vpw))
 (bind sh (~KismetMathLibrary.Conv_IntToDouble~ vph))
 (bind units (/ 2048.0 (~KismetMathLibrary.FMax~ 1.0 (~KismetMathLibrary.FMin~ (* 0.88 sw) (* 1.6 sh)))))
 (bind ux (+ 1024.0 (* units (- mxu (* 0.5 sw)))))
 (bind uy (+ 512.0 (* units (- myu (* 0.5 sh)))))
 (set ~self.HoverCard~ 0)
 (if (and mouseok (and (> uy 232.0) (< uy 848.0)))
 (if (and (> ux 48.0) (< ux 688.0)) (set ~self.HoverCard~ 1)
 (elif (and (> ux 704.0) (< ux 1344.0)) (set ~self.HoverCard~ 2)
 (elif (and (> ux 1360.0) (< ux 2000.0)) (set ~self.HoverCard~ 3)))))
 """+setp+'"Hover" (~KismetMathLibrary.Conv_IntToDouble~ (~self.HoverCard~)))'
 # Preserve the pose before changing CarRef.
 choose="""(set ~self.VelocityCar~ 0.0) (set ~self.Steering~ 0.0) (set ~self.Orbit~ 0.0)
 (set ~self.Trapped~ false)
 (set ~self.DoorTime~ 0.0) (set ~self.DoorState~ 0)
 """+hide+"""
 (set ~self.Choice~ (~self.HoverCard~))
 (for model allcars
  (if (or (and (== active 1) (~Actor.ActorHasTag~ :~self~ model :~Tag~ "Model1"))
       (or (and (== active 2) (~Actor.ActorHasTag~ :~self~ model :~Tag~ "Model2")) (and (== active 3) (~Actor.ActorHasTag~ :~self~ model :~Tag~ "Model3"))))
   (if driving """+move('model','atcar','facing')+""")
   (set ~self.CarRef~ model)
   (bind parts (~Actor.GetAttachedActors~ :~self~ model))
   (for part parts
    (if (~Actor.ActorHasTag~ :~self~ part :~Tag~ "Scissor")
     (bind isLeft (~Actor.ActorHasTag~ :~self~ part :~Tag~ "DoorLeft"))
     (~SceneComponent.K2_SetRelativeLocationAndRotation~ (~Actor.K2_GetRootComponent~ :~self~ part)
      (~KismetMathLibrary.SelectVector~ (76.5 -91.0 66.0) (76.5 91.0 66.0) isLeft)
      (~KismetMathLibrary.MakeRotator~ 0.0 0.0 0.0) false true)))
   (~SceneComponent.SetVisibility~ (~Actor.K2_GetRootComponent~ :~self~ model) true true)))
 (if (== mode 0)
  (bind (cr cp cy) (~KismetMathLibrary.BreakRotator~ (~Controller.GetControlRotation~ pc)))
  (bind flat (~KismetMathLibrary.MakeRotator~ 0.0 0.0 cy))
  (bind parkrot (~KismetMathLibrary.MakeRotator~ 0.0 0.0 (+ cy 68.0)))
  (bind ahead """+rel('walker','(395.0 0.0 0.0)','flat')+""")
  """+trace('floor0',add('ahead','(0.0 0.0 30.0)'),add('ahead','(0.0 0.0 -165.0)'))+location('floor0')+"""
  (bind spot """+add('floor0Loc','(0.0 0.0 80.0)')+""")
  """+trace('block','spot',size='(255.0 121.0 62.0)',rot='parkrot')+trace('wall','walker','spot')+"""
  (if (and floor0Hit (not (or blockHit wallHit)))
   """+move('car','floor0Loc','parkrot')+"""
   (set ~self.OnRoad~ false)
  (else
   """+move('car','(200.0 -5963.0 5.4)','(~KismetMathLibrary.MakeRotator~ 0.0 0.0 -90.0)')+move('pawn','(-118.0 -6153.0 97.0)','(~KismetMathLibrary.MakeRotator~ 0.0 0.0 31.0)')+"""
   (~Controller.SetControlRotation~ pc (~KismetMathLibrary.MakeRotator~ 0.0 -12.0 31.0))
   (set ~self.OnRoad~ true)))
  (~Actor.SetActorEnableCollision~ :~self~ car :~bNewActorEnableCollision~ true))
 """+close
 key('LeftMouseButton','(if menu '+mouse+' (if (> (~self.HoverCard~) 0) '+choose+'))')
 enter="""(~Actor.DisableInput~ :~self~ pawn :~PlayerController~ pc)
 (if (== phase 4) (set ~self.DoorTime~ (- 2.4 (~self.DoorTime~))))
 (set ~self.DoorState~ 1)
 (~Actor.SetActorEnableCollision~ :~self~ pawn :~bNewActorEnableCollision~ false)
 (~Actor.SetActorEnableCollision~ :~self~ car :~bNewActorEnableCollision~ false)
 (set ~self.NavMode~ 4) (set ~self.Orbit~ 0.0) (set ~self.ViewIndex~ 0)
 (set ~self.Trapped~ false)
 (set ~self.VelocityCar~ 0.0)
 (~PlayerController.SetViewTargetWithBlend~ :~self~ pc :~NewViewTarget~ self :~BlendTime~ 0.2)
 (~KismetMaterialLibrary.SetScalarParameterValue~ "/Game/Weather/MPC_Weather.MPC_Weather" "StartedAt" -20.0)"""
 leave="""(set ~self.VelocityCar~ 0.0)
 (bind leftpos """+rel('atcar','(0.0 -203.0 94.0)','facing')+""")
 (bind rightpos """+rel('atcar','(0.0 203.0 94.0)','facing')+""")
 """+trace('l','leftpos',size='(38.0 38.0 81.0)')+trace('r','rightpos',size='(38.0 38.0 81.0)')+"""
 (if (and lHit rHit) (set ~self.Trapped~ true)
 (else
  (bind stop (~KismetMathLibrary.SelectVector~ rightpos leftpos lHit))
  (bind look (~KismetMathLibrary.FindLookAtRotation~ stop """+add('atcar','(0.0 0.0 39.0)')+"""))
  """+move('pawn','stop','facing')+"""
  (~Controller.SetControlRotation~ pc look)
  (~Actor.SetActorEnableCollision~ :~self~ pawn :~bNewActorEnableCollision~ true)
  (~Actor.SetActorEnableCollision~ :~self~ car :~bNewActorEnableCollision~ true)
  (~PlayerController.SetViewTargetWithBlend~ :~self~ pc :~NewViewTarget~ pawn :~BlendTime~ 0.27)
  (~Actor.EnableInput~ :~self~ pawn :~PlayerController~ pc)
  (set ~self.NavMode~ 0) (set ~self.OnRoad~ false)))"""
 exit_start=setp+'"Brake" 0.0) '+"""(set ~self.VelocityCar~ 0.0)
 (set ~self.DoorTime~ 0.0) (set ~self.DoorState~ 2)
 (set ~self.Steering~ 0.0)"""
 key('E','(if (and (not menu) (not animating)) (if driving '+exit_start+' (elif (and (== mode 0) (> active 0)) (if near '+enter+'))))')
 key('C','(if (and driving (and (not animating) (not menu))) (set ~self.Orbit~ 0.0) (if (== (~self.ViewIndex~) 2) (set ~self.ViewIndex~ 0) (else (set ~self.ViewIndex~ (+ (~self.ViewIndex~) 1)))))')
 # 0 latched, 1 entering, 2 leaving, 3 parked display, 4 closing display
 retract='(set ~self.DoorTime~ (- 2.4 (~self.DoorTime~))) (set ~self.DoorState~ 4)'
 key('X','(if (and (== mode 0) (and (not menu) (> active 0))) (if (== phase 3) '+retract+' (elif near (if (== phase 4) (set ~self.DoorTime~ (- 2.4 (~self.DoorTime~)))) (set ~self.DoorState~ 3))))')
 # Same two smoothstep curves, offsets and rotations as cabin.py, reflected across Y.
 def smooth(t):return '(* (* '+t+' '+t+') (- 3.0 (* 2.0 '+t+')))'
 cycle="""
 (if (== phase 3)
  (set ~self.DoorTime~ (~KismetMathLibrary.FMin~ 1.2 (+ (~self.DoorTime~) DeltaSeconds)))
  (if (> (~KismetMathLibrary.Vector_Distance~ walker atcar) 900.0) """+retract+""")
 (else (set ~self.DoorTime~ (~KismetMathLibrary.FMin~ 2.4 (+ (~self.DoorTime~) DeltaSeconds)))))
 (bind halfsec (~KismetMathLibrary.FMin~ (~self.DoorTime~) (- 2.4 (~self.DoorTime~))))
 (bind prog (~KismetMathLibrary.FClamp~ (/ halfsec 0.9) 0.0 1.0))
 (bind clearprog (~KismetMathLibrary.FMin~ 1.0 (* 3.0 prog)))
 (bind raised """+smooth('prog')+""")
 (bind slide """+smooth('clearprog')+""")
 (bind angle (~KismetMathLibrary.SelectFloat~ 74.0 (~KismetMathLibrary.SelectFloat~ 66.0 69.0 (== active 1)) (== active 2)))
 (bind panels (~Actor.GetAttachedActors~ :~self~ car))
 (for door panels
  (if (~Actor.ActorHasTag~ :~self~ door :~Tag~ "Scissor")
   (bind side (~KismetMathLibrary.SelectFloat~ 1.0 -1.0 (~Actor.ActorHasTag~ :~self~ door :~Tag~ "DoorLeft")))
   (bind shifted (~KismetMathLibrary.MakeVector~ 76.5 (* side (- -91.0 (* 13.4 slide))) 66.0))
   (bind swung (~KismetMathLibrary.MakeRotator~ (* -11.0 (* side raised)) (* -1.0 (* angle raised)) (* 12.0 (* side raised))))
   (~SceneComponent.K2_SetRelativeLocationAndRotation~ (~Actor.K2_GetRootComponent~ :~self~ door) shifted swung false true)))
 (if animating
  """+cue('0.0')+"""
  (bind aim """+add('atcar','(0.0 0.0 99.0)')+""")
  (bind vantage """+rel('atcar','(~KismetMathLibrary.MakeVector~ (+ 218.0 (* 34.0 raised)) -546.0 (+ 169.0 (* 19.0 raised)))','facing')+""")
  """+trace('arm','aim','vantage','(10.0 10.0 10.0)')+location('arm')+"""
  (bind cameraPos (~KismetMathLibrary.SelectVector~ armLoc vantage armHit))
  (~self.K2_SetActorLocationAndRotation~ cameraPos (~KismetMathLibrary.FindLookAtRotation~ cameraPos aim) false true)
  (~CameraComponent.SetFieldOfView~ (~self.CameraComponent~) 59.0)
 (else """+cue('6.0')+"""))
 (if (>= (~self.DoorTime~) 2.3999)
   (if (== phase 2) """+leave+""")
   (set ~self.DoorTime~ 0.0) (set ~self.DoorState~ 0))"""

 speed='(~self.VelocityCar~)'
 drive="""
 (bind dt (~KismetMathLibrary.FMin~ DeltaSeconds 0.075))
 (bind gas """+axis('W','S')+""")
 (bind turn """+axis('D','A')+""")
 (bind braking """+down('SpaceBar')+""")
 """+setp+""""Brake" (~KismetMathLibrary.SelectFloat~ 1.0 0.0 (or braking (< (* gas (~self.VelocityCar~)) 0.0))))
 (bind vmax (~KismetMathLibrary.SelectFloat~ 3100.0 2600.0 (== active 3)))
 (bind thrust (~KismetMathLibrary.SelectFloat~ 1100.0 825.0 (== active 2)))
 (bind target (~KismetMathLibrary.SelectFloat~ 0.0 (~KismetMathLibrary.SelectFloat~ vmax (~KismetMathLibrary.SelectFloat~ -735.0 0.0 (< gas 0.0)) (> gas 0.0)) braking))
 (bind rate (~KismetMathLibrary.SelectFloat~ 2250.0 (~KismetMathLibrary.SelectFloat~ 340.0 (~KismetMathLibrary.SelectFloat~ 1610.0 thrust (< (* gas (~self.VelocityCar~)) 0.0)) (== gas 0.0)) braking))
 (set ~self.VelocityCar~ (~KismetMathLibrary.FInterpTo_Constant~ (~self.VelocityCar~) target dt rate))
 (set ~self.Steering~ (~KismetMathLibrary.FInterpTo~ (~self.Steering~) turn dt 8.0))
 (bind sp (~self.VelocityCar~))
 (bind stepdist (* dt sp))
 (bind steer (~self.Steering~))
 (bind (rr rp yawCar) (~KismetMathLibrary.BreakRotator~ facing))
 (bind yawrate (* (~KismetMathLibrary.FClamp~ (/ sp 710.0) -1.0 1.0) (~KismetMathLibrary.SelectFloat~ 94.0 79.0 (== active 1))))
 (bind newdir (~KismetMathLibrary.MakeRotator~ 0.0 0.0 (+ yawCar (* (* yawrate steer) dt))))
 (bind nextcar """+rel('atcar','(~KismetMathLibrary.MakeVector~ stepdist 0.0 0.0)','newdir')+""")
 (if (> (~KismetMathLibrary.Abs~ sp) 0.1)
  (set ~self.Trapped~ false)
  """+trace('test',add('atcar','(0.0 0.0 78.0)'),add('nextcar','(0.0 0.0 78.0)'),'(232.0 100.0 56.0)','newdir')+"""
  """+trace('road',add('nextcar','(0.0 0.0 22.0)'),add('nextcar','(0.0 0.0 -41.0)'))+location('road')+"""
  (if (and (not testHit) roadHit)
   (set ~self.WheelAngle~ (~KismetMathLibrary.NormalizeAxis~ (- (~self.WheelAngle~) (* stepdist 1.614))))
   """+move('car','roadLoc','newdir',False)+"""
  (else (set ~self.VelocityCar~ 0.0))))
 (bind wheels (~Actor.GetAttachedActors~ :~self~ car))
 (for wheel wheels
  (bind leftwheel (or (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Rim0") (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Rim2")))
  (bind frontwheel (or (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Rim0") (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Rim1")))
  (bind rollWheel (~KismetMathLibrary.SelectFloat~ 0.0 (~self.WheelAngle~) (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Caliper")))
  (bind wheelrot (~KismetMathLibrary.MakeRotator~ 0.0 (* rollWheel (~KismetMathLibrary.SelectFloat~ 1.0 -1.0 leftwheel)) (+ (~KismetMathLibrary.SelectFloat~ 0.0 180.0 leftwheel) (~KismetMathLibrary.SelectFloat~ (* 24.0 steer) 0.0 frontwheel))))
  (if (not (or (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Scissor") (~Actor.ActorHasTag~ :~self~ wheel :~Tag~ "Contact")))
   (~SceneComponent.K2_SetRelativeRotation~ (~Actor.K2_GetRootComponent~ :~self~ wheel) wheelrot false false)))
 (bind (dx dy) (~PlayerController.GetInputMouseDelta~ pc))
 (set ~self.Orbit~ (~KismetMathLibrary.NormalizeAxis~ (+ (~self.Orbit~) (* dx 1.3))))
 (bind closeup (== (~self.ViewIndex~) 1))
 (bind reversecam (== (~self.ViewIndex~) 2))
 (bind spin (+ yawCar (+ (~self.Orbit~) (~KismetMathLibrary.SelectFloat~ 148.0 0.0 reversecam))))
 (bind camyaw (~KismetMathLibrary.MakeRotator~ 0.0 0.0 spin))
 (bind offsetCam (~KismetMathLibrary.SelectVector~ (-492.0 0.0 158.0) (~KismetMathLibrary.SelectVector~ (-704.0 0.0 207.0) (-665.0 0.0 268.0) reversecam) closeup))
 (bind focal """+add('atcar','(0.0 0.0 78.0)')+""")
 (bind desired """+rel('atcar','offsetCam','camyaw')+""")
 """+trace('camwall','focal','desired','(12.0 12.0 12.0)')+location('camwall')+"""
 (bind actual (~KismetMathLibrary.SelectVector~ camwallLoc desired camwallHit))
 (bind lensrot (~KismetMathLibrary.FindLookAtRotation~ actual focal))
 (~self.K2_SetActorLocationAndRotation~ actual lensrot false false)
 (~CameraComponent.SetFieldOfView~ (~self.CameraComponent~) (~KismetMathLibrary.SelectFloat~ 53.0 71.0 reversecam))
 """+setp+'"Speed" sp) '+cue('(~KismetMathLibrary.SelectFloat~ 5.0 3.0 (~self.Trapped~))')
 prompt='(if (== mode 0) (if (> active 0) '+cue('(~KismetMathLibrary.SelectFloat~ (~KismetMathLibrary.SelectFloat~ 4.0 2.0 (~self.OnRoad~)) 1.0 near)')+' (else '+cue('1.0')+')) (else '+cue('0.0')+'))'
 # Original flight keys stay active only outside garage and driving.
 flight=events.pop(7)
 for j in range(7):
  parts=events[j].split('(bind mode (~self.NavMode~))')
  events[j]=parts[0]+'(bind mode (~self.NavMode~)) (if (and (== (~self.DoorState~) 0) (and (not (~self.MenuOpen~)) (!= mode 4))) '+parts[1]+')'
 old=flight.split('(bind mode (~self.NavMode~))')[1].strip()[:-1]
 events.append('(event ~self.ReceiveTick~ (params (DeltaSeconds)) '+common+' (if menu '+mouse+' (elif (> phase 0) '+cycle+' (elif driving '+drive+' (else '+prompt+old+')))))')
 for i,ev in enumerate(events):
  assert ev.count('(')==ev.count(')'),(i,ev[:80],ev.count('(')-ev.count(')'))

