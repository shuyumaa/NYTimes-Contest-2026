"""02_robe - the Faceless Seer's hooded body (Blender engine). Units mm, Z up, front = -Y.

Built by hand-tuned rules rather than a sculpt: a lathe profile for the body, eleven folds that start
deep at the hem and run out toward the shoulders (they drift as they climb, the way cloth hangs from a
yoke), a front parting, shoulders broadened for the arms, then a hood with its own drape and a deep
cowl cut where the mirror face sits. Stage "shape" gives the bare lathe and hood (the block-out)."""
import math

import bpy
import bmesh
import blenderkit as bk

P = bk.params()
STAGE = P.get("stage", "detail")
H = P.get("body_h", 66.0)
HOOD = P.get("hood", [0.0, 1.5, 76.0, 12.5, 13.5, 15.0])      # centre x y z, radii x y z
COWL = P.get("cowl", [0.0, -9.5, 74.0, 8.5, 7.0, 10.5])
SEAT = P.get("seat", [0.0, -3.0, 74.0, 7.3, 9.8])            # flat face seat: plane y, half-widths x, z

PROFILE = [(0, 23.0), (4, 22.4), (15, 20.6), (30, 18.8), (45, 17.0), (56, 15.8), (62, 14.6), (66, 12.0)]
# (angle°, width rad, depth at hem, drift° by the shoulders): uneven on purpose
FOLDS = [(-62, 0.22, 2.3, 9), (-25, 0.30, 2.0, -6), (8, 0.20, 2.6, 4), (40, 0.26, 1.8, 10), (71, 0.18, 2.4, -3),
         (104, 0.28, 2.1, -9), (133, 0.21, 2.7, 6), (161, 0.25, 1.9, -5), (196, 0.19, 2.5, 8), (228, 0.27, 2.2, -7),
         (255, 0.17, 1.6, 3)]
PARTING = (-90.0, 0.07, 1.6)          # the robe's front opening: a narrow, deep crease


def R(z):
    """One smooth curve, no joins to show as rings: a narrow chest, a long fall, a flared hem."""
    return 12.6 + 10.4 * max(0.0, 1.0 - z / H) ** 0.85 + 1.6 * math.exp(-z / 5.0)


def dang(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi


def fold_offset(theta, z):
    if STAGE == "shape":
        return 0.0
    fall = max(0.0, 1.0 - z / (H - 4)) ** 1.3
    off = 0.0
    for a, w, d, drift in FOLDS:
        c = math.radians(a + drift * (z / H) ** 2)
        g = math.exp(-(dang(theta, c) / w) ** 2)
        off += (0.35 + d * fall) * (g - 0.33)
    a, w, d = PARTING
    off -= d * fall * math.exp(-(dang(theta, math.radians(a)) / w) ** 2)
    hem = math.exp(-z / 1.6) * 0.5 * math.sin(theta * 7 + 1.3)          # a ragged hem, worn on the ground
    return off + hem


def shoulder(z):
    return 1.0 + 0.30 * math.exp(-((z - 58.0) / 7.0) ** 2)      # broad shoulders under the hood


def body():
    me = bpy.data.meshes.new("robe")
    bm = bmesh.new()
    NT, dz = 240, 0.5
    rings = []
    zs = [i * dz for i in range(int(H / dz) + 1)]
    for z in zs:
        ring = []
        for k in range(NT):
            th = 2 * math.pi * k / NT
            r = R(z) + fold_offset(th, z)
            ring.append(bm.verts.new((r * math.cos(th) * shoulder(z), r * math.sin(th), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(NT):
            bm.faces.new((a[k], a[(k + 1) % NT], b[(k + 1) % NT], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.to_mesh(me)
    ob = bpy.data.objects.new("robe", me)
    bpy.context.collection.objects.link(ob)
    return ob


def ellipsoid(cx, cy, cz, rx, ry, rz, name, drape=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    for v in ob.data.vertices:
        x, y, z = v.co
        sx, sy, sz = x * rx, y * ry, z * rz
        if drape and STAGE != "shape":
            th = math.atan2(y, x)
            back = max(0.0, y) * max(0.0, -z + 0.4)       # cloth gathers down the back of the hood
            ridge = 0.0
            for a, w in ((60, 0.25), (95, 0.3), (128, 0.22)):
                ridge += math.exp(-(dang(th, math.radians(a)) / w) ** 2)
            k = 1.0 + 0.09 * back * (ridge - 0.4)
            peak = 1.0 + 0.10 * max(0.0, z) ** 4 * (1.0 + max(0.0, y))     # the hood rises to a point that leans back
            sx, sy, sz = sx * k, sy * k, sz * peak
        v.co = (sx + cx, sy + cy, sz + cz)
    return ob


def elliptic_cylinder(cx, y0, y1, cz, hx, hz, name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.0, depth=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    for v in ob.data.vertices:
        x, y, z = v.co                       # mesh axis is z in [-0.5, 0.5]; lay it along world y
        v.co = (cx + x * hx, (y0 + y1) / 2 + z * (y1 - y0), cz + y * hz)
    return ob


robe = body()
hood = ellipsoid(*HOOD, name="hood", drape=True)
robe = bk.join([robe, hood], voxel=0.35)
if STAGE != "shape":
    cowl = ellipsoid(*COWL, name="cowl")
    robe = bk.boolean(robe, cowl)
    cx, sy, cz, hx, hz = SEAT
    seat = elliptic_cylinder(cx, sy, sy - 12.0, cz, hx, hz, "seat")      # a flat back wall for the face to sit on
    robe = bk.boolean(robe, seat)
robe = bk.remesh(robe, 0.3)

bk.save(robe)
