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
DEV_R = CI["body"]["waist_corner_radius"]   # its outline's corner radius, at its widest
DEV_TAPER = CI["body"]["side_taper"]        # its sides come in this much at each face (widest mid-depth)
FIT = 0.05                               # clearance round the device, each side, at every depth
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
# The bezel is glued in (bezel v2): GLUE_GAP all round its sides in the rabbet, up to GLUE_TOP, then a
# short taper out to its full size at the rim's top (CT). Its bead is a trapezoid, 45-degree flanks,
# its crest GLUE_GAP short of the groove's depth: BEAD_Z gives the base's and the crest's heights.
GLUE_GAP = 0.12
GLUE_TOP = DEV_Z1 + 2.1
BEAD = GROOVE - GLUE_GAP
BEAD_Z = dict(base=(DEV_Z1 + 0.6, DEV_Z1 + 2.0), crest=(DEV_Z1 + 1.0, DEV_Z1 + 1.6))

# Buttons: over each of the CoreInk's keys a pad, PAD_INSET inside the outline of the key's flush,
# pressable part all round, standing PAD_PROUD out of the case and reaching PAD_INTO into it (across
# the fit gap, onto the key). It floats on a strip of the wall freed by two slits, one above
# it and one below, as phone cases do it: held at both ends, the strip bends like a little beam.
# The slits run along the print layers (the tub prints on its back), so the strip bends along its
# printed lines, never across them, and run STRIP_FLEX past the pad at each end, which is what lets
# it bend. They go through the wall at 45 degrees, closing towards the outside: hairlines you can't
# see through, a 45-degree roof to print, and pressing opens them; their ends are rounded so a tear
# can't start there. A pocket from the inside thins the strip to STRIP_T.
PAD_PROUD = 4.0      # how far the pads stand out of the case
PAD_PRESS = 0.1      # how far each pusher reaches past the device's outline, onto its key
PAD_INTO = FIT + PAD_PRESS   # so how far it stands out of the pocket's wall
PAD_INSET = 1.0      # each pad's pusher (through the wall, onto the key) is this much inside its key's outline
PAD_FLARE = 2.0      # outside, the pad widens by this much all round over its first PAD_FLARE out of the
                     # wall (45 degrees: prints unsupported), so its face is bigger than the key while its
                     # foot on the strip, which sets how freely the strip bends, stays pusher-sized
PAD_EDGE = 0.4       # a small chamfer round the pad's face
SLIT = 0.7           # each slit's height (about 0.5 mm square to its 45-degree faces)
SLIT_CLEAR = 0.5     # wall between a pad and its slits
STRIP_FLEX = 2.5     # the slits run this far past the pad at each end (longer is softer)
STRIP_T = 0.7        # the strip's thickness after the pocket (thinner is softer)

# Openings, from coreink.json: centres and sizes, in case coordinates
_f, _t, _r, _b, _k = CI["front"], CI["top"], CI["right"], CI["bottom"], CI["back"]
SCREEN = 30.0                                          # window (the CoreInk's is 28.75 x 28.25)
SCREEN_CY = dev(y=mid(_f["screen_window"]["y"]))

# Buttons: each pad is the exact outline of the part of the CoreInk's key you press, the flush part
# (not the recessed flexible tongue beside it): a rectangle with its two corners at one end rounded
# (coreink.json: top "key", right "power_key"). In case coordinates: along the wall (h) and z.
TOP_KEY = dict(h=[dev(x=v) for v in _t["key"]["x"]], z=[dev(z=v) for v in _t["key"]["z"]],
               round_end=_t["key"]["rounded_end"], r=_t["key"]["corner_radius"])
