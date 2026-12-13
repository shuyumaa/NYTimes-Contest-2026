"""Re-export the printable tower parts after a model change.  cad run exports/export_parts.py [prefix]
Each line: export file -> module, model.  STEP files are reference copies for other CAD programs."""
import importlib

import build123d  # noqa: F401  (tells cad run to add its build123d integration)
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tower"))

PARTS = {
    "hub/collar_floors_2_4.3mf": ("hub", "collar_floors_2_4"),
    "cellar/cellar_print.3mf": ("cellar", "cellar_print"),
    "cellar/portcullis_print.3mf": ("cellar", "portcullis_print"),
    "cellar/cellar_with_lid_and_portcullis.step": ("cellar", "cellar"),
    "rooms/cellar_dressed.step": ("rooms.dungeon", "cellar_dressed"),
    "rooms/hall_01_pool_basin.3mf": ("rooms.hall_of_echoes", "hall_01_pool_basin"),
    "rooms/hall_02_pool_with_inlay.3mf": ("rooms.hall_of_echoes", "hall_02_pool_inlay"),
    "rooms/hall_03_pillars.3mf": ("rooms.hall_of_echoes", "hall_03_pillars"),
    "rooms/hall_04_rune_arch.3mf": ("rooms.hall_of_echoes", "hall_04_rune_arch"),
    "rooms/hall_05_broken_column.3mf": ("rooms.hall_of_echoes", "hall_05_broken_column"),
    "rooms/hall_06_rubble.3mf": ("rooms.hall_of_echoes", "hall_06_rubble"),
    "rooms/floor1.step": ("rooms.hall_of_echoes", "floor1"),
    "rooms/scriptorium_01_candelabrum.3mf": ("rooms.scriptorium", "scriptorium_01_candelabrum"),
    "rooms/scriptorium_02_lectern.3mf": ("rooms.scriptorium", "scriptorium_02_lectern"),
    "rooms/scriptorium_03_chest_and_books.3mf": ("rooms.scriptorium", "scriptorium_03_chest_and_books"),
    "rooms/scriptorium_04_shelves.3mf": ("rooms.scriptorium", "scriptorium_04_shelves"),
    "rooms/scriptorium_05_railing.3mf": ("rooms.scriptorium", "scriptorium_05_railing"),
    "rooms/floor2.step": ("rooms.scriptorium", "floor2"),
    "rooms/obscura_01_lens_port.3mf": ("rooms.camera_obscura", "obscura_01_lens_port"),
    "rooms/obscura_02_screen.3mf": ("rooms.camera_obscura", "obscura_02_screen"),
    "rooms/obscura_04_map_table.3mf": ("rooms.camera_obscura", "obscura_04_map_table"),
    "rooms/obscura_print_portraits.3mf": ("rooms.camera_obscura", "obscura_print_portraits"),
    "rooms/floor3.step": ("rooms.camera_obscura", "floor3"),
    "rooms/battlements_04_stone.3mf": ("rooms.battlements", "battlements_04_stone"),
    "rooms/battlements_print_crane.3mf": ("rooms.battlements", "battlements_print_crane"),
    "rooms/battlements_print_plinth.3mf": ("rooms.battlements", "battlements_print_plinth"),
    "rooms/battlements_print_scaffolds.3mf": ("rooms.battlements", "battlements_print_scaffolds"),
    "rooms/floor4.step": ("rooms.battlements", "floor4"),
}

if __name__ == "__main__":
    pick = sys.argv[1] if len(sys.argv) > 1 else ""
    for out, (mod, fn) in PARTS.items():
        if not out.startswith(pick):
            continue
        handle = getattr(importlib.import_module(mod), fn)()
        kw = {} if out.endswith(".step") else {"tolerance": 0.02}
        handle.export(str(ROOT / "exports" / out), **kw)
        print("exported", out)
