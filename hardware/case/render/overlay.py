"""Checks the button pads against the CoreInk's keys: each key face-on from M5Stack's enclosure model
(flush surface light, the recessed tongue mid grey, the slot dark), the pad's outline over it in red.
python overlay.py -> ../button-overlay.png   (needs model-coreink.stl, M5Stack's enclosure model)"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

dev = trimesh.load(HERE / "model-coreink.stl")      # in case coordinates (WALL = FLOOR = 2.5)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
S, STEP = 40, 0.05


def panel(title, key, face, axis, outward):
    """Looks at a wall of the CoreInk from outside: rays along -outward onto its face (axis 'y' for the
    top, 'x' for the right side); h along the wall to the right, z (the back) at the bottom."""
    (k0, k1), (z0, z1) = key["h"], key["z"]
    hs = np.arange(k0 - 3, k1 + 3, STEP)
    zs = np.arange(z1 + 3, z0 - 3, -STEP)
    O = np.array([((h, face + 3, z) if axis == "y" else (face + 3, h, z)) for z in zs for h in hs])
    D = np.tile((0, -1.0, 0) if axis == "y" else (-1.0, 0, 0), (len(O), 1))
    loc, ri, _ = dev.ray.intersects_location(O, D, multiple_hits=False)
    depth = np.full(len(O), np.inf)
    depth[ri] = face - loc[:, 1 if axis == "y" else 0]
    depth = depth.reshape(len(zs), len(hs))
    img = Image.new("RGB", (len(hs), len(zs)))
    a = np.zeros((len(zs), len(hs), 3), np.uint8)
    a[:] = (40, 42, 46)                                 # through or deep: the slot
    a[depth < 2.0] = (150, 155, 162)                    # recessed: the tongue and surround
    a[depth < 0.25] = (232, 232, 226)                   # flush: the face and the key
    img = Image.fromarray(a).resize((int(len(hs) * STEP * S), int(len(zs) * STEP * S)), Image.NEAREST)
    d = ImageDraw.Draw(img)
    px = lambda h, z: ((h - hs[0]) * S, (zs[0] - z) * S)   # noqa: E731
    for poly in case.key_outline(key).to_polygons():
        pts = [px(*p) for p in poly]
        d.line(pts + [pts[0]], fill=(217, 54, 43), width=3)
    out = Image.new("RGB", (img.width + 40, img.height + 60), (244, 244, 242))
    ImageDraw.Draw(out).text((20, 10), title, font=bold, fill=(30, 30, 30))
    out.paste(img, (20, 50))
    return out


a = panel("Top button", case.TOP_KEY, case.WALL + case.DEV_H, "y", +1)
b = panel("Side (power) button", case.SIDE_KEY, case.WALL + case.DEV_W, "x", +1)
W = a.width + b.width + 60
sheet = Image.new("RGB", (W, max(a.height, b.height) + 150), (244, 244, 242))
d = ImageDraw.Draw(sheet)
d.text((20, 15), "The pads over the CoreInk's keys, seen face-on from outside", font=bold, fill=(30, 30, 30))
d.text((20, 52), "From M5Stack's model: flush surface light, recessed tongue and surround grey, slot dark. "
       "The pad's outline in red.", font=reg, fill=(90, 90, 90))
d.text((20, 78), "Along the wall to the right; the CoreInk's back at the bottom of each.", font=reg, fill=(90, 90, 90))
sheet.paste(a, (20, 115))
sheet.paste(b, (40 + a.width, 115))
sheet.save(HERE.parent / "button-overlay.png")
print("wrote button-overlay.png")
