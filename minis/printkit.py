#!/usr/bin/env python3
"""printkit — component-based 3D-print modelling, print checks and file tools for a Bambu Lab P2S,
Bambu Studio and Shapr3D.

Use it two ways:
  * as a library inside a model's build.py  (from printkit import Part, Component, build_all, ...)
  * as a command-line tool                   (printkit <command> ...  or  python printkit.py <command> ...)

Commands (run `printkit <command> -h` for options):
  new      create a model project folder with a working build.py
  build    run a project's build.py (components -> parts -> STEP/STL/3MF + checks + previews)
  check    layer-by-layer print check of any STL/3MF/OBJ/STEP file, with an issue map picture
  merge    combine many STL/3MF/OBJ/STEP files into ONE file (keep / plate / union modes)
  split    break a file into its separate bodies
  convert  between STEP, IGES, BREP, STL, 3MF, OBJ, PLY, GLB (and 2D DXF outlines out)
  handoff  gather a built model for another program: Fusion, AutoCAD, Blender, SolidWorks, Onshape, slicers ...
  edit     change a mesh: scale, rotate, mirror, flat bottom, thicken, simplify, repair
  preview  render files to a multi-view PNG (assembled or exploded)
  fit      hole-size calculator; view or save your tuned fit clearances
  limits   view or save your tuned print limits (thinnest wall, overhang, bridge, ...)
  coupon   generate the fit-test or detail-test print used to tune fits and limits
  scad     run an OpenSCAD file -> STL
  info     show the active printer, nozzle, fits, limits and which modelling engines are available

All clearances are per side, in mm. See docs/REFERENCE.md and docs/WORKFLOWS.md.
"""
__version__ = "4.0.0"

import argparse, hashlib, json, math, os, shutil, subprocess, sys, zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh

try:                                  # CadQuery is needed for CAD work and STEP files;
    import cadquery as cq             # mesh-only commands (merge/split/check/edit of STL/3MF) run without it.
except Exception:                     # pragma: no cover
    cq = None

# =============================================================================
# 1. Printer, nozzle, fit and limit settings
# =============================================================================
PRINTER = "Bambu Lab P2S"
BED_XY, BED_Z = 256.0, 256.0        # build volume 256 x 256 x 256 mm
EDGE = 5.0                          # keep parts this far inside every plate edge
PART_MAX_XY = BED_XY - 2 * EDGE     # 246 mm: largest footprint of one part
PART_MAX_Z = BED_Z - 6.0            # 250 mm: headroom under the gantry
BRIM = 5.0                          # extra room per side when a part prints with a brim

NOZZLE = 0.4
LAYER = 0.20
LINE = 0.42
WALL_MIN = 1.2                      # thinnest wall that carries anything (~3 lines)
FEATURE_MIN = 0.8                   # thinnest rib / pin / letter stroke that prints cleanly (~2 lines)

# Print limits used by the checks. Tune them with the detail coupon:  printkit limits --set bridge_max=25
LIMITS = {
    "overhang_deg": 45.0,     # steepest unsupported underside, measured from vertical
    "overhang_reach": 2.0,    # mm a flat ledge may stick out past the layer below with nothing under it
    "bridge_max": 15.0,       # mm a flat span may cross between two supports
    "arch_max": 6.0,          # mm width of a round hole top / arch that prints without a teardrop
    "contact_min": 80.0,      # mm2 of first layer; less than this needs a brim
    "tip_ratio": 3.0,         # height / narrowest width of the footprint; more than this needs a brim
    "skin_layers": 3,         # thinnest horizontal skin (floor, roof, flat fin), in layers
    "slot_min": 0.5,          # narrowest groove / gap that stays open
    "relief_min": 0.4,        # shallowest raised or sunk detail that shows (2 layers)
    "colour_min": 0.6,        # thinnest colour layer that looks solid (3 layers)
}
_TUNED = {}                         # wall_min / feature_min set by hand (survive nozzle changes)

def set_bed(xy=None, z=None):
    """Use another printer's build volume (smaller side of the bed, and height) for size checks and plate layout."""
    global BED_XY, BED_Z, PART_MAX_XY, PART_MAX_Z
    BED_XY = float(xy or BED_XY); BED_Z = float(z or BED_Z)
    PART_MAX_XY, PART_MAX_Z = BED_XY - 2 * EDGE, BED_Z - 6.0

def set_nozzle(d):
    """0.2 for tiny detail, 0.4 default, 0.6/0.8 for big strong parts (P2S quick-swap nozzles)."""
    global NOZZLE, LAYER, LINE, WALL_MIN, FEATURE_MIN
    NOZZLE, LINE = float(d), round(1.05 * float(d), 2)
    LAYER = {0.2: 0.10, 0.4: 0.20, 0.6: 0.30, 0.8: 0.40}.get(float(d), round(float(d) / 2, 2))
    WALL_MIN = _TUNED.get("wall_min", round(3 * LINE, 2) if float(d) != 0.4 else 1.2)
    FEATURE_MIN = _TUNED.get("feature_min", round(2 * LINE, 2) if float(d) != 0.4 else 0.8)

# Base clearances: PETG Basic, 0.4 nozzle, 0.2 layers, vertical hole, Bambu Studio X-Y hole/contour
# compensation left at 0. They already include the usual "round holes print small" effect.
FIT = {
    "interference": 0.00,   # pushed/clamped in; short pegs in thick walls only
    "press": 0.10,          # held by friction; CA glue makes it permanent
    "snug": 0.15,           # alignment pegs, removable by hand
    "slide": 0.20,          # lids, drawers, dovetails, often taken apart
    "rotate": 0.25,         # wheels on axles, limbs on pins
    "loose": 0.35,          # must move freely
}
MATERIAL_ADJ = {"PLA": -0.05, "PETG": 0.0, "ABS": 0.05, "ASA": 0.05, "PC": 0.05, "PA": 0.05, "TPU": 0.10}
HORIZONTAL_ADJ = 0.10       # extra per side when the hole axis lies flat on the plate
DEPTH_MARGIN = 0.5          # sockets deeper than their pegs
ENTRY_CHAMFER = 0.5         # chamfer on peg tips and socket mouths
GAP_MIN = 0.4               # gap between faces that must not touch
PRINT_IN_PLACE_GAP = 0.4
FOOT_CHAMFER = 0.4          # chamfer on bed-contact edges (elephant's foot)
SINK = 0.2                  # how far an added component sinks into its host so the union is solid
PETG_DENSITY = 1.25         # g/cm3

CONFIG_NAME = "printkit.json"   # tuned values: ./printkit.json overrides ~/.printkit.json

def config_paths():
    return [Path.home() / ".printkit.json", Path.cwd() / CONFIG_NAME]

def load_config(verbose=False):
    """Apply tuned FIT / MATERIAL_ADJ / HORIZONTAL_ADJ / LIMITS / nozzle from config files, if present."""
    global HORIZONTAL_ADJ, WALL_MIN, FEATURE_MIN
    used = []
    for p in config_paths():
        if p.is_file():
            try:
                data = json.loads(p.read_text())
            except Exception as e:
                print(f"warning: could not read {p}: {e}", file=sys.stderr); continue
            FIT.update({k: float(v) for k, v in data.get("FIT", {}).items()})
            MATERIAL_ADJ.update({k.upper(): float(v) for k, v in data.get("MATERIAL_ADJ", {}).items()})
            if "HORIZONTAL_ADJ" in data:
                HORIZONTAL_ADJ = float(data["HORIZONTAL_ADJ"])
            if "bed" in data:
                set_bed(*data["bed"])
            for k, v in data.get("LIMITS", {}).items():
                if k in ("wall_min", "feature_min"):
                    _TUNED[k] = float(v)
                elif k in LIMITS:
                    LIMITS[k] = float(v)
            if "nozzle" in data:
                set_nozzle(data["nozzle"])
            WALL_MIN, FEATURE_MIN = _TUNED.get("wall_min", WALL_MIN), _TUNED.get("feature_min", FEATURE_MIN)
            used.append(str(p))
    if verbose and used:
        print("using tuned settings from: " + ", ".join(used))
    return used

def save_config(global_=False):
    p = config_paths()[0 if global_ else 1]
    p.write_text(json.dumps({"FIT": FIT, "MATERIAL_ADJ": MATERIAL_ADJ, "HORIZONTAL_ADJ": HORIZONTAL_ADJ,
                             "LIMITS": {**LIMITS, **_TUNED}, "nozzle": NOZZLE, "bed": [BED_XY, BED_Z]}, indent=1))
    return p

load_config()

# =============================================================================
# 2. Fit math
# =============================================================================
def material_key(material):
    m = (material or "PETG").upper()
    for k in sorted(MATERIAL_ADJ, key=len, reverse=True):   # "PETG" before "PET"/"PA" style clashes
        if k in m:
            return k
    return "PETG"

def clearance(fit, material="PETG", horizontal=False):
    """Per-side clearance for a fit class, adjusted for material and hole orientation."""
    if fit not in FIT:
        raise ValueError(f"unknown fit '{fit}'; choose from {', '.join(FIT)}")
    return round(FIT[fit] + MATERIAL_ADJ[material_key(material)] + (HORIZONTAL_ADJ if horizontal else 0), 3)

def hole_d(pin_d, fit, material="PETG", horizontal=False):
    """Diameter to draw for a hole that takes a pin of pin_d."""
    return round(pin_d + 2 * clearance(fit, material, horizontal), 3)

def slot_w(tab_w, fit, material="PETG"):
    """Width to draw for a slot/channel that takes a flat tab or rail of tab_w."""
    return round(tab_w + 2 * clearance(fit, material), 3)

def socket_depth(peg_len):
    return peg_len + DEPTH_MARGIN

def z_gap(layers=2):
    """Vertical gap between stacked faces that must stay apart: at least 2 layers."""
    return round(max(layers * LAYER, 0.3), 2)

# =============================================================================
# 3. Geometry helpers that work on both CAD solids (CadQuery) and meshes (trimesh)
# =============================================================================
def _need_cq():
    if cq is None:
        raise SystemExit("This needs CadQuery:  pip install cadquery")

def is_mesh(x):
    return isinstance(x, trimesh.Trimesh)

def _shape(x):
    """CadQuery Workplane or Shape -> one cq.Shape."""
    if isinstance(x, cq.Shape):
        return x
    vals = [v for v in x.vals() if isinstance(v, cq.Shape)]
    if not vals:
        raise ValueError("empty CadQuery object: the function returned no solid")
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)

def _wp(x):
    return x if isinstance(x, cq.Workplane) else cq.Workplane("XY").add(x)

def bounds_of(x):
    """Exact bounding box [[xmin, ymin, zmin], [xmax, ymax, zmax]]. (CadQuery's own BoundingBox() pads solids
    by their tolerance after booleans, which would seat parts a hundredth of a millimetre off.)"""
    if is_mesh(x):
        return np.array(x.bounds, dtype=float)
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box(); b.SetGap(0.0)
    BRepBndLib.AddOptimal_s(_shape(x).wrapped, b, False, False)
    v = b.Get()
    return np.array([[v[0], v[1], v[2]], [v[3], v[4], v[5]]])

def moved(x, shift):
    if is_mesh(x):
        m = x.copy(); m.apply_translation(shift); return m
    return _wp(x).translate(tuple(float(v) for v in shift))

def turned(x, axis, deg):
    """Rotate about the origin."""
    if is_mesh(x):
        m = x.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), axis)); return m
    return _wp(x).rotate((0, 0, 0), tuple(axis), deg)

def bed_shift(x):
    lo, hi = bounds_of(x)
    return (-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])

def on_bed(x):
    """Centre on X/Y and drop the lowest point to Z = 0."""
    return moved(x, bed_shift(x))

def drop_to_bed(m):
    mm = m.copy(); mm.apply_translation((0, 0, -mm.bounds[0][2])); return mm

# ---- mesh conversion ---------------------------------------------------------
def to_mesh(shape, tol=0.01, ang=0.1):
    """CAD solid -> watertight mesh. Fine tolerance keeps circles round; vertices are welded because
    plain STL export can leave open edges on blended corners."""
    v, t = _shape(shape).tessellate(tol, ang)
    m = trimesh.Trimesh(np.array([q.toTuple() for q in v]), np.array(t), process=False)
    return clean_mesh(m)

def as_mesh(x):
    return x if is_mesh(x) else to_mesh(x)

def clean_mesh(m):
    m = m.copy()
    m.merge_vertices(digits_vertex=4)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    trimesh.repair.fix_normals(m)
    return m

def repair_mesh(m):
    """Best-effort repair for meshes from other programs."""
    m = clean_mesh(m)
    if not m.is_watertight:
        trimesh.repair.fill_holes(m)
        trimesh.repair.fix_winding(m)
        trimesh.repair.fix_normals(m)
    return m

# ---- manifold (fast, robust mesh booleans, slicing and 2D offsets) ------------
def _m3():
    import manifold3d
    return manifold3d

def to_manifold(m):
    """trimesh -> manifold3d.Manifold, or None when the mesh is not a closed solid."""
    m3 = _m3()
    for mm in (m, None):
        if mm is None:
            mm = repair_mesh(m)
        try:
            M = m3.Manifold(m3.Mesh(vert_properties=np.asarray(mm.vertices, dtype=np.float32),
                                    tri_verts=np.asarray(mm.faces, dtype=np.uint32)))
        except Exception:
            continue
        if M.status() == m3.Error.NoError and not M.is_empty():
            return M
    return None

def from_manifold(M):
    mesh = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties, dtype=float)[:, :3], np.asarray(mesh.tri_verts), process=False)

def trim_below(m, z=0.0):
    """Cut away everything below height z and close the cut with a flat face (flat bottom for organic shapes)."""
    M = to_manifold(m)
    if M is None:
        raise ValueError("mesh is not a closed solid; repair it first (printkit edit --repair)")
    return from_manifold(M.trim_by_plane((0, 0, 1), float(z)))

# =============================================================================
# 4. Modelling engines: CadQuery (default), OpenSCAD, Blender, or an existing file
# =============================================================================
SCAD_PRELUDE = f"""// ---- printkit prelude (added automatically): print limits + small helpers ----
LAYER = {LAYER}; WALL_MIN = {WALL_MIN}; FEATURE_MIN = {FEATURE_MIN}; FOOT = {FOOT_CHAMFER}; SINK = {SINK};
$fa = 3; $fs = 0.3;
module ring(n, r, start = 0) {{ for (i = [0 : n - 1]) rotate(start + i * 360 / n) translate([r, 0, 0]) children(); }}
module row(n, pitch) {{ for (i = [0 : n - 1]) translate([(i - (n - 1) / 2) * pitch, 0, 0]) children(); }}
module rounded_rect(size, r) {{ hull() for (x = [-1, 1], y = [-1, 1]) translate([x * (size[0] / 2 - r), y * (size[1] / 2 - r)]) circle(r = r); }}
module foot_cyl(d, h, c = FOOT) {{ cylinder(d1 = d - 2 * c, d2 = d, h = c); translate([0, 0, c]) cylinder(d = d, h = h - c); }}
module foot_box(size, r = 2, c = FOOT) {{ hull() {{ linear_extrude(0.01) rounded_rect([size[0] - 2 * c, size[1] - 2 * c], max(r - c, 0.1));
  translate([0, 0, c]) linear_extrude(size[2] - c) rounded_rect([size[0], size[1]], r); }} }}
module teardrop(d, l) {{ rotate([90, 0, 0]) linear_extrude(l, center = true) union() {{ circle(d = d);
  polygon([[-d / 2 * cos(45), d / 2 * sin(45)], [0, d / 2 * sqrt(2)], [d / 2 * cos(45), d / 2 * sin(45)]]); }} }}
// ---- end of prelude ----
"""

def _find_up(name, starts):
    for s in starts:
        p = Path(s).resolve()
        for d in [p, *p.parents]:
            if (d / name).is_file():
                return d / name
    return None

def _here():
    return [Path.cwd(), Path(__file__).resolve().parent]

def scad_runner():
    """('native', path) for an installed OpenSCAD, ('wasm', path) for the bundled Node runner, or None."""
    exe = os.environ.get("PRINTKIT_OPENSCAD") or shutil.which("openscad")
    if exe:
        return ("native", exe)
    js = _find_up("scad2stl.mjs", _here())
    if js and shutil.which("node"):
        return ("wasm", str(js))
    return None

def blender_runner():
    """('bpy', python) when the bpy module is installed, ('native', path) for an installed Blender, or None."""
    import importlib.util
    if importlib.util.find_spec("bpy") is not None:
        return ("bpy", sys.executable)
    exe = os.environ.get("PRINTKIT_BLENDER") or shutil.which("blender")
    return ("native", exe) if exe else None

def _run(cmd, what, timeout=600, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    if r.returncode != 0:
        tail = "\n".join((r.stderr or r.stdout or "").strip().splitlines()[-12:])
        raise RuntimeError(f"{what} failed:\n{tail}")
    return r

def run_scad(src, out, defines=None):
    """Run OpenSCAD code (a string) or a .scad file -> STL at `out`. The printkit prelude is added in front."""
    r = scad_runner()
    if r is None:
        raise SystemExit("OpenSCAD engine is not set up. Either install OpenSCAD, or put scad2stl.mjs next to "
                         "printkit.py and run:  npm install openscad-wasm-prebuilt")
    code = Path(src).read_text() if (len(str(src)) < 260 and str(src).endswith(".scad") and Path(src).is_file()) else str(src)
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".scad"); tmp.write_text(SCAD_PRELUDE + "\n" + code)
    dargs = []
    for k, v in (defines or {}).items():
        dargs += ["-D", f"{k}={json.dumps(v)}"]
    if r[0] == "native":
        _run([r[1], "-o", str(out), "--export-format", "binstl", *dargs, str(tmp)], "OpenSCAD")
    else:
        _run(["node", r[1], str(tmp), str(out), *dargs], "OpenSCAD")
    return out

def run_blender(script, out, params=None):
    """Run a Blender Python script; it must save its result to the path in the PRINTKIT_OUT environment
    variable (blenderkit.save() does that)."""
    r = blender_runner()
    if r is None:
        raise SystemExit("Blender engine is not set up:  pip install bpy   (about 5 minutes, 900 MB) or install Blender")
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    kit = _find_up("blenderkit.py", _here())
    env = dict(os.environ, PRINTKIT_OUT=str(out.resolve()), PRINTKIT_PARAMS=json.dumps(params or {}))
    if kit:
        env["PYTHONPATH"] = str(kit.parent) + os.pathsep + env.get("PYTHONPATH", "")
    cmd = [r[1], str(script)] if r[0] == "bpy" else [r[1], "-b", "--python", str(script)]
    _run(cmd, f"Blender script {script}", env=env)
    if not out.is_file():
        raise RuntimeError(f"Blender script {script} ran but saved nothing; end it with blenderkit.save()")
    return out

@dataclass
class _Source:
    kind: str                 # scad | blender | file
    src: str
    params: dict

    def get(self):
        if self.kind == "file":
            p = Path(self.src)
            if p.suffix.lower() in CAD_EXT:
                return read_cad(p)
            return trimesh.util.concatenate([m for _, m in load_any(p)])
        if self.kind == "dxf":
            _need_cq()
            w = cq.importers.importDXF(str(self.src), tol=1e-3)
            h = float(self.params.get("height", 3.0))
            return w.wires().toPending().extrude(h)
        is_file = len(str(self.src)) < 260 and Path(self.src).is_file()
        text = Path(self.src).read_text() if is_file else str(self.src)
        key = hashlib.sha1((self.kind + text + json.dumps(self.params, sort_keys=True) + SCAD_PRELUDE).encode()).hexdigest()[:16]
        out = Path(".printkit_cache") / f"{self.kind}_{key}.stl"
        if not out.is_file():
            if self.kind == "scad":
                run_scad(self.src, out, self.params)
            else:
                script = Path(self.src)
                if not is_file:                      # Blender code given inline: write it next to the result
                    out.parent.mkdir(parents=True, exist_ok=True)
                    script = out.with_suffix(".py"); script.write_text(text)
                run_blender(script, out, self.params)
        return clean_mesh(trimesh.load(str(out), force="mesh"))

def scad(src, **defines):
    """A component made with OpenSCAD: `src` is a .scad file or OpenSCAD code; keyword values become -D variables."""
    return _Source("scad", str(src), defines)

