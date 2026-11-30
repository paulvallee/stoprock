"""The speaker slot over the CoreInk's sound notches: renders, a plan of the top and a section.
python speaker.py -> ../speaker-mockup.png   (after node shoot.js speaker-top speaker-tilt; needs model-coreink.stl)"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

BG, TUB, BEZ, DEV = (244, 244, 242), (70, 75, 84), (120, 126, 136), (200, 207, 216)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
BLUE, RED = (40, 120, 200), (217, 84, 43)
tub, bez = case.tub(), case.bezel()
dev = trimesh.load(HERE / "model-coreink.stl")
g = case.strip_geom(case.TOP_KEY)
sx0, sx1 = case.SPEAKER["x"][0], min(case.SPEAKER["x"][1], g["h0"] - case.SPEAKER_WEB)
sz0, sz1 = case.SPEAKER["z"]


def fill(img, polys, col, px):
    mask = Image.new("1", img.size, 0)
    for poly in polys:
        one = Image.new("1", img.size, 0)
        ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    img.paste(Image.new("RGB", img.size, col), (0, 0), mask)


def dashed(d, pts, col, px, width=2, dash=6):
    pts = [px(*p) for p in pts]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(np.hypot(bx - ax, by - ay) / dash))
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1, (i + 1) / n)
            d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=col, width=width)


def plan():
    """The top face from above: x to the right, the case's back at the top (as the render)."""
    S, pad = 34, 20
    x0, x1, z0, z1 = 15.0, 36.0, 1.0, 14.0
    img = Image.new("RGB", (int((x1 - x0) * S) + 2 * pad + 400, int((z1 - z0) * S) + 2 * pad + 80), BG)
    px = lambda x, z: (pad + (x - x0) * S, 50 + pad + (z - z0) * S)   # noqa: E731  back (low z) at the top
    d = ImageDraw.Draw(img)
    d.text((pad, 10), "Plan of the top, from above (the back at the top)", font=bold, fill=(30, 30, 30))
    d.rectangle([px(x0, z0), px(x1, z1)], fill=(225, 225, 220))
    # the slot (open), the top button's slits and pad as they show outside
    d.rounded_rectangle([px(sx0, sz0), px(sx1, sz1)], radius=int((sz1 - sz0) / 2 * S), fill=(55, 58, 64))
    for z_a, z_b in ((g["z0"] - case.SLIT, g["z0"]), (g["z1"], g["z1"] + case.SLIT)):
        d.rounded_rectangle([px(g["h0"], z_a), px(g["h1"], z_b)], radius=int(case.SLIT / 2 * S), fill=(55, 58, 64))
    face = case.key_outline(case.TOP_KEY, case.PAD_FLARE - case.PAD_INSET)
    for poly in face.to_polygons():
        d.polygon([px(*p) for p in poly], fill=(245, 245, 242), outline=(120, 120, 120))
    # beneath: the CoreInk's notches and its key
    for xa, xb in case.CI["top"]["sound_notches"]["x"]:
        za, zb = (case.dev(z=v) for v in case.CI["top"]["sound_notches"]["z"])
        xa, xb = case.dev(x=xa), case.dev(x=xb)
        dashed(d, [(xa, za), (xb, za), (xb, zb), (xa, zb), (xa, za)], BLUE, px, width=3)
    for poly in case.key_outline(case.TOP_KEY).to_polygons():
        dashed(d, list(poly) + [poly[0]], BLUE, px)
    ex, ty = px(x1, 0)[0] + 40, None
    labels = [((sx0 + sx1) / 2, sz0 + 0.3, f"speaker slot, {sx1 - sx0:.1f} x {sz1 - sz0:.1f} mm"),
              (case.dev(x=17.5), case.dev(z=3.7), "the CoreInk's sound notches (blue, beneath)"),
              ((sx1 + g["h0"]) / 2, (g["z0"] - case.SLIT / 2), f"{g['h0'] - sx1:.1f} mm of wall to the button's slit"),
              ((g["h0"] + g["h1"]) / 2, g["z1"] + case.SLIT / 2, "the top button's slits"),
              (case.TOP_KEY["h"][0] + 1.0, 9.0, "the top button's pad (its face)"),
              (case.TOP_KEY["h"][1] - 0.6, case.TOP_KEY["z"][0] + 0.8, "the CoreInk's top key (blue, beneath)")]
    for a, b, text in sorted(labels, key=lambda L: px(L[0], L[1])[1]):
        ax_, ay = px(a, b)
        ty = ay if ty is None else max(ay, ty + 24)
        d.line([(ax_, ay), (ex - 25, ay), (ex, ty)], fill=(140, 140, 140), width=1)
        d.ellipse([ax_ - 4, ay - 4, ax_ + 4, ay + 4], fill=RED)
        d.text((ex + 6, ty - 9), text, font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), "Millimetres. The slot is 0.5 mm clear of the notches, but stops 0.8 mm short of the slit.",
           font=small, fill=(100, 100, 100))
    return img