# Speaker slot: the CoreInk's buzzer most likely sounds through two small notches in its top face,
# beside the top key (coreink.json "sound_notches"), which the top wall would seal: one rounded slot
# straight up through the wall over them, SPEAKER_MARGIN clear of them, but stopping SPEAKER_WEB short
# of the top button's slits so the button's strip stays whole.
SPEAKER_SLOT = True
SPEAKER_MARGIN = 0.5
SPEAKER_WEB = 0.8
_sn = _t["sound_notches"]
SPEAKER = dict(x=[dev(x=min(r[0] for r in _sn["x"])) - SPEAKER_MARGIN, dev(x=max(r[1] for r in _sn["x"])) + SPEAKER_MARGIN],
               z=[dev(z=_sn["z"][0]) - SPEAKER_MARGIN, dev(z=_sn["z"][1]) + SPEAKER_MARGIN])
SIDE_KEY = dict(h=[dev(y=v) for v in _r["power_key"]["y"]], z=[dev(z=v) for v in _r["power_key"]["z"]],
                round_end=_r["power_key"]["rounded_end"], r=_r["power_key"]["corner_radius"])
# Rocker (dial) window, right side: centred on the dial wheel's slot (where its rim comes through
# the CoreInk's side) and ROCKER_MARGIN bigger than it all round, then a ROCKER_CHAMFER on its outside
# as an even offset, corners too: the window and its chamfer are the same distance from the wheel in
# every direction. The wall above it stays whole to the front.
_dial = _r["dial_window"]
_ch = _r["dial_channel"]
ROCKER_MARGIN = 1.5
ROCKER_CHAMFER = 1.5
ROCKER_SLOT_R = 0.5                                 # the slot's corners (about)
ROCKER = dict(cy=dev(y=mid(_ch["wheel_slot_y"])), cz=dev(z=mid(_ch["wheel_slot_z"])),
              h=_ch["wheel_slot_y"][1] - _ch["wheel_slot_y"][0] + 2 * ROCKER_MARGIN,
              t=_ch["wheel_slot_z"][1] - _ch["wheel_slot_z"][0] + 2 * ROCKER_MARGIN,
              r=ROCKER_SLOT_R + ROCKER_MARGIN, chamfer=ROCKER_CHAMFER)
ROCKER_TOP = _ch["wheel_slot_z"][1] + ROCKER_MARGIN   # in the CoreInk's z: the window's top edge
# Below the wheel the CoreInk's shell slopes down and out at 45 degrees (in case coordinates the plane
# x + z = ROCKER_BEVEL, along the whole dial): the window's bottom carries that same plane on through
# the case's wall, so the slope runs on unbroken from the CoreInk to the outside.
ROCKER_BEVEL = dev(x=_ch["bevel_x_plus_z"]) + FLOOR
# Bezel tab: along the dial the bezel, not the tub, forms the top of the rocker opening. The tub's rim
# there would be a thin flap (the rabbet behind it, the opening below it), so it is cut away and the
# bezel reaches out to the case's outer face instead, its underside the opening's mirrored 45-degree
# slope (it prints lying on its back, so that slope builds up from the plate with no support). The
# bezel is glued in (the snap doesn't hold), so it meets the tub with no gaps.
BEZEL_TAB = dict(x0=CW / 2 + CAV_W / 2 + RABBET, gap=0.0)        # its y range: rocker_outline at the outer face

_port = _b["port_opening"]
# USB-C opening, bottom: centred on the USB-C receptacle only (the Grove port behind it stays
# covered), and as big as a USB-C plug's overmould (the moulded grip round the metal plug), so the
# plug goes all the way in through the case's wall. The USB-C spec allows overmoulds up to 12.35 x
# 6.5 mm; USB_CLEAR more all round. A stadium: half-round ends left and right, straight top and bottom.
_usb = _b["usb_c"]
USB_PLUG = (12.35, 6.5)
USB_CLEAR = 0.5
USB = dict(cx=dev(x=_usb["centre"][0]), cz=dev(z=_usb["centre"][1]),
           w=USB_PLUG[0] + 2 * USB_CLEAR, t=USB_PLUG[1] + 2 * USB_CLEAR)
RESET = (dev(x=mid(_k["reset_button"]["x"])), dev(y=mid(_k["reset_button"]["y"])))
LOOP = None  # the old corner loop (dict(c=(-1.5, CH + 1.5), r_out=5.75, r_in=2.5, t=3.5)); replaced by the mount

