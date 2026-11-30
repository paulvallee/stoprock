#pragma once

#include <stdint.h>

namespace stoprock {

inline constexpr uint8_t kRefreshIntervals[] = {4, 8, 12, 16};
inline constexpr uint8_t kDefaultRefreshInterval = 8;

constexpr uint8_t refreshIntervalOrDefault(uint8_t interval) {
    for (uint8_t option : kRefreshIntervals)
        if (option == interval) return interval;
    return kDefaultRefreshInterval;
}

constexpr uint8_t nextRefreshInterval(uint8_t interval) {
    for (uint8_t i = 0; i + 1 < sizeof kRefreshIntervals; ++i)
        if (kRefreshIntervals[i] == interval) return kRefreshIntervals[i + 1];
    return kRefreshIntervals[0];
}

class RefreshSchedule {
public:
    void reset(uint8_t interval) {
        interval_ = refreshIntervalOrDefault(interval);
        // Clean startup ghosting after the first timed rock.
        rocksSinceRefresh_ = interval_ - 1;
        deadline_ = -1;
    }

    void stoneFinished(int64_t now, int64_t delay) {
        if (rocksSinceRefresh_ < interval_) ++rocksSinceRefresh_;
        if (rocksSinceRefresh_ == interval_) deadline_ = now + delay;
    }

    bool poll(int64_t now, bool timingActive) {
        if (deadline_ < 0 || now < deadline_) return false;
        deadline_ = -1;
        // If a stone started before the refresh was due, schedule it again when the stone closes.
        if (timingActive) return false;
        rocksSinceRefresh_ = 0;
        return true;
    }

    int64_t deadline() const { return deadline_; }

private:
    uint8_t interval_ = kDefaultRefreshInterval;
    uint8_t rocksSinceRefresh_ = kDefaultRefreshInterval - 1;
    int64_t deadline_ = -1;
};

}  // namespace stoprock
