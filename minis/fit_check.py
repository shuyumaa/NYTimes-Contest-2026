"""Check a figure you modelled against its row in the fit table of docs/characters.md.

    python3 minis/fit_check.py "The Apprentice" apprentice.stl

Export the figure as STL, 3MF or OBJ, in millimetres, standing upright (Z up) with the underside of
its base flat. The checker measures:
- base: the diameter of the base where it meets the table (Ø32 or Ø60, within 0.3 mm)
- tall: underside of the base to the highest point
- wide: twice the furthest any part reaches from the centre of the base, at any height. A hammer
  or a lantern held out counts: that is what meets the stair or the next figure
- magnet: a pocket for the 5 x 2 mm magnet in the centre of the underside

Every number comes from the table, so if the table changes, the checker changes with it. The table
itself was measured from the tower by tests/check_figure_fit.py.
"""
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "characters.md"
ROW = re.compile(r"^\|\s*(The [^|]+?)\s*\|\s*([^|]+?)\s*\|\s*Ø(\d+)[^|]*\|\s*(\d+(?:\.\d+)?) mm\s*\|"
                 r"\s*(\d+(?:\.\d+)?) mm\s*\|", re.M)
BASE_TOL = 0.3
FOOT = 0.3            # how far above the lowest point still counts as the base's footprint


def fit_table(doc=DOC):
    rows = {}
    for name, where, base, tall, wide in ROW.findall(Path(doc).read_text()):
        rows[name] = {"base": int(base), "tall": float(tall), "wide": float(wide),
                      "cellar": "cellar" in where}
    return rows


@dataclass
class Report:
    figure: str
    lines: list = field(default_factory=list)
    ok: bool = True

    def add(self, passed, text):
        self.lines.append(("PASS " if passed else "FAIL ") + text)
        self.ok = self.ok and passed


def load(path):
    m = trimesh.load(path, force="mesh")
    if not isinstance(m, trimesh.Trimesh) or len(m.faces) == 0:
        raise SystemExit(f"{path}: no mesh found")
    return m


def check(figure, path):
    rows = fit_table()
    if figure not in rows:
        raise SystemExit(f"{figure!r} is not in the fit table; one of: {', '.join(rows)}")
    want = rows[figure]
    m = load(path)
    r = Report(figure)
    v = m.vertices
    z0 = v[:, 2].min()
    tall = v[:, 2].max() - z0
    if tall < 5.0:
        r.add(False, f"units: the figure is {tall:.3f} tall, so it was exported in metres or inches;"
                     " export it in millimetres")
        return r
    foot = v[v[:, 2] < z0 + FOOT][:, :2]
    centre = (foot.min(axis=0) + foot.max(axis=0)) / 2
    base_d = 2 * np.linalg.norm(foot - centre, axis=1).max()
    wide = 2 * np.linalg.norm(v[:, :2] - centre, axis=1).max()

    r.add(abs(base_d - want["base"]) <= BASE_TOL,
          f"base Ø{base_d:.1f} mm (the socket takes Ø{want['base']}, within {BASE_TOL} mm)")
    where = "it can start in the cellar, under floor 1" if want["cellar"] else "the table's limit"
    r.add(tall <= want["tall"], f"tall {tall:.1f} mm (at most {want['tall']:g} mm: {where})")
    r.add(wide <= want["wide"], f"wide {wide:.1f} mm across the base centre (at most {want['wide']:g} mm)")
    if m.is_watertight:
        probe = np.array([[centre[0], centre[1], z0 + 1.0]])
        r.add(not m.contains(probe)[0], "magnet: a pocket in the centre of the underside, 1 mm up")
    else:
        r.add(False, "magnet: can't test, the mesh isn't closed (repair it, e.g. printkit.py edit --repair)")
    return r


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    report = check(argv[1], argv[2])
    print(f"{report.figure}: {argv[2]}")
    print("\n".join("  " + l for l in report.lines))
    print("FITS" if report.ok else "DOES NOT FIT")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
