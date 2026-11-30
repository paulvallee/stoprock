// Hardware layer. One implementation per target: board_coreink.cpp (M5Stack CoreInk)
// and board_emu.cpp (Espressif esp-emulator: ESP32-S3, screen and sounds sent to simulator/).
#pragma once
#include <stdint.h>

#include "canvas.h"

namespace board {

enum Button : uint8_t { kTop, kSide, kUp, kPress, kDown, kButtonCount };

void begin();

// True while the button is held (raw level, the app debounces).
bool held(Button b);
// Held when the firmware started: what picks the mode. On the CoreInk the same as held(); the
// simulator also accepts it from the viewer, as a restart there may not keep a button's state.
bool heldAtStart(Button b);
// GPIO number of a button, for interrupts and wake-up.
int pin(Button b);

// FastScreen transfers all pixels with the same fast waveform as Partial. Full clears ghosting.
enum class Refresh : uint8_t { Partial, FastScreen, Full };

// Push the region r of c to the screen and wait for its refresh to finish.
void show(const stoprock::Canvas& c, stoprock::Rect r, Refresh refresh);

void tone(uint16_t hz, uint16_t drive);  // thousandths of the original buzzer drive
void led(bool on);

// Battery charge 0-100, or -1 if unknown.
int batteryPercent();

// Real-time clock, seconds since 1970 (UTC). valid() is false until the clock has been set.
uint32_t clockNow();
bool clockValid();
void clockSet(uint32_t unixSeconds);

// The real-time clock's current second (one quick I2C read). False if this board has no
// real-time clock chip. The clock audit watches for it to tick over.
bool rtcSeconds(uint32_t* seconds);

enum class SleepContext : uint8_t { Menu, Game };
enum class SleepWake : uint8_t { Unsupported, Timer, Input, Rejected, Failed };
struct SleepResult {
    SleepWake wake = SleepWake::Unsupported;
    int64_t sleptUs = 0;  // elapsed around a successful sleep call
};

// Light sleep until an input for this context or the deadline (esp_timer time; -1 = none).
SleepResult lightSleep(int64_t wakeAtUs, SleepContext context);

// A console command from somewhere other than the USB serial port (the simulator's page sends them
// on its second port, e.g. "games" for its Export button). False if none is waiting.
bool command(char* out, size_t len);

// Switch off (the e-ink keeps the last image). Returns only where power-off is impossible
// (on USB power, or in the simulator), after the user presses the side button again.
void powerOff();
// True when this start should be "off": the simulator's first start, which shows the off page and
// waits for the side button as a device would. Never on the CoreInk (it only runs once switched on).
bool startsOff();

const char* name();

}  // namespace board
