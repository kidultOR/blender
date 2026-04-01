bl_info = {
    "name": "Setup Material",
    "author": "kidult",
    "version": (1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Tool",
    "description": "Setup Material for selected objects",
    "category": "Material",
}

import bpy

class MATERIAL_OT_set_metallic(bpy.types.Operator):
    bl_idname = "material.setup_metarial"
    bl_label = "Setup Material"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        selected_objects = context.selected_objects
        
        if not selected_objects:
            self.report({'WARNING'}, "No selection")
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
        
        self.report({'INFO'}, f"Update: {materials_updated}")
        return {'FINISHED'}

class MATERIAL_PT_quick_panel(bpy.types.Panel):
    bl_label = "Quick Material Tools"
    bl_idname = "MATERIAL_PT_quick_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Tool'
    
    def draw(self, context):
        layout = self.layout
        layout.operator("material.setup_metarial")

def register():
    bpy.utils.register_class(MATERIAL_OT_set_metallic)
    bpy.utils.register_class(MATERIAL_PT_quick_panel)

def unregister():
    bpy.utils.unregister_class(MATERIAL_OT_set_metallic)
    bpy.utils.unregister_class(MATERIAL_PT_quick_panel)

if __name__ == "__main__":
    register()