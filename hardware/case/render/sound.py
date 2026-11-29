"""Mock-up of the sound vent (case.SOUND_VENT): a pocket under the CoreInk's buzzer, a groove along the
floor, slots through the left wall.   python sound.py parts   (then node shoot.js vent cut-sound)
                                       python sound.py sheet   -> ../sound-vent-mockup.png"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from manifold3d import Manifold
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

case.SOUND_VENT = True
SD = case.SOUND
BG, TUB, DEV = (244, 244, 242), (70, 75, 84), (190, 200, 212)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)


def parts():
    tub = case.tub()
    case.to_trimesh(tub).export(HERE / "model-tub-sound.stl")
    # a cut along a print layer just under the floor's top: the pocket, the groove and the slots
    zc = case.FLOOR - 0.05
    keep = Manifold.cube((500, 500, 500)).translate((-250, -250, zc - 500))
    tm = case.to_trimesh(tub ^ keep)
    on = (abs(tm.triangles_center[:, 2] - zc) < 1e-3) & (tm.face_normals[:, 2] > 0.99)
    tm.submesh([~on], append=True).export(HERE / "model-cut-sound-tub.stl")
    tm.submesh([on], append=True).export(HERE / "model-cut-sound-face.stl")
    trimesh.Trimesh().export(HERE / "model-cut-sound-bezel.stl")
    trimesh.Trimesh().export(HERE / "model-cut-sound-coreink.stl")   # the CoreInk would hide the pocket
    print("wrote the sound parts")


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


def section(title, origin, normal, axes, a0, a1, z0, z1, labels, S=28):
    """A section, drawn with the case's z (the print direction, and the CoreInk's front) up."""
    tub = trimesh.load(HERE / "model-tub-sound.stl")
    dev = trimesh.load(HERE / "model-coreink.stl")
    pad = 20
    img = Image.new("RGB", (int((a1 - a0) * S) + 2 * pad + 330, int((z1 - z0) * S) + 2 * pad + 50), BG)
    px = lambda a, z: (pad + (a - a0) * S, 50 + pad + (z1 - z) * S)   # noqa: E731
    fill(img, loops(dev, origin, normal, axes), DEV, px)
    fill(img, loops(tub, origin, normal, axes), TUB, px)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([0, 0, pad - 1, img.height], fill=BG)
    d.rectangle([px(a1, 0)[0], 0, img.width, img.height], fill=BG)
    d.rectangle([0, px(0, z0)[1], img.width, img.height], fill=BG)
    d.text((pad, 10), title, font=bold, fill=(30, 30, 30))
    ex = px(a1, 0)[0] + 10
    for a, z, text in labels:
        ax, ay = px(a, z)
        d.line([(ax, ay), (ex, ay)], fill=(120, 120, 120), width=1)
        d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=(40, 40, 40))
        d.text((ex + 6, ay - 9), text, font=small, fill=(30, 30, 30))
    return img


def sheet():
    gy = min(SD["cy"], case.TUNNEL["cy"] - case.TUNNEL["w"] / 2 - 0.5 - SD["groove_w"] / 2)
    fl = case.FLOOR
    a = section("Along the groove, to the left wall", (0, gy, 0), (0, 1, 0), [0, 2], -1.5, 31, -2.5, 6.5, [
        (SD["cx"], fl + 0.5, "the CoreInk's buzzer grille, on its back"),
        (SD["cx"] - 3, fl - 0.5, f"pocket and groove, {SD['depth']:g} mm deep"),
        (0.3, 4.2, f"slots through the left wall, up to {SD['slot_top']:g} mm"),
        (10, -1.2, "the case's back")], S=30)
    b = section("Across the buzzer, through the strap tunnel", (SD["cx"], 0, 0), (1, 0, 0), [1, 2], 20, 48, -2.5, 6.5, [
        (SD["cy"] - 3, fl + 1.2, "buzzer grille"),
        (SD["cy"] - 3, fl - 0.8, f"pocket, {SD['depth']:g} mm deep"),
        (SD["cy"] + 4.5, fl - 0.15, f"over the tunnel: {SD['over_tunnel']:g} mm deep, 0.5 mm left"),
        (case.TUNNEL["cy"], (case.TUNNEL["z0"] + case.TUNNEL["z1"]) / 2, "strap tunnel")], S=30)
    views = [("vent", "The left side: three slots near the back edge"), ("cut-sound", "Cut just under the floor's top, CoreInk out: pocket, groove, slots")]
    ims = [Image.open(HERE / f"view-{v}.png").convert("RGB") for v, _ in views]
    w, h = ims[0].size[0] // 2, ims[0].size[1] // 2
    W = max(2 * w, a.width + 20, b.width + 20)
    s = Image.new("RGB", (W, 140 + h + 60 + a.height + b.height + 40), BG)
    d = ImageDraw.Draw(s)
    d.text((30, 22), "stoprock case: a vent for the CoreInk's buzzer", font=bold, fill=(30, 30, 30))
    d.text((30, 64), "The buzzer beeps out of the CoreInk's back. A pocket in the floor under it, open to the CoreInk, leads by a "
           "groove to slots", font=reg, fill=(90, 90, 90))
    d.text((30, 92), "in the left wall: the back stays solid (it's against the broom or your chest) and the sound comes out the side.",
           font=reg, fill=(90, 90, 90))
    for i, (im, (_, label)) in enumerate(zip(ims, views)):
        s.paste(im.resize((w, h), Image.LANCZOS), (i * w, 140))
        d.text((i * w + w // 2, 140 + h + 12), label, font=reg, fill=(40, 40, 40), anchor="ma")
    y = 140 + h + 60
    s.paste(a, (20, y))
    s.paste(b, (20, y + a.height))
    s.save(HERE.parent / "sound-vent-mockup.png")
    print("wrote sound-vent-mockup.png")


if __name__ == "__main__":
    {"parts": parts, "sheet": sheet}[sys.argv[1]]()
