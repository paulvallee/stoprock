"""Seen from above (the case lying on its back, its front up), round the rocker: the render, and the
right wall cut along print layers just below the front edge.   python topview.py -> ../rocker-top-view.png
(after node shoot.js top-face; needs model-coreink.stl)"""
from pathlib import Path
import sys

import trimesh
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

BG, TUB, BEZ, DEV = (244, 244, 242), (70, 75, 84), (120, 126, 136), (200, 207, 216)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
tub_m = case.tub()
dev = trimesh.load(HERE / "model-coreink.stl")
S = 22


def fill(img, polys, col, px):
    mask = Image.new("1", img.size, 0)
    for poly in polys:
        one = Image.new("1", img.size, 0)
        ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    img.paste(Image.new("RGB", img.size, col), (0, 0), mask)


def layer(z, title):
    x0, x1, y0, y1 = 33.0, 46.5, 20.0, 56.0
    img = Image.new("RGB", (int((x1 - x0) * S) + 40, int((y1 - y0) * S) + 90), BG)
    px = lambda x, y: (20 + (x - x0) * S, 60 + (y1 - y) * S)   # noqa: E731  (the top of the case up)
    sec = dev.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
    if sec is not None:
        fill(img, [p[:, :2] for p in sec.discrete], DEV, px)
    fill(img, tub_m.slice(z).to_polygons(), TUB, px)      # manifold's slice: clean, properly nested loops
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 59], fill=BG)
    d.rectangle([px(x1, 0)[0], 0, img.width, img.height], fill=BG)
    d.rectangle([0, px(0, y0)[1], img.width, img.height], fill=BG)
    d.text((20, 8), title, font=bold, fill=(30, 30, 30))
    d.text((20, 34), f"{case.CT - z:.1f} mm below the front edge", font=small, fill=(90, 90, 90))
    return img


rows = [layer(case.CT - 0.3, "In the rim"), layer(case.CT - 1.0, "Just below it"), layer(case.CT - 3.0, "Lower down")]
ren = Image.open(HERE / "view-top-face.png").convert("RGB")
ren = ren.resize((ren.width * 2 // 3, ren.height * 2 // 3), Image.LANCZOS)
W = max(ren.width + 40, sum(r.width for r in rows) + 60)
s = Image.new("RGB", (W, 150 + ren.height + 40 + max(r.height for r in rows) + 60), BG)
d = ImageDraw.Draw(s)
d.text((20, 15), "From above, the case lying on its back (front up), the bezel off, round the rocker", font=bold, fill=(30, 30, 30))
d.text((20, 50), "From straight above, bezel off: the tub's rim, the dial fill in the CoreInk's channel, the CoreInk. "
       "Cut along print layers just below", font=reg, fill=(90, 90, 90))
d.text((20, 76), "the front edge (dark grey the tub, light the CoreInk), the right wall is whole in the top 0.6 mm and open "
       "below it, along the dial.", font=reg, fill=(90, 90, 90))
s.paste(ren, (20, 120))
x = 20
for r in rows:
    s.paste(r, (x, 140 + ren.height))
    x += r.width + 20
s.save(HERE.parent / "rocker-top-view.png")
print("wrote rocker-top-view.png", s.size)