# Back mount, for a lanyard or a broom: the back is thicker and has one tunnel running across it,
# open at both sides, level with the rocker window. A lanyard cord through it hangs the case upright and
# centred; a silicone band through it (its bonded overlap inside) holds the case on a broom handle.
# The back stays flat, so the tub prints standing on it (two rails down the back were dropped: the
# tub would have stood on them).
MOUNT_BACK = 2.0                 # how much thicker the back is (outer back at z = -MOUNT_BACK)
TUNNEL = dict(cy=dev(y=mid(_ch["wheel_slot_y"])), w=21.0, z0=-0.6, z1=1.4)   # across X; 21 x 2 mm opening, centred on the rocker window
# Cord holes, for dangling it on a lanyard: front to back through the case in line with the CoreInk's
# own corner holes at its two top corners, so a cord goes through case and device and girth-hitches
# round a corner, or through both to hang it level.
CORD_HOLES = [dev(x=c[0], y=c[1]) for c in _f["corner_holes"]["centres"] if c[1] > DEV_H / 2]
CORD_D = _f["corner_holes"]["diameter"]                # the device's bore (its back counterbore is wider)
RAILS = None   # was dict(dx=10.5, w=3.0, h=1.2, y0=8.0, y1=CH - 8.0): rails down the back

# The stoprock wordmark debossed in the back, below the tunnel, mirrored so it reads from behind
# (along the back's diagonal from top left to bottom right as seen from behind, the one away from the
# reset pinhole; its lower end 3 mm in from the edge, its upper end 1 mm clear of the cord hole).
# offset moves it across the diagonal, along along it (towards its lower end when negative).
LOGO_BACK = dict(w=55.0, angle=-float(np.degrees(np.arctan2(CH, CW))), offset=0.0, along=-1.5, depth=0.6)   # leaves 0.8 mm (4 layers) over the strap tunnel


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


def key_outline(k, grow=0.0):
    """A key's outline as (h, z) points, counter-clockwise, grown by `grow`: a rectangle along the
    wall (h) by z, the two corners at its rounded end rounded."""
    (h0, h1), (z0, z1), r = k["h"], k["z"], k["r"]
    back = k["round_end"] == "back"          # the back is low z
    pts = []
    for (ch, cz), rounded, a0 in (((h0, z0), back, 180), ((h1, z0), back, 270), ((h1, z1), not back, 0), ((h0, z1), not back, 90)):
        if not rounded:
            pts.append((ch, cz))
            continue
        sh, sz = (1 if ch == h0 else -1), (1 if cz == z0 else -1)
        for a in np.radians(np.linspace(a0, a0 + 90, 12)):
            pts.append((ch + sh * r + r * np.cos(a), cz + sz * r + r * np.sin(a)))
    cs = CrossSection([np.array(pts)])
    return cs.offset(grow, JoinType.Round, circular_segments=SEG) if grow else cs


def key_prism_y(k, grow, y0, y1):
    """A key's outline (h = x) grown by `grow`, from y0 to y1 (the top wall)."""
    cs = key_outline(k, grow)
    # extruded along Z then turned so Z becomes +Y: a 2D (u, v) lands at (u, y, -v)
    flipped = CrossSection([np.array([(x, -z) for x, z in poly][::-1]) for poly in cs.to_polygons()])
    return Manifold.extrude(flipped, y1 - y0).rotate((-90, 0, 0)).translate((0, y0, 0))


def key_prism_x(k, grow, x0, x1):
    """A key's outline (h = y) grown by `grow`, from x0 to x1 (the right wall)."""
    cs = key_outline(k, grow)
    # extruded along Z then turned so Z becomes +X: a 2D (u, v) lands at (x, v, -u)
    turned = CrossSection([np.array([(-z, y) for y, z in poly]) for poly in cs.to_polygons()])
    return Manifold.extrude(turned, x1 - x0).rotate((0, 90, 0)).translate((x0, 0, 0))


