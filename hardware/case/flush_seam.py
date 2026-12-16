"""Makes the seam between the tub and the bezel flush: tub v15 -> v18, bezel v6 -> v9.

These two parts were edited outside case.py, so this edits their printable STLs directly and leaves
everything else in them as it was. The joint changes:

- the joint is a right triangle in section: its flat base continues the ledge (the bezel's floor)
  out into the wall, and its 45-degree slope runs back up to the wall. The tub's groove is 0.72 deep;
  the bezel's bead, 0.6 proud, prints with its base on the bed, and leaves a 0.12 mm glue line
  across the slope;
- above the groove (z 19.22) up to the rim's top (21.0) the bezel's sides sit exactly on the rim's
  inner wall, with no gap: the 0.12 mm gap that ran all the way up is gone;
- the old groove (z 19.0-20.6) is filled. That also clears a folded, inside-out scrap of the side
  button's pocket that rose 0.35 mm above the ledge in v15.

Where the tub's rim is cut away (along the dial, and over the USB-C opening) the bezel's tabs fill the
gap already and nothing changes. Everything is in model coordinates (see render/from_print.py): the
rim's inner wall is case.py's rabbet outline, 42.5 x 58.5 mm with R 5.35 corners.

    python3 flush_seam.py TUB_IN BEZEL_IN TUB_OUT BEZEL_OUT
"""
from pathlib import Path
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, Mesh

import case as C

RIM_TOP = C.CT                        # 21.0: the rim's top, and the bezel's back is at C.DEV_Z1 (18.5)
# The joint is a right triangle in section: its flat base continues the ledge (the bezel's floor) out
# into the wall, and its 45-degree slope runs back up to the wall. The groove in the tub is 0.72 deep at
# the ledge and meets the wall 0.72 up, leaving 0.53 of the 1.25 wall behind it; the bezel's bead is
# 0.6 proud at its floor and meets its side 0.6 up. The slopes are 0.12 apart across (0.085 square to
# them): the glue line.
GROOVE_DEPTH = 0.72
BEAD_PROUD = 0.6
GROOVE_TOP = C.DEV_Z1 + GROOVE_DEPTH  # 19.22: above this the seam is flush, up to the rim's top


