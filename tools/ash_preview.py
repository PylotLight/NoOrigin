"""Optional CPU inspection of the actual export source, before engine retargeting."""
import bpy
from mathutils import Vector
from pathlib import Path
from math import radians
import os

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
style = os.environ.get("ASH_HAIR", "swept")
for name in ("Courier", "Hood", "Mantle"):
    bpy.data.objects["Ash."+name].hide_render = True
for name in ("Swept", "Back", "Short", "Tie"):
    bpy.data.objects["Ash.Hair."+name].hide_render = name not in {
        "swept": ("Swept", "Back"), "crop": ("Short",), "tied": ("Short", "Tie")
    }[style]
for name in ("RoadVest", "RoadFold"):
    base = bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    base.default_value = tuple(v*k for v,k in zip(base.default_value, (.10,.32,.39,1)))
for side in ["Left", "Right"]:
    bone = rig.pose.bones[side+"UpperArm"]
    bone.rotation_mode = "XYZ"
    bone.rotation_euler.x = radians(-78)
bpy.ops.object.camera_add(location=(1.8,-4.5,2.1))
cam = bpy.context.object
cam.rotation_euler = (Vector((0,0,.85))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 1.92
if os.environ.get("ASH_PORTRAIT"):
    cam.location = (.6, -4.5, 1.65)
    cam.rotation_euler = (Vector((0,0,1.38))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = .74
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
