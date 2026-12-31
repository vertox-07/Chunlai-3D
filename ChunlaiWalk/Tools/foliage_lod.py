"""Apply to the six tree meshes reused by the campus instance groups."""
def preserve_foliage(method='PRESERVE_AREA'):
 se=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 preset=getattr(u.NaniteShapePreservation,method)
 replacements={}
 for i in range(36,42):
  src='/Game/Detail/BotanicalTrees/StaticMeshes/CL%03d'%i
  m=assets.load_asset(src)
  replacements[i]=m
  settings=se.get_nanite_settings(m)
  if not get(settings,'enabled'):continue
  if get(settings,'shape_preservation')!=preset:
   prop(settings,'shape_preservation',preset)
   se.set_nanite_settings(m,settings,True)
  save(m)
  assert get(se.get_nanite_settings(m),'shape_preservation')==preset
  u.log('Area preservation enabled on '+m.get_name())
 actors=ed.get_all_level_actors()
 for i in range(36,51):
  a=next(a for a in actors if a.get_actor_label().startswith('CL%03d'%i))
  c=a.get_component_by_class(u.InstancedStaticMeshComponent)
  old=c.get_instance_count()
  target=replacements[36+(i-36)%6]
  if c.static_mesh!=target:
   a.modify();c.modify()
   c.set_static_mesh(target)
  assert c.static_mesh==target
  assert c.get_instance_count()==old
