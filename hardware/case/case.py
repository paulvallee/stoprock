"""stoprock two-part TPU case for the M5Stack CoreInk: printable STL files for quoting.

    pip install manifold3d trimesh
    python hardware/case/case.py      -> hardware/case/*.stl (sizes and volumes for QUOTE.md)
    hardware/case/render/             -> preview.png (three.js in a headless browser; see its README)

Coordinates in millimetres: X across the width, Y up the height (Y = 0 at the bottom, where
USB-C is), Z through the thickness (Z = 0 the back).

The CoreInk's dimensions and the positions of its buttons, dial and ports come from our own record,
hardware/coreink/coreink.json (see hardware/coreink/DIMENSIONS.md).
"""
import json
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, OpType

HERE = Path(__file__).resolve().parent
CI = json.loads((HERE.parent / "coreink" / "coreink.json").read_text())   # the CoreInk's dimensions
SEG = 64  # segments per full circle on rounded corners

# ------------------------------------------------------------------ dimensions (mm)
DEV_W, DEV_H, DEV_T = CI["body"]["width"], CI["body"]["height"], CI["body"]["depth"]
DEV_R = 3.0                              # its corner radius (MEASURE)
FIT = 0.2                                # clearance round the device, each side
WALL = 2.5                               # side walls
FLOOR = 2.5                              # back
BEZEL_T = 2.5                            # front frame
CW, CH = DEV_W + 2 * WALL, DEV_H + 2 * WALL
CT = FLOOR + DEV_T + BEZEL_T
CASE_R = 6.0
CAV_W, CAV_H = DEV_W + 2 * FIT, DEV_H + 2 * FIT
DEV_Z0, DEV_Z1 = FLOOR, FLOOR + DEV_T    # the device's back and front faces
MID_Z = FLOOR + DEV_T / 2                # middle of the device's thickness
DEV_X0, DEV_TOP = WALL, WALL + DEV_H     # the device's left edge and top, in case coordinates


def dev(x=None, y=None, z=None):
    """Case coordinates of a point given in the CoreInk's own coordinates (coreink.json: x from its
    left edge, y up from its bottom, z from its back face)."""
    out = []
    if x is not None: out.append(x + WALL)
    if y is not None: out.append(y + WALL)
    if z is not None: out.append(z + FLOOR)
    return out[0] if len(out) == 1 else tuple(out)


def mid(r):
    return (r[0] + r[1]) / 2

RABBET = 1.2         # the tub's rim is cut back this much inside, for the bezel to sit in
GROOVE = 0.4         # snap groove in the rim (the bezel's bead clicks into it)
GROOVE_Z = (DEV_Z1 + 0.9, DEV_Z1 + 1.7)
BEAD = 0.35          # the bezel's bead, a little smaller than the groove

# Buttons: over each of the CoreInk's two keys, a tall plunger on a thin elastic skirt. The plunger
# runs through the wall and stands PLUNGER_PROUD out of it; a groove cut from the outside and one cut
# from the inside leave only a SKIRT_T membrane, in the middle of the wall, holding it. On its inside
# face a BUMP, the shape of the key's pressable part, reaches across the fit gap onto the key.
# Printing: the tub prints on its back, so the plungers stick out sideways. Each plunger's underside
# is a 45-degree V and every groove roof is at most the groove's depth (about 0.85 mm), so nothing
# near a skirt needs support (support torn out of a groove would tear the skirt).
PLUNGER_PROUD = 5.0     # how far a plunger stands out of the wall
PLUNGER_MARGIN = 0.6    # the plunger's outline beyond the key's, all round
PLUNGER_CHAMFER = 0.6   # round the plunger's outer end
SKIRT_W = 2.5           # the skirt's width, plunger to wall
SKIRT_T = 0.6           # the skirt's thickness (tune by test print: thinner or wider is softer)
BUMP = 0.3              # how far the bump stands off the plunger's inside face (the fit gap is 0.2)
BUMP_INSET = FIT        # the bump is this much inside the key's outline, so the fit play can't
                        # put it on the slot or the recessed tongue

