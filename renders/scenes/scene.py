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
    # Colours come from the script's chapters and from real pigments, not a teal-and-orange grade.
    0: ("#3d3a33", "#0c0b08", "#7a7563", "#3f5244"),    # dungeon (the first piece): soot, green-black damp, verdigris
    1: ("#5b615c", "#121614", "#a3aaa2", "#6b7560"),    # hall of echoes (ch.1 AI): pewter and grey lichen, quick and silver
    2: ("#b8a888", "#3b2c1c", "#e6dcc4", "#8a6a48"),    # scriptorium (ch.2 literature): limewash, vellum, oak-gall stains
    3: ("#4e3440", "#170d12", "#8f6f7a", "#2c1d24"),    # camera obscura (ch.3 photo/film): mulberry darkroom plaster
    4: ("#b9a582", "#4a4232", "#e6dccb", "#8b8a5c"),    # battlements (ch.4 missing piece): honey limestone, grey lichen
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


def mm_coords(nt, scale=1.0):
    """World position in millimetres (times scale): textures keep their size whatever the object."""
    geo = node(nt, "ShaderNodeNewGeometry")
    v = node(nt, "ShaderNodeVectorMath", operation="SCALE")
    link(nt, geo.outputs["Position"], v.inputs[0])
    v.inputs["Scale"].default_value = 1000.0 * scale
    return v.outputs[0]


def cracks(nt, cell_mm=11.0, width=0.035):
    """Hairline cracks: Voronoi cell edges, warped by noise so they wander like real ones."""
    warp = node(nt, "ShaderNodeVectorMath", operation="ADD")
    link(nt, mm_coords(nt, 1.0 / cell_mm), warp.inputs[0])
    n = node(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
    n.inputs["Scale"].default_value = 0.35
    n.inputs["Detail"].default_value = 3.0
    link(nt, mm_coords(nt), n.inputs["Vector"])
    sc = node(nt, "ShaderNodeVectorMath", operation="SCALE")
    link(nt, n.outputs["Color"], sc.inputs[0])
    sc.inputs["Scale"].default_value = 0.9
    link(nt, sc.outputs[0], warp.inputs[1])
    v = node(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    v.inputs["Scale"].default_value = 1.0
    link(nt, warp.outputs[0], v.inputs["Vector"])
    line = math_op(nt, "LESS_THAN", v.outputs["Distance"], width * 0.55)
    keep = math_op(nt, "GREATER_THAN", noise(nt, 0.08, 2.0, 0.5, mm_coords(nt)), 0.6)     # only some cells crack
    return math_op(nt, "MULTIPLY", line, keep)


def grime(nt, floor_mm, reach=14.0):
    """Dirt creeping up the foot of a wall: 1 at the floor, 0 by `reach` mm above it, ragged."""
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, mm_coords(nt), sep.inputs[0])
    h = math_op(nt, "SUBTRACT", sep.outputs["Z"], floor_mm)
    h = math_op(nt, "ADD", h, math_op(nt, "MULTIPLY", noise(nt, 0.25, 4.0, 0.6, mm_coords(nt)), 8.0))
    return math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", 1.0, math_op(nt, "DIVIDE", h, reach)), 0.0)


def soot(nt, sources):
    """Smoke from each torch: a plume that widens as it climbs the wall and fades by 45 mm up. Soot sits where a
    real flame would leave it, nowhere else."""
    co = mm_coords(nt)
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, co, sep.inputs[0])
    total = None
    for tx, ty, tz in sources:
        dx = math_op(nt, "SUBTRACT", sep.outputs["X"], tx)
        dy = math_op(nt, "SUBTRACT", sep.outputs["Y"], ty)
        dxy = math_op(nt, "SQRT", math_op(nt, "ADD", math_op(nt, "MULTIPLY", dx, dx), math_op(nt, "MULTIPLY", dy, dy)))
        dz = math_op(nt, "SUBTRACT", sep.outputs["Z"], tz)
        width = math_op(nt, "ADD", 4.0, math_op(nt, "MULTIPLY", math_op(nt, "MAXIMUM", dz, 0.0), 0.45))
        across = math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", 1.0, math_op(nt, "DIVIDE", dxy, width)), 0.0)
        rise = math_op(nt, "MINIMUM", math_op(nt, "MAXIMUM", math_op(nt, "DIVIDE", math_op(nt, "ADD", dz, 2.0), 5.0), 0.0), 1.0)
        fade = math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", 1.0, math_op(nt, "DIVIDE", dz, 45.0)), 0.0)
        m = math_op(nt, "MULTIPLY", math_op(nt, "MULTIPLY", across, rise), fade)
        total = m if total is None else math_op(nt, "MAXIMUM", total, m)
    ragged = math_op(nt, "ADD", 0.55, math_op(nt, "MULTIPLY", noise(nt, 0.35, 5.0, 0.65, co), 0.8))
    return math_op(nt, "MINIMUM", math_op(nt, "MULTIPLY", total, ragged), 0.92)


