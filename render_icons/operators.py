import bpy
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

        # Store file list in a custom scene property as JSON
        import json
        file_list = [f.name for f in self.files if f.name.lower().endswith(".fbx")]
        context.scene["render_icons_file_list"] = json.dumps(file_list)

        self.report({"INFO"}, f"Selected {len(file_list)} FBX file(s)")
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

        # Retrieve file list
        file_list_json = context.scene.get("render_icons_file_list", "[]")
        file_list = json.loads(file_list_json)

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
            filepath = os.path.join(directory, filename)

            if not os.path.isfile(filepath):
                self.report({"WARNING"}, f"File not found: {filepath}")
                continue

            # Step 1: Import FBX
            new_objects = import_utils.import_fbx(filepath, props.front_axis)

            if not new_objects:
                self.report({"WARNING"}, f"No objects imported from: {filename}")
                continue

            # Step 2: Apply external addon if specified
            if props.external_addon_operator:
                addon_applicator.apply_external_operator(
                    new_objects, props.external_addon_operator
                )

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