def section():
    """Through the slot's middle, across the top wall: y (out of the top) to the right, z up."""
    S, pad = 40, 20
    xm = case.dev(x=sum(case.CI["top"]["sound_notches"]["x"][1]) / 2)     # through the larger notch
    a0, a1, b0, b1 = 54.0, 63.0, 1.5, 12.0
    img = Image.new("RGB", (int((a1 - a0) * S) + 2 * pad + 380, int((b1 - b0) * S) + 2 * pad + 80), BG)
    px = lambda a, b: (pad + (a - a0) * S, 50 + pad + (b1 - b) * S)   # noqa: E731
    sec = dev.section(plane_origin=(xm, 0, 0), plane_normal=(1, 0, 0))
    fill(img, [p[:, [1, 2]] for p in sec.discrete], DEV, px)
    polys = tub.rotate((0, -90, 0)).slice(xm).to_polygons()       # (x, y, z) -> (-z, y, x): sliced at x
    fill(img, [[(p[1], -p[0]) for p in poly] for poly in polys], TUB, px)
    d = ImageDraw.Draw(img)
    d.text((pad, 10), "Across the top wall, through the slot and a notch", font=bold, fill=(30, 30, 30))
    x_end = pad + (a1 - a0) * S
    ex, ty = x_end + 40, None
    for a, b, text in sorted([(60.0, (sz0 + sz1) / 2, "the speaker slot, straight through the wall"),
                              (57.8, case.dev(z=3.7), "a sound notch in the CoreInk's top"),
                              (60.0, sz1 + 1.5, "the case's top wall")], key=lambda L: px(L[0], L[1])[1]):
        ax_, ay = px(a, b)
        ty = ay if ty is None else max(ay, ty + 24)
        d.line([(ax_, ay), (ex - 25, ay), (ex, ty)], fill=(140, 140, 140), width=1)
        d.ellipse([ax_ - 4, ay - 4, ax_ + 4, ay + 4], fill=RED)
        d.text((ex + 6, ty - 9), text, font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), "The case's outside (its top) to the right; the CoreInk's front up.", font=small, fill=(100, 100, 100))
    return img


a, b = plan(), section()
r1 = Image.open(HERE / "view-speaker-top.png").convert("RGB")
r2 = Image.open(HERE / "view-speaker-tilt.png").convert("RGB")
r1, r2 = (r.resize((r.width // 2, r.height // 2), Image.LANCZOS) for r in (r1, r2))
W = max(r1.width + r2.width + 60, a.width + 20, b.width + 20)
s = Image.new("RGB", (W, 110 + r1.height + 50 + a.height + b.height + 20), BG)
d = ImageDraw.Draw(s)
d.text((20, 15), "stoprock case: a speaker slot over the CoreInk's sound notches", font=bold, fill=(30, 30, 30))
d.text((20, 52), "One rounded slot straight up through the top wall, beside the top button; the CoreInk's two notches "
       "(most likely its buzzer's port) sound through it.", font=reg, fill=(90, 90, 90))
s.paste(r1, (20, 100))
s.paste(r2, (40 + r1.width, 100))
d.text((20 + r1.width // 2, 100 + r1.height + 6), "The top, from straight above (the back at the top)", font=small, fill=(40, 40, 40), anchor="ma")
d.text((40 + r1.width + r2.width // 2, 100 + r1.height + 6), "From above and in front", font=small, fill=(40, 40, 40), anchor="ma")
y = 100 + r1.height + 40
s.paste(a, (10, y))
s.paste(b, (10, y + a.height))
s.save(HERE.parent / "speaker-mockup.png")
print("wrote speaker-mockup.png", s.size)