# BUTTON_STYLE "strip" is the other way to free a plunger, as phone cases do it: no skirt all round,
# just two slits, one above and one below, about as long as the key, so the button sits on a key-
# sized strip of the wall held at both ends that bends like a little beam. The slits run horizontally
# (as the tub prints), so the strip bends along its printed lines, never across them. They go
# through the wall at 45 degrees, closing towards the outside (hairlines you can't see through, a
# 45-degree roof to print, and pressing opens them), with rounded ends so a tear can't start there.
# A pocket from the inside thins the strip to STRIP_T. A strip this short only bends if what is fixed
# to it is narrow, so both sides of the button meet it through a STEM_W stem, filleted at its root:
# outside, a pyramid standing CAP_GAP off the wall, wide enough at its base to cover the slits' ends
# and the top slit, tapering to a smaller face to press, its back edge chamfered so a glove or strap
# slides over it rather than hooking under; inside, a pyramid widening from the stem to the key's
# own shape. Every downward face is 45 degrees or steeper, so nothing needs support.
BUTTON_STYLE = "skirt"
STRIP_MARGIN_H = 1.0    # the strip beyond the key's outline, along the wall
STRIP_MARGIN_Z = 0.5    # and across it
STRIP_T = 0.7           # the strip's thickness after the pocket (thinner is softer)
SLIT = 0.7              # each slit's height (about 0.5 mm square to its 45-degree faces)
STEM_W = 1.6            # the stems, outside and inside (narrower is softer)
FILLET = 0.3            # each stem flares this much each side where it meets the strip
CAP_GAP = 0.5           # the pyramid's base off the wall, so the strip can bend under it
CAP_COVER = 0.5         # the pyramid's base beyond the slits
APEX_W = 4.0            # the pyramid's face to press: this wide
APEX_DROP = 2.0         # and its top this much below the base's
BACK_CHAMFER = 0.4      # round the pyramid's base, at the back
PAD = 0.4               # the key-shaped face inside is this thick before the pyramid widens back
# The CoreInk's two sound notches sit in its top face just beside the top key, where the case's top
# wall would seal them. SOUND_SLIT gives them a slit of their own, in line with the top button's
# bottom slit and like it (45 degrees, rounded ends), with a VENT_BRIDGE of wall between the two so
# the button's strip stays held at both ends: from outside, one slit with a break, like the break
# in a phone case's volume-key slit. A shallow pocket behind it joins the notches to it.
SOUND_SLIT = True
VENT_MARGIN = 0.5       # the vent slit and its pocket beyond the notches
VENT_BRIDGE = 1.0       # wall between the vent slit and the button's slit
VENT_POCKET = 0.8       # the vent pocket's depth

# Openings, from coreink.json: centres and sizes, in case coordinates
_f, _t, _r, _b, _k = CI["front"], CI["top"], CI["right"], CI["bottom"], CI["back"]
SCREEN = 30.0                                          # window (the CoreInk's is 28.75 x 28.25)
SCREEN_CY = dev(y=mid(_f["screen_window"]["y"]))

_sn = _t["sound_notches"]
SOUND_NOTCHES = dict(x=[dev(x=a) for a in (min(r[0] for r in _sn["x"]), max(r[1] for r in _sn["x"]))],
                     z=[dev(z=v) for v in _sn["z"]])
KEYS = {  # wall, the key's pressable outline (from coreink.json) in case coordinates (along the wall, z)
    "top": dict(wall="top", h=[dev(x=v) for v in _t["key"]["x"]], z=[dev(z=v) for v in _t["key"]["z"]],
                round_end=_t["key"]["rounded_end"], r=_t["key"]["corner_radius"]),
    "power": dict(wall="right", h=[dev(y=v) for v in _r["power_key"]["y"]], z=[dev(z=v) for v in _r["power_key"]["z"]],
                  round_end=_r["power_key"]["rounded_end"], r=_r["power_key"]["corner_radius"]),
}
# Rocker (dial) cut-out, right side: the CoreInk's dial window plus 0.5 mm at each end and 0.25 mm
# at the back edge (it runs through to the front face), with a chamfer round the outside so a thumb
# reaches the dial through the 2.5 mm wall.
_dial = _r["dial_window"]
ROCKER = dict(cy=dev(y=mid(_dial["y"])), cz=dev(z=(_dial["z"][0] - 0.25 + _dial["z"][1] + 0.25) / 2),
              h=_dial["y"][1] - _dial["y"][0] + 1.0, t=_dial["z"][1] - _dial["z"][0] + 0.5, chamfer=1.2)
_port = _b["port_opening"]
USB = dict(cx=dev(x=mid(_port["x"])), cz=dev(z=mid(_port["z"])), w=12.5, t=10.0)   # bottom: 12.25 x 9.75
RESET = (dev(x=mid(_k["reset_button"]["x"])), dev(y=mid(_k["reset_button"]["y"])))
LOOP = None  # the old corner loop (dict(c=(-1.5, CH + 1.5), r_out=5.75, r_in=2.5, t=3.5)); replaced by the mount

# Back mount, for a lanyard or a broom: the back is thicker and has one tunnel running across it,
# open at both sides, in the upper third. A lanyard cord through it hangs the case upright and
# centred; a silicone band through it (its bonded overlap inside) holds the case on a broom handle.
# The back stays flat, so the tub prints standing on it (two rails down the back were dropped: the
# tub would have stood on them).
MOUNT_BACK = 2.0                 # how much thicker the back is (outer back at z = -MOUNT_BACK)
TUNNEL = dict(cy=DEV_TOP - 16.0, w=21.0, z0=-0.6, z1=1.4)   # across X; 21 x 2 mm opening
RAILS = None   # was dict(dx=10.5, w=3.0, h=1.2, y0=8.0, y1=CH - 8.0): rails down the back

