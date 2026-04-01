bl_info = {
    "name": "Clean NLA Track Names",
    "author": "Your Name",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Animation Tab",
    "description": "Cleans NLA track names from special characters and extra words",
    "category": "Animation",
}

import bpy
import re

class ANIM_OT_clean_nla_names(bpy.types.Operator):
    """Clean NLA track names"""
    bl_idname = "anim.clean_nla_names"
    bl_label = "Clean NLA Names"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        obj = context.active_object
        
        if not obj or obj.type != 'ARMATURE':
            self.report({'ERROR'}, "Select an armature!")
            return {'CANCELLED'}
        
        if not obj.animation_data or not obj.animation_data.nla_tracks:
            self.report({'WARNING'}, "Armature has no NLA tracks")
            return {'CANCELLED'}
        
        cleaned_count = 0
        
        for track in obj.animation_data.nla_tracks:
            old_name = track.name
            new_name = old_name
            
            # Clean up
            new_name = re.sub(r'BaseLayer', '', new_name, flags=re.IGNORECASE)
            new_name = re.sub(r'Armature', '', new_name, flags=re.IGNORECASE)
            new_name = new_name.replace(' ', '_')
            new_name = re.sub(r'[^\w_]', '', new_name, flags=re.UNICODE)
            new_name = re.sub(r'_+', '_', new_name)
            new_name = new_name.strip('_')
            
            if not new_name:
                new_name = f"Track_{cleaned_count + 1}"
            
            if old_name != new_name:
                track.name = new_name
                cleaned_count += 1
        
        self.report({'INFO'}, f"Cleaned names: {cleaned_count}")
        return {'FINISHED'}

class ANIM_PT_clean_nla_panel(bpy.types.Panel):
    """Panel for cleaning NLA track names"""
    bl_label = "Clean NLA Names"
    bl_idname = "ANIM_PT_clean_nla"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Animation'
    
    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        
        if obj and obj.type == 'ARMATURE':
            layout.label(text=f"Armature: {obj.name}", icon='ARMATURE_DATA')
            
            if obj.animation_data and obj.animation_data.nla_tracks:
                tracks_count = len(obj.animation_data.nla_tracks)
                layout.label(text=f"NLA tracks: {tracks_count}")
                
                layout.separator()
                layout.operator("anim.clean_nla_names", 
                              text="Clean Track Names", 
                              icon='BRUSH_DATA')
            else:
                layout.label(text="No NLA tracks", icon='INFO')
        else:
            layout.label(text="Select an armature", icon='ERROR')

def register():
    bpy.utils.register_class(ANIM_OT_clean_nla_names)
    bpy.utils.register_class(ANIM_PT_clean_nla_panel)

def unregister():
    bpy.utils.unregister_class(ANIM_OT_clean_nla_names)
    bpy.utils.unregister_class(ANIM_PT_clean_nla_panel)

if __name__ == "__main__":
    register()
            