bl_info = {
    "name": "Batch FBX to GLB Exporter",
    "author": "Alek R",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "File > Batch FBX to GLB",
    "description": "Batch import FBX files, apply selected addons, and export as GLB",
    "category": "Import-Export",
}

import bpy
import os
from bpy.props import (
    StringProperty,
    CollectionProperty,
    IntProperty,
    EnumProperty,
    BoolProperty,
)
from bpy.types import Operator, Panel, PropertyGroup, UIList
from bpy_extras.io_utils import ImportHelper


# Operators from this repository that can be selected in the processing stack.
# Keep this catalog in sync when adding a callable operator to the repository.
OPERATOR_CATALOG = (
    ("SHADE_SMOOTH", "object.shade_smooth", "Shade Smooth (Blender)"),
    ("CONVERT_ACTIONS", "actions_to_nla.convert_actions", "Convert Actions to NLA"),
    ("CLEAN_NLA_NAMES", "anim.clean_nla_names", "Clean NLA Names"),
    ("SETUP_MATERIAL", "material.setup_metarial", "Setup Material"),
    ("SETUP_MATERIAL_GLB", "material.setup_material_glb", "Setup Material for GLB"),
    ("RENDER_ICONS_BATCH", "render_icons.batch_render", "Render Icons: Batch Render"),
    ("RENDER_ICONS_SELECT", "render_icons.select_files", "Render Icons: Select Files"),
)


def _get_operator_catalog(self, context):
    """Return repository operators for the operator-stack dropdown."""
    return [(key, label, f"Operator ID: {operator_id}")
            for key, operator_id, label in OPERATOR_CATALOG]


def _operator_id(key):
    """Convert a dropdown key to the actual Blender operator idname."""
    return next(operator_id for catalog_key, operator_id, _ in OPERATOR_CATALOG
                if catalog_key == key)


# ---------------------------------------------------------------------------
#  Property groups
# ---------------------------------------------------------------------------

class BATCHEXP_FileItem(PropertyGroup):
    """One FBX file in the import list."""
    filepath: StringProperty(name="File Path", subtype='FILE_PATH')
    name: StringProperty(name="Name")


class BATCHEXP_AddonItem(PropertyGroup):
    """An addon (operator) to apply after import."""
    operator_key: EnumProperty(
        name="Operator ID",
        description="Select an operator from this repository",
        items=_get_operator_catalog,
    )
    enabled: BoolProperty(name="Enabled", default=True)


# ---------------------------------------------------------------------------
#  UI Lists
# ---------------------------------------------------------------------------

class BATCHEXP_UL_FileList(UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_property, index):
        layout.label(text=os.path.basename(item.filepath), icon='FILE')


class BATCHEXP_UL_AddonList(UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_property, index):
        row = layout.row(align=True)
        row.prop(item, "enabled", text="")
        row.prop(item, "operator_key", text="", icon='DRIVER')


# ---------------------------------------------------------------------------
#  Operators
# ---------------------------------------------------------------------------

class BATCHEXP_OT_AddFiles(Operator, ImportHelper):
    """Select FBX files to add to the batch list."""
    bl_idname = "batchexp.add_files"
    bl_label = "Add FBX Files"

    filter_glob: StringProperty(default="*.fbx", options={'HIDDEN'})
    files: CollectionProperty(type=bpy.types.OperatorFileListElement)
    directory: StringProperty(subtype='DIR_PATH')

    def execute(self, context):
        props = context.scene.batch_export
        for f in self.files:
            item = props.files.add()
            item.filepath = os.path.join(self.directory, f.name)
            item.name = f.name
        self.report({'INFO'}, f"Added {len(self.files)} file(s)")
        return {'FINISHED'}


class BATCHEXP_OT_RemoveFile(Operator):
    """Remove the selected file from the list."""
    bl_idname = "batchexp.remove_file"
    bl_label = "Remove File"

    def execute(self, context):
        props = context.scene.batch_export
        idx = props.file_index
        if 0 <= idx < len(props.files):
            props.files.remove(idx)
            props.file_index = min(idx, len(props.files) - 1)
        return {'FINISHED'}


