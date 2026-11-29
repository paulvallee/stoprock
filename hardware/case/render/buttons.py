"""Sections through the two buttons: the plunger, its skirt and bump, over the CoreInk's key.
python buttons.py -> ../button-section.png   (needs render/model-coreink.stl, M5Stack's enclosure model)"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

BG, TUB, DEV, BUMP, KEY = (244, 244, 242), (70, 75, 84), (214, 214, 208), (217, 84, 43), (40, 120, 200)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)

STYLE = sys.argv[1] if len(sys.argv) > 1 else "skirt"     # python buttons.py strip
case.BUTTON_STYLE = STYLE
STRIP = STYLE == "strip"
tub = case.to_trimesh(case.tub())
coreink = trimesh.load(HERE / "model-coreink.stl")   # already in case coordinates (WALL = FLOOR = 2.5)
S = 34   # px per mm


def loops(mesh, origin, normal, axes):
    """The section of mesh by a plane, as closed loops of 2D points (the two case axes given)."""
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    return [] if sec is None else [p[:, axes] for p in sec.discrete]


def fill(img, polys, col, px):
    mask = Image.new("1", img.size, 0)
    for poly in polys:
        one = Image.new("1", img.size, 0)
        ImageDraw.Draw(one).polygon([px(*p) for p in poly], fill=1)
        mask = ImageChops.logical_xor(mask, one)
    img.paste(Image.new("RGB", img.size, col), (0, 0), mask)


def section_panel(k, title):
    """A cut through the plunger's axis, square to the wall; the wall's outside to the right, the
    print direction (the case's z) up."""
    to_uv, frame, w_in, w_out = case.wall_frame(k["wall"])
    hc = (k["h"][0] + k["h"][1]) / 2
    if k["wall"] == "top":
        origin, normal, axes = (hc, 0, 0), (1, 0, 0), [1, 2]      # plane x = hc; drawn as (y, z)
    else:
        origin, normal, axes = (0, hc, 0), (0, 1, 0), [0, 2]      # plane y = hc; drawn as (x, z)
    w0, w1 = w_in - 4.5, w_out + case.PLUNGER_PROUD + 1.5
    z0, z1 = k["z"][0] - 7.5, k["z"][1] + (7.5 if STRIP else 5.0)
    pad, lab = 20, 380
    img = Image.new("RGB", (int((w1 - w0) * S) + 2 * pad + lab, int((z1 - z0) * S) + 2 * pad + 50), BG)
    px = lambda w, z: (pad + (w - w0) * S, 50 + pad + (z1 - z) * S)   # noqa: E731
    d = ImageDraw.Draw(img)
    clip = lambda polys: [p for p in polys if (p[:, 0].max() > w0 and p[:, 0].min() < w1)]   # noqa: E731
    fill(img, clip(loops(coreink, origin, normal, axes)), DEV, px)
    fill(img, clip(loops(tub, origin, normal, axes)), TUB, px)
    # crop the drawing to its window
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([0, 0, pad - 1, img.height], fill=BG)
    d.rectangle([px(w1, 0)[0], 0, img.width, img.height], fill=BG)
    d.rectangle([0, px(0, z0)[1], img.width, img.height], fill=BG)
    d.text((pad, 10), title, font=bold, fill=(30, 30, 30))
    # the key, the bump
    kz = k["z"]
    d.line([px(w_in - 0.2, kz[0]), px(w_in - 0.2, kz[1])], fill=KEY, width=5)
    bz = (kz[0] + case.BUMP_INSET, kz[1] - case.BUMP_INSET)
    d.rectangle([px(w_in - case.BUMP, bz[1]), px(w_in - case.BUMP + (case.PAD if STRIP else case.BUMP), bz[0])], fill=BUMP)
    # labels: a leader from the feature to the right margin
    ex = px(w1, 0)[0] + 10

    def label(w, z, text):
        ax, ay = px(w, z)
        d.line([(ax, ay), (ex, ay)], fill=(120, 120, 120), width=1)
        d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=(40, 40, 40))
        d.text((ex + 6, ay - 9), text, font=small, fill=(30, 30, 30))

    w_mid = (w_in + w_out) / 2
    if STRIP:
        g = case.strip_geom(k)
        zo0, zo1, depth = g["z0"], g["z1"], g["depth"]
        label(w_out + case.PLUNGER_PROUD - 0.3, (zo0 + zo1) / 2 + 2.2, f"pyramid, {case.PLUNGER_PROUD:g} mm proud")
        label(w_out + case.CAP_GAP / 2, (zo0 + zo1) / 2 - 0.3, f"stem, {case.STEM_W:g} mm, {case.CAP_GAP:g} mm long")
        label(w_mid + 0.3, zo1 + (w_out - w_mid - 0.3) + case.SLIT / 2, "slit, 45 degrees, under the pyramid")
        label(w_in + depth + case.STRIP_T / 2, zo1 + 0.4, f"strip, {case.STRIP_T:g} mm thick")
        label(w_in + 0.25, zo1 + case.STRIP_T + 1.6, "pocket from the inside")
        label(w_in + 1.0, bz[1] - 0.6, "inside pyramid, from the stem to the key")
        label(w_in - case.BUMP / 2, bz[0] + 0.6, f"key-shaped face, {case.BUMP:g} mm proud of the wall")
        label(w_mid + 0.3, zo0 - (w_out - w_mid - 0.3) - case.SLIT / 2, "slit, 45 degrees")
        tip = zo0
    else:
        top_band = kz[1] + case.PLUNGER_MARGIN + case.SKIRT_W
        label(w_out + case.PLUNGER_PROUD - 0.3, (kz[0] + kz[1]) / 2 + 1.2, f"plunger, {case.PLUNGER_PROUD:g} mm proud")
        label(w_in + 0.3, top_band - 0.3, "groove from the inside")
        label(w_mid, top_band - 1.2, f"skirt, {case.SKIRT_T:g} mm thick, {case.SKIRT_W:g} mm wide")
        label(w_out - 0.3, top_band - 2.1, "groove from the outside")
        label(w_in - case.BUMP / 2, bz[0] + 0.6, f"bump, {case.BUMP:g} mm, on the key")
        tip = min(p[1] for p in case.plunger_outline(k))
    label(w_out + 2.0, tip + 0.15, "tip of the 45-degree V underneath")
    label(*((w_in - 1.2, kz[0] - 2.6) if STRIP else (w_in - 1.0, kz[1] + 1.5)), "CoreInk")
    # print direction
    ax, ay = px(w0 + 0.6, z0 + 1.0)
    d.line([(ax, ay), (ax, ay - 70)], fill=(30, 30, 30), width=3)
    d.polygon([(ax - 8, ay - 62), (ax + 8, ay - 62), (ax, ay - 78)], fill=(30, 30, 30))
    d.text((ax + 10, ay - 40), "print\ndirection", font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), "outside of the case to the right; the CoreInk's key in blue", font=small, fill=(90, 90, 90))
    return img


