"""The right side face-on with the CoreInk in, and a dimensioned elevation of the rocker opening on the
case's outside face.   python sideview.py -> ../rocker-side-view.png   (after node shoot.js side-face)"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

BG = (244, 244, 242)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
ch = case.CI["right"]["dial_channel"]
sy = [case.dev(y=v) for v in ch["wheel_slot_y"]]
sz = [case.dev(z=v) for v in ch["wheel_slot_z"]]
x_ref = case.ROCKER_BEVEL - sz[0]
d_out = case.CW - x_ref                       # how far the opening has grown at the outside face
z_back, z_front = -case.MOUNT_BACK, case.CT
S = 30
y0, y1, z0, z1 = 18.0, 58.0, z_back - 1.5, z_front + 1.5
W, H = int((y1 - y0) * S), int((z1 - z0) * S)
img = Image.new("RGB", (W + 620, H + 80), BG)
d = ImageDraw.Draw(img)
px = lambda y, z: (20 + (y - y0) * S, 60 + (z1 - z) * S)   # noqa: E731  (front up)


def rrect(ya, yb, za, zb, r, **kw):
    d.rounded_rectangle([px(ya, zb), px(yb, za)], radius=int(r * S), **kw)


def dim(y, za, zb, text, side=1):
    """A dimension along z at y, its text beside it."""
    (x, ya_), (_, yb_) = px(y, za), px(y, zb)
    d.line([(x, ya_), (x, yb_)], fill=(200, 40, 30), width=2)
    for yy in (ya_, yb_):
        d.line([(x - 7, yy), (x + 7, yy)], fill=(200, 40, 30), width=2)
    d.text((x + 10 * side, (ya_ + yb_) / 2 - 9), text, font=small, fill=(200, 40, 30), anchor="la" if side > 0 else "ra")


d.text((20, 10), "The right side, face-on, as it is now (the case lying on its back, its front up)", font=bold, fill=(30, 30, 30))
rrect(y0 + 0.2, y1 - 0.2, z_back, z_front, 0.3, fill=(214, 214, 210), outline=(120, 120, 120))          # the case's side
# the opening at the outside face, the CoreInk's slot and the wheel in it
rrect(sy[0] - d_out, sy[1] + d_out, sz[0] - d_out, sz[1] + d_out, case.ROCKER_SLOT_R + d_out, fill=(120, 124, 130))
d_in = case.CW / 2 + case.CAV_W / 2 - x_ref
rrect(sy[0] - d_in, sy[1] + d_in, sz[0] - d_in, sz[1] + d_in, case.ROCKER_SLOT_R + d_in, fill=(150, 154, 160))
rrect(sy[0], sy[1], sz[0], sz[1], 0.5, fill=(40, 42, 46))
# option A, dashed: the top stopped 2 mm short of the front edge
za = z_front - 2.0
pts = [px(sy[0] - d_out + 3, za), px(sy[1] + d_out - 3, za)]
for i in range(0, 40, 2):
    t0, t1 = i / 40, (i + 1) / 40
    d.line([(pts[0][0] + (pts[1][0] - pts[0][0]) * t0, pts[0][1]), (pts[0][0] + (pts[1][0] - pts[0][0]) * t1, pts[0][1])],
           fill=(30, 120, 200), width=3)
# dimensions, on the right of the opening
yd = sy[1] + d_out + 1.2
dim(yd, sz[0] - d_out, sz[0], f"{d_out:.2f} below the wheel")
dim(yd, sz[1], sz[1] + d_out, f"{d_out:.2f} above the wheel (mirrored)")
dim(yd + 5.2, sz[1] + d_out, z_front, f"{z_front - sz[1] - d_out:.1f} left to the front edge")
dim(yd + 5.2, z_back, sz[0] - d_out, f"{sz[0] - d_out - z_back:.1f} to the back")
# labels, right of the dimensions, no closer than 26 px
lx = 20 + W + 200
ty = None
for text, z, col in sorted((("front edge of the case", z_front, (30, 30, 30)),
                            ("option A: the top stopped 2 mm short (blue dashed)", za, (30, 120, 200)),
                            ("the opening at the case's outside (dark grey)", sz[1] + d_out - 0.5, (30, 30, 30)),
                            ("where it meets the CoreInk (lighter grey)", sz[1] + d_in - 0.5, (30, 30, 30)),
                            ("the wheel's slot (black): the wheel lies along it", (sz[0] + sz[1]) / 2, (30, 30, 30)),
                            ("back of the case", z_back, (30, 30, 30))), key=lambda L: -L[1]):
    yy = px(0, z)[1]
    ty = yy if ty is None else max(yy, ty + 26)
    d.line([(20 + W, yy), (lx - 30, yy), (lx - 6, ty)], fill=(170, 170, 170), width=1)
    d.text((lx, ty - 9), text, font=small, fill=col)
d.text((20, H + 50), "Millimetres. The bottom carries on the CoreInk's 45-degree slope, so it reaches 6.55 mm below the wheel at the "
       "outside; mirrored, the top reaches 6.55 mm above it, 0.6 mm from the front edge.", font=small, fill=(90, 90, 90))
ren = Image.open(HERE / "view-side-face.png").convert("RGB")
ren = ren.crop((0, 180, ren.width, ren.height - 180))
ren = ren.resize((ren.width * 3 // 4, ren.height * 3 // 4), Image.LANCZOS)
sheet = Image.new("RGB", (max(img.width, ren.width) + 40, img.height + ren.height + 120), BG)
sd = ImageDraw.Draw(sheet)
sd.text((20, 15), "With the CoreInk in, the right side seen face-on (rendered; the dial wheel drawn in, as M5Stack's model "
        "has none)", font=reg, fill=(40, 40, 40))
sheet.paste(ren, (20, 50))
sheet.paste(img, (20, 70 + ren.height))
sheet.save(HERE.parent / "rocker-side-view.png")
print("wrote rocker-side-view.png", sheet.size)
