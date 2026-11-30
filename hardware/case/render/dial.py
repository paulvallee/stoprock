"""The rocker opening, its top formed by the bezel: a section across the dial and views.
python dial.py -> ../dial-mockup.png   (needs model-coreink.stl; after node shoot.js side-face side-face-tilt tab-exploded)"""
from pathlib import Path
import sys

import trimesh
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

BG, TUB, BEZ, DEV = (244, 244, 242), (70, 75, 84), (120, 126, 136), (200, 207, 216)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
tub, bez = case.tub(), case.bezel() + case.dial_wedge()
dev = trimesh.load(HERE / "model-coreink.stl")
S = 40


def fill(img, polys, col, px):
    mask = Image.new("1", img.size, 0)
    for poly in polys:
        one = Image.new("1", img.size, 0)
        ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    img.paste(Image.new("RGB", img.size, col), (0, 0), mask)


def section(y):
    """Across the dial at y: x to the right (the outside), z up (the front); manifold slices for the case."""
    a0, a1, b0, b1 = 34, 47, 2.5, 23.5
    pad = 20
    img = Image.new("RGB", (int((a1 - a0) * S) + 2 * pad + 520, int((b1 - b0) * S) + 2 * pad + 80), BG)
    px = lambda a, b: (pad + (a - a0) * S, 50 + pad + (b1 - b) * S)   # noqa: E731
    sec = dev.section(plane_origin=(0, y, 0), plane_normal=(0, 1, 0))
    fill(img, [p[:, [0, 2]] for p in sec.discrete], DEV, px)
    for m, col in ((tub, TUB), (bez, BEZ)):     # turned so y is the slicing axis: (x, y, z) -> (x, -z, y)
        polys = m.rotate((90, 0, 0)).slice(y).to_polygons()
        fill(img, [[(p[0], -p[1]) for p in poly] for poly in polys], col, px)
    d = ImageDraw.Draw(img)
    x_end = pad + (a1 - a0) * S
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([x_end, 0, img.width, img.height], fill=BG)
    d.rectangle([0, 50 + pad + (b1 - b0) * S, img.width, img.height], fill=BG)
    d.text((pad, 10), "Across the dial, through the wheel's middle", font=bold, fill=(30, 30, 30))
    sz = case.CI["right"]["dial_channel"]["wheel_slot_z"]
    zs0, zs1 = case.dev(z=sz[0]), case.dev(z=sz[1])
    labels = [(case.CW - 0.3, case.CT - 0.25, "the bezel, out to the case's outside along the dial"),
              (44.0, 44.0 - 24.6 + 0.4, "its underside: the 45-degree slope, mirrored"),
              (41.2, 17.6, "the dial wedge, glued under the bezel: the slope carried down"),
              (40.8, (zs0 + zs1) / 2, "the dial wheel's slot (the wheel isn't in M5Stack's model)"),
              (44.0, case.ROCKER_BEVEL - 44.0 - 0.4, "the tub: the CoreInk's 45-degree slope, carried on"),
              (38.0, 17.0, "CoreInk: its channel wall above the wheel"),
              (38.0, 6.0, "CoreInk")]
    ex, ty = x_end + 40, None
    for a, b, text in sorted(labels, key=lambda L: px(L[0], L[1])[1]):
        ax_, ay = px(a, b)
        ty = ay if ty is None else max(ay, ty + 24)
        d.line([(ax_, ay), (ex - 25, ay), (ex, ty)], fill=(140, 140, 140), width=1)
        d.ellipse([ax_ - 4, ay - 4, ax_ + 4, ay + 4], fill=(230, 80, 40))
        d.text((ex + 6, ty - 9), text, font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), "Dark grey the tub, mid grey the bezel, light the CoreInk; the case's outside to the right, "
           "its front up.", font=small, fill=(100, 100, 100))
    return img