def ring_z(cx, cy, r_out, r_in, z0, z1):
    outer = Manifold.cylinder(z1 - z0, r_out, circular_segments=SEG).translate((cx, cy, z0))
    inner = Manifold.cylinder(z1 - z0 + 2, r_in, circular_segments=SEG).translate((cx, cy, z0 - 1))
    return outer - inner


def wall_of(k):
    """For a key's wall: a function turning (h, z, w) into case coordinates (w out of the case), and the
    wall's inside and outside faces along w."""
    if k is TOP_KEY:
        return (lambda h, z, w: (h, w, z)), CH / 2 + CAV_H / 2, CH
    return (lambda h, z, w: (w, h, z)), CW / 2 + CAV_W / 2, CW


def strip_geom(k):
    """A button's pad and strip: the pad's extent (along the wall, h; up it, z); the strip's, at the
    outside face (the slits start just beyond it); the wall's faces; the pocket's depth. The strip
    is nudged if need be so the slits, which spread inwards, come out between the floor and the
    bezel's rabbet."""
    to_case, w_in, w_out = wall_of(k)
    wall_t = w_out - w_in
    ph = (k["h"][0] + PAD_INSET, k["h"][1] - PAD_INSET)
    pz = (k["z"][0] + PAD_INSET, k["z"][1] - PAD_INSET)
    floor_z, ceil_z = DEV_Z0 + 0.1, DEV_Z1 - 0.2
    return dict(ph=ph, pz=pz, h0=ph[0] - STRIP_FLEX, h1=ph[1] + STRIP_FLEX,
                z0=max(pz[0] - SLIT_CLEAR, floor_z + wall_t + SLIT), z1=min(pz[1] + SLIT_CLEAR, ceil_z - wall_t - SLIT),
                w_in=w_in, w_out=w_out, depth=wall_t - STRIP_T, to_case=to_case)


def button(k, prism):
    """(cut, add) for one button: the two 45-degree slits and the inside pocket; the pad, from
    PAD_PROUD outside to PAD_INTO inside. prism(k, grow, a0, a1) extrudes the key's outline."""
    g = strip_geom(k)
    to_case, w_in, w_out, depth = g["to_case"], g["w_in"], g["w_out"], g["depth"]
    h0, h1, zo0, zo1 = g["h0"], g["h1"], g["z0"], g["z1"]
    hull = lambda pts: Manifold.hull_points([to_case(*p) for p in pts])           # noqa: E731
    wall_t, e, r2 = w_out - w_in, 0.6, np.sqrt(0.5)

    def slit(z_out, sign):
        """At the outside face its near edge is at z_out; it moves away from the strip (sign: +1
        above it, -1 below) by one mm per mm inwards. Rounded ends."""
        r = SLIT * r2 / 2                               # half its width square to its faces
        n = np.array([sign, 1.0]) * r2                  # (z, w): square to its faces, away from the strip
        d = np.array([1.0, -sign]) * r2                 # (z, w): along it, into the wall
        o = np.array([z_out, w_out])
        pts = []
        for t in (-e / r2, (wall_t + e) / r2):
            for hc, a0 in ((h0 + r, 90), (h1 - r, -90)):
                for a in np.radians(np.linspace(a0, a0 + 180, 9)):
                    zw = o + d * t + n * (r + r * np.sin(a))
                    pts.append((hc + r * np.cos(a), zw[0], zw[1]))
        return hull(pts)
    cut = slit(zo1, +1) + slit(zo0, -1)
    # the pocket from the inside, its top and bottom at 45 degrees, along the slits
    qz0, qz1 = zo0 - wall_t - SLIT, zo1 + wall_t + SLIT
    cut += hull([(h, z, w) for h in (h0, h1) for z, w in
                 ((qz0, w_in - e), (qz1, w_in - e), (qz0 + depth, w_in + depth), (qz1 - depth, w_in + depth))])
    # the pad: the pusher through the wall, then outside a 45-degree flare up to the face's size,
    # straight on to the face, and a small chamfer round the face
    pusher = prism(k, -PAD_INSET, w_in - PAD_INTO, w_out + 0.01)
    face = PAD_FLARE - PAD_INSET                       # the face's outline: the key's, grown by this
    thin = lambda grow, w: prism(k, grow, w - 0.005, w + 0.005)                    # noqa: E731
    tip = w_out + PAD_PROUD
    cap = Manifold.batch_hull([thin(-PAD_INSET, w_out), thin(face, w_out + PAD_FLARE),
                               thin(face, tip - PAD_EDGE), thin(face - PAD_EDGE, tip)])
    return cut, pusher + cap


