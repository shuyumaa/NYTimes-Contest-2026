"""05/06 arms - the Seer's sleeves and hands, made from a stick skeleton and printed flat (Blender engine).

Local frame: the plate is XY, the relief rises in +Z, the flat back (Z = 0) lies on the bed and against the
robe. x runs forward from the shoulder; `down` is the sign of y that means downward in the assembled pose.
Each skeleton point sits 0.55 r above the bed, so after the flat cut a finger of radius r keeps 1.55 r of
height: 0.8 mm tendrils stay 1.24 mm thick and 1.6 mm wide."""
import math

import blenderkit as bk

P = bk.params()
side = P["side"]                       # "left" (open hand of tendrils) or "right" (cradles the orb)
down = P["down"]
fingers = P["fingers"]                 # [(angle°, length, curl°)]
palm = P["palm"]                       # (x, y_down)
pts, radii, edges = [], [], []


def add(x, yd, r, parent=None):
    pts.append((x, down * yd, 0.55 * r))
    radii.append(r)
    i = len(pts) - 1
    if parent is not None:
        edges.append((parent, i))
    return i


sh = add(0.0, 0.0, 5.6)
a = add(4.0, 5.0, 5.0, sh)                       # the sleeve falls in a heavy bell to the elbow
el = add(P["elbow"][0], P["elbow"][1], 4.2, a)
cuff = add((P["elbow"][0] + P["wrist"][0]) / 2 + 1.5, (P["elbow"][1] + P["wrist"][1]) / 2 + 1.0, 5.2, el)   # wide medieval cuff
wr = add(P["wrist"][0], P["wrist"][1], 2.3, cuff)
pm = add(palm[0], palm[1], 3.2, wr)
for ang, L, curl in fingers:
    prev, x, y, a0 = pm, palm[0], palm[1], math.radians(ang)
    segs = 4
    for k in range(segs):
        a0 += math.radians(curl) / segs
        step = L / segs
        x, y = x + step * math.cos(a0), y + step * math.sin(a0)
        r = 1.15 - 0.35 * (k + 1) / segs          # 1.15 at the knuckle to 0.8 at the tip
        prev = add(x, y, r, prev)
ob = bk.skin(pts, edges, radii, name=side, voxel=0.22, subdiv=2)

bk.save(ob)
