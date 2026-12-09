"""Task 6 check: Hall of Echoes (floor 1) and Scriptorium (floor 2).  Run: cad run tests/check_rooms_12.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from room_rules import room_checks, finish  # noqa: E402
from rooms import hall_of_echoes, scriptorium  # noqa: E402

room_checks(1, hall_of_echoes)
room_checks(2, scriptorium)
finish()
