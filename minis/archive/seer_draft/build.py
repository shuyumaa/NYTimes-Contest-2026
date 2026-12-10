"""The Faceless Seer - the boss piece of the Tower of 2026 (the secret AI the Hall of Echoes answers to).

It sits on the dungeon throne, whose seat is cut for a Ø60 base (tower/spec.py BOSS_BASE_D). ~135 mm tall.
A robed figure with no face: where a face should be there is a cracked mirror, and above the hood a halo of
runes floats on three thin struts. One hand is all tendrils; the other offers an orb that lights. The
script's line it stands for: "having access to answers doesn't mean understanding everything".

Run:   python build.py --stage shape | fit | (nothing: everything)      then  python test_seer.py
Parts print in the poses below; out/REPORT.md is the print sheet. Painting: docs/painting.md, "The Faceless Seer".
"""
import math
import sys

import cadquery as cq
from printkit import (Part, Component, build_all, hole_d, socket_depth, peg, socket, soften, foot_chamfer,
                      panel_line, magnet_pocket, scad, blend, SINK)

STAGE = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else "detail"
MAT, CLEAR = "PETG Basic", "PETG Translucent"

# ---- 1. SPEC --------------------------------------------------------------------------------------
BASE_D, BASE_H = 60.0, 9.0                 # = tower spec BOSS_BASE_D; the throne recess is 2.5 deep
MAG, MAG_FLOOR = (5.0, 2.0), 0.0           # tower spec PIECE_MAG, glued flush with the underside (felt covers it)
CELL = (20.6, 3.6)                         # CR2032 bay: Ø, depth (cell 20 × 3.2 plus its spring contact)
LID = (24.0, 1.4)
SWITCH = (9.0, 3.8)                        # slide switch slot (SS12F15: 8.6 × 3.5), opening at the back
ROBE_Z = BASE_H                            # the robe stands on the base top
HOOD = (0.0, -0.5, 77.0, 13.5, 15.0, 17.0)  # in the robe's frame: centre and radii
COWL = (0.0, -11.5, 75.0, 9.0, 7.5, 11.5)
SEAT = (0.0, -4.5, 75.0, 7.3, 9.8)         # flat back of the cowl: plane y, half-width, half-height
FACE = (7.0, 9.5, 1.5, 6.0)                # mirror: half-width, half-height, edge height, dome rise
STRUT = 2.0                                # crown struts, square (≥ 1.6)
CROWN_Y = 6.0                              # the crown's back face, behind the hood centre
RING = (36.0, 38.0, 12.0, 168.0)           # halo band: r in, r out, from°, to°
TABLETS = [18, 42, 66, 90, 114, 138, 162]  # where the runes float
FINGER_MIN = 1.24                          # tip radius 0.8: 1.55 r tall, 2 r wide (see arm.py)
ARM_X = 20.8                               # the arms' flat backs, off the robe's centre line
SHOULDER_Z = 58.0                          # in the robe's frame
ORB_R, ORB_CUT = 8.0, 2.4

FINGERS_LEFT = [(18, 15.0, 22), (34, 17.0, 30), (50, 16.0, 18), (66, 14.0, -12), (82, 15.5, -26), (98, 12.0, -20), (116, 10.0, -30)]
FINGERS_RIGHT = [(-112, 10.0, 40), (-88, 12.0, 46), (-64, 12.5, 40), (-40, 11.0, 34), (-16, 9.0, 30), (12, 8.0, 26)]
LEFT = dict(side="left", down=-1, elbow=(12.0, 14.0), wrist=(25.0, 20.0), palm=(29.5, 22.0), fingers=FINGERS_LEFT)
RIGHT = dict(side="right", down=1, elbow=(11.0, 12.0), wrist=(22.0, 10.0), palm=(26.5, 8.0), fingers=FINGERS_RIGHT)

# ---- 2. SHARED (each joint once) ------------------------------------------------------------------
ROBE_PEG = (5.0, 4.0, 12.0)                # Ø, length, ±x on the base top
TAB = (4.0, 5.5)                           # square shoulder tab, how far it enters the arm
TAB_HOLE = 4.3                             # snug square socket
FACE_PEG = (5.0, 2.5)
PALM_PEG = (4.0, 3.0)                      # Ø, how far it stands above the palm
PALM_TOP = 4.7                             # where the orb sits, just below the palm skin's crown (r = 3.2 after subdivision)
WIRE = (3.0, 1.6, 2.0)                     # main channel Ø, arm and tab bore Ø, face peg bore Ø
LED3 = (3.2, 3.4)                          # 3 mm LED pocket: Ø, depth


