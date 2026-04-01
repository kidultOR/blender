import bpy
import math
import mathutils


CAMERA_PADDING = 1.15  # 15% padding around the object


def get_combined_bounding_box(objects):
    """Calculate the combined axis-aligned bounding box for a list of objects."""
    min_corner = mathutils.Vector((float("inf"),) * 3)
    max_corner = mathutils.Vector((float("-inf"),) * 3)

    for obj in objects:
        if obj.type != "MESH":
            continue
        bbox_corners = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
        for corner in bbox_corners:
            min_corner.x = min(min_corner.x, corner.x)
            min_corner.y = min(min_corner.y, corner.y)
            min_corner.z = min(min_corner.z, corner.z)
            max_corner.x = max(max_corner.x, corner.x)
            max_corner.y = max(max_corner.y, corner.y)
            max_corner.z = max(max_corner.z, corner.z)

    return min_corner, max_corner


def compute_camera_distance(bbox_size, fov, aspect_ratio):
    """Compute the minimal distance so the object fits within the camera frustum."""
    max_dim = max(bbox_size.x, bbox_size.y, bbox_size.z)
    half_fov = fov / 2.0
    distance = (max_dim * CAMERA_PADDING) / (2.0 * math.tan(half_fov))
    if aspect_ratio < 1.0:
        distance /= aspect_ratio
    return distance


def position_camera(
    camera, objects, azimuth_deg=0.0, elevation_deg=0.0,
    extra_distance=0.0, resolution_x=1024, resolution_y=1024
):
    """
    Position the camera around the bounding box center of the given objects.
    azimuth_deg: horizontal rotation in degrees (0 = front axis view).
    elevation_deg: vertical rotation in degrees (0 = front axis view).
    The camera always looks at the bounding box center.
    """
    if not objects:
        return

    min_corner, max_corner = get_combined_bounding_box(objects)
    center = (min_corner + max_corner) / 2.0
    bbox_size = max_corner - min_corner

    cam_data = camera.data
    fov = cam_data.angle
    aspect_ratio = resolution_x / resolution_y

    distance = compute_camera_distance(bbox_size, fov, aspect_ratio)
    distance += extra_distance

    azimuth = math.radians(azimuth_deg)
    elevation = math.radians(elevation_deg)
    # Spherical to cartesian (0, 0 = looking along -Y axis, i.e. front view)
    cam_x = center.x + distance * math.cos(elevation) * math.sin(azimuth)
    cam_y = center.y - distance * math.cos(elevation) * math.cos(azimuth)
    cam_z = center.z + distance * math.sin(elevation)



    camera.location = mathutils.Vector((cam_x, cam_y, cam_z))

    # Point camera at center of the object
    direction = center - camera.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    camera.rotation_euler = rot_quat.to_euler()