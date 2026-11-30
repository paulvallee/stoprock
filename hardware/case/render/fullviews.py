"""The whole case with the CoreInk: from the top and from the right side, assembled and exploded a little.
python fullviews.py -> ../assembled-views.png   (after node shoot.js full-top full-top-x full-side full-side-x)"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
views = [("full-top", "From the top, assembled"), ("full-top-x", "From the top, exploded a little (tilted to show it)"),
         ("full-side", "From the right side, assembled"), ("full-side-x", "From the right side, exploded a little")]
ims = [Image.open(HERE / f"view-{v}.png").convert("RGB") for v, _ in views]
w, h = ims[0].size[0] // 2, ims[0].size[1] // 2
s = Image.new("RGB", (2 * w + 30, 140 + 2 * (h + 50)), (244, 244, 242))
d = ImageDraw.Draw(s)
d.text((20, 18), "stoprock case with the CoreInk: top and side, assembled and exploded", font=bold, fill=(30, 30, 30))
d.text((20, 62), "Exploded: the bezel lifted 7 mm, the CoreInk 3.5 mm. The dial wheel is drawn in (M5Stack's model has none). "
       "White TPU; the CoreInk blue-grey.", font=reg, fill=(90, 90, 90))
for i, (im, (_, label)) in enumerate(zip(ims, views)):
    x, y = 10 + (i % 2) * (w + 10), 110 + (i // 2) * (h + 50)
    s.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    d.text((x + w // 2, y + h + 8), label, font=reg, fill=(40, 40, 40), anchor="ma")
s.save(HERE.parent / "assembled-views.png")
print("wrote assembled-views.png", s.size)
