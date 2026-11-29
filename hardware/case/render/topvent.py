"""Top view of the strip-style top button with its in-line sound-vent slit: the render from above,
and a plan of the top with what lies beneath it.
python topvent.py   (after python3 ../case.py strip and TUB=strip node shoot.js top-down-close) -> ../top-vent-mockup.png"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

case.BUTTON_STYLE = "strip"
k = case.KEYS["top"]
g = case.strip_geom(k)
h0, h1, zo0, zo1 = g["h0"], g["h1"], g["z0"], g["z1"]
wall_t = g["w_out"] - g["w_in"]
sn = case.SOUND_NOTCHES
v1 = h0 - case.VENT_BRIDGE
v0 = min(sn["x"][0] - case.VENT_MARGIN, v1 - (sn["x"][1] - sn["x"][0] + 2 * case.VENT_MARGIN))
pz0 = zo0 - wall_t - case.SLIT
half_b = (h1 - h0) / 2 + case.CAP_COVER
top_b = zo1 + case.SLIT + case.CAP_COVER
hc = (h0 + h1) / 2

BG, INK, MUTED = (244, 244, 242), (40, 40, 40), (110, 110, 110)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)

S, pad = 38, 30
x0, x1, z0, z1 = 14.0, 37.0, 1.5, 15.5           # the plan's window: x along the top, z from the back down
plan = Image.new("RGB", (int((x1 - x0) * S) + 2 * pad + 420, int((z1 - z0) * S) + 2 * pad + 60), BG)
d = ImageDraw.Draw(plan)
px = lambda x, z: (pad + (x - x0) * S, 60 + pad + (z - z0) * S)   # noqa: E731  (back up, front down)


def dashed(pts, col, width=2, dash=7):
    pts = [px(*p) for p in pts]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(np.hypot(bx - ax, by - ay) / dash))
        for i in range(0, n, 2):
            t0, t1 = i / n, min(1, (i + 1) / n)
            d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=col, width=width)


def rect(xa, xb, za, zb):
    return [(xa, za), (xb, za), (xb, zb), (xa, zb), (xa, za)]


d.text((pad, 10), "Plan of the top (back at the top, front at the bottom)", font=bold, fill=(30, 30, 30))
d.rectangle([px(x0, z0), px(x1, z1)], fill=(232, 231, 226))                    # the case's top face
# on the top: the pyramid's base and its face, and the slits as they show outside
base = case.home_plate(hc, half_b, zo0, top_b)
d.polygon([px(*p) for p in base], fill=(214, 212, 205), outline=(120, 120, 120))
face = case.home_plate(hc, case.APEX_W / 2, zo0, top_b - case.APEX_DROP)
d.polygon([px(*p) for p in face], fill=(250, 250, 248), outline=(120, 120, 120))
for xa, xb in ((h0, h1), (v0, v1)):
    d.rounded_rectangle([px(xa, zo0 - case.SLIT), px(xb, zo0)], radius=int(case.SLIT * S / 2), fill=(55, 58, 64))
# hidden (dashed): the top slit under the pyramid's base, the two pockets inside, and beneath the
# top wall the CoreInk's key and sound notches
dashed(rect(h0, h1, zo1, zo1 + case.SLIT), (55, 58, 64))
dashed(rect(h0, h1, pz0, zo1 + wall_t + case.SLIT), (150, 150, 150))
dashed(rect(v0, v1, pz0, sn["z"][1] + case.VENT_MARGIN), (150, 150, 150))
dashed(list(case.key_outline(k)) + [case.key_outline(k)[0]], (40, 120, 200), width=3)
for xa, xb in case.CI["top"]["sound_notches"]["x"]:
    za, zb = sn["z"]
    d.rectangle([px(case.dev(x=xa), za), px(case.dev(x=xb), zb)], outline=(40, 120, 200), width=3)
ex = px(x1, 0)[0] + 42


LABELS = [
    (v0 + 0.4, pz0 + 0.4, "vent pocket, inside (dashed)"),
    ((v0 + v1) / 2, zo0 - case.SLIT / 2, f"vent slit, {v1 - v0:.1f} mm, over the notches"),
    (h0 - case.VENT_BRIDGE / 2, zo0 - case.SLIT / 2, f"{case.VENT_BRIDGE:g} mm bridge: the button's strip stays held"),
    (h0 + 1.0, zo0 - case.SLIT / 2, f"the button's bottom slit, {h1 - h0:.1f} mm"),
    (case.dev(x=17.5), (sn["z"][0] + sn["z"][1]) / 2, "the CoreInk's sound notches (beneath)"),
    (hc + 2.6, k["z"][0] + 0.9, "the CoreInk's top key (beneath)"),
    (h1 - 0.8, zo1 + case.SLIT / 2, "top slit, under the pyramid's base"),
    (hc - 1.2, (zo0 + top_b) / 2 + 1.5, "the pyramid: its base, and the face to press"),
    (h1 - 0.4, zo1 + wall_t + case.SLIT - 0.4, "button pocket, inside (dashed)"),
]
ty = None
for x, z, text in sorted(LABELS, key=lambda L: L[1]):
    ax, ay = px(x, z)
    ty = ay if ty is None else max(ay, ty + 26)          # rows of text no closer than 26 px
    d.line([(ax, ay), (ex - 30, ay), (ex, ty)], fill=(150, 150, 150), width=1)
    d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=INK)
    d.text((ex + 6, ty - 9), text, font=small, fill=INK)
d.text((pad, plan.height - 30), "Millimetres in the case's coordinates; slits as they show on the outside (each about 0.5 mm wide).",
       font=small, fill=MUTED)

ren = Image.open(HERE / "view-top-down-close-strip.png").convert("RGB")
ren = ren.resize((ren.width // 2, ren.height // 2), Image.LANCZOS)
W = max(plan.width, ren.width) + 40
sheet = Image.new("RGB", (W, 130 + ren.height + 50 + plan.height), BG)
sd = ImageDraw.Draw(sheet)
sd.text((20, 18), "stoprock case: the top, with a sound-vent slit in line with the top button", font=bold, fill=(30, 30, 30))
sd.text((20, 60), "The vent slit is the top button's bottom slit carried on over the CoreInk's two sound notches, with a 1 mm "
        "bridge between,", font=reg, fill=(90, 90, 90))
sd.text((20, 88), "so from outside it reads as one slit with a break. Rendered from above, the front towards you:",
        font=reg, fill=(90, 90, 90))
sheet.paste(ren, (20, 130))
sheet.paste(plan, (20, 130 + ren.height + 30))
sheet.save(HERE.parent / "top-vent-mockup.png")
print("wrote top-vent-mockup.png", sheet.size)
