# Hero still and turntable of the Tower of 2026 at its film pose.
#   cad run renders/hero/render.py hero [draft]     -> renders/hero/hero.png
#   cad run renders/hero/render.py turntable        -> renders/hero/turntable/####.png (then ffmpeg -> turntable.mp4)
# Source: renders/hero/tower_film.glb, exported from tower/assembly.py::tower_film.
# Light: one warm key low from the front-left (a torch), a cool rim from behind (moonlight), a dim
# bounce; dark world, a slate floor. Camera at the A7 IV's eye: the 24-70 at 50 mm for the hero.
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

from cad.blender import load

HERE = Path(__file__).resolve().parent
MODE = sys.argv[1] if len(sys.argv) > 1 else "hero"
DRAFT = "draft" in sys.argv[2:]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
model = load(HERE / "tower_film.glb")
c, size = model.center, model.size
tower_c = Vector((0.0, 0.0, c.z))           # the tower's axis, not the box (the throne widens it)

# floor
bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0, 0, 0.0))
floor = bpy.context.object
mat = bpy.data.materials.new("slate")
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.035, 0.034, 0.033, 1)
bsdf.inputs["Roughness"].default_value = 0.85
floor.data.materials.append(mat)


def light(name, kind, energy, loc, color, size=0.3):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc
    tr = o.constraints.new("TRACK_TO")
    tr.target = aim
    scene.collection.objects.link(o)
    return o


aim = bpy.data.objects.new("aim", None)
aim.location = tower_c
scene.collection.objects.link(aim)
light("key", "AREA", 30.0, (0.35, -0.9, 0.38), (1.0, 0.86, 0.72), 0.4)          # warm, into the open front
light("moon", "AREA", 45.0, (0.6, 0.9, 0.9), (0.62, 0.72, 1.0), 0.6)
light("fill", "AREA", 8.0, (-0.7, -0.5, 0.2), (0.8, 0.86, 1.0), 1.0)

# the torch flames glow, as their LEDs will
for mat in bpy.data.materials:
    b = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
    if b and tuple(round(x, 2) for x in b.inputs["Base Color"].default_value[:3]) == (1.0, 0.43, 0.07):
        b.inputs["Emission Color"].default_value = (1.0, 0.45, 0.1, 1)
        b.inputs["Emission Strength"].default_value = 6.0

scene.world = bpy.data.worlds.new("night")
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.013, 0.018, 1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
cam.data.lens = 50.0
cam.data.sensor_width = 36.0                # full frame, as the A7 IV
tr = cam.constraints.new("TRACK_TO")
tr.target = aim
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.render.compositor_device = "CPU"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -1.5

if MODE == "hero":
    scene.render.resolution_x, scene.render.resolution_y = (1280, 720) if DRAFT else (1920, 1080)
    scene.cycles.samples = 16 if DRAFT else 96
    # three-quarter from the front-left, a little below the roof line, far enough for the whole tower
    dist = 1.5                              # the whole 437 mm tower, with air, at 50 mm
    cam.location = tower_c + dist * Vector((-0.25, -1.0, 0.18)).normalized()
    scene.render.filepath = str(HERE / ("hero_draft.png" if DRAFT else "hero.png"))
    bpy.ops.render.render(write_still=True)
else:
    out = HERE / "turntable"
    out.mkdir(exist_ok=True)
    fps, seconds = 24, 10
    scene.render.fps = fps
    scene.frame_start, scene.frame_end = 1, fps * seconds
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.cycles.samples = 12
    pivot = bpy.data.objects.new("pivot", None)
    pivot.location = tower_c
    scene.collection.objects.link(pivot)
    cam.parent = pivot
    cam.location = 1.5 * Vector((0.0, -1.0, 0.16)).normalized()
    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert("rotation_euler", frame=1)
    pivot.rotation_euler = (0, 0, 2 * math.pi)
    pivot.keyframe_insert("rotation_euler", frame=scene.frame_end + 1)
    for fc in pivot.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(pivot.animation_data.action, "layers") else pivot.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    first = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
    for f in range(first, scene.frame_end + 1):
        p = out / f"{f:04d}.png"
        if p.exists():
            continue
        scene.frame_set(f)
        scene.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
