bl_info = {
    "name": "Setup Material GLB",
    "author": "Your Name",
    "version": (1, 0),
    "blender": (2, 80, 0),
    "location": "View3D > Sidebar > Material",
    "description": "Sets material parameters for GLB export",
    "category": "Material",
}

import bpy

class MATERIAL_OT_setup_material_glb(bpy.types.Operator):
    """Set material parameters for GLB"""
    bl_idname = "material.setup_material_glb"  # HERE IT IS!
    bl_label = "Setup Material GLB"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        selected_objects = context.selected_objects
        
        if not selected_objects:
            self.report({'WARNING'}, "No selected objects")
            return {'CANCELLED'}
        
        materials_updated = 0
        
        for obj in selected_objects:
            if obj.type == 'MESH' and obj.data.materials:
                for material in obj.data.materials:
                    if material and material.use_nodes:
                        for node in material.node_tree.nodes:
                            if node.type == 'BSDF_PRINCIPLED':
                                node.inputs['Metallic'].default_value = 0.2
                                node.inputs['Roughness'].default_value = 0.8
                                node.inputs['Specular IOR Level'].default_value = 0
                                materials_updated += 1
        
        self.report({'INFO'}, f"Materials updated: {materials_updated}")
        return {'FINISHED'}

class MATERIAL_PT_glb_setup_panel(bpy.types.Panel):
    """Side panel for GLB material setup"""
    bl_label = "GLB Material Tools"
    bl_idname = "MATERIAL_PT_glb_setup_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Material'
    
    def draw(self, context):
        layout = self.layout
        layout.operator("material.setup_material_glb")

def register():
    bpy.utils.register_class(MATERIAL_OT_setup_material_glb)
    bpy.utils.register_class(MATERIAL_PT_glb_setup_panel)

def unregister():
    bpy.utils.unregister_class(MATERIAL_OT_setup_material_glb)
    bpy.utils.unregister_class(MATERIAL_PT_glb_setup_panel)

if __name__ == "__main__":
    register()