def _hood_r(theta_deg):
    """Hood radius in the crown's plane (y = CROWN_Y - STRUT / 2) at angle theta from +x."""
    cx, cy, cz, rx, ry, rz = HOOD
    k = math.sqrt(1 - ((CROWN_Y - STRUT / 2 - cy) / ry) ** 2)
    t = math.radians(theta_deg)
    return 1 / math.sqrt((math.cos(t) / (rx * k)) ** 2 + (math.sin(t) / (rz * k)) ** 2)


STRUTS = [59.0, 90.0, 121.0]


def _arm_world(spec, pos, p):
    """A point in an arm's print frame -> the assembled frame (the same turns as the Part's rot)."""
    x, y, z = p
    if spec["side"] == "left":
        return (pos[0] - z, pos[1] - x, pos[2] + y)
    return (pos[0] + z, pos[1] - x, pos[2] - y)


ARM_POS = {"left": (-ARM_X, 0.0, ROBE_Z + SHOULDER_Z), "right": (ARM_X, 0.0, ROBE_Z + SHOULDER_Z)}
PALM_R = (RIGHT["palm"][0], RIGHT["down"] * RIGHT["palm"][1])
ORB_POS = _arm_world(RIGHT, ARM_POS["right"], (PALM_R[0], PALM_R[1], PALM_TOP))
FACE_POS = (0.0, SEAT[1], ROBE_Z + SEAT[2])
CROWN_POS = (0.0, CROWN_Y, ROBE_Z + HOOD[2])


# ---- 3. COMPONENTS --------------------------------------------------------------------------------
def _cyl(d, h, z0=0.0):
    return cq.Workplane("XY").workplane(offset=z0).circle(d / 2).extrude(h)


def _rod(a, b, d):
    """A round bar from a to b (cutter or add)."""
    a, b = cq.Vector(*a), cq.Vector(*b)
    v = b - a
    return cq.Workplane(cq.Plane(origin=a, xDir=_perp(v), normal=v)).circle(d / 2).extrude(v.Length)


def _perp(v):
    t = cq.Vector(0, 0, 1) if abs(v.normalized().z) < 0.9 else cq.Vector(1, 0, 0)
    return v.cross(t).normalized()


def _ellipsoid(rx, ry, rz, c=(0, 0, 0)):
    s = cq.Solid.makeSphere(1.0, angleDegrees1=-90, angleDegrees2=90)
    s = s.transformGeometry(cq.Matrix([[rx, 0, 0, c[0]], [0, ry, 0, c[1]], [0, 0, rz, c[2]]]))
    return cq.Workplane("XY").add(s)


# base
def base_body():
    b = _cyl(BASE_D, BASE_H)
    b = b.faces(">Z").edges().chamfer(1.4)
    return foot_chamfer(b)


def base_pegs():
    p = peg(ROBE_PEG[0], ROBE_PEG[1]).translate((0, 0, BASE_H))
    return p.translate((-ROBE_PEG[2], 0, 0)).union(p.translate((ROBE_PEG[2], 0, 0)))


def base_bay():
    """From below: lid recess, the cell, the switch slot to the back, and the wire up to the robe."""
    c = _cyl(LID[0] + 2 * 0.10, LID[1] + 0.2, -0.1)                 # lid recess, 0.1 deeper than the lid
    c = c.union(_cyl(CELL[0], CELL[1] + 0.1, LID[1]))
    sw, sh = SWITCH
    c = c.union(cq.Workplane("XY").box(sw, BASE_D / 2 + 1 - CELL[0] / 2 + 1, sh, centered=(True, False, False))
                .translate((0, CELL[0] / 2 - 1, LID[1] - 0.1)))
    c = c.union(_cyl(WIRE[0], BASE_H + 1, LID[1] + CELL[1] - 0.2))
    return c