# Sound: the CoreInk's buzzer beeps out of a grille in the middle of its back, which the case's
# solid back would muffle, and holes through the back would be blocked by the broom or the chest.
# So (SOUND_VENT) a shallow pocket in the floor under the grille, open to the CoreInk, leads by a
# groove along the floor to three slots through the left wall, the side with nothing on it. Where
# the pocket crosses the strap tunnel it is shallower, to leave 0.5 mm of floor over the tunnel.
SOUND_VENT = False
_bz = _k["buzzer_grille"]
SOUND = dict(cx=dev(x=_bz["centre"][0]), cy=dev(y=_bz["centre"][1]), r=_bz["outer_diameter"] / 2 + 0.5,
             depth=1.0, over_tunnel=0.6, groove_w=6.0, slots=3, slot_w=1.4, rib=0.9, slot_top=5.0)

# The stoprock wordmark debossed in the back, below the tunnel, mirrored so it reads from behind
LOGO_BACK = dict(w=34.0, cy=17.0, depth=0.5)


# ------------------------------------------------------------------ shape helpers
def rrect(w, h, r):
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3)
    return CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, JoinType.Round, circular_segments=SEG)


def prism_z(cx, cy, w, h, r, z0, z1):
    """Rounded rectangle w x h (X x Y) centred on (cx, cy), from z0 to z1."""
    return Manifold.extrude(rrect(w, h, r), z1 - z0).translate((cx, cy, z0))


def prism_x(cy, cz, h, t, r, x0, x1):
    """Rounded rectangle h x t (Y x Z) centred on (cy, cz), from x0 to x1."""
    return Manifold.extrude(rrect(t, h, r), x1 - x0).rotate((0, 90, 0)).translate((x0, cy, cz))


def prism_y(cx, cz, w, t, r, y0, y1):
    """Rounded rectangle w x t (X x Z) centred on (cx, cz), from y0 to y1."""
    return Manifold.extrude(rrect(w, t, r), y1 - y0).rotate((-90, 0, 0)).translate((cx, y0, cz))


def ring_z(cx, cy, r_out, r_in, z0, z1):
    outer = Manifold.cylinder(z1 - z0, r_out, circular_segments=SEG).translate((cx, cy, z0))
    inner = Manifold.cylinder(z1 - z0 + 2, r_in, circular_segments=SEG).translate((cx, cy, z0 - 1))
    return outer - inner


def key_outline(k, inset=0.0):
    """A key's pressable outline as (h, z) points, counter-clockwise: a rectangle along the wall (h) by
    z, its two corners at the rounded end rounded."""
    (h0, h1), (z0, z1), r = k["h"], k["z"], k["r"]
    h0, h1, z0, z1, r = h0 + inset, h1 - inset, z0 + inset, z1 - inset, max(r - inset, 0.05)
    back = k["round_end"] == "back"          # the back is low z
    corners = [((h0, z0), back, 180), ((h1, z0), back, 270), ((h1, z1), not back, 0), ((h0, z1), not back, 90)]
    pts = []
    for (ch, cz), rounded, a0 in corners:
        if not rounded:
            pts.append((ch, cz))
            continue
        sh, sz = (1 if ch == h0 else -1), (1 if cz == z0 else -1)
        for a in np.radians(np.linspace(a0, a0 + 90, 12)):
            pts.append((ch + sh * r + r * np.cos(a), cz + sz * r + r * np.sin(a)))
    return np.array(pts)


def plunger_outline(k):
    """The plunger's outline as (h, z) points: the key's outline plus PLUNGER_MARGIN, squared off, with
    a 45-degree V underneath (towards the back, which is down as the tub prints) and small rounds."""
    key = CrossSection([key_outline(k)]).offset(PLUNGER_MARGIN, JoinType.Round, circular_segments=SEG)
    pts = np.array([p for poly in key.to_polygons() for p in poly])
    hc = (k["h"][0] + k["h"][1]) / 2
    half = (k["h"][1] - k["h"][0]) / 2 + PLUNGER_MARGIN
    z_top = k["z"][1] + PLUNGER_MARGIN
    z_tip = min(z - abs(h - hc) for h, z in pts)                  # the V just clears the key's outline
    return np.array([(hc, z_tip), (hc + half, z_tip + half), (hc + half, z_top), (hc - half, z_top), (hc - half, z_tip + half)])


