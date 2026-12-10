"""Rules every room is held to (Tasks 6 and 7). Imported by the room checks."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
import wall as W  # noqa: E402
from rooms import common as C  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def vol(s):
    return s.volume if s else 0.0


def overlap(a_list, b):
    return sum(vol(a & b) for a in a_list)


def room_checks(n, mod):
    name = mod.ROOM
    dp, wp = list(mod.disc_props()), list(mod.wall_props())
    disc, wall, st = C.disc_for(n), wall_for_leds(n, mod), C.stair_for(n)
    # sockets stay free (Ø33 + 1 mm, up to 70 mm above the disc)
    socks = [bd.Cylinder(S.SOCKET_D / 2 + 1, 70, align=C.Z).moved(C.at(S.SOCKET_R, 22.5 + 45 * k, C.TOP)) for k in range(S.SOCKETS)]
    check(sum(overlap(dp + wp, s) for s in socks) < 1e-6, f"{name}: no prop enters a socket")
    if st is not None:
        check(overlap(dp, st) < 1e-6, f"{name}: disc props clear the stair")
    check(overlap(dp, C.hole_prism(n)) < 1e-6, f"{name}: disc props keep off the stair hole")
    outer = bd.Cylinder(200, 200, align=C.Z) - bd.Cylinder(C.DISC_PROP_MAX_R, 200, align=C.Z)
    check(overlap(dp, outer) < 1e-6, f"{name}: disc props inside r {C.DISC_PROP_MAX_R}")
    inner = bd.Cylinder(C.WALL_PROP_R[0], 200, align=C.Z).moved(bd.Location((0, 0, -50)))
    check(overlap(wp, inner) < 1e-6, f"{name}: wall props outside r {C.WALL_PROP_R[0]} (every stair sweep)")
    check(overlap(wp, wall) < 1e-3, f"{name}: wall props meet the wall without entering it")
    turned = [disc.rotate(bd.Axis.Z, S.click_angle(k)) for k in range(S.CLICKS)]
    check(all(overlap(wp, d) < 1e-6 for d in turned), f"{name}: the disc turns past the wall props at every click")
    if st is not None:
        check(all(overlap(wp, st.rotate(bd.Axis.Z, S.click_angle(k))) < 1e-6 for k in range(S.CLICKS)),
              f"{name}: the stair turns past the wall props at every click")
    # disc props stand on the disc, not in it
    check(overlap(dp, disc) < 1e-3, f"{name}: disc props stand on the disc without entering it")
    # every LED pocket is joined to the wire channel by an open path
    solids = [disc] + dp + wp + ([st] if st is not None else [])
    for i, path in enumerate(mod.LED_PATHS):
        blocked = blocked_points(path, solids)
        ex, ey, ez = path[-1]
        on_hole = any(math.dist((ex, ey), C.up_hole(a)) < 0.6 for a in C.UP_HOLES) and ez <= 0.5
        check(not blocked and on_hole, f"{name}: LED {i + 1} reaches the wire channel" + (f" (blocked at {blocked[0]})" if blocked else ""))
    led_paths_to_conduit(name, getattr(mod, "WALL_LED_PATHS", []), solids + [wall])
    check(len(mod.LED_PATHS) + len(getattr(mod, "WALL_LED_PATHS", [])) == mod.LED_COUNT,
          f"{name}: {len(mod.LED_PATHS) + len(getattr(mod, 'WALL_LED_PATHS', []))} LEDs wired ({mod.LED_COUNT})")
    # framing: something within 30 mm of the open edge, something against the back wall
    jambs = [C.polar(116, S.OPEN_DIR_DEG - S.OPEN_DEG / 2), C.polar(116, S.OPEN_DIR_DEG + S.OPEN_DEG / 2)]
    near = min(math.dist((v.X, v.Y), j) for p in wp for v in p.vertices() for j in jambs)
    check(near <= 30, f"{name}: foreground element {near:.1f} mm from the open edge")
    back = C.band(C.WALL_PROP_R[1] - 0.3, C.WALL_PROP_R[1], 45, 135, -10, 120)
    check(overlap(wp, back) > 1.0, f"{name}: background element against the back wall")




def blocked_points(path, solids):
    pts = []
    for (x0, y0, z0), (x1, y1, z1) in zip(path, path[1:]):
        steps = max(2, int(math.dist((x0, y0, z0), (x1, y1, z1)) / 0.5))
        pts += [(x0 + (x1 - x0) * t / steps, y0 + (y1 - y0) * t / steps, z0 + (z1 - z0) * t / steps) for t in range(steps + 1)]
    return [p for p in pts if any(s.is_inside(bd.Vector(*p)) for s in solids)]


def led_paths_to_conduit(name, paths, solids):
    """A fixed (wall) LED: an open path that ends on the wall's wire conduit."""
    cx, cy = C.polar((W.R_IN + W.R_OUT) / 2, W.CONDUIT_AT)
    for i, path in enumerate(paths):
        blocked = blocked_points(path, solids)
        ex, ey, _ = path[-1]
        on = math.dist((ex, ey), (cx, cy)) < 1.0
        check(not blocked and on, f"{name}: wall LED {i + 1} reaches the wall conduit" + (f" (blocked at {blocked[0]})" if blocked else ""))


def wall_for_leds(n, mod):
    return getattr(mod, "wall", lambda: C.wall_for(n))()


def finish():
    print(("OK" if not fails else "FAILED") + f" {len(fails)} failing")
    sys.exit(1 if fails else 0)
