"""Task 8 check: the whole tower stacks, turns and can be seen into.  Run: cad run tests/check_tower.py

- exact interference at the 8 "all floors at click k" poses and 16 random mixes (seeded);
- each rotating floor keeps >= RUN_GAP from the next one (at three poses);
- the tower is at most 450 mm tall;
- from each floor's lens (24 mm, 210 mm in front of the open edge) a sight line to the room centre
  is clear at click 0, and a lens snapshot per floor is saved to renders/lens/ to be looked at.
"""
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tower"))
import build123d as bd  # noqa: E402
import spec as S  # noqa: E402
import assembly as T  # noqa: E402

fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def pose(ks):
    return json.dumps({f"floor{n}": S.click_angle(k) for n, k in zip(range(1, 5), ks)})


h = T.tower()
doc = h.id

# ---- 1. interference at 8 + 16 poses -----------------------------------------------------------
rng = random.Random(2026)
poses = [[k] * 4 for k in range(S.CLICKS)] + [[rng.randrange(S.CLICKS) for _ in range(4)] for _ in range(16)]
args = ["cad", "model", "interference", doc, "--json"]
for ks in poses:
    args += ["--pose", pose(ks)]
out = subprocess.run(args, capture_output=True, text=True)
try:
    rep = json.loads(out.stdout)
except json.JSONDecodeError:
    rep = None
    print(out.stdout[-2000:], out.stderr[-2000:])
check(rep is not None, "interference ran")
if rep is not None:
    m = rep.get("measurements", {})
    clashes, unmeasured = m.get("overlaps", []), m.get("unmeasured", [])
    for p in clashes[:12]:
        print("   ", json.dumps(p)[:240])
    check(len(m.get("poses", [])) == len(poses) + 1, f"all {len(poses)} poses taken ({len(m.get('poses', [])) - 1})")
    check(rep.get("ok") is True and not clashes, f"no parts share volume at as-built + {len(poses)} poses ({len(clashes)} pairs)")
    check(not unmeasured, f"every pair measured ({len(unmeasured)} not)")

# ---- 2. running gap between rotating floors ----------------------------------------------------
for ks in (poses[0], poses[3], poses[8]):
    for n in range(1, 4):
        a, b = T.rotating(n, ks[n - 1]), T.rotating(n + 1, ks[n])
        d = a.distance_to(b)
        check(d >= S.RUN_GAP - 1e-3, f"floor {n} to floor {n + 1} gap {d:.3f} >= {S.RUN_GAP} at clicks {ks}")

# ---- 3. height -----------------------------------------------------------------------------------
top = h.shape.bounding_box().max.Z
check(top <= 450.0, f"tower height {top:.1f} <= 450")

# ---- 4. the lens: which clicks see the room centre, the film pose, a snapshot per floor ----------
def blocked(n, k):
    cam, target = T.lens_camera(n)
    seg = bd.Vector(target[0], -T.ROOM_CENTRE_R, target[2]) - bd.Vector(cam)
    ray = bd.Solid.make_cylinder(1.0, seg.length, bd.Plane(origin=cam, z_dir=seg))
    near = list(T.rotating(n, k).leaves) + list(T.storey_fixed(n).leaves) + (list(T.crown().leaves) if n == 4 else [])
    hits = []
    for s in near:
        if s.bounding_box().overlaps(ray.bounding_box()):
            x = s & ray
            if x is not None and x.volume > 1e-6:
                hits.append(s.label or "?")
    return hits


lens_dir = ROOT / "renders" / "lens"
lens_dir.mkdir(parents=True, exist_ok=True)
for n in range(1, 5):
    clear = [k for k in range(S.CLICKS) if not blocked(n, k)]
    print(f"     floor {n}: the lens sees the room centre at clicks {clear}")
    check(T.FILM_CLICKS[n] in clear, f"floor {n}: film click {T.FILM_CLICKS[n]} is clear (blocked: {blocked(n, T.FILM_CLICKS[n])})")
    cam, target = T.lens_camera(n)
    camera = {"position": list(cam), "target": list(target), "up": [0, 0, 1]}
    display = {"camera": {"projection": "perspective", "focalLength": T.LENS_MM}}
    png = lens_dir / f"floor{n}_lens.png"
    r = subprocess.run(["cad", "model", "snapshot", doc, str(png), "--preview", "--pose", "film", "--camera", json.dumps(camera),
                        "--display", json.dumps(display)], capture_output=True, text=True)
    check(r.returncode == 0 and png.exists(), f"floor {n}: lens snapshot saved ({r.stderr.strip()[-160:]})")

print("FAILED" if fails else "OK", f"{len(fails)} failing")
sys.exit(1 if fails else 0)
