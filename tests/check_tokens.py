"""Task 14 tokens: sizes from the plan, one printable solid each, relief ≥ 0.4 mm.
Run: cad run tests/check_tokens.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game"))
from room_rules import check, finish  # noqa: E402
import tokens as T  # noqa: E402


def size(p):
    b = p.bounding_box()
    return round(b.size.X, 2), round(b.size.Y, 2), round(b.size.Z, 2)


s = T.static_token_part()
check(size(s) == (20.0, 20.0, 3.0), f"Static token is Ø20 × 3 (got {size(s)})")
check(len(s.solids()) == 1, "Static token is one solid")
check(s.volume < T.disc().volume - 5, "Static token carries its engraved ripples")

i = T.insight_token_part()
check(size(i)[:2] == (20.0, 20.0) and 3.4 <= size(i)[2] <= 3.8, f"Insight token is Ø20 × 3 with a raised open book (got {size(i)})")
check(len(i.solids()) == 1, "Insight token is one solid")

m = T.memory_tile_part()
check(size(m) == (30.0, 40.0, 3.0), f"Memory tile is 30 × 40 × 3 (got {size(m)})")
check(len(m.solids()) == 1, "Memory tile is one solid")
pocket = T.memory_recess()
check(size(pocket) == (26.0, 36.0, 0.6), f"Memory tile photo recess is 26 × 36 × 0.6 (got {size(pocket)})")
removed = T.memory_blank().volume - m.volume
notch = (T.memory_notch() & T.memory_blank()).volume
check(abs(removed - (pocket.volume + notch)) < 0.5 and notch > 1.0, f"the recess and thumb notch are cut into the tile (removed {removed:.1f} mm³)")
finish()