def blend(script, **params):
    """A component made with Blender (organic shapes): `script` is a .py file or Blender Python code that ends
    with blenderkit.save(obj). Keyword values reach it via blenderkit.params()."""
    return _Source("blender", str(script), params)

def load(path):
    """A component taken from a file: STEP / IGES / BREP (exact solid from Fusion, Shapr3D, SolidWorks, AutoCAD ...),
    STL / 3MF / OBJ / PLY / GLB (mesh), or .blend / .fbx / .dae / .usd (read through Blender)."""
    return _Source("file", str(path), {})

def profile(path, height=3.0):
    """A component extruded from a 2D DXF drawing (AutoCAD, Fusion sketch, Inkscape): closed outlines become a
    plate `height` mm thick standing on Z = 0; outlines inside outlines become holes. Draw it in millimetres."""
    return _Source("dxf", str(path), {"height": height})

# =============================================================================
# 5. Components: every part is a base plus named components, built and checked one at a time
# =============================================================================
STAGES = ("shape", "fit", "detail")       # block-out masses -> joints and holes -> surface detail

@dataclass
class Component:
    name: str
    source: object                   # CadQuery function, or scad(...), blend(...), load(...)
    op: str = "add"                  # add | cut | colour (a separate colour body set into the part)
    at: tuple = (0, 0, 0)            # where its origin goes, in the part's print frame
    rot: list = field(default_factory=list)   # [((ax, ay, az), deg), ...] about its own origin, before `at`
    t: float = None                  # the smallest dimension you MEAN it to have (wall, relief height, groove width)
    stage: str = "shape"             # shape | fit | detail: lets you build and show the model in passes
    color: str = None                # for op="colour": preview colour
    material: str = None             # for op="colour": filament name
    floor: float = None              # cut away everything below this Z after placing (flat bottom for organic meshes)

@dataclass
class Part:
    name: str                        # "NN_short_name", numbered in assembly order
    build: object = None             # function returning the part IN PRINT ORIENTATION (or use components=)
    material: str = "PETG Basic"     # filament profile name as Bambu Studio shows it
    color: str = "#cccccc"           # preview colour / which spool
    pos: tuple = (0, 0, 0)           # where the anchor lands in the assembled model
    rot: list = field(default_factory=list)   # [((ax, ay, az), deg), ...] about the anchor, in order
    anchor: object = None            # "origin" = the part's own modelling origin (best); a point in the
                                     # print frame (after on_bed); or None = bounding-box centre
    qty: int = 1
    brim: bool = False               # print with a brim (reserves room on the plate, accepts small-contact warnings)
    components: list = None          # [Component, ...]: the first "add" is the base body
    supports: bool = False           # print with supports (accepts overhang / mid-air warnings; goes on the print sheet)
    accept: dict = field(default_factory=dict)   # {issue kind: reason} for deliberate trade-offs
    wall: float = None               # the wall thickness you mean this part to have (checked both ways)

def _realise(src):
    if isinstance(src, _Source):
        return src.get()
    out = src()
    if is_mesh(out):
        return clean_mesh(out)
    _need_cq()
    return _wp(out)

def _place_component(c, geo):
    for axis, deg in c.rot:
        geo = turned(geo, axis, deg)
    if any(c.at):
        geo = moved(geo, c.at)
    if c.floor is not None:
        geo = trim_below(as_mesh(geo), c.floor)
    return geo

def stage_index(stage):
    if stage not in STAGES:
        raise ValueError(f"unknown stage '{stage}'; use one of {', '.join(STAGES)}")
    return STAGES.index(stage)

def compose(components, stage="detail", name="part"):
    """Build each component, check it against the body so far, and combine them in order.
    Returns {"geo": CAD solid or mesh, "colour": [(component, geo)], "info": [...], "issues": [...], "cad": CAD-only body or None}."""
    lim = stage_index(stage)
    body = cadbody = MB = None
    info, issues, colour, geos, all_cad = [], [], [], {}, True

    def issue(sev, comp, msg, fix):
        issues.append({"kind": "component", "sev": sev, "component": comp, "msg": f"component '{comp}': {msg}", "fix": fix})

    for c in components:
        op = {"color": "colour"}.get(c.op, c.op)
        if op not in ("add", "cut", "colour"):
            raise ValueError(f"component '{c.name}': op must be add, cut or colour")
        if stage_index(c.stage) > lim:
            info.append({"name": c.name, "op": op, "stage": c.stage, "skipped": True}); continue
        try:
            geo = _place_component(c, _realise(c.source))
        except SystemExit:
            raise
        except Exception as e:
            raise RuntimeError(f"{name}: component '{c.name}' failed to build: {e}") from e
        cad = not is_mesh(geo)
        mesh = as_mesh(geo)
        MC = to_manifold(mesh)
        if op != "cut":
            geos[c.name] = geo
        rec = {"name": c.name, "op": op, "stage": c.stage, "engine": "cadquery" if cad else
               (c.source.kind if isinstance(c.source, _Source) else "mesh"),
               "size_mm": [round(float(x), 2) for x in mesh.extents], "bounds": bounds_of(mesh).round(3).tolist()}
        if MC is None:
            issue("fail", c.name, "is not a closed solid", "fix its geometry (open faces or self-intersection) before combining")
            info.append(rec); continue
        measured = MC
        if MB is None:
            if op != "add":
                raise ValueError(f"{name}: the first component must be an 'add' (the base body), not '{op}'")
            body, MB, all_cad = geo, MC, cad
            cadbody = geo if cad else None
        else:
            overlap = (MB ^ MC)
            ov = float(overlap.volume())
            rec["overlap_mm3"] = round(ov, 2)
            if op == "add" or op == "colour":
                if ov < 0.02:
                    gap = float(MB.min_gap(MC, 20.0))
                    rec["gap_mm"] = round(gap, 2)
                    if gap > 0.02:
                        issue("fail", c.name, f"floats {gap:.2f} mm away from the body (it touches nothing)",
                              f"move it so it sinks {SINK} mm into the body, or fix its `at=` / `rot=`")
                    elif op == "add":
                        issue("warn", c.name, "only touches the body face-to-face (no overlap)",
                              f"sink it {SINK} mm into the body so the union is one solid")
            else:
                if ov < 0.01:
                    issue("warn", c.name, "cut does not touch the body (it removes nothing)", "check its `at=` / `rot=`")
                elif not overlap.is_empty():
                    measured = overlap
            if op == "add":
                MB = MB + MC
            else:
                MB = MB - MC
            if op == "colour":
                colour.append((c, geo))
            if all_cad and cad:
                try:
                    body = (body.union(geo) if op == "add" else body.cut(geo)).clean()
                except Exception:
                    body = body.union(geo) if op == "add" else body.cut(geo)
            else:
                if all_cad:                      # first mesh component: switch the body to a mesh from here on
                    all_cad = False
                body = None
            if cad and cadbody is not None:
                cadbody = cadbody.union(geo) if op == "add" else cadbody.cut(geo)
        rec.update(_measure_component(c, op, measured, issue))
        info.append(rec)
    if MB is None:
        raise ValueError(f"{name}: no components to build at stage '{stage}'")
    if body is None:
        body = from_manifold(MB)
    n = len(MB.decompose())
    if n > 1:
        issues.append({"kind": "bodies", "sev": "fail", "msg": f"the components combine into {n} separate pieces",
                       "fix": "a cut split the part or an added component is not attached; see the component list"})
    return {"geo": body, "colour": colour, "info": info, "issues": issues, "geos": geos,
            "cad": None if all_cad else cadbody}

def _measure_component(c, op, M, issue):
    """Measure one component (for a cut: the material it actually removes) whichever way it faces, and compare
    with what was meant. thin = its smallest typical dimension, wide = the next one (a 0.4 x 0.8 groove -> 0.4, 0.8)."""
    w = sorted(thickness_profile(Mr)["p50"] for Mr in (M, M.rotate((90, 0, 0)), M.rotate((0, 90, 0))))
    thin, wide = w[0], w[2]
    rec = {"thin_mm": thin, "wide_mm": wide}
    e = 0.02
    if c.stage != "detail" and op != "colour":
        pass                                   # masses, joints and holes: the layer-by-layer check judges these
    elif op == "add":
        if thin < LIMITS["relief_min"] - e:
            issue("fail", c.name, f"is only about {thin:g} mm in its thinnest direction, too thin to print",
                  f"raised detail needs at least {LIMITS['relief_min']} mm of height and {FEATURE_MIN} mm of width")
        elif wide < FEATURE_MIN - e:
            issue("fail", c.name, f"is only about {thin:g} x {wide:g} mm across, it will print as blobs or not at all",
                  f"make it at least {FEATURE_MIN} mm wide ({WALL_MIN} mm if it sticks out or carries anything)")
    elif op == "cut":
        if thin < LIMITS["relief_min"] - e:
            issue("warn", c.name, f"removes a sliver only about {thin:g} mm deep or wide, which will not show",
                  f"make sunk detail at least {LIMITS['relief_min']} mm deep and {LIMITS['slot_min']} mm wide")
        elif wide < LIMITS["slot_min"] - e:
            issue("warn", c.name, f"groove is only about {wide:g} mm wide and will fill in",
                  f"make grooves at least {LIMITS['slot_min']} mm wide (0.6-0.8 mm reads well)")
    else:
        if thin < LIMITS["colour_min"] - e:
            issue("warn", c.name, f"colour layer is only about {thin:g} mm thick and will look washed out",
                  f"make colour bodies at least {LIMITS['colour_min']} mm thick (0.8-1.0 mm for white over dark)")
    if c.t:
        rec["meant_mm"] = c.t
        if thin < 0.75 * c.t - e:
            issue("warn", c.name, f"is about {thin:g} mm where {c.t:g} mm was meant (too thin)",
                  "thicken it to the agreed size, or change `t=` if the plan changed")
        elif thin > 1.5 * c.t + e:
            issue("warn", c.name, f"is {thin:g} mm or more where {c.t:g} mm was meant (too bold)",
                  "slim it to the agreed size, or change `t=` if the plan changed")
    return rec

# ---- detail library: small CadQuery features with printable defaults ----------
# Each returns a solid at the origin. "Adds" stand on Z = 0 with a root sunk SINK below it; "cutters"
# have their mouth at Z = 0 and go down into the host. Place them with Component(at=..., rot=...).
def _cyl(d, h, z0=0.0):
    return cq.Workplane("XY").workplane(offset=z0).circle(d / 2).extrude(h)

def foot_chamfer(shape, c=None):
    """Chamfer the bed-contact edges (never fillet them). Returns the shape unchanged if the kernel refuses."""
    try:
        return shape.faces("<Z").chamfer(FOOT_CHAMFER if c is None else c)
    except Exception:
        return shape

def soften(shape, r, edges="not <Z"):
    """Fillet edges, retrying with smaller radii instead of failing. `edges` is a CadQuery edge selector;
    the default rounds everything except the bed-contact edges. Rounded edges are what stop a model looking blocky."""
    for rr in (r, r * 0.6, r * 0.35, r * 0.2):
        try:
            out = shape.edges(edges).fillet(rr)
            if _shape(out).isValid():
                return out
        except Exception:
            continue
    return shape

def rounded_box(w, d, h, r=3.0, top_r=0.0, foot=True):
    """Box standing on Z = 0 with rounded vertical corners, optional rounded top edges and a chamfered foot."""
    b = cq.Workplane("XY").box(w, d, h, centered=(True, True, False))
    if r > 0:
        b = b.edges("|Z").fillet(min(r, w / 2 - 0.05, d / 2 - 0.05))
    if top_r > 0:
        b = soften(b, top_r, ">Z")
    return foot_chamfer(b) if foot else b

def tube(od, idia, h):
    return _cyl(od, h).cut(_cyl(idia, h))

def dome(d, h):
    """Spherical cap, base diameter d, height h, standing on Z = 0 (root sunk SINK)."""
    r = d / 2; R = (r * r + h * h) / (2 * h)
    s = cq.Workplane("XY").sphere(R).translate((0, 0, h - R))
    return s.intersect(cq.Workplane("XY").box(d + 2, d + 2, h + SINK, centered=(True, True, False)).translate((0, 0, -SINK)))

def peg(d, l, key=0.0, tip=None):
    """Upright peg standing on Z = 0. key > 0 cuts a flat of that depth so the joint cannot rotate."""
    tip = ENTRY_CHAMFER if tip is None else tip
    p = _cyl(d, l + SINK, -SINK)
    if tip > 0:
        p = p.faces(">Z").chamfer(min(tip, d / 2 - 0.2))
    if key > 0:
        p = p.cut(cq.Workplane("XY").box(d, d + 1, l + 1, centered=(True, True, False)).translate((d - key, 0, -0.5)))
    return p

def socket(d, l, fit="snug", material="PETG", horizontal=False, mouth=None):
    """Cutter for the socket of a peg(d, l): mouth at Z = 0 opening upward, clearance and depth margin included."""
    mouth = ENTRY_CHAMFER if mouth is None else mouth
    hd, dep = hole_d(d, fit, material, horizontal), socket_depth(l)
    s = _cyl(hd, dep + 0.1, -dep)
    if mouth > 0:
        s = s.union(cq.Workplane("XY").workplane(offset=-mouth).circle(hd / 2)
                    .workplane(offset=mouth + 0.1).circle(hd / 2 + mouth + 0.1).loft())
    return s

def rib(length, height, t=1.6):
    """Upright stiffening rib along X."""
    return cq.Workplane("XY").box(length, t, height + SINK, centered=(True, True, False)).translate((0, 0, -SINK))

def gusset(w, h, t=1.6):
    """Triangular web: w along +X, h up Z, t thick in Y. Put one under a ledge to make it print without supports."""
    return cq.Workplane("XZ").polyline([(0, 0), (w, 0), (0, h)]).close().extrude(t / 2, both=True)

def boss(d, h, hole=0.0):
    """Round boss standing on Z = 0, with an optional hole from the top."""
    b = _cyl(d, h + SINK, -SINK)
    return b.cut(_cyl(hole, h + 0.1)) if hole > 0 else b

def panel_line(points, width=0.6, depth=0.4):
    """Cutter for an engraved line (door seams, panel gaps) along [(x, y), ...] on the face at Z = 0."""
    cutter = _cyl(width, depth + 0.1, -depth).translate((points[0][0], points[0][1], 0))
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        seg = (cq.Workplane("XY").box(L, width, depth + 0.1, centered=(False, True, False)).translate((0, 0, -depth))
               .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(y2 - y1, x2 - x1))).translate((x1, y1, 0)))
        cutter = cutter.union(seg).union(_cyl(width, depth + 0.1, -depth).translate((x2, y2, 0)))
    return cutter

def slot(length, width, depth):
    """Cutter for a round-ended slot along X, mouth at Z = 0."""
    return cq.Workplane("XY").slot2D(length, width).extrude(depth + 0.1).translate((0, 0, -depth))

def grille(w, h, n, bar=1.2, depth=3.0):
    """Cutter for n slots side by side in a w x h window, mouth at Z = 0. Bars between slots are `bar` wide."""
    sw = (w - (n - 1) * bar) / n
    if sw < LIMITS["slot_min"]:
        raise ValueError(f"grille slots would be {sw:.2f} mm wide; use fewer slots or thinner bars")
    c = None
    for i in range(n):
        s = (cq.Workplane("XY").box(sw, h, depth + 0.1, centered=(True, True, False))
             .translate((-w / 2 + sw / 2 + i * (sw + bar), 0, -depth)))
        c = s if c is None else c.union(s)
    return c

def emboss(text, size, height=0.6, kind="bold", font="Arial"):
    """Raised text standing on Z = 0. Letters under 5 mm tall rarely print cleanly with a 0.4 nozzle."""
    return cq.Workplane("XY").workplane(offset=-SINK).text(text, size, height + SINK, kind=kind, font=font,
                                                          halign="center", valign="center")

def engrave(text, size, depth=0.6, kind="bold", font="Arial"):
    """Cutter for sunk text, mouth at Z = 0."""
    return cq.Workplane("XY").workplane(offset=-depth).text(text, size, depth + 0.1, kind=kind, font=font,
                                                           halign="center", valign="center")

def inlay(text, size, depth=0.6, kind="bold", font="Arial"):
    """Text as a colour body flush with the face at Z = 0 (use with op="colour"; the recess is cut for you)."""
    return cq.Workplane("XY").workplane(offset=-depth).text(text, size, depth, kind=kind, font=font,
                                                           halign="center", valign="center")

def teardrop(d, length, flat=1.2):
    """Cutter for a sideways hole along Y that prints without supports: round below, 45 degree roof with a
    small flat on top (flat = roof height as a multiple of the radius)."""
    r = d / 2; top = r * math.sqrt(2); zc = min(top, r * flat)
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in np.linspace(45, -225, 31)]
    pts += [(-(top - zc), zc), (top - zc, zc)]
    return cq.Workplane("XZ").polyline(pts).close().extrude(length / 2, both=True)

def m3_insert(length=4.0):
    """Cutter for an M3 heat-set insert, mouth at Z = 0."""
    return _cyl(4.0, length + 1.1, -(length + 1.0))

def m3_clearance(depth):
    return _cyl(3.4, depth + 0.1, -depth)

def magnet_pocket(d=6.0, h=3.0):
    """Cutter for a disc magnet, mouth at Z = 0."""
    return _cyl(d + 0.3, h + 0.3, -(h + 0.2))

def ring_pattern(make, n, radius, start=0.0):
    """n copies of make() on a circle around Z, unioned."""
    out = None
    for i in range(n):
        s = _wp(make()).translate((radius, 0, 0)).rotate((0, 0, 0), (0, 0, 1), start + i * 360.0 / n)
        out = s if out is None else out.union(s)
    return out

def row_pattern(make, n, pitch, axis=(1, 0, 0)):
    """n copies of make() in a row centred on the origin, unioned."""
    out = None
    for i in range(n):
        k = (i - (n - 1) / 2) * pitch
        s = _wp(make()).translate((axis[0] * k, axis[1] * k, axis[2] * k))
        out = s if out is None else out.union(s)
    return out

# ---- placing a part in the assembled model -------------------------------------
def _part_geo(p, stage="detail"):
    """Build a part once (print frame, as modelled) and remember the result on the Part."""
    cache = getattr(p, "_cache", None)
    if cache and cache["stage"] == stage:
        return cache
    if p.components:
        c = compose(p.components, stage, p.name)
    else:
        if p.build is None:
            raise ValueError(f"{p.name}: give the part either build= or components=")
        geo = p.build()
        geo = clean_mesh(geo) if is_mesh(geo) else _wp(geo)
        c = {"geo": geo, "colour": [], "info": [], "issues": [], "geos": {}, "cad": None}
    c["stage"] = stage
    c["shift"] = bed_shift(c["geo"])
    p._cache = c
    return c

def _anchor(p, c):
    if isinstance(p.anchor, str):
        if p.anchor != "origin":
            raise ValueError(f"{p.name}: anchor must be a point, None or \"origin\"")
        return tuple(c["shift"])             # the part's own modelling origin, wherever on_bed moved it
    if p.anchor is not None:
        return tuple(p.anchor)
    lo, hi = bounds_of(moved(c["geo"], c["shift"]))
    return tuple((lo + hi) / 2)

def place_matrix(p, stage="detail"):
    """4x4 matrix taking the part's as-modelled frame to the assembled model."""
    c = _part_geo(p, stage)
    T = trimesh.transformations.translation_matrix
    M = T(np.array(c["shift"]) - np.array(_anchor(p, c)))
    for axis, deg in p.rot:
        M = trimesh.transformations.rotation_matrix(math.radians(deg), axis) @ M
    return T(p.pos) @ M

def placed(p, shape=None, stage="detail"):
    """Move a part (or one of its features, if `shape` is given) from print pose to assembled pose."""
    c = _part_geo(p, stage)
    anc = _anchor(p, c)
    s = moved(c["geo"] if shape is None else shape, c["shift"])
    s = moved(s, (-anc[0], -anc[1], -anc[2]))
    for axis, deg in p.rot:
        s = turned(s, axis, deg)
    return moved(s, p.pos)

