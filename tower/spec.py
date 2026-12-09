"""Every shared size of the Tower of 2026, in one place (mm, degrees).

Change a number here and every part follows. Source: docs/superpowers/specs/2026-12-09-tower-of-2026-design.md
"""

# --- printer -------------------------------------------------------------------
BED = (246.0, 246.0, 250.0)          # Bambu P2S usable volume

# --- tower ---------------------------------------------------------------------
FLOOR_D = 220.0                      # every floor's diameter
FLOOR_H = 90.0                       # one floor, disc to the top of its wall
DISC_T = 6.0                         # floor disc thickness
CLEAR_H = 80.0                       # inside height the 24 mm lens needs
CELLAR_H = 50.0                      # fixed dungeon base
ROOF_H = 25.0                        # lift-off roof
RUN_GAP = 0.5                        # running clearance between stacked floors
WALL_OD = 240.0                      # fixed outer stone shell (the floors turn inside it)
WALL_T = 8.0
WALL_H = FLOOR_H + RUN_GAP           # one wall section = one floor pitch
OPEN_DEG = 90.0                      # open front, toward the camera
OPEN_DIR_DEG = 270.0                 # camera stands on -Y

# --- spindle and bearings --------------------------------------------------------
SPINDLE_D = 8.0                      # steel rod
BEARING_D = 22.0                     # 608 bearing: 8 x 22 x 7
BEARING_W = 7.0

# --- click positions -------------------------------------------------------------
CLICKS = 8
CLICK_MAG = (6.0, 3.0)               # magnet diameter, height
CLICK_R = 18.0                       # radius of the click magnets around the spindle

# --- board sockets and pieces -----------------------------------------------------
SOCKETS = 8
SOCKET_D = 33.0
SOCKET_R = 64.0                      # ring of sockets around the spindle (72 left no room for stairs)
STAIR_BAND = (82.0, 106.0)           # radii the stairs and stair holes use
COLUMN_BASE_D = 60.0                 # stone foot of the central column, on every disc
PIECE_MAG = (5.0, 2.0)
PIECE_BASE_D = 32.0
BOSS_BASE_D = 60.0

# --- fits (per side) -------------------------------------------------------------
FIT = {"press": 0.10, "snug": 0.15, "slide": 0.20, "rotate": 0.25}
PLA_ADJ = -0.05


def floor_z(n: int) -> float:
    """Height of the bottom of rotating floor n (1..4). The cellar sits at 0."""
    if not 1 <= n <= 4:
        raise ValueError(f"floor {n} does not exist (1..4)")
    return CELLAR_H + RUN_GAP + (n - 1) * (FLOOR_H + RUN_GAP)


def click_angle(k: int) -> float:
    """Angle of click position k, 0 = stair facing +X, counter-clockwise."""
    return (k % CLICKS) * 360.0 / CLICKS
