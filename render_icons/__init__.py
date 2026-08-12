bl_info = {
    "name": "Render Object Icons",
    "author": "Alek R",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Render Icons",
    "description": "Batch render icons from FBX files with transparent background",
    "category": "Render",
}

import bpy
from . import operators
from . import ui
from .properties import (
    RenderIconsProperties,
    RenderIconsFileItem,
    RenderIconsAddonItem,
)


classes = (
    RenderIconsFileItem,
    RenderIconsAddonItem,
    RenderIconsProperties,
    ui.RENDERICONS_UL_file_list,
    ui.RENDERICONS_UL_addon_list,
    operators.RENDERICONS_OT_select_files,
    operators.RENDERICONS_OT_add_files,
    operators.RENDERICONS_OT_remove_file,
    operators.RENDERICONS_OT_clear_files,
    operators.RENDERICONS_OT_add_operator,
    operators.RENDERICONS_OT_remove_operator,
    operators.RENDERICONS_OT_batch_render,
    ui.RENDERICONS_PT_main_panel,
    ui.RENDERICONS_PT_camera_settings,
    ui.RENDERICONS_PT_addon_settings,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.render_icons = bpy.props.PointerProperty(type=RenderIconsProperties)


def unregister():
    del bpy.types.Scene.render_icons
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
