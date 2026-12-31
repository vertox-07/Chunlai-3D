def collision(i):
 c=sm(i)
 m=get(c,'static_mesh')
 c.set_collision_profile_name('BlockAll')
 if se.get_collision_complexity(m)!=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
  assert se.set_collision_complexity(m,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE),m
  save(m)
def walksetup():
 global hero
 hero=obj('Campus Walker') or spawn(u.ArchVisCharacter,'Campus Walker',at(19.25,47.3,1.16),u.Rotator(0,0,27.3))
 prop(hero,'auto_possess_player',u.AutoReceiveInput.PLAYER0)
 prop(hero,'base_eye_height',72.)
 hero.capsule_component.set_capsule_size(31.,88.,True)
 mc=hero.get_component_by_class(u.ArchVisCharMovementComponent)
 for k,v in dict(walking_speed=258.,walking_friction=7.8,walking_acceleration=1050.,max_step_height=30.,rotational_acceleration=u.Rotator(0,740.,860.),rotational_deceleration=u.Rotator(0,990.,1120.),max_rotational_velocity=u.Rotator(0,96.,134.)).items():optional(mc,k,v)
 for name,x,y,z,w,l,h in [('Floor',-11,106,-.39,244,320,.76),('North',-11,264.1,1,244,.5,5),('South',-11,-51.1,1,244,.5,5),('West',-131.3,106,1,.5,320,5),('East',106.,106,1,.5,320,5)]:
  label='Walk limit '+name
  a=obj(label) or spawn(u.StaticMeshActor,label,at(x,y,z))
  c=a.static_mesh_component
  c.set_static_mesh(asset.load_asset('/Engine/BasicShapes/Cube'))
  c.set_visibility(False)
  c.set_collision_profile_name('BlockAll')
  c.set_cast_shadow(False)
  a.set_actor_scale3d(u.Vector(w,l,h))
  a.set_actor_hidden_in_game(True)
 actors.set_selected_level_actors([])
 announce('Walker ready')
 for i in [267,269,266,271,272,35,89,53,88,54,114,137,178,56,63,64,65,66,67,68,69,70,71,90,91,139,105,57,263,264,33,34,58,62,104,165,268,270,27,*range(27)]:
  collision(i)
  if i%10==0:announce(('collision',i))
 announce(level.save_current_level())
walksetup()