TORCHES = [tuple(x["at"]) for x in LEDS if x["kind"] == "torch"]


def stone_colour(nt, pal, floor_mm=None, edge_amt=0.8, sooted=False):
    base, wash, edge, stain = pal
    b = lin(base)
    var = ramp(nt, noise(nt, 70.0, 4.0), [(0.3, tuple(x * 0.82 for x in b[:3]) + (1,)), (0.7, tuple(min(1, x * 1.18) for x in b[:3]) + (1,))])
    # per-block shift: each cut stone a slightly different batch of paint
    blk = node(nt, "ShaderNodeTexVoronoi", feature="F1")
    blk.inputs["Scale"].default_value = 1.0
    link(nt, mm_coords(nt, 1 / 9.0), blk.inputs["Vector"])
    bw = node(nt, "ShaderNodeRGBToBW")
    link(nt, blk.outputs["Color"], bw.inputs[0])
    var = mix_rgb(nt, math_op(nt, "MULTIPLY", bw.outputs[0], 0.35), var, lin(edge), "OVERLAY")
    st = math_op(nt, "MULTIPLY", math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", noise(nt, 9.0, 3.0), 0.52), 0.0), 3.0)
    var = mix_rgb(nt, st, var, lin(stain))
    var = mix_rgb(nt, math_op(nt, "MULTIPLY", cracks(nt), 0.6), var, lin(wash))
    if floor_mm is not None:
        var = mix_rgb(nt, math_op(nt, "MULTIPLY", grime(nt, floor_mm), 0.7), var, lin(wash))
    if sooted and TORCHES:
        var = mix_rgb(nt, soot(nt, TORCHES), var, lin("#0a0907"))       # lamp black: the soot of tallow
    return wash_and_edge(nt, var, wash, edge, edge_amt=edge_amt)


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
    col, n = stone_colour(nt, STONE[room], sooted=(room == 0))
    link(nt, col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bump(nt, bsdf, 0.25, 260.0, n)
    return m


def mat_wall(room):
    """Inner face in the room's colour, outer face charcoal: one tower from outside."""
    m, nt, bsdf = new_mat(f"wall_{room}")
    inner, n = stone_colour(nt, STONE[room], floor_mm=FLOOR_Z[room] + 11, edge_amt=0.45 if room == 1 else 0.8)
    outer, _ = stone_colour(nt, STONE["out"], floor_mm=0.0)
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


def mat_candelabrum():
    """Brass gone dull, its cups crusted with beeswax that ran down in beads: wax above the arms, brass below."""
    m, nt, bsdf = new_mat("candelabrum")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, mm_coords(nt), sep.inputs[0])
    z = math_op(nt, "SUBTRACT", sep.outputs["Z"], FLOOR_Z[2] + 6.0 + 29.0)        # cup bottoms: 30 mm above the 6 mm disc top
    wax = math_op(nt, "MINIMUM", math_op(nt, "MAXIMUM", math_op(nt, "ADD", math_op(nt, "DIVIDE", z, 1.5),
                  math_op(nt, "MULTIPLY", noise(nt, 0.9, 3.0, 0.6, mm_coords(nt)), 1.2)), 0.0), 1.0)
    col = mix_rgb(nt, wax, lin("#7d6233"), lin("#d8c48e"))
    link(nt, col, bsdf.inputs["Base Color"])
    link(nt, mix_rgb(nt, wax, (0.9, 0.9, 0.9, 1), (0.0, 0.0, 0.0, 1)), bsdf.inputs["Metallic"])
    bsdf.inputs["Roughness"].default_value = 0.45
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


# ---- floors: every room is paved differently -------------------------------------------------------------
def up_mask(nt):
    """1 on faces that look up (the walking surface), 0 on sides and undersides."""
    geo = node(nt, "ShaderNodeNewGeometry")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, geo.outputs["Normal"], sep.inputs[0])
    return math_op(nt, "GREATER_THAN", sep.outputs["Z"], 0.85)


