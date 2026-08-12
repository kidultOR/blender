bl_info = {
    "name": "Actions to NLA Converter",
    "author": "Your Name",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Animation Tab",
    "description": "Convert Actions in NLA tracks",
    "category": "Animation",
}

import bpy

# Public operator identifier for calls from other add-ons:
# bpy.ops.actions_to_nla.convert_actions()
ACTION_TO_NLA_OPERATOR_ID = "actions_to_nla.convert_actions"

class ANIM_OT_actions_to_nla(bpy.types.Operator):
    bl_idname = ACTION_TO_NLA_OPERATOR_ID
    bl_label = "Convert Actions to NLA"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        obj = context.active_object
        
        if not obj or obj.type != 'ARMATURE':
            self.report({'ERROR'}, "Select armature")
            return {'CANCELLED'}
        
        if not obj.animation_data:
            obj.animation_data_create()
        
        actions = [action for action in bpy.data.actions if action.fcurves]
        
        if not actions:
            self.report({'WARNING'}, "There in not an animations")
            return {'CANCELLED'}
        
        for action in actions:
            frame_start = action.frame_range[0]
            frame_end = action.frame_range[1]
            duration = frame_end - frame_start
            offset = 1 - frame_start
            
            if offset != 0:
                for fcurve in action.fcurves:
                    for keyframe in fcurve.keyframe_points:
                        keyframe.co[0] += offset
                action.frame_range = (1, 1 + duration)
            
            if action.use_fake_user:
                action.use_fake_user = False
        
        converted_count = 0
        
        for action in actions:
            duration = action.frame_range[1] - action.frame_range[0]
            
            nla_track = obj.animation_data.nla_tracks.new()
            nla_track.name = action.name
            
            strip = nla_track.strips.new(action.name, start=1, action=action)
            strip.frame_start = 1
            strip.frame_end = 1 + duration
            strip.action_frame_start = 1
            strip.action_frame_end = 1 + duration
            
            strip.use_auto_blend = False
            strip.blend_type = 'REPLACE'
            
            converted_count += 1
        
        self.report({'INFO'}, f"Converted {converted_count} tracks")
        return {'FINISHED'}

class ANIM_PT_actions_to_nla_panel(bpy.types.Panel):
    bl_label = "Actions to NLA"
    bl_idname = "ANIM_PT_actions_to_nla"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Animation'
    
    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        
        if obj and obj.type == 'ARMATURE':
            layout.label(text=f"ARMATURE: {obj.name}", icon='ARMATURE_DATA')
            
            actions_count = len([a for a in bpy.data.actions if a.fcurves])
            layout.label(text=f"Actions in file: {actions_count}")
            
            layout.separator()
            
            layout.operator(ACTION_TO_NLA_OPERATOR_ID, 
                          text="Convert to NLA", 
                          icon='NLA')
        else:
            layout.label(text="Select Armature", icon='ERROR')

def register():
    bpy.utils.register_class(ANIM_OT_actions_to_nla)
    bpy.utils.register_class(ANIM_PT_actions_to_nla_panel)

def unregister():
    bpy.utils.unregister_class(ANIM_OT_actions_to_nla)
    bpy.utils.unregister_class(ANIM_PT_actions_to_nla_panel)

if __name__ == "__main__":
    register()
