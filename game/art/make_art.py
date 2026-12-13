"""Crop the card and rulebook art from our own tower renders (renders/scenes/*.png), and write
SOURCES.md, which lists where every picture came from.  python game/art/make_art.py

Each crop: name -> (render, centre x, centre y, width as a share of the render, aspect w/h).
Nothing is drawn or generated here: every pixel is a render of the modelled tower."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCENES = ROOT / "renders" / "scenes"

CROPS = {
    # Answers: windows onto the Hall (aspect of the 53 × 41 mm window)
    "hall-pool": ("hall.png", 0.55, 0.63, 0.40, 1.29),
    "hall-stair": ("hall.png", 0.84, 0.56, 0.32, 1.29),
    "hall-floor": ("hall.png", 0.48, 0.78, 0.46, 1.29),
    "hall-pillars": ("hall.png", 0.40, 0.42, 0.50, 1.29),
    # Pages: small square vignettes from the Scriptorium
    "scriptorium-shelves": ("scriptorium.png", 0.17, 0.26, 0.24, 1.0),
    "scriptorium-desk": ("scriptorium.png", 0.10, 0.60, 0.22, 1.0),
    "scriptorium-candles": ("scriptorium.png", 0.28, 0.41, 0.16, 1.0),
    # Seer: the cellar under the throne (55 × 38 mm window)
    "dungeon-cellar": ("dungeon.png", 0.50, 0.55, 0.70, 1.45),
    "dungeon-throne": ("hero.png", 0.27, 0.80, 0.20, 1.45),
    # Backs: the room itself, portrait 69 × 94 mm (with bleed)
    "back-answer": ("hall.png", 0.82, 0.55, 0.40, 0.734),
    "back-page": ("scriptorium.png", 0.20, 0.40, 0.40, 0.734),
    "back-moment": ("obscura.png", 0.24, 0.45, 0.40, 0.734),
    "back-seer": ("dungeon.png", 0.40, 0.55, 0.40, 0.734),
    # The Seer track: the whole tower, floors stacked, so the reach token sits on a floor (55 × 108 mm)
    "track-tower": ("hero.png", 0.500, 0.491, 0.271, 0.51),
    # Rulebook
    "rule-cover": ("hero.png", 0.48, 0.48, 0.52, 1.12),
    "rule-hall": ("hall.png", 0.52, 0.50, 0.60, 1.5),
    "rule-scriptorium": ("scriptorium.png", 0.50, 0.50, 0.60, 1.5),
    "rule-obscura": ("obscura.png", 0.45, 0.50, 0.60, 1.5),
    "rule-battlements": ("battlements.png", 0.55, 0.50, 0.60, 1.5),
}


def crop(src, cx, cy, wf, aspect, out_w=1000):
    im = Image.open(SCENES / src).convert("RGB")
    W, H = im.size
    w = wf * W
    h = w / aspect
    if h > H:
        h, w = H, H * aspect
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    c = im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))
    return c.resize((out_w, round(out_w / aspect)), Image.LANCZOS)


def main():
    rows = []
    for name, (src, cx, cy, wf, a) in CROPS.items():
        crop(src, cx, cy, wf, a).save(HERE / f"{name}.png", optimize=True)
        rows.append(f"| `{name}.png` | `renders/scenes/{src}` | centre ({cx:.2f}, {cy:.2f}), {wf:.0%} of the width |")
    (HERE / "SOURCES.md").write_text(
        "# Where the card and rulebook art comes from\n\n"
        "Every picture is a crop of one of our own renders of the modelled tower, made by "
        "`game/art/make_art.py`. None is drawn, traced or generated. Re-run the script after the renders change.\n\n"
        "Character art is not here. The cards keep empty, framed slots for Sean's own art, and Moments keep slots "
        "for his own film stills.\n\n"
        "| Art | Render | Crop |\n| --- | --- | --- |\n" + "\n".join(rows) + "\n")
    print(f"{len(rows)} crops written")


if __name__ == "__main__":
    main()