def layer(z):
    """A print layer through the wheel's middle: along the dial (y) up, x to the right (the outside)."""
    a0, a1, b0, b1 = 37.5, 46.5, 21.0, 56.0
    pad, S2 = 20, 24
    img = Image.new("RGB", (int((a1 - a0) * S2) + 2 * pad + 470, int((b1 - b0) * S2) + 2 * pad + 80), BG)
    px = lambda a, b: (pad + (a - a0) * S2, 50 + pad + (b1 - b) * S2)   # noqa: E731
    sec = dev.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
    fill(img, [p[:, :2] for p in sec.discrete], DEV, px)
    fill(img, tub.slice(z).to_polygons(), TUB, px)
    d = ImageDraw.Draw(img)
    x_end = pad + (a1 - a0) * S2
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([x_end, 0, img.width, img.height], fill=BG)
    d.rectangle([0, 50 + pad + (b1 - b0) * S2, img.width, img.height], fill=BG)
    d.text((pad, 10), "A print layer through the wheel", font=bold, fill=(30, 30, 30))
    y0, y1 = case.rocker_outline(43.8)[:2]
    labels = [(43.8, y1 + 0.3, "the end: the CoreInk's flare carried on"),
              (43.8, y0 - 0.3, "the other end, the same"),
              (39.0, 38.0, "CoreInk (the wheel's slot between its ends)"),
              (44.3, 54.0, "the tub's wall")]
    ex, ty = x_end + 40, None
    for a, b, text in sorted(labels, key=lambda L: px(L[0], L[1])[1]):
        ax_, ay = px(a, b)
        ty = ay if ty is None else max(ay, ty + 24)
        d.line([(ax_, ay), (ex - 25, ay), (ex, ty)], fill=(140, 140, 140), width=1)
        d.ellipse([ax_ - 4, ay - 4, ax_ + 4, ay + 4], fill=(230, 80, 40))
        d.text((ex + 6, ty - 9), text, font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), "Seen from the front; the top of the case up.", font=small, fill=(100, 100, 100))
    return img


a = section(case.ROCKER["cy"])
b = layer(case.dev(z=sum(case.CI["right"]["dial_channel"]["wheel_slot_z"]) / 2))
views = [("side-face", "The right side face-on, the CoreInk in (the wheel drawn in)"),
         ("side-face-tilt", "From above and in front"), ("tab-exploded", "The bezel lifted off: its tab along the dial")]
ims = []
for v, label in views:
    im = Image.open(HERE / f"view-{v}.png").convert("RGB")
    if v == "side-face":
        im = im.crop((0, 180, im.width, im.height - 180))
    ims.append((im.resize((im.width // 2, im.height // 2), Image.LANCZOS), label))
W = max(a.width + b.width + 40, sum(i.width for i, _ in ims) + 80)
H = 120 + max(i.height for i, _ in ims) + 50 + max(a.height, b.height) + 20
s = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(s)
d.text((20, 15), "stoprock case: the rocker opening, its top formed by the bezel", font=bold, fill=(30, 30, 30))
d.text((20, 52), "Below the wheel the tub carries on the CoreInk's 45-degree slope; above it the bezel reaches out to the case's "
       "outside along the dial,", font=reg, fill=(90, 90, 90))
d.text((20, 80), "its underside the same slope mirrored; at the ends the CoreInk's flare along the dial carries on. The bezel fills the "
       "tub's rim with no gaps (it is glued).", font=reg, fill=(90, 90, 90))
x = 20
for im, label in ims:
    s.paste(im, (x, 120))
    d.text((x + im.width // 2, 120 + im.height + 8), label, font=small, fill=(40, 40, 40), anchor="ma")
    x += im.width + 20
s.paste(a, (10, 120 + max(i.height for i, _ in ims) + 50))
s.paste(b, (30 + a.width, 120 + max(i.height for i, _ in ims) + 50))
s.save(HERE.parent / "dial-mockup.png")
print("wrote dial-mockup.png", s.size)