def wall_frame(wall):
    """For a wall: a function turning (h, z) points into that wall's own 2D coordinates, and a 3 x 4
    matrix taking that wall's (u, v, w) to case coordinates, w pointing out of the case; plus the
    wall's inside and outside faces along w."""
    if wall == "right":     # h is y; (u, v, w) = (y, z, x)
        return (lambda pts: pts, np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float),
                CW / 2 + CAV_W / 2, CW)
    if wall == "top":       # h is x; (u, v, w) = (z, x, y)
        return (lambda pts: pts[::-1, ::-1], np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float),
                CH / 2 + CAV_H / 2, CH)
    raise ValueError(wall)


def slab(cs, w0, w1, frame):
    """A 2D shape in a wall's (u, v), extruded from w0 to w1 along its w, in case coordinates."""
    return Manifold.extrude(cs, w1 - w0).translate((0, 0, w0)).transform(frame)


def button(k):
    """(cut, add) for one button: the two grooves that free the skirt, and the plunger's proud part
    and bump. The plunger's part within the wall is the wall itself, left standing inside the grooves."""
    to_uv, frame, w_in, w_out = wall_frame(k["wall"])
    cs = lambda pts: CrossSection([to_uv(np.asarray(pts))])                       # noqa: E731
    plunger = cs(plunger_outline(k)).offset(-0.4, JoinType.Round, circular_segments=SEG).offset(0.4, JoinType.Round, circular_segments=SEG)
    band = plunger.offset(SKIRT_W, JoinType.Round, circular_segments=SEG) - plunger
    w_mid = (w_in + w_out) / 2
    cut = (slab(band, w_mid + SKIRT_T / 2, w_out + 0.5, frame)          # the groove from the outside
           + slab(band, w_in - 0.5, w_mid - SKIRT_T / 2, frame))        # and from the inside
    tip = w_out + PLUNGER_PROUD
    c = PLUNGER_CHAMFER
    proud = slab(plunger, w_out - 0.01, tip - c, frame) + Manifold.batch_hull(
        [slab(plunger, tip - c - 0.01, tip - c, frame), slab(plunger.offset(-c, JoinType.Round, circular_segments=SEG), tip - 0.01, tip, frame)])
    bump = slab(cs(key_outline(k, BUMP_INSET)), w_in - BUMP, w_in + 0.01, frame)
    return cut, proud + bump


def strip_geom(k):
    """A strip-style button's strip: along the wall (h0, h1) and, at the outside face, up it (z0, z1);
    the wall's inside and outside faces (w_in, w_out); the pocket's depth. The strip is the key plus
    STRIP_MARGIN_H along the wall and STRIP_MARGIN_Z across it, nudged if need be so the slits, which widen inwards, come out between the floor
    and the bezel's rabbet."""
    _, _, w_in, w_out = wall_frame(k["wall"])
    wall_t = w_out - w_in
    floor_z, ceil_z = DEV_Z0 + 0.1, DEV_Z1 - 0.2
    mh, mz = STRIP_MARGIN_H, STRIP_MARGIN_Z
    return dict(h0=k["h"][0] - mh, h1=k["h"][1] + mh,
                z0=max(k["z"][0] - mz, floor_z + wall_t + SLIT), z1=min(k["z"][1] + mz, ceil_z - wall_t - SLIT),
                w_in=w_in, w_out=w_out, depth=wall_t - STRIP_T)


def home_plate(hc, half, tip, top):
    """A home-plate outline as (h, z) points: a 45-degree V from its tip up to full width, then straight up."""
    return np.array([(hc, tip), (hc + half, tip + half), (hc + half, top), (hc - half, top), (hc - half, tip + half)])


