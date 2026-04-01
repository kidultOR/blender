import bpy
from bpy.props import (
    IntProperty,
    FloatProperty,
    StringProperty,
    EnumProperty,
    CollectionProperty,
)
from bpy.types import PropertyGroup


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
    external_addon_operator: StringProperty(
        name="External Operator",
        description="bl_idname of an external operator to apply to each object (e.g. 'material.auto_assign')",
        default="",
    )

    selected_files_dir: StringProperty(
        name="Files Directory",
        description="Directory of selected FBX files",
        default="",
        subtype="DIR_PATH",
    )