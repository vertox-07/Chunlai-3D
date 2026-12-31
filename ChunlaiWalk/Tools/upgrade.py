def swap(i,folder,j,solid=False):
 c=sm(i)
 m=load('Detail/%s/StaticMeshes/CL%03d'%(folder,j))
 assert m,(folder,j)
 c.set_static_mesh(m)
 for ix,slot in enumerate(get(m,'static_materials')):
  key=str(get(slot,'material_slot_name')).split('Slot')[-1].split('_')[0]
  c.set_material(ix,mats[key])
 if solid:collision(i)
 else:c.set_collision_profile_name('NoCollision')
def lightingV2():
 global d,sc,fc,sun,fog,pp
 sun=obj('Sun')
 d=sun.get_component_by_class(u.DirectionalLightComponent)
 sc=obj('Skylight').get_component_by_class(u.SkyLightComponent)
 fc=obj('Soft skylight bounce').get_component_by_class(u.DirectionalLightComponent)
 fog=obj('Aerial haze').get_component_by_class(u.ExponentialHeightFogComponent)
 pp=obj('Garden grade')
 sun.set_actor_rotation(u.Rotator(0,-38,-35),False)
 d.set_intensity(4.35)
 d.set_light_color(u.LinearColor(1.,.921,.809,1))
 prop(d,'light_source_angle',3.2)
 sc.set_intensity(7.68)
 fc.set_intensity(.68)
 fog.set_fog_density(.038)
 fog.set_start_distance(670.)
 s=get(pp,'settings')
 for k,v in dict(auto_exposure_bias=.74,color_saturation=u.Vector4(1.,1.,1.,.85),color_contrast=u.Vector4(1.,1.,1.,.945),color_gamma=u.Vector4(1.,1.,1.,1.045),vignette_intensity=.22,film_toe=.48,film_shoulder=.30,bloom_intensity=.24).items():
  optional(s,'override_'+k,True);optional(s,k,v)
 prop(pp,'settings',s)
 sc.recapture_sky()
def applyv2():
 for i in [27,268]:swap(i,'Handcraft',i,True)
 for i in [0,1,2,4,5,6,7,10,13,14]:swap(i,'Facades',i,True)
 for i in range(36,51):
  swap(i,'BotanicalTrees',36+(i-36)%6)
 for i in range(274,279):swap(i,'BotanicalShrubs',i-1)
 sm(273).set_visibility(False)
 mesh(273).set_actor_hidden_in_game(True)
 lightingV2()
 actors.set_selected_level_actors([])
 for key in updated:save(mats[key])
 announce(level.save_current_level())
applyv2()
