import bpy


def get_scene_object_names():
    """Return a set of all current object names in the scene."""
    return set(obj.name for obj in bpy.data.objects)


def import_fbx(filepath, front_axis="-Y"):
    """
    Import an FBX file into the current scene.
    Returns a list of newly imported objects.
    """
    before = get_scene_object_names()

    axis_map = {
        "X": "X",
        "Y": "Y",
        "Z": "Z",
        "-X": "X",
        "-Y": "Y",
        "-Z": "Z",
    }
    axis_forward = axis_map.get(front_axis, "Y")
    use_negative = front_axis.startswith("-")
    forward_str = f"-{axis_forward}" if use_negative else axis_forward

    bpy.ops.import_scene.fbx(
        filepath=filepath,
        axis_forward=forward_str,
        axis_up="Z",
    )

    after = get_scene_object_names()
    new_names = after - before
    new_objects = [bpy.data.objects[name] for name in new_names if name in bpy.data.objects]

    return new_objects


def remove_objects(objects):
    """Remove a list of objects and their mesh data from the scene."""
    meshes_to_remove = []

    for obj in objects:
        if obj.type == "MESH" and obj.data:
            meshes_to_remove.append(obj.data)
        bpy.data.objects.remove(obj, do_unlink=True)

    for mesh in meshes_to_remove:
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)