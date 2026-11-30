"""The back of the case: a flat drawing cut through the debossed wordmark (seen from behind), and a
render.   python backview.py -> ../back-view.png   (after node shoot.js full-back-tilt)"""
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
S, pad = 12, 30
z = -case.MOUNT_BACK + case.LOGO_BACK["depth"] / 2          # halfway into the deboss
polys = case.tub().slice(z).to_polygons()
W, H = int(case.CW * S) + 2 * pad, int(case.CH * S) + 2 * pad
img = Image.new("RGB", (W, H), (244, 244, 242))
px = lambda x, y: (pad + (case.CW - x) * S, pad + (case.CH - y) * S)     # noqa: E731  seen from behind: x mirrored
mask = Image.new("1", img.size, 0)
for poly in polys:
    one = Image.new("1", img.size, 0)
    ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
    mask = ImageChops.logical_xor(mask, one)
outline = Image.new("1", img.size, 0)
ImageDraw.Draw(outline).rounded_rectangle([px(case.CW, case.CH), px(0, 0)], radius=int(case.CASE_R * S), fill=1)
img.paste(Image.new("RGB", img.size, (60, 63, 68)), (0, 0), outline)      # the deboss, dark
img.paste(Image.new("RGB", img.size, (214, 214, 208)), (0, 0), mask)     # the back's face, light
d = ImageDraw.Draw(img)
rx, ry = px(*case.RESET)
d.ellipse([rx - 0.9 * S, ry - 0.9 * S, rx + 0.9 * S, ry + 0.9 * S], fill=(30, 30, 30))
ren = Image.open(HERE / "view-full-back-tilt.png").convert("RGB")
ren = ren.resize((ren.width * H // ren.height, H), Image.LANCZOS)
s = Image.new("RGB", (W + ren.width + 40, H + 170), (244, 244, 242))
sd = ImageDraw.Draw(s)
sd.text((20, 15), "The back: the wordmark along the diagonal", font=bold, fill=(30, 30, 30))
sd.text((20, 58), f"{case.LOGO_BACK['w']:g} mm long (was 34), debossed {case.LOGO_BACK['depth']:g} mm (0.8 mm left over the strap tunnel), reading from top "
        "left down to bottom right, seen from behind.", font=reg, fill=(90, 90, 90))
s.paste(img, (10, 110))
s.paste(ren, (30 + W, 110))
sd.text((10 + W // 2, 120 + H), "From behind, flat: wordmark dark, pinhole black", font=reg, fill=(40, 40, 40), anchor="ma")
sd.text((30 + W + ren.width // 2, 120 + H), "Rendered, from behind and to the side", font=reg, fill=(40, 40, 40), anchor="ma")
s.save(HERE.parent / "back-view.png")
print("wrote back-view.png", s.size)
