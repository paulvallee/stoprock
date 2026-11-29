"""The rocker window and the dial fill against the CoreInk: a section across the dial, a print layer
through the fill, and views.   python dial.py -> ../dial-mockup.png
(needs model-coreink.stl; after node shoot.js rocker dial-front)"""
from pathlib import Path
import sys

import trimesh
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

BG, TUB, BEZ, DEV = (244, 244, 242), (70, 75, 84), (110, 116, 126), (200, 207, 216)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
tub = case.to_trimesh(case.tub())
bez = case.to_trimesh(case.bezel())
dev = trimesh.load(HERE / "model-coreink.stl")
S = 40


def loops(mesh, origin, normal, axes):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    return [] if sec is None else [p[:, axes] for p in sec.discrete]


def fill(img, polys, col, px):
    mask = Image.new("1", img.size, 0)
    for poly in polys:
        one = Image.new("1", img.size, 0)
        ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    img.paste(Image.new("RGB", img.size, col), (0, 0), mask)


def drawing(title, origin, normal, axes, a0, a1, b0, b1, labels, foot, flip=False):
    pad = 20
    img = Image.new("RGB", (int((a1 - a0) * S) + 2 * pad + 500, int((b1 - b0) * S) + 2 * pad + 80), BG)
    px = (lambda a, b: (pad + (a - a0) * S, 50 + pad + (b - b0) * S)) if flip else \
         (lambda a, b: (pad + (a - a0) * S, 50 + pad + (b1 - b) * S))
    fill(img, loops(dev, origin, normal, axes), DEV, px)
    fill(img, loops(tub, origin, normal, axes), TUB, px)
    fill(img, loops(bez, origin, normal, axes), BEZ, px)
    d = ImageDraw.Draw(img)
    x_end = pad + (a1 - a0) * S
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([0, 0, pad - 1, img.height], fill=BG)
    d.rectangle([x_end, 0, img.width, img.height], fill=BG)
    d.rectangle([0, 50 + pad + (b1 - b0) * S, img.width, img.height], fill=BG)
    d.text((pad, 10), title, font=bold, fill=(30, 30, 30))
    ex, ty = x_end + 40, None
    for a, b, text in sorted(labels, key=lambda L: px(L[0], L[1])[1]):
        ax_, ay = px(a, b)
        ty = ay if ty is None else max(ay, ty + 24)
        d.line([(ax_, ay), (ex - 25, ay), (ex, ty)], fill=(140, 140, 140), width=1)
        d.ellipse([ax_ - 4, ay - 4, ax_ + 4, ay + 4], fill=(230, 80, 40))
        d.text((ex + 6, ty - 9), text, font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), foot, font=small, fill=(100, 100, 100))
    return img


rk, df = case.ROCKER, case.DIAL_FILL
wall_in = case.CW / 2 + case.CAV_W / 2
zw0 = rk["cz"] - rk["t"] / 2
a = drawing("Across the dial (y = its middle)", (0, rk["cy"], 0), (0, 1, 0), [0, 2], 34, 47, 3, 23.5, [
    (wall_in - 1.0, df["z_top"] - 1.2, "dial fill: in the CoreInk's channel above the wheel"),
    (wall_in + 1.5, zw0 + 1.0, f"window: slot + {case.ROCKER_MARGIN:g} mm at the ends and top, chamfer {case.ROCKER_CHAMFER:g} mm"),
    (wall_in + 1.2, df["z_wall"] + 2.5, "the wall above the window: whole up to the front"),
    (wall_in - 0.6, df["z_wall"] + 0.7, "the fill's 45-degree underside"),
    (wall_in - 0.5, case.dev(z=9.95), "the dial wheel's slot (the wheel isn't in M5Stack's model)"),
    (wall_in - 3.5, df["z_top"] + 1.2, "bezel: now resting on the fill"),
    (wall_in - 5.0, case.dev(z=6.0), "CoreInk"),
    (wall_in + 1.2, case.ROCKER_BEVEL - (wall_in + 1.2) - 0.3, "window's bottom: the CoreInk's 45-degree slope, carried on"),
], "The case's outside to the right; up is the CoreInk's front (and the print direction).")
zl = (df["z_wall"] + df["z_top"]) / 2 + 1.0
b = drawing("A print layer through the fill", (0, 0, zl), (0, 0, 1), [0, 1], 34, 47, 24, 53, [
    (wall_in - 1.0, (df["y"][0] + df["y"][1]) / 2, "dial fill, 0.2 mm off the CoreInk's channel"),
    (wall_in + 1.2, (df["y"][0] + df["y"][1]) / 2 + 6, "right wall"),
    (wall_in - 5.0, (df["y"][0] + df["y"][1]) / 2 - 6, "CoreInk"),
], "Seen from the front; the case's outside to the right, the top of the case up.")
W = a.width + b.width + 30
s = Image.new("RGB", (W, max(a.height, b.height) + 140 + 580), BG)
d = ImageDraw.Draw(s)
d.text((20, 15), "stoprock case: the rocker window and the dial fill", font=bold, fill=(30, 30, 30))
d.text((20, 52), "The window is centred on the dial wheel's slot: its ends and top 1.5 mm off it and chamfered evenly, its bottom the CoreInk's "
       "own 45-degree slope carried on; a block fills the CoreInk's", font=reg, fill=(90, 90, 90))
d.text((20, 80), "cut-back channel above the wheel, so the case rests on the CoreInk there and the bezel has something to sit on.",
       font=reg, fill=(90, 90, 90))
s.paste(a, (10, 120))
s.paste(b, (20 + a.width, 120))
y = 130 + max(a.height, b.height)
for i, (v, label) in enumerate((("rocker", "The right side"), ("dial-front", "From the front, bezel off: the fill in the channel"))):
    im = Image.open(HERE / f"view-{v}.png").convert("RGB")
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    s.paste(im, (20 + i * (im.width + 20), y))
    d.text((20 + i * (im.width + 20) + im.width // 2, y + im.height + 8), label, font=reg, fill=(40, 40, 40), anchor="ma")
s.save(HERE.parent / "dial-mockup.png")
print("wrote dial-mockup.png", s.size)
