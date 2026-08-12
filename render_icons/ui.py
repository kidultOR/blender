import bpy
import json


class RENDERICONS_UL_file_list(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_property, index):
        layout.label(text=item.name, icon="FILE")


class RENDERICONS_UL_addon_list(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_property, index):
        row = layout.row(align=True)
        row.prop(item, "enabled", text="")
        row.prop(item, "operator_key", text="", icon="DRIVER")


class RENDERICONS_PT_main_panel(bpy.types.Panel):
    """Main panel for the Render Icons addon."""

    bl_label = "Render Icons"
    bl_idname = "RENDERICONS_PT_main_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Render Icons"

    def draw(self, context):
        layout = self.layout
        props = context.scene.render_icons

        # Resolution settings
        box = layout.box()
        box.label(text="Render Resolution", icon="IMAGE_DATA")
        row = box.row(align=True)
        row.prop(props, "resolution_x", text="W")
        row.prop(props, "resolution_y", text="H")

        layout.separator()

        # File selection
        box = layout.box()
        box.label(text="FBX Files", icon="FILE_FOLDER")
        box.template_list(
            "RENDERICONS_UL_file_list", "", props, "selected_files",
            props, "selected_files_index", rows=4,
        )
        row = box.row(align=True)
        row.operator("render_icons.add_files", icon="ADD", text="Add")
        row.operator("render_icons.remove_file", icon="REMOVE", text="Remove")
        row.operator("render_icons.clear_files", icon="X", text="Clear")

        layout.separator()
        row = layout.row()
        row.scale_y = 1.5
        row.operator("render_icons.batch_render", icon="RENDER_STILL", text="Render Icons")

class RENDERICONS_PT_camera_settings(bpy.types.Panel):
    """Sub-panel for camera positioning settings."""

    bl_label = "Camera Settings"
    bl_idname = "RENDERICONS_PT_camera_settings"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Render Icons"
    bl_parent_id = "RENDERICONS_PT_main_panel"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = self.layout
        props = context.scene.render_icons

        layout.prop(props, "front_axis")
        layout.prop(props, "camera_azimuth")
        layout.prop(props, "camera_elevation")
        layout.prop(props, "camera_distance_extra")


class RENDERICONS_PT_addon_settings(bpy.types.Panel):
    """Sub-panel for external addon application settings."""

    bl_label = "External Addon"
    bl_idname = "RENDERICONS_PT_addon_settings"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Render Icons"
    bl_parent_id = "RENDERICONS_PT_main_panel"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context):
        layout = self.layout
        props = context.scene.render_icons

        box = layout.box()
        box.label(text="Operators Stack", icon="MODIFIER")
        box.template_list(
            "RENDERICONS_UL_addon_list", "", props, "external_addons",
            props, "external_addons_index", rows=3,
        )
        row = box.row(align=True)
        row.operator("render_icons.add_operator", icon="ADD", text="Add")
        row.operator("render_icons.remove_operator", icon="REMOVE", text="Remove")


