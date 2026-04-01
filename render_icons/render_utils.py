import bpy
import os


def setup_render_settings(resolution_x, resolution_y):
    """Configure render settings for transparent icon rendering."""
    scene = bpy.context.scene
    render = scene.render

    render.resolution_x = resolution_x
    render.resolution_y = resolution_y
    render.resolution_percentage = 100

    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGBA"
    render.image_settings.compression = 15

    # Enable transparent background
    render.film_transparent = True

    # If using Cycles, set film to transparent
    if scene.render.engine == "CYCLES":
        scene.cycles.film_transparent = True


def render_and_save(fbx_filepath):
    """
    Render the current scene and save the result next to the FBX file.
    Output filename format: Ti_<fbx_name>.png
    """
    fbx_dir = os.path.dirname(fbx_filepath)
    fbx_name = os.path.splitext(os.path.basename(fbx_filepath))[0]
    output_filename = f"Ti_{fbx_name}.png"
    output_path = os.path.join(fbx_dir, output_filename)

    bpy.context.scene.render.filepath = output_path
    bpy.ops.render.render(write_still=True)

    return output_path