def face_panel(k, title):
    """The button seen from inside the case: the skirt, the plunger, the bump and the key's outline."""
    plunger = CrossSection([case.plunger_outline(k)]).offset(-0.4, JoinType.Round).offset(0.4, JoinType.Round)
    band = plunger.offset(case.SKIRT_W, JoinType.Round)
    allp = np.array([p for poly in band.to_polygons() for p in poly])
    h0, h1 = allp[:, 0].min() - 1.5, allp[:, 0].max() + 1.5
    z0, z1 = allp[:, 1].min() - 1.5, allp[:, 1].max() + 1.5
    pad = 20
    img = Image.new("RGB", (int((h1 - h0) * S) + 2 * pad, int((z1 - z0) * S) + 2 * pad + 50), BG)
    px = lambda h, z: (pad + (h - h0) * S, 50 + pad + (z1 - z) * S)   # noqa: E731
    d = ImageDraw.Draw(img)
    d.text((pad, 10), title, font=bold, fill=(30, 30, 30))
    d.rectangle([px(h0, z1), px(h1, z0)], fill=TUB)
    for poly in band.to_polygons():
        d.polygon([px(*p) for p in poly], fill=(150, 156, 165))
    for poly in plunger.to_polygons():
        d.polygon([px(*p) for p in poly], fill=TUB)
    d.polygon([px(*p) for p in case.key_outline(k, case.BUMP_INSET)], fill=BUMP)
    d.line([px(*p) for p in list(case.key_outline(k)) + [case.key_outline(k)[0]]], fill=KEY, width=3)
    return img