def base_magnets():
    out = None
    for a in (30, 150, 270):
        m = magnet_pocket(*MAG).rotate((0, 0, 0), (1, 0, 0), 180)        # mouth on the underside, going up
        m = m.translate((24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a)), 0))
        out = m if out is None else out.union(m)
    return out


CRACKS = [[(-23.5, -6), (-26.5, -3.5), (-29.5, -4.5)], [(5, 23.6), (6.5, 26.5), (4.5, 29.6)], [(19, -14.5), (23, -16), (25.5, -15)],
          [(-12, 20.5), (-15.5, 23.5), (-15.5, 26.5), (-18, 28.5)], [(16, 17.5), (21, 20.5)], [(-8, -22.5), (-9.5, -26.5), (-7, -29.5)],
          [(23.6, 4), (27, 5.5), (29.7, 3.5)], [(-20, 12.5), (-24.5, 13.5)]]


def base_cracks():
    out = None
    for line in CRACKS:
        c = panel_line(line, 0.8, 0.6).translate((0, 0, BASE_H))
        out = c if out is None else out.union(c)
    return out


def _chain(points, r0, r1, z):
    """OpenSCAD: a tapering, half-buried ridge through the points (hull of spheres, segment by segment)."""
    n = len(points) - 1
    segs = []
    for i, (p, q) in enumerate(zip(points, points[1:])):
        ra, rb = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        za, zb = z(p, ra), z(q, rb)
        segs.append(f"hull(){{translate([{p[0]},{p[1]},{za}]) sphere({ra},$fn=20); translate([{q[0]},{q[1]},{zb}]) sphere({rb},$fn=20);}}")
    return "\n".join(segs)


def _on_base(p, r):
    """Sit a ridge on the base top, and follow it down the chamfer at the rim."""
    rr = math.hypot(*p)
    top = BASE_H if rr < BASE_D / 2 - 1.4 else BASE_H - (rr - (BASE_D / 2 - 1.4))
    return top - 0.3 * r


ROOTS = [[(-14, -18.5), (-18, -21), (-22, -20.5), (-25.5, -17.5), (-29, -16.5)],
         [(20, 11), (24, 13.5), (26.5, 12), (29.3, 13.5)],
         [(-21.5, 9), (-24.5, 7.5), (-27, 9.5), (-29.6, 9)],
         [(9, -21), (11, -25), (14.5, -26.5), (15.5, -29)],
         [(-4, 22.8), (-6.5, 26), (-10, 26.5), (-12.5, 28.6)]]
CABLES = [[(22.5, -7), (25, -9.5), (27.5, -8.5), (30, -10)], [(-2, -23), (0, -26), (3, -27.5), (2.5, -30)]]


def base_roots_scad():
    parts = [_chain(r, 1.8, 0.7, _on_base) for r in ROOTS]
    parts += [_chain(c, 1.0, 1.0, lambda p, r: _on_base(p, r) + 0.15) for c in CABLES]
    for c in CABLES:                                 # a coupler ring where each cable leaves the hem
        (x0, y0), (x1, y1) = c[0], c[1]
        a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        parts.append(f"translate([{mx},{my},{_on_base((mx, my), 1.0) + 0.15}]) rotate([0,90,{a}]) cylinder(r=1.45,h=1.6,center=true,$fn=24);")
    rim = BASE_D / 2 - 0.15                          # clip to a 45° cone off the chamfer: nothing hangs past the rim
    clip = f"union(){{cylinder(r={rim},h={BASE_H - 1.4},$fn=120); translate([0,0,{BASE_H - 1.4}]) cylinder(r1={rim},r2={rim - 12},h=12,$fn=120);}}"
    return "intersection(){\nunion(){\n" + "\n".join(parts) + "\n}\n" + clip + "\n}"


def lid_body():
    d, t = LID
    l = _cyl(d, t)
    l = l.cut(cq.Workplane("XY").box(6, 2.4, 1.0).translate((0, d / 2 - 1.0, t)))     # a fingernail notch
    return foot_chamfer(l)


# robe (Blender) and its fittings, in the robe's frame (bottom on the bed)
def robe_sockets():
    s = socket(ROBE_PEG[0], ROBE_PEG[1], "snug", MAT).rotate((0, 0, 0), (1, 0, 0), 180)
    return s.translate((-ROBE_PEG[2], 0, 0)).union(s.translate((ROBE_PEG[2], 0, 0)))