def strip_button(k):
    """(cut, add) for one strip-style button: the two 45-degree slits and the inside pocket; the
    pyramid on its stem outside, and the pyramid on its stem inside. Points are worked out along the
    wall (h), up it (z, the print direction) and out of it (w), then turned into case coordinates."""
    to_uv, frame, w_in, w_out = wall_frame(k["wall"])
    case_pt = ((lambda h, z, w: (h, w, z)) if k["wall"] == "top" else (lambda h, z, w: (w, h, z)))
    hull = lambda pts: Manifold.hull_points([case_pt(*p) for p in pts])           # noqa: E731
    cs = lambda pts: CrossSection([to_uv(np.asarray(pts))])                        # noqa: E731
    thin = lambda pts, w: slab(cs(pts), w - 0.005, w + 0.005, frame)               # noqa: E731
    g = strip_geom(k)
    h0, h1, zo0, zo1, depth = g["h0"], g["h1"], g["z0"], g["z1"], g["depth"]
    hc = (h0 + h1) / 2
    wall_t = w_out - w_in
    e = 0.6                                             # run the cuts past each face
    r2 = np.sqrt(0.5)

    def slit(z_out, sign, h0=h0, h1=h1):
        """A 45-degree slit with rounded ends, from h0 to h1: at the outside face its near edge is at
        z_out; it moves away from the strip (sign: +1 above it, -1 below) by one mm per mm inwards."""
        gap = SLIT * r2                                 # its width square to its faces
        r = gap / 2
        n = np.array([sign, 1.0]) * r2                  # (z, w): square to its faces, away from the strip
        d = np.array([1.0, -sign]) * r2                 # (z, w): along it, into the wall
        o = np.array([z_out, w_out])
        pts = []
        for t in (-e / r2, (wall_t + e) / r2):
            for hcen, a0 in ((h0 + r, 90), (h1 - r, -90)):
                for a in np.radians(np.linspace(a0, a0 + 180, 9)):
                    zw = o + d * t + n * (r + r * np.sin(a))
                    pts.append((hcen + r * np.cos(a), zw[0], zw[1]))
        return hull(pts)
    cut = slit(zo1, +1) + slit(zo0, -1)
    # the pocket from the inside, its top and bottom at 45 degrees, along the slits
    pz0, pz1 = zo0 - wall_t - SLIT, zo1 + wall_t + SLIT
    cut += hull([(h, z, w) for h in (h0, h1) for z, w in
                 ((pz0, w_in - e), (pz1, w_in - e), (pz0 + depth, w_in + depth), (pz1 - depth, w_in + depth))])
    # the sound vent: a slit in line with the bottom one, over the CoreInk's notches, and a shallow
    # pocket joining the notches to it (its top at 45 degrees)
    if k["wall"] == "top" and SOUND_SLIT:
        sn = SOUND_NOTCHES
        v0, v1 = sn["x"][0] - VENT_MARGIN, sn["x"][1] + VENT_MARGIN
        if v1 > h0 - VENT_BRIDGE:
            v0, v1 = v0 - (v1 - (h0 - VENT_BRIDGE)), h0 - VENT_BRIDGE
        if v1 < h0:          # notches to the left of the button, as on the CoreInk
            cut += slit(zo0, -1, v0, v1)
            vz1 = sn["z"][1] + VENT_MARGIN
            cut += hull([(h, z, w) for h in (v0, v1) for z, w in
                         ((pz0, w_in - e), (vz1, w_in - e), (pz0 + VENT_POCKET, w_in + VENT_POCKET), (vz1 - VENT_POCKET, w_in + VENT_POCKET))])
    # outside: the stem, flared at its root along the wall (not across, where the slits are)
    sw = STEM_W / 2
    rect = lambda half: [(hc - half, zo0), (hc + half, zo0), (hc + half, zo1), (hc - half, zo1)]   # noqa: E731
    stem = (slab(cs(rect(sw)), w_out - 0.01, w_out + CAP_GAP + 0.01, frame)
            + Manifold.batch_hull([thin(rect(sw + FILLET), w_out), thin(rect(sw), w_out + FILLET)]))
    # the pyramid: home-plate outlines sharing one 45-degree V (its tip at the stem's foot), shrinking
    # along the wall and from the top as they go out; the base's back edge and the face's edge chamfered
    half_b = (h1 - h0) / 2 + CAP_COVER
    top_b = zo1 + SLIT + CAP_COVER
    half_t, top_t = APEX_W / 2, top_b - APEX_DROP
    wb, wt, c, cb = w_out + CAP_GAP, w_out + PLUNGER_PROUD, PLUNGER_CHAMFER, BACK_CHAMFER
    pyramid = Manifold.batch_hull([
        thin(home_plate(hc, half_b - cb, zo0, top_b - cb), wb),
        thin(home_plate(hc, half_b, zo0, top_b), wb + cb),
        thin(home_plate(hc, half_t, zo0, top_t), wt - c),
        thin(home_plate(hc, half_t - c, zo0 + c, top_t - c), wt)])
    # inside: a pyramid from the stem (flared at its root) to the key's own outline, then the key-shaped
    # face; its foot a V low enough that its underside is no flatter than 45 degrees
    kz0, kz1 = k["z"][0] + BUMP_INSET, k["z"][1] - BUMP_INSET
    w_face, w_root = w_in - BUMP + PAD, w_in + depth
    foot = max(kz0 - (w_root - w_face), zo0 - STRIP_T + 0.05)
    key = key_outline(k, BUMP_INSET)
    inner = Manifold.batch_hull([thin(home_plate(hc, sw + FILLET, foot, kz1), w_root + 0.005),
                                 thin(home_plate(hc, sw, foot + FILLET, kz1), w_root - FILLET),
                                 thin(key, w_face)])
    pad = slab(cs(key), w_in - BUMP, w_face + 0.01, frame)
    return cut, stem + pyramid + inner + pad