def layer_panel(k, title):
    """A print layer through the strip's middle: the strip is a beam held at both ends, and it bends
    along this layer's lines. Along the wall to the right, the outside up."""
    _, _, w_in, w_out = case.wall_frame(k["wall"])
    g = case.strip_geom(k)
    zm = (k["z"][0] + k["z"][1]) / 2 + 0.3
    hc, L = (g["h0"] + g["h1"]) / 2, g["h1"] - g["h0"]
    axes = [0, 1] if k["wall"] == "top" else [1, 0]          # (h, w)
    h0, h1 = hc - L / 2 - 5, hc + L / 2 + 5
    w0, w1 = w_in - 2.5, w_out + case.PLUNGER_PROUD + 1
    pad = 20
    img = Image.new("RGB", (int((h1 - h0) * S) + 2 * pad, int((w1 - w0) * S) + 2 * pad + 50 + 40), BG)
    px = lambda h, w: (pad + (h - h0) * S, 50 + pad + (w1 - w) * S)   # noqa: E731
    fill(img, loops(coreink, (0, 0, zm), (0, 0, 1), axes), DEV, px)
    fill(img, loops(tub, (0, 0, zm), (0, 0, 1), axes), TUB, px)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([0, 0, pad - 1, img.height], fill=BG)
    d.rectangle([px(h1, 0)[0], 0, img.width, img.height], fill=BG)
    d.rectangle([0, px(0, w0)[1], img.width, img.height], fill=BG)
    d.text((pad, 10), title, font=bold, fill=(30, 30, 30))
    for hx in (hc - L / 2, hc + L / 2):
        x, y = px(hx, w_out + 0.4)
        d.line([(x, y), (x, y - 40)], fill=(30, 30, 30), width=2)
    d.text(px(hc - L / 2 - 4.6, w_out + 2.6), "held here", font=small, fill=(30, 30, 30))
    d.text(px(hc + L / 2 + 0.3, w_out + 2.6), "and here", font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 60), f"A print layer: the strip, {L:.1f} x {case.STRIP_T:g} mm, is held at both ends;",
           font=small, fill=(90, 90, 90))
    d.text((pad, img.height - 38), "pressing bends it along the printed lines.", font=small, fill=(90, 90, 90))
    return img


panels = [
    section_panel(case.KEYS["top"], "Top button: section"),
    (layer_panel if STRIP else face_panel)(case.KEYS["top"], "a print layer" if STRIP else "face on"),
    section_panel(case.KEYS["power"], "Side (power) button: section"),
    (layer_panel if STRIP else face_panel)(case.KEYS["power"], "a print layer" if STRIP else "face on"),
]
W = max(panels[0].width + panels[1].width, panels[2].width + panels[3].width) + 60
H = max(panels[0].height, panels[1].height) + max(panels[2].height, panels[3].height) + 150
sheet = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sheet)
if STRIP:
    d.text((20, 15), "stoprock case: the buttons, strip option (as phone cases do it)", font=bold, fill=(30, 30, 30))
    d.text((20, 50), "A key-sized strip of the wall, freed by two 45-degree slits and held at both ends; outside, a pyramid on a"
           "\nnarrow stem; inside, a pyramid from a stem the same width to the key's shape (orange), on the key (blue).", font=reg, fill=(90, 90, 90))
else:
    d.text((20, 15), "stoprock case: the buttons", font=bold, fill=(30, 30, 30))
    d.text((20, 50), "Each plunger is held only by a thin skirt in the middle of the wall (light grey, face on); "
           "its bump (orange) sits inside the key's pressable outline (blue).", font=reg, fill=(90, 90, 90))
y = 125 if STRIP else 100
for a, b in (panels[0:2], panels[2:4]):
    sheet.paste(a, (20, y))
    sheet.paste(b, (40 + a.width, y + (a.height - b.height) // 2))
    y += max(a.height, b.height) + 20
out = "button-section.png" if STYLE == "skirt" else f"button-section-{STYLE}.png"
sheet.save(HERE.parent / out)
print("wrote", out, sheet.size)
