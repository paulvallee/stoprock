"""Mock-up of the strip-style (pyramid) buttons: cutaway models through each button for index.html's
cut-* views, then a sheet of views.   python mockup.py cuts   (then TUB=strip node shoot.js ...)
                                      python mockup.py sheet  -> ../pyramid-mockup.png"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from manifold3d import Manifold
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import case  # noqa: E402

case.BUTTON_STYLE = "strip"


def cuts():
    """Each part cut along a print layer through a key's middle, keeping the back half: shows the strip
    held at both ends, the two stems, the cap standing off the wall and the pad on the key. (The
    CoreInk's model is a shell, so it is sliced, not solid-cut, and cropped to the key's corner.)"""
    tub, bezel = case.tub(), case.bezel()
    coreink = trimesh.load(HERE / "model-coreink.stl")
    big = 500
    for name, k in case.KEYS.items():
        zm = (k["z"][0] + k["z"][1]) / 2
        keep = Manifold.cube((big, big, big)).translate((-big / 2, -big / 2, zm - big))
        faces = []
        for part, m in (("tub", tub), ("bezel", bezel)):
            part_cut = m ^ keep
            if part_cut.is_empty():          # the bezel is all in front of the cut
                trimesh.Trimesh().export(HERE / f"model-cut-{name}-{part}.stl")
                continue
            tm = case.to_trimesh(part_cut)
            on = (abs(tm.triangles_center[:, 2] - zm) < 1e-3) & (tm.face_normals[:, 2] > 0.99)
            tm.submesh([~on], append=True).export(HERE / f"model-cut-{name}-{part}.stl")
            if on.any():
                faces.append(tm.submesh([on], append=True))
        trimesh.util.concatenate(faces).export(HERE / f"model-cut-{name}-face.stl")   # the cut faces, shaded apart
        # the CoreInk's shell, near the key only (its insides would clutter the view)
        _, _, w_in, _ = case.wall_frame(k["wall"])
        ax = 1 if k["wall"] == "top" else 0               # the axis out of the wall
        hax = 1 - ax
        hc = (k["h"][0] + k["h"][1]) / 2
        dev = coreink.slice_plane((0, 0, zm), (0, 0, -1))
        n = np.eye(3)
        dev = dev.slice_plane(n[ax] * (w_in - 6), n[ax])
        dev = dev.slice_plane(n[hax] * (hc - 10), n[hax]).slice_plane(n[hax] * (hc + 10), -n[hax])
        dev.export(HERE / f"model-cut-{name}-coreink.stl")
        print("wrote cut", name)


def sheet():
    views = [("front-strip", "Assembled"), ("btn-top-strip", "Top button: the pyramid on its stem"),
             ("btn-side-strip", "Side (power) button"), ("cut-top", "Top button, cut along a print layer: both pyramids, stems, strip"),
             ("cut-power", "Side button, cut the same way"), ("buttons-in-strip", "From inside: the pocket, the inside pyramid")]
    bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    reg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    ims = [Image.open(HERE / f"view-{v}.png").convert("RGB") for v, _ in views]
    w, h = ims[0].size[0] // 2, ims[0].size[1] // 2
    cap, cols = 60, 3
    s = Image.new("RGB", (w * cols, 150 + (h + cap) * 2), (244, 244, 242))
    d = ImageDraw.Draw(s)
    d.text((30, 25), "stoprock case: pyramid buttons on key-sized strips", font=bold, fill=(30, 30, 30))
    d.text((30, 72), "Each button: a strip of the wall the size of the key, freed by two 45-degree slits and held at both ends; "
           "outside, a pyramid on a 1.6 mm stem,", font=reg, fill=(90, 90, 90))
    d.text((30, 100), "0.5 mm off the wall, 5 mm proud; inside, a pyramid from a stem the same width to the key's shape. "
           "White TPU; the CoreInk in blue-grey.", font=reg, fill=(90, 90, 90))
    for i, (im, (_, label)) in enumerate(zip(ims, views)):
        x, y = (i % cols) * w, 150 + (i // cols) * (h + cap)
        s.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + w // 2, y + h + 12), label, font=reg, fill=(40, 40, 40), anchor="ma")
    s.save(HERE.parent / "pyramid-mockup.png")
    print("wrote pyramid-mockup.png")


if __name__ == "__main__":
    {"cuts": cuts, "sheet": sheet}[sys.argv[1]]()