# ------------------------------------------------------------------ the logo
def logo_solid(width):
    """The stoprock wordmark as a solid LOGO_BACK depth thick, centred on the origin in X and Y,
    from z = 0 up, mirrored in X so it reads correctly from the back. Built from the logo image
    (tools/mockups/logo.py) one row of pixels at a time, then smoothed a little."""
    import sys
    sys.path.insert(0, str(HERE.parents[1] / "tools" / "mockups"))
    import logo
    from PIL import Image
    px = 0.08                                    # mm per pixel
    wm = logo.wordmark(band=0.14).convert("L")
    n = int(width / px)
    img = wm.resize((n, round(wm.height * n / wm.width)), Image.LANCZOS)
    w, h = img.size
    data = img.load()
    rects = []
    for y in range(h):
        x = 0
        while x < w:
            if data[x, y] < 128:
                x0 = x
                while x < w and data[x, y] < 128:
                    x += 1
                # mirrored: image x grows to the right, the model's x to the left as seen from behind
                rects.append(CrossSection.square(((x - x0) * px, px * 1.02)).translate(((w - x) * px - width / 2, (h - 1 - y) * px - h * px / 2)))
            else:
                x += 1
    shape = CrossSection.batch_boolean(rects, OpType.Add).offset(0.03, JoinType.Round).offset(-0.03, JoinType.Round)
    return Manifold.extrude(shape, LOGO_BACK["depth"] + 0.01)


# ------------------------------------------------------------------ the tub
def tub():
    body = prism_z(CW / 2, CH / 2, CW, CH, CASE_R, 0, CT)
    body -= prism_z(CW / 2, CH / 2, CAV_W, CAV_H, DEV_R + FIT, FLOOR, CT + 1)            # the device's pocket
    body -= prism_z(CW / 2, CH / 2, CAV_W + 2 * RABBET, CAV_H + 2 * RABBET, DEV_R + FIT + RABBET, DEV_Z1, CT + 1)
    g = RABBET + GROOVE
    body -= prism_z(CW / 2, CH / 2, CAV_W + 2 * g, CAV_H + 2 * g, DEV_R + FIT + g, *GROOVE_Z)

    # the two buttons: a plunger on a skirt over each key
    for k in KEYS.values():
        cut, add = (strip_button if BUTTON_STYLE == "strip" else button)(k)
        body = body - cut + add

    # rocker: an open cut-out in the right wall (a soft cover is a later iteration)
    rk = ROCKER
    x_in, c = CW - WALL - 0.5, rk["chamfer"]
    body -= prism_x(rk["cy"], rk["cz"], rk["h"], rk["t"], 2.0, x_in, CW + 0.5)
    # the chamfer: a tapered cut growing by c each side over the outer c mm of the wall
    flare = Manifold.extrude(rrect(rk["t"], rk["h"], 2.0), c + 0.02,
                             scale_top=((rk["t"] + 2 * c) / rk["t"], (rk["h"] + 2 * c) / rk["h"]))
    body -= flare.rotate((0, 90, 0)).translate((CW - c - 0.01, rk["cy"], rk["cz"]))

    # USB-C opening, bottom wall
    us = USB
    body -= prism_y(us["cx"], us["cz"], us["w"], us["t"], 2.0, -0.5, WALL + 0.5)


    # lanyard loop at the top-left corner (replaced by the back mount)
    if LOOP:
        lp = LOOP
        body += ring_z(*lp["c"], lp["r_out"], lp["r_in"], MID_Z - lp["t"] / 2, MID_Z + lp["t"] / 2)

    # back mount: a thicker back with a tunnel across it, and two rails
    body += prism_z(CW / 2, CH / 2, CW, CH, CASE_R, -MOUNT_BACK, 0.01)
    tn = TUNNEL
    body -= Manifold.cube((CW + 2, tn["w"], tn["z1"] - tn["z0"])).translate((-1, tn["cy"] - tn["w"] / 2, tn["z0"]))
    if RAILS:
        rl = RAILS
        for sx in (-1, 1):
            x = CW / 2 + sx * rl["dx"]
            body += prism_z(x, (rl["y0"] + rl["y1"]) / 2, rl["w"], rl["y1"] - rl["y0"], rl["w"] / 2 - 0.01,
                            -MOUNT_BACK - rl["h"], -MOUNT_BACK + 0.01)

    # reset pinhole, through the back: skin, tunnel and floor (slide a band or cord aside to use it)
    body -= Manifold.cylinder(FLOOR + MOUNT_BACK + 1, 0.9, circular_segments=SEG).translate((RESET[0], RESET[1], -MOUNT_BACK - 0.5))

    # sound: a pocket under the buzzer, a groove along the floor and slots through the left wall
    if SOUND_VENT:
        sd = SOUND
        top = FLOOR + 0.1
        tunnel_y0 = TUNNEL["cy"] - TUNNEL["w"] / 2
        deep = Manifold.cylinder(sd["depth"] + 0.1, sd["r"], circular_segments=SEG).translate((sd["cx"], sd["cy"], FLOOR - sd["depth"]))
        deep ^= Manifold.cube((CW, tunnel_y0 - 0.5, CT)).translate((0, 0, -1))          # off the tunnel only
        shallow = Manifold.cylinder(sd["over_tunnel"] + 0.1, sd["r"], circular_segments=SEG).translate((sd["cx"], sd["cy"], FLOOR - sd["over_tunnel"]))
        gy = min(sd["cy"], tunnel_y0 - 0.5 - sd["groove_w"] / 2)                        # the groove stays off the tunnel
        groove = Manifold.cube((sd["cx"] - WALL + 0.5, sd["groove_w"], sd["depth"] + 0.1)).translate((WALL - 0.5, gy - sd["groove_w"] / 2, FLOOR - sd["depth"]))
        body -= deep + shallow + groove
        n, w, rib = sd["slots"], sd["slot_w"], sd["rib"]
        span = n * w + (n - 1) * rib
        for i in range(n):
            y = gy - span / 2 + w / 2 + i * (w + rib)
            z0, z1 = FLOOR - sd["depth"], sd["slot_top"]
            body -= prism_x(y, (z0 + z1) / 2, w, z1 - z0, w / 2 - 0.01, -1.0, WALL + 0.5)

    # the wordmark, debossed
    lg = LOGO_BACK
    body -= logo_solid(lg["w"]).translate((CW / 2, lg["cy"], -MOUNT_BACK - 0.01 - 1)).translate((0, 0, 1))
    return body


