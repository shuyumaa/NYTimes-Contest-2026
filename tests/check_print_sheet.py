"""Task 15: the print sheet and the shot list.  python -m pytest tests/check_print_sheet.py -v

- every tower export (.3mf) sits on exactly one plate of docs/print_sheet.md;
- no part is wider than the P2S plate (246 × 246) or taller than 250, and each plate's parts fit its area;
- the grams on the sheet aren't under the mesh estimate, and each filament's total stays within what
  the spec says to buy;
- characters are left as empty slots for Sean's own files;
- every shot in docs/shot_list.md names its lens, aperture, distance and riser, and every chapter has one.
"""
import re
from pathlib import Path

import pytest
import trimesh

ROOT = Path(__file__).resolve().parent.parent
SHEET = ROOT / "docs" / "print_sheet.md"
SHOTS = ROOT / "docs" / "shot_list.md"
PLATE = (246.0, 246.0, 250.0)
BUY = {   # grams, from the spec's §7 table (the lower figure where it gives a range)
    "PLA Matte Charcoal": 2000, "PLA Matte Ash Grey": 2000, "PLA Matte Dark Brown": 1000,
    "PLA Matte Ivory White": 1000, "PLA Translucent Cyan": 500, "PLA Translucent Clear": 500,
    "PETG HF Black": 1000,
}
DENSITY = {"PLA": 1.24, "PETG": 1.27}
FILL = 0.45            # walls + 15 % infill, as a share of the solid volume
CHARACTERS = ["Faceless Seer", "Apprentice", "Blank Piece", "Echo Wisp", "Archivist", "Echo Smith", "Obscura Keeper"]
NOT_TOWER = ("ai_piece/",)   # the opening's first piece, a character: Sean's now


def exports():
    return sorted(str(p.relative_to(ROOT / "exports")) for p in (ROOT / "exports").rglob("*.3mf")
                  if not str(p.relative_to(ROOT / "exports")).startswith(NOT_TOWER))


def plates():
    text = SHEET.read_text()
    sec = re.search(r"^## Plates\n(.*?)(?=^## )", text, re.S | re.M)
    assert sec, "print_sheet.md has no '## Plates' section"
    rows = []
    for line in sec.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7 or not cells[0] or cells[0].startswith(("Plate", "---")):
            continue
        plate, files, count, filament, settings, supports, grams = cells[:7]
        rows.append(dict(plate=plate, files=re.findall(r"`([^`]+\.3mf)`", files), count=int(count),
                         filament=filament, supports=supports, grams=int(re.sub(r"\D", "", grams))))
    return rows


def mesh(rel):
    m = trimesh.load(ROOT / "exports" / rel, force="mesh")
    return m


def test_every_export_on_exactly_one_plate():
    seen = [f for r in plates() for f in r["files"]]
    for f in exports():
        assert seen.count(f) == 1, f"{f} is on {seen.count(f)} plates"
    for f in seen:
        assert (ROOT / "exports" / f).exists(), f"plate lists {f}, which is not exported"


def test_plates_fit_the_p2s():
    for r in plates():
        area = 0.0
        for f in r["files"]:
            x, y, z = sorted(mesh(f).extents[:2], reverse=True) + [mesh(f).extents[2]]
            assert x <= PLATE[0] and y <= PLATE[1] and z <= PLATE[2], f"{f}: {x:.0f} × {y:.0f} × {z:.0f} mm will not fit"
            area += x * y
        full = PLATE[0] * PLATE[1] * 0.85
        if len(r["files"]) > 1:
            assert area <= full, f"plate '{r['plate']}' is too full ({area:.0f} mm²)"
        elif r["count"] > 1 and area * r["count"] > full:
            assert "one per plate" in r["supports"], f"plate '{r['plate']}': {r['count']} copies won't share a plate; say 'one per plate'"


def estimate(r):
    kind = "PETG" if r["filament"].startswith("PETG") else "PLA"
    v = sum(abs(mesh(f).volume) for f in r["files"]) / 1000.0
    return v * DENSITY[kind] * FILL * r["count"]


def test_grams_are_not_undercounted():
    for r in plates():
        est = estimate(r)
        assert r["grams"] >= 0.8 * est, f"plate '{r['plate']}': {r['grams']} g on the sheet, the mesh says ≈ {est:.0f} g"


def test_filament_within_purchase():
    total = {}
    for r in plates():
        assert r["filament"] in BUY, f"plate '{r['plate']}': '{r['filament']}' is not on the spec's buying list"
        total[r["filament"]] = total.get(r["filament"], 0) + r["grams"]
    for k, g in total.items():
        assert g <= BUY[k], f"{k}: {g} g needed, the spec buys {BUY[k]} g"


def test_character_slots_left_for_sean():
    text = SHEET.read_text()
    sec = re.search(r"^## Characters.*?(?=^## |\Z)", text, re.S | re.M)
    assert sec, "no '## Characters' section"
    for c in CHARACTERS:
        assert c in sec.group(0), f"no slot for the {c}"
    assert ".3mf`" not in sec.group(0), "character slots must stay empty: Sean adds his own files"


def test_shot_list():
    text = SHOTS.read_text()
    rows = [l for l in text.splitlines() if l.startswith("|") and not re.match(r"\|\s*(Shot|---)", l)]
    assert len(rows) >= 12, f"only {len(rows)} shots"
    for l in rows:
        assert re.search(r"\b\d{2} mm\b", l), f"no focal length: {l[:60]}"
        assert re.search(r"f/\d", l), f"no aperture: {l[:60]}"
        assert re.search(r"\b0?\.\d+ m\b|\b\d(\.\d+)? m\b", l), f"no distance: {l[:60]}"
        assert re.search(r"riser|on the table", l, re.I), f"no riser: {l[:60]}"
        focal = [int(x) for x in re.findall(r"\b(\d{2}) mm\b", l)]
        assert any(24 <= f <= 70 for f in focal), f"focal length outside the 24-70 GM II: {l[:60]}"
    for ch in ["Opening", "Chapter 1", "Chapter 2", "Chapter 3", "Chapter 4", "Ending"]:
        assert f"## {ch}" in text, f"shot list has no {ch}"