class BATCHEXP_OT_ClearFiles(Operator):
    """Clear all files from the list."""
    bl_idname = "batchexp.clear_files"
    bl_label = "Clear All Files"

    def execute(self, context):
        context.scene.batch_export.files.clear()
        context.scene.batch_export.file_index = 0
        return {'FINISHED'}


class BATCHEXP_OT_AddAddon(Operator):
    """Add an operator to the processing stack."""
    bl_idname = "batchexp.add_addon"
    bl_label = "Add Operator"

    def execute(self, context):
        props = context.scene.batch_export
        item = props.addons.add()
        item.operator_key = "SHADE_SMOOTH"
        item.enabled = True
        return {'FINISHED'}


class BATCHEXP_OT_RemoveAddon(Operator):
    """Remove the selected operator from the stack."""
    bl_idname = "batchexp.remove_addon"
    bl_label = "Remove Operator"

    def execute(self, context):
        props = context.scene.batch_export
        idx = props.addon_index
        if 0 <= idx < len(props.addons):
            props.addons.remove(idx)
            props.addon_index = min(idx, len(props.addons) - 1)
        return {'FINISHED'}


def _get_glb_presets(self, context):
    """Dynamically enumerate available glTF export operator presets."""
    preset_dir = bpy.utils.preset_paths("operator/export_scene.gltf/")
    items = [('NONE', '— No Preset —', 'Export with default settings')]
    for d in preset_dir:
        if os.path.isdir(d):
            for fname in sorted(os.listdir(d)):
                if fname.endswith(".py"):
                    name = os.path.splitext(fname)[0]
                    items.append((os.path.join(d, fname), name, f"Preset: {name}"))
    return items


def _clean_scene():
    """Remove all objects, orphan data and collections from the current scene."""
    # Switch to object mode if possible
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    # Select and delete every object
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=True)

    # Purge orphan data-blocks (meshes, materials, textures, etc.)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


class BATCHEXP_OT_Run(Operator):
    """Run the batch FBX → GLB pipeline."""
    bl_idname = "batchexp.run"
    bl_label = "Run Batch Export"

    def execute(self, context):
        props = context.scene.batch_export

        if not props.files:
            self.report({'WARNING'}, "No FBX files in the list.")
            return {'CANCELLED'}

        # Cache everything BEFORE the loop because scene props persist
        # but we want to be safe and avoid stale references.
        file_paths = [bpy.path.abspath(f.filepath) for f in props.files]
        addon_ids = [_operator_id(a.operator_key) for a in props.addons if a.enabled]
        preset_path = props.glb_preset

        success = 0
        errors = []
        total = len(file_paths)

        for fbx_path in file_paths:
            if not os.path.isfile(fbx_path):
                errors.append(f"Not found: {fbx_path}")
                continue

            # ---- Clean scene ------------------------------------------------
            _clean_scene()

            # ---- Import FBX -------------------------------------------------
            try:
                bpy.ops.import_scene.fbx(filepath=fbx_path)
            except Exception as e:
                errors.append(f"Import failed ({os.path.basename(fbx_path)}): {e}")
                continue

            # ---- Select all imported objects ---------------------------------
            imported_objects = list(bpy.context.scene.objects)
            bpy.ops.object.select_all(action='DESELECT')
            for obj in imported_objects:
                obj.select_set(True)
            if imported_objects:
                bpy.context.view_layer.objects.active = imported_objects[0]

            # ---- Apply addon operators --------------------------------------
            for op_id in addon_ids:
                if not op_id:
                    continue
                parts = op_id.split(".")
                if len(parts) != 2:
                    errors.append(f"Invalid operator id: {op_id}")
                    continue
                category, name = parts
                op_callable = getattr(getattr(bpy.ops, category, None), name, None)
                if op_callable is None:
                    errors.append(f"Operator not found: {op_id}")
                    continue
                try:
                    op_callable()
                except Exception as e:
                    errors.append(f"Operator {op_id} error on {os.path.basename(fbx_path)}: {e}")

            # ---- Build output path ------------------------------------------
            dir_name = os.path.dirname(fbx_path)
            base_name = os.path.splitext(os.path.basename(fbx_path))[0]
            glb_path = os.path.join(dir_name, base_name + ".glb")

            # ---- Load preset if selected ------------------------------------
            preset_kwargs = {}
            if preset_path and preset_path != 'NONE':
                preset_kwargs = _load_preset_as_kwargs(preset_path)

            # ---- Export GLB -------------------------------------------------
            try:
                bpy.ops.export_scene.gltf(
                    filepath=glb_path,
                    export_format='GLB',
                    **preset_kwargs,
                )
                success += 1
            except Exception as e:
                errors.append(f"Export failed ({base_name}): {e}")

        # ---- Report ---------------------------------------------------------
        msg = f"Batch done: {success}/{total} exported."
        if errors:
            msg += f" Errors: {len(errors)}"
            for err in errors:
                print(f"[BatchExport] {err}")
        self.report({'INFO'}, msg)
        return {'FINISHED'}