# =============================================================================
# 6. File loading and mesh <-> solid conversion
# =============================================================================
MESH_EXT = {".stl", ".obj", ".ply", ".3mf", ".off", ".glb", ".gltf"}
STEP_EXT = {".step", ".stp"}
CAD_EXT = STEP_EXT | {".iges", ".igs", ".brep", ".brp"}          # exact geometry, read with the CAD kernel
GLTF_EXT = {".glb", ".gltf"}                                     # metres and Y-up by the glTF standard
BLENDER_EXT = {".blend", ".fbx", ".dae", ".usd", ".usda", ".usdc", ".usdz", ".abc", ".x3d", ".wrl"}   # read via Blender
_Y_UP_TO_Z_UP = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=float)

def read_cad(path):
    """STEP / IGES / BREP file -> CadQuery Workplane (exact geometry)."""
    _need_cq()
    ext = Path(path).suffix.lower()
    if ext in STEP_EXT:
        return cq.importers.importStep(str(path))
    if ext in (".brep", ".brp"):
        return _wp(cq.Shape.importBrep(str(path)))
    from OCP.IGESControl import IGESControl_Reader
    from OCP.IFSelect import IFSelect_RetDone
    r = IGESControl_Reader()
    if r.ReadFile(str(path)) != IFSelect_RetDone:
        raise SystemExit(f"could not read {path}")
    r.TransferRoots()
    shape = cq.Shape.cast(r.OneShape())
    if not shape.Solids():                      # IGES often carries loose surfaces: sew them into a solid
        from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid
        from OCP.TopExp import TopExp_Explorer
        from OCP.TopAbs import TopAbs_SHELL
        from OCP.TopoDS import TopoDS
        sew = BRepBuilderAPI_Sewing(1e-3); sew.Add(shape.wrapped); sew.Perform()
        ex, mk, n = TopExp_Explorer(sew.SewedShape(), TopAbs_SHELL), BRepBuilderAPI_MakeSolid(), 0
        while ex.More():
            mk.Add(TopoDS.Shell_s(ex.Current())); ex.Next(); n += 1
        if n:
            shape = cq.Shape.cast(mk.Solid())
    return _wp(shape)

def _blender_convert(path):
    """Read a .blend / .fbx / .dae / .usd / .abc / .x3d file through Blender and hand back an STL of its meshes."""
    p = Path(path).resolve()
    key = hashlib.sha1(f"{p}{p.stat().st_mtime}".encode()).hexdigest()[:16]
    out = Path(".printkit_cache") / f"conv_{key}.stl"
    if out.is_file():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    script = out.with_suffix(".py")
    script.write_text(f"""import bpy, os
src = {str(p)!r}; ext = os.path.splitext(src)[1].lower()
if ext == ".blend":
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext == ".fbx": bpy.ops.import_scene.fbx(filepath=src)
    elif ext == ".dae": bpy.ops.wm.collada_import(filepath=src)
    elif ext in (".usd", ".usda", ".usdc", ".usdz"): bpy.ops.wm.usd_import(filepath=src)
    elif ext == ".abc": bpy.ops.wm.alembic_import(filepath=src)
    else: bpy.ops.import_scene.x3d(filepath=src)
bpy.ops.wm.stl_export(filepath=os.environ["PRINTKIT_OUT"], export_selected_objects=False, apply_modifiers=True)
""")
    run_blender(script, out)
    return out

def load_any(path, split_bodies=False):
    """Load a file as a list of (name, trimesh). 3MF/OBJ/GLB scenes give one item per object;
    STEP assemblies give one item per solid; split_bodies breaks each item into connected bodies."""
    p = Path(path); ext = p.suffix.lower(); stem = p.stem
    items = []
    if ext in BLENDER_EXT:
        p = _blender_convert(p); ext = ".stl"
    if ext == ".dxf":
        raise SystemExit(f"{p.name} is a 2D drawing. Use it as a component: Component(\"plate\", profile(\"{p.name}\", height=3))")
    if ext in CAD_EXT:
        shp = read_cad(p)
        solids = shp.solids().vals() or [_shape(shp)]
        for i, s in enumerate(solids, 1):
            items.append((stem if len(solids) == 1 else f"{stem}_{i:02d}", to_mesh(s)))
    elif ext in MESH_EXT:
        loaded = trimesh.load(str(p), force=None)
        if isinstance(loaded, trimesh.Scene):
            for name, g in loaded.geometry.items():
                # apply scene transforms so objects keep their positions
                for node in loaded.graph.nodes_geometry:
                    tf, gname = loaded.graph[node]
                    if gname == name:
                        gg = g.copy(); gg.apply_transform(tf)
                        items.append((f"{stem}_{name}" if len(loaded.geometry) > 1 else stem, gg))
            if not items:
                items = [(f"{stem}_{n}", g) for n, g in loaded.geometry.items()]
        else:
            items.append((stem, loaded))
    else:
        raise SystemExit(f"unsupported file type: {p.name}")
    out = []
    for name, m in items:
        if ext in GLTF_EXT:                     # glTF is metres, Y-up: bring it to millimetres, Z-up
            m = m.copy(); m.apply_transform(_Y_UP_TO_Z_UP); m.apply_scale(1000.0)
        m = clean_mesh(m)
        if split_bodies:
            bodies = m.split(only_watertight=False)
            if len(bodies) > 1:
                out += [(f"{name}_body{i:02d}", b) for i, b in enumerate(bodies, 1)]
                continue
        out.append((name, m))
    return out

def mesh_to_solid(m, unify=True):
    """Triangle mesh -> CadQuery solid (sewn triangles; coplanar triangles merged into flat faces).
    Lets Shapr3D treat an STL as a real body: faces can be selected, measured and pushed."""
    _need_cq()
    from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace,
                                    BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid)
    from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.TopoDS import TopoDS
    from OCP.gp import gp_Pnt
    sew = BRepBuilderAPI_Sewing(1e-3)
    for a, b, c in m.triangles:
        poly = BRepBuilderAPI_MakePolygon(gp_Pnt(*map(float, a)), gp_Pnt(*map(float, b)),
                                          gp_Pnt(*map(float, c)), True)
        sew.Add(BRepBuilderAPI_MakeFace(poly.Wire(), True).Face())
    sew.Perform()
    ex, mk, n = TopExp_Explorer(sew.SewedShape(), TopAbs_SHELL), BRepBuilderAPI_MakeSolid(), 0
    while ex.More():
        mk.Add(TopoDS.Shell_s(ex.Current())); ex.Next(); n += 1
    if n == 0:
        raise ValueError("mesh could not be sewn into a shell (is it watertight?)")
    shape = mk.Solid()
    if unify:
        u = ShapeUpgrade_UnifySameDomain(shape, True, True, True); u.Build(); shape = u.Shape()
    return cq.Shape.cast(shape)

# =============================================================================
# 7. Print checks: slice the part the way the slicer does and look at every layer
# =============================================================================
LADDER = (0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0)
ORIENT_KINDS = {"midair", "ledge", "bridge", "steep", "contact", "tip", "balance", "foot", "skin", "spire"}
SUPPORT_KINDS = {"midair", "ledge", "bridge", "steep"}
BRIM_KINDS = {"contact", "tip"}

def _open(cs, w):
    """Remove everything narrower than w from a cross-section (walls of exactly w survive)."""
    m3 = _m3(); r = max(w / 2 - 0.02, 0.01)
    return cs.offset(-r, m3.JoinType.Miter, 2.0).offset(r, m3.JoinType.Miter, 2.0)

def _close(cs, w):
    """Fill every gap narrower than w."""
    m3 = _m3(); r = max(w / 2 - 0.02, 0.01)
    return cs.offset(r, m3.JoinType.Miter, 2.0).offset(-r, m3.JoinType.Miter, 2.0)

def _grow(cs, r):
    return cs.offset(r, _m3().JoinType.Round, 2.0, 16)

def _regions(cs, min_area=0.0):
    """[(area, (cx, cy), (dx, dy), cross-section)] for each separate island of a cross-section."""
    out = []
    if cs.is_empty():
        return out
    for part in (cs.decompose() if cs.num_contour() > 1 else [cs]):
        a = part.area()
        if a >= min_area:
            b = part.bounds()
            out.append((a, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), (b[2] - b[0], b[3] - b[1]), part))
    return out

def _poly_min_width(poly):
    """Narrowest width of a convex polygon (rotating calipers)."""
    p = np.asarray(poly, dtype=float)
    if len(p) < 3:
        return 0.0
    e = np.roll(p, -1, axis=0) - p
    L = np.linalg.norm(e, axis=1); ok = L > 1e-9
    nrm = np.stack([-e[ok, 1], e[ok, 0]], axis=1) / L[ok, None]
    d = (p[None, :, :] - p[ok][:, None, :]) @ nrm[:, :, None]
    return float(np.abs(d[:, :, 0]).max(axis=1).min())

def _hull_poly(cs):
    polys = cs.hull().to_polygons()
    return np.asarray(polys[0], dtype=float) if polys else np.zeros((0, 2))

def _inside_convex(poly, pt, margin=0.0):
    if len(poly) < 3:
        return False
    e = np.roll(poly, -1, axis=0) - poly
    r = np.asarray(pt, dtype=float)[None, :] - poly
    cr = e[:, 0] * r[:, 1] - e[:, 1] * r[:, 0]
    cr = cr / np.maximum(np.linalg.norm(e, axis=1), 1e-9)
    return bool((cr >= margin).all() or (cr <= -margin).all())

def _sample_slices(M, n=12, candidates=60, largest=True):
    """Up to n cross-sections for measuring thickness. largest=True keeps the biggest ones out of `candidates`
    evenly spaced heights, so scattered small features (a ring of grooves, a line of text) are measured where
    they really are; largest=False spreads them evenly (right for whole parts, where a solid floor must not dominate)."""
    b = M.bounding_box(); z0, z1 = b[2], b[5]
    if z1 - z0 < 1e-6:
        return []
    k = int(min(candidates if largest else n, max(1, round((z1 - z0) / (LAYER / 2)))))
    sl = [M.slice(float(z0 + (i + 0.5) * (z1 - z0) / k)) for i in range(k)]
    if largest and k > n:
        keep = sorted(sorted(range(k), key=lambda i: -sl[i].area())[:n])
        sl = [sl[i] for i in keep]
    return [s.simplify(0.01) for s in sl if not s.is_empty()]

def _width_frac(M, w, slices=None):
    """Fraction of the cross-section area (X-Y) that is narrower than w."""
    slices = slices if slices is not None else _sample_slices(M)
    tot = sum(s.area() for s in slices)
    if tot <= 0:
        return 1.0
    return max(0.0, 1.0 - sum(_open(s, w).area() for s in slices) / tot)

def thickness_profile(M, n=12, largest=True):
    """How thick the solid is in X-Y, by cross-section area: p10 = 90 % of it is at least this wide,
    p50 = typical width (values are steps of LADDER; 20 means '20 or more'). thin_frac = share under FEATURE_MIN."""
    slices = _sample_slices(M, n, largest=largest)
    if sum(s.area() for s in slices) <= 0:
        return {"p10": 0.0, "p50": 0.0, "thin_frac": 1.0}
    memo = {}

    def thinner(w):
        if w not in memo:
            memo[w] = _width_frac(M, w, slices)
        return memo[w]

    def widest(level):                       # largest ladder width that less than `level` of the area is thinner than
        lo, hi = -1, len(LADDER)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if thinner(LADDER[mid]) < level:
                lo = mid
            else:
                hi = mid
        return LADDER[lo] if lo >= 0 else 0.0

    return {"p10": widest(0.10), "p50": widest(0.50), "thin_frac": round(thinner(FEATURE_MIN), 3)}

def _reach(R, prev, start):
    """How far (mm) region R reaches beyond the layer below."""
    a = R.area(); lo = start
    for hi in (1, 2, 3, 5, 8, 12, 16, 24, 32, 48, 64, 96, 128, 256):
        if hi <= lo:
            continue
        if prev.is_empty() or (R - _grow(prev, hi)).area() > 0.03 * a:
            lo = hi; continue
        for _ in range(4):
            mid = (lo + hi) / 2
            if (R - _grow(prev, mid)).area() > 0.03 * a:
                lo = mid
            else:
                hi = mid
        return hi
    return lo

class _Clusters:
    """Group regions found on neighbouring layers at the same X-Y spot into one feature."""
    def __init__(self, radius=2.5):
        self.items, self.radius = [], radius

    def add(self, k, z, xy, area, ext):
        for it in self.items:
            if it["k1"] >= k - 2 and math.hypot(it["xy"][0] - xy[0], it["xy"][1] - xy[1]) <= self.radius + max(ext) / 2:
                it.update(k1=k, z1=z, xy=xy if area >= it["area"] else it["xy"], area=max(area, it["area"]),
                          ext=ext if area >= it["area"] else it["ext"])
                return
        self.items.append({"k0": k, "k1": k, "z0": z, "z1": z, "xy": xy, "area": area, "ext": ext})

def _near(a, b, r=2.0):
    return (math.hypot(a["xy"][0] - b["xy"][0], a["xy"][1] - b["xy"][1]) <= r + max(b["ext"]) / 2
            and a["z0"] <= b["z1"] + 0.5 and b["z0"] <= a["z1"] + 0.5)

def _steep_patches(m):
    """Connected patches of underside that lean out more than the overhang limit (flat undersides are
    handled layer by layer as ledges and bridges)."""
    lim = math.radians(LIMITS["overhang_deg"])
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    mask = (n[:, 2] < -math.sin(lim) - 0.02) & (n[:, 2] > -0.985) & (c[:, 2] > m.bounds[0][2] + 0.3)
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        return []
    adj = m.face_adjacency
    keep = mask[adj[:, 0]] & mask[adj[:, 1]]
    out = []
    for g in trimesh.graph.connected_components(adj[keep], nodes=idx, min_len=1):
        g = np.asarray(g); A = float(a[g].sum())
        if A < 20.0:
            continue
        cen = (c[g] * a[g][:, None]).sum(0) / A
        ang = math.degrees(math.asin(min(1.0, float(-(n[g][:, 2] * a[g]).sum() / A))))
        zz = m.vertices[np.unique(m.faces[g])][:, 2]
        run = float(np.ptp(zz)) * math.tan(math.radians(min(ang, 85.0)))      # how far it travels sideways as it rises
        out.append({"area": A, "xyz": cen, "angle": ang, "run": run})
    return out

_ANALYSIS = {}

def _mesh_sig(m):
    """Cheap fingerprint of a mesh's shape and position."""
    return (len(m.vertices), len(m.faces), round(float(m.area), 3), tuple(np.round(m.bounds, 3).ravel()),
            tuple(np.round(m.triangles_center.mean(0), 3)))

def analyse_print(m, max_layers=800):
    """m: mesh in print pose, sitting on Z = 0. Returns (metrics, issues). Every issue has a kind, a severity
    (fail / warn / note), a plain-language message, a fix, and where it is (z, xy) in the part's print frame."""
    issues = []

    def add(kind, sev, msg, fix, z=None, xy=None):
        issues.append({"kind": kind, "sev": sev, "msg": msg, "fix": fix,
                       "z": None if z is None else round(float(z), 2),
                       "xy": None if xy is None else [round(float(xy[0]), 1), round(float(xy[1]), 1)]})

    lo, hi = m.bounds; H = float(hi[2] - lo[2])
    metrics = {"contact_mm2": None, "contact_width_mm": None, "thickness_mm": None, "layers_checked": 0}
    key = (_mesh_sig(m), LAYER, WALL_MIN, FEATURE_MIN, tuple(sorted(LIMITS.items())))
    if key in _ANALYSIS:                     # identical parts (four wheels) are analysed once
        return json.loads(_ANALYSIS[key])
    M = to_manifold(m)
    if M is None or H <= 0:
        add("mesh", "note", "it is not a clean closed solid, so the layer-by-layer checks were skipped",
            "repair it first (see the mesh warning), then check again")
        return metrics, issues
    m3 = _m3(); JR = m3.JoinType.Round
    step = max(LAYER, H / max_layers)
    n = max(1, int(math.ceil(H / step - 1e-6)))
    zs = [float(lo[2] + (k + 0.5) * step) for k in range(n)]
    S = [M.slice(z) for z in zs]
    empty = m3.CrossSection()
    allow = step * math.tan(math.radians(LIMITS["overhang_deg"])) + 0.05
    metrics["layers_checked"] = n
    prof = thickness_profile(M, n=24, largest=False)
    metrics["thickness_mm"] = {"p10": prof["p10"], "typical": prof["p50"]}

    # ---- first layer: what actually touches the bed ----
    first = S[0]; A0 = float(first.area())
    hull = _hull_poly(first) if A0 > 0 else np.zeros((0, 2))
    wmin = _poly_min_width(hull)
    metrics["contact_mm2"], metrics["contact_width_mm"] = round(A0, 1), round(wmin, 1)
    cm = m.center_mass if m.is_watertight else m.centroid
    if A0 < 0.5:
        add("contact", "fail", "nothing flat touches the bed (it rests on a point or an edge)",
            "give it a flat face on the bed: cut a flat bottom (floor= or trim_below), or split it", z=0)
    else:
        if H > 5 and not _inside_convex(hull, cm[:2]):
            add("balance", "fail", "its centre of mass hangs outside its footprint, so it tips over while printing",
                "widen the base, lean it back over the base, or split it", z=0, xy=cm[:2])
        if A0 < LIMITS["contact_min"] and H > 8:
            add("contact", "warn", f"only {A0:.0f} mm2 touches the bed for a part {H:.0f} mm tall",
                "print it with a brim (brim=True), or give it a wider flat base", z=0)
        if H / max(wmin, 0.1) > LIMITS["tip_ratio"] and H > 8:
            add("tip", "warn", f"tall and skinny: {H:.0f} mm high on a footprint only {wmin:.0f} mm wide",
                "lay it down, split it, widen the base, or print it with a brim (brim=True)", z=0)
        if n > 2 and not S[1].is_empty():
            grow = float((S[1] - _grow(first, allow)).area())
            if grow > max(3.0, 0.01 * S[1].area()):
                add("foot", "warn", "the bottom edge is rounded or undercut, so the first layers hang over and curl",
                    "put a chamfer (foot_chamfer) on bed-contact edges, never a fillet", z=zs[1])

    # ---- every layer: mid-air starts, ledges, bridges, thin features, thin skins, narrow gaps ----
    islands, ledges, bridges = [], [], []
    c_line, c_feat, c_wall, c_skin, c_gap = _Clusters(), _Clusters(), _Clusters(), _Clusters(3.0), _Clusters()
    L = int(LIMITS["skin_layers"]); fine = step <= 1.5 * LAYER
    sig = [None if s.is_empty() else (round(s.area(), 3), s.num_vert(), tuple(round(v, 3) for v in s.bounds())) for s in S]
    thin_memo = gap_memo = None              # layers with the same outline as the one below reuse its results
    for k in range(n):
        cur = S[k]
        if cur.is_empty():
            thin_memo = gap_memo = None
            continue
        zb = zs[k] - step / 2
        same = k > 0 and sig[k] == sig[k - 1]
        prev = S[k - 1] if k > 0 else None
        if prev is not None and not same:
            un = cur - _grow(prev, allow)
            if un.area() > 0.3:
                for a, c, ext, C in _regions(cur, 0.3):
                    if prev.is_empty() or (C ^ _grow(prev, 0.06)).area() < 0.02:
                        islands.append({"z": zb, "xy": c, "area": a, "ext": ext}); un = un - C
                supported = cur ^ _grow(prev, allow)
                for a, c, ext, R in _regions(un, 1.0):
                    reach = _reach(R, prev, allow)
                    ring = _grow(R, 0.4) ^ supported
                    enclosed = (not ring.is_empty()) and (R - ring.hull()).area() < 0.15 * a
                    (bridges if enclosed else ledges).append({"z": zb, "xy": c, "area": a, "ext": ext,
                                                              "reach": 2 * reach if enclosed else reach})
        # thin in X-Y
        if not same or thin_memo is None:
            thin_memo = []
            tw = cur - _open(cur, WALL_MIN)
            if tw.area() > 0.4:
                tl = cur - _open(cur, LINE + 0.03)
                tf = cur - _open(cur, FEATURE_MIN)
                for cl, cs_, amin in ((c_line, tl, 0.25), (c_feat, tf, 0.5), (c_wall, tw, 0.5 * WALL_MIN ** 2)):
                    thin_memo += [(cl, c, a, ext) for a, c, ext, _ in _regions(cs_, amin)]
        for cl, c, a, ext in thin_memo:
            cl.add(k, zb, c, a, ext)
        # thin in Z: a horizontal skin present here but gone 1 layer below and (skin_layers - 1) layers above
        if fine and not same:
            below = S[k - 1] if k > 0 else empty
            above = S[k + L - 1] if k + L - 1 < n else empty
            sk = cur - below - above
            if sk.area() > 3.0:
                for a, c, ext, _ in _regions(_open(sk, 0.8), 4.0):
                    c_skin.add(k, zb, c, a, ext)
        # narrow gaps that will fuse shut
        if not same or gap_memo is None:
            gap_memo = []
            gp = _close(cur, LIMITS["slot_min"]) - cur
            if gp.area() > 0.3:
                gap_memo = [(c, a, ext) for a, c, ext, _ in _regions(gp, 0.3)]
        for c, a, ext in gap_memo:
            c_gap.add(k, zb, c, a, ext)

    for it in islands[:12]:
        add("midair", "fail", f"a feature {it['ext'][0]:.0f} x {it['ext'][1]:.0f} mm starts in mid-air with nothing under it",
            "join it to the body lower down, flip or split the part so it starts on the bed, or print with supports (supports=True)",
            it["z"], it["xy"])
    for it in sorted(ledges, key=lambda i: -i["reach"])[:12]:
        if it["reach"] > LIMITS["overhang_reach"]:
            add("ledge", "warn", f"a flat ledge sticks out {it['reach']:.0f} mm with nothing under it "
                f"(limit {LIMITS['overhang_reach']:g} mm)",
                "put a 45 degree chamfer or gusset under it, split the part there, or print with supports (supports=True)",
                it["z"], it["xy"])
    for it in sorted(bridges, key=lambda i: -i["reach"])[:8]:
        if it["reach"] > LIMITS["bridge_max"]:
            add("bridge", "warn", f"a flat roof spans {it['reach']:.0f} mm between supports (limit {LIMITS['bridge_max']:g} mm)",
                "add a rib or pillar under it, arch or peak the roof (45 degrees), or print with supports (supports=True)",
                it["z"], it["xy"])
    for p in sorted(_steep_patches(m), key=lambda p: -p["area"])[:10]:
        if p["run"] > LIMITS["overhang_reach"]:
            add("steep", "warn", f"an underside leans out at about {p['angle']:.0f} degrees over {p['run']:.0f} mm "
                f"(limit {LIMITS['overhang_deg']:g})",
                "steepen it to 45 degrees or less (teardrop() for a sideways hole), reorient or split the part, "
                "or print with supports (supports=True)", p["xyz"][2], p["xyz"][:2])

    def tall(it):
        return it["z1"] - it["z0"] + step

    c_line.items = [it for it in c_line.items if tall(it) >= 0.5]       # one-layer slivers at sloped edges are harmless
    # the first millimetre of a 45 degree chamfer or gusset is a thin sliver by nature; it is not a thin feature
    c_feat.items = [it for it in c_feat.items if tall(it) >= max(0.5, 1.25 * FEATURE_MIN)]
    for it in c_line.items[:10]:
        add("thin", "fail", f"a feature narrower than one extrusion line ({LINE} mm) will not print at all "
            f"({tall(it):.1f} mm tall)", f"make it at least {FEATURE_MIN} mm wide or remove it", it["z0"], it["xy"])
    feats = [it for it in c_feat.items if not any(_near(it, o) for o in c_line.items)]
    for it in sorted(feats, key=lambda i: -tall(i))[:10]:
        add("thin", "warn", f"a feature thinner than {FEATURE_MIN} mm prints as one fragile line ({tall(it):.1f} mm tall)",
            f"thicken it to {FEATURE_MIN} mm or more ({WALL_MIN} mm if it sticks out or carries load)", it["z0"], it["xy"])
    walls = [it for it in c_wall.items if not any(_near(it, o) for o in c_line.items + c_feat.items)]
    for it in sorted(walls, key=lambda i: -tall(i))[:10]:
        if tall(it) >= 3.0:
            add("thin_wall", "warn", f"a wall or fin thinner than {WALL_MIN} mm stands {tall(it):.0f} mm tall and will be weak",
                f"thicken it to {WALL_MIN} mm or more, add a rib behind it, or make it a separate part printed lying flat",
                it["z0"], it["xy"])
    for it in sorted(c_skin.items, key=lambda i: -i["area"])[:8]:
        add("skin", "warn", f"a flat skin of about {it['area']:.0f} mm2 is under {L} layers thick",
            f"make floors, roofs and flat fins at least {L * LAYER:.1f} mm thick ({(L + 2) * LAYER:.1f} mm looks solid)",
            it["z0"], it["xy"])
    for it in sorted(c_gap.items, key=lambda i: -tall(i))[:8]:
        if tall(it) >= 1.0 or it["area"] >= 1.5:
            add("gap", "warn", f"a gap narrower than {LIMITS['slot_min']} mm will fuse shut",
                f"open it to {LIMITS['slot_min']} mm or more ({GAP_MIN} mm plus clearance for moving parts), or close it on purpose",
                it["z0"], it["xy"])
    # a thin spire at the top prints soft and blobby
    run = 0
    for k in range(n - 1, -1, -1):
        if 0 < S[k].area() < 20.0:
            run += 1
        elif not S[k].is_empty():
            break
    if run * step >= 5.0:
        add("spire", "note", f"the top {run * step:.0f} mm is a thin spire (under 20 mm2 per layer) and may print soft",
            "print two copies or another part alongside so each layer has time to cool", zs[n - 1], None)
    _ANALYSIS[key] = json.dumps([metrics, issues])
    return metrics, issues

