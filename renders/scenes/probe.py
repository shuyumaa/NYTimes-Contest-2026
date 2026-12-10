# Probe the film-pose GLB: object bounds and free sight lines, for framing the room cameras.
import math, json
from pathlib import Path
import bpy
from mathutils import Vector
from cad.blender import load
ROOT = Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
load(ROOT / "renders/hero/tower_film.glb")
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != "MESH": continue
    path = (o.parent.name.split(".")[0] + "/" if o.parent else "") + o.name
    if any(k in path for k in ("stair", "screen", "lens", "disc", "cellar", "map table", "lectern", "pool", "throne", "rune pillar")):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [round(min(v[i] for v in bb) * 1000) for i in range(3)]
        hi = [round(max(v[i] for v in bb) * 1000) for i in range(3)]
        print(f"{path:40s} {lo} {hi}")
# free directions: from each room's centre, cast rays horizontally outward; report azimuths that escape the tower
sc = bpy.context.scene
for room, z in ((0, 25), (1, 85), (2, 175), (3, 265)):
    free = []
    for az in range(-90, 91, 5):
        a = math.radians(az)
        d = Vector((math.sin(a), -math.cos(a), 0))
        for r0 in (0.04,):
            o = Vector((-0.04, 0.04, z / 1000))
            hit, loc, *_ = sc.ray_cast(dg, o, d, distance=0.5)
            free.append((az, None if not hit else round((loc - o).length * 1000)))
    print(room, " ".join(f"{a}:{'-' if h is None else h}" for a, h in free))
