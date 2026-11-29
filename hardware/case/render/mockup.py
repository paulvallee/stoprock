"""Mock-up of the buttons: sections through each (square to its wall, and along a print layer),
cutaway parts for index.html's cut-* views, and a sheet of views.
python mockup.py cuts      (then node shoot.js btn-top btn-side buttons-in cut-top cut-power)
python mockup.py sheet     -> ../buttons-mockup.png   (needs model-coreink.stl, M5Stack's enclosure model)"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from manifold3d import Manifold
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

KEYS = {"top": case.TOP_KEY, "power": case.SIDE_KEY}
BG, TUB, DEV, PADC, KEYC = (244, 244, 242), (70, 75, 84), (200, 207, 216), (217, 84, 43), (40, 120, 200)
bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)


def cuts():
    """Each part cut along a print layer through a pad's middle, keeping the back half."""
    tub, bezel = case.tub(), case.bezel()
    coreink = trimesh.load(HERE / "model-coreink.stl")
    for name, k in KEYS.items():
        g = case.strip_geom(k)
        zm = (g["pz"][0] + g["pz"][1]) / 2
        keep = Manifold.cube((500, 500, 500)).translate((-250, -250, zm - 500))
        faces = []
        for part, m in (("tub", tub), ("bezel", bezel)):
            c = m ^ keep
            if c.is_empty():
                trimesh.Trimesh().export(HERE / f"model-cut-{name}-{part}.stl")
                continue
            tm = case.to_trimesh(c)
            on = (abs(tm.triangles_center[:, 2] - zm) < 1e-3) & (tm.face_normals[:, 2] > 0.99)
            tm.submesh([~on], append=True).export(HERE / f"model-cut-{name}-{part}.stl")
            if on.any():
                faces.append(tm.submesh([on], append=True))
        trimesh.util.concatenate(faces).export(HERE / f"model-cut-{name}-face.stl")
        ax = 1 if k is case.TOP_KEY else 0            # the axis out of the wall
        hc = (g["ph"][0] + g["ph"][1]) / 2
        n = np.eye(3)
        dev = coreink.slice_plane((0, 0, zm), (0, 0, -1)).slice_plane(n[ax] * (g["w_in"] - 6), n[ax])
        dev = dev.slice_plane(n[1 - ax] * (hc - 10), n[1 - ax]).slice_plane(n[1 - ax] * (hc + 10), -n[1 - ax])
        dev.export(HERE / f"model-cut-{name}-coreink.stl")
        print("wrote cut", name)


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


def drawing(title, mesh_tub, mesh_dev, origin, normal, axes, a0, a1, b0, b1, flip_b, labels, foot, S=34):
    """A section: axes picks the two case axes drawn (across, up); flip_b draws b growing downward."""
    pad, lab = 20, 400
    img = Image.new("RGB", (int((a1 - a0) * S) + 2 * pad + lab, int((b1 - b0) * S) + 2 * pad + 80), BG)
    px = (lambda a, b: (pad + (a - a0) * S, 50 + pad + (b - b0) * S)) if flip_b else \
         (lambda a, b: (pad + (a - a0) * S, 50 + pad + (b1 - b) * S))
    fill(img, loops(mesh_dev, origin, normal, axes), DEV, px)
    fill(img, loops(mesh_tub, origin, normal, axes), TUB, px)
    d = ImageDraw.Draw(img)
    x_end = pad + (a1 - a0) * S
    d.rectangle([0, 0, img.width, 50 + pad - 1], fill=BG)
    d.rectangle([0, 0, pad - 1, img.height], fill=BG)
    d.rectangle([x_end, 0, img.width, img.height], fill=BG)
    d.rectangle([0, 50 + pad + (b1 - b0) * S, img.width, img.height], fill=BG)
    d.text((pad, 10), title, font=bold, fill=(30, 30, 30))
    ex, ty = x_end + 40, None
    for a, b, text in sorted(labels, key=lambda L: px(L[0], L[1])[1]):
        ax_, ay = px(a, b)
        ty = ay if ty is None else max(ay, ty + 24)
        d.line([(ax_, ay), (ex - 25, ay), (ex, ty)], fill=(140, 140, 140), width=1)
        d.ellipse([ax_ - 4, ay - 4, ax_ + 4, ay + 4], fill=(30, 30, 30))
        d.text((ex + 6, ty - 9), text, font=small, fill=(30, 30, 30))
    d.text((pad, img.height - 26), foot, font=small, fill=(100, 100, 100))
    return img


