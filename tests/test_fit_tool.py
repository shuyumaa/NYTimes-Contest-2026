"""The figure fit checker (minis/fit_check.py) on made-up figures: a plain one that fits, and one
that breaks each rule in the docs/characters.md fit table. Run: python3 -m pytest tests/test_fit_tool.py"""
import importlib.util
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fit_check", ROOT / "minis" / "fit_check.py")
fit_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fit_check)


def figure(base_d=32.0, height=40.0, body_w=20.0, pocket=True, offset=(0.0, 0.0)):
    """A base disc with a 5 x 2 mm magnet pocket in the underside, and a box body on top."""
    base = trimesh.creation.cylinder(radius=base_d / 2, height=3.0, sections=96)
    base.apply_translation((0, 0, 1.5))
    body = trimesh.creation.box((body_w, body_w * 0.6, height - 3.0))
    body.apply_translation((offset[0], offset[1], 3.0 + (height - 3.0) / 2 - 0.2))
    m = trimesh.boolean.union([base, body])
    if pocket:
        hole = trimesh.creation.cylinder(radius=2.6, height=4.4, sections=48)
        m = trimesh.boolean.difference([m, hole])
    return m


def write(tmp_path, mesh, name="fig.stl"):
    p = tmp_path / name
    mesh.export(p)
    return p


def test_reads_the_fit_table():
    rows = fit_check.fit_table()
    assert rows["The Apprentice"] == {"base": 32, "tall": 45.0, "wide": 38.0, "cellar": True}
    assert rows["The Faceless Seer"]["base"] == 60
    assert len(rows) == 7


def test_a_figure_that_fits_passes(tmp_path):
    report = fit_check.check("The Apprentice", write(tmp_path, figure()))
    assert report.ok, report.lines


def test_too_tall_fails(tmp_path):
    report = fit_check.check("The Apprentice", write(tmp_path, figure(height=47.0)))
    assert not report.ok
    assert any("tall" in l and "FAIL" in l for l in report.lines)


def test_too_wide_fails(tmp_path):
    report = fit_check.check("The Archivist", write(tmp_path, figure(body_w=30.0, offset=(6.0, 0.0))))
    assert not report.ok
    assert any("wide" in l and "FAIL" in l for l in report.lines)


def test_wrong_base_fails(tmp_path):
    report = fit_check.check("The Apprentice", write(tmp_path, figure(base_d=34.0)))
    assert not report.ok
    assert any("base" in l and "FAIL" in l for l in report.lines)


def test_missing_magnet_pocket_fails(tmp_path):
    report = fit_check.check("The Apprentice", write(tmp_path, figure(pocket=False)))
    assert not report.ok
    assert any("magnet" in l and "FAIL" in l for l in report.lines)


def test_a_model_in_metres_is_caught(tmp_path):
    m = figure()
    m.apply_scale(0.001)
    report = fit_check.check("The Apprentice", write(tmp_path, m))
    assert not report.ok
    assert any("units" in l for l in report.lines)
