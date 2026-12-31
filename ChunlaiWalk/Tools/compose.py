"""Run with UE Editor's Python console after opening ChunlaiGarden."""
import unreal as u
from pathlib import Path
import json, traceback
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
batch='-ChunlaiBatch' in u.SystemLibrary.get_command_line()
def announce(s):
 u.log('Chunlai: '+str(s))
 with (project/'Saved'/'ChunlaiVerification.txt').open('a',encoding='utf-8') as f:
  f.write(str(s)+'\n')

def verify():
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert world.get_name()=='ChunlaiGarden',world.get_path_name()
 actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
 cameras=[a.get_actor_label() for a in actors if isinstance(a,u.CameraActor)]
 assert {'01 Garden overview','02 Arbor','03 Eaves','04 Facade'}.issubset(cameras)
 assert any(isinstance(a,u.ArchVisCharacter) and a.get_editor_property('auto_possess_player')==u.AutoReceiveInput.PLAYER0 for a in actors)
 issues=[]
 meshes=instances=0
 for actor in actors:
  if not actor.get_actor_label().startswith('CL'):continue
  comp=actor.get_component_by_class(u.StaticMeshComponent)
  if not comp or not comp.get_editor_property('static_mesh'):
   issues.append(actor.get_actor_label())
   continue
  meshes+=1
  if isinstance(comp,u.InstancedStaticMeshComponent):
   instances+=comp.get_instance_count()
   if not comp.get_instance_count():issues.append(actor.get_actor_label())
  if any(m is None for m in comp.get_materials()):issues.append(actor.get_actor_label())
 announce(json.dumps(dict(map=world.get_path_name(),cameras=cameras,meshes=meshes,instances=instances,issues=issues),ensure_ascii=False))
 assert meshes>250 and instances>15000 and not issues
def finish(executor,success):
 announce('Completed: '+str(success))
 if batch:u.SystemLibrary.quit_editor()

def render_stills(w,h,count,prefix='',keys=(1,2,3,0)):
 global queue,executor,mrq
 mrq=u.get_editor_subsystem(u.MoviePipelineQueueSubsystem)
 assert not mrq.is_rendering()
 queue=u.MoviePipelineQueue()
 for index in keys:
  caption=['Garden','Pavilion','Lantern','TeachingBlock'][index]
  seq=u.EditorAssetLibrary.load_asset('/Game/Cameras/'+caption)
  assert seq,caption
  j=queue.allocate_new_job(u.MoviePipelineExecutorJob)
  j.job_name=caption
  j.map=u.SoftObjectPath('/Game/Maps/ChunlaiGarden.ChunlaiGarden')
  j.sequence=u.SoftObjectPath(seq.get_path_name())
  setting=j.get_configuration().find_or_add_setting_by_class
  setting(u.MoviePipelineDeferredPassBase)
  setting(u.MoviePipelineImageSequenceOutput_PNG)
  out=setting(u.MoviePipelineOutputSetting)
  out.output_resolution=u.IntPoint(w,h)
  out.output_directory=u.DirectoryPath((project/'Renders').as_posix())
  out.file_name_format=prefix+caption+'_{frame_number}'
  out.override_existing_output=True
  aa=setting(u.MoviePipelineAntiAliasingSetting)
  aa.override_anti_aliasing=True
  aa.anti_aliasing_method=u.AntiAliasingMethod.AAM_NONE
  aa.spatial_sample_count=count
  aa.temporal_sample_count=1
  aa.engine_warm_up_count=12
  aa.render_warm_up_count=12
  aa.render_warm_up_frames=True
  aa.use_camera_cut_for_warm_up=False
  overrides=setting(u.MoviePipelineGameOverrideSetting)
  overrides.cinematic_quality_settings=False
  overrides.texture_streaming=u.MoviePipelineTextureStreamingMethod.NONE
  overrides.use_lod_zero=False
 executor=mrq.render_queue_instance_with_executor(queue,u.MoviePipelinePIEExecutor)
 executor.on_executor_finished_delegate.add_callable_unique(finish)
 announce('Movie Render Queue '+str(executor))

if __name__=='__main__':
 try:
  verify()
  render_stills(3840,2160,32,'UHD_')
 except Exception:
  announce(traceback.format_exc())
  if batch:u.SystemLibrary.quit_editor()
  raise