def _tab(side):
    w, into = TAB
    x0, x1 = 13.5, ARM_X + into
    t = cq.Workplane("XY").box(x1 - x0, w, w, centered=(False, True, True)).translate((x0, 0, SHOULDER_Z))
    return t if side > 0 else t.mirror("YZ")


def tab_left():
    return _tab(-1)


def tab_right():
    return _tab(1)


def face_peg():
    d, L = FACE_PEG
    return _rod((0, SEAT[1] + 1.0, SEAT[2]), (0, SEAT[1] - L, SEAT[2]), d)      # rooted 1 mm into the remeshed seat wall


def robe_wires():
    main, arm, fb = WIRE
    w = _rod((0, 0, -0.5), (0, 0, SEAT[2] + 1.5), main)
    w = w.union(_rod((0, 0.5, SEAT[2]), (0, SEAT[1] - FACE_PEG[1] - 0.5, SEAT[2]), fb))
    w = w.union(_rod((0, 0, SHOULDER_Z), (ARM_X + TAB[1] + 0.5, 0, SHOULDER_Z), arm))
    return w


def crown_holes():
    out = None
    yc = CROWN_Y - STRUT / 2
    for a in STRUTS:
        r0 = _hood_r(a)
        t = math.radians(a)
        p = (r0 - 5.0) * math.cos(t), yc, HOOD[2] + (r0 - 5.0) * math.sin(t)
        q = (r0 + 3.0) * math.cos(t), yc, HOOD[2] + (r0 + 3.0) * math.sin(t)
        h = _rod(p, q, STRUT * 1.414 + 0.3)
        out = h if out is None else out.union(h)
    return out


# mirror face: print frame = back on the bed, dome up
def face_body():
    hx, hz, edge, rise = FACE
    oval = cq.Workplane("XY").ellipse(hx, hz).extrude(edge + rise)
    dome = _ellipsoid(hx, hz, rise, (0, 0, edge)).union(cq.Workplane("XY").ellipse(hx, hz).extrude(edge))
    return foot_chamfer(oval.intersect(dome))


IMPACT = (1.6, 2.8)                        # where something struck the glass, off-centre
CRACK_RAYS = [(18, 6.2), (77, 7.0), (128, 5.0), (171, 8.4), (214, 6.0), (262, 8.8), (309, 5.5), (346, 6.8)]


def face_cracks():
    hx, hz, edge, rise = FACE
    shell = _ellipsoid(hx, hz, rise, (0, 0, edge)).cut(_ellipsoid(hx - 0.45, hz - 0.45, rise - 0.45, (0, 0, edge)))
    shell = shell.intersect(_cyl(2 * hz + 2, rise + 1, edge + 0.3))          # the dome only: never the rim
    rays = None
    for k, (a, L) in enumerate(CRACK_RAYS):
        t = math.radians(a)
        bend = math.radians(a + (14 if k % 2 else -11))
        mid = (IMPACT[0] + 0.55 * L * math.cos(t), IMPACT[1] + 0.55 * L * math.sin(t))
        end = (mid[0] + 0.45 * L * math.cos(bend), mid[1] + 0.45 * L * math.sin(bend))
        for p, q in ((IMPACT, mid), (mid, end)):
            seg = panel_line([p, q], 0.5, 12).translate((0, 0, edge + rise + 1))
            rays = seg if rays is None else rays.union(seg)
    ring = cq.Workplane("XY").ellipse(2.1, 1.7).extrude(20).cut(cq.Workplane("XY").ellipse(1.6, 1.2).extrude(20)).translate((IMPACT[0], IMPACT[1], 0))
    return shell.intersect(rays.union(ring))


def face_socket():
    s = socket(FACE_PEG[0], FACE_PEG[1], "snug", MAT).rotate((0, 0, 0), (1, 0, 0), 180)
    led = _cyl(LED3[0], LED3[1], socket_depth(FACE_PEG[1]) - 0.1)
    return s.union(led)


# crown: print frame = XY plate, origin at the hood centre, back face on the bed
def _polar(r, a):
    t = math.radians(a)
    return r * math.cos(t), r * math.sin(t)


