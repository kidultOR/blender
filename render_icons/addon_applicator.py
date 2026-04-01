import bpy


def apply_external_operator(objects, operator_idname):
    """
    Apply an external Blender operator to each mesh object.
    operator_idname should be in dot notation, e.g. 'material.auto_assign'.
    Returns True if at least one call succeeded.
    """
    if not operator_idname or not operator_idname.strip():
        return False

    parts = operator_idname.strip().split(".")
    if len(parts) != 2:
        print(f"[RenderIcons] Invalid operator idname: {operator_idname}")
        return False

    category, name = parts
    op_callable = getattr(getattr(bpy.ops, category, None), name, None)

    if op_callable is None:
        print(f"[RenderIcons] Operator not found: {operator_idname}")
        return False

    success = False
    for obj in objects:
        if obj.type != "MESH":
            continue
        # Select only this object
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj

        try:
            op_callable()
            success = True
        except Exception as e:
            print(f"[RenderIcons] Failed to apply '{operator_idname}' to '{obj.name}': {e}")

    return success