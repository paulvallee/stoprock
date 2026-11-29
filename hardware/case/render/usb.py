"""The USB-C opening against the CoreInk's ports: the bottom face-on, and a section through the
receptacle with a plug pushed in.   python usb.py -> ../usb-mockup.png   (needs model-coreink.stl)"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

dev = trimesh.load(HERE / "model-coreink.stl")      # in case coordinates
tub = case.to_trimesh(case.tub())
BG = (244, 244, 242)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
U = case.USB
_b = case.CI["bottom"]
S = 36


def stadium(cx, cz, w, t, n=40):
    """A w x t stadium, half-round ends left and right, as (x, z) points."""
    r = t / 2
    pts = []
    for xc, a0 in ((cx + w / 2 - r, -90), (cx - w / 2 + r, 90)):
        for a in np.radians(np.linspace(a0, a0 + 180, n)):
            pts.append((xc + r * np.cos(a), cz + r * np.sin(a)))
    return pts


def face_on():
    """The bottom, looking up into it: x to the right, the front (z up) at the top."""
    x0, x1, z0, z1 = 12.0, 33.5, 1.0, 21.0
    xs, zs = np.arange(x0, x1, 0.05), np.arange(z1, z0, -0.05)
    O = np.array([(x, -10, z) for z in zs for x in xs])
    D = np.tile((0, 1.0, 0), (len(O), 1))
    a = np.zeros((len(zs), len(xs), 3), np.uint8)
    a[:] = (225, 226, 222)
    loc, ri, _ = dev.ray.intersects_location(O, D, multiple_hits=False)
    y = np.full(len(O), np.inf)
    y[ri] = loc[:, 1]
    y = y.reshape(len(zs), len(xs))
    a[y > case.WALL + 0.3] = (60, 63, 68)              # the CoreInk's opening: what lies behind it
    loc, ri, _ = tub.ray.intersects_location(O, D, multiple_hits=False)
    yt = np.full(len(O), np.inf)
    yt[ri] = loc[:, 1]
    yt = yt.reshape(len(zs), len(xs))
    covered = yt < 0.5                                   # the case's bottom face
    a[covered] = (240, 239, 234)
    img = Image.fromarray(a).resize((int(len(xs) * 0.05 * S), int(len(zs) * 0.05 * S)), Image.NEAREST)
    d = ImageDraw.Draw(img)
    px = lambda x, z: ((x - x0) * S, (z1 - z) * S)       # noqa: E731
    for poly, col, w in ((stadium(U["cx"], U["cz"], U["w"], U["t"]), (30, 150, 70), 4),
                         (stadium(U["cx"], U["cz"], *case.USB_PLUG), (40, 120, 200), 3)):
        d.line([px(*p) for p in poly] + [px(*poly[0])], fill=col, width=w)
    old = (case.dev(x=20.125) - 6.25, case.dev(z=7.2) - 5.0, case.dev(x=20.125) + 6.25, case.dev(z=7.2) + 5.0)
    for i in range(0, 200, 2):                           # the printed opening, dashed
        pass
    xa, za, xb, zb = old
    pts = [(xa, za), (xb, za), (xb, zb), (xa, zb), (xa, za)]
    for (p, q) in zip(pts, pts[1:]):
        n = int(np.hypot(q[0] - p[0], q[1] - p[1]) / 0.4)
        for i in range(0, n, 2):
            t0, t1 = i / n, (i + 1) / n
            d.line([px(p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0),
                    px(p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1)], fill=(217, 84, 43), width=2)
    out = Image.new("RGB", (img.width + 520, img.height + 80), BG)
    od = ImageDraw.Draw(out)
    od.text((10, 8), "The bottom, face-on (the front at the top)", font=bold, fill=(30, 30, 30))
    out.paste(img, (10, 50))
    items = [((30, 150, 70), f"the new opening: the grip plus {case.USB_CLEAR:g} mm all round"),
             ((40, 120, 200), f"the largest plug grip the spec allows, {case.USB_PLUG[0]:g} x {case.USB_PLUG[1]:g}"),
             ((217, 84, 43), "the first print's opening (dashed), for comparison"),
             ((60, 63, 68), "the CoreInk's ports, seen through the new opening"),
             ((240, 239, 234), "the case")]
    for i, (col, text) in enumerate(items):
        yy = 70 + i * 34
        od.rectangle([img.width + 30, yy, img.width + 52, yy + 18], fill=col, outline=(120, 120, 120))
        od.text((img.width + 60, yy), text, font=small, fill=(30, 30, 30))
    return out


def fill(img, polys, col, px):
    mask = Image.new("1", img.size, 0)
    for poly in polys:
        one = Image.new("1", img.size, 0)
        ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    img.paste(Image.new("RGB", img.size, col), (0, 0), mask)


def section():
    """Through the receptacle's middle (x = its centre): y (into the case) to the right, z up."""
    y0, y1, z0, z1 = -9.0, 9.0, 3.0, 21.0
    img = Image.new("RGB", (int((y1 - y0) * S), int((z1 - z0) * S)), BG)
    px = lambda y, z: ((y - y0) * S, (z1 - z) * S)       # noqa: E731
    loops = lambda m: [p[:, [1, 2]] for p in m.section(plane_origin=(U["cx"], 0, 0), plane_normal=(1, 0, 0)).discrete]  # noqa: E731
    fill(img, loops(dev), (200, 207, 216), px)
    fill(img, loops(tub), (70, 75, 84), px)
    d = ImageDraw.Draw(img)
    # a plug, its grip up against the CoreInk's face: metal plug 2.4 thick, 6.65 long beyond the grip
    face = case.WALL                                     # the CoreInk's bottom face (y)
    gt = case.USB_PLUG[1]
    d.rectangle([px(y0, U["cz"] + gt / 2), px(face - 0.05, U["cz"] - gt / 2)], fill=(40, 120, 200))
    d.rectangle([px(face - 0.05, U["cz"] + 1.2), px(face + 6.6, U["cz"] - 1.2)], fill=(150, 160, 175))
    out = Image.new("RGB", (img.width + 20, img.height + 70), BG)
    od = ImageDraw.Draw(out)
    od.text((10, 8), "Section through the USB-C, a plug pushed in", font=bold, fill=(30, 30, 30))
    out.paste(img, (10, 50))
    for y, z, text in [(face + 0.5, U["cz"] - 0.6, "metal plug, in the receptacle"),
                       (y0 + 0.5, U["cz"] - 0.6, "plug grip, through the case's wall"),
                       (face + 0.3, U["cz"] + gt / 2 + 2.6, "CoreInk"),
                       (y0 + 0.5, U["cz"] + gt / 2 + 1.0, "case wall above the opening"),
                       (y0 + 0.5, U["cz"] - gt / 2 - 1.6, "case wall below: covers most of the Grove port")]:
        x, yy = px(y, z)
        od.text((x + 10, yy + 50), text, font=small, fill=(255, 255, 255) if text.startswith("plug grip") else (30, 30, 30))
    od.text((10, out.height - 24), "The case's outside to the left; the front (z) up.", font=small, fill=(100, 100, 100))
    return out


a, b = face_on(), section()
W = max(a.width, b.width) + 40
s = Image.new("RGB", (W, a.height + b.height + 150), BG)
d = ImageDraw.Draw(s)
d.text((20, 15), "stoprock case: the USB-C opening", font=bold, fill=(30, 30, 30))
d.text((20, 52), f"Centred on the USB-C only, and as big as a USB-C plug's grip may be ({case.USB_PLUG[0]:g} x "
       f"{case.USB_PLUG[1]:g} mm) plus {case.USB_CLEAR:g} mm all round (green),", font=reg, fill=(90, 90, 90))
d.text((20, 80), "so the plug goes all the way in. The first print's opening (dashed) sat over both ports and stopped a plug's grip at its top.",
       font=reg, fill=(90, 90, 90))
s.paste(a, (20, 120))
s.paste(b, (20, 120 + a.height + 10))
s.save(HERE.parent / "usb-mockup.png")
print("wrote usb-mockup.png", s.size)