def _annular(r0, r1, a0, a1, h):
    pts = [_polar(r1, a0 + (a1 - a0) * i / 48) for i in range(49)] + [_polar(r0, a1 - (a1 - a0) * i / 48) for i in range(49)]
    return cq.Workplane("XY").polyline(pts).close().extrude(h)


def crown_ring():
    r0, r1, a0, a1 = RING
    c = _annular(r0, r1, a0, a1, STRUT)
    for a in TABLETS:                                         # short links: the runes float just off the band
        c = c.union(_annular(r1 - 0.2, r1 + 1.8, a - 1.6, a + 1.6, STRUT))
        big = a == 90
        tw, th = (8.0, 10.0) if big else (6.5, 7.5)
        x, y = _polar(r1 + 1.6 + th / 2, a)
        t = cq.Workplane("XY").rect(tw, th).extrude(STRUT).edges("|Z").chamfer(1.2).rotate((0, 0, 0), (0, 0, 1), a - 90).translate((x, y, 0))
        c = c.union(t)
    return c


GLYPHS = {   # rune strokes in a tablet's own frame (u across, v outward), each a 0.8 slot cut through
    18: [((0, -2.6), (0, 2.6)), ((0, 0.6), (1.8, 2.4))], 42: [((-1.2, -2.6), (-1.2, 2.6)), ((-1.2, 2.6), (1.4, 0.2)), ((1.4, 0.2), (-0.2, -0.6))],
    66: [((0, -2.6), (0, 2.6)), ((-1.8, 1.8), (1.8, -1.8))], 90: [((0, -3.6), (0, 3.6)), ((0, 1.2), (-2.2, 3.2)), ((0, 1.2), (2.2, 3.2)), ((-2, -1.6), (2, -1.6))],
    114: [((-1.4, -2.6), (-1.4, 2.6)), ((1.4, -2.6), (1.4, 2.6)), ((-1.4, 1.2), (1.4, -1.2))], 138: [((0, -2.6), (0, 2.6)), ((0, 2.6), (-1.8, 0.8)), ((0, 0.4), (1.8, -1.4))],
    162: [((-1.6, 2.4), (1.6, -2.4)), ((1.6, 2.4), (-1.6, -2.4))]}


def crown_runes():
    r1 = RING[1]
    out = None
    for a in TABLETS:
        th = 10.0 if a == 90 else 7.5
        cx, cy = _polar(r1 + 1.6 + th / 2, a)
        for p, q in GLYPHS[a]:
            s = panel_line([p, q], 0.8, STRUT + 1).translate((0, 0, STRUT + 0.5))
            s = s.rotate((0, 0, 0), (0, 0, 1), a - 90).translate((cx, cy, 0))
            out = s if out is None else out.union(s)
    return out


def crown_struts():
    out = None
    for a in STRUTS:
        r0 = _hood_r(a) - 4.5
        x0, y0 = _polar(r0, a)
        x1, y1 = _polar(RING[0] + 0.3, a)
        L = math.hypot(x1 - x0, y1 - y0)
        s = cq.Workplane("XY").box(L, STRUT, STRUT, centered=(False, True, False)).rotate((0, 0, 0), (0, 0, 1), a).translate((x0, y0, 0))
        out = s if out is None else out.union(s)
    return out


def crown_star():
    """A four-point star on the back of the keystone rune: only someone who turns the Seer round finds it."""
    cx, cy = _polar(RING[1] + 1.6 + 5.0, 90)
    pts = []
    for k in range(8):
        r = 3.6 if k % 2 == 0 else 1.0
        pts.append((cx + r * math.cos(math.radians(45 * k + 90)), cy + r * math.sin(math.radians(45 * k + 90))))
    return cq.Workplane("XY").polyline(pts).close().extrude(0.6).translate((0, 0, -0.1))


# arms (Blender) and their fittings, in the arm's print frame
def arm_socket():
    return cq.Workplane("XY").box(TAB_HOLE, TAB_HOLE, TAB[1] + 0.5, centered=(True, True, False)).translate((0, 0, -0.1))


