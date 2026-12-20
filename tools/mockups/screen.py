"""Pixel-exact mockups of the stoprock screens (200 x 200, 1-bit), as agreed in docs/SPEC.md."""
from pathlib import Path
import tempfile

from PIL import BdfFontFile, Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "assets" / "fonts"
DSEG = FONTS / "DSEG7Classic-Bold.ttf"
OFF_PAGE_PATH = ROOT / "assets" / "screens" / "wake-screen-200x200-1bit.png"

W = H = 200
TIP_H = 26  # competition's badge strip

_bdf_cache = {}


def bdf(name):
    """Load a BDF bitmap font (converted to Pillow's format in a temp dir)."""
    if name not in _bdf_cache:
        out = Path(tempfile.gettempdir()) / "stoprock-fonts"
        out.mkdir(exist_ok=True)
        with open(FONTS / f"{name}.bdf", "rb") as fp:
            BdfFontFile.BdfFontFile(fp).save(str(out / name))
        _bdf_cache[name] = ImageFont.load(str(out / f"{name}.pil"))
    return _bdf_cache[name]


# --------------------------------------------------------------------------- text helpers
_ink = {}


def ink(s, font):
    """Bounding box of the black pixels when s is drawn at (0, 0)."""
    key = (s, id(font))
    if key not in _ink:
        pad = 40
        im = Image.new("1", (len(s) * 80 + 2 * pad, 160), 1)
        dd = ImageDraw.Draw(im)
        dd.fontmode = "1"
        dd.text((pad, pad), s, font=font, fill=0)
        l, t, r, b = Image.eval(im.convert("L"), lambda v: 255 - v).getbbox()
        _ink[key] = (l - pad, t - pad, r - pad, b - pad)
    return _ink[key]


# Letter pairs that touch at small sizes once drawn in 1 bit ("cl" reads as "d"): a pixel goes between.
LOOSE_PAIRS = ("cl",)


def text_in_box(d, s, font, x0, x1, y0, y1, align="right", margin=4, fill=0, loosen=()):
    if isinstance(font, SegFont):
        return font.draw_in_box(d, s, x0, x1, y0, y1, align, margin)
    cuts = [i + 1 for i in range(len(s) - 1) if s[i:i + 2] in loosen]
    l, t, r, b = ink(s, font)
    w = r - l + len(cuts)
    x = {"right": x1 - margin - w - l, "left": x0 + margin - l}.get(align, (x0 + x1 - w) / 2 - l)
    y = (y0 + y1 - (b - t)) / 2 - t
    start = 0
    for k, end in enumerate(cuts + [len(s)]):
        d.text((round(x + font.getlength(s[:start]) + k), round(y)), s[start:end], font=font, fill=fill)
        start = end


def dseg_number(d, val, font, x0, x1, y0, y1, margin=3, align="right", fill=0):
    """DSEG7 number with a small square decimal point, right-aligned (or centred) in the box."""
    ip, fp = f"{val:.2f}".split(".")
    li, ti, ri, bi = ink(ip, font)
    lf, tf, rf, bf = ink(fp, font)
    t, b = min(ti, tf), max(bi, bf)
    dot, gap = max(3, round((b - t) * 0.13)), 2
    total = (ri - li) + gap + dot + gap + (rf - lf)
    x = x1 - margin - total if align == "right" else (x0 + x1 - total) / 2
    y = (y0 + y1 - (b - t)) / 2 - t
    glyphs(d, ip, font, round(x - li), round(y), fill)
    xd = x + (ri - li) + gap
    yb = y + b
    d.rectangle([round(xd), round(yb - dot), round(xd + dot - 1), round(yb - 1)], fill=fill)
    glyphs(d, fp, font, round(xd + dot + gap - lf), round(y), fill)


def glyphs(d, s, font, x, y, fill=0):
    """Draw s one glyph at a time, each at a whole-pixel advance: as the firmware does.
    (Pillow lays a string out at fractional advances, which can shift a glyph by a pixel.)"""
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill)
        x += round(font.getlength(ch))


# --------------------------------------------------------------------------- drawn segments
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
            "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g"}


