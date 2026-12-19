# stoprock firmware

Arduino on ESP32, built with [PlatformIO](https://platformio.org). Behaviour follows [`docs/SPEC.md`](../docs/SPEC.md).

```sh
pio run -e coreink -t upload   # build and flash the M5Stack CoreInk (USB-C)
pio device monitor             # serial console, 115200 baud
pio run -e emu                 # build the simulator image (see ../simulator)
pio test -e native             # logic tests on this computer
pio run -e render
mkdir -p /tmp/stoprock-render
.pio/build/render/program /tmp/stoprock-render
python3 ../tools/compare_render.py /tmp/stoprock-render
```

The render comparison requires Pillow. It covers the gameplay views, menus, and all tutorial decks and wake layouts at each rotation.

## Layout

| Path | What |
|---|---|
| `lib/stoprock_core/` | Timing engine (B2H / H2H state machine), shot log and game databank. Pure C++, no hardware; tested in `test/` |
| `lib/stoprock_ui/` | 1-bit framebuffer and the screens, ported from `tools/mockups/screen.py`. `tools/fontgen.py` generates the fonts and UI bitmaps. `tools/tutorials.py` generates the tutorial decks |
| `src/app.cpp` | The application: buttons, timing, shots, games, sounds, sleep, power and the display task |
| `src/board.h` | Hardware layer, implemented by `board_coreink.cpp` and `board_emu.cpp` (esp-emulator) |
| `src/render_main.cpp` | Host tool that draws the screens to PBM files |
| `partitions.csv` | Flash layout, including the `games` partition for the databank |
| `scripts/merge_bin.py` | Merges the simulator build into one flash image for esp-emulator |

## Serial commands

Type into the serial console:

| Command | Does |
|---|---|
| `t <unix seconds>` | Set the clock, e.g. `t 1795000000` (until the companion app does this) |
| `s` | Status |
| `bank`, `games`, `games new`, `game <id>`, `ack <id>`, `erase-all yes` | Game databank, see [`docs/DATABANK.md`](../docs/DATABANK.md) |
| `crash` / `crash clear` | Show crash and stack diagnostics or clear the saved crash report |
| `sounds` / `sounds mute` / `sounds on` | Print saved sound levels or toggle mute |
| `audit` | Clock audit: how accurate timing is while the chip sleeps between clicks (see below) |
| `sleeptiming on` / `off` | Sleep between the clicks of a stone (default on) |
| `serialwindow on` / `off` | Keep a 2s console window after rocker presses (default off) |
| `n` | Start a new game now (switching on also does) |
| `o` | Switch off (shows the wake screen) |
| `mode basic` / `mode basicxl` / `mode competition` / `mode league` / `mode coach` | Start a new game in that mode, as if switched on with the rocker (for testing) |
| `page` | Coach mode: switch page, as a double press of the rocker does |

## After a real game: the clock audit

While a stone is timed the chip sleeps between clicks, and time asleep is counted by a less precise backup
clock. The firmware measures that clock against the real-time clock's crystal throughout the game. After the
game, switch it off as usual (hold the side button 3s; that takes the audit's final sample). Then plug it into
your Mac, open the serial console (which switches it on, starting a new audit) and type `audit`:

```sh
pio device monitor -e coreink      # then type: audit
```

Each line is one switch-on, the current one first; your game is the line after it (`"current":false`):

```text
@AUDIT
{"current":true,"game":12,"sleep_while_timing":true,"samples":13,"span_s":7210,"slept_s":6980,
 "timer_minus_rtc_ms":-410.0,"sleep_clock_ppm":-59,"results":256,"results_asleep_pct":97.9,
 "est_error_ms_15s_h2h":-0.9}
@END
```

(The numbers above are made up, to show the format.) `est_error_ms_15s_h2h` is what matters: the typical error in
a 15s H2H caused by sleeping. Under about 3 ms is invisible in hundredths; past about 5 ms, turn sleeping
while timing off with `sleeptiming off`. Send me the output and I'll interpret it.

The current audit line also reports `sleep_rejects` for SDK-rejected attempts and `sleep_failures` for other sleep setup or entry errors. These counters cover the current power cycle.

## Checked on hardware, and not

Seen on a CoreInk on USB (November 2026): it stays on through light sleep, all buttons read up at start-up, and the top
button starts the stopwatch, logs B2H and H2H and wakes the chip from light sleep. The side button does the same; held
3s it switches off, and a press then restarts it. (Not with M5Unified's `powerOff()`, after which the side button did
nothing on USB: see `board_coreink.cpp`.)

Still to check on hardware: all four orientations, battery readings, LED polarity, and how clean the panel looks during wake and mode entry. The buzzer has been tested by ear. Also the
USB port dropping with the cable in: seen once, about 30s into idle with no `power: off` in the log. The board carried
on, and replugging brought the port back. Cause not known.

The serial console receives commands while the chip is awake. Enter a mode and send `serialwindow on`
within the first 2s to enable the saved diagnostics setting. With it enabled, press a rocker button and
send a command within 2s. Use `serialwindow off` to return to the normal 250ms minimum after rocker presses.

## CoreInk smoke test

1. Build and upload with `pio run -e coreink -t upload`. Use the normal upload target to preserve the games partition.
2. Open Competition and time one stone with presses about 3s and 6s apart. Send `games` from the serial console while the device is awake and verify the two recorded times.
3. From idle in Competition, hold the side button, press the top button within 0.5s, then release the side button after the shutdown hint appears. Press a timing button 1–7s after the top press. It should record B2H from the top press.
4. In **Preferences → Screen**, select 180°. Enter and leave a tutorial, then hold the side button to switch off. Check the wake page and power the device back on to verify the rotation persists. Repeat on battery to verify the power latch independently of USB.
5. In League, time a stone, then hold the top button. At 0.5s "Keep holding / for the menu" appears; let go and check nothing else changed. Hold it again for 2s: the mode menu opens on League. Send `games` and check the game was closed with its battery reading; choose Basic XL and check a new game starts. Repeat with the top button held from the first click of a stone: the stone must be cancelled.
6. Open **Preferences → Refreshes**. Check that a fresh installation shows **Every 8 rocks**. Change it, switch off and back on, and verify your choice was saved. To compare panel ghosting, test both 4 and 8 timed rocks per full refresh.