def arm_wire():
    """A groove on the right arm's flat back, palm to shoulder, and a hole up through the palm to its peg."""
    s = RIGHT
    d = s["down"]
    pts = [PALM_R, (s["wrist"][0], d * s["wrist"][1]), (s["elbow"][0], d * s["elbow"][1]), (3.5, d * 5.5), (0, 0)]
    g = None
    for p, q in zip(pts, pts[1:]):
        seg = panel_line([p, q], 1.4, 1.3).rotate((0, 0, 0), (1, 0, 0), 180)       # mouth on the flat back, going up
        seg = seg.mirror("XZ")                                                     # undo the flip's y
        g = seg if g is None else g.union(seg)
    return g.union(_cyl(WIRE[1], PALM_TOP + 0.5, -0.1).translate((PALM_R[0], PALM_R[1], 0)))


def palm_peg():
    d, L = PALM_PEG
    return peg(d, PALM_TOP - 2.0 + L).translate((PALM_R[0], PALM_R[1], 2.0))     # rooted deep in the palm


def palm_bore():
    return _cyl(WIRE[1], PALM_TOP + PALM_PEG[1] + 0.6, -0.1).translate((PALM_R[0], PALM_R[1], 0))


# orb: print frame = flat cut on the bed
def orb_body():
    c = ORB_R - ORB_CUT
    s = cq.Workplane("XY").sphere(ORB_R).translate((0, 0, c))
    return s.intersect(_cyl(2 * ORB_R + 2, 2 * ORB_R + 2))


def orb_pocket():
    s = socket(PALM_PEG[0], PALM_PEG[1], "snug", MAT).rotate((0, 0, 0), (1, 0, 0), 180)
    return s.union(_cyl(LED3[0], LED3[1] + 0.6, socket_depth(PALM_PEG[1]) - 0.1))


# ---- the LED wire path, assembled (the test reads this) ---------------------------------------------
def wire_path():
    """Every wire channel moved to the assembled pose and unioned: one solid means one continuous route."""
    def arm_to_world(wp):
        # right arm print frame -> world: (x, y, z) -> (pos + (z, -x, -y))
        px, py, pz = ARM_POS["right"]
        m = cq.Matrix([[0, 0, 1, px], [-1, 0, 0, py], [0, -1, 0, pz]])
        return wp.val().transformGeometry(m)

    def orb_to_world(wp):
        ox, oy, oz = ORB_POS
        return wp.val().transformGeometry(cq.Matrix([[0, 0, 1, ox], [0, 1, 0, oy], [-1, 0, 0, oz]]))

    def face_to_world(wp):
        fx, fy, fz = FACE_POS
        return wp.val().transformGeometry(cq.Matrix([[1, 0, 0, fx], [0, 0, -1, fy], [0, 1, 0, fz]]))

    solids = [robe_wires().translate((0, 0, ROBE_Z)).val(),
              base_bay().val(),
              face_peg_bore().translate((0, 0, ROBE_Z)).val(),
              arm_to_world(arm_wire()), arm_to_world(arm_socket()), arm_to_world(palm_bore()),
              orb_to_world(orb_pocket()), face_to_world(face_socket())]
    u = solids[0]
    for s in solids[1:]:
        u = u.fuse(s)
    return u.clean()


def face_peg_bore():
    return _rod((0, 0.5, SEAT[2]), (0, SEAT[1] - FACE_PEG[1] - 0.6, SEAT[2]), WIRE[2])


WIRE_ENDS = {
    "orb LED": (ORB_POS[0] + socket_depth(PALM_PEG[1]) + 1.0, ORB_POS[1], ORB_POS[2]),
    "face LED": (FACE_POS[0], FACE_POS[1] - socket_depth(FACE_PEG[1]) - 1.0, FACE_POS[2]),
    "battery bay": (0.0, 0.0, LID[1] + 1.5),
}


# ---- 4. PARTS -------------------------------------------------------------------------------------
ROBE_SRC = blend("robe.py", stage=STAGE, hood=list(HOOD), cowl=list(COWL), seat=list(SEAT))
ROBE_SUPPORTS = "the cowl's brow and the sideways shoulder tabs need tree supports; the cowl is painted dark, so scars hide"