class SegFont:
    """Seven-segment digits drawn from rectangles, with the corner pixels left empty."""

    def __init__(self, h, w, t, gap, dot=None, prop=False, solid_one=False):
        self.h, self.w, self.t, self.gap, self.prop = h, w, t, gap, prop
        self.dot = dot or t
        self.solid_one = solid_one  # "1" as one stroke: at big sizes the gap between its two reads as "!"

    def _width(self, ch):
        if ch == ".":
            return self.dot
        if ch == "1" and self.prop:
            return self.t
        return self.w

    def width(self, s):
        return sum(self._width(c) for c in s) + self.gap * (len(s) - 1)

    def _digit(self, d, ch, x, y, fill=0):
        w, h, t = self.w, self.h, self.t
        segs = SEGMENTS.get(ch, "")
        m = (h - t) // 2
        c = 1 if t == 1 else t - 1
        extra = 1 if t == 1 else 0

        def r(x0, y0, x1, y1):
            d.rectangle([x + x0, y + y0, x + x1 - 1, y + y1 - 1], fill=fill)

        if ch == "1" and self.solid_one:
            r(w - t, c, w, h - c)
            return
        if "a" in segs: r(c, 0, w - c, t)
        if "g" in segs: r(c, m, w - c, m + t)
        if "d" in segs: r(c, h - t, w - c, h)
        if "f" in segs: r(0, c, t, m + t - c + extra)
        if "b" in segs: r(w - t, c, w, m + t - c + extra)
        if "e" in segs: r(0, m + c, t, h - c)
        if "c" in segs: r(w - t, m + c, w, h - c)

    def draw(self, d, s, x, y, fill=0):
        for ch in s:
            if ch == ".":
                d.rectangle([x, y + self.h - self.dot, x + self.dot - 1, y + self.h - 1], fill=fill)
            elif ch == "1" and self.prop:
                self._digit(d, ch, x - (self.w - self.t), y, fill)
            else:
                self._digit(d, ch, x, y, fill)
            x += self._width(ch) + self.gap

    def draw_in_box(self, d, s, x0, x1, y0, y1, align="right", margin=4, fill=0):
        w = self.width(s)
        x = {"right": x1 - margin - w, "left": x0 + margin}.get(align, (x0 + x1 - w) // 2)
        self.draw(d, s, x, (y0 + y1 - self.h) // 2, fill)


_fonts = None


def fonts():
    """Created once: ink() caches measurements by font object, so fonts must not be recreated
    (a new font object can reuse an old one's id and pick up its measurements)."""
    global _fonts
    if _fonts is None:
        _fonts = _make_fonts()
    return _fonts


def _make_fonts():
    from logo import NUNITO

    menu_title = ImageFont.truetype(str(NUNITO), 18)
    menu_title.set_variation_by_name("ExtraBold")
    menu_detail = ImageFont.truetype(str(NUNITO), 13)
    menu_detail.set_variation_by_name("Bold")
    return dict(
        menu_title=menu_title,
        menu_detail=menu_detail,
        label=bdf("spleen-6x12"),
        hint=bdf("spleen-12x24"),  # the hold hints
        big=ImageFont.truetype(str(DSEG), 37),  # the newest stone, at the top
        big_long=ImageFont.truetype(str(DSEG), 33),  # ... an H2H of 20.00s, too wide at 37
        top_small=ImageFont.truetype(str(DSEG), 24),  # coach page 2's newest stone
        row=SegFont(h=12, w=7, t=2, gap=2, dot=2),
        tiny=SegFont(h=9, w=5, t=1, gap=1),  # equal-width cells: a "1" sits on the right
        pct=ImageFont.truetype(str(DSEG), 16),
        coach_pct=ImageFont.truetype(str(DSEG), 20),
        xl=ImageFont.truetype(str(DSEG), 72),  # Basic XL: a time across the full width ("13.92": 185 px)
        xl_long=ImageFont.truetype(str(DSEG), 60),  # ... an H2H of 20.00s, too wide at 72
    )


# --------------------------------------------------------------------------- percentage
def percent_of(made, n):
    """Rounded percentage, half up (as the firmware rounds; Python's round() rounds half to even)."""
    return (made * 200 + n) // (2 * n)


def big_percent(d, f, pct, x0, x1, y0, y1):
    """DSEG7 digits packed by their ink and a % sign drawn to match, centred in the box."""
    n = str(pct)
    boxes = [ink(c, f) for c in n]
    t, b = min(bx[1] for bx in boxes), max(bx[3] for bx in boxes)
    dh = b - t
    ph = min(dh, 16)
    pw, st, q = round(ph * 0.6), 2, 3
    gap = 2 if len(n) > 2 else 3
    total = sum(bx[2] - bx[0] for bx in boxes) + gap * len(n) + pw
    x = (x0 + x1 - total) / 2
    ytop = (y0 + y1 - dh) / 2
    for c, bx in zip(n, boxes):
        d.text((round(x - bx[0]), round(ytop - t)), c, font=f, fill=0)
        x += (bx[2] - bx[0]) + gap
    x, y = round(x), round((y0 + y1 - ph) / 2)
    d.rectangle([x, y, x + q - 1, y + q - 1], fill=0)
    d.rectangle([x + pw - q, y + ph - q, x + pw - 1, y + ph - 1], fill=0)
    d.line([(x + pw - 1, y), (x, y + ph - 1)], fill=0, width=st)


MENU_ITEMS = (
    ("Tutorials", "Learn the controls"),
    ("Basic XL", "Extra-large times"),
    ("Basic", "Just the stopwatch"),
    ("Competition", "Times only, by player"),
    ("League", "Team times, your shots"),
    ("Coach", "Track the whole team"),
    ("Preferences", "Device settings"),
)
TUTORIAL_MENU_ITEMS = (
    ("Basic", "Buttons and times"),
    ("Competition", "Player times and history"),
    ("League", "Times and your shots"),
    ("Coach", "Times and the team log"),
    ("Back", "Return to modes"),
)
PREFERENCES_MENU_ITEMS = (
    ("Sounds", "Mute or set volumes"),
    ("Screen", "Rotate the display"),
    ("Refreshes", "Clear screen ghosting"),
    ("Back", "Return to modes"),
)
SCREEN_MENU_ITEMS = (("Rotation", "Press to turn 90°"), ("Back", "Return to preferences"))
ROTATIONS = (0, 90, 180, 270)
REFRESH_INTERVALS = (4, 8, 12, 16)
MENU_TOP, MENU_PITCH, MENU_HEIGHT, MENU_VISIBLE = 51, 44, 40, 3

# The Sounds page: mute everything, or set each sound's level (0 off .. 4), a press stepping it up
# and round; the firmware's SoundKind order. The levels scale each sound's own volume.
SOUND_NAMES = ("Clicks", "Made", "Missed", "Undo", "Error")
SOUND_DETAILS = ("Timing and buttons", "A rock made", "A rock missed", "Taking a time back", "Too soon, can't do")
SOUND_LEVELS = 4
MUTE_DETAILS = ("Press to mute", "Muted")


def menu_heading(text):
    """A menu page's heading, as wide as the screen: Tutorials, Sounds."""
    from logo import NUNITO

    face = ImageFont.truetype(str(NUNITO), 30)
    face.set_variation_by_name("ExtraBold")
    image = Image.new("1", (W, 39), 1)
    draw = ImageDraw.Draw(image)
    draw.fontmode = "1"
    text_in_box(draw, text, face, 0, W, 0, 39, align="center", fill=0)
    return image


def sound_switch(on):
    """The mute row's switch: on, a black pill with the knob cut out on the right; off (muted), an
    outlined pill with the knob filled on the left. Ink is black (0)."""
    img = Image.new("1", (28, 16), 1)
    d = ImageDraw.Draw(img)
    if on:
        d.rounded_rectangle((0, 0, 27, 15), radius=8, fill=0)
        d.ellipse((15, 3, 24, 12), fill=1)
    else:
        d.rounded_rectangle((0, 0, 27, 15), radius=8, fill=1, outline=0, width=2)
        d.ellipse((4, 4, 11, 11), fill=0)
    return img


def sound_meter(d, top, level, ink):
    """Four bars rising left to right, the first `level` filled, the rest outlined."""
    for i in range(SOUND_LEVELS):
        x0, h = 147 + 7 * i, 5 + 4 * i
        y1 = top + 28
        y0 = y1 - h + 1
        if i < level:
            d.rectangle((x0, y0, x0 + 4, y1), fill=ink)
        else:
            d.rectangle((x0, y0, x0 + 4, y1), outline=ink)


def menu_list(img, items, selected, first_visible=0, extra=None):
    """The cards below a heading, three at a time, the window following the selected row. extra(d,
    index, top, on) draws a row's right-hand side; without it the selected row has a chevron."""
    f = fonts()
    d = ImageDraw.Draw(img)
    d.fontmode = "1"

    def card(left, top, right, bottom, fill):
        for row, inset in enumerate((3, 2, 1)):
            d.line((left + inset, top + row, right - inset, top + row), fill=fill)
            d.line((left + inset, bottom - row, right - inset, bottom - row), fill=fill)
        d.rectangle((left, top + 3, right, bottom - 3), fill=fill)

    count = len(items)
    first_visible = max(0, selected - MENU_VISIBLE + 1, min(first_visible, selected, count - MENU_VISIBLE))
    for row, (title, description) in enumerate(items[first_visible:first_visible + MENU_VISIBLE]):
        index = row + first_visible
        top = MENU_TOP + row * MENU_PITCH
        bottom = top + MENU_HEIGHT - 1
        on = index == selected
        card(10, top, 184, bottom, 0)
        if not on:
            card(11, top + 1, 183, bottom - 1, 1)
        glyphs(d, title, f["menu_title"], 20, top + 3, int(on))
        glyphs(d, description, f["menu_detail"], 20, top + 22, int(on))
        if extra and extra(d, index, top, on):
            continue
        if on:
            for offset in (0, 1):
                d.line((170 + offset, top + 15, 175 + offset, top + 20, 170 + offset, top + 25), fill=1)

    if count > MENU_VISIBLE:
        top = MENU_TOP + 2
        height = (MENU_VISIBLE - 1) * MENU_PITCH + MENU_HEIGHT - 4
        thumb = max(12, height * MENU_VISIBLE // count)
        offset = first_visible * (height - thumb) // (count - MENU_VISIBLE)
        d.line((192, top, 192, top + height - 1), fill=0)
        d.rectangle((190, top + offset, 194, top + offset + thumb - 1), fill=0)
    return img


def mode_menu(selected, first_visible=0, tutorials=False):
    """The startup list below the fixed wordmark (or the Tutorials heading)."""
    from logo import NATIVE_LOGO

    img = Image.new("1", (W, H), 1)
    if tutorials:
        img.paste(menu_heading("Tutorials"), (0, 4))
    else:
        with Image.open(NATIVE_LOGO) as logo:
            img.paste(logo, ((W - logo.width) // 2, 4))
    return menu_list(img, TUTORIAL_MENU_ITEMS if tutorials else MENU_ITEMS, selected, first_visible)


def preferences_menu(selected, first_visible=0):
    img = Image.new("1", (W, H), 1)
    img.paste(menu_heading("Preferences"), (0, 4))
    return menu_list(img, PREFERENCES_MENU_ITEMS, selected, first_visible)


def screen_menu(rotation, selected=0):
    img = Image.new("1", (W, H), 1)
    img.paste(menu_heading("Screen"), (0, 4))

    def extra(d, index, top, on):
        if index != 0:
            return False
        glyphs(d, f"{rotation}°", fonts()["menu_title"], 140, top + 3, fill=int(on))
        return True

    return menu_list(img, SCREEN_MENU_ITEMS, selected, extra=extra)


def refresh_menu(interval, selected=0):
    img = Image.new("1", (W, H), 1)
    img.paste(menu_heading("Refreshes"), (0, 4))
    items = ((f"Every {interval} rocks", "Press to change cadence"), ("Back", "Return to preferences"))
    return menu_list(img, items, selected)


def sounds_menu(selected, levels=(3,) * 5, muted=False, first_visible=0):
    """The Sounds page: All sounds (the switch), a row a sound (its meter), Back."""
    img = Image.new("1", (W, H), 1)
    img.paste(menu_heading("Sounds"), (0, 4))
    items = [("All sounds", MUTE_DETAILS[muted])]
    items += [(name, "All muted" if muted else detail) for name, detail in zip(SOUND_NAMES, SOUND_DETAILS)]
    items.append(("Back", "Return to preferences"))

    def extra(d, index, top, on):
        ink = int(on)
        if index == 0:
            switch = sound_switch(not muted)
            img.paste(ink, (146, top + 12), ImageChops.invert(switch.convert("L")).convert("1"))
            return True
        if index <= len(SOUND_NAMES):
            sound_meter(d, top, levels[index - 1], ink)
            return True
        return False

    return menu_list(img, items, selected, first_visible, extra)


def rotate_point(point, rotation):
    """Map a point in native CoreInk display coordinates to a readable page's axes."""
    x, y = point
    return {0: (x, y), 90: (y, W - 1 - x),
            180: (W - 1 - x, H - 1 - y), 270: (H - 1 - y, x)}[rotation]


def arrow_geometry(start, control1, control2, tip, head):
    """A cubic shaft and a head aligned to the curve's exact terminal tangent."""
    from math import hypot

    dx, dy = tip[0] - control2[0], tip[1] - control2[1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    base_x, base_y = tip[0] - head * ux, tip[1] - head * uy
    half = head * .56
    points = []
    for i in range(97):
        t = i / 96
        u = 1 - t
        x, y = (u**3 * a + 3 * u*u*t * b + 3 * u*t*t * c + t**3 * d
                for a, b, c, d in zip(start, control1, control2, tip))
        if (x - tip[0]) * ux + (y - tip[1]) * uy < -head * .70:
            points.append((x, y))
    triangle = (tip, (base_x + half * uy, base_y - half * ux),
                (base_x - half * uy, base_y + half * ux))
    return points or [start], triangle


def guide_arrow(img, start, bend, tip, target, width=5, head=16):
    from math import hypot

    dx, dy = target[0] - tip[0], target[1] - tip[1]
    length = hypot(dx, dy)
    lead = max(head * 1.7, hypot(tip[0] - start[0], tip[1] - start[1]) * .44)
    control2 = (tip[0] - dx * lead / length, tip[1] - dy * lead / length)
    points, triangle = arrow_geometry(start, bend, control2, tip, head)

    zoom = 4
    layer = Image.new("L", (img.width * zoom, img.height * zoom), 0)
    d = ImageDraw.Draw(layer)
    scale = lambda pts: [(round(x * zoom), round(y * zoom)) for x, y in pts]
    if len(points) > 1:
        d.line(scale(points), fill=255, width=width * zoom, joint="curve")
    x, y = scale([start])[0]
    r = width * zoom / 2
    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    d.polygon(scale(triangle), fill=255)
    mask = layer.resize(img.size, Image.Resampling.LANCZOS).point(lambda v: 255 if v >= 128 else 0)
    img.paste(0, (0, 0, img.width, img.height), mask)


def basic_intro(rotation=0):
    """The Basic tutorial, with arrows aimed at the physical timing buttons."""
    import json
    from logo import NUNITO

    dimensions = json.loads((ROOT / "hardware" / "coreink" / "coreink.json").read_text())
    cx, cy = dimensions["front"]["screen_window_centre"]
    visible_mm = 27.6
    scale = W / visible_mm
    left, top = cx - visible_mm / 2, cy + visible_mm / 2
    top_x = round((dimensions["top"]["button"]["centre"][0] - left) * scale)
    side_x = (dimensions["body"]["width"] - left) * scale
    side_y = (top - dimensions["right"]["power_button"]["centre"][0]) * scale

    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)

    starts = {
        0: (((109, 60), (137, 44)), ((96, 139), (124, 164))),
        90: (((61, 105), (57, 75)), ((137, 105), (143, 56))),
        180: (((68, 137), (53, 159)), ((62, 65), (49, 29))),
        270: (((143, 96), (148, 132)), ((63, 96), (58, 151))),
    }
    targets = (((top_x, 5), (top_x, 0)), ((195, 195), (side_x, side_y)))
    for (start, bend), (tip, target) in zip(starts[rotation], targets):
        guide_arrow(img, start, bend, rotate_point(tip, rotation), rotate_point(target, rotation))
    top = {0: 60, 90: 99, 180: 60, 270: 20}[rotation]
    box = (16, top, 183, top + 79)
    copy = (("Press either button", 17, top + 23), ("to start timing!", 21, top + 52))
    d.rounded_rectangle(box, radius=15, fill=1, outline=0, width=2)
    d.fontmode = "1"
    for label, size, y in copy:
        font = ImageFont.truetype(str(NUNITO), size)
        font.set_variation_by_name("ExtraBold")
        text_in_box(d, label, font, 0, W, y, y, align="center")
    return img


def off_page(battery=-1, games_left=-1, rotation=0):
    from logo import NATIVE_LOGO, NUNITO

    if rotation == 0:
        with Image.open(OFF_PAGE_PATH) as image:
            img = image.copy()
        # Preserve the approved wordmark and type. The original arrow starts below this row.
        ImageDraw.Draw(img).rectangle((0, 146, W - 1, H - 1), fill=1)
        guide_arrow(img, (51, 157), (105, 146), (195, 195), (219, 218), width=8, head=23)
    else:
        img = Image.new("1", (W, H), 1)
        d = ImageDraw.Draw(img)
        d.fontmode = "1"
        with Image.open(NATIVE_LOGO) as logo:
            img.paste(logo, ((W - logo.width) // 2, 51 if rotation in (90, 180) else 4))
        start, bend = {90: ((123, 38), (158, 44)),
                       180: ((76, 38), (41, 44)),
                       270: ((95, 145), (38, 150))}[rotation]
        guide_arrow(img, start, bend, rotate_point((195, 195), rotation),
                    rotate_point((213, 213), rotation), width=7, head=20)
        font = ImageFont.truetype(str(NUNITO), 30)
        font.set_variation_by_name("ExtraBold")
        first_y = 101 if rotation in (90, 180) else 68
        for row, label in enumerate(("Hold here", "to wake", "me up!")):
            y = first_y + row * 29
            text_in_box(d, label, font, 0, W, y, y, align="center")
    if battery < 0:
        return img
    battery = min(battery, 100)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    x = 67 if rotation == 270 else 12
    d.rectangle((x, 182, x + 15, 191), outline=0)
    d.rectangle((x + 16, 185, x + 17, 188), fill=0)
    fill = (battery * 12 + 50) // 100
    if fill:
        d.rectangle((x + 2, 184, x + 1 + fill, 189), fill=0)
    if games_left < 0:
        label = f"{battery}% charged"
    elif games_left == 0:
        label = "Charge soon"
    elif games_left == 1:
        label = "~1 game left"
    else:
        label = f"~{games_left} games left"
    glyphs(d, label, fonts()["menu_detail"], x + 24, 179)
    return img


# --------------------------------------------------------------------------- start-up modes
COACH_SLOTS = 64             # 8 ends x 4 positions x 2 rocks
POSITIONS = ("Lead", "2nd", "3rd", "Skip")
POSITION_SHORT = ("L", "2", "3", "S")
WIDE_MID = 100               # times split in competition and coach page 1
COACH_GX = [12 + k * 47 for k in range(5)]  # coach position columns


# Competition and league history: four columns, your three teammates in throwing order (you can't
# time your own rocks, so a lead sees 2nd, 3rd and Skip) and the other team, THEM. Each lists its
# stones newest first, a time a line; the newest stone overall is also shown large at the top. The
# cursor, the highlighted header, is on whoever throws next; it follows the throw order by itself,
# and the rocker moves it.
# H2H times are a digit wider than B2H, so the H2H half of the large row is wider: split at x 92.
# No labels: B2H is black on white, H2H white on black, as in the columns.
COMP_MID = 92
TIMES_Y1 = 44                # the newest stone large in y 0-44 (2 px line under it)
GRID_LABEL_Y = 46
POSITION_NAMES = ("Lead", "2nd", "3rd", "Skip")


def teammates(me):
    """The three positions timed by a player at position me (0 lead .. 3 skip), in throwing order."""
    return [p for p in range(4) if p != me]


def stopwatch(d, cx, cy, r, fill=0):
    """A stopwatch: a 2 px ring of radius r, the crown on top, one hand at about 1 o'clock."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=2)
    d.rectangle([cx - 1, cy - r - 2, cx + 1, cy - r - 1], fill=fill)   # stem
    d.rectangle([cx - 3, cy - r - 4, cx + 3, cy - r - 3], fill=fill)   # button
    d.line([(cx, cy), (cx + r // 2, cy - r // 2 - 1)], fill=fill, width=2)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=fill)           # centre


STOPWATCH_BIG, STOPWATCH_SMALL = 10, 6  # ring radius: in the large row, and coach page 2's


def newest_row(d, f, stones, waiting, mid, fonts_, y0, y1, r, cy):
    """The current stone across both halves, centred: B2H black on white, H2H white on its black
    half (filled by the caller). fonts_: (font, font for an H2H of 20.00s, too wide for the first).
    waiting: "b2h", "h2h" or "h2h-only" while it's being timed (a stopwatch where that time will
    appear; for "b2h" and "h2h-only", a stone whose first click was 7s ago with no second, so it
    can only be an H2H, the row is still empty)."""
    cur = None if waiting in ("b2h", "h2h-only") or not stones else stones[0]
    for k, (x0, x1) in enumerate(((0, mid), (mid, W))):
        fill = 1 if k else 0
        if cur is not None and cur[k] is not None:
            font = fonts_[1] if cur[k] >= 20 else fonts_[0]
            dseg_number(d, cur[k], font, x0, x1, y0, y1, margin=0, align="center", fill=fill)
        elif waiting == ("b2h", "h2h")[k] or (k == 1 and waiting == "h2h-only"):
            stopwatch(d, (x0 + x1) // 2, cy, r, fill)


# The position card is shown in Competition and League. The hold hints remain separate.
HINT_TOP = TIMES_Y1 + 2
UNDO_TIP = ("Keep holding", "to undo")
OFF_TIP = ("Keep holding", "to turn off")
MENU_TIP = ("Keep holding", "for the menu")  # the top button held, before it goes to the mode menu (2s)
HOLD_TIPS = {"undo": UNDO_TIP, "off": OFF_TIP, "menu": MENU_TIP}
PAGE_TIP = ("Double click", "to change page")
MOVE_HINT = ("Moving time",)
POSITION_TITLES = ("Lead", "Second", "Third", "Skip")
POSITION_TITLE_ORIGIN = (8, 28)


def position_card(rotation=0):
    if rotation:
        import json
        dimensions = json.loads((ROOT / "hardware" / "coreink" / "coreink.json").read_text())
        top = dimensions["front"]["screen_window_centre"][1] + 27.6 / 2
        rocker_y = round((top - dimensions["right"]["dial_window"]["centre_y"]) * H / 27.6)
        img = Image.new("1", (W, H), 1)
        d = ImageDraw.Draw(img)
        start, bend = {90: ((90, 62), (63, 44)),
                       180: ((52, 100), (33, 99)),
                       270: ((111, 145), (136, 160))}[rotation]
        guide_arrow(img, start, bend, rotate_point((195, rocker_y), rotation),
                    rotate_point((220, rocker_y), rotation), width=4, head=14)
        x = 40 if rotation == 180 else 24
        d.rounded_rectangle((x, 53, x + 151, 147), radius=14, fill=1, outline=0, width=2)
        d.fontmode = "1"
        detail = fonts()["menu_detail"]
        for label, y in (("You're playing", 67), ("Double-click the rocker", 121), ("to change position", 134)):
            text_in_box(d, label, detail, x, x + 152, y, y, align="center", loosen=LOOSE_PAIRS)
        return img
    img = Image.new("1", (W, 105), 1)
    d = ImageDraw.Draw(img)
    guide_arrow(img, (161, 39), (182, 38), (197, 16), (221, 16), width=4, head=13)
    d.rounded_rectangle((8, 7, 168, 97), radius=14, fill=1, outline=0, width=2)
    d.fontmode = "1"
    detail = fonts()["menu_detail"]
    for label, y in (("You're playing", 19), ("Double-click the rocker", 70), ("to change position", 85)):
        text_in_box(d, label, detail, 8, 169, y, y, align="center", loosen=LOOSE_PAIRS)
    return img


def position_title(me):
    from logo import NUNITO

    img = Image.new("1", (161, 33), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    face = ImageFont.truetype(str(NUNITO), 28)
    face.set_variation_by_name("ExtraBold")
    text_in_box(d, POSITION_TITLES[me], face, 0, img.width, 16, 16, align="center")
    return img


def position_tip(img, me, rotation=0):
    card = position_card(rotation)
    title = position_title(me)
    title_position = ((35 if rotation == 180 else 19), 78) if rotation else POSITION_TITLE_ORIGIN
    card.paste(title, title_position, ImageChops.invert(title.convert("L")).convert("1"))
    img.paste(card, (0, 0 if rotation else HINT_TOP))


def tooltip(d, f, lines, top, bottom):
    """A bordered box (2 px) centred in top..bottom, its lines centred, bold (drawn twice, a pixel
    apart) in Spleen 12x24."""
    cw, lh = 12, 24
    w = min(cw * max(len(t) for t in lines) + 1 + 16, W - 12)
    h = lh * len(lines) + 10
    x0, y0 = (W - w) // 2, top + (bottom - top - h) // 2
    y1 = y0 + h - 1
    d.rectangle([x0, y0, x0 + w - 1, y1], fill=1, outline=0, width=2)
    y = y0 + 5
    for t in lines:
        x = (W - (cw * len(t) + 1)) // 2
        for dx in (0, 1):
            d.text((x + dx, y), t, font=f["hint"], fill=0)
        y += lh


def badge_strip(img, d, f, name, low_battery, note=None):
    """The bottom TIP_H px, white on black, for an umpire: the logo on the left, the mode's name and
    "STOPWATCH ONLY" (or "Battery low", or a note) right-aligned."""
    strip = H - TIP_H
    d.rectangle([0, strip, W - 1, H - 1], fill=0)
    from logo import strip_logo  # here, not at the top: logo.py is a sibling module
    lg = strip_logo()
    img.paste(1, (2, strip + (TIP_H - lg.height) // 2), ImageChops.invert(lg.convert("L")).convert("1"))
    sub = note or ("Battery low" if low_battery else "STOPWATCH ONLY")
    for t, y in ((name, strip + 1), (sub, strip + 13)):
        d.text((W - 2 - 6 * len(t), y), t, font=f["label"], fill=1)


# Basic: competition's times with no players, as big as they go: a row a stone, newest first, 4 rows,
# B2H black on white left of COMP_MID, H2H white on black right of it, the badge strip below. The
# rocker scrolls (down: older, up: newer), a row a press; scrolled, the badge says which stones show.
BASIC_ROW_H = (H - TIP_H) // 4  # 43
BASIC_ROWS = 4


def basic_rows(stones, waiting):
    """The rows to scroll through, newest first: (b2h, h2h, stopwatch in the B2H cell, in the H2H cell,
    stone number counting from the newest, 1; None for a stone being timed with no time yet)."""
    rows = []
    if waiting in ("b2h", "h2h-only"):  # a stone under way, no time yet: a row of its own
        rows.append((None, None, waiting == "b2h", waiting == "h2h-only", None))
    for i, st in enumerate(stones):
        rows.append((st[0], st[1], False, i == 0 and waiting == "h2h", i + 1))
    return rows


def basic_screen(stones, low_battery=False, tip=False, waiting=None, scroll=0):
    """stones: (b2h, h2h, ...) newest first; scroll: rows scrolled down (to older stones). The top row
    unscrolled is the stone being timed, as the newest row of the other modes."""
    f = fonts()
    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    strip = H - TIP_H
    d.rectangle([COMP_MID, 0, W - 1, strip - 1], fill=0)
    rows = basic_rows(stones, waiting)
    scroll = max(0, min(scroll, len(rows) - BASIC_ROWS))
    shown = rows[scroll:scroll + BASIC_ROWS]
    for i, (bh, hh, watch_bh, watch_hh, _) in enumerate(shown):
        y0 = i * BASIC_ROW_H
        if i:
            d.line([(0, y0), (COMP_MID - 1, y0)], fill=0)  # between rows: black on white, white on black
            d.line([(COMP_MID, y0), (W - 1, y0)], fill=1)
        for k, (x0, x1) in enumerate(((0, COMP_MID), (COMP_MID, W))):
            v, watch = (bh, watch_bh) if k == 0 else (hh, watch_hh)
            if v is not None:
                font = f["big_long"] if v >= 20 else f["big"]
                dseg_number(d, v, font, x0, x1, y0, y0 + BASIC_ROW_H, margin=0, align="center", fill=k)
            elif watch:
                stopwatch(d, (x0 + x1) // 2, y0 + BASIC_ROW_H // 2, STOPWATCH_BIG, k)
    note = None
    if scroll > 0:  # which stones show, counting from the newest
        nums = [n for *_, n in shown if n is not None]
        note = f"{nums[0]}-{nums[-1]} of {len(stones)}"
    badge_strip(img, d, f, "BASIC", low_battery, note)
    if tip in HOLD_TIPS:
        tooltip(d, f, HOLD_TIPS[tip], HINT_TOP, strip)
    return img


# Basic XL: Basic for reading from further away. A stone a screen: its B2H across the full width,
# black on white, above its H2H, white on black; the badge strip below. Each time has the whole width
# (Basic's half), so the digits can be about twice Basic's. The rocker scrolls a stone a press.
# Basic XL: extra large, for those who need large digits to see. The two newest times, whichever kind,
# each across the full width: a B2H black on white, an H2H white on black, newest on top. No empty boxes:
# a time not taken takes no row. On a stone's first click the stopwatch (ring radius STOPWATCH_XL) takes
# the top row; once its B2H is in, its H2H's stopwatch takes the bottom row until the H2H comes or the
# 20s run out. The rocker scrolls a row a press.
BASIC_XL_ROW_H = (H - TIP_H) // 2  # 87
BASIC_XL_ROWS = 2  # times on the screen
STOPWATCH_XL = 20  # ring radius: a stone started, no time yet


def basic_xl_rows(stones, waiting=None):
    """The rows to scroll through, newest first: (time, is H2H, stone number counting from the newest,
    1). A stone's H2H comes after its B2H, so it is the newer of the two. A stopwatch is a row whose time
    is None: a stone started with no time yet comes first (on white, on black once it can only be an
    H2H); a stone whose B2H is in and whose H2H may still come has its H2H's stopwatch under its B2H."""
    rows = []
    if waiting in ("b2h", "h2h-only"):
        rows.append((None, waiting == "h2h-only", None))
    for i, st in enumerate(stones):
        for hh in (True, False):
            v = st[1] if hh else st[0]
            if v is not None:
                rows.append((v, hh, i + 1))
    if waiting == "h2h" and rows:
        rows.insert(1, (None, True, None))
    return rows


def basic_xl_screen(stones, low_battery=False, tip=False, waiting=None, scroll=0):
    """stones: (b2h, h2h, ...) newest first; scroll: rows scrolled down (to older ones). On a stone's
    first click the stopwatch takes the top row and the newest time moves down; once its B2H is in, the
    B2H is on top and, while its H2H may still come (20s), the H2H's stopwatch is under it."""
    f = fonts()
    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    strip = H - TIP_H
    rows = basic_xl_rows(stones, waiting)
    scroll = max(0, min(scroll, len(rows) - BASIC_XL_ROWS))
    shown = rows[scroll:scroll + BASIC_XL_ROWS]
    for k, (v, hh, _) in enumerate(shown):
        y0 = k * BASIC_XL_ROW_H
        y1 = y0 + BASIC_XL_ROW_H - (2 if hh else 0)
        if hh:  # white on black, a 2 px white line below: off the next row's black and the strip's
            d.rectangle([0, y0, W - 1, y1 - 1], fill=0)
        elif k and not shown[0][1]:  # two rows on white: a line between them, as in Basic
            d.line([(0, y0), (W - 1, y0)], fill=0)
        if v is None:
            stopwatch(d, W // 2, y0 + (y1 - y0) // 2, STOPWATCH_XL, 1 if hh else 0)
        else:
            font = f["xl_long"] if v >= 20 else f["xl"]
            dseg_number(d, v, font, 0, W, y0, y1, margin=0, align="center", fill=1 if hh else 0)
    note = None
    nums = [n for *_, n in shown if n is not None]
    if scroll > 0 and nums:  # which stones show, counting from the newest
        a, b = nums[0], nums[-1]
        note = f"{a}-{b} of {len(stones)}" if b != a else f"{a} of {len(stones)}"
    badge_strip(img, d, f, "BASIC XL", low_battery, note)
    if tip in HOLD_TIPS:
        tooltip(d, f, HOLD_TIPS[tip], HINT_TOP, strip)
    return img


def times_top(d, f, stones, waiting, mid, y0=0):
    """The top of the times, every mode: the newest stone large, B2H on white left of mid, H2H on
    black right of it (no labels: as in the columns), a stopwatch where an awaited time will appear.
    y0: the digits' box starts lower (coach: under the page marks)."""
    d.rectangle([mid, 0, W - 1, TIMES_Y1 - 1], fill=0)
    newest_row(d, f, stones, waiting, mid, (f["big"], f["big_long"]), y0, TIMES_Y1, STOPWATCH_BIG,
               (y0 + TIMES_Y1) // 2)
    d.line([(0, TIMES_Y1), (W - 1, TIMES_Y1)], fill=0, width=2)



def timeline_cycle(n, right):
    """The timeline's cycle for n columns (a player 4, a coach 5): [the teammate before right, THEM,
    right, the teammates after right...]: the order the rocker steps round."""
    mates = n - 1
    return [(right + mates - 1) % mates, mates] + [(right + j) % mates for j in range(mates - 1)]


def timeline_columns(n, right, active, side=0):
    """The three columns shown, and for four columns the side the one not shown is on (-1 left,
    1 right; 0 for five). [before, THEM, right] while the cursor (active) is on one of them; on
    another the window slides to it: side > 0 (you went down) ends at it, side < 0 starts at it,
    side 0 (the clock put it there) the nearer way."""
    cycle = timeline_cycle(n, right)
    k = cycle.index(active)
    forward = side > 0 if side else (k - 2 < n - k or (k - 2 == n - k and cycle[k] > right))
    start = 0 if k <= 2 else (k - 2 if forward else k)
    shown = [cycle[(start + i) % n] for i in range(3)]
    if n != 4:
        hidden = 0
    elif start == 0:
        hidden = 1 if cycle[3] > right else -1
    else:
        hidden = -1 if start == 1 else 1
    return shown, hidden


def timing_history(d, f, stones, players, active, end, scroll=0, scrolling=False, framed=False,
                   visible=None, hidden_side=1):
    """Draw the three columns in throw order, deriving the window if none was supplied."""
    total = len(players)
    if visible is None:  # every mode: the timeline; with none given, the cursor's teammate on the right
        right = 1 if active == total - 1 else active
        visible, hidden_side = timeline_columns(total, right, active)
    players = [players[c] for c in visible]
    margin, column_width = 4, 64
    bar_top = end - 3
    columns = [[(value, half) for bh, hh, owner in stones if owner == player
                for half, value in enumerate((bh, hh)) if value is not None] for player in players]
    limit = max(0, max(map(len, columns)) - 4)
    scroll = min(scroll, limit) if scrolling else 0
    if scrolling:
        top, bottom, thumb_height = 61, bar_top - 4, 10
        track = 3 if framed else W - 2
        if limit > 0:
            thumb = top + scroll * (bottom - top + 1 - thumb_height) // limit
            d.line((track, top, track, bottom), fill=0)
            d.rectangle((track - 1, thumb, track if framed else track + 1, thumb + thumb_height - 1), fill=0)
        elif framed:
            d.rectangle((track - 1, top, track, bottom), fill=0)
    lines_top = 67
    pitch = (bar_top - lines_top) // 4
    height = min(pitch - 3, 23)
    digits = SegFont(h=height, w=14, t=3, gap=2, dot=3, prop=True, solid_one=True)
    long_digits = SegFont(h=height, w=11, t=3, gap=2, dot=3, prop=True, solid_one=True)
    for slot, (player, splits) in enumerate(zip(players, columns)):
        left = margin + slot * column_width
        right = left + column_width
        focused = visible[slot] == active
        name = "THEM" if player == THEM else POSITION_NAMES[player]
        if focused:
            d.rectangle((left + bool(slot), GRID_LABEL_Y, right - 1, lines_top - 1), fill=0)
        x = (left + right - (12 * len(name) + 1)) // 2
        for dx in (0, 1):
            d.text((x + dx, GRID_LABEL_Y - 2), name, font=f["hint"], fill=int(focused))
        if slot:
            d.line((left, GRID_LABEL_Y, left, bar_top - 1), fill=0)
        skip = scroll  # every column the same distance back; one with fewer splits runs out (blank rows)
        for row, (value, half) in enumerate(splits[skip:skip + 4]):
            y = lines_top + row * pitch
            if half:
                d.rectangle((left + 2, y, right - 2, y + pitch - 2), fill=0)
            label = f"{value:.2f}"
            font = digits if digits.width(label) <= column_width - 6 else long_digits
            font.draw_in_box(d, label, left + 1, right - 1, y, y + pitch - 1, align="center", fill=half)
    # The thin segment is on the hidden side (five columns: one hidden each side).
    first = 0 if total == 4 and hidden_side > 0 else 1
    width = W - 2 * margin
    for column in range(total):
        left = margin + column * width // total
        right = margin + (column + 1) * width // total - 3
        if first <= column < first + 3:
            d.rectangle((left, bar_top, right, end - 1), fill=0)
        else:
            d.line((left, bar_top + 1, right, bar_top + 1), fill=0)


def competition_screen(stones, me=0, active=0, low_battery=False, tip=False, waiting=None,
                       scroll=0, scrolling=False, visible=None):
    """visible: the timeline's columns (timeline_columns()); none given: the cursor's teammate, THEM,
    the next teammate (the cursor on THEM: the first two teammates)."""
    f = fonts()
    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    strip = H - TIP_H
    times_top(d, f, stones, waiting, COMP_MID)
    timing_history(d, f, stones, league_columns(me), active, strip, scroll, scrolling, visible=visible)
    badge_strip(img, d, f, "COMPETITION", low_battery, "SCROLL MODE" if scrolling else None)
    d.line((0, strip, W - 1, strip), fill=1)
    if tip in HOLD_TIPS:
        tooltip(d, f, HOLD_TIPS[tip], HINT_TOP, strip)
    elif tip == "move":  # over the badge strip, clear of the columns
        tooltip(d, f, MOVE_HINT, strip, H)
    elif tip:
        position_tip(img, me)
    return img


# League: four columns of times, your three teammates in throwing order and the other team
# (THEM), each listing its stones newest first, a time a line: Back2Hog black on white, Hog2Hog
# white on black. The newest stone is also shown large at the top. Below, your own rocks like a
# scoreboard (ends across, rock 1 over rock 2) with your percentage large on the right.
# The rocker works on one half at a time, the focus, shown by a bold border: the columns (up =
# left, down = right: the cursor, the highlighted header, goes on whoever is about to
# throw; it also moves there by itself) or your rocks (up/down = made/missed). Hold down to log your
# rocks from history; logging one goes back to the columns. Hold up on the columns to move the
# newest time one column left every 0.7s, in the same direction as a rocker-up tap.
LEAGUE_ROWS_BOTTOM = 159     # 2 px line under the times
LEAGUE_PCT_X = 149           # 2 px divider left of the percentage: in line with the THEM column's
LEAGUE_SLOTS = 16
THEM = 4                     # a stone's player: the other team


def league_columns(me):
    """The players in the four columns for you at position me: your teammates, then THEM."""
    return teammates(me) + [THEM]


def league_screen(stones, shots, me=0, active=0, low_battery=False, tip=False, waiting=None, focus="players",
                  scroll=0, scrolling=False):
    """stones: (b2h, h2h, player 0-3 or THEM) newest first; shots: True made / False missed, in
    order; me: your position; active: the column (0-3) with the cursor."""
    f = fonts()
    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    top = LEAGUE_ROWS_BOTTOM
    times_top(d, f, stones, waiting, COMP_MID)
    timing_history(d, f, stones, league_columns(me), active, top - 1, scroll, scrolling, framed=True)
    d.line([(0, top), (W - 1, top)], fill=0)  # 1 px like the columns: only the focus border is bold
    split = LEAGUE_PCT_X
    d.line([(split, top), (split, H - 1)], fill=0)
    cursor = len(shots) if len(shots) < LEAGUE_SLOTS else -1
    for end in range(8):
        cx = 12 + end * 18  # spread across the box
        f["tiny"].draw(d, str(end + 1), cx - 2, top + 3)
        for r in range(2):
            i = end * 2 + r
            small_rock(d, cx, top + 19 + r * 13, shots[i] if i < len(shots) else None, i == cursor)
    # the focus: a bold border around the half the rocker works on
    if focus == "players":
        d.rectangle([0, TIMES_Y1, W - 1, top + 1], outline=0, width=2)
    else:
        d.rectangle([0, top, W - 1, H - 1], outline=0, width=2)  # the whole bottom: your rocks and your %
    x0, y0 = split + 2, top + 2
    if low_battery:  # a black bar over the percentage
        d.rectangle([x0, y0, W - 3, y0 + 12], fill=0)  # inside the focus border (x 198-199), focused or not
        text_in_box(d, "Low bat", f["label"], x0, W - 2, y0, y0 + 12, align="center", fill=1)
        y0 += 13
    if shots:
        big_percent(d, f["pct"], percent_of(sum(shots), len(shots)), x0, W - 2, y0, H)
    if tip in HOLD_TIPS:
        tooltip(d, f, HOLD_TIPS[tip], HINT_TOP, top)
    elif tip == "move":  # over your rocks, clear of the columns
        tooltip(d, f, MOVE_HINT, top, H)
    elif tip:  # below the headers, over the rocks too: it doesn't fit above them
        position_tip(img, me)
    return img


def missed_x(d, cx, cy):
    """A missed rock's mark: an X of 2 px strokes, to the edge of the ring (clipped to its inside)."""
    x = Image.new("1", (15, 15), 1)
    xd = ImageDraw.Draw(x)
    xd.line([(2, 2), (12, 12)], fill=0, width=2)
    xd.line([(2, 12), (12, 2)], fill=0, width=2)
    for py in range(15):
        for px in range(15):
            if x.getpixel((px, py)) == 0 and (px - 7) ** 2 + (py - 7) ** 2 <= 20.25:
                d.point((cx - 7 + px, cy - 7 + py), fill=0)


def small_rock(d, cx, cy, state, cursor):
    """A rock (radius 5): an empty ring not yet thrown, filled made, an X in the ring missed; bold
    ring = cursor."""
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=0, width=1, fill=0 if state is True else None)
    if state is False:
        missed_x(d, cx, cy)
    if cursor:
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=0, width=3)


def page_marks(d, page):
    """Two small squares at the top right, white on the H2H half's black: filled = the page showing."""
    for k in range(2):
        x = W - 12 + k * 6
        if k == page:
            d.rectangle([x, 1, x + 3, 4], fill=1)
        else:
            d.rectangle([x, 1, x + 3, 4], outline=1)


def position_percent(shots, p):
    """Rounded % made for position p (0 lead .. 3 skip), or None before its first rock."""
    xs = [m for i, m in enumerate(shots) if (i % 8) // 2 == p]
    return percent_of(sum(xs), len(xs)) if xs else None


def coach_rock(d, i, shots, cx, cy):
    state = shots[i] if i < len(shots) else None
    small_rock(d, cx, cy, state, i == len(shots))


COACH_TIMES_Y0 = 4  # coach: the newest stone's digits start under the page marks (y 1-4)


def coach_timer_screen(stones, shots, waiting=None, active=0, tip=False, focus="players",
                       scroll=0, scrolling=False):
    """Coach page 1, timer priority: the newest stone large, then a column per position and THEM
    (active: the column, 0-4, with the cursor), the previous and current end below.
    stones: (b2h, h2h, player 0-3 or THEM) newest first."""
    f = fonts()
    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    bottom = 150
    times_top(d, f, stones, waiting, WIDE_MID, COACH_TIMES_Y0)  # the digits under the page marks
    page_marks(d, 0)
    timing_history(d, f, stones, [0, 1, 2, 3, THEM], active, bottom - 1, scroll, scrolling, framed=True)
    d.line([(0, bottom), (W - 1, bottom)], fill=0, width=2)
    gx = COACH_GX
    for p in range(4):
        if p:
            d.line([(gx[p], bottom), (gx[p], H - 1)], fill=0)
        v = position_percent(shots, p)
        label = f"{POSITION_SHORT[p]} {v}%" if v is not None else POSITION_SHORT[p]
        text_in_box(d, label, f["label"], gx[p], gx[p + 1], bottom + 2, bottom + 14, align="center")
    current = min(len(shots), COACH_SLOTS - 1) // 8
    first = max(0, min(current - 1, 6))
    for row, end in enumerate((first, first + 1)):
        cy = bottom + 24 + row * 15
        f["tiny"].draw(d, str(end + 1), 3, cy - 4)
        for p in range(4):
            for r in range(2):
                coach_rock(d, end * 8 + p * 2 + r, shots, gx[p] + 15 + r * 17, cy)
    # the focus, as in league: a bold border round the times or the rocks
    if focus == "players":
        d.rectangle([0, TIMES_Y1, W - 1, bottom + 1], outline=0, width=2)
    else:
        d.rectangle([0, bottom, W - 1, H - 1], outline=0, width=2)
    if tip in HOLD_TIPS:
        tooltip(d, f, HOLD_TIPS[tip], HINT_TOP, bottom)
    elif tip == "page":
        tooltip(d, f, PAGE_TIP, HINT_TOP, bottom)
    elif tip == "move":  # over the rocks, clear of the columns
        tooltip(d, f, MOVE_HINT, bottom, H)
    return img


def coach_rocks_screen(stones, shots, waiting=None, tip=False, focus="players"):
    """Coach page 2, rock priority: newest times only, all 64 rocks, % per position."""
    f = fonts()
    img = Image.new("1", (W, H), 1)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    mid = WIDE_MID
    d.rectangle([mid, 0, W - 1, 32], fill=0)  # H2H white on black, as on page 1
    newest_row(d, f, stones, waiting, mid, (f["top_small"], f["top_small"]), COACH_TIMES_Y0, 33,
               STOPWATCH_SMALL, (COACH_TIMES_Y0 + 33) // 2)
    page_marks(d, 1)
    d.line([(0, 33), (W - 1, 33)], fill=0, width=2)
    gx = COACH_GX
    rocks_bottom = 175  # last row's rocks end at y = 172
    for p in range(4):
        text_in_box(d, POSITIONS[p], f["label"], gx[p], gx[p + 1], 35, 47, align="center")
        if p:
            d.line([(gx[p], 35), (gx[p], H - 1)], fill=0)
    d.line([(0, 47), (W - 1, 47)], fill=0)
    for end in range(8):
        cy = 55 + end * 16
        f["tiny"].draw(d, str(end + 1), 3, cy - 4)
        for p in range(4):
            for r in range(2):
                coach_rock(d, end * 8 + p * 2 + r, shots, gx[p] + 15 + r * 17, cy)
    d.line([(0, rocks_bottom), (W - 1, rocks_bottom)], fill=0, width=2)
    for p in range(4):
        v = position_percent(shots, p)
        if v is not None:
            big_percent(d, f["coach_pct"], v, gx[p], gx[p + 1], rocks_bottom + 2, H)
    if focus == "players":
        d.rectangle([0, 0, W - 1, 34], outline=0, width=2)
    else:
        d.rectangle([0, 33, W - 1, rocks_bottom + 1], outline=0, width=2)
    if tip in HOLD_TIPS:
        tooltip(d, f, HOLD_TIPS[tip], 47, rocks_bottom)
    elif tip == "page":
        tooltip(d, f, PAGE_TIP, 47, rocks_bottom)
    elif tip == "move":
        tooltip(d, f, MOVE_HINT, rocks_bottom - 40, rocks_bottom)
    return img


def to_rgb(img, z):
    """Enlarge a 1-bit screen and tint it like e-ink."""
    big = img.resize((img.width * z, img.height * z), Image.NEAREST)
    out = Image.new("RGB", big.size, (222, 222, 214))
    out.paste(Image.new("RGB", big.size, (25, 25, 25)), (0, 0),
              big.convert("L").point(lambda v: 255 if v < 128 else 0))
    return out