# ---- older, simpler measures (still used by orientation search and reports) ----
def overhang_area(m, angle=None):
    angle = LIMITS["overhang_deg"] if angle is None else angle
    n, c, a = m.face_normals, m.triangles_center, m.area_faces
    down = (n[:, 2] < -math.sin(math.radians(angle))) & (c[:, 2] > m.bounds[0][2] + 0.3)
    return float(a[down].sum())

def thin_wall_pct(m, limit=None, samples=1500):
    """% of surface whose wall, measured straight inward, is thinner than `limit`."""
    limit = limit or WALL_MIN
    try:
        pts, fi = trimesh.sample.sample_surface_even(m, samples)
        n = m.face_normals[fi]
        locs, ir, _ = m.ray.intersects_location(pts - n * 1e-3, -n, multiple_hits=False)
    except Exception:
        return None
    if len(ir) == 0:
        return 0.0
    d = np.linalg.norm(locs - pts[ir], axis=1)
    return round(float((d < limit).mean() * 100), 1)

def best_pose(m, candidates=8):
    """Try the most stable resting poses and return (transform, overhang_mm2) with least overhang."""
    best = (np.eye(4), overhang_area(drop_to_bed(m)))
    try:
        poses, _ = m.compute_stable_poses(n_samples=1)
    except Exception:
        return best
    for tf in poses[:candidates]:
        mm = m.copy(); mm.apply_transform(tf)
        if max(mm.extents[:2]) > PART_MAX_XY or mm.extents[2] > PART_MAX_Z:
            continue
        ov = overhang_area(mm)
        if ov < best[1] - 1.0:
            best = (tf, ov)
    return best

def mesh_health(m):
    """The mesh faults Bambu Studio complains about, found before it does: open edges, non-manifold edges,
    faces pointing the wrong way, bodies trapped inside other bodies, self-intersection, too many triangles."""
    out = []

    def add(sev, msg, fix):
        out.append({"kind": "mesh", "sev": sev, "msg": msg, "fix": fix})

    if len(m.faces) == 0:
        add("fail", "the mesh is empty", "rebuild the part"); return out
    _, counts = np.unique(m.edges_sorted, axis=0, return_counts=True)
    n_open, n_bad = int((counts == 1).sum()), int((counts > 2).sum())
    if n_open:
        add("warn", f"not watertight: {n_open} open edge(s) (holes, or surfaces with no thickness)",
            "printkit edit FILE -o fixed.stl --repair; if it is made of open skins use --rebuild 0.4")
    if n_bad:
        add("warn", f"{n_bad} non-manifold edge(s): three or more faces share an edge (bodies touching edge-to-edge, or doubled faces)",
            "overlap touching bodies by 0.2 mm before combining them, or run printkit edit FILE -o fixed.stl --rebuild 0.4")
    if not n_open and not n_bad:
        if not m.is_winding_consistent or m.volume < 0:
            add("warn", "some faces point inward (reversed normals)", "printkit edit FILE -o fixed.stl --repair")
        elif to_manifold(m) is None:
            add("warn", "the surface passes through itself (self-intersection)",
                "union the overlapping pieces properly (printkit merge --mode union), or printkit edit --rebuild 0.4")
        bodies = m.split(only_watertight=True)
        if 1 < len(bodies) <= 40:
            inner = 0
            for i, b in enumerate(bodies):
                for j, o in enumerate(bodies):
                    if i != j and np.all(b.bounds[0] >= o.bounds[0]) and np.all(b.bounds[1] <= o.bounds[1]):
                        try:
                            if o.contains(b.vertices[:1])[0]:
                                inner += 1; break
                        except Exception:
                            pass
            if inner:
                add("warn", f"{inner} closed pocket(s) or loose bodie(s) trapped inside the part",
                    "remove them or open them to the outside; trapped pockets confuse the slicer")
    if len(m.faces) > 1_000_000:
        add("warn", f"{len(m.faces):,} triangles: Bambu Studio will be slow and may ask to simplify",
            "printkit edit FILE -o lighter.stl --simplify 0.03")
    elif len(m.faces) > 400_000:
        add("note", f"{len(m.faces):,} triangles: heavy but workable", "printkit edit FILE -o lighter.stl --simplify 0.03 if Bambu Studio lags")
    return out

def part_report(name, m, material="PETG Basic", brim=False, valid_solid=None, solids=None, supports=False,
                accept=None, wall=None, extra_issues=None, layers=True):
    """Everything known about one part in print pose: size, weight, bed contact, thickness, and a list of issues."""
    e = [round(float(x), 1) for x in m.extents]
    mg = 2 * BRIM if brim else 0
    wt = bool(m.is_watertight)
    r = {"part": name, "material": material, "size_mm": e,
         "fits_P2S": bool(e[0] + mg <= PART_MAX_XY and e[1] + mg <= PART_MAX_XY and e[2] <= PART_MAX_Z),
         "watertight": wt,
         "bodies": len(m.split(only_watertight=False)),
         "volume_cm3": round(float(abs(m.volume)) / 1000, 2) if wt else None,
         "grams_PETG_100pct": round(float(abs(m.volume)) / 1000 * PETG_DENSITY, 1) if wt else None,
         "area_mm2": round(float(m.area), 1),
         "overhang_mm2_over45": round(overhang_area(drop_to_bed(m)), 1),
         "height_to_base_ratio": round(e[2] / max(min(e[0], e[1]), 0.1), 1),
         "brim": bool(brim), "supports": bool(supports)}
    if valid_solid is not None:
        r["valid_solid"] = bool(valid_solid)
    if solids is not None:
        r["solids"] = int(solids)
    issues = []
    if not r["fits_P2S"]:
        issues.append({"kind": "size", "sev": "fail",
                       "msg": f"too big for the printer (max {PART_MAX_XY:.0f} x {PART_MAX_XY:.0f} x {PART_MAX_Z:.0f} mm incl. margins)",
                       "fix": "split it into two parts with a joint, or scale it down"})
    issues += mesh_health(m)
    nb = r["solids"] if r.get("solids") is not None else r["bodies"]
    if nb > 1 and not any(i["kind"] == "bodies" for i in (extra_issues or [])):
        issues.append({"kind": "bodies", "sev": "fail", "msg": f"{nb} separate bodies in one part (floating piece?)",
                       "fix": "sink the floating piece into the body, or make it its own part"})
    if r.get("valid_solid") is False:
        issues.append({"kind": "mesh", "sev": "fail", "msg": "CAD solid is invalid",
                       "fix": "faces touching exactly: overlap unions by 0.01 mm, or simplify the last fillet"})
    if layers:
        metrics, found = analyse_print(drop_to_bed(m))
        r.update(metrics)
        issues += found
        tk = metrics.get("thickness_mm")
        if wall and tk:
            if tk["typical"] < 0.75 * wall:
                issues.append({"kind": "wall", "sev": "warn", "msg": f"walls are about {tk['typical']:g} mm where {wall:g} mm was meant (too thin)",
                               "fix": "thicken to the agreed wall, or change wall= if the plan changed"})
            elif tk["typical"] > 1.5 * wall:
                issues.append({"kind": "wall", "sev": "warn", "msg": f"walls are {tk['typical']:g} mm or more where {wall:g} mm was meant (too bold)",
                               "fix": "slim to the agreed wall or hollow it, or change wall= if the plan changed"})
    issues += list(extra_issues or [])
    accept = dict(accept or {})
    for i in issues:
        why = accept.get(i["kind"])
        if why is None and supports and i["kind"] in SUPPORT_KINDS:
            why = "printed with supports"
        if why is None and brim and i["kind"] in BRIM_KINDS:
            why = "printed with a brim"
        if why is not None:
            i["accepted"] = why
    r["issues"] = issues
    return r

def issue_text(i):
    where = ""
    if i.get("z") is not None:
        where = f" [z {i['z']:g}" + (f", x {i['xy'][0]:g}, y {i['xy'][1]:g}]" if i.get("xy") else "]")
    return f"{i['msg']}{where}"

def warnings_for(r, orientation=True):
    """Open problems as plain text. orientation=False skips checks that depend on how the part sits on the
    bed (use it for files that are in assembled position rather than print position)."""
    return [issue_text(i) for i in r.get("issues", [])
            if i["sev"] in ("fail", "warn") and "accepted" not in i and (orientation or i["kind"] not in ORIENT_KINDS)]

# =============================================================================
# 8. Pictures: a small software renderer (no GPU or display needed)
# =============================================================================
VIEWS = {"iso": (-55, 28), "back": (125, 28), "front": (-90, 0), "side": (0, 0), "top": (-90, 89.9),
         "under": (-55, -40), "under_back": (125, -40)}
PALETTE = ["#3b6fd6", "#d23c3c", "#e8b33a", "#3aa76d", "#8a5cd6", "#e07b39", "#2aa7b8", "#9a9a9a"]

