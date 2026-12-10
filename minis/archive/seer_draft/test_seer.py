"""The Faceless Seer: what the plan and the film need from it, checked against the built files.
Run from minis/seer:  python test_seer.py   (after python build.py)"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tower"))
import spec as S          # noqa: E402  the tower's numbers: the throne seat, the piece magnets
import build as B         # noqa: E402
import trimesh            # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


out = HERE / "out"
report = (out / "REPORT.md").read_text() if (out / "REPORT.md").exists() else ""
check("READY TO PRINT" in report, "REPORT.md says READY TO PRINT")

names = ["01_base", "02_robe", "03_mirror_face", "04_rune_crown", "05_arm_tendrils", "06_arm_orb", "07_orb", "08_bay_lid"]
for n in names:
    check((out / "parts" / f"{n}.stl").exists() or (out / f"{n}.stl").exists(), f"{n} exported")

asm = out / "seer_assembly.3mf"
if asm.exists():
    h = trimesh.load(asm, force="scene").bounds[:, 2]
    check(130 <= h[1] - h[0] <= 150, f"about 140 mm tall ({h[1] - h[0]:.1f})")
else:
    check(False, "assembly file exists")

check(B.BASE_D == S.BOSS_BASE_D, "base is the Ø60 the throne seat is cut for")
recess = S.BOSS_BASE_D + 2 * S.FIT["rotate"]
check(B.BASE_D < recess and B.BASE_H > 2.5, "base drops into the throne's 2.5 mm recess and stands proud of it")
check(B.MAG == S.PIECE_MAG and B.MAG_FLOOR <= 0.8, "board magnets are the piece magnets, ≤ 0.8 mm under the felt")
check(B.STRUT >= 1.6, "crown struts ≥ 1.6 mm")
check(B.FINGER_MIN >= 1.2, "tendril fingers ≥ 1.2 mm thick and wide")
check(len(B.FINGERS_LEFT) > 5 and len(B.FINGERS_RIGHT) > 5, "too many fingers on both hands")

# the LED wire path, as one connected hole: orb -> right arm -> robe -> base bay, and the face -> robe
path = B.wire_path()
check(len(path.Solids()) == 1, f"wire path is one continuous channel ({len(path.Solids())} pieces)")
for name, pt in B.WIRE_ENDS.items():
    import cadquery as cq
    check(path.isInside(cq.Vector(*pt)), f"wire path reaches the {name}")

check("too thin" not in report.lower(), "no feature measured thinner than agreed")
print("OK" if not fails else f"FAILED {len(fails)}")
sys.exit(1 if fails else 0)