def manifold(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def trimesh_of(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=False)


def welded(t):
    """An STL keeps only positions, so weld vertices that share one: manifold can leave several at one
    spot where a cut meets an existing face exactly. Faces that collapse, and pairs of back-to-back
    copies of one face, go."""
    u, inv = np.unique(t.vertices, axis=0, return_inverse=True)
    f = inv.ravel()[t.faces]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    _, inv2, cnt = np.unique(np.sort(f, axis=1), axis=0, return_inverse=True, return_counts=True)
    return trimesh.Trimesh(u, f[cnt[inv2.ravel()] == 1], process=False)


def edges_ok(t):
    _, n = np.unique(np.sort(t.edges, axis=1), axis=0, return_counts=True)
    return bool((n == 2).all())


def main(tub_in, bez_in, tub_out, bez_out):
    # Work in the tub file's own frame: the tub isn't moved at all, so its rim wall stays exactly on
    # case.py's rabbet outline (bit for bit, in float32) and the cuts below meet it cleanly. Moving the
    # tub instead rounds its vertices by a few millionths of a mm, and the near-coincident faces that
    # leaves turn into pinholes in the STL.
    tub_p, bez_p = trimesh.load(tub_in), trimesh.load(bez_in)
    zt = round(tub_p.bounds[0][2] + tub_p.extents[2] - C.CT, 4)   # model z + zt = file z (2.2)
    b = bez_p.bounds
    sec = bez_p.section(plane_origin=(0, 0, b[0][2] + 1.3), plane_normal=(0, 0, 1))
    pts = sec.vertices[sec.vertices[:, 0] < b[0][0] + 8.0]
    bez_shift = np.array((C.CW - b[1][0], C.CH / 2 - (pts[:, 1].min() + pts[:, 1].max()) / 2, C.DEV_Z1 + zt - b[0][2]))
    bez_shift = bez_shift.round(3)                    # it's (0.85, 0, 20.7): drop the float noise
    bez_p.apply_translation(bez_shift)
    T, B = manifold(tub_p), manifold(bez_p)

    def Z(z):
        return z + zt

    def prism(cs, z0, z1):
        return Manifold.extrude(cs, z1 - z0).translate((0, 0, Z(z0)))

    R = C.rrect(C.CAV_W + 2 * C.RABBET, C.CAV_H + 2 * C.RABBET, C.DEV_R + C.FIT + C.RABBET).translate((C.CW / 2, C.CH / 2))
    grow = lambda d: R.offset(d, JoinType.Round, circular_segments=C.SEG)          # noqa: E731
    wall = T.slice(Z(RIM_TOP - 0.2))                  # where the rim stands (not along the dial, not over the USB-C)
    assert (R ^ wall).area() < 1e-3, "the rim's inner wall isn't case.py's rabbet outline"

    def slab(cs, z):
        return prism(cs, z - 0.0005, z + 0.0005)

    def triangle(d, sink=0.0):
        # flat base at the ledge from R out to d, 45-degree slope back to R d higher; sink carries the
        # slope on past R, inward, so a bead joins into the bezel's side instead of meeting it face to face
        return Manifold.batch_hull([prism(grow(d), C.DEV_Z1, C.DEV_Z1 + 0.001), slab(grow(-sink), C.DEV_Z1 + d + sink)])

    # the tub: fill the old groove (19.0-20.6) where the wall stands, then cut the new one
    # (stopped 0.02 short of the wall's ends, along the dial and over the USB-C: ending exactly on
    # their faces pinches the mesh there)
    # (slicing leaves hair-thin slivers along the corners' arcs, where the slice is a millionth off R:
    # those are dropped, or the 0.02 would keep the fill off the wall there too)
    gaps = CrossSection.compose([g for g in ((grow(3.0) - R) - wall).decompose() if g.area() > 0.01])
    gaps = gaps.offset(0.02, JoinType.Miter)
    T = T + prism((grow(0.5) - R) - gaps, 18.97, 20.65)   # all of the old groove; the new cut follows
    # (no need to clip the groove to the wall: above the ledge the tub is only wall; inside R the cut
    # only takes air above the ledge, and its base lies on the ledge's own plane)
    T = T - triangle(GROOVE_DEPTH, sink=0.1)

    # the bezel: nothing outside the wall's line where the wall stands, its side made up to that line
    # from its back to the rim's top, and the new bead
    B = B - prism(wall, C.DEV_Z1 - 0.1, RIM_TOP)
    band = (R - grow(-0.6)) ^ wall.offset(0.7, JoinType.Miter)
    added = prism(band, C.DEV_Z1, RIM_TOP) - B
    B = B + prism(band, C.DEV_Z1, RIM_TOP)
    # (clipped to a ring along the wall: the hull fills the whole outline. The ring stops 0.02 short of
    # the wall's ends, like the fill, so the bead doesn't poke out into the gaps under the tabs)
    B = B + (triangle(BEAD_PROUD, sink=0.1) ^ prism(((grow(3.0) - R) - gaps) + (R - grow(-0.3)), C.DEV_Z1, 20.0))
    print(f"bezel: {added.volume():.1f} mm3 added along its sides to close the gap")

    clash = (T ^ B).volume()
    print(f"tub/bezel overlap: {clash:.3f} mm3")
    assert clash < 0.05

    for m, shift, name, out, src in ((T, (0, 0, 0), "tub", tub_out, tub_in), (B, bez_shift, "bezel", bez_out, bez_in)):
        pieces = [p for p in m.decompose() if p.volume() > 1e-3]   # drop zero-volume slivers manifold can leave
        assert len(pieces) == 1, (name, [p.volume() for p in m.decompose()])
        t = welded(trimesh_of(pieces[0].translate(tuple(-np.asarray(shift)))))   # back to the file's own frame
        assert edges_ok(t) and t.is_winding_consistent, name
        orig = trimesh.load(src)
        # same frame as the file it came from: the tub's box is unchanged; the bezel's bead can reach past
        # its old outline, but it still sits on the bed at z 0
        assert np.allclose(t.bounds[0] if name == "tub" else t.bounds[0][2], orig.bounds[0] if name == "tub" else orig.bounds[0][2], atol=1e-3), (name, t.bounds[0], orig.bounds[0])
        t.export(out)
        r = trimesh.load(out)                          # check the file as a slicer will read it
        assert r.is_watertight and len(r.split(only_watertight=False)) == 1, (name, r.is_watertight, len(r.split(only_watertight=False)))
        print(f"wrote {Path(out).name}: {r.extents[0]:.2f} x {r.extents[1]:.2f} x {r.extents[2]:.2f} mm, "
              f"{r.volume / 1000:.2f} cm3 (was {orig.volume / 1000:.2f})")

if __name__ == "__main__":
    main(*sys.argv[1:5])
