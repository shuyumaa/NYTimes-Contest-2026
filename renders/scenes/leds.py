"""Where every LED sits at the film pose, in world mm -> renders/scenes/leds.json.
The scene renders put a small light at each, so the glow on camera is where the real LEDs are.
Run: cad run renders/scenes/leds.py
"""
import json
import build123d  # noqa: F401  (cad run adds the build123d integration)
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tower"))
import spec as S  # noqa: E402
import assembly as T  # noqa: E402
from rooms import hall_of_echoes as F1, scriptorium as F2, camera_obscura as F3, battlements as F4, dungeon as DG  # noqa: E402

KIND = {1: ("pool", "cyan"), 2: ("candle", "flicker"), 3: ("lantern", "warm"), 4: ("lantern", "warm")}
out = []
for n, m in {1: F1, 2: F2, 3: F3, 4: F4}.items():
    a = math.radians(S.click_angle(T.FILM_CLICKS[n]))
    for p in m.LED_PATHS:
        x, y, z = p[0]
        out.append({"room": n, "kind": KIND[n][0], "colour": KIND[n][1],
                    "at": [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z + S.floor_z(n)]})
for p in F3.WALL_LED_PATHS:
    x, y, z = p[0]
    out.append({"room": 3, "kind": "lens", "colour": "amber", "at": [x, y, z + S.floor_z(3)]})
for p in DG.WALL_LED_PATHS:
    x, y, z = p[0]
    out.append({"room": 0, "kind": "torch", "colour": "flicker", "at": [x, y, z + 3.0]})
(Path(__file__).parent / "leds.json").write_text(json.dumps(out, indent=1))
print(len(out), "LEDs written")
