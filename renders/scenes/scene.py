# Painted-look scene renders of the Tower of 2026: one per room, plus the hero on a tabletop set.
#   cad run renders/scenes/scene.py <scene> [draft]
#   scenes: hero dungeon hall scriptorium obscura battlements    -> renders/scenes/<scene>.png
#
# The materials are the paint scheme in docs/painting.md, done the way a painter does it:
#   base coat with a little blotchy variation, a wash pooled in the recesses (ambient occlusion),
#   a drybrush on the edges (bevel-normal edge mask), weathering stains (large noise), matte varnish.
# Each room has its own palette and its own light, so no two scenes look alike. Lights sit where the
# real LEDs are (renders/scenes/leds.json, from the models at the film pose).
# Source model: renders/hero/tower_film.glb (tower/assembly.py::tower_film).
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

from cad.blender import load

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCENE = sys.argv[1] if len(sys.argv) > 1 else "hero"
DRAFT = "draft" in sys.argv[2:]
LEDS = json.loads((HERE / "leds.json").read_text())
MM = 0.001
FLOOR_Z = {0: 0.0, 1: 50.5, 2: 141.0, 3: 231.5, 4: 322.0}     # spec.floor_z, mm


def lin(hexs):
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


# ---- palettes: (base, wash, drybrush edge, stain) -------------------------------------------------------
STONE = {
    0: ("#4a4238", "#100d0a", "#8f826d", "#36452a"),    # dungeon: soot brown, damp green
    1: ("#6c7880", "#18222c", "#bccad0", "#466a76"),    # hall of echoes: cold blue-grey
    2: ("#a98a58", "#36230f", "#e2cc9c", "#7a5a33"),    # scriptorium: ochre plaster
    3: ("#5c5366", "#1a1420", "#a297aa", "#3a2c48"),    # camera obscura: dusk violet
    4: ("#b5a27f", "#463b2a", "#eee2c6", "#66753f"),    # battlements: sandstone, moss
    "out": ("#3e3d3b", "#101010", "#7c7972", "#56604a"),  # outer wall: charcoal, lichen
}
WOOD = {
    2: ("#341f11", "#6e4629"),        # dark oak
    3: ("#2c1c13", "#5c3c29"),        # walnut
    4: ("#8a6c4a", "#c9ab80"),        # raw timber
    "default": ("#3b2618", "#6a4a30"),
}


def node(nt, kind, loc=(0, 0), **props):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in props.items():
        setattr(n, k, v)
    return n


def mix_rgb(nt, fac, a, b, blend="MIX"):
    m = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    ins = [i for i in m.inputs if i.type == "RGBA"]
    outs = [o for o in m.outputs if o.type == "RGBA"]
    link(nt, fac, m.inputs["Factor"])
    for sock, v in ((ins[0], a), (ins[1], b)):
        if isinstance(v, tuple):
            sock.default_value = v
        else:
            link(nt, v, sock)
    return outs[0]


def link(nt, a, b):
    if isinstance(a, (int, float)):
        b.default_value = a
    else:
        nt.links.new(a, b)


def ramp(nt, fac, stops):
    r = node(nt, "ShaderNodeValToRGB")
    els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0]
    els[1].position, els[1].color = stops[-1]
    for p, c in stops[1:-1]:
        e = els.new(p)
        e.color = c
    link(nt, fac, r.inputs["Fac"])
    return r.outputs["Color"]


