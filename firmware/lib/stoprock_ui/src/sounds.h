// The sound settings (the Sounds page in the mode menu): everything muted, or a level for each kind of
// sound, 0 (off) to 4. Each level scales the note's original drive.
#pragma once
#include <stdint.h>

namespace stoprock {

enum class SoundKind : uint8_t { Click, Made, Missed, Undo, Error };
constexpr int kSoundKinds = 5;
constexpr uint8_t kSoundLevels = 4;        // the meter's bars; 0 is off
constexpr uint8_t kDefaultSoundLevel = 3;

struct SoundSettings {
    bool muted = false;
    uint8_t level[kSoundKinds] = {kDefaultSoundLevel, kDefaultSoundLevel, kDefaultSoundLevel,
                                  kDefaultSoundLevel, kDefaultSoundLevel};

    uint8_t of(SoundKind k) const { return level[static_cast<uint8_t>(k)]; }
    // The next level, a press on its row: up a bar, and from the top round to off.
    void step(SoundKind k) {
        uint8_t& l = level[static_cast<uint8_t>(k)];
        l = l >= kSoundLevels ? 0 : l + 1;
    }
    // Settings read back from storage: anything out of range goes back to the default.
    void sanitize() {
        muted = muted != 0;
        for (uint8_t& l : level)
            if (l > kSoundLevels) l = kDefaultSoundLevel;
    }
};

// Buzzer drive in thousandths of the original drive. Off and mute give zero, with mute bypassed
// during a preview. The finer units let quiet notes use less than 1% of the original drive.
inline uint16_t soundVolume(const SoundSettings& s, SoundKind k, uint8_t notePercent, bool preview = false) {
    static constexpr uint8_t kScale[kSoundLevels + 1] = {0, 1, 5, 20, 50};  // percent of the note's drive
    const uint8_t level = s.of(k);
    if ((s.muted && !preview) || level == 0 || level > kSoundLevels || notePercent == 0) return 0;
    const uint16_t drive = (notePercent * kScale[level] + 5) / 10;
    return drive == 0 ? 1 : drive;
}

}  // namespace stoprock
