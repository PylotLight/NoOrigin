"""Optional CPU inspection of the actual export source, before engine retargeting."""
import bpy
from mathutils import Vector
from pathlib import Path
from math import radians

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 580
scene.render.resolution_y = 760
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Dusk")
scene.world.color = (.09,.11,.16)
rig = bpy.data.objects["Courier"]
for side in ["Left", "Right"]:
    bone = rig.pose.bones[side+"UpperArm"]
    bone.rotation_mode = "XYZ"
    bone.rotation_euler.x = radians(-68)
bpy.ops.object.camera_add(location=(1.8,-4.5,2.1))
cam = bpy.context.object
cam.rotation_euler = (Vector((0,0,.85))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.05
scene.camera = cam
for loc, power, tint in [((-2,-3,3.4),350,(1,.82,.69)),((2,-1,2),150,(.64,.80,1)),((1,1,2.6),210,(1,.61,.38))]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light = bpy.context.object
    light.rotation_euler = (Vector((0,0,.9))-light.location).to_track_quat('-Z','Y').to_euler()
    light.data.energy = power
    light.data.size = 2
    light.data.color = tint
scene.render.filepath = str(Path(__file__).resolve().parents[1]/"game/build/ash-preview.png")
bpy.ops.render.render(write_still=True)