def noise(nt, scale, detail=6.0, rough=0.6, coord=None):
    n = node(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if coord is not None:
        link(nt, coord, n.inputs["Vector"])
    return n.outputs["Fac"]


def math_op(nt, op, a, b=0.0):
    m = node(nt, "ShaderNodeMath", operation=op)
    link(nt, a, m.inputs[0])
    link(nt, b, m.inputs[1])
    return m.outputs[0]


def wash_and_edge(nt, col, wash, edge, ao_dist=0.004, edge_r=0.0007, edge_amt=0.8, wash_amt=0.85):
    """The painter's two moves: wash pooled in recesses, drybrush on edges."""
    ao = node(nt, "ShaderNodeAmbientOcclusion", samples=12)
    ao.inputs["Distance"].default_value = ao_dist
    cavity = math_op(nt, "MULTIPLY", math_op(nt, "SUBTRACT", 1.0, ao.outputs["AO"]), wash_amt)
    col = mix_rgb(nt, cavity, col, lin(wash), "MULTIPLY")
    geo = node(nt, "ShaderNodeNewGeometry")
    bev = node(nt, "ShaderNodeBevel", samples=8)
    bev.inputs["Radius"].default_value = edge_r
    dot = node(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    link(nt, geo.outputs["Normal"], dot.inputs[0])
    link(nt, bev.outputs["Normal"], dot.inputs[1])
    e = math_op(nt, "MULTIPLY", math_op(nt, "SUBTRACT", 1.0, dot.outputs["Value"]), 18.0)
    e = math_op(nt, "MINIMUM", e, 1.0)
    brush = math_op(nt, "MULTIPLY", e, math_op(nt, "MULTIPLY", noise(nt, 900.0, 2.0), 1.6))   # broken, dry-brushed
    brush = math_op(nt, "MINIMUM", math_op(nt, "MULTIPLY", brush, edge_amt), 1.0)
    return mix_rgb(nt, brush, col, lin(edge)), bev.outputs["Normal"]


def stone_colour(nt, pal):
    base, wash, edge, stain = pal
    b = lin(base)
    var = ramp(nt, noise(nt, 70.0, 4.0), [(0.3, tuple(x * 0.82 for x in b[:3]) + (1,)), (0.7, tuple(min(1, x * 1.18) for x in b[:3]) + (1,))])
    st = math_op(nt, "MULTIPLY", math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", noise(nt, 9.0, 3.0), 0.52), 0.0), 3.0)
    var = mix_rgb(nt, st, var, lin(stain))
    return wash_and_edge(nt, var, wash, edge)


def new_mat(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    return m, nt, bsdf


def bump(nt, bsdf, strength, scale, normal=None):
    b = node(nt, "ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = 0.0004
    link(nt, noise(nt, scale, 8.0, 0.7), b.inputs["Height"])
    if normal is not None:
        link(nt, normal, b.inputs["Normal"])
    link(nt, b.outputs["Normal"], bsdf.inputs["Normal"])


def mat_stone(room):
    m, nt, bsdf = new_mat(f"stone_{room}")
    col, n = stone_colour(nt, STONE[room])
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bump(nt, bsdf, 0.25, 260.0, n)
    return m


def mat_wall(room):
    """Inner face in the room's colour, outer face charcoal: one tower from outside."""
    m, nt, bsdf = new_mat(f"wall_{room}")
    inner, n = stone_colour(nt, STONE[room])
    outer, _ = stone_colour(nt, STONE["out"])
    geo = node(nt, "ShaderNodeNewGeometry")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, geo.outputs["Position"], sep.inputs[0])
    comb = node(nt, "ShaderNodeCombineXYZ")
    link(nt, sep.outputs["X"], comb.inputs["X"])
    link(nt, sep.outputs["Y"], comb.inputs["Y"])
    nrm = node(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    link(nt, comb.outputs[0], nrm.inputs[0])
    dot = node(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    link(nt, geo.outputs["Normal"], dot.inputs[0])
    link(nt, nrm.outputs[0], dot.inputs[1])
    is_in = math_op(nt, "LESS_THAN", dot.outputs["Value"], -0.2)
    link(nt, mix_rgb(nt, is_in, outer, inner), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    bump(nt, bsdf, 0.25, 260.0, n)
    return m


def mat_wood(room):
    dark, light = WOOD.get(room, WOOD["default"])
    m, nt, bsdf = new_mat(f"wood_{room}")
    tc = node(nt, "ShaderNodeTexCoord")
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 9.0)        # grain runs mostly along z/x, stretched
    link(nt, tc.outputs["Object"], mp.inputs["Vector"])
    w = node(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
    w.inputs["Scale"].default_value = 140.0
    w.inputs["Distortion"].default_value = 9.0
    w.inputs["Detail"].default_value = 4.0
    link(nt, mp.outputs["Vector"], w.inputs["Vector"])
    g = ramp(nt, w.outputs["Fac"], [(0.2, lin(dark)), (0.85, lin(light))])
    col, n = wash_and_edge(nt, g, "#1a0e06", light, edge_amt=0.55)
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    bump(nt, bsdf, 0.15, 400.0, n)
    return m


def mat_iron():
    m, nt, bsdf = new_mat("iron")
    rust = math_op(nt, "MULTIPLY", math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", noise(nt, 160.0, 6.0), 0.5), 0.0), 4.0)
    rust = math_op(nt, "MINIMUM", rust, 1.0)
    col = mix_rgb(nt, rust, lin("#26262a"), lin("#6b2d10"))
    col, n = wash_and_edge(nt, col, "#050505", "#8d8a86", edge_amt=0.9)
    link(nt, col, bsdf.inputs["Base Color"])
    link(nt, math_op(nt, "SUBTRACT", 0.75, math_op(nt, "MULTIPLY", rust, 0.75)), bsdf.inputs["Metallic"])
    link(nt, math_op(nt, "ADD", 0.45, math_op(nt, "MULTIPLY", rust, 0.45)), bsdf.inputs["Roughness"])
    bump(nt, bsdf, 0.35, 500.0, n)
    return m


def mat_plain(name, hexs, rough=0.8, metal=0.0, emit=None, strength=0.0, transmission=0.0):
    m, nt, bsdf = new_mat(name)
    col, n = wash_and_edge(nt, lin(hexs), "#20160c", "#f4ead2", edge_amt=0.35, wash_amt=0.6)
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if transmission:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emit:
        bsdf.inputs["Emission Color"].default_value = lin(emit)
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


def mat_books():
    """Spines in four colours, chosen by noise along the shelf, with a gilt line here and there."""
    m, nt, bsdf = new_mat("books")
    tc = node(nt, "ShaderNodeTexCoord")
    v = node(nt, "ShaderNodeTexVoronoi", feature="F1")
    v.inputs["Scale"].default_value = 220.0
    link(nt, tc.outputs["Object"], v.inputs["Vector"])
    col = ramp(nt, v.outputs["Color"] if False else v.outputs["Distance"], [(0.0, lin("#5a1a14")), (0.3, lin("#1f3a26")), (0.55, lin("#22304a")), (0.8, lin("#5c3a1e"))])
    col, n = wash_and_edge(nt, col, "#0d0805", "#c9a24a", edge_amt=0.7)
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.75
    return m


def assign(model):
    mats = {r: mat_stone(r) for r in (0, 1, 2, 3, 4)}
    walls = {r: mat_wall(r) for r in (1, 2, 3, 4)}
    woods = {r: mat_wood(r) for r in (2, 3, 4, "default")}
    iron = mat_iron()
    out_stone = mat_stone("out")
    brass = mat_plain("brass", "#a37a35", rough=0.35, metal=1.0)
    parchment = mat_plain("parchment", "#d9c8a0", rough=0.85)
    linen = mat_plain("linen", "#d8cdb2", rough=0.95)
    pool = mat_plain("pool", "#3fd0d8", rough=0.05, emit="#38d6e0", strength=6.0, transmission=0.4)
    lens = mat_plain("lens", "#f0b050", rough=0.05, emit="#ffae3a", strength=8.0, transmission=0.6)
    flame = mat_plain("flame", "#ff7a1a", rough=0.5, emit="#ff6a10", strength=25.0)
    hidden = mat_plain("hidden", "#2a2c30", rough=0.6)
    steel = mat_plain("steel", "#8d9196", rough=0.3, metal=1.0)
    books = mat_books()
    collar = mat_stone(1)

    def pick(path):
        group, _, label = path.partition("/")
        label = label.split(".")[0]
        room = 0 if group == "dungeon" else int(group.split()[-1]) if group.split()[-1].isdigit() else None
        if label.startswith("wall"):
            return walls[room]
        if label in ("hub", "608 bearing"):
            return hidden
        if label == "spindle" or group == "spindle":
            return steel
        if label == "collar":
            return mat_stone(room - 1) if room and room > 1 else collar
        if label in ("roof crown",):
            return out_stone
        if label in ("roof dowel",):
            return woods["default"]
        if label in ("chains", "portcullis", "torch strap"):
            return iron
        if label == "torch flame":
            return flame
        if label == "pool inlay":
            return pool
        if label == "lens":
            return lens
        if label == "lens port":
            return mats[3]
        if label in ("candelabrum",):
            return brass
        if label in ("shelves A", "shelves B"):
            return books
        if label in ("map", "fallen books"):
            return parchment
        if label == "screen linen":
            return linen
        if label in ("lectern", "book chest", "balustrade", "map table", "plate crate", "portrait frame",
                     "screen frame", "crane", "scaffold"):
            return woods.get(room, woods["default"])
        if label == "throne":
            return mats[0]
        return mats[room if room is not None else 0]

    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        path = o.name if "/" in o.name else (o.parent.name.split(".")[0] + "/" + o.name if o.parent else o.name)
        m = pick(path)
        o.data.materials.clear()
        o.data.materials.append(m)


# ---- the set ----------------------------------------------------------------------------------------------
def tabletop():
    """An old oak table and a plaster wall behind: where the tower stands when it is filmed."""
    bpy.ops.mesh.primitive_plane_add(size=1.6, location=(0, 0.15, -0.0001))
    t = bpy.context.object
    m, nt, bsdf = new_mat("table")
    tc = node(nt, "ShaderNodeTexCoord")
    br = node(nt, "ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 6.0
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Brick Width"].default_value = 3.5
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = lin("#4a3220")
    br.inputs["Color2"].default_value = lin("#3a2516")
    br.inputs["Mortar"].default_value = lin("#120a05")
    link(nt, tc.outputs["Object"], br.inputs["Vector"])
    w = node(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
    w.inputs["Scale"].default_value = 18.0
    w.inputs["Distortion"].default_value = 14.0
    link(nt, tc.outputs["Object"], w.inputs["Vector"])
    col = mix_rgb(nt, w.outputs["Fac"], br.outputs["Color"], lin("#6a4a30"), "OVERLAY")
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Coat Weight"].default_value = 0.25
    t.data.materials.append(m)
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0.75, 0.6), rotation=(math.radians(90), 0, 0))
    wall = bpy.context.object
    m, nt, bsdf = new_mat("plaster")
    col = ramp(nt, noise(nt, 3.0, 8.0, 0.65), [(0.35, lin("#2a2420")), (0.7, lin("#4a3f35"))])
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    wall.data.materials.append(m)
    # two candles on the table, lit: the tower's own neighbours
    for x, y, h in ((0.30, 0.10, 0.12), (0.36, 0.22, 0.08)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=h, location=(x, y, h / 2))
        c = bpy.context.object
        c.data.materials.append(mat_plain(f"wax{x}", "#e8dcc0", rough=0.5, transmission=0.15))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, location=(x, y, h + 0.008))
        f = bpy.context.object
        f.scale = (0.6, 0.6, 1.6)
        f.data.materials.append(bpy.data.materials["flame"])
        point(f"candle{x}", (x, y, h + 0.012), 1.2, "#ff9a40", 0.004)


def point(name, at, watts, hexs, radius=0.002):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size = watts, lin(hexs)[:3], radius
    o = bpy.data.objects.new(name, d)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def area(name, at, aim, watts, hexs, size):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.size = watts, lin(hexs)[:3], size
    o = bpy.data.objects.new(name, d)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    t = o.constraints.new("TRACK_TO")
    t.target = aim
    return o


def leds(room, watts, colour):
    for i, l in enumerate(x for x in LEDS if x["room"] == room):
        x, y, z = l["at"]
        if l["kind"] == "torch":          # the LED sits in the bracket against the wall; light the room from just in front of it
            x, y, z = x * 0.86, y * 0.86, z + 4
        point(f"led{room}_{i}", (x * MM, y * MM, z * MM), watts, colour, 0.0015)


def empty(at):
    e = bpy.data.objects.new("aim", None)
    e.location = at
    bpy.context.scene.collection.objects.link(e)
    return e


# ---- each scene: camera, light, mood -----------------------------------------------------------------------
def room_cam(room, lens, fstop, back, dz=0.0, az=-25.0, look_dz=0.0):
    """Aim at the room's own lights (its furniture sits around them), from the open front at azimuth az
    (degrees from straight-on -Y; positive swings to +X), so the spindle stands to one side, not mid-frame."""
    pts = [l["at"] for l in LEDS if l["room"] == room]
    cx = sum(p[0] for p in pts) / len(pts) * MM * 0.6
    cy = sum(p[1] for p in pts) / len(pts) * MM * 0.6
    z = (FLOOR_Z[room] + (6 if room else 5) + 30) * MM
    target = empty((cx, cy, z + look_dz))
    a = math.radians(az)
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    cam.data.lens, cam.data.sensor_width = lens, 36.0
    cam.location = (cx + back * math.sin(a), cy - back * math.cos(a), z + dz)
    cam.constraints.new("TRACK_TO").target = target
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = fstop
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return target


def world(hexs, strength):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.node_tree.nodes["Background"].inputs["Color"].default_value = lin(hexs)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength


def sky(cam):
    """A painted dusk backdrop flat hung behind the battlements (as it would be on set):
    peach at the horizon, rose, then slate blue overhead, graded by world height."""
    world("#7488b4", 0.6)
    aim = cam.constraints[0].target.location
    d = (Vector(aim) - cam.location).normalized()
    bpy.ops.mesh.primitive_plane_add(size=1.6, location=Vector(aim) + d * 0.7)
    flat = bpy.context.object
    flat.visible_shadow = False
    flat.constraints.new("TRACK_TO").target = cam
    flat.constraints[0].track_axis, flat.constraints[0].up_axis = "TRACK_Z", "UP_Y"
    m, nt, bsdf = new_mat("dusk_flat")
    geo = node(nt, "ShaderNodeNewGeometry")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, geo.outputs["Position"], sep.inputs[0])
    col = ramp(nt, sep.outputs["Z"], [(0.30, lin("#f0b07a")), (0.42, lin("#c4929c")), (0.62, lin("#46608f"))])
    col = mix_rgb(nt, math_op(nt, "MULTIPLY", noise(nt, 6.0, 5.0, 0.6), 0.25), col, lin("#d8b9a0"))   # brushy clouds
    nt.nodes.remove(bsdf)
    em = node(nt, "ShaderNodeEmission")
    link(nt, col, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    flat.data.materials.append(m)


def haze(z0, z1, density, hexs="#ffffff"):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, (z0 + z1) / 2))
    c = bpy.context.object
    c.scale = (0.24, 0.24, z1 - z0)
    m = bpy.data.materials.new("haze")
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = node(nt, "ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = lin(hexs)
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    c.data.materials.append(m)


def build(scene_name):
    sc = bpy.context.scene
    if scene_name == "hero":
        tabletop()
        aim = empty((0.02, 0, 0.215))
        cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
        cam.data.lens, cam.data.sensor_width = 70.0, 36.0
        cam.location = (-0.55, -1.95, 0.34)
        cam.constraints.new("TRACK_TO").target = aim
        cam.data.dof.use_dof, cam.data.dof.focus_object, cam.data.dof.aperture_fstop = True, aim, 4.0
        sc.collection.objects.link(cam)
        sc.camera = cam
        area("key", (0.5, -1.0, 0.55), aim, 40.0, "#ffd9b0", 0.5)
        area("rim", (-0.4, 0.6, 0.9), aim, 60.0, "#9fb4ff", 0.6)
        world("#07080b", 1.0)
        for r, (w, c) in {0: (0.25, "#ff7a2a"), 1: (0.4, "#45e0ea"), 2: (0.12, "#ffb060"), 3: (0.3, "#ffb050"), 4: (0.3, "#ffcf90")}.items():
            leds(r, w, c)
        sc.view_settings.exposure = -1.0
    elif scene_name == "dungeon":
        room_cam(0, 20.0, 5.6, 0.13, dz=0.0, az=15)   # inside the cellar: the wall shuts out a longer lens
        leds(0, 0.7, "#ff7a2a")
        area("door", (0.1, -0.5, 0.06), empty((-0.03, 0.03, 0.02)), 3.0, "#4d5f8f", 0.3)   # cold spill from outside
        world("#020203", 1.0)
        haze(0.004, 0.05, 1.0, "#ffd0a0")
        sc.view_settings.exposure = -0.2
    elif scene_name == "hall":
        room_cam(1, 40.0, 4.0, 0.34, dz=0.03, az=35, look_dz=-0.012)
        leds(1, 1.6, "#3be3ef")
        area("moon", (0.15, -0.35, 0.16), empty((0, 0.05, 0.08)), 1.5, "#8aa4ff", 0.15)
        world("#03050a", 1.0)
        sc.view_settings.exposure = -0.4
    elif scene_name == "scriptorium":
        room_cam(2, 40.0, 4.0, 0.34, dz=0.02, az=18)
        leds(2, 0.22, "#ffa24a")
        area("hearth", (-0.25, -0.2, 0.17), empty((0, 0.05, 0.17)), 1.2, "#ff9a50", 0.3)
        area("window", (0.25, -0.15, 0.26), empty((-0.05, 0.05, 0.18)), 1.0, "#6f8cff", 0.15)   # blue night through the slit
        world("#050302", 1.0)
        sc.view_settings.exposure = 0.0
    elif scene_name == "obscura":
        room_cam(3, 40.0, 4.0, 0.34, dz=0.015, az=10)
        lens = [x for x in LEDS if x["kind"] == "lens"][0]["at"]
        d = bpy.data.lights.new("beam", "SPOT")
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 60.0, lin("#ffae4a")[:3], math.radians(22), 0.4, 0.001
        o = bpy.data.objects.new("beam", d)
        o.location = tuple(c * MM for c in lens)
        sc.collection.objects.link(o)
        o.constraints.new("TRACK_TO").target = empty((0.08, -0.06, 0.27))
        leds(3, 1.0, "#ffb860")
        area("dusk", (-0.2, -0.4, 0.3), empty((0, 0, 0.26)), 0.8, "#8a6cff", 0.4)
        world("#06040a", 1.0)
        haze(0.236, 0.32, 1.5, "#ffe0c0")
        sc.view_settings.exposure = 0.4
    elif scene_name == "battlements":
        room_cam(4, 35.0, 5.6, 0.36, dz=0.09, az=40, look_dz=-0.01)
        sky(sc.camera)
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy, sun.color, sun.angle = 5.0, lin("#ffb26b")[:3], math.radians(1.5)   # late-afternoon, low and gold
        o = bpy.data.objects.new("sun", sun)
        o.rotation_euler = (math.radians(72), 0.0, math.radians(-55))
        sc.collection.objects.link(o)
        leds(4, 0.15, "#ffd090")
        sc.view_settings.exposure = -0.1
    else:
        raise SystemExit(f"unknown scene {scene_name}")


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
model = load(ROOT / "renders" / "hero" / "tower_film.glb")
assign(model)
build(SCENE)
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.use_denoising = True
sc.cycles.samples = 16 if DRAFT else 48
sc.cycles.max_bounces = 6
sc.render.compositor_device = "CPU"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = (640, 360) if DRAFT else (1920, 1080)
sc.render.filepath = str(HERE / (f"{SCENE}_draft.png" if DRAFT else f"{SCENE}.png"))
bpy.ops.render.render(write_still=True)