def floor_dungeon(nt):
    """Uneven flagstones, each its own dark stone, mud and old straw packed in the joints, wet patches."""
    v = node(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    v.inputs["Scale"].default_value = 1.0
    v.inputs["Randomness"].default_value = 0.85
    link(nt, mm_coords(nt, 1 / 13.0), v.inputs["Vector"])
    c = node(nt, "ShaderNodeTexVoronoi", feature="F1")
    c.inputs["Scale"].default_value = 1.0
    c.inputs["Randomness"].default_value = 0.85
    link(nt, mm_coords(nt, 1 / 13.0), c.inputs["Vector"])
    bw = node(nt, "ShaderNodeRGBToBW")
    link(nt, c.outputs["Color"], bw.inputs[0])
    stone = ramp(nt, bw.outputs[0], [(0.0, lin("#2a241e")), (0.5, lin("#4a4036")), (1.0, lin("#5d5244"))])
    stone = mix_rgb(nt, math_op(nt, "MULTIPLY", noise(nt, 0.6, 6.0, 0.65, mm_coords(nt)), 0.5), stone, lin("#1a1612"), "MULTIPLY")
    joint = math_op(nt, "LESS_THAN", v.outputs["Distance"], 0.06)
    straw = math_op(nt, "GREATER_THAN", noise(nt, 0.9, 3.0, 0.5, mm_coords(nt)), 0.62)
    jcol = mix_rgb(nt, straw, lin("#1d2216"), lin("#6b5a2e"))
    col = mix_rgb(nt, joint, stone, jcol)
    wet = math_op(nt, "GREATER_THAN", noise(nt, 0.05, 3.0, 0.5, mm_coords(nt)), 0.58)
    rough = math_op(nt, "SUBTRACT", 0.9, math_op(nt, "MULTIPLY", wet, 0.7))
    height = math_op(nt, "SUBTRACT", 1.0, joint)
    return col, rough, height


def floor_hall(nt):
    """Polished black slate in rings round the spindle, pale inlaid rune lines, spokes every 30 degrees."""
    co = mm_coords(nt)
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, co, sep.inputs[0])
    r = math_op(nt, "SQRT", math_op(nt, "ADD", math_op(nt, "POWER", sep.outputs["X"], 2.0), math_op(nt, "POWER", sep.outputs["Y"], 2.0)))
    ring = math_op(nt, "LESS_THAN", math_op(nt, "PINGPONG", r, 9.0), 0.35)
    ang = math_op(nt, "ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    spoke = math_op(nt, "LESS_THAN", math_op(nt, "MULTIPLY", math_op(nt, "ABSOLUTE", math_op(nt, "SINE", math_op(nt, "MULTIPLY", ang, 6.0))), r), 0.4)
    inlay = math_op(nt, "MINIMUM", math_op(nt, "ADD", ring, spoke), 1.0)
    slate = ramp(nt, noise(nt, 0.15, 8.0, 0.7, co), [(0.3, lin("#2e3433")), (0.7, lin("#4a524f"))])   # pewter slate, not black
    col = mix_rgb(nt, inlay, slate, lin("#c9ccc4"))
    rough = math_op(nt, "ADD", 0.18, math_op(nt, "MULTIPLY", inlay, 0.5))
    return col, rough, math_op(nt, "SUBTRACT", 1.0, inlay)


def floor_scriptorium(nt):
    """Oak boards with their own grain and tone, and a red-and-ochre woven rug under the lectern."""
    co = mm_coords(nt)
    br = node(nt, "ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 40.0
    br.inputs["Row Height"].default_value = 7.0
    br.inputs["Mortar Size"].default_value = 0.25
    br.inputs["Color1"].default_value = lin("#5a3a20")
    br.inputs["Color2"].default_value = lin("#3e2614")
    br.inputs["Mortar"].default_value = lin("#120a04")
    br.inputs["Bias"].default_value = 0.0
    link(nt, co, br.inputs["Vector"])
    w = node(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
    w.inputs["Scale"].default_value = 0.05
    w.inputs["Distortion"].default_value = 6.0
    w.inputs["Detail"].default_value = 4.0
    link(nt, co, w.inputs["Vector"])
    wood = mix_rgb(nt, math_op(nt, "MULTIPLY", w.outputs["Fac"], 0.5), br.outputs["Color"], lin("#8a6038"), "OVERLAY")
    # the rug: a 46 x 30 mm rectangle in front of the lectern
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, co, sep.inputs[0])
    dx = math_op(nt, "ABSOLUTE", math_op(nt, "SUBTRACT", sep.outputs["X"], -62.0))
    dy = math_op(nt, "ABSOLUTE", math_op(nt, "SUBTRACT", sep.outputs["Y"], 4.0))
    inside = math_op(nt, "MULTIPLY", math_op(nt, "LESS_THAN", dx, 15.0), math_op(nt, "LESS_THAN", dy, 23.0))
    border = math_op(nt, "MULTIPLY", inside, math_op(nt, "GREATER_THAN", math_op(nt, "MAXIMUM", math_op(nt, "SUBTRACT", dx, 12.0), math_op(nt, "SUBTRACT", dy, 20.0)), 0.0))
    diamonds = math_op(nt, "LESS_THAN", math_op(nt, "ADD", math_op(nt, "PINGPONG", dx, 4.0), math_op(nt, "PINGPONG", dy, 4.0)), 2.2)
    field = mix_rgb(nt, diamonds, lin("#7a2a1e"), lin("#b6973f"))   # madder and weld, the dyes a real rug of the period used
    rug = mix_rgb(nt, border, field, lin("#22201c"))   # oak-gall black border
    rug = mix_rgb(nt, math_op(nt, "MULTIPLY", noise(nt, 2.5, 2.0, 0.5, co), 0.4), rug, lin("#2a1810"), "MULTIPLY")   # worn
    col = mix_rgb(nt, inside, wood, rug)
    rough = math_op(nt, "ADD", 0.55, math_op(nt, "MULTIPLY", inside, 0.4))
    return col, rough, math_op(nt, "SUBTRACT", 1.0, br.outputs["Fac"])


def floor_obscura(nt):
    """Black and cream marble chequer, veined, a parlour floor for the picture room."""
    co = mm_coords(nt)
    ck = node(nt, "ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.0 / 9.0
    ck.inputs["Color1"].default_value = lin("#d9cfbb")
    ck.inputs["Color2"].default_value = lin("#1c1418")
    link(nt, co, ck.inputs["Vector"])
    vein = node(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="DIAGONAL")
    vein.inputs["Scale"].default_value = 0.08
    vein.inputs["Distortion"].default_value = 18.0
    vein.inputs["Detail"].default_value = 6.0
    link(nt, co, vein.inputs["Vector"])
    v = math_op(nt, "LESS_THAN", vein.outputs["Fac"], 0.06)
    col = mix_rgb(nt, math_op(nt, "MULTIPLY", v, 0.6), ck.outputs["Color"], lin("#6f6578"))
    rough = math_op(nt, "ADD", 0.22, math_op(nt, "MULTIPLY", noise(nt, 0.3, 3.0, 0.5, co), 0.15))
    return col, rough, ck.outputs["Fac"]


def floor_battlements(nt):
    """Big sandstone pavers, sun-bleached, moss and grit in every joint."""
    co = mm_coords(nt)
    br = node(nt, "ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 18.0
    br.inputs["Row Height"].default_value = 12.0
    br.inputs["Mortar Size"].default_value = 0.6
    br.inputs["Color1"].default_value = lin("#c9b48c")
    br.inputs["Color2"].default_value = lin("#a8936d")
    br.inputs["Mortar"].default_value = lin("#4d5a2a")
    link(nt, co, br.inputs["Vector"])
    col = mix_rgb(nt, math_op(nt, "MULTIPLY", noise(nt, 0.4, 6.0, 0.65, co), 0.45), br.outputs["Color"], lin("#6e5c40"), "MULTIPLY")
    moss = math_op(nt, "MULTIPLY", math_op(nt, "GREATER_THAN", noise(nt, 0.12, 4.0, 0.6, co), 0.6), 0.8)
    col = mix_rgb(nt, moss, col, lin("#5d6638"))
    # a few rosettes of orange wall-lichen, the one warm accent on a grey morning
    dots = node(nt, "ShaderNodeTexVoronoi", feature="F1")
    dots.inputs["Scale"].default_value = 1.0
    link(nt, mm_coords(nt, 1 / 6.0), dots.inputs["Vector"])
    lich = math_op(nt, "MULTIPLY", math_op(nt, "LESS_THAN", dots.outputs["Distance"], 0.18),
                   math_op(nt, "GREATER_THAN", noise(nt, 0.05, 2.0, 0.5, co), 0.62))
    col = mix_rgb(nt, lich, col, lin("#c98a2c"))
    return col, 0.85, math_op(nt, "SUBTRACT", 1.0, br.outputs["Fac"])


FLOORS = {0: floor_dungeon, 1: floor_hall, 2: floor_scriptorium, 3: floor_obscura, 4: floor_battlements}


def mat_floor(room):
    """A disc (or the cellar): its own room's paving on top, the room's stone on the edges."""
    m, nt, bsdf = new_mat(f"floor_{room}")
    side, n = stone_colour(nt, STONE[room], sooted=(room == 0))
    top, rough, height = FLOORS[room](nt)
    top, _ = wash_and_edge(nt, top, STONE[room][1], STONE[room][2], edge_amt=0.25, wash_amt=0.7)
    up = up_mask(nt)
    link(nt, mix_rgb(nt, up, side, top), bsdf.inputs["Base Color"])
    rmix = node(nt, "ShaderNodeMix", data_type="FLOAT")
    link(nt, up, rmix.inputs["Factor"])
    rmix.inputs["A"].default_value = 0.88
    link(nt, rough, rmix.inputs["B"])
    link(nt, rmix.outputs["Result"], bsdf.inputs["Roughness"])
    b = node(nt, "ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.6
    b.inputs["Distance"].default_value = 0.0003
    link(nt, math_op(nt, "ADD", math_op(nt, "MULTIPLY", height, up), math_op(nt, "MULTIPLY", noise(nt, 2.0, 8.0, 0.7, mm_coords(nt)), 0.15)), b.inputs["Height"])
    link(nt, n, b.inputs["Normal"])
    link(nt, b.outputs["Normal"], bsdf.inputs["Normal"])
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
    pool = mat_plain("pool", "#5f7f72", rough=0.04, emit="#b9d3c4", strength=0.35, transmission=0.0)    # still water over celadon glaze: lit by the LED under it, not a lamp
    lens = mat_plain("lens", "#e8e2d4", rough=0.05, emit="#fff3e0", strength=4.0, transmission=0.6)      # daylight coming in
    flame = mat_plain("flame", "#ffb060", rough=0.5, emit="#ffa850", strength=25.0)
    hidden = mat_plain("hidden", "#2a2c30", rough=0.6)
    steel = mat_plain("steel", "#8d9196", rough=0.3, metal=1.0)
    books = mat_books()
    candle = mat_candelabrum()
    collar = mat_stone(1)
    floors = {r: mat_floor(r) for r in FLOORS}

    def pick(path):
        group, _, label = path.partition("/")
        label = label.split(".")[0]
        room = 0 if group == "dungeon" else int(group.split()[-1]) if group.split()[-1].isdigit() else None
        if label.startswith("wall"):
            return walls[room]
        if label == "cellar":
            return floors[0]
        if label.endswith(" disc") and room in floors:
            return floors[room]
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
        if label == "candelabrum":
            return candle
        if label == "lens ring":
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
        if path.split("/")[-1].split(".")[0] == "collar":      # the column in a room takes that room's stone
            zs = [(o.matrix_world @ Vector(c)).z * 1000 for c in o.bound_box]
            mid = (min(zs) + max(zs)) / 2
            m = mats[max(r for r, z in FLOOR_Z.items() if z <= mid)]
        if not o.data.materials:
            o.data.materials.append(m)
        for slot in o.material_slots:     # per object: shared meshes (the three collars are one mesh) can differ
            slot.link = "OBJECT"
            slot.material = m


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
    o.visible_camera = False      # the LED itself is hidden in its fitting; only its light shows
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
def room_cam(room, lens, fstop, back, dz=0.0, az=-25.0, look_dz=0.0, at=None):
    """Aim at the room's own lights (its furniture sits around them), from the open front at azimuth az
    (degrees from straight-on -Y; positive swings to +X), so the spindle stands to one side, not mid-frame."""
    pts = [l["at"] for l in LEDS if l["room"] == room]
    cx = sum(p[0] for p in pts) / len(pts) * MM * 0.6
    cy = sum(p[1] for p in pts) / len(pts) * MM * 0.6
    if at is not None:
        cx, cy = at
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
    """The painted sky card hung behind the battlements, as on set (docs/painting.md, the set list):
    bone at the bottom to a soft overcast grey-blue at the top, with loose brushy clouds. It is graded
    up the card itself, so the whole range shows in frame."""
    world("#b9bdc1", 0.5)
    aim = cam.constraints[0].target.location
    d = (Vector(aim) - cam.location).normalized()
    bpy.ops.mesh.primitive_plane_add(size=1.15, location=Vector(aim) + d * 0.7)   # just wider than the frame at that depth
    flat = bpy.context.object
    flat.visible_shadow = False
    flat.constraints.new("TRACK_TO").target = cam
    flat.constraints[0].track_axis, flat.constraints[0].up_axis = "TRACK_Z", "UP_Y"
    m, nt, bsdf = new_mat("dusk_flat")
    tc = node(nt, "ShaderNodeTexCoord")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, tc.outputs["Generated"], sep.inputs[0])
    col = ramp(nt, sep.outputs["Y"], [(0.25, lin("#d8d1bf")), (0.55, lin("#a7adb1")), (0.85, lin("#73808c"))])
    stretch = node(nt, "ShaderNodeMapping")                      # clouds lie flat: wide strokes, short in height
    stretch.inputs["Scale"].default_value = (1.0, 2.6, 1.0)
    link(nt, tc.outputs["Generated"], stretch.inputs["Vector"])
    puff = ramp(nt, noise(nt, 3.2, 5.0, 0.62, stretch.outputs["Vector"]), [(0.48, (0, 0, 0, 1)), (0.66, (1, 1, 1, 1))])
    lit = mix_rgb(nt, math_op(nt, "MULTIPLY", puff, 0.75), col, lin("#ebe6da"))       # cloud tops catch the overcast
    under = ramp(nt, noise(nt, 3.2, 5.0, 0.62, stretch.outputs["Vector"]), [(0.40, (0, 0, 0, 1)), (0.50, (1, 1, 1, 1)), (0.60, (0, 0, 0, 1))])
    col = mix_rgb(nt, math_op(nt, "MULTIPLY", under, 0.30), lit, lin("#8b9096"))    # a greyer rim under each cloud
    nt.nodes.remove(bsdf)
    em = node(nt, "ShaderNodeEmission")
    link(nt, col, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    flat.data.materials.append(m)


def haze(z0, z1, density, hexs="#ffffff", aniso=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, (z0 + z1) / 2))
    c = bpy.context.object
    c.scale = (0.24, 0.24, z1 - z0)
    m = bpy.data.materials.new("haze")
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = node(nt, "ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = lin(hexs)
    v.inputs["Anisotropy"].default_value = aniso
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    c.data.materials.append(m)


def build(scene_name):
    sc = bpy.context.scene
    if scene_name == "hero":
        tabletop()
        aim = empty((0.0, 0, 0.205))
        cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
        cam.data.lens, cam.data.sensor_width = 70.0, 36.0    # the long end of the 24-70 GM II
        cam.location = (0.264, -1.729, 0.283)     # 1.75 m, three-quarter on the open front, so the five floors read as rooms
        cam.constraints.new("TRACK_TO").target = aim
        cam.data.dof.use_dof, cam.data.dof.focus_object, cam.data.dof.aperture_fstop = True, aim, 4.0
        sc.collection.objects.link(cam)
        sc.camera = cam
        area("key", (0.5, -1.0, 0.55), aim, 40.0, "#ffe6c8", 0.5)
        area("rim", (-0.4, 0.6, 0.9), aim, 35.0, "#e8e4dc", 0.6)
        world("#0a0908", 1.0)
        for r, (w, c) in {0: (0.6, "#ffb070"), 1: (1.2, "#dfe8e2"), 2: (0.35, "#ffd49a"), 3: (0.7, "#ffcf9a"), 4: (0.6, "#ffd9a8")}.items():
            leds(r, w, c)
        sc.view_settings.exposure = -1.0
    elif scene_name == "dungeon":
        room_cam(0, 50.0, 8.0, 0.28, dz=-0.012, az=-3, look_dz=-0.006)   # filmable: 24-70 GM II at 50 mm, 0.28 m back, lens axis 83 mm off the table (tower on a 60 mm riser): docs/shot_list.md O4
        leds(0, 0.7, "#ffb070")
        area("door", (0.1, -0.5, 0.06), empty((-0.03, 0.03, 0.02)), 3.5, "#b8b4aa", 0.3)   # grey daylight down the cellar stair
        world("#020203", 1.0)
        haze(0.004, 0.05, 0.35, "#d8d2c6")   # smoke, not orange fog
        sc.view_settings.exposure = -0.2
    elif scene_name == "hall":
        room_cam(1, 35.0, 4.0, 0.28, dz=0.075, az=2, look_dz=-0.02, at=(-0.02, 0.025))   # whole room: pillars, inlaid slate, the stair   # from the front, over the stair, down onto the inlaid floor
        leds(1, 1.5, "#cde2d5")      # the LED under the celadon pool glaze
        area("north", (-0.30, -0.28, 0.16), empty((-0.04, 0.03, 0.07)), 7.0, "#e2e5e3", 0.25)   # grey north daylight from the open front
        world("#0b0c0c", 1.0)
        sc.view_settings.exposure = 0.2
    elif scene_name == "scriptorium":
        room_cam(2, 45.0, 4.0, 0.36, dz=0.05, az=-10, look_dz=-0.01, at=(0.035, 0.035))   # column left of centre: the shelves and the candles carry the frame
        leds(2, 0.25, "#ffd49a")
        area("hearth", (-0.25, -0.2, 0.17), empty((0, 0.05, 0.17)), 0.8, "#e8d2b0", 0.3)
        area("window", (0.25, -0.15, 0.26), empty((-0.05, 0.05, 0.18)), 0.9, "#e9e7e2", 0.15)   # overcast daylight through the slit
        world("#060504", 1.0)
        sc.view_settings.exposure = 0.0
    elif scene_name == "obscura":
        room_cam(3, 28.0, 5.6, 0.24, dz=0.03, az=-18, look_dz=-0.005, at=(0.02, 0.01))   # from the left of the open front: the lens port back left, the beam across, the lit linen right
        lens = [x for x in LEDS if x["kind"] == "lens"][0]["at"]
        d = bpy.data.lights.new("beam", "SPOT")
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 14.0, lin("#fff4e4")[:3], math.radians(14), 0.7, 0.002
        o = bpy.data.objects.new("beam", d)
        screen = Vector((0.096, -0.047, 0.278))
        at = Vector(tuple(c * MM for c in lens))
        o.location = at + (screen - at).normalized() * 0.014    # just clear of the lens housing, inside the room
        sc.collection.objects.link(o)
        o.constraints.new("TRACK_TO").target = empty((0.096, -0.047, 0.278))   # across the room onto the linen screen
        leds(3, 0.45, "#ffcf9a")
        area("dusk", (-0.2, -0.4, 0.3), empty((0, 0, 0.26)), 0.12, "#8a3a32", 0.4)   # darkroom safelight
        haze(0.236, 0.31, 0.12, "#e6e2da")   # dust in the daylight beam: neutral, sparse
        world("#060405", 1.0)
        sc.view_settings.exposure = 1.1
    elif scene_name == "battlements":
        room_cam(4, 35.0, 5.6, 0.36, dz=0.09, az=40, look_dz=-0.01)
        sky(sc.camera)
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy, sun.color, sun.angle = 4.0, lin("#f6f1ea")[:3], math.radians(9.0)   # thin overcast: soft shadows, true colour
        o = bpy.data.objects.new("sun", sun)
        o.rotation_euler = (math.radians(40), 0.0, math.radians(-35))
        sc.collection.objects.link(o)
        leds(4, 0.12, "#ffd9a8")
        sc.view_settings.exposure = -0.45
    else:
        raise SystemExit(f"unknown scene {scene_name}")


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FINE = HERE / "tower_film_fine.glb"           # exported at --tolerance 0.02 --angle 5 (gitignored, rebuilt by fine_glb.sh)
model = load(FINE if FINE.exists() else ROOT / "renders" / "hero" / "tower_film.glb")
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
