"""blenderkit - small helpers for printkit's Blender engine (organic shapes and mesh surgery).

A Blender component is a short Python script that builds ONE object and ends with `bk.save()`:

    import blenderkit as bk
    P = bk.params()                              # values passed from build.py:  blend("fig.py", height=60)
    body = bk.skin(points, edges, radii)         # a smooth figure from a stick skeleton
    bk.save(body)

printkit runs the script (Component("figure", blend("figure.py", height=60), floor=0)), loads the STL it
saved, and treats it like any other component: it is checked, combined and printed the same way.

Rules that keep the result printable:
  * end every shape with a voxel remesh (the helpers do) so it is one closed solid;
  * keep limbs at least 3 mm thick at this scale (radius >= 1.5) - thinner snaps;
  * give the part a flat bottom: pass floor=<z> on the Component, or call bk.flat_bottom();
  * work in millimetres: 1 Blender unit = 1 mm.

Needs only Blender's own `bpy` module (pip install bpy, or run inside Blender).
"""
import json
import os

import bpy


def params():
    """Values passed from build.py via blend("script.py", name=value, ...)."""
    return json.loads(os.environ.get("PRINTKIT_PARAMS", "{}"))


def reset():
    """Start from an empty scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _activate(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    return ob


def apply(ob):
    """Apply all modifiers of an object (turn it into a plain mesh)."""
    _activate(ob)
    bpy.ops.object.convert(target="MESH")
    return ob


def remesh(ob, voxel=0.4, smooth=True):
    """Rebuild the surface as one closed, evenly triangulated solid. Smaller voxel = finer detail, more triangles."""
    md = ob.modifiers.new("remesh", "REMESH")
    md.mode = "VOXEL"
    md.voxel_size = voxel
    md.use_smooth_shade = smooth
    return apply(ob)


def skin(points, edges, radii, name="figure", voxel=0.4, subdiv=2):
    """A smooth body from a stick skeleton. points = [(x, y, z)], edges = [(i, j)], radii = one radius per
    point (or (rx, ry) for an oval). The first point is the root. Good for figures, animals, branches, handles."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in points], [tuple(e) for e in edges], [])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    _activate(ob)
    ob.modifiers.new("skin", "SKIN")
    for v, r in zip(me.skin_vertices[0].data, radii):
        v.radius = (r, r) if isinstance(r, (int, float)) else tuple(r)
    me.skin_vertices[0].data[0].use_root = True
    ob.modifiers.new("sub", "SUBSURF").levels = subdiv
    apply(ob)
    return remesh(ob, voxel)


def blob(balls, name="blob", voxel=0.4, resolution=0.6):
    """Soft merged spheres (metaballs). balls = [(x, y, z, radius), ...]. Good for heads, clouds, rocks, bodies."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = resolution
    mb.render_resolution = resolution
    ob = bpy.data.objects.new(name, mb)
    bpy.context.collection.objects.link(ob)
    for x, y, z, r in balls:
        el = mb.elements.new()
        el.co = (x, y, z)
        el.radius = r * 2.0          # a metaball's visible surface sits at about half its radius
    bpy.context.view_layer.update()
    apply(ob)
    ob = bpy.context.view_layer.objects.active
    return remesh(ob, voxel)


def join(objects, voxel=0.4):
    """Merge several objects into one closed solid."""
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    return remesh(bpy.context.view_layer.objects.active, voxel)


def boolean(a, b, op="DIFFERENCE"):
    """a (op) b, where op is DIFFERENCE, UNION or INTERSECT. b is removed afterwards."""
    md = a.modifiers.new("bool", "BOOLEAN")
    md.operation = op
    md.object = b
    md.solver = "EXACT"
    apply(a)
    bpy.data.objects.remove(b, do_unlink=True)
    return a


def smooth(ob, iterations=10, factor=0.5):
    md = ob.modifiers.new("smooth", "SMOOTH")
    md.iterations = iterations
    md.factor = factor
    return apply(ob)


def solidify(ob, thickness=1.6):
    """Give an open surface (a sheet, a leaf, a cape) real thickness so it can print."""
    md = ob.modifiers.new("solid", "SOLIDIFY")
    md.thickness = thickness
    md.offset = 0
    return apply(ob)


def decimate(ob, ratio=0.5):
    """Reduce the triangle count (ratio 0.5 = half)."""
    md = ob.modifiers.new("dec", "DECIMATE")
    md.ratio = ratio
    return apply(ob)


def flat_bottom(ob, z=0.0):
    """Slice off everything below height z and close the cut, so the object can sit on the bed."""
    _activate(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.bisect(plane_co=(0, 0, z), plane_no=(0, 0, 1), use_fill=True, clear_inner=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def load(path):
    """Import an STL (to change an existing model). Returns the object."""
    bpy.ops.wm.stl_import(filepath=str(path))
    return bpy.context.view_layer.objects.active or bpy.context.selected_objects[0]


def save(ob=None, path=None):
    """Export one object (default: the active one) as STL to `path`, or to where printkit asked for it."""
    path = path or os.environ.get("PRINTKIT_OUT", "out.stl")
    if ob is not None:
        _activate(ob)
    bpy.ops.wm.stl_export(filepath=str(path), export_selected_objects=True)
    return path


reset()
