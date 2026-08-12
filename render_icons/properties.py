import bpy
from bpy.props import (
    IntProperty,
    FloatProperty,
    StringProperty,
    EnumProperty,
    CollectionProperty,
)
from bpy.types import PropertyGroup


OPERATOR_CATALOG = (
    ("SHADE_SMOOTH", "object.shade_smooth", "Shade Smooth (Blender)"),
    ("CONVERT_ACTIONS", "actions_to_nla.convert_actions", "Convert Actions to NLA"),
    ("CLEAN_NLA_NAMES", "anim.clean_nla_names", "Clean NLA Names"),
    ("SETUP_MATERIAL", "material.setup_metarial", "Setup Material"),
    ("SETUP_MATERIAL_GLB", "material.setup_material_glb", "Setup Material for GLB"),
    ("RENDER_ICONS_BATCH", "render_icons.batch_render", "Render Icons: Batch Render"),
)


def get_operator_catalog(self, context):
    return [(key, label, f"Operator ID: {operator_id}")
            for key, operator_id, label in OPERATOR_CATALOG]


class RenderIconsFileItem(PropertyGroup):
    filepath: StringProperty(name="File Path", subtype="FILE_PATH")
    name: StringProperty(name="Name")


class RenderIconsAddonItem(PropertyGroup):
    operator_key: EnumProperty(
        name="Operator",
        description="Operator to apply to imported objects",
        items=get_operator_catalog,
    )
    enabled: bpy.props.BoolProperty(name="Enabled", default=True)


class RenderIconsProperties(PropertyGroup):
    """All user-configurable properties for the addon."""

    resolution_x: IntProperty(
        name="Resolution X",
        description="Render width in pixels",
        default=1024,
        min=64,
        max=8192,
    )
    resolution_y: IntProperty(
        name="Resolution Y",
        description="Render height in pixels",
        default=1024,
        min=64,
        max=8192,
    )

    front_axis: EnumProperty(
        name="Front Axis",
        description="Front axis of the imported object",
        items=[
            ("X", "X", "X axis is front"),
            ("Y", "Y", "Y axis is front"),
            ("Z", "Z", "Z axis is front"),
            ("-X", "-X", "-X axis is front"),
            ("-Y", "-Y", "-Y axis is front (default FBX)"),
            ("-Z", "-Z", "-Z axis is front"),
        ],
        default="-Y",
    )

    camera_azimuth: FloatProperty(
        name="Azimuth Angle (°)",
        description="Horizontal rotation angle around the object in degrees (0 = front axis view)",
        default=45.0,
        min=-360.0,
        max=360.0,
        step=100,
        precision=1,
    )
    camera_elevation: FloatProperty(
        name="Elevation Angle (°)",
        description="Vertical rotation angle around the object in degrees (0 = front axis view)",
        default=30.0,
        min=-89.0,
        max=89.0,
        step=100,
        precision=1,
    )

    camera_distance_extra: FloatProperty(
        name="Extra Distance",
        description="Additional distance to move the camera back from the object after auto-fit",
        default=0.0,
        min=0.0,
        max=100.0,
        step=10,
        precision=2,
    )
    selected_files: CollectionProperty(type=RenderIconsFileItem)
    selected_files_index: IntProperty(default=0)

    external_addons: CollectionProperty(type=RenderIconsAddonItem)
    external_addons_index: IntProperty(default=0)

    external_addon_operator: StringProperty(
        name="External Operator",
        description="Legacy single operator setting",
        default="",
    )

    selected_files_dir: StringProperty(
        name="Files Directory",
        description="Directory of selected FBX files",
        default="",
        subtype="DIR_PATH",
    )