parts = [
    Part("01_base", material=MAT, color="#3d3a33", pos=(0, 0, 0), anchor="origin",
         accept={"bridge": "the 21 mm roof over the battery bay is a hidden face; PETG bridges it at 0.2 mm layers"}, components=[
        Component("stone", base_body),
        Component("robe pegs", base_pegs, stage="fit"),
        Component("bay", base_bay, "cut", stage="fit"),
        Component("magnets", base_magnets, "cut", stage="fit"),
        Component("cracks", base_cracks, "cut", stage="detail", t=0.6),
        Component("roots and cables", scad(base_roots_scad()), stage="detail"),
    ]),
    Part("02_robe", material=MAT, color="#4a4440", pos=(0, 0, ROBE_Z), anchor="origin", supports=True,
         accept={"steep": ROBE_SUPPORTS, "ledge": ROBE_SUPPORTS, "midair": ROBE_SUPPORTS}, components=[
        Component("robe", ROBE_SRC, floor=0.0),
        Component("tab_left", tab_left, stage="fit"),
        Component("tab_right", tab_right, stage="fit"),
        Component("face_peg", face_peg, stage="fit"),
        Component("sockets", robe_sockets, "cut", stage="fit"),
        Component("wires", robe_wires, "cut", stage="fit"),
        Component("crown holes", crown_holes, "cut", stage="fit"),
    ]),
    Part("03_mirror_face", material=CLEAR, color="#c9cdd0", pos=FACE_POS, rot=[((1, 0, 0), 90)], anchor="origin", components=[
        Component("mirror", face_body),
        Component("socket and LED", face_socket, "cut", stage="fit"),
        Component("cracks", face_cracks, "cut", stage="detail", t=0.45),
    ]),
    Part("04_rune_crown", material=MAT, color="#6f5a3a", pos=CROWN_POS, rot=[((1, 0, 0), 90)], anchor="origin", components=[
        Component("halo", crown_ring),
        Component("struts", crown_struts, t=STRUT),
        Component("runes", crown_runes, "cut", stage="detail", t=0.8),
        Component("hidden star", crown_star, "cut", stage="detail", t=0.6),
    ]),
    Part("05_arm_tendrils", material=MAT, color="#4a4440", pos=ARM_POS["left"], rot=[((1, 0, 0), 90), ((0, 0, 1), -90)], anchor="origin", components=[
        Component("arm", blend("arm.py", **LEFT), floor=0.0),
        Component("shoulder socket", arm_socket, "cut", stage="fit"),
    ]),
    Part("06_arm_orb", material=MAT, color="#4a4440", pos=ARM_POS["right"], rot=[((1, 0, 0), -90), ((0, 0, 1), -90)], anchor="origin", components=[
        Component("arm", blend("arm.py", **RIGHT), floor=0.0),
        Component("palm_peg", palm_peg, stage="fit"),
        Component("shoulder socket", arm_socket, "cut", stage="fit"),
        Component("wire groove", arm_wire, "cut", stage="fit"),
        Component("palm bore", palm_bore, "cut", stage="fit"),
    ]),
    Part("07_orb", material=CLEAR, color="#dfe3dc", pos=ORB_POS, rot=[((0, 1, 0), 90)], anchor="origin", components=[
        Component("orb", orb_body),
        Component("socket and LED", orb_pocket, "cut", stage="fit"),
    ]),
    Part("08_bay_lid", material=MAT, color="#3d3a33", pos=(0, 0, 0), anchor="origin", components=[
        Component("lid", lid_body),
    ]),
]

# ---- 5. JOINTS ------------------------------------------------------------------------------------
joints = [
    ("01_base", "02_robe", "robe pegs", "snug; glue once the wires are through"),
    ("02_robe", "05_arm_tendrils", "tab_left", "snug square tab: the arm cannot turn"),
    ("02_robe", "06_arm_orb", "tab_right", "snug square tab, hollow for the orb's LED wires"),
    ("02_robe", "03_mirror_face", "face_peg", "snug; the face's LED wires run back through the peg"),
    ("04_rune_crown", "02_robe", "struts", "the three strut ends plug into the hood"),
    ("06_arm_orb", "07_orb", "palm_peg", "snug; the orb lifts off to change the LED"),
]

if __name__ == "__main__":
    build_all("seer", parts, out="out", joints=joints)
