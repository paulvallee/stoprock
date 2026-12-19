"""Regenerate the mockups in docs/mockups and the logo files in assets/logo.

    python tools/mockups/render.py
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import logo  # noqa: E402
import screen  # noqa: E402

ROOT = screen.ROOT
DOCS = ROOT / "docs" / "mockups"
LOGO = ROOT / "assets" / "logo"

BASE = [True, True, False, True, True, True]  # your rocks, ends 1-3 (league)
# coach mode sample: end 5 under way (lead's two rocks and second's first logged)
COACH_SHOTS = [i % 5 != 3 and i % 7 != 5 for i in range(35)]
COACH_STONES = [(3.47, 13.92, 4), (3.29, None, 1), (3.51, 13.66, 4), (None, 14.02, 1), (3.38, None, 4),
                (3.42, 13.81, 0), (3.61, 14.20, 4), (3.33, 13.75, 0), (None, 13.88, 4), (3.40, 14.05, 3),
                (3.55, None, 4), (3.36, 13.97, 3)]  # newest first; player 4 = THEM
COACH_ACTIVE = 1  # the 2nd's second rock is next

# competition and league sample: you're 2nd; your teammates' and the other team's (player 4) stones
# newest first, and the 3rd up next
LEAGUE_ME = 1
LEAGUE_STONES = [(3.41, 13.86, 4), (3.47, 13.92, 2), (3.29, None, 4), (3.51, 13.66, 2), (None, 14.02, 4),
                 (3.38, 13.71, 4), (3.42, 13.81, 0), (3.61, 14.20, 4), (3.33, 13.75, 0), (3.40, 14.05, 4),
                 (3.55, None, 3), (3.36, 13.97, 4), (3.44, 13.62, 3), (3.58, 14.11, 4)]
LEAGUE_ACTIVE = 1


def caption_font(size, bold=False):
    font = ImageFont.truetype(str(logo.NUNITO), size)
    font.set_variation_by_name("ExtraBold" if bold else "Regular")
    return font


def sheet(title, panels, out, cols=3, z=2, header=None):
    """panels: (caption, note, 1-bit screen). Laid out in a grid with device bezels."""
    pad, gap, bezel = 36, 36, 14
    cell = 200 * z + 2 * bezel
    rows = (len(panels) + cols - 1) // cols
    head_h = header.height + 30 if header else 0
    cw = pad * 2 + cols * cell + (cols - 1) * gap
    ch = pad + 44 + head_h + rows * (60 + cell) + (rows - 1) * gap + pad
    canvas = Image.new("RGB", (cw, ch), (246, 246, 244))
    d = ImageDraw.Draw(canvas)
    d.text((pad, pad - 8), title, font=caption_font(22, True), fill=(30, 30, 30))
    y0 = pad + 44
    if header:
        canvas.paste(header, ((cw - header.width) // 2, y0))
        y0 += head_h
    for i, (cap, note, img) in enumerate(panels):
        x = pad + (i % cols) * (cell + gap)
        y = y0 + (i // cols) * (60 + cell + gap)
        d.text((x, y), cap, font=caption_font(17, True), fill=(30, 30, 30))
        d.text((x, y + 24), note, font=caption_font(13), fill=(100, 100, 100))
        by = y + 56
        d.rounded_rectangle([x, by, x + cell, by + cell], radius=14, fill=(205, 207, 210), outline=(150, 150, 150), width=2)
        canvas.paste(screen.to_rgb(img, z), (x + bezel, by + bezel))
    canvas.save(out)
    print("wrote", out.relative_to(ROOT))


def render_sheets(wm):
    DOCS.mkdir(parents=True, exist_ok=True)
    header = wm.resize((620, round(wm.height * 620 / wm.width)), Image.LANCZOS).convert("RGB")
    sheet("stoprock screens", [
        ("Switched off", "Shown after power-off; e-ink keeps it with no power",
         screen.off_page(84, 11)),
        ("League", "Teammates' and THEM's times; your rocks and % below",
         screen.league_screen(LEAGUE_STONES, BASE + [False], LEAGUE_ME, LEAGUE_ACTIVE)),
        ("Low battery", "A bar over the percentage until charged",
         screen.league_screen(LEAGUE_STONES, BASE + [False], LEAGUE_ME, LEAGUE_ACTIVE, low_battery=True)),
    ], DOCS / "screens.png", header=header)

    sheet("The modes and their startup shortcuts", [
        ("Basic XL (from the menu)", "The two newest B2H times, extra large",
         screen.basic_xl_screen(LEAGUE_STONES)),
        ("Competition (+ rocker middle)", "Times only, by player and THEM; badge for umpires",
         screen.competition_screen(LEAGUE_STONES, LEAGUE_ME, LEAGUE_ACTIVE)),
        ("League (+ rocker down)", "Teammates' and THEM's times; your own 16 rocks",
         screen.league_screen(LEAGUE_STONES, BASE + [False], LEAGUE_ME, LEAGUE_ACTIVE)),
        ("Coach, page 1 (+ rocker up)", "Timer priority: times by position and THEM",
         screen.coach_timer_screen(COACH_STONES, COACH_SHOTS, active=COACH_ACTIVE)),
        ("Coach, page 2", "Rock priority: all 64 rocks, % per position",
         screen.coach_rocks_screen(COACH_STONES, COACH_SHOTS)),
        ("Basic (from the menu)", "Times only, as big as they go: 4 stones, no players",
         screen.basic_screen(LEAGUE_STONES)),
    ], DOCS / "modes.png")

    half = [(LEAGUE_STONES[0][0], None, LEAGUE_STONES[0][2])] + LEAGUE_STONES[1:]
    sheet("Basic XL: the two newest B2H times, each across the full width", [
        ("Basic, for comparison", "4 stones, 37 px digits: each time has half the width",
         screen.basic_screen(LEAGUE_STONES)),
        ("Basic XL", "72 px digits; the newest stone's H2H small between",
         screen.basic_xl_screen(LEAGUE_STONES)),
        ("Timing a B2H", "The stopwatch is where it will appear; the last one moves down",
         screen.basic_xl_screen(LEAGUE_STONES, waiting="b2h")),
        ("B2H logged, H2H on the way", "A small stopwatch in the band while the H2H is timed",
         screen.basic_xl_screen(half, waiting="h2h")),
        ("Scrolled back 3", "Rocker down: a B2H a press; stone 5 has none, so it's skipped",
         screen.basic_xl_screen(LEAGUE_STONES, scroll=3)),
        ("The newest stone: an H2H only", "No B2H, so the B2H times stay; its H2H shows in the band",
         screen.basic_xl_screen([(None, 13.95, 2)] + LEAGUE_STONES)),
    ], DOCS / "basic-xl.png", cols=2)

    def league(shots, focus="players", active=3, scrolling=False):
        return screen.league_screen(LEAGUE_STONES, shots, LEAGUE_ME, active, focus=focus, scrolling=scrolling)

    sheet("Logging a shot in League", [
        ("1. Hold down for 0.7s", "Enter time history", league(BASE, active=1, scrolling=True)),
        ("2. Release and hold down again", "Focus moves to your rocks", league(BASE, "rocks", 1)),
        ("3. Press up", "Log a made shot and return to the columns", league(BASE + [True])),
        ("4. Hold the middle for 1s", "Undo the shot and move the cursor back", league(BASE)),
    ], DOCS / "rocker-storyboard.png", cols=2)


def main():
    LOGO.mkdir(parents=True, exist_ok=True)
    wm = logo.wordmark()
    wm.save(LOGO / "stoprock-logo.png")
    logo.device_logo().save(LOGO / "stoprock-logo-176px-1bit.png")
    print("wrote", (LOGO / "stoprock-logo.png").relative_to(ROOT))
    render_sheets(wm)


if __name__ == "__main__":
    main()