def _load_preset_as_kwargs(preset_path):
    """Execute a Blender operator preset .py and return its kwargs dict."""
    namespace = {}
    try:
        with open(preset_path, 'r', encoding='utf-8') as f:
            code = f.read()
        # Preset files typically call op.some_prop = value.
        # We intercept by running in a controlled namespace.
        exec(compile(code, preset_path, 'exec'), namespace)
    except Exception:
        pass
    # Presets set 'op' attributes; we extract any that were set.
    kwargs = {}
    op = namespace.get('op')
    if op and hasattr(op, '__dict__'):
        kwargs = dict(op.__dict__)
    return kwargs


# ---------------------------------------------------------------------------
#  Scene-level property group
# ---------------------------------------------------------------------------

class BATCHEXP_Props(PropertyGroup):
    files: CollectionProperty(type=BATCHEXP_FileItem)
    file_index: IntProperty(default=0)

    addons: CollectionProperty(type=BATCHEXP_AddonItem)
    addon_index: IntProperty(default=0)

    glb_preset: EnumProperty(
        name="GLB Preset",
        description="Select a glTF/GLB export preset",
        items=_get_glb_presets,
    )


# ---------------------------------------------------------------------------
#  Panel
# ---------------------------------------------------------------------------

class BATCHEXP_PT_MainPanel(Panel):
    bl_label = "Batch FBX → GLB"
    bl_idname = "BATCHEXP_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Batch Export'

    def draw(self, context):
        layout = self.layout
        props = context.scene.batch_export

        # --- Files -----------------------------------------------------------
        box = layout.box()
        box.label(text="FBX Files", icon='FILE_FOLDER')
        box.template_list(
            "BATCHEXP_UL_FileList", "",
            props, "files",
            props, "file_index",
            rows=4,
        )
        row = box.row(align=True)
        row.operator("batchexp.add_files", icon='ADD', text="Add")
        row.operator("batchexp.remove_file", icon='REMOVE', text="Remove")
        row.operator("batchexp.clear_files", icon='X', text="Clear")

        # --- Addons / Operators ----------------------------------------------
        box = layout.box()
        box.label(text="Operators Stack", icon='MODIFIER')
        box.template_list(
            "BATCHEXP_UL_AddonList", "",
            props, "addons",
            props, "addon_index",
            rows=3,
        )
        row = box.row(align=True)
        row.operator("batchexp.add_addon", icon='ADD', text="Add")
        row.operator("batchexp.remove_addon", icon='REMOVE', text="Remove")

        # --- GLB Preset ------------------------------------------------------
        box = layout.box()
        box.label(text="GLB Export Preset", icon='EXPORT')
        box.prop(props, "glb_preset", text="")

        # --- Run -------------------------------------------------------------
        layout.separator()
        layout.operator("batchexp.run", icon='PLAY', text="Run Batch Export")


# ---------------------------------------------------------------------------
#  Registration
# ---------------------------------------------------------------------------

classes = (
    BATCHEXP_FileItem,
    BATCHEXP_AddonItem,
    BATCHEXP_UL_FileList,
    BATCHEXP_UL_AddonList,
    BATCHEXP_OT_AddFiles,
    BATCHEXP_OT_RemoveFile,
    BATCHEXP_OT_ClearFiles,
    BATCHEXP_OT_AddAddon,
    BATCHEXP_OT_RemoveAddon,
    BATCHEXP_OT_Run,
    BATCHEXP_Props,
    BATCHEXP_PT_MainPanel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.batch_export = bpy.props.PointerProperty(type=BATCHEXP_Props)


def unregister():
    del bpy.types.Scene.batch_export
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
