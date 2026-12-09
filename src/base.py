"""The shared base every game piece stands on (see PLAN.md, section 1)."""
import build123d as bd
from cad import model

BASE_D = 32.0      # base diameter
BASE_H = 6.0       # base height (5 -> 6 so a slot fits above the magnet)
CHAMFER = 1.2      # top edge chamfer
MAGNET_D = 5.2     # magnet pocket (5 x 2 mm magnet + clearance)
MAGNET_H = 2.2


def piece_base(color="#d9d9d9"):
    base = bd.Cylinder(BASE_D / 2, BASE_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    top = base.edges().sort_by(bd.Axis.Z)[-1]
    base = bd.chamfer(top, CHAMFER)
    pocket = bd.Cylinder(MAGNET_D / 2, MAGNET_H, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    base = base - pocket
    base.label = "base"
    base.color = color
    return base


@model
def base():
    return piece_base()


if __name__ == "__main__":
    base()
