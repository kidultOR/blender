import bpy


OPERATOR_IDS = {
    "SHADE_SMOOTH": "object.shade_smooth",
    "CONVERT_ACTIONS": "actions_to_nla.convert_actions",
    "CLEAN_NLA_NAMES": "anim.clean_nla_names",
    "SETUP_MATERIAL": "material.setup_metarial",
    "SETUP_MATERIAL_GLB": "material.setup_material_glb",
    "RENDER_ICONS_BATCH": "render_icons.batch_render",
}


def operator_id_from_key(operator_key):
    return OPERATOR_IDS.get(operator_key, operator_key)


def apply_external_operator(objects, operator_idname):
    """
    Apply an external Blender operator to the imported objects as a group.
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

    selectable_objects = [obj for obj in objects if obj.name in bpy.data.objects]
    if not selectable_objects:
        return False

    bpy.ops.object.select_all(action="DESELECT")
    for obj in selectable_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = selectable_objects[0]

    try:
        op_callable()
        return True
    except Exception as e:
        print(f"[RenderIcons] Failed to apply '{operator_idname}': {e}")
        return False


def apply_external_operators(objects, operator_ids):
    """Apply a sequence of operators to every imported mesh object."""
    success = False
    for operator_id in operator_ids:
        if apply_external_operator(objects, operator_id):
            success = True
    return success