def bezel_tab_y():
    """The bezel tab's y range: the rocker opening's at the case's outer face, plus 1 mm each end."""
    y0, y1 = rocker_outline(CW)[:2]
    return y0 - 1.0, y1 + 1.0


def rocker_outline(x):
    """The rocker opening at depth x (case coordinates): (y0, y1, z0, z1, bottom corner radius, top
    corner radius). Every side carries on the CoreInk's own shell round the wheel's slot: below, its
    45-degree slope (x + z = ROCKER_BEVEL); above, the same slope mirrored about the slot; at the ends,
    its flare along the dial (coreink.json "end_flare" mm along it per mm outwards, from the slot's
    ends at x 38). The top corners are rounded only above the bezel's back (DEV_Z1), so the whole
    curve is the bezel's and the tub's part of each end runs straight up to it."""
    sy, sz = _ch["wheel_slot_y"], _ch["wheel_slot_z"]
    x0 = dev(x=_ch["x"][0] + 0.1)                      # the slot's ends are measured here (x 38)
    k = _ch["end_flare"]
    zc = dev(z=mid(sz))
    z0 = ROCKER_BEVEL - x
    z1 = 2 * zc - z0
    y0, y1 = dev(y=sy[0]) - k * (x - x0), dev(y=sy[1]) + k * (x - x0)
    rb = min(ROCKER_SLOT_R + (x - x0), (z1 - z0) / 2 - 0.01)
    rt = max(0.0, min(z1 - DEV_Z1, (z1 - z0) / 2 - 0.01))
    return y0, y1, z0, z1, rb, rt


def rounded_box_x(y0, y1, z0, z1, rb, rt, x_a, x_b, n=10):
    """A box from y0..y1 by z0..z1 (its corners rounded: rb at the bottom, rt at the top), from x_a to x_b."""
    pts = []
    for (cy, cz, r, a0) in ((y1 - rb, z0 + rb, rb, -90), (y1 - rt, z1 - rt, rt, 0), (y0 + rt, z1 - rt, rt, 90), (y0 + rb, z0 + rb, rb, 180)):
        if r <= 1e-3:                                  # a sharp corner
            pts.append(((y1 if a0 in (-90, 0) else y0), (z1 if a0 in (0, 90) else z0)))
            continue
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            pts.append((cy + r * np.cos(a), cz + r * np.sin(a)))
    # extruded along Z then turned so Z becomes +X: a 2D (u, v) lands at (x, v, -u)
    cs = CrossSection([np.array([(-z, y) for y, z in pts])])
    return Manifold.extrude(cs, x_b - x_a).rotate((0, 90, 0)).translate((x_a, 0, 0))


def rocker_opening_pieces():
    """The opening round the dial wheel (see rocker_outline), as two convex pieces: hulls of its outline
    between depths where everything about it changes linearly (the top corners start rounding where
    its top reaches the bezel)."""
    def slice_at(x):
        return rounded_box_x(*rocker_outline(x), x - 0.005, x + 0.005)
    x_start = dev(x=_ch["x"][0]) + 0.05
    x_joint = DEV_Z1 + ROCKER_BEVEL - 2 * dev(z=mid(_ch["wheel_slot_z"]))     # where the top reaches the bezel
    return [Manifold.batch_hull([slice_at(x_start), slice_at(x_joint)]),
            Manifold.batch_hull([slice_at(x_joint), slice_at(CW + 0.5)])]


