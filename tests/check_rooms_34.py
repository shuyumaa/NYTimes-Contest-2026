"""Task 7 check: Camera Obscura (floor 3), Battlements (floor 4), the dressed Dungeon, the roof.
Run: cad run tests/check_rooms_34.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from room_rules import room_checks, check, overlap, blocked_points, led_paths_to_conduit, finish  # noqa: E402
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
import cellar as CE  # noqa: E402
import stair as ST  # noqa: E402
import roof as RF  # noqa: E402
from rooms import common as C  # noqa: E402
from rooms import camera_obscura, battlements, dungeon  # noqa: E402

room_checks(3, camera_obscura)
room_checks(4, battlements)

# ---- the empty plinth: its socket is a piece socket ---------------------------------------------
pl = battlements.plinth()
sx, sy, sz = battlements.PLINTH_SOCKET          # centre of the socket's floor
fits = bd.Cylinder(S.SOCKET_D / 2 - 0.01, 1.9, align=C.Z).moved(bd.Location((sx, sy, sz + 0.05)))
tight = bd.Cylinder(S.SOCKET_D / 2 + 0.3, 1.9, align=C.Z).moved(bd.Location((sx, sy, sz + 0.05)))
check(overlap([pl], fits) < 1e-6 and overlap([pl], tight) > 0.1, f"Battlements: plinth socket is Ø{S.SOCKET_D:g} (a piece base drops in)")
check(math.hypot(sx, sy) < 0.01, "Battlements: plinth stands on the tower's axis")

# ---- the roof: three pegs, lifts 30 mm straight up -------------------------------------------------
crown, pegs = RF.roof(), RF.pegs()
wall4 = C.wall_for(4)
floor4 = [C.disc_for(4), wall4] + list(battlements.disc_props()) + list(battlements.wall_props())
check(len(pegs) == 3, "Roof: 3 pegs")
check(overlap(pegs, wall4) < 1e-3 and all(p.bounding_box().min.Z < RF.WALL_TOP - 3 for p in pegs), "Roof: pegs sit in the wall's top dowel holes")
check(all(overlap([crown], p) < 1e-3 for p in pegs), "Roof: crown sits on its pegs without clashing")
lifts = [0.0] + [2.0 * i for i in range(1, 16)]
bad = [z for z in lifts if overlap(floor4 + pegs, crown.moved(bd.Location((0, 0, z)))) > 1e-3]
check(not bad, "Roof: lifts 30 mm straight up, touching nothing" + (f" (clash at +{bad[0]} mm)" if bad else ""))
check(crown.bounding_box().size.X <= S.BED[0] and crown.bounding_box().size.Y <= S.BED[1], "Roof: fits the P2S bed")

# ---- the dungeon ------------------------------------------------------------------------------
cel = dungeon.cellar_tapped()
props = list(dungeon.dungeon_props())
inside = [p for p in props if p.label != "throne"]
check(overlap(inside, cel) < 1e-3, "Dungeon: props meet the cellar without entering it")
heroes = [bd.Cylinder(S.PIECE_BASE_D / 2 + 1, CE.PIECE_MAX_H, align=C.Z).moved(CE._at(CE.START_R, a, CE.FLOOR_TOP - 2)) for a in CE.START_ANG]
check(sum(overlap(inside, h) for h in heroes) < 1e-6, "Dungeon: the four start spaces stay free for 46 mm heroes")
check(overlap(inside, CE.newel()) < 1e-6 and overlap(inside, ST.cellar_stair()) < 1e-6, "Dungeon: props clear the newel and the cellar stair")
top = max(p.bounding_box().max.Z for p in inside)
check(top <= S.CELLAR_H + 1e-6, f"Dungeon: everything under the cellar's top, below floor 1's running gap (top {top:.2f} <= {S.CELLAR_H})")
check(dungeon.CHAIN_WIRE >= 1.2, f"Dungeon: chain links are {dungeon.CHAIN_WIRE} mm wire (>= 1.2)")
led_paths_to_conduit("Dungeon", dungeon.WALL_LED_PATHS, [cel] + inside)
check(len(dungeon.WALL_LED_PATHS) == dungeon.LED_COUNT == 2, f"Dungeon: {len(dungeon.WALL_LED_PATHS)} torch LEDs wired (2)")

# ---- the throne: outside on the table, the Seer's Ø60 base drops into its seat ------------------
th = dungeon.throne()
tx, ty, tz = dungeon.THRONE_SEAT                # centre of the seat recess's floor
gap = S.FIT["rotate"]
fits = bd.Cylinder(S.BOSS_BASE_D / 2 + gap - 0.01, 2.0, align=C.Z).moved(bd.Location((tx, ty, tz + 0.05)))
snug = bd.Cylinder(S.BOSS_BASE_D / 2 + gap + 0.05, 2.0, align=C.Z).moved(bd.Location((tx, ty, tz + 0.05)))
check(overlap([th], fits) < 1e-6 and overlap([th], snug) > 0.01, f"Dungeon: throne seat takes a Ø{S.BOSS_BASE_D:g} base with {gap} clearance")
check(overlap([th], bd.Cylinder(S.WALL_OD / 2 + 2, 200, align=C.Z)) < 1e-6, "Dungeon: throne stands outside the tower")
check(abs(th.bounding_box().min.Z) < 0.01, "Dungeon: throne stands on the table")

finish()
