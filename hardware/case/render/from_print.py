"""Puts the printable STLs (../stoprock-case-tub.stl, ../stoprock-case-bezel.stl) back into model
coordinates as model-tub.stl and model-bezel.stl, so the renders show the files that are actually sent
to print, even when those were edited outside case.py.   python from_print.py [tub] [bezel]   (then shoot.js, sheets.py)

The printable files are the model moved so their lowest corner is at the origin. Going back: the tub's
outer back is at z = -(its height - case.CT) (the back's thickness beyond the floor); the bezel's tab is
flush with the right wall (x max = CW), it is centred on the case in y, and its back is on the device's
front face (z = DEV_Z1)."""
from pathlib import Path
import sys

import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

which = sys.argv[1:] or ["tub", "bezel"]
parts = {}
if "tub" in which:
    parts["tub"] = tub = trimesh.load(HERE.parent / "stoprock-case-tub.stl")
    tub.apply_translation((0, 0, -tub.bounds[0][2] - (tub.extents[2] - case.CT)))
if "bezel" in which:
    parts["bezel"] = bez = trimesh.load(HERE.parent / "stoprock-case-bezel.stl")
    b = bez.bounds
    bez.apply_translation((case.CW - b[1][0], case.CH / 2 - (b[0][1] + b[1][1]) / 2, case.DEV_Z1 - b[0][2]))
for name, m in parts.items():
    m.export(HERE / f"model-{name}.stl")
    print(f"wrote model-{name}.stl: x {m.bounds[0][0]:.2f}..{m.bounds[1][0]:.2f}  y {m.bounds[0][1]:.2f}..{m.bounds[1][1]:.2f}  z {m.bounds[0][2]:.2f}..{m.bounds[1][2]:.2f}")
