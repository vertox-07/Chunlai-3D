"""ChunlaiGarden weather presets: fog density and start distance in cm."""
FOG = {
    'Aerial haze':   (0.005, 4500.0),
    'Evening haze':  (0.013, 3450.0),
    'Moon haze':     (0.016, 3000.0),
    'Snowfall haze': (0.026, 1450.0),
}


def apply_fog(component, label):
    density, start = FOG[label]
    component.set_fog_density(density)
    component.set_start_distance(start)


def update_map():
    import unreal as u
    level = u.get_editor_subsystem(u.LevelEditorSubsystem)
    assert level.load_level('/Game/Maps/ChunlaiGarden')
    actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    layers = [a for a in actors if isinstance(a, u.ExponentialHeightFog)]
    assert sorted(a.get_actor_label() for a in layers) == sorted(FOG)
    for actor in layers:
        label = actor.get_actor_label()
        fog = actor.root_component
        before = (fog.get_editor_property('fog_density'), fog.get_editor_property('start_distance'))
        fog.modify()
        apply_fog(fog, label)
        u.log(f'Campus fog {label}: {before} -> {FOG[label]}')
    assert level.save_current_level()


if __name__ == '__main__':
    update_map()