# ------------------------------------------------------------------ for the renders only: a broom
# handle with a strap round it, and a lanyard (not printed)
HANDLE_R = 14.0


def capsule_path(points, r):
    """A round cord along a polyline: one capsule (hull of two spheres) per segment."""
    balls = [Manifold.sphere(r, circular_segments=24).translate(p) for p in points]
    return Manifold.batch_boolean([Manifold.batch_hull([a, b]) for a, b in zip(balls, balls[1:])], OpType.Add)


BAND_T = 1.0           # silicone band thickness
BAND_W = 20.0          # and width
CORD_R = 1.5           # 3 mm lanyard cord


def broom_band():
    """A silicone band through the tunnel and round the handle, its ends overlapped and bonded
    inside the tunnel (the doubled part)."""
    tn = TUNNEL
    back = -MOUNT_BACK - (RAILS["h"] if RAILS else 0)
    hz = -MOUNT_BACK - HANDLE_R
    z_in = tn["z0"] + 0.1                      # the band's inner face, in the tunnel
    core = CrossSection.hull_points([(0, z_in), (CW, z_in), (0, back), (CW, back)]
                                    + [(CW / 2 + HANDLE_R * np.cos(a), hz + HANDLE_R * np.sin(a))
                                       for a in np.linspace(0, 2 * np.pi, 96, endpoint=False)])
    ring = core.offset(BAND_T, JoinType.Round, circular_segments=64) - core
    lap = CrossSection.square((CW - 12, BAND_T - 0.05)).translate((6, z_in + BAND_T))   # the overlap, on top
    band2d = ring + lap
    return Manifold.extrude(band2d, BAND_W).rotate((90, 0, 0)).translate((0, tn["cy"] + BAND_W / 2, 0))


def cord_lanyard():
    """A 3 mm cord through the tunnel; its ends rise up the sides to a sliding cord-lock bead,
    then go on up as the neck loop."""
    tn = TUNNEL
    z = (tn["z0"] + tn["z1"]) / 2
    y, bead_y = tn["cy"], tn["cy"] + 62
    pts_l = [(CW / 2, y, z), (-0.5, y, z), (-3.0, y + 5, z), (CW / 2 - 2.2, bead_y - 6, z), (CW / 2 - 2.2, bead_y + 6, z),
             (-25, bead_y + 120, z)]
    pts_r = [(CW / 2, y, z), (CW + 0.5, y, z), (CW + 3.0, y + 5, z), (CW / 2 + 2.2, bead_y - 6, z), (CW / 2 + 2.2, bead_y + 6, z),
             (CW + 25, bead_y + 120, z)]
    cord = capsule_path(pts_l, CORD_R) + capsule_path(pts_r, CORD_R)
    bead = Manifold.cylinder(11, 5.0, circular_segments=48).rotate((-90, 0, 0)).translate((CW / 2, bead_y - 5.5, z))
    button = Manifold.cylinder(3, 2.4, circular_segments=32).translate((CW / 2, bead_y, z + 4.0))
    return cord, bead + button


def scene_parts():
    tn = TUNNEL
    hz = -MOUNT_BACK - HANDLE_R                  # the handle touches the back between the rails
    handle = Manifold.cylinder(260, HANDLE_R, circular_segments=96).rotate((-90, 0, 0)).translate((CW / 2, -120, hz))
    cord, cordlock = cord_lanyard()
    return {"handle": handle, "band": broom_band(), "cord": cord, "cordlock": cordlock}