def sections(name):
    k = KEYS[name]
    g = case.strip_geom(k)
    tub = trimesh.load(HERE / "model-tub.stl")
    dev = trimesh.load(HERE / "model-coreink.stl")
    w_in, w_out = g["w_in"], g["w_out"]
    hc, zc = (g["ph"][0] + g["ph"][1]) / 2, (g["pz"][0] + g["pz"][1]) / 2
    top = k is case.TOP_KEY
    wmid = (w_in + w_out) / 2
    # 1: square to the wall through the pad's middle; outside to the right, the print direction up
    origin, normal, axes = ((hc, 0, 0), (1, 0, 0), [1, 2]) if top else ((0, hc, 0), (0, 1, 0), [0, 2])
    a = drawing(f"{'Top' if top else 'Side'} button: section square to the wall",
                tub, dev, origin, normal, axes, w_in - 3.5, w_out + case.PAD_PROUD + 1, g["z0"] - 5, g["z1"] + 5, False, [
                    (w_out + case.PAD_PROUD - 0.4, zc, f"pad face, {case.PAD_PROUD:g} mm out of the case"),
                    (w_out + 1.0, g["pz"][1] + 0.9, f"flare, 45 degrees, {case.PAD_FLARE:g} mm all round"),
                    (wmid + 0.2, g["z1"] + (w_out - wmid - 0.2) + case.SLIT / 2, "slit above, 45 degrees"),
                    (wmid + 0.2, g["z0"] - (w_out - wmid - 0.2) - case.SLIT / 2, "slit below, 45 degrees"),
                    (w_in + g["depth"] + case.STRIP_T / 2, g["z1"] + 0.3, f"strip, {case.STRIP_T:g} mm thick"),
                    (w_in + 0.3, g["z1"] + case.STRIP_T + 1.4, "pocket from the inside"),
                    (w_in - case.PAD_INTO / 2, zc - 0.4, f"pusher, {case.PAD_INTO:g} mm into the case, on the key"),
                    (w_in - 1.0, g["z0"] - 3.0, "CoreInk"),
                ], "Outside of the case to the right; up is the print direction (the case's front).")
    # 2: along a print layer through the pad's middle; along the wall to the right, outside up
    axes2 = [0, 1] if top else [1, 0]
    b = drawing(f"{'Top' if top else 'Side'} button: a print layer", tub, dev, (0, 0, zc), (0, 0, 1), axes2,
                g["h0"] - 4, g["h1"] + 4, w_in - 3, w_out + case.PAD_PROUD + 1, False, [
                    (g["h0"] - 0.6, w_out - 1.0, "held here"),
                    ((g["h0"] + g["ph"][0]) / 2, w_out - case.STRIP_T / 2, f"strip, free {case.STRIP_FLEX:g} mm each side"),
                    (g["h1"] + 0.6, w_out - 1.0, "and here"),
                    (hc, w_out + case.PAD_PROUD - 0.5, "pad face"),
                    (g["ph"][1] + 0.9, w_out + 1.0, "flare: the foot on the strip stays small"),
                    (hc, w_in - case.PAD_INTO / 2, "pusher, on the key"),
                ], f"Pressing bends the strip along the printed lines. Strip {g['h1'] - g['h0']:.1f} mm between the slits' ends.")
    return a, b


def sheet():
    secs = [s for name in KEYS for s in sections(name)]
    views = [("btn-top", "Top button"), ("btn-side", "Side (power) button"), ("buttons-in", "From inside: the pockets"),
             ("cut-top", "Top button cut along a print layer"), ("cut-power", "Side button, cut the same way")]
    ims = [Image.open(HERE / f"view-{v}.png").convert("RGB") for v, _ in views]
    w, h = ims[0].size[0] // 2, ims[0].size[1] // 2
    W = max(3 * w, secs[0].width + secs[1].width + 40)
    rows_h = [max(secs[0].height, secs[1].height), max(secs[2].height, secs[3].height)]
    s = Image.new("RGB", (W, 150 + 2 * (h + 50) + sum(rows_h) + 40), BG)
    d = ImageDraw.Draw(s)
    d.text((30, 22), "stoprock case: floating buttons on slit strips", font=bold, fill=(30, 30, 30))
    d.text((30, 62), "Each pad's pusher, 1 mm inside its key's pressable outline, reaches 0.3 mm in, onto the key; outside, the pad flares "
           "at 45 degrees to a face 1 mm", font=reg, fill=(90, 90, 90))
    d.text((30, 90), "bigger than the key, 4 mm out. It floats on a strip of the wall between two 45-degree slits along the print layers, "
           "held at both ends, 0.7 mm thick.", font=reg, fill=(90, 90, 90))
    for i, (im, (_, label)) in enumerate(zip(ims, views)):
        x, y = (i % 3) * w, 140 + (i // 3) * (h + 50)
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + w // 2, y + h + 10), label, font=reg, fill=(40, 40, 40), anchor="ma")
    y = 140 + 2 * (h + 50)
    for r in range(2):
        s.paste(secs[2 * r], (10, y))
        s.paste(secs[2 * r + 1], (30 + secs[2 * r].width, y))
        y += rows_h[r]
    s.save(HERE.parent / "buttons-mockup.png")
    print("wrote buttons-mockup.png", s.size)


if __name__ == "__main__":
    {"cuts": cuts, "sheet": sheet}[sys.argv[1]]()