def rocker_opening():
    """The opening round the dial wheel, through the tub and the bezel."""
    a, b = rocker_opening_pieces()
    return a + b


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
def pocket():
    """The device's pocket: its outline FIT bigger all round at every depth. The CoreInk's sides lean
    in DEV_TAPER towards each face (it is widest mid-depth), so the pocket does too: two tapered
    halves meeting at the waist, then straight on up through the rim."""
    def slab(z, off):
        return prism_z(CW / 2, CH / 2, DEV_W + 2 * off, DEV_H + 2 * off, DEV_R + off, z - 0.001, z + 0.001)
    face, waist = FIT - DEV_TAPER, FIT
    return (Manifold.batch_hull([slab(FLOOR, face), slab(MID_Z, waist)])
            + Manifold.batch_hull([slab(MID_Z, waist), slab(DEV_Z1, face)])
            + prism_z(CW / 2, CH / 2, DEV_W + 2 * face, DEV_H + 2 * face, DEV_R + face, DEV_Z1 - 0.01, CT + 1))


def tub():
    body = prism_z(CW / 2, CH / 2, CW, CH, CASE_R, 0, CT)
    body -= pocket()                                                                     # the device's pocket
    body -= prism_z(CW / 2, CH / 2, CAV_W + 2 * RABBET, CAV_H + 2 * RABBET, DEV_R + FIT + RABBET, DEV_Z1, CT + 1)
    g = RABBET + GROOVE
    body -= prism_z(CW / 2, CH / 2, CAV_W + 2 * g, CAV_H + 2 * g, DEV_R + FIT + g, *GROOVE_Z)

    # the two buttons: a pad on a strip of the wall between two slits
    for k, prism in ((TOP_KEY, key_prism_y), (SIDE_KEY, key_prism_x)):
        cut, add = button(k, prism)
        body = body - cut + add

    # along the dial the bezel takes over the rim (BEZEL_TAB): the tub's rim is cut away there
    bt = BEZEL_TAB
    ty = bezel_tab_y()
    body -= Manifold.cube((CW + 1 - bt["x0"] + 0.05, ty[1] - ty[0] + 2 * bt["gap"], CT + 1 - DEV_Z1)).translate(
        (bt["x0"] - 0.05, ty[0] - bt["gap"], DEV_Z1))
    # and the sliver of wall the mirrored slope would leave under the bezel's edge (it couldn't print)
    x_in = CW / 2 + CAV_W / 2
    z_cut = x_in - (ROCKER_BEVEL - 2 * (dev(z=mid(_ch["wheel_slot_z"]))))     # the mirrored slope at the wall's inside
    # (exactly what lies over the opening: the opening swept up to the bezel, so no notch is left
    # in the tub at its rounded corners)
    lift = (0, 0, DEV_Z1 - z_cut + 0.1)
    over = Manifold.batch_boolean([Manifold.batch_hull([p, p.translate(lift)]) for p in rocker_opening_pieces()], OpType.Add)
    x_wall = x_in - DEV_TAPER - 0.05                                                 # the pocket's narrower face end
    body -= over ^ Manifold.cube((CW + 1 - x_wall, CH, DEV_Z1 - z_cut + 0.1)).translate((x_wall, 0, z_cut - 0.05))

    # the speaker slot in the top wall, over the CoreInk's sound notches
    if SPEAKER_SLOT:
        sx0, sx1 = SPEAKER["x"][0], min(SPEAKER["x"][1], strip_geom(TOP_KEY)["h0"] - SPEAKER_WEB)
        sz0, sz1 = SPEAKER["z"]
        body -= prism_y((sx0 + sx1) / 2, (sz0 + sz1) / 2, sx1 - sx0, sz1 - sz0, (sz1 - sz0) / 2 - 0.01,
                        CH / 2 + CAV_H / 2 - 0.5, CH + 0.5)

    # rocker opening in the right wall (and the fill): see rocker_opening()
    body -= rocker_opening()

    # USB-C opening, bottom wall
    us = USB
    body -= prism_y(us["cx"], us["cz"], us["w"], us["t"], us["t"] / 2 - 0.01, -0.5, WALL + 0.5)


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

    # reset pinhole, through the back's outer skin into the strap tunnel only (slide a band or cord
    # aside to use it): the floor above the tunnel stays whole, as a hole there couldn't be printed,
    # and the TPU flexes enough to press the reset through it
    body -= Manifold.cylinder(MOUNT_BACK + TUNNEL["z0"] + 1.0, 0.9, circular_segments=SEG).translate((RESET[0], RESET[1], -MOUNT_BACK - 0.5))

    # the cord holes, through the back (the device's bore carries it on to the bezel's)
    for x, y in CORD_HOLES:
        body -= Manifold.cylinder(FLOOR + MOUNT_BACK + 1.0, CORD_D / 2, circular_segments=SEG).translate((x, y, -MOUNT_BACK - 0.5))

    # the wordmark, debossed
    lg = LOGO_BACK
    t = np.radians(lg["angle"])
    cx, cy = CW / 2 + lg["offset"] * np.sin(t), CH / 2 + lg["offset"] * np.cos(t)
    cx, cy = cx + lg["along"] * np.cos(t), cy - lg["along"] * np.sin(t)
    body -= logo_solid(lg["w"]).rotate((0, 0, -lg["angle"])).translate((cx, cy, -MOUNT_BACK - 0.01))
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
    w, h = CAV_W + 2 * RABBET, CAV_H + 2 * RABBET      # fills the rim's rabbet (it is glued in: no gaps)
    r = DEV_R + FIT + RABBET
    def slab(z, off):
        return prism_z(CW / 2, CH / 2, w + 2 * off, h + 2 * off, r + off, z - 0.0005, z + 0.0005)
    g = GLUE_GAP
    plate = prism_z(CW / 2, CH / 2, w - 2 * g, h - 2 * g, r - g, DEV_Z1, GLUE_TOP)
    plate += Manifold.batch_hull([slab(GLUE_TOP, -g), slab(CT, 0)])   # tapering out to full size at the rim's top
    (b0, b1), (c0, c1) = BEAD_Z["base"], BEAD_Z["crest"]
    plate += Manifold.batch_hull([slab(b0, -g), slab(c0, BEAD), slab(c1, BEAD), slab(b1, -g)])
    plate += facets(w, h) ^ (Manifold.batch_hull([slab(GLUE_TOP, -g), slab(CT, 0)])  # kept within the plate's
                             + prism_z(CW / 2, CH / 2, w - 2 * g, h - 2 * g, r - g, CT, CT + 5))   # outline, GLUE_GAP in above the rim
    plate -= prism_z(CW / 2, SCREEN_CY, SCREEN, SCREEN, 1.5, DEV_Z1 - 1, CT + 5)             # screen window
    # no LED window: the green LED isn't used (the stopwatch icon shows timing in progress)
    bt = BEZEL_TAB                                     # along the dial, out to the case's outer face
    ty = bezel_tab_y()
    plate += Manifold.cube((CW - bt["x0"] + 0.1, ty[1] - ty[0], CT - DEV_Z1)).translate((bt["x0"] - 0.1, ty[0], DEV_Z1))
    plate -= rocker_opening()                          # the rocker opening's top: its mirrored 45-degree slope
    for x, y in CORD_HOLES:                            # the cord holes
        plate -= Manifold.cylinder(CT + 5 - DEV_Z1 + 1, CORD_D / 2, circular_segments=SEG).translate((x, y, DEV_Z1 - 1))
    return plate


# ------------------------------------------------------------------ export
def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)  # merging near-duplicate points can break the closed mesh


def main(which=("tub", "bezel")):
    """Writes the printable STLs named in which. The tub is now edited outside this file (tub v7):
    run `python3 case.py bezel` to write the bezel alone and leave it be."""
    parts = {name: (tub if name == "tub" else bezel)() for name in which}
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
    main(tuple(sys.argv[1:]) or ("tub", "bezel"))
