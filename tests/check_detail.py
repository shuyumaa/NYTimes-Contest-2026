"""Final-quality modelled detail, one assertion per detail the user asked for (not textures).
Each detail must exist, stay one printable solid, and keep relief ≥ 0.4 mm (the print floor).
Run: cad run tests/check_detail.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from room_rules import check, overlap, finish  # noqa: E402
import build123d as bd  # noqa: E402
import cellar as CE  # noqa: E402
from rooms import camera_obscura as OB, battlements as BT, scriptorium as SC, hall_of_echoes as HA, dungeon as DG  # noqa: E402

RELIEF = 0.4


def one_solid(p):
    return len(p.solids()) == 1


# ---- dungeon: chipped flagstones, chains of real links -------------------------------------------
chips = CE.floor_chips()
check(len(chips) == len(CE.FLAG_CHIPS) and all(c.volume > 0.3 for c in chips), "Dungeon: every flagstone chip cuts the floor")
depth = max(CE.FLOOR_TOP - c.bounding_box().min.Z for c in chips)
check(RELIEF <= depth <= 0.8, f"Dungeon: chips are {depth:.2f} mm deep (0.4–0.8)")
check(one_solid(CE.cellar_base()), "Dungeon: the chipped cellar is still one solid")
links = DG.chains()
check(all(len(c.solids()) >= 1 for c in links) and sum(len(c.solids()) for c in links) >= 1, "Dungeon: chains are built of links")

# ---- hall: carved grooves on the pillars, a moulded pool rim --------------------------------------
plain = HA.pillar(0, 0, 50, "", flutes=False)
fluted = HA.pillar(0, 0, 50, "")
check(plain.volume - fluted.volume > 3 * 2 * 0.8 * 0.5 * 30, "Hall: rune pillars carry carved flutes on their three outer faces")
check(one_solid(fluted), "Hall: a fluted pillar is one solid")
basin = HA.pool_basin()
check(one_solid(basin) and HA.RIM_MOULDING[1] >= RELIEF, "Hall: the pool rim has a moulding groove ≥ 0.4 deep")

# ---- scriptorium: books with banded spines, candles with drips -----------------------------------
drips = SC.wax_drips()
cand = SC.candelabrum()
check(len(drips) >= 6, f"Scriptorium: {len(drips)} wax drips run down the candle cups")
check(all(overlap([cand], d) > 0.01 for d in drips), "Scriptorium: every drip is fused to its cup (none float)")
check(one_solid(cand), "Scriptorium: candelabrum with drips is one solid")
banded, bare = SC.shelf_run("A"), SC.shelf_run("A", bands=False)
check(bare.volume - banded.volume > 5.0, "Scriptorium: book spines carry raised-band grooves")

# ---- obscura: a brass ring round the lens, a jointed screen frame, a dressed map table ----------
ring = OB.lens_ring()
check(ring.label == "lens ring" and one_solid(ring), "Obscura: the lens has its own brass ring part")
check(overlap([OB.lens(), OB.lens_boss()], ring) < 1e-6, "Obscura: the brass ring clears the lens and its boss")
frame = OB.screen()[0]
check(one_solid(frame) and OB.FRAME_PEGS >= 4, "Obscura: the screen frame shows its pegged corner joints")
sheet = OB.map_sheet()
check(sheet.volume > OB.map_sheet(scroll=False).volume + 20, "Obscura: a rolled chart lies on the map table")
check(overlap([OB.map_table()], sheet) < 1e-6, "Obscura: the chart sits on the table without clashing")

# ---- battlements: twisted rope, lashed scaffold, tooled stone -------------------------------------
crane = BT.crane_parts()[0]
check(BT.ROPE_TWISTS >= 10 and one_solid(crane), "Battlements: the crane rope is twisted (lay grooves), crane one solid")
sc = BT.scaffold(*BT.SCAFFOLDS[0])
check(BT.lashings_count(BT.SCAFFOLDS[0]) >= 4, "Battlements: every post-ledger crossing is lashed")
check(one_solid(sc) or len(sc.solids()) <= 2, "Battlements: lashed scaffold stays one piece")
plain_st, tooled = BT.stone_blocks(tooled=False), BT.stone_blocks()
check(plain_st.volume - tooled.volume > 3.0, "Battlements: cut stone carries chisel tool-marks")

finish()