def _rgb(col):
    if isinstance(col, str):
        col = col.lstrip("#")
        return np.array([int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.asarray(col, dtype=float)

def _camera(view):
    az, el = VIEWS[view] if isinstance(view, str) else view
    a, e = math.radians(az), math.radians(el)
    c = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.cross(-c, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, -c)
    return c, right, up

def _raster(tris, cols, view, px, centre, radius):
    """Orthographic z-buffer rendering of triangles (N,3,3) with per-face colours (N,3). Returns an RGB image
    (px, px, 3) in 0..1 and a function projecting world points to pixel coordinates."""
    c, right, up = _camera(view)
    scale = (px / 2) * 0.9 / max(radius, 1e-6)

    def project(p):
        q = np.asarray(p, dtype=float) - centre
        return np.stack([q @ right * scale + px / 2, px / 2 - q @ up * scale], axis=-1)

    img = np.ones((px, px, 3))
    if len(tris) == 0:
        return img, project
    fn = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(fn, axis=1); ok = ln > 1e-12
    fn[ok] /= ln[ok, None]
    front = ok & (fn @ c > 1e-6)
    tris, cols, fn = tris[front], cols[front], fn[front]
    if len(tris) == 0:
        return img, project
    P = tris - centre
    X = (P @ right * scale + px / 2).astype(np.float32); Y = (px / 2 - P @ up * scale).astype(np.float32)
    Z = (P @ c).astype(np.float32)
    light = c * 0.55 + up * 0.65 - right * 0.4; light /= np.linalg.norm(light)
    shade = 0.38 + 0.62 * np.clip(fn @ light, 0, 1)
    x0 = np.clip(np.floor(X.min(1)).astype(np.int32), 0, px - 1); x1 = np.clip(np.ceil(X.max(1)).astype(np.int32), 0, px - 1)
    y0 = np.clip(np.floor(Y.min(1)).astype(np.int32), 0, px - 1); y1 = np.clip(np.ceil(Y.max(1)).astype(np.int32), 0, px - 1)
    w = x1 - x0 + 1; h = y1 - y0 + 1; cnt = (w * h).astype(np.int64)
    den = (Y[:, 1] - Y[:, 2]) * (X[:, 0] - X[:, 2]) + (X[:, 2] - X[:, 1]) * (Y[:, 0] - Y[:, 2])
    good = np.abs(den) > 1e-9
    den = np.where(good, den, 1.0)
    # barycentric weights as planes  l = a * x + b * y + c  (per triangle), and depth the same way
    a0 = (Y[:, 1] - Y[:, 2]) / den; b0 = (X[:, 2] - X[:, 1]) / den; c0 = -(a0 * X[:, 2] + b0 * Y[:, 2])
    a1 = (Y[:, 2] - Y[:, 0]) / den; b1 = (X[:, 0] - X[:, 2]) / den; c1 = -(a1 * X[:, 2] + b1 * Y[:, 2])
    za = a0 * (Z[:, 0] - Z[:, 2]) + a1 * (Z[:, 1] - Z[:, 2]); zb_ = b0 * (Z[:, 0] - Z[:, 2]) + b1 * (Z[:, 1] - Z[:, 2])
    zc = Z[:, 2] + c0 * (Z[:, 0] - Z[:, 2]) + c1 * (Z[:, 1] - Z[:, 2])
    zbuf = np.full(px * px, -np.inf, dtype=np.float32); fid = np.full(px * px, -1, dtype=np.int32)
    order = np.nonzero(good)[0].astype(np.int32)
    start = 0
    while start < len(order):
        csum = np.cumsum(cnt[order[start:]])
        end = start + max(1, int(np.searchsorted(csum, 4_000_000, side="right")))
        ids_t = order[start:end]; start = end
        reps = cnt[ids_t]; tot = int(reps.sum())
        ids = np.repeat(ids_t, reps)
        off = (np.arange(tot, dtype=np.int64) - np.repeat(np.cumsum(reps) - reps, reps)).astype(np.int32)
        wi = w[ids]
        gy = off // wi; gx = off - gy * wi
        gx += x0[ids]; gy += y0[ids]
        fx = gx.astype(np.float32) + 0.5; fy = gy.astype(np.float32) + 0.5
        l0 = a0[ids] * fx + b0[ids] * fy + c0[ids]
        l1 = a1[ids] * fx + b1[ids] * fy + c1[ids]
        inside = (l0 >= -1e-4) & (l1 >= -1e-4) & (l0 + l1 <= 1 + 1e-4)
        ids = ids[inside]; fx = fx[inside]; fy = fy[inside]
        pid = gy[inside] * px + gx[inside]
        d = za[ids] * fx + zb_[ids] * fy + zc[ids]
        o = np.argsort(d, kind="stable")
        pid, d, ids = pid[o], d[o], ids[o]
        win = d > zbuf[pid]
        zbuf[pid[win]] = d[win]; fid[pid[win]] = ids[win]
    hit = fid >= 0
    flat = np.ones((px * px, 3))
    flat[hit] = cols[fid[hit]] * shade[fid[hit], None]
    img = flat.reshape(px, px, 3)
    # outlines: where depth jumps or the surface turns sharply
    zb = np.where(hit, zbuf, -1e9).reshape(px, px); fb = fid.reshape(px, px)
    nb = np.zeros((px * px, 3)); nb[hit] = fn[fid[hit]]; nb = nb.reshape(px, px, 3)
    thr = 3.0 / scale
    edge = np.zeros((px, px), dtype=bool)
    for ax in (0, 1):
        za, zc_ = (zb[1:, :], zb[:-1, :]) if ax == 0 else (zb[:, 1:], zb[:, :-1])
        na, nc = (nb[1:, :], nb[:-1, :]) if ax == 0 else (nb[:, 1:], nb[:, :-1])
        fa, fc = (fb[1:, :], fb[:-1, :]) if ax == 0 else (fb[:, 1:], fb[:, :-1])
        e = (fa != fc) & ((np.abs(za - zc_) > thr * 2.5) | ((na * nc).sum(-1) < 0.82))
        if ax == 0:
            edge[1:, :] |= e
        else:
            edge[:, 1:] |= e
    img[edge] *= 0.3
    return img, project

def _scene(objs):
    """objs: [(mesh, colour or (N,3) per-face colours)] -> triangles, per-face colours."""
    T, C = [], []
    for m, col in objs:
        if m is None or len(m.faces) == 0:
            continue
        T.append(np.asarray(m.triangles, dtype=float))
        col = np.asarray(col, dtype=float) if not isinstance(col, str) else _rgb(col)
        C.append(np.tile(col, (len(m.faces), 1)) if col.ndim == 1 else col)
    if not T:
        return np.zeros((0, 3, 3)), np.zeros((0, 3))
    return np.concatenate(T), np.concatenate(C)

def _bed_quad(lo, hi, margin=6.0):
    x0, y0, x1, y1 = lo[0] - margin, lo[1] - margin, hi[0] + margin, hi[1] + margin
    v = np.array([[x0, y0, -0.02], [x1, y0, -0.02], [x1, y1, -0.02], [x0, y1, -0.02]])
    return trimesh.Trimesh(v, [[0, 1, 2], [0, 2, 3]], process=False)

def render_sheet(cells, path, cols=2, px=520, title=None, legend=None, ss=1.5):
    """Draw a grid of views into one PNG. Each cell: {"objs": [(mesh, colour)], "view": name or (az, el),
    "title": str, "bed": bool, "markers": [((x, y, z), "1"), ...]}. `legend` is a list of text lines."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=15); small = ImageFont.load_default(size=13)
    rows = int(math.ceil(len(cells) / cols))
    head = 30 if title else 0
    leg = legend or []
    sheet = Image.new("RGB", (cols * px, head + rows * px + (len(leg) * 18 + 14 if leg else 0)), "white")
    dr = ImageDraw.Draw(sheet)
    if title:
        dr.text((10, 6), title, fill=(20, 20, 20), font=font)
    for i, cell in enumerate(cells):
        objs = list(cell["objs"])
        pts = np.vstack([m.vertices for m, _ in objs if m is not None and len(m.vertices)])
        lo, hi = pts.min(0), pts.max(0)
        centre = (lo + hi) / 2; radius = float(np.linalg.norm(hi - lo) / 2) or 1.0
        if cell.get("bed"):
            objs.append((_bed_quad(lo, hi), np.array([0.86, 0.87, 0.84])))
        T, C = _scene(objs)
        img, project = _raster(T, C, cell.get("view", "iso"), int(px * ss), centre, radius)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((px, px), Image.LANCZOS)
        ox, oy = (i % cols) * px, head + (i // cols) * px
        sheet.paste(im, (ox, oy))
        for xyz, label in cell.get("markers", []):
            sx, sy = project(np.asarray(xyz, dtype=float)) / ss
            x, y = ox + float(sx), oy + float(sy)
            dr.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(215, 30, 30), width=2, fill=(255, 255, 255))
            dr.text((x, y), str(label), fill=(190, 20, 20), font=small, anchor="mm")
        if cell.get("title"):
            dr.text((ox + 8, oy + 6), cell["title"], fill=(70, 70, 70), font=small)
        dr.rectangle((ox, oy, ox + px - 1, oy + px - 1), outline=(225, 225, 225))
    y = head + rows * px + 8
    for line in leg:
        dr.text((10, y), line, fill=(40, 40, 40), font=small); y += 18
    sheet.save(path)
    return path

def render(named_colored_meshes, path, views=("iso", "back", "front", "top"), title=None, px=520):
    """Multi-view picture of [(name, mesh, colour), ...]."""
    objs = [(m, col) for _, m, col in named_colored_meshes]
    return render_sheet([{"objs": objs, "view": v, "title": v if isinstance(v, str) else ""} for v in views],
                        path, cols=2 if len(views) > 1 else 1, px=px, title=title)

def exploded(named_colored_meshes, factor=0.6):
    centre = np.mean([m.centroid for _, m, _ in named_colored_meshes], axis=0)
    out = []
    for n, m, c in named_colored_meshes:
        mm = m.copy(); d = m.centroid - centre
        mm.apply_translation(d * factor + np.array([0, 0, 0.3 * factor * np.linalg.norm(d)]))
        out.append((n, mm, c))
    return out

def _issue_colours(m, base):
    """Per-face colours for the print-pose picture: bed contact green, undersides past the limit orange."""
    cols = np.tile(_rgb(base), (len(m.faces), 1))
    n, c = m.face_normals, m.triangles_center
    z0 = m.bounds[0][2]
    cols[(n[:, 2] < -0.9) & (c[:, 2] < z0 + 0.05)] = (0.25, 0.7, 0.4)
    cols[(n[:, 2] < -math.sin(math.radians(LIMITS["overhang_deg"])) - 0.02) & (c[:, 2] > z0 + 0.3)] = (0.95, 0.55, 0.15)
    return cols

def render_part(name, m, report, path, color="#9aa7b8", component_meshes=None):
    """Print-pose picture of one part: on the bed from above and from below (bed contact green, overhang orange),
    numbered markers at every open issue, a legend underneath, and optionally its components in separate colours."""
    m = drop_to_bed(m)
    open_issues = [i for i in report.get("issues", []) if i["sev"] in ("fail", "warn") and "accepted" not in i]
    markers, legend = [], []
    for k, i in enumerate(open_issues[:14], 1):
        if i.get("z") is not None and i.get("xy"):
            markers.append(((i["xy"][0], i["xy"][1], i["z"]), k))
        legend.append(f"{k}. [{i['sev']}] {issue_text(i)}"[:150])
    if not legend:
        legend = ["no open issues"]
    tinted = [(m, _issue_colours(m, color))]
    cells = [{"objs": tinted, "view": "iso", "title": "print pose", "bed": True, "markers": markers},
             {"objs": tinted, "view": "under", "title": "from below (green = on the bed, orange = overhang)", "markers": markers}]
    if component_meshes:
        cells.append({"objs": [(cm, PALETTE[j % len(PALETTE)]) for j, (_, cm) in enumerate(component_meshes)],
                      "view": "iso", "title": "components: " + ", ".join(n for n, _ in component_meshes)[:58]})
    c = report.get("contact_mm2")
    title = f"{name}   {report['size_mm'][0]:g} x {report['size_mm'][1]:g} x {report['size_mm'][2]:g} mm" + \
            (f"   bed contact {c:g} mm2" if c is not None else "")
    return render_sheet(cells, path, cols=len(cells), px=460, title=title, legend=legend)

# =============================================================================
# 9. 3MF writing and plate packing
# =============================================================================
def write_3mf(path, named_meshes):
    """Plain multi-object 3MF. Bambu Studio says it is 'not from Bambu Lab' and loads geometry only —
    each object arrives separately, named, in place."""
    objs, items = [], []
    for i, (name, m) in enumerate(named_meshes, 1):
        vs = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in m.vertices)
        ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        safe = str(name).replace("&", "and").replace('"', "'").replace("<", "").replace(">", "")
        objs.append(f'<object id="{i}" name="{safe}" type="model"><mesh><vertices>{vs}</vertices>'
                    f'<triangles>{ts}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(items)}</build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)

def pack(items, gap=8.0):
    """Shelf-pack (name, mesh, margin[, extras]) onto as many plates as needed inside the EDGE margin.
    Meshes are dropped to the bed; margin = extra room per side (BRIM); extras = [(name, mesh)] that must
    travel with the mesh (colour bodies of the same part). Returns a list of plates of (name, mesh)."""
    usable = BED_XY - 2 * EDGE
    plates, cur, x, y, row = [], [], 0.0, 0.0, 0.0
    for it in sorted(items, key=lambda it: -(it[1].extents[1] + 2 * it[2])):
        name, m, mg = it[0], it[1], it[2]
        extras = it[3] if len(it) > 3 else []
        w, d = m.extents[0] + 2 * mg, m.extents[1] + 2 * mg
        if x + w > usable:
            x, y, row = 0.0, y + row + gap, 0.0
        if y + d > usable and cur:
            plates.append(cur); cur, x, y, row = [], 0.0, 0.0, 0.0
        shift = (EDGE + x + mg - m.bounds[0][0], EDGE + y + mg - m.bounds[0][1], -m.bounds[0][2])
        for nm, me in [(name, m), *extras]:
            mm = me.copy(); mm.apply_translation(shift); cur.append((nm, mm))
        x += w + gap; row = max(row, d)
    if cur:
        plates.append(cur)
    return plates

# =============================================================================
# 10. build_all — the pipeline used by every model's build.py
# =============================================================================
STEP_FACE_LIMIT = 6000          # mesh parts above this are not converted to (faceted) STEP

def _stage_default():
    for i, a in enumerate(sys.argv):
        if a.startswith("--stage="):
            return a.split("=", 1)[1]
        if a == "--stage" and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return os.environ.get("PRINTKIT_STAGE", "detail")

def _hex(color):
    return cq.Color(*[int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])

def _clash_volume(a, b, ma, mb):
    lo = np.maximum(ma.bounds[0], mb.bounds[0]); hi = np.minimum(ma.bounds[1], mb.bounds[1])
    if np.any(hi <= lo):
        return 0.0
    if not is_mesh(a) and not is_mesh(b):
        try:
            return float(_shape(a.intersect(b)).Volume())
        except Exception:
            return 0.0
    A, B = to_manifold(ma), to_manifold(mb)
    return float((A ^ B).volume()) if A is not None and B is not None else 0.0

def _joint_tests(joint_geo, parts_by_name, meshes, stage, out):
    """Cut a small test piece around each joint from both parts, so a joint can be test-printed in minutes."""
    pieces, seen = [], set()
    for n, (male, female, feat_mesh) in enumerate(joint_geo, 1):
        lo, hi = feat_mesh.bounds
        box = trimesh.creation.box(extents=(hi - lo) + 8.0); box.apply_translation((lo + hi) / 2)
        B = to_manifold(box); pair = []
        for pname in (male, female):
            Mp = to_manifold(meshes[pname])
            if Mp is None:
                break
            piece = from_manifold(Mp ^ B)
            if len(piece.faces) == 0 or abs(piece.volume) < 20:
                break
            p = parts_by_name[pname]; c = _part_geo(p, stage)
            piece.apply_transform(np.linalg.inv(place_matrix(p, stage)))       # back to the part's own frame
            piece.apply_translation(c["shift"])
            pair.append((f"jt{n}_{pname}", drop_to_bed(piece)))
        sig = tuple(round(abs(m.volume), 0) for _, m in pair)
        if len(pair) == 2 and sig not in seen:
            seen.add(sig); pieces += [(nm, m, 0.0) for nm, m in pair]
    if not pieces:
        return None
    write_3mf(f"{out}/joint_tests.3mf", pack(pieces)[0])
    return "joint_tests.3mf"

def build_all(model, parts, out="out", joints=(), explode=0.6, stage=None, joint_tests=True):
    """Build every Part from its components, then export STEP + STL per part (print pose), an assembly
    (assembled pose), one 3MF plate per filament, pictures, check.json and REPORT.md.
    joints = [(male_part, female_part, peg)] where peg is the male component's name, or a function
    returning just the peg in the male part's frame. stage = "shape" | "fit" | "detail" (default: everything)."""
    _need_cq()
    stage = stage or _stage_default(); stage_index(stage)
    os.makedirs(f"{out}/parts", exist_ok=True)
    report, assembled, amesh, flat, multicolour, notes, pictured = [], {}, {}, [], {}, [], {}
    assy = cq.Assembly(name=f"{model}_assembly" if any(p.name == model for p in parts) else model)
    by_name = {p.name: p for p in parts}
    if len(by_name) != len(parts):
        raise ValueError("two parts share a name; part names must be unique")

    for p in parts:
        c = _part_geo(p, stage)
        geo = moved(c["geo"], c["shift"])
        cad = not is_mesh(geo)
        m = as_mesh(geo)
        cbodies = [(comp, as_mesh(moved(g, c["shift"]))) for comp, g in c["colour"]]
        full = m
        if cbodies:
            MU = to_manifold(m)
            for _, cm in cbodies:
                MU = MU + to_manifold(cm)
            full = from_manifold(MU)
        m.export(f"{out}/parts/{p.name}.stl")
        if cad:
            cq.exporters.export(geo, f"{out}/parts/{p.name}.step")
        else:
            if len(m.faces) <= STEP_FACE_LIMIT:
                try:
                    cq.exporters.export(_wp(mesh_to_solid(m)), f"{out}/parts/{p.name}.step")
                except Exception as e:
                    notes.append(f"{p.name}: no STEP ({e}); use the STL")
            else:
                notes.append(f"{p.name}: organic mesh with {len(m.faces)} triangles, exported as STL only "
                             "(a STEP of it would be too heavy for Shapr3D)")
            if c["cad"] is not None:
                cq.exporters.export(moved(c["cad"], c["shift"]), f"{out}/parts/{p.name}_cad.step")
                notes.append(f"{p.name}: {p.name}_cad.step holds its exact CAD components (editable in Shapr3D); "
                             "the STL holds everything")
        for comp, cm in cbodies:
            cm.export(f"{out}/parts/{p.name}__{comp.name}.stl")
        a = placed(p, stage=stage); assembled[p.name] = a
        back = trimesh.transformations.translation_matrix(-np.array(c["shift"], dtype=float))
        am = m.copy(); am.apply_transform(place_matrix(p, stage) @ back); amesh[p.name] = am
        if not is_mesh(a):
            assy.add(a, name=p.name, color=_hex(p.color))
        elif len(am.faces) <= STEP_FACE_LIMIT:
            try:
                assy.add(_wp(mesh_to_solid(am)), name=p.name, color=_hex(p.color))
            except Exception:
                notes.append(f"{p.name}: left out of the assembly STEP (see the assembly 3MF)")
        else:
            notes.append(f"{p.name}: left out of the assembly STEP (see the assembly 3MF)")
        for comp, g in c["colour"]:
            ag = placed(p, g, stage)
            if not is_mesh(ag):
                assy.add(ag, name=f"{p.name}__{comp.name}", color=_hex(comp.color or "#ffffff"))
        if cbodies:                         # multi-colour part: its own file, loaded as ONE object with several parts
            layers = set()
            for _, cm in cbodies:
                layers |= set(range(int(cm.bounds[0][2] / LAYER + 0.5), int(math.ceil(cm.bounds[1][2] / LAYER - 0.01))))
            fn = f"multicolour_{p.name}.3mf"
            c0 = np.array([BED_XY / 2, BED_XY / 2, 0.0])
            write_3mf(f"{out}/{fn}", [(nm, moved(me, c0)) for nm, me in
                                      [(p.name, m)] + [(f"{p.name}__{comp.name}", cm) for comp, cm in cbodies]])
            multicolour[p.name] = {"file": fn, "qty": p.qty, "layers_with_colour": len(layers), "swaps": 2 * len(layers),
                                   "bodies": [{"body": p.name, "filament": p.material, "colour": p.color}] +
                                             [{"body": f"{p.name}__{comp.name}", "filament": comp.material or "second colour",
                                               "colour": comp.color} for comp, _ in cbodies]}
            if len(layers) > 30:
                c["issues"].append({"kind": "colour", "sev": "warn",
                                    "msg": f"colour bodies cross {len(layers)} layers, about {2 * len(layers)} filament swaps",
                                    "fix": "keep colour detail within 3-5 layers of one flat face (the bed face or the top face), "
                                           "or make it a separate part in its own colour"})
        else:
            for k in range(p.qty):
                flat.append((p.material, p.name + (f"_{k + 1}" if p.qty > 1 else ""), m, BRIM if p.brim else 0.0, []))
        r = part_report(p.name, full, p.material, p.brim, _shape(geo).isValid() if cad else None,
                        len(_wp(geo).solids().vals()) if cad else None, p.supports, p.accept, p.wall, c["issues"])
        r["qty"] = p.qty
        r["engine"] = "cadquery" if cad else "mesh"
        r["components"] = [{k: v for k, v in i.items() if k != "bounds"} for i in c["info"]]
        r["warnings"] = warnings_for(r)
        report.append(r)
        sig = (_mesh_sig(full), tuple(issue_text(i) for i in r["issues"]))
        if sig in pictured:
            r["same_as"] = pictured[sig]          # an identical part already has its picture
        else:
            pictured[sig] = p.name
            comp_meshes = [(nm, as_mesh(moved(g, c["shift"]))) for nm, g in c.get("geos", {}).items()] if p.components else None
            render_part(p.name, full, r, f"{out}/parts/{p.name}.png", p.color, comp_meshes)
    assy.export(f"{out}/{model}_assembly.step")
    cmesh = [(f"{p.name}__{comp.name}", as_mesh(placed(p, g, stage)), comp.color or "#ffffff")
             for p in parts for comp, g in _part_geo(p, stage)["colour"]]
    write_3mf(f"{out}/{model}_assembly.3mf", [(n, amesh[n]) for n in amesh] + [(n, m_) for n, m_, _ in cmesh])
    write_glb(f"{out}/{model}_assembly.glb", [(n, amesh[n], by_name[n].color) for n in amesh] + cmesh)

    names, clashes = list(assembled), []
    if stage == "shape":                     # sockets and holes are not cut yet, so overlaps here mean nothing
        notes.append("shape stage: clashes and joints are checked from the fit stage on")
    for i in range(len(names) if stage != "shape" else 0):
        for j in range(i + 1, len(names)):
            v = _clash_volume(assembled[names[i]], assembled[names[j]], amesh[names[i]], amesh[names[j]])
            if v > 0.5:
                clashes.append([names[i], names[j], round(v, 1)])

    joint_log, joint_geo = [], []
    for j in joints:
        male, female, feat = j[0], j[1], j[2]
        note = j[3] if len(j) > 3 else ""
        if stage == "shape":
            joint_log.append({"male": male, "female": female, "status": "skipped (stage shape)", "note": note}); continue
        if isinstance(feat, str):
            geos = _part_geo(by_name[male], stage).get("geos", {})
            if feat not in geos:
                known = [c.name for c in (by_name[male].components or [])]
                if feat in known:
                    joint_log.append({"male": male, "female": female, "status": f"skipped (stage {stage})", "note": note}); continue
                raise ValueError(f"joint {male} -> {female}: part {male} has no component '{feat}' (it has: {', '.join(known)})")
            fgeo = geos[feat]
        else:
            fgeo = feat()
        f = as_mesh(placed(by_name[male], fgeo, stage))
        lo, hi = amesh[female].bounds
        Mf, Mp = to_manifold(amesh[female]), to_manifold(f)
        env = trimesh.creation.box(extents=hi - lo); env.apply_translation((lo + hi) / 2)
        gap = clash = None
        inside = float(np.prod(np.clip(np.minimum(hi, f.bounds[1]) - np.maximum(lo, f.bounds[0]), 0, None)))
        if Mf is not None and Mp is not None:
            inside = float((Mp ^ to_manifold(env)).volume())
            clash = float((Mf ^ Mp).volume()); gap = float(Mf.min_gap(Mp, 5.0))
        need = min(20.0, 0.2 * abs(float(f.volume))) if f.is_watertight else 0.5
        if inside < max(need, 0.5):
            status = "NOT ENGAGED"
        elif clash is not None and clash > 0.5:
            status = "CLASH"
        elif gap is not None and gap > 1.0:
            status = "SLOPPY"
        else:
            status = "engaged"
        joint_log.append({"male": male, "female": female, "status": status, "engaged_mm3": round(inside, 1),
                          "gap_mm": None if gap is None else round(gap, 2),
                          "clash_mm3": None if clash is None else round(clash, 1), "note": note})
        joint_geo.append((male, female, f))

    plate_files = []
    for mat in sorted({x[0] for x in flat}):
        for k, plate in enumerate(pack([(n, m, mg, ex) for mm, n, m, mg, ex in flat if mm == mat]), 1):
            fn = f"{out}/plate_{mat.replace(' ', '_')}_{k}.3mf"
            write_3mf(fn, plate); plate_files.append(os.path.basename(fn))
    jt = _joint_tests(joint_geo, by_name, amesh, stage, out) if joint_tests and joint_geo else None

    meshes = [(n, amesh[n], by_name[n].color) for n in names] + cmesh
    render(meshes, f"{out}/preview_assembled.png", title=f"{model} - assembled ({stage} stage)")
    render(exploded(meshes, explode), f"{out}/preview_exploded.png", views=("iso", "back"),
           title=f"{model} - exploded")

    open_issues = sum(len(r["warnings"]) for r in report)
    summary = {"model": model, "printer": PRINTER, "nozzle": NOZZLE, "layer": LAYER, "stage": stage,
               "fit_per_side": FIT, "limits": {"wall_min": WALL_MIN, "feature_min": FEATURE_MIN, **LIMITS},
               "parts": report, "clashes": clashes, "joints": joint_log, "plates": plate_files,
               "joint_tests": jt, "multicolour": multicolour, "notes": notes, "open_issues": open_issues,
               "ok": not clashes and all(j["status"] == "engaged" or j["status"].startswith("skipped") for j in joint_log)
                     and open_issues == 0}
    json.dump(summary, open(f"{out}/check.json", "w"), indent=1)
    Path(f"{out}/REPORT.md").write_text(report_md(summary))
    print(report_md(summary, brief=True))
    return summary

def report_md(s, brief=False):
    """Plain-language build report with the print sheet. brief=True is the short version printed to the terminal."""
    L = [f"# {s['model']} - build report ({s['stage']} stage)", ""]
    L.append("**READY TO PRINT**" if s["ok"] else
             f"**NOT READY**: {s['open_issues']} open issue(s), {len(s['clashes'])} clash(es), "
             f"{sum(1 for j in s['joints'] if j['status'] not in ('engaged',) and not j['status'].startswith('skipped'))} joint problem(s)")
    if s["stage"] != "detail":
        L.append(f"(built up to the '{s['stage']}' stage only; later components are not in yet)")
    L += ["", "## Parts", "", "| part | qty | filament | size mm | g (solid) | bed contact mm2 | typical wall mm | brim | supports | open |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in s["parts"]:
        tk = (r.get("thickness_mm") or {}).get("typical")
        L.append(f"| {r['part']} | {r['qty']} | {r['material']} | {' x '.join(f'{v:g}' for v in r['size_mm'])} | "
                 f"{r['grams_PETG_100pct']} | {r.get('contact_mm2')} | {'20+' if tk == 20 else tk} | "
                 f"{'yes' if r['brim'] else '-'} | {'yes' if r['supports'] else '-'} | {len(r['warnings'])} |")
    opens = [(r["part"], i) for r in s["parts"] for i in r["issues"] if i["sev"] in ("fail", "warn") and "accepted" not in i]
    if opens:
        L += ["", "## Open issues (fix each one, or accept it on purpose with a reason)", ""]
        for part, i in opens:
            L.append(f"- **{part}** [{i['sev']}] {issue_text(i)}\n  - fix: {i['fix']}")
    for a, b, v in s["clashes"]:
        L.append(f"- **clash** {a} and {b} overlap by {v} mm3 when assembled: wrong pos/rot, or a joint drawn without clearance")
    bad = [j for j in s["joints"] if j["status"] not in ("engaged",) and not j["status"].startswith("skipped")]
    for j in bad:
        why = {"NOT ENGAGED": "the peg does not reach its socket (shared constant, anchor or rot is wrong)",
               "CLASH": "the peg overlaps the socket wall (clearance missing, or it is misaligned)",
               "SLOPPY": "the peg has more than 1 mm of play in its socket"}.get(j["status"], "")
        L.append(f"- **joint** {j['male']} -> {j['female']}: {j['status']} - {why}")
    if brief:
        L += ["", f"files: check.json, REPORT.md, preview_assembled.png, preview_exploded.png, parts/*.png, "
                   f"{', '.join(s['plates'] + [mc['file'] for mc in s['multicolour'].values()])}"]
        return "\n".join(L)
    acc = [(r["part"], i) for r in s["parts"] for i in r["issues"] if "accepted" in i]
    if acc:
        L += ["", "## Accepted on purpose", ""]
        L += [f"- **{part}** {issue_text(i)} - accepted: {i['accepted']}" for part, i in acc]
    notes_ = [(r["part"], i) for r in s["parts"] for i in r["issues"] if i["sev"] == "note"]
    if notes_ or s["notes"]:
        L += ["", "## Notes", ""] + [f"- **{part}** {issue_text(i)}" for part, i in notes_] + [f"- {n}" for n in s["notes"]]
    if any(r.get("components") for r in s["parts"]):
        L += ["", "## Components", "", "| part | component | does | made with | stage | size mm | meant mm | thinnest mm |", "|---|---|---|---|---|---|---|---|"]
        for r in s["parts"]:
            for c in r.get("components", []):
                if c.get("skipped"):
                    L.append(f"| {r['part']} | {c['name']} | {c['op']} | - | {c['stage']} | not built yet | | |"); continue
                L.append(f"| {r['part']} | {c['name']} | {c['op']} | {c['engine']} | {c['stage']} | "
                         f"{' x '.join(f'{v:g}' for v in c['size_mm'])} | {c.get('meant_mm', '')} | "
                         f"{c.get('thin_mm', '')} |")
    if s["joints"]:
        L += ["", "## Joints", "", "| peg part | socket part | status | gap mm | note |", "|---|---|---|---|---|"]
        L += [f"| {j['male']} | {j['female']} | {j['status']} | {j.get('gap_mm', '')} | {j.get('note', '')} |" for j in s["joints"]]
        if s.get("joint_tests"):
            L.append(f"\nTest-print `{s['joint_tests']}` first (a few minutes): it holds just the joints, cut out of the real parts.")
    L += ["", "## Print sheet", "",
          f"Printer {s['printer']}, {s['nozzle']} mm nozzle, layer height {s['layer']} mm (0.12 for small figures). "
          "Textured PEI plate; for PETG a thin layer of glue stick as a release layer. Stock filament profile. "
          "Walls 3 (4-5 for stressed parts). Precise wall ON for parts with joints. "
          "Do NOT auto-orient. X-Y hole/contour compensation 0, shrinkage 100 % (clearances are already in the model).", "",
          "| plate file | parts on it | brim on | supports on |", "|---|---|---|---|"]
    by = {r["part"]: r for r in s["parts"]}
    for pf in s["plates"]:
        mat = pf[len("plate_"):].rsplit("_", 1)[0].replace("_", " ")
        ps = [r for r in s["parts"] if r["material"] == mat and r["part"] not in s["multicolour"]]
        L.append(f"| {pf} | {', '.join(r['part'] + (' x' + str(r['qty']) if r['qty'] > 1 else '') for r in ps)} | "
                 f"{', '.join(r['part'] for r in ps if r['brim']) or 'none'} | "
                 f"{', '.join(r['part'] for r in ps if r['supports']) or 'none'} |")
    if any(r["supports"] for r in s["parts"]):
        L.append("\nSupports: tree(auto), threshold 30, top Z distance 0.2 mm, on those parts only (right-click the object > Support).")
    if s["multicolour"]:
        L += ["", "## Multi-colour parts (AMS)", "",
              "Each has its own file. Add it to the plate; when Bambu Studio asks \"Load these files as a single object with "
              "multiple parts?\" answer **Yes**. Then in the object list right-click each part > Change filament "
              "(or select it and press 1-4). Without an AMS, skip the colour bodies' filaments: it prints in one colour.", ""]
        for part, mc in s["multicolour"].items():
            L.append(f"- `{mc['file']}`" + (f" x{mc['qty']}" if mc["qty"] > 1 else "") + ": " +
                     ", ".join(f"{b['body']} = {b['filament']}" for b in mc["bodies"]) +
                     f". Colour on {mc['layers_with_colour']} layers, about {mc['swaps']} filament swaps.")
    dup = [(r["part"], r["same_as"]) for r in s["parts"] if r.get("same_as")]
    if dup:
        L += ["", "Identical parts share one picture: " + ", ".join(f"{a} = {b}" for a, b in dup) + "."]
    L += ["", "## Files", "", "- `plate_<filament>_N.3mf`: what you print", f"- `{s['model']}_assembly.step` / `.3mf` / `.glb`: the whole model, assembled (STEP for CAD, GLB for Blender)",
          "- other programs: `printkit handoff out --for fusion|autocad|blender|solidworks|...` gathers the right files with steps",
          "- `parts/NAME.step` + `.stl`: each part in print pose; `parts/NAME.png`: its print-pose picture with issues marked",
          "- `preview_assembled.png`, `preview_exploded.png`, `check.json`"]
    return "\n".join(L) + "\n"

# =============================================================================
# 11. File tools: merge, split, convert, edit
# =============================================================================
def _load_many(inputs, scale=1.0, split_bodies=False):
    items = []
    for f in inputs:
        for name, m in load_any(f, split_bodies=split_bodies):
            if scale != 1.0:
                m = m.copy(); m.apply_scale(scale)
            items.append((name, m))
    names = {}
    for i, (n, m) in enumerate(items):                       # make names unique
        if n in names:
            names[n] += 1; items[i] = (f"{n}_{names[n]}", m)
        else:
            names[n] = 1
    return items

def _overlaps(items, max_pairs=200):
    """Pairs of watertight bodies that actually intersect (volume, mm3)."""
    found, checked = [], 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (ni, mi), (nj, mj) = items[i], items[j]
            lo = np.maximum(mi.bounds[0], mj.bounds[0]); hi = np.minimum(mi.bounds[1], mj.bounds[1])
            if np.any(hi <= lo) or checked >= max_pairs:
                continue
            checked += 1
            if mi.is_watertight and mj.is_watertight:
                try:
                    v = trimesh.boolean.intersection([mi, mj], engine="manifold").volume
                except Exception:
                    v = None
                if v is None or v > 0.5:
                    found.append([ni, nj, None if v is None else round(float(v), 1)])
    return found

def write_glb(path, named_colored_meshes):
    """Coloured, named GLB for Blender, web viewers and game tools. glTF is metres and Y-up, so the model is
    converted from printkit's millimetres / Z-up and arrives upright and true to size."""
    sc = trimesh.Scene()
    back = np.linalg.inv(_Y_UP_TO_Z_UP)
    for it in named_colored_meshes:
        name, m = it[0], it[1].copy()
        m.apply_scale(0.001); m.apply_transform(back)
        col = (np.append(_rgb(it[2]), 1.0) * 255).astype(np.uint8) if len(it) > 2 and it[2] is not None else np.array([200, 200, 200, 255], np.uint8)
        m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile(col, (len(m.faces), 1)))
        sc.add_geometry(m, geom_name=str(name), node_name=str(name))
    sc.export(str(path))
    return path

def write_iges(path, shapes):
    _need_cq()
    from OCP.IGESControl import IGESControl_Writer
    w = IGESControl_Writer("MM", 1)             # 1 = solids as BREP
    for s in shapes:
        w.AddShape(_shape(s).wrapped)
    w.ComputeModel()
    if not w.Write(str(path)):
        raise SystemExit(f"could not write {path}")
    return path

def write_dxf(path, named_meshes):
    """2D drawing for AutoCAD and other 2D CAD: per object, its outline seen from above (layer NAME_OUTLINE) and
    what touches the bed (layer NAME_FOOTPRINT), in millimetres, as closed polylines."""
    import ezdxf
    doc = ezdxf.new("R2010"); doc.units = 4      # 4 = millimetres
    msp = doc.modelspace()
    for name, m in named_meshes:
        M = to_manifold(m)
        if M is None:
            continue
        z0 = float(m.bounds[0][2])
        for layer, cs, colour in ((f"{name}_OUTLINE", M.project(), 7), (f"{name}_FOOTPRINT", M.slice(z0 + LAYER / 2), 3)):
            doc.layers.add(layer, color=colour)
            for poly in cs.simplify(0.01).to_polygons():
                msp.add_lwpolyline([(float(x), float(y)) for x, y in poly], close=True, dxfattribs={"layer": layer})
    doc.saveas(str(path))
    return path

def _write_group(target, group, inputs=(), exact_step=False):
    """Write [(name, mesh)] to one file; the type follows the extension."""
    target = Path(target); ext = target.suffix.lower()
    if ext == ".3mf":
        write_3mf(target, group)
    elif ext in GLTF_EXT:
        write_glb(target, [(n, m, PALETTE[i % len(PALETTE)]) for i, (n, m) in enumerate(group)])
    elif ext == ".dxf":
        write_dxf(target, group)
    elif ext in (".iges", ".igs", ".brep", ".brp"):
        _need_cq()
        if inputs and all(Path(f).suffix.lower() in CAD_EXT for f in inputs):
            shapes = [_shape(read_cad(f)) for f in inputs]                 # exact geometry straight through
        else:
            shapes = [mesh_to_solid(m) for _, m in group]
        if ext in (".iges", ".igs"):
            write_iges(target, shapes)
        else:
            (shapes[0] if len(shapes) == 1 else cq.Compound.makeCompound(shapes)).exportBrep(str(target))
    elif ext in (".stl", ".obj", ".ply"):
        trimesh.util.concatenate([m for _, m in group]).export(target)
    elif ext in STEP_EXT:
        _need_cq()
        assy = cq.Assembly(name=f"{target.stem}_assembly")
        if exact_step:
            for f in inputs:                                   # exact solids, no meshing
                shp = read_cad(f); sol = shp.solids().vals()
                for i, s in enumerate(sol, 1):
                    assy.add(s, name=f"{Path(f).stem}_{i:02d}" if len(sol) > 1 else Path(f).stem)
        else:
            for n, m in group:
                assy.add(mesh_to_solid(m), name=n)
        assy.export(str(target))
    else:
        raise SystemExit(f"unsupported output type {ext}; use .3mf, .stl, .obj, .ply, .glb, .step, .iges, .brep or .dxf")

def merge(inputs, out, mode="keep", scale=1.0, orient=False, split_bodies=False, report=True):
    """Combine many files into one.
    mode 'keep'  : every input stays a separate object, at its original position (assembled layout).
    mode 'plate' : objects dropped flat and laid out side by side inside the P2S plate margins
                   (optionally auto-oriented for least overhang); spills onto extra plates if needed.
    mode 'union' : boolean-union everything into ONE watertight solid (overlaps are fused).
    Output type follows the extension: .3mf (separate objects, best for Bambu Studio), .stl/.obj (one
    file; separate bodies unless union), .step (one body per object, for Shapr3D)."""
    out = Path(out); ext = out.suffix.lower()
    items = _load_many(inputs, scale, split_bodies)
    if not items:
        raise SystemExit("nothing to merge")
    notes = []
    if mode == "plate":
        laid = []
        for n, m in items:
            m = drop_to_bed(m)
            if orient:
                tf, _ = best_pose(m)
                m = m.copy(); m.apply_transform(tf); m = drop_to_bed(m)
            laid.append((n, m, 0.0))
        plates = pack(laid)
        if len(plates) > 1:
            notes.append(f"parts need {len(plates)} plates; one file per plate written")
        groups = plates
    elif mode == "union":
        bad, fixed = [], []
        for n, m in items:
            mm = repair_mesh(m)
            (fixed if mm.is_watertight else bad).append((n, mm))
        if bad:
            raise SystemExit("union needs watertight meshes; these are not: " + ", ".join(n for n, _ in bad)
                             + "\n  try `printkit merge --mode keep` instead, or repair them first")
        u = trimesh.boolean.union([m for _, m in fixed], engine="manifold")
        groups = [[(out.stem, u)]]
    elif mode == "keep":
        groups = [items]
        ov = _overlaps(items)
        if ov:
            shown = "; ".join(f"{a} x {b}" for a, b, _ in ov[:4]) + (f"; +{len(ov) - 4} more" if len(ov) > 4 else "")
            notes.append(f"{len(ov)} overlapping pair(s): {shown}. Overlaps are kept as-is in keep mode. "
                         "If these are single parts exported in print position they now sit on top of each "
                         "other - use --mode plate to lay them out, or --mode union to fuse them.")
    else:
        raise SystemExit(f"unknown mode {mode}")

    written = []
    exact = (ext in STEP_EXT and mode == "keep" and scale == 1.0 and not split_bodies
             and all(Path(f).suffix.lower() in CAD_EXT for f in inputs))
    for gi, group in enumerate(groups, 1):
        target = out if len(groups) == 1 else out.with_name(f"{out.stem}_plate{gi}{out.suffix}")
        _write_group(target, group, inputs, exact)
        if ext in (".stl", ".obj", ".ply") and len(group) > 1:
            notes.append(f"{target.name}: {len(group)} bodies in one mesh file - Bambu Studio imports it as "
                         "one object; right-click > Split > To objects to separate them again")
        written.append(str(target))

    allm = [m for g in groups for _, m in g]
    total = trimesh.util.concatenate(allm)
    return {"mode": mode, "inputs": [str(f) for f in inputs], "objects": len(allm),
            "written": written, "overall_size_mm": [round(float(x), 1) for x in total.extents],
            "objects_detail": [part_report(n, m, layers=mode != "keep") for g in groups for n, m in g] if report else [],
            "notes": notes}

def split(path, outdir=None, fmt="stl"):
    """Break a file into connected bodies: one file each (stl/step) or one multi-object 3MF."""
    p = Path(path); outdir = Path(outdir or p.with_name(p.stem + "_split")); outdir.mkdir(parents=True, exist_ok=True)
    items = _load_many([p], split_bodies=True)
    written = []
    if fmt == "3mf":
        t = outdir / f"{p.stem}.3mf"; write_3mf(t, items); written.append(str(t))
    else:
        for n, m in items:
            t = outdir / f"{n}.{fmt}"
            if fmt in ("step", "stp"):
                _need_cq(); cq.exporters.export(cq.Workplane().add(mesh_to_solid(m)), str(t))
            else:
                m.export(t)
            written.append(str(t))
    return {"bodies": len(items), "written": written}

def convert(src, dst, max_faces=40000):
    """Convert between any formats printkit reads and writes. CAD -> CAD (STEP, IGES, BREP) stays exact.
    CAD -> mesh uses fine tessellation (round stays round). Mesh -> CAD sews triangles into solids with flat
    faces merged (editable in Fusion, Shapr3D, SolidWorks ...). Anything -> .dxf writes 2D outlines; -> .glb is for Blender."""
    src, dst = Path(src), Path(dst); ext = dst.suffix.lower()
    cad_in = src.suffix.lower() in CAD_EXT
    if ext in CAD_EXT and cad_in:
        _need_cq()
        if ext in STEP_EXT and src.suffix.lower() in STEP_EXT:
            shutil.copy(src, dst)
        elif ext in STEP_EXT:
            cq.exporters.export(read_cad(src), str(dst))
        else:
            _write_group(dst, [], [src])
        return {"written": [str(dst)]}
    items = _load_many([src])
    if ext in CAD_EXT:
        _need_cq()
        big = [n for n, m in items if len(m.faces) > max_faces]
        if big:
            raise SystemExit(f"{', '.join(big)} has more than {max_faces} triangles; conversion would be very "
                             "slow and give a huge file. Use --max-faces to override.")
        _write_group(dst, [(n, repair_mesh(m)) for n, m in items])
    else:
        _write_group(dst, items)
    return {"written": [str(dst)], "objects": len(items)}

def rebuild_solid(m, pitch=0.4, wall=None):
    """Turn ANY mesh (open skins, self-intersections, display models never meant for printing) into one clean
    closed solid: voxelise the surface, give thin skins a real wall, fill enclosed space, and re-skin it.
    pitch = voxel size in mm (detail smaller than this is lost); wall = minimum thickness given to bare skins."""
    try:
        from scipy import ndimage
        from skimage import measure
    except Exception:
        raise SystemExit("rebuild needs two extra packages:  pip install scikit-image scipy")
    wall = WALL_MIN if wall is None else wall
    n_max = float(np.max(m.extents)) / pitch
    if n_max > 700:
        raise SystemExit(f"pitch {pitch} mm gives a {n_max:.0f}-voxel grid; use a pitch of at least {np.max(m.extents) / 700:.2f} mm")
    vox = m.voxelized(pitch)
    grid = np.pad(vox.matrix, 3)
    grow = max(0, int(math.ceil((wall - pitch) / (2 * pitch))))
    if grow:
        grid = ndimage.binary_dilation(grid, iterations=grow)
    grid = ndimage.binary_fill_holes(grid)
    v, f, _, _ = measure.marching_cubes(grid.astype(np.float32), 0.5)
    out = trimesh.Trimesh(v - 3, f, process=True)
    out.apply_transform(vox.transform)
    trimesh.repair.fix_normals(out)
    trimesh.smoothing.filter_taubin(out, iterations=8)
    M = to_manifold(out)
    return from_manifold(M.simplify(pitch / 8)) if M is not None else out

AXES = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}

def edit(src, dst, scale=None, height=None, fit=None, rotate=(), mirror=None, flat_bottom=None, grow=None,
         smooth=None, simplify=None, repair=False, rebuild=None):
    """Change a mesh file without a CAD program. Steps run in this order: repair, scale (factor / to a
    height / to fit inside a size), rotate, mirror, rebuild (re-make it as one clean solid at `rebuild` mm voxels),
    smooth, grow (thicken every surface outward by `grow` mm), flat_bottom (slice off the lowest `flat_bottom` mm
    so it sits flat), simplify. The result is dropped onto the bed."""
    out, log = [], []
    for name, m in _load_many([src]):
        size0 = [round(float(x), 1) for x in m.extents]
        if repair:
            m = repair_mesh(m); log.append(f"{name}: repaired -> watertight {m.is_watertight}")
        f = scale or (height / m.extents[2] if height else None) or (fit / max(m.extents) if fit else None)
        if f:
            m = m.copy(); m.apply_scale(float(f)); log.append(f"{name}: scaled x{f:.3f}")
        for ax, deg in rotate:
            m = turned(m, AXES[ax.lower()], float(deg)); log.append(f"{name}: rotated {deg} about {ax}")
        if mirror:
            s = np.ones(3); s[list("xyz").index(mirror.lower())] = -1
            m = m.copy(); m.apply_scale(s); m.invert(); log.append(f"{name}: mirrored in {mirror}")
        if rebuild:
            before = len(m.faces); m = rebuild_solid(m, float(rebuild))
            log.append(f"{name}: rebuilt as one solid at {rebuild} mm voxels ({before} -> {len(m.faces)} triangles, watertight {m.is_watertight})")
        if smooth:
            m = m.copy(); trimesh.smoothing.filter_taubin(m, iterations=int(smooth)); log.append(f"{name}: smoothed x{smooth}")
        if grow:
            m = m.copy(); m.vertices = m.vertices + m.vertex_normals * float(grow)
            log.append(f"{name}: every surface moved out {grow} mm (thin features are {2 * float(grow):g} mm thicker)")
        m = drop_to_bed(m)
        if flat_bottom:
            m = drop_to_bed(trim_below(m, float(flat_bottom))); log.append(f"{name}: lowest {flat_bottom} mm sliced off flat")
        if simplify:
            M = to_manifold(m)
            if M is not None:
                before = len(m.faces); m = from_manifold(M.simplify(float(simplify)))
                log.append(f"{name}: simplified {before} -> {len(m.faces)} triangles")
        log.append(f"{name}: {size0} -> {[round(float(x), 1) for x in m.extents]} mm")
        out.append((name, clean_mesh(m)))
    _write_group(dst, out)
    return {"written": [str(dst)], "log": log, "items": out}

# ---- handing a built model to another program --------------------------------
_CAD_STEPS = ("Every part is a separate, named solid body. There is no feature history (no program reads another's), so edit "
              "with direct modelling: push/pull faces, move faces, fillet, cut. Export the changed body back as STEP.")
SOFTWARE = {
    "fusion": {"name": "Autodesk Fusion (Fusion 360)", "formats": ("step", "stl"), "steps": [
        "File > Open > Open from my computer > MODEL_assembly.step (or drag it into the Data Panel). Each part becomes a component.",
        _CAD_STEPS,
        "Mesh-only parts (organic shapes) come as STL: Insert > Insert Mesh, units millimetres. To cut or join them, Mesh > Modify > Convert Mesh.",
        "Send a changed part back: right-click the body or component > Save As Mesh (3MF or STL, refinement High), or File > Export > STEP (best).",
        "Units: millimetres. Fusion's default 'up' may be Y: Preferences > General > Default modeling orientation > Z up."]},
    "autocad": {"name": "Autodesk AutoCAD", "formats": ("step", "iges", "dxf"), "steps": [
        "Type IMPORT and pick MODEL_assembly.step (or the .iges). Parts arrive as 3D solids. AutoCAD cannot import STL, OBJ or 3MF.",
        "Set units first: UNITS > Insertion scale > Millimeters.",
        "drawings/*.dxf are 2D outlines in millimetres: NAME_OUTLINE = seen from above, NAME_FOOTPRINT = what touches the bed. Use them for drawings or laser cutting.",
        "AutoCAD LT has no 3D import: use the DXF files only.",
        "Send work back: solids with EXPORT > IGES (printkit reads .iges), or STLOUT for a mesh; 2D profiles as DXF (closed polylines, millimetres), which printkit extrudes with profile('file.dxf', height)."]},
    "blender": {"name": "Blender", "formats": ("glb", "stl"), "steps": [
        "File > Import > glTF 2.0 > MODEL_assembly.glb. Parts arrive named, coloured, upright and true to size (glTF is metres: a 100 mm part is 0.1 m).",
        "To work in millimetres: Scene properties > Units > Unit Scale 0.001, Length Millimeters.",
        "Blender cannot open STEP. Single parts are in parts/ as STL (File > Import > STL; they are in millimetres, so set Scale 0.001 on import if your scene is in metres).",
        "Send work back: select the object, File > Export > STL (Selection Only, Apply Modifiers), or just send the .blend. Then run printkit check on it: Blender models are often open or non-manifold (3D Print Toolbox add-on > Check All shows the same faults)."]},
    "shapr3d": {"name": "Shapr3D", "formats": ("step", "stl"), "steps": [
        "Insert > File (or File > Import; iPad: More > Import) > MODEL_assembly.step. Each part is a body in the Items Manager.",
        _CAD_STEPS, "Meshes cannot be edited precisely; printkit convert part.stl part.step makes them selectable solids."]},
    "solidworks": {"name": "SolidWorks", "formats": ("step", "iges", "stl"), "steps": [
        "File > Open > MODEL_assembly.step (file type STEP). It opens as an assembly or multibody part; run Import Diagnostics if asked.",
        _CAD_STEPS, "Save a changed part as STEP AP214, or STL with Fine resolution, units millimetres."]},
    "onshape": {"name": "Onshape", "formats": ("step", "stl"), "steps": [
        "Create > Import > MODEL_assembly.step. Choose 'Import to a single document'; parts land in a Part Studio.",
        _CAD_STEPS, "Right-click a part > Export > STEP (or STL, millimetres, Fine)."]},
    "freecad": {"name": "FreeCAD", "formats": ("step", "brep", "stl"), "steps": [
        "File > Import > MODEL_assembly.step. FreeCAD uses the same geometry kernel as printkit, so STEP and BREP come in exactly.",
        _CAD_STEPS, "Export a selected body with File > Export > STEP."]},
    "inventor": {"name": "Autodesk Inventor", "formats": ("step", "iges"), "steps": [
        "File > Open > MODEL_assembly.step, option 'Convert Model'. It becomes an assembly of parts.", _CAD_STEPS]},
    "rhino": {"name": "Rhino", "formats": ("step", "iges", "stl"), "steps": [
        "File > Import > MODEL_assembly.step. Parts arrive as closed polysurfaces. Units millimetres.", _CAD_STEPS]},
    "tinkercad": {"name": "Tinkercad", "formats": ("stl",), "steps": [
        "Import > choose a file from parts/ (STL, up to 25 MB), units mm, scale 100 %. Tinkercad reads STL, OBJ and SVG only, one part at a time.",
        "Each import is a single shape you can group with others or turn into a hole. Export > STL to send it back."]},
    "sketchup": {"name": "SketchUp", "formats": ("stl", "obj"), "steps": [
        "File > Import > STL (units millimetres). The web version and older desktop versions need the STL extension.",
        "Before sending a model back, make every group a 'Solid' (Entity Info says Solid Group), then export STL in millimetres."]},
    "bambu": {"name": "Bambu Studio", "formats": ("3mf", "step"), "steps": [
        "File > Import > plate_*.3mf. Accept 'load geometry only'. Single object with multiple parts: No for plates, Yes for multicolour_*.3mf.",
        "No auto-orient. Settings are on the print sheet in REPORT.md."]},
    "orca": {"name": "OrcaSlicer", "formats": ("3mf", "step"), "steps": [
        "File > Import > plate_*.3mf (or drag it in). It loads as geometry; choose your printer, filament and process.",
        "STEP files can be imported directly; keep the default mesh quality or lower the deflection values for rounder curves.",
        "No auto-orient. Leave X-Y hole and contour compensation at 0 (clearances are in the model)."]},
    "prusa": {"name": "PrusaSlicer", "formats": ("3mf", "step"), "steps": [
        "File > Import > Import STL/3MF/STEP/OBJ > plate_*.3mf. Objects arrive separate and named.",
        "Multi-colour parts: import multicolour_*.3mf and answer Yes to 'multi-part object', then set an extruder per part.",
        "No auto-orient. X-Y size compensation 0. The bed is 250 x 210 on MK4/MK3: use the single parts in parts/ if a plate does not fit."]},
    "cura": {"name": "UltiMaker Cura", "formats": ("3mf", "stl"), "steps": [
        "File > Open File(s) > plate_*.3mf, 'Open as models'. Cura does not read STEP without a plugin; use the 3MF or parts/*.stl.",
        "Turn off 'Automatically drop models to the build plate' only if parts move; do not rotate them. Horizontal expansion 0."]},
}
SOFTWARE_ALIASES = {"fusion360": "fusion", "fusion 360": "fusion", "f360": "fusion", "autodesk fusion": "fusion", "acad": "autocad",
                    "autocad lt": "autocad", "shapr": "shapr3d", "sw": "solidworks", "bambu studio": "bambu", "bambustudio": "bambu",
                    "orcaslicer": "orca", "prusaslicer": "prusa", "ultimaker cura": "cura"}

def handoff(out_dir, software, dest=None):
    """Gather a built model (a project's out/ folder) for another program: the right file formats for it, plus
    HOW_TO_OPEN.txt with the steps and the things that usually go wrong. Returns the folder."""
    key = SOFTWARE_ALIASES.get(software.lower().strip(), software.lower().strip())
    if key not in SOFTWARE:
        raise SystemExit(f"unknown program '{software}'; choose from: {', '.join(SOFTWARE)}")
    info = SOFTWARE[key]; out_dir = Path(out_dir)
    summary = json.loads((out_dir / "check.json").read_text()) if (out_dir / "check.json").is_file() else None
    if summary is None:
        raise SystemExit(f"{out_dir} has no check.json; point this at a project's out/ folder (run build.py first)")
    model = summary["model"]
    dest = Path(dest or out_dir.parent / f"for_{key}"); (dest / "parts").mkdir(parents=True, exist_ok=True)
    fm = info["formats"]; copied = []

    def take(src, sub=""):
        if Path(src).is_file():
            shutil.copy(src, dest / sub / Path(src).name); copied.append(f"{sub + '/' if sub else ''}{Path(src).name}")

    steps_ = sorted((out_dir / "parts").glob("*.step")); stls = sorted((out_dir / "parts").glob("*.stl"))
    has_step = {s.stem for s in steps_}
    if "step" in fm:
        take(out_dir / f"{model}_assembly.step")
        for s in steps_:
            take(s, "parts")
        for s in stls:                              # organic parts have no STEP: give their mesh
            if s.stem not in has_step and "__" not in s.stem and (key not in ("bambu", "orca", "prusa")):
                take(s, "parts")
    if "3mf" in fm:
        for f in sorted(out_dir.glob("plate_*.3mf")) + sorted(out_dir.glob("multicolour_*.3mf")) + [out_dir / "joint_tests.3mf"]:
            take(f)
    if "glb" in fm:
        take(out_dir / f"{model}_assembly.glb")
    if "stl" in fm and "step" not in fm or key == "blender":
        for s in stls:
            take(s, "parts")
    if "obj" in fm:
        for s in stls:
            trimesh.load(str(s), force="mesh").export(dest / "parts" / (s.stem + ".obj")); copied.append(f"parts/{s.stem}.obj")
    if "iges" in fm:
        for s in steps_:
            convert(s, dest / "parts" / (s.stem + ".iges")); copied.append(f"parts/{s.stem}.iges")
    if "brep" in fm:
        for s in steps_:
            convert(s, dest / "parts" / (s.stem + ".brep")); copied.append(f"parts/{s.stem}.brep")
    if "dxf" in fm:
        (dest / "drawings").mkdir(exist_ok=True)
        for s in stls:
            if "__" not in s.stem:
                write_dxf(dest / "drawings" / (s.stem + ".dxf"), [(s.stem, trimesh.load(str(s), force="mesh"))])
                copied.append(f"drawings/{s.stem}.dxf")
    text = [f"{model} for {info['name']}", "=" * 60, "", "All files are in millimetres, Z up (the .glb follows glTF: metres, Y up).",
            "Parts in parts/ are in PRINT pose (flat face on Z = 0); the assembly file shows them put together.", "", "Steps", "-----"]
    text += [f"{i}. {s.replace('MODEL', model)}" for i, s in enumerate(info["steps"], 1)]
    text += ["", "Bringing a changed part back into the model", "-" * 44,
             "Export it in print pose as STEP (best) or STL, then in build.py use it as a component:",
             '    Component("body", load("changed_part.step"))', "and rebuild, so clashes, joints and print checks run against the changed part.",
             "", "Files", "-----"] + [f"  {c}" for c in copied]
    (dest / "HOW_TO_OPEN.txt").write_text("\n".join(text) + "\n")
    return {"folder": str(dest), "program": info["name"], "files": copied}

# =============================================================================
# 12. Test prints: the fit coupon and the detail coupon
# =============================================================================
def fit_coupon(out="fit_coupon", pin_d=6.0, material="PETG"):
    """One ~15 min plate: a block with a vertical hole per fit class (notch count = class number,
    1 = interference ... 6 = loose), a bar with the same holes lying flat, and two D-profile pins."""
    _need_cq()
    os.makedirs(out, exist_ok=True)
    classes = list(FIT)
    pitch, h = pin_d + 6, 8.0
    w = pitch * len(classes) + 4
    blk = cq.Workplane("XY").box(w, 16, h, centered=(True, True, False)).faces("<Z").chamfer(FOOT_CHAMFER)
    bar = cq.Workplane("XY").box(w, 12, pin_d + 6, centered=(True, True, False)).faces("<Z").chamfer(FOOT_CHAMFER)
    for i, c in enumerate(classes):
        x = -w / 2 + 2 + pitch * (i + 0.5)
        blk = blk.cut(cq.Workplane("XY").center(x, 0).circle(hole_d(pin_d, c, material) / 2).extrude(h))
        bar = bar.cut(cq.Workplane("XZ").center(x, (pin_d + 6) / 2)
                      .circle(hole_d(pin_d, c, material, horizontal=True) / 2).extrude(10, both=True))
        for k in range(i + 1):
            blk = blk.cut(cq.Workplane("XY").box(0.6, 1.2, h, centered=(True, False, False))
                          .translate((x - 2.5 + k * 1.0, -8, 0)))
            bar = bar.cut(cq.Workplane("XY").box(0.6, 1.2, pin_d + 6, centered=(True, False, False))
                          .translate((x - 2.5 + k * 1.0, -6, 0)))
    pin_len = 24
    pin = (cq.Workplane("YZ").circle(pin_d / 2).extrude(pin_len).translate((-pin_len / 2, 0, 0))
           .faces("<X or >X").chamfer(ENTRY_CHAMFER)                  # chamfer the round ends first,
           .cut(cq.Workplane("XY").box(pin_len + 2, 10, 10)             # then cut the flat ("D") face
                .translate((0, 0, -5 - pin_d / 2 + 0.4))))
    items = [("coupon_vertical_holes", to_mesh(on_bed(blk)), 0.0),
             ("coupon_horizontal_holes", to_mesh(on_bed(bar)), 0.0),
             ("test_pin_1", to_mesh(on_bed(pin)), 0.0), ("test_pin_2", to_mesh(on_bed(pin)), 0.0)]
    write_3mf(f"{out}/fit_coupon.3mf", pack(items)[0])
    table = {c: {"notches": i + 1, "vertical_hole_d": hole_d(pin_d, c, material),
                 "horizontal_hole_d": hole_d(pin_d, c, material, True)} for i, c in enumerate(classes)}
    json.dump({"pin_d": pin_d, "material": material, "holes": table}, open(f"{out}/fit_coupon.json", "w"), indent=1)
    return table

DETAIL_COUPON = {
    "fins": [0.4, 0.6, 0.8, 1.0, 1.2, 1.6],           # wall thickness, 10 mm tall
    "pins": [1.0, 1.5, 2.0, 3.0],                     # pin diameter, 8 mm tall
    "overhangs": [45, 55, 65, 75],                    # degrees from vertical
    "bridges": [10, 20, 30, 40],                      # span, mm
    "gaps": [0.2, 0.3, 0.4, 0.5, 0.6],                # slot width
    "reliefs": [0.2, 0.4, 0.6],                       # raised and sunk step height
}

def detail_coupon(out="detail_coupon"):
    """One ~30 min plate that shows what THIS printer and filament can really do: thin fins, small pins,
    overhang angles, bridge spans, narrow gaps and low relief. Each row runs small -> large, left to right.
    Read off the smallest good one in each row and save it with `printkit limits --set ...`."""
    _need_cq()
    os.makedirs(out, exist_ok=True)
    D = DETAIL_COUPON

    def plate(w, d, h=2.0):
        return cq.Workplane("XY").box(w, d, h, centered=(False, True, False)).faces("<Z").chamfer(FOOT_CHAMFER)

    fins = plate(len(D["fins"]) * 9 + 3, 12)
    for i, t in enumerate(D["fins"]):
        fins = fins.union(cq.Workplane("XY").box(t, 9, 10.2, centered=(True, True, False)).translate((6 + i * 9, 0, 1.8)))
    pins = plate(len(D["pins"]) * 9 + 3, 10)
    for i, dd in enumerate(D["pins"]):
        pins = pins.union(_cyl(dd, 8.2, 1.8).translate((6 + i * 9, 0, 0)))
    over = plate(len(D["overhangs"]) * 16 + 4, 12)
    for i, a in enumerate(D["overhangs"]):
        arm = (cq.Workplane("XY").box(2.4, 8, 16, centered=(True, True, False))
               .rotate((0, 0, 0), (0, 1, 0), a).translate((5 + i * 16, 0, 1.5)))
        over = over.union(arm)
    over = over.intersect(cq.Workplane("XY").box(400, 40, 40, centered=(True, True, False)))
    xs, x = [0.0], 0.0
    for sp in D["bridges"]:
        x += 4 + sp; xs.append(x)
    bridge = plate(x + 4, 8)
    for px_ in xs:
        bridge = bridge.union(cq.Workplane("XY").box(4, 8, 8.2, centered=(False, True, False)).translate((px_, 0, 1.8)))
    bridge = bridge.union(cq.Workplane("XY").box(x + 4, 8, 1.6, centered=(False, True, False)).translate((0, 0, 10)))
    gaps = cq.Workplane("XY").box(len(D["gaps"]) * 8 + 6, 10, 6, centered=(False, True, False)).faces("<Z").chamfer(FOOT_CHAMFER)
    for i, g in enumerate(D["gaps"]):
        gaps = gaps.cut(cq.Workplane("XY").box(g, 7, 6, centered=(True, True, False)).translate((7 + i * 8, 0, 1.2)))
    rel = plate(len(D["reliefs"]) * 14 + 4, 20, 2.4)
    for i, r in enumerate(D["reliefs"]):
        rel = rel.union(cq.Workplane("XY").box(8, 6, r + 0.2, centered=(True, True, False)).translate((9 + i * 14, 5, 2.2)))
        rel = rel.cut(cq.Workplane("XY").box(8, 6, r + 0.1, centered=(True, True, False)).translate((9 + i * 14, -5, 2.4 - r)))
    items = [(n, to_mesh(on_bed(s)), 0.0) for n, s in (("detail_fins", fins), ("detail_pins", pins), ("detail_overhangs", over),
                                                        ("detail_bridges", bridge), ("detail_gaps", gaps), ("detail_reliefs", rel))]
    write_3mf(f"{out}/detail_coupon.3mf", pack(items)[0])
    render([(n, m, PALETTE[i % len(PALETTE)]) for i, (n, m) in enumerate(pack(items)[0])], f"{out}/detail_coupon.png",
           views=("iso", "front"), title="detail coupon: each row runs small -> large, left to right")
    guide = {"fins (wall thickness, mm)": [D["fins"], "smallest that stands straight and does not flex away -> wall_min; smallest that printed at all -> feature_min"],
             "pins (diameter, mm)": [D["pins"], "smallest that survives a push -> thinnest round detail to use"],
             "overhangs (degrees from vertical)": [D["overhangs"], "steepest with a clean underside -> overhang_deg"],
             "bridges (span, mm)": [D["bridges"], "longest that does not sag -> bridge_max"],
             "gaps (slot width, mm)": [D["gaps"], "narrowest still open -> slot_min"],
             "reliefs (step height, mm; raised row and sunk row)": [D["reliefs"], "lowest you can clearly see -> relief_min"]}
    json.dump(guide, open(f"{out}/detail_coupon.json", "w"), indent=1)
    return guide

# =============================================================================
# 13. Project template
# =============================================================================
TEMPLATE = '''"""{name} - multi-part model for the Bambu Lab P2S.

Run:   python build.py                      everything
       python build.py --stage shape        only the main masses (show this to the user first)
       python build.py --stage fit          masses + joints and holes
Then read out/REPORT.md and LOOK at out/preview_assembled.png and out/parts/*.png.

Keep the file in this order:
  1. SPEC        the numbers agreed with the user: sizes, wall, detail size
  2. SHARED      every joint size and position, defined ONCE and used by both halves
  3. COMPONENTS  one small function per component (a body, a peg, a groove, a badge ...)
  4. PARTS       each part = a list of Components, modelled in PRINT orientation (flat face on Z = 0)
  5. JOINTS      which peg component of which part goes into which other part
"""
import cadquery as cq
from printkit import (Part, Component, build_all, hole_d, slot_w, socket_depth, clearance, z_gap,
                      peg, socket, rounded_box, soften, foot_chamfer, rib, gusset, boss, dome, tube,
                      panel_line, slot, grille, emboss, engrave, inlay, teardrop, m3_insert, magnet_pocket,
                      ring_pattern, row_pattern, scad, blend, load, profile,
                      FOOT_CHAMFER, ENTRY_CHAMFER, GAP_MIN, WALL_MIN, FEATURE_MIN, SINK)

MAT = "PETG Basic"

# ---- 1. SPEC (agreed with the user) ------------------------------------------
BASE_W, BASE_D, BASE_H = 50, 40, 20
CAP_H = 12
LINE_W, LINE_DEPTH = 0.8, 0.4        # engraved lines: wide enough to stay open, 2 layers deep
TEXT_DEPTH = 0.6

# ---- 2. SHARED (each joint defined once) -------------------------------------
PEG_D, PEG_L = 6.0, 8.0              # peg on the cap, socket in the base


# ---- 3. COMPONENTS -----------------------------------------------------------
def base_body():                     # prints upright, flat bottom on the bed
    return rounded_box(BASE_W, BASE_D, BASE_H, r=4, top_r=1.5)


def cap_body():                      # prints upside down: its visible top is the face on the bed
    return rounded_box(BASE_W - 10, BASE_D - 10, CAP_H, r=3)


# ---- 4. PARTS ----------------------------------------------------------------
parts = [
    # anchor="origin": the part's own modelling origin (here: centre of its bed face) lands on pos
    Part("01_base", material=MAT, color="#3b6fd6", pos=(0, 0, 0), anchor="origin", components=[
        Component("body", base_body),
        Component("socket", lambda: socket(PEG_D, PEG_L, "snug", MAT), "cut", at=(0, 0, BASE_H), stage="fit"),
        Component("seam", lambda: panel_line([(-18, 0), (18, 0)], LINE_W, LINE_DEPTH), "cut",
                  at=(0, -17.2, BASE_H), stage="detail", t=LINE_DEPTH),
    ]),
    # the cap is flipped over (180 deg about X) and seated on top of the base
    Part("02_cap", material=MAT, color="#e8b33a", pos=(0, 0, BASE_H + CAP_H), rot=[((1, 0, 0), 180)],
         anchor="origin", components=[
        Component("body", cap_body),
        Component("peg", lambda: peg(PEG_D, PEG_L), at=(0, 0, CAP_H), stage="fit"),
        # detail on a bed face must be SUNK, never raised; rot flips the cutter to open downward
        Component("label", lambda: engrave("P2S", 8, TEXT_DEPTH), "cut", rot=[((1, 0, 0), 180)],
                  stage="detail", t=TEXT_DEPTH),
    ]),
]

# ---- 5. JOINTS: (peg part, socket part, name of the peg component) -----------
joints = [("02_cap", "01_base", "peg", "snug")]

if __name__ == "__main__":
    build_all("{name}", parts, out="out", joints=joints)
'''

def new_project(name, folder=None):
    d = Path(folder or name).resolve(); d.mkdir(parents=True, exist_ok=False)
    (d / "build.py").write_text(TEMPLATE.replace("{name}", name))
    here = Path(__file__).resolve().parent
    shutil.copy(Path(__file__).resolve(), d / "printkit.py")      # project carries its own toolkit copy
    for extra in ("blenderkit.py", "scad2stl.mjs"):
        src = _find_up(extra, [here, Path.cwd()])
        if src:
            shutil.copy(src, d / extra)
    cfg = Path.cwd() / CONFIG_NAME
    if cfg.is_file():
        shutil.copy(cfg, d / CONFIG_NAME)
    return d

# =============================================================================
# 14. Command line
# =============================================================================
def _print_json(obj):
    print(json.dumps(obj, indent=1))

def _cmd_merge(a):
    s = merge(a.files, a.output, a.mode, a.scale, a.orient, a.split_bodies)
    print(f"merged {len(a.files)} file(s), {s['objects']} object(s) -> {', '.join(s['written'])}")
    print(f"overall size: {s['overall_size_mm']} mm")
    for r in s["objects_detail"]:
        for w in warnings_for(r, orientation=a.mode != "keep"):
            print(f"  ! {r['part']}: {w}")
    for n in s["notes"]:
        print("  note: " + n)
    if a.json:
        _print_json(s)

def _cmd_check(a):
    bad, shots = 0, []
    for f in a.files:
        for name, m in load_any(f, split_bodies=a.split_bodies):
            m = drop_to_bed(m)
            r = part_report(name, m, brim=a.brim, supports=a.supports)
            ws = warnings_for(r)
            if a.orient:
                tf, ov = best_pose(m)
                if ov < r["overhang_mm2_over45"] - 20:
                    ws.append(f"a different resting face cuts overhang to {ov:.0f} mm2 "
                              "(run `printkit merge --mode plate --orient` to apply it)")
            bad += bool(ws)
            tk = (r.get("thickness_mm") or {}).get("typical")
            print(f"{name}: {r['size_mm']} mm, {r['grams_PETG_100pct']} g max, bed contact {r.get('contact_mm2')} mm2, "
                  f"typical wall {'20+' if tk == 20 else tk} mm -> {'OK' if not ws else 'CHECK'}")
            for i in r["issues"]:
                if i["sev"] in ("fail", "warn") and "accepted" not in i:
                    print(f"   ! [{i['sev']}] {issue_text(i)}\n       fix: {i['fix']}")
                elif i["sev"] == "note":
                    print(f"   - note: {issue_text(i)}")
            for w in ws[len(warnings_for(r)):]:
                print("   ! " + w)
            if a.map:
                t = Path(a.map)
                t = t if len(a.files) == 1 and not a.split_bodies else t.with_name(f"{t.stem}_{name}{t.suffix}")
                render_part(name, m, r, str(t)); shots.append(str(t))
            if a.json:
                _print_json(r)
    if shots:
        print("issue map: " + ", ".join(shots))
    return 1 if bad and a.strict else 0

def _cmd_preview(a):
    items = _load_many(a.files)
    cm = [(n, m, PALETTE[i % len(PALETTE)]) for i, (n, m) in enumerate(items)]
    render(exploded(cm) if a.exploded else cm, a.output)
    print(f"wrote {a.output}")

def _cmd_fit(a):
    if a.set:
        for kv in a.set:
            k, v = kv.split("=")
            if k.upper() == "HORIZONTAL":
                globals()["HORIZONTAL_ADJ"] = float(v)
            elif k.upper() in MATERIAL_ADJ:
                MATERIAL_ADJ[k.upper()] = float(v)
            elif k in FIT:
                FIT[k] = float(v)
            else:
                raise SystemExit(f"unknown key {k}; use a fit class, a material, or HORIZONTAL")
        p = save_config(a.global_)
        print(f"saved to {p}")
    if a.pin is not None and a.fit:
        c = clearance(a.fit, a.material, a.horizontal)
        print(f"{a.fit} fit, {a.material}, {'horizontal' if a.horizontal else 'vertical'} hole: "
              f"{c} mm per side -> draw the hole at {hole_d(a.pin, a.fit, a.material, a.horizontal)} mm "
              f"for a {a.pin} mm pin (socket depth = peg length + {DEPTH_MARGIN})")
        return
    pin = a.pin or 6.0
    print(f"per-side clearances ({a.material}); holes for a {pin} mm pin:")
    print(f"  {'class':<13}{'per side':>9}{'vertical':>10}{'horizontal':>12}")
    for k in FIT:
        print(f"  {k:<13}{clearance(k, a.material):>9.2f}{hole_d(pin, k, a.material):>10.2f}"
              f"{hole_d(pin, k, a.material, True):>12.2f}")

def _cmd_limits(a):
    global WALL_MIN, FEATURE_MIN
    if a.set:
        for kv in a.set:
            k, v = kv.split("=")
            if k in ("wall_min", "feature_min"):
                _TUNED[k] = float(v)
            elif k == "bed_xy":
                set_bed(xy=float(v))
            elif k == "bed_z":
                set_bed(z=float(v))
            elif k in LIMITS:
                LIMITS[k] = float(v)
            else:
                raise SystemExit(f"unknown limit {k}; choose from wall_min, feature_min, bed_xy, bed_z, {', '.join(LIMITS)}")
        WALL_MIN, FEATURE_MIN = _TUNED.get("wall_min", WALL_MIN), _TUNED.get("feature_min", FEATURE_MIN)
        print(f"saved to {save_config(a.global_)}")
    print(f"print limits ({NOZZLE} mm nozzle, {LAYER} mm layers):")
    for k, v in {"wall_min": WALL_MIN, "feature_min": FEATURE_MIN, **LIMITS, "bed_xy": BED_XY, "bed_z": BED_Z}.items():
        print(f"  {k:<16}{v:g}")

def engines():
    s, b = scad_runner(), blender_runner()
    return {"cadquery": cq is not None,
            "openscad": f"{s[0]}: {s[1]}" if s else "not set up (npm install openscad-wasm-prebuilt, with scad2stl.mjs next to printkit.py)",
            "blender": f"{b[0]}: {b[1]}" if b else "not set up (pip install bpy - only when a model needs organic shapes)"}

def _cmd_info(a):
    _print_json({"version": __version__, "printer": PRINTER, "build_volume_mm": [BED_XY, BED_XY, BED_Z],
                 "max_part_mm": [PART_MAX_XY, PART_MAX_XY, PART_MAX_Z], "edge_margin_mm": EDGE,
                 "nozzle": NOZZLE, "layer": LAYER, "line": LINE, "wall_min": WALL_MIN,
                 "feature_min": FEATURE_MIN, "limits": LIMITS, "fit_per_side": FIT, "material_adj": MATERIAL_ADJ,
                 "horizontal_adj": HORIZONTAL_ADJ, "depth_margin": DEPTH_MARGIN, "gap_min": GAP_MIN,
                 "config_files": [str(p) for p in config_paths() if p.is_file()],
                 "engines": engines(), "cadquery": cq is not None,
                 "reads": sorted(CAD_EXT | MESH_EXT | BLENDER_EXT | {".dxf"}),
                 "writes": [".3mf", ".stl", ".obj", ".ply", ".glb", ".step", ".iges", ".brep", ".dxf"],
                 "handoff_programs": list(SOFTWARE)})

def _cmd_build(a):
    import runpy
    target = Path(a.path)
    if target.is_dir():
        target = target / "build.py"
    os.chdir(target.parent)
    sys.path.insert(0, str(target.parent.resolve()))
    if a.stage:
        os.environ["PRINTKIT_STAGE"] = a.stage
    load_config(verbose=True)
    runpy.run_path(str(target.name), run_name="__main__")

def main(argv=None):
    ap = argparse.ArgumentParser(prog="printkit", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--nozzle", type=float, help="nozzle diameter for this run (0.2/0.4/0.6/0.8)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="create a model project folder with a working build.py")
    s.add_argument("name"); s.add_argument("--dir")

    s = sub.add_parser("build", help="run a project's build.py")
    s.add_argument("path", nargs="?", default=".")
    s.add_argument("--stage", choices=STAGES, help="build only up to this stage (shape -> fit -> detail)")

    s = sub.add_parser("merge", help="combine many files into one",
                       description="Combine STL/3MF/OBJ/STEP files into one file. "
                                   "keep = separate objects in place; plate = laid out on the P2S plate; "
                                   "union = fused into one solid.")
    s.add_argument("files", nargs="+"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--mode", choices=["keep", "plate", "union"], default="keep")
    s.add_argument("--scale", type=float, default=1.0, help="e.g. 25.4 for files exported in inches")
    s.add_argument("--orient", action="store_true", help="plate mode: pick the resting face with least overhang")
    s.add_argument("--split-bodies", action="store_true", help="treat every loose body inside a file as its own object")
    s.add_argument("--json", action="store_true")

    s = sub.add_parser("split", help="break a file into its separate bodies")
    s.add_argument("file"); s.add_argument("-o", "--outdir")
    s.add_argument("--format", choices=["stl", "3mf", "step"], default="stl")

    s = sub.add_parser("convert", help="convert between STEP, IGES, BREP, STL, 3MF, OBJ, PLY, GLB; write DXF outlines")
    s.add_argument("src"); s.add_argument("dst"); s.add_argument("--max-faces", type=int, default=40000)

    s = sub.add_parser("check", help="layer-by-layer print check of files (as they sit: lowest point on the bed)")
    s.add_argument("files", nargs="+"); s.add_argument("--orient", action="store_true")
    s.add_argument("--split-bodies", action="store_true"); s.add_argument("--json", action="store_true")
    s.add_argument("--map", metavar="PNG", help="also draw a picture with every issue numbered on the part")
    s.add_argument("--brim", action="store_true", help="it will print with a brim (accepts small-contact warnings)")
    s.add_argument("--supports", action="store_true", help="it will print with supports (accepts overhang warnings)")
    s.add_argument("--strict", action="store_true", help="exit with code 1 if anything needs attention")

    s = sub.add_parser("edit", help="change a mesh: scale, rotate, mirror, flat bottom, thicken, smooth, simplify, repair")
    s.add_argument("src"); s.add_argument("-o", "--output", required=True)
    s.add_argument("--repair", action="store_true")
    s.add_argument("--scale", type=float, help="scale factor")
    s.add_argument("--height", type=float, help="scale so it is this tall (mm)")
    s.add_argument("--fit", type=float, help="scale so its longest side is this long (mm)")
    s.add_argument("--rotate", nargs=2, action="append", default=[], metavar=("AXIS", "DEG"), help="e.g. --rotate x 90")
    s.add_argument("--mirror", choices=["x", "y", "z"])
    s.add_argument("--rebuild", type=float, metavar="MM", help="re-make the model as one clean solid from voxels of this "
                   "size (0.3-0.6): fixes open skins, self-intersections and non-manifold edges; scale it first")
    s.add_argument("--smooth", type=int, help="smoothing passes (5-20)")
    s.add_argument("--grow", type=float, help="thicken: move every surface outward by this many mm (0.2-0.5)")
    s.add_argument("--flat-bottom", type=float, help="slice off the lowest N mm so it sits flat on the bed")
    s.add_argument("--simplify", type=float, help="merge detail smaller than this many mm (e.g. 0.05)")

    s = sub.add_parser("handoff", help="gather a built model for another program (Fusion, AutoCAD, Blender, ...)",
                       description="Copy and convert a project's out/ folder into the formats one program reads best, "
                                   "with a HOW_TO_OPEN.txt. Programs: " + ", ".join(SOFTWARE))
    s.add_argument("out_dir", nargs="?", default="out"); s.add_argument("--for", dest="software", required=True)
    s.add_argument("-o", "--dest")

    s = sub.add_parser("preview", help="render files to a multi-view PNG")
    s.add_argument("files", nargs="+"); s.add_argument("-o", "--output", default="preview.png")
    s.add_argument("--exploded", action="store_true")

    s = sub.add_parser("fit", help="hole-size calculator and tuned clearances")
    s.add_argument("pin", nargs="?", type=float); s.add_argument("fit", nargs="?", choices=list(FIT))
    s.add_argument("--material", default="PETG"); s.add_argument("--horizontal", action="store_true")
    s.add_argument("--set", nargs="+", metavar="KEY=VALUE",
                   help="save tuned values, e.g. press=0.12 HORIZONTAL=0.12 PLA=-0.04")
    s.add_argument("--global", dest="global_", action="store_true", help="save to ~/.printkit.json")

    s = sub.add_parser("limits", help="view or save tuned print limits")
    s.add_argument("--set", nargs="+", metavar="KEY=VALUE", help="e.g. wall_min=1.0 bridge_max=25 overhang_deg=55")
    s.add_argument("--global", dest="global_", action="store_true", help="save to ~/.printkit.json")

    s = sub.add_parser("coupon", help="generate a test print")
    s.add_argument("--kind", choices=["fit", "detail"], default="fit")
    s.add_argument("-o", "--outdir"); s.add_argument("--pin", type=float, default=6.0)
    s.add_argument("--material", default="PETG")

    s = sub.add_parser("scad", help="run an OpenSCAD file -> STL (the printkit prelude is added)")
    s.add_argument("src"); s.add_argument("-o", "--output", required=True)
    s.add_argument("-D", dest="defines", action="append", default=[], metavar="NAME=VALUE")

    sub.add_parser("info", help="show active settings and available engines")

    a = ap.parse_args(argv)
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)
    if a.nozzle:
        set_nozzle(a.nozzle)
    if a.cmd == "new":
        d = new_project(a.name, a.dir)
        print(f"created {d}/ (build.py + printkit.py). Next: cd {d} && python build.py --stage shape")
    elif a.cmd == "build":
        _cmd_build(a)
    elif a.cmd == "merge":
        _cmd_merge(a)
    elif a.cmd == "split":
        r = split(a.file, a.outdir, a.format); print(f"{r['bodies']} bodies -> {len(r['written'])} file(s) in "
                                                    f"{Path(r['written'][0]).parent}")
    elif a.cmd == "convert":
        r = convert(a.src, a.dst, a.max_faces); print("wrote " + ", ".join(r["written"]))
    elif a.cmd == "check":
        return _cmd_check(a)
    elif a.cmd == "edit":
        r = edit(a.src, a.output, a.scale, a.height, a.fit, a.rotate, a.mirror, a.flat_bottom, a.grow,
                 a.smooth, a.simplify, a.repair, a.rebuild)
        print("\n".join(r["log"])); print("wrote " + ", ".join(r["written"]) + "  (now run: printkit check on it)")
    elif a.cmd == "handoff":
        r = handoff(a.out_dir, a.software, a.dest)
        print(f"{r['program']}: {len(r['files'])} file(s) in {r['folder']}/ (read HOW_TO_OPEN.txt)")
    elif a.cmd == "preview":
        _cmd_preview(a)
    elif a.cmd == "fit":
        _cmd_fit(a)
    elif a.cmd == "limits":
        _cmd_limits(a)
    elif a.cmd == "coupon":
        if a.kind == "detail":
            g = detail_coupon(a.outdir or "detail_coupon")
            print(f"wrote {a.outdir or 'detail_coupon'}/detail_coupon.3mf (+ .png). Each row runs small -> large, left to right:")
            for k, (vals, how) in g.items():
                print(f"  {k}: {vals}\n      {how}")
        else:
            t = fit_coupon(a.outdir or "fit_coupon", a.pin, a.material)
            print(f"wrote {a.outdir or 'fit_coupon'}/fit_coupon.3mf - notches count the class:")
            for k, v in t.items():
                print(f"  {v['notches']} notch(es) = {k:<13} vertical {v['vertical_hole_d']} mm, "
                      f"horizontal {v['horizontal_hole_d']} mm")
    elif a.cmd == "scad":
        defs = {}
        for kv in a.defines:
            k, v = kv.split("=", 1)
            try:
                defs[k] = json.loads(v)
            except Exception:
                defs[k] = v
        print(f"wrote {run_scad(a.src, a.output, defs)}")
    elif a.cmd == "info":
        _cmd_info(a)
    return 0

if __name__ == "__main__":
    sys.exit(main())
