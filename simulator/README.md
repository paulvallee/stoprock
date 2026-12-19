# stoprock simulator

Runs the real stoprock firmware in Espressif's free, open-source
[esp-emulator](https://github.com/espressif/esp-emulator) (Apache 2.0) and shows the device in your browser:
the screen, the buttons, the green LED and the beeps.

esp-emulator doesn't emulate the original ESP32 in the CoreInk, so the simulator build targets an
**ESP32-S3**, which it does emulate. The application code is the same; only the board layer differs
([`firmware/src/board_emu.cpp`](../firmware/src/board_emu.cpp)). The emulated firmware sends its screen
updates, beeps and LED over the serial console, and `run.py` turns them into the web page. Screen updates take as
long as on the CoreInk's e-ink. A fast update takes about 0.26s, including whole-screen updates for the startup menu, mode entry and rotation changes. A full ghost-clearing refresh flashes for 2s.
The page shows the new image when the update finishes.
The delays run on the emulated chip's clock, so if the emulator runs
slower than real time on your computer, everything on the page slows down with it.

## Setup (macOS Apple Silicon or Linux, once)

1. Install esp-emulator (it goes to `~/.local/bin/esp-emu`):

   ```sh
   curl -fsSL https://raw.githubusercontent.com/espressif/esp-emulator/main/install.sh | sh
   ```

2. Install PlatformIO, to build the firmware. On a Mac with Homebrew:

   ```sh
   brew install platformio
   ```

   Elsewhere, `pipx install platformio` works. Plain `pip install` is refused by Homebrew's Python.

## Run

From the repository's top folder:

```sh
cd firmware
pio run -e emu
cd ..
python3 simulator/run.py
```

The first build downloads the ESP32 tools, which takes a few minutes. `run.py` then opens
<http://localhost:8200> in your browser (open it yourself if it doesn't appear). The
first run also downloads the push-button part (`pushbutton.wasm`) from the esp-emulator examples kit into
`simulator/parts/`.

## Controls

| Key | Mouse | Button |
|---|---|---|
| <kbd>Space</kbd> or <kbd>T</kbd> | **top** | Timing press. Hold 2s to go back to the mode menu (a new game). |
| <kbd>S</kbd> | **side / power** | Timing press. Hold 3s to switch off. Press again to wake to the mode menu. |
| <kbd>↑</kbd> / <kbd>↓</kbd> | rocker **▲** / **▼** | Physical rocker ends. At 0°, up is previous, left or newer. Down is next, right or older. |
| <kbd>Enter</kbd> | rocker **●** | Select in a menu. Hold 1s to undo while in a mode. Double-click to change position in League or Competition, or switch Coach pages. |

The simulator starts at the wake page. Press <kbd>S</kbd>, choose a mode, then press <kbd>Enter</kbd>. The **Restart in** buttons skip the menu and select Competition, League or Coach. The shortcut uses the saved screen rotation to choose the matching physical rocker end.

In **Preferences → Screen**, press <kbd>Enter</kbd> on **Rotation** to advance 90°. The preview shows the physical framebuffer. The keys still operate the same physical buttons. In landscape, the rocker end at the left of the upright view means previous and the right end means next. The rotation survives power cycles within a simulator session.

**Preferences → Refreshes** defaults to a full refresh every eight timed rocks. Press <kbd>Enter</kbd> on the value to choose 4, 8, 12 or 16. The simulator flashes when it receives a full refresh request, including the cleanup after the first timed rock.

For gestures and mode layouts, see the [device controls](../docs/SPEC.md#3-controls). At 0° in Competition, League or Coach, hold <kbd>↓</kbd> for 0.7s to browse time history. In League or Coach, hold it again to focus the rocks. Hold <kbd>↑</kbd> or press either timing button to return to the timing view.

**Export games** saves the device's records to `simulator/exports/games-<date>-<time>.txt`. Run `python3 tools/analyze_games.py simulator/exports/<file>` to analyse the export.

The **Battery** slider sets the battery level the firmware reads (`run.py` sends it to the emulated chip's
second serial port). Below 15% the screen shows the low-battery warning (league: a bar over your %; competition: the badge strip), within about 2s. Battery levels at the start and end of a game are recorded in the databank. To try the off-page estimate, start a game, log a shot or time, wait at least a minute, lower the battery slider, then switch off.

## What it doesn't show

- **Light sleep and wake-up.** esp-emulator doesn't model light sleep on the S3, so the simulator stays awake.
- **E-ink ghosting and the real panel's look.** The page draws clean pixels; a full refresh flashes black and
  white to show when one happens.
- **CoreInk specifics:** real pins, battery level, the clock chip and the power switch.

## Files

| File | What |
|---|---|
| `run.py` | Starts esp-emu with the board, serves the page, relays button presses over esp-emu's control channel and the battery slider over UART1 |
| `viewer.html` | The page: device, screen, keys, sound |
| `board.json` | esp-emulator board: five push-button parts on GPIO 4, 5, 6, 7 and 15 |
| `parts/` | Downloaded parts (not committed) |
