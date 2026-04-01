import bpy
import json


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
        layout.operator("render_icons.select_files", icon="FILE_FOLDER")

        # Show selected files count
        file_list_json = context.scene.get("render_icons_file_list", "[]")
        file_list = json.loads(file_list_json)
        if file_list:
            layout.label(text=f"Files selected: {len(file_list)}", icon="CHECKMARK")
        else:
            layout.label(text="No files selected", icon="ERROR")

        layout.separator()

        # Render button
        row = layout.row()
        row.scale_y = 1.5
        row.operator("render_icons.batch_render", icon="RENDER_STILL")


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

        layout.label(text="Operator bl_idname (e.g. material.auto_assign):")
        layout.prop(props, "external_addon_operator", text="")