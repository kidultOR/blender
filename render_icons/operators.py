import bpy
import os
from bpy.props import CollectionProperty, StringProperty
from bpy_extras.io_utils import ImportHelper

from . import camera_utils
from . import import_utils
from . import render_utils
from . import addon_applicator


class RENDERICONS_OT_select_files(bpy.types.Operator, ImportHelper):
    """Select FBX files for batch icon rendering."""

    bl_idname = "render_icons.select_files"
    bl_label = "Select FBX Files"
    bl_options = {"REGISTER"}

    filter_glob: StringProperty(default="*.fbx", options={"HIDDEN"})
    files: CollectionProperty(type=bpy.types.OperatorFileListElement)
    directory: StringProperty(subtype="DIR_PATH")

    def execute(self, context):
        props = context.scene.render_icons
        props.selected_files_dir = self.directory

        props.selected_files.clear()
        for selected_file in self.files:
            if selected_file.name.lower().endswith(".fbx"):
                item = props.selected_files.add()
                item.name = selected_file.name
                item.filepath = os.path.join(self.directory, selected_file.name)

        props.selected_files_index = 0
        self.report({"INFO"}, f"Selected {len(props.selected_files)} FBX file(s)")
        return {"FINISHED"}


class RENDERICONS_OT_add_files(bpy.types.Operator, ImportHelper):
    """Add FBX files to the current selection."""

    bl_idname = "render_icons.add_files"
    bl_label = "Add FBX Files"
    filter_glob: StringProperty(default="*.fbx", options={"HIDDEN"})
    files: CollectionProperty(type=bpy.types.OperatorFileListElement)
    directory: StringProperty(subtype="DIR_PATH")

    def execute(self, context):
        props = context.scene.render_icons
        props.selected_files_dir = self.directory
        existing = {item.filepath for item in props.selected_files}
        for selected_file in self.files:
            filepath = os.path.join(self.directory, selected_file.name)
            if selected_file.name.lower().endswith(".fbx") and filepath not in existing:
                item = props.selected_files.add()
                item.name = selected_file.name
                item.filepath = filepath
        return {"FINISHED"}


class RENDERICONS_OT_remove_file(bpy.types.Operator):
    bl_idname = "render_icons.remove_file"
    bl_label = "Remove File"

    def execute(self, context):
        props = context.scene.render_icons
        if 0 <= props.selected_files_index < len(props.selected_files):
            props.selected_files.remove(props.selected_files_index)
            props.selected_files_index = min(
                props.selected_files_index, max(0, len(props.selected_files) - 1)
            )
        return {"FINISHED"}


class RENDERICONS_OT_clear_files(bpy.types.Operator):
    bl_idname = "render_icons.clear_files"
    bl_label = "Clear Files"

    def execute(self, context):
        props = context.scene.render_icons
        props.selected_files.clear()
        props.selected_files_index = 0
        return {"FINISHED"}


class RENDERICONS_OT_add_operator(bpy.types.Operator):
    bl_idname = "render_icons.add_operator"
    bl_label = "Add Operator"

    def execute(self, context):
        props = context.scene.render_icons
        item = props.external_addons.add()
        item.operator_key = "SHADE_SMOOTH"
        props.external_addons_index = len(props.external_addons) - 1
        return {"FINISHED"}


class RENDERICONS_OT_remove_operator(bpy.types.Operator):
    bl_idname = "render_icons.remove_operator"
    bl_label = "Remove Operator"

    def execute(self, context):
        props = context.scene.render_icons
        if 0 <= props.external_addons_index < len(props.external_addons):
            props.external_addons.remove(props.external_addons_index)
            props.external_addons_index = min(
                props.external_addons_index, max(0, len(props.external_addons) - 1)
            )
        return {"FINISHED"}


class RENDERICONS_OT_batch_render(bpy.types.Operator):
    """Run batch rendering of icons for selected FBX files."""

    bl_idname = "render_icons.batch_render"
    bl_label = "Render Icons"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        import json
        import os

        props = context.scene.render_icons
        directory = props.selected_files_dir

        file_list = list(props.selected_files)

        if not file_list:
            self.report({"WARNING"}, "No FBX files selected. Use 'Select FBX Files' first.")
            return {"CANCELLED"}

        # Ensure camera exists
        camera = context.scene.camera
        if camera is None:
            self.report({"ERROR"}, "No active camera in the scene.")
            return {"CANCELLED"}

        # Setup render
        render_utils.setup_render_settings(props.resolution_x, props.resolution_y)

        rendered_count = 0

        for filename in file_list:
            filepath = filename.filepath or os.path.join(directory, filename.name)

            if not os.path.isfile(filepath):
                self.report({"WARNING"}, f"File not found: {filepath}")
                continue

            # Step 1: Import FBX
            new_objects = import_utils.import_fbx(filepath, props.front_axis)

            if not new_objects:
                self.report({"WARNING"}, f"No objects imported from: {filename}")
                continue

            # Step 2: Apply external addon if specified
            operator_ids = [
                addon_applicator.operator_id_from_key(item.operator_key)
                for item in props.external_addons
                if item.enabled
            ]
            if not operator_ids and props.external_addon_operator:
                operator_ids = [props.external_addon_operator]
            addon_applicator.apply_external_operators(new_objects, operator_ids)

            # Step 3: Position camera
            camera_utils.position_camera(
                camera,
                new_objects,
                azimuth_deg=props.camera_azimuth,
                elevation_deg=props.camera_elevation,
                extra_distance=props.camera_distance_extra,
                resolution_x=props.resolution_x,
                resolution_y=props.resolution_y,
            )

            # Step 4: Render and save
            output_path = render_utils.render_and_save(filepath)
            self.report({"INFO"}, f"Saved: {output_path}")
            rendered_count += 1

            # Step 5: Clean up imported objects
            import_utils.remove_objects(new_objects)

        self.report({"INFO"}, f"Batch render complete: {rendered_count} icon(s) rendered.")
        return {"FINISHED"}