# ------------------------------------------------------------------ the bezel
# The front is faceted: the outer edge is flush with the tub, and the window's corners rise to
# different heights, so the frame is made of tilted triangular planes (a cut-gem look that also
# stands the frame proud of the screen). Heights in mm above the tub's front, from the top-left
# window corner, clockwise.
FACET_RISE = (2.6, 0.8, 2.2, 0.6)
FACET_INNER_MID_RISE = (1.2, 2.0, 0.9, 1.7)  # the middle of each window side: top, right, bottom, left
FACET_MID_RISE = 0.0        # the middle of each outer side (0: the outer edge stays flush)
FACET_CHAMFER = 4.0         # the outer outline cuts the plate's rounded corners at 45 degrees


def facets(w, h):
    """The faceted top: convex pieces (one per triangle, down to the plate's front face) unioned."""
    x0, x1 = CW / 2 - w / 2, CW / 2 + w / 2
    y0, y1 = CH / 2 - h / 2, CH / 2 + h / 2
    c = FACET_CHAMFER
    # window corners, clockwise from top-left
    wx0, wx1 = CW / 2 - SCREEN / 2, CW / 2 + SCREEN / 2
    wy0, wy1 = SCREEN_CY - SCREEN / 2, SCREEN_CY + SCREEN / 2
    inner = [(wx0, wy1), (wx1, wy1), (wx1, wy0), (wx0, wy0)]
    inner = [(x, y, CT + r) for (x, y), r in zip(inner, FACET_RISE)]
    # outer outline, clockwise from the top-left corner: each corner is cut by a chamfer (two points)
    corners = [((x0, y1 - c), (x0 + c, y1)), ((x1 - c, y1), (x1, y1 - c)),
               ((x1, y0 + c), (x1 - c, y0)), ((x0 + c, y0), (x0, y0 + c))]
    tris = []
    for k in range(4):
        a, b = inner[k], inner[(k + 1) % 4]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, CT + FACET_INNER_MID_RISE[k])   # window side's middle
        A2 = (*corners[k][1], CT)               # end of this corner's chamfer
        B1 = (*corners[(k + 1) % 4][0], CT)     # start of the next corner's chamfer
        M = ((A2[0] + B1[0]) / 2, (A2[1] + B1[1]) / 2, CT + FACET_MID_RISE)
        A1 = (*corners[k][0], CT)
        tris += [(A1, A2, a), (A2, M, a), (M, m, a), (M, b, m), (M, B1, b)]
    pieces = []
    for t in tris:
        pts = [p for p in t] + [(x, y, CT - 0.3) for x, y, _ in t]
        pieces.append(Manifold.hull_points(pts))
    return Manifold.batch_boolean(pieces, OpType.Add)


def bezel():
    w, h = CAV_W + 2 * RABBET - 0.2, CAV_H + 2 * RABBET - 0.2      # sits in the rim's rabbet
    r = DEV_R + FIT + RABBET - 0.1
    plate = prism_z(CW / 2, CH / 2, w, h, r, DEV_Z1, CT)
    bead_w, bead_h = w + 2 * BEAD, h + 2 * BEAD
    plate += prism_z(CW / 2, CH / 2, bead_w, bead_h, r + BEAD, GROOVE_Z[0] + 0.05, GROOVE_Z[1] - 0.05)
    plate += facets(w, h)
    plate -= prism_z(CW / 2, SCREEN_CY, SCREEN, SCREEN, 1.5, DEV_Z1 - 1, CT + 5)             # screen window
    # no LED window: the green LED isn't used (the stopwatch icon shows timing in progress)
    return plate


# ------------------------------------------------------------------ export
def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)  # merging near-duplicate points can break the closed mesh


def main():
    t, b = tub(), bezel()
    parts = {"tub": t, "bezel": b} if BUTTON_STYLE == "skirt" else {f"tub-{BUTTON_STYLE}": t}
    stats = {}
    for name, m in parts.items():
        tm = to_trimesh(m)
        assert tm.is_watertight, name
        printable = tm.copy()
        # both print as modelled: the tub on its back, the bezel on its flat back (faceted front up)
        tm.export(HERE / "render" / f"model-{name}.stl")     # in model coordinates, for the renders
        printable.apply_translation(-printable.bounds[0])
        out = HERE / f"stoprock-case-{name}.stl"
        printable.export(out)
        ext = printable.extents
        stats[name] = (ext, tm.volume / 1000)
        print(f"wrote {out.relative_to(HERE.parents[1])}: {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm, "
              f"{tm.volume / 1000:.1f} cm3, about {tm.volume / 1000 * 1.21:.0f} g of TPU")
    for name, m in scene_parts().items():
        to_trimesh(m).export(HERE / "render" / f"model-{name}.stl")
    return stats


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:               # python case.py strip -> stoprock-case-tub-strip.stl
        BUTTON_STYLE = sys.argv[1]
    main()
