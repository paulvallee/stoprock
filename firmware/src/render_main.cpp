// Host tool: draws the firmware's screens to PBM files so they can be compared with
// the mockups (tools/compare_render.py). Built only in the `render` environment.
#include <stdio.h>
#include <stdlib.h>

#include <initializer_list>

#include "screens.h"
#include "refresh_schedule.h"
#include "startup_menu.h"

#include <utility>
#include "tutorials.h"

using namespace stoprock;

static void writePbm(const Canvas& c, const char* path) {
    FILE* f = fopen(path, "wb");
    if (!f) {
        perror(path);
        exit(EXIT_FAILURE);
    }
    const size_t size = Canvas::STRIDE * Canvas::H;
    const bool written = fprintf(f, "P4\n%d %d\n", Canvas::W, Canvas::H) > 0 &&
                         fwrite(c.data(), 1, size, f) == size;
    const bool closed = fclose(f) == 0;
    if (!written || !closed) {
        fprintf(stderr, "Could not finish writing %s\n", path);
        exit(EXIT_FAILURE);
    }
    printf("wrote %s\n", path);
}

int main(int argc, char** argv) {
    const char* dir = argc > 1 ? argv[1] : ".";
    char path[256];
    Canvas c;

    // start-up modes: the same samples as tools/mockups/render.py (COACH_STONES, COACH_SHOTS)
    const Stone many[] = {{347, 1392, 4}, {329, -1, 1},  {351, 1366, 4}, {-1, 1402, 1}, {338, -1, 4},
                          {342, 1381, 0}, {361, 1420, 4}, {333, 1375, 0}, {-1, 1388, 4},  {340, 1405, 3},
                          {355, -1, 4},  {336, 1397, 3}};
    // competition and league: you're 2nd, as tools/mockups/render.py LEAGUE_STONES; your rocks BASE + [False]
    const Stone league[] = {{341, 1386, 4}, {347, 1392, 2}, {329, -1, 4},  {351, 1366, 2}, {-1, 1402, 4},
                            {338, 1371, 4}, {342, 1381, 0}, {361, 1420, 4}, {333, 1375, 0}, {340, 1405, 4},
                            {355, -1, 3},  {336, 1397, 4}, {344, 1362, 3}, {358, 1411, 4}};
    const uint8_t nl = sizeof league / sizeof league[0];
    ShotLog shots;
    for (bool m : {true, true, false, true, true, true, false}) shots.add(m);
    drawLeague(c, league, nl, shots, 1, 1, false);
    snprintf(path, sizeof path, "%s/league.pbm", dir);
    writePbm(c, path);
    drawLeague(c, league, nl, shots, 1, 1, true);
    snprintf(path, sizeof path, "%s/league-battery.pbm", dir);
    writePbm(c, path);
    for (int n = 0; n <= 16; ++n) {  // the cursor at every position; each position as yours, each column active
        ShotLog s;
        for (int i = 0; i < n; ++i) s.add(i % 3 != 2);
        drawLeague(c, league, nl, s, n % 4, n % 4, false, Tip::None, Waiting::None, n % 2 ? Focus::Rocks : Focus::Players);
        snprintf(path, sizeof path, "%s/league%02d.pbm", dir, n);
        writePbm(c, path);
    }

    drawLeague(c, league, nl, shots, 1, 3, false, Tip::None, Waiting::None, Focus::Players, {2, true});
    snprintf(path, sizeof path, "%s/league-history.pbm", dir);
    writePbm(c, path);

    ShotLog coachShots(ShotLog::kCoachSlots);
    for (bool made : {true, false, true, true, false, true}) coachShots.add(made);
    drawCoachTimer(c, many, 12, coachShots, Waiting::None, 4, Tip::None, Focus::Players, {2, true});
    snprintf(path, sizeof path, "%s/coach1-history.pbm", dir);
    writePbm(c, path);

    drawCompetition(c, league, nl, 1, 1, false);
    snprintf(path, sizeof path, "%s/competition.pbm", dir);
    writePbm(c, path);
    drawCompetition(c, league, nl, 1, 1, true);
    snprintf(path, sizeof path, "%s/competition-battery.pbm", dir);
    writePbm(c, path);
    drawCompetition(c, league, nl, 1, 3, false);
    snprintf(path, sizeof path, "%s/competition-them-right.pbm", dir);
    writePbm(c, path);
    drawCompetition(c, league, nl, 1, 3, false, Tip::None, Waiting::None, {2, true});
    snprintf(path, sizeof path, "%s/competition-history.pbm", dir);
    writePbm(c, path);
    drawCompetition(c, league, nl, 1, 3, false, Tip::None, Waiting::None, {0, true});
    snprintf(path, sizeof path, "%s/competition-history-top.pbm", dir);
    writePbm(c, path);
    for (uint8_t me = 0; me < 4; ++me) {  // each position as yours, the cursor on each column
        drawCompetition(c, league, nl, me, (me + 1) % 4, false);
        snprintf(path, sizeof path, "%s/competition-me%d.pbm", dir, me);
        writePbm(c, path);
    }
    for (int n : {0, 8, 35, 63, 64}) {
        ShotLog s(ShotLog::kCoachSlots);
        for (int i = 0; i < n; ++i) s.add(i % 5 != 3 && i % 7 != 5);
        drawCoachTimer(c, many, n ? 12 : 0, s, Waiting::None, static_cast<uint8_t>(n % 5));
        snprintf(path, sizeof path, "%s/coach1-%02d.pbm", dir, n);
        writePbm(c, path);
        drawCoachRocks(c, many, n ? 12 : 0, s);
        snprintf(path, sizeof path, "%s/coach2-%02d.pbm", dir, n);
        writePbm(c, path);
    }

    // switch-on: the mode menu, each mode selected
    StartupMenuSelection menuSelection;
    for (int i = 0; i < kStartupMenuCount; ++i) {
        menuSelection.select(i, kStartupMenuCount);
        drawStartupMenu(c, kStartupMenuItems, kStartupMenuCount, menuSelection);
        snprintf(path, sizeof path, "%s/menu%d.pbm", dir, i);
        writePbm(c, path);
    }
    menuSelection = {};
    for (int i = 0; i < kTutorialMenuCount; ++i) {
        menuSelection.select(i, kTutorialMenuCount);
        drawStartupMenu(c, kTutorialMenuItems, kTutorialMenuCount, menuSelection, kTutorialsHeading);
        snprintf(path, sizeof path, "%s/tutorial-menu%d.pbm", dir, i);
        writePbm(c, path);
    }
    // the Sounds page: as it comes, each row selected; then some levels changed, and everything muted
    SoundSettings sounds;
    SoundSettings mixed;
    const uint8_t levels[kSoundKinds] = {3, 4, 2, 0, 1};
    for (int k = 0; k < kSoundKinds; ++k) mixed.level[k] = levels[k];
    SoundSettings muted = mixed;
    muted.muted = true;
    for (const auto& [name, settings] : {std::pair<const char*, const SoundSettings*>{"sounds", &sounds},
                                         {"sounds-mixed", &mixed}, {"sounds-muted", &muted}}) {
        menuSelection = {};
        for (int i = 0; i < kSoundMenuCount; ++i) {
            menuSelection.select(i, kSoundMenuCount);
            drawSoundsMenu(c, *settings, menuSelection);
            snprintf(path, sizeof path, "%s/%s%d.pbm", dir, name, i);
            writePbm(c, path);
        }
    }
    menuSelection = {};
    for (int i = 0; i < kPreferencesMenuCount; ++i) {
        menuSelection.select(i, kPreferencesMenuCount);
        drawStartupMenu(c, kPreferencesMenuItems, kPreferencesMenuCount, menuSelection, kPreferencesHeading);
        snprintf(path, sizeof path, "%s/preferences%d.pbm", dir, i);
        writePbm(c, path);
    }
    Canvas physical;
    for (uint8_t i = 0; i < kScreenRotationCount; ++i) {
        const auto rotation = static_cast<ScreenRotation>(i);
        const unsigned angle = i * 90u;
        auto writeRotated = [&](const char* name) {
            physical.rotateFrom(c, rotation);
            snprintf(path, sizeof path, "%s/%s-r%u.pbm", dir, name, angle);
            writePbm(physical, path);
        };
        drawScreenMenu(c, rotation, {});
        writeRotated("screen");
        drawScreenMenu(c, rotation, {1, 0});
        writeRotated("screen-back");
        for (uint8_t interval : kRefreshIntervals) {
            drawRefreshMenu(c, interval, {});
            char name[24];
            snprintf(name, sizeof name, "refresh-%u", static_cast<unsigned>(interval));
            writeRotated(name);
        }
        drawRefreshMenu(c, kDefaultRefreshInterval, {1, 0});
        writeRotated("refresh-back");
        drawOffPage(c, 84, 11, rotation);
        writeRotated("off-page");
        drawBasic(c, many, 0, false, Tip::BasicIntro, Waiting::None, 0, rotation);
        writeRotated("basic-intro");
        drawCompetition(c, league, 0, 1, 0, false, Tip::SwitchOn, Waiting::None, {}, rotation);
        writeRotated("position");
        for (const auto mode : {GameMode::Basic, GameMode::Competition, GameMode::League, GameMode::Coach}) {
            for (uint8_t page = 0; page < tutorialPageCount(mode); ++page) {
                drawTutorial(c, mode, page, rotation);
                char name[64];
                snprintf(name, sizeof name, "tutorial-%s-%02u", modeName(mode), page + 1u);
                writeRotated(name);
            }
        }
    }

    // switch-on: no stones yet, the position tip over the times
    drawCompetition(c, league, 0, 0, 0, false, Tip::SwitchOn);
    snprintf(path, sizeof path, "%s/competition-tip.pbm", dir);
    writePbm(c, path);
    drawLeague(c, league, 0, ShotLog(), 2, 0, false, Tip::SwitchOn);
    snprintf(path, sizeof path, "%s/league-tip.pbm", dir);
    writePbm(c, path);
    drawCoachTimer(c, many, 0, ShotLog(ShotLog::kCoachSlots), Waiting::None, 0, Tip::SwitchOn);
    snprintf(path, sizeof path, "%s/coach1-tip.pbm", dir);
    writePbm(c, path);
    // the rocker centre held: "Keep holding to undo"
    drawCompetition(c, league, nl, 1, 1, false, Tip::Undo);
    snprintf(path, sizeof path, "%s/competition-undo.pbm", dir);
    writePbm(c, path);
    drawLeague(c, league, nl, shots, 1, 1, false, Tip::Undo);
    snprintf(path, sizeof path, "%s/league-undo.pbm", dir);
    writePbm(c, path);
    // the side button held: "Keep holding to turn off"
    drawLeague(c, league, nl, shots, 1, 1, false, Tip::PowerOff);
    snprintf(path, sizeof path, "%s/league-off.pbm", dir);
    writePbm(c, path);
    // the top button held: "Keep holding for the menu", every mode
    drawLeague(c, league, nl, shots, 1, 1, false, Tip::Menu);
    snprintf(path, sizeof path, "%s/league-menu.pbm", dir);
    writePbm(c, path);
    drawCompetition(c, league, nl, 1, 1, false, Tip::Menu);
    snprintf(path, sizeof path, "%s/competition-menu.pbm", dir);
    writePbm(c, path);
    drawBasic(c, league, nl, false, Tip::Menu);
    snprintf(path, sizeof path, "%s/basic-menu.pbm", dir);
    writePbm(c, path);
    drawBasicXL(c, league, nl, false, Tip::Menu);
    snprintf(path, sizeof path, "%s/basic-xl-menu.pbm", dir);
    writePbm(c, path);
    // the rocker held to move the newest time: "Keep holding to move time" over the bottom
    drawCompetition(c, league, nl, 1, 1, false, Tip::Move);
    snprintf(path, sizeof path, "%s/competition-move.pbm", dir);
    writePbm(c, path);
    drawLeague(c, league, nl, shots, 1, 1, false, Tip::Move);
    snprintf(path, sizeof path, "%s/league-move.pbm", dir);
    writePbm(c, path);
    {
        ShotLog s35(ShotLog::kCoachSlots);
        for (int i = 0; i < 35; ++i) s35.add(i % 5 != 3 && i % 7 != 5);
        drawCoachTimer(c, many, 12, s35, Waiting::None, 0, Tip::Undo);
        snprintf(path, sizeof path, "%s/coach1-undo.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s35, Waiting::None, Tip::Undo);
        snprintf(path, sizeof path, "%s/coach2-undo.pbm", dir);
        writePbm(c, path);
        drawCoachTimer(c, many, 12, s35, Waiting::None, 0, Tip::Move);
        snprintf(path, sizeof path, "%s/coach1-move.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s35, Waiting::None, Tip::Move);
        snprintf(path, sizeof path, "%s/coach2-move.pbm", dir);
        writePbm(c, path);
        drawCoachTimer(c, many, 12, s35, Waiting::None, 0, Tip::Page);
        snprintf(path, sizeof path, "%s/coach1-page.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s35, Waiting::None, Tip::Page);
        snprintf(path, sizeof path, "%s/coach2-page.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s35, Waiting::None, Tip::PowerOff);
        snprintf(path, sizeof path, "%s/coach2-off.pbm", dir);
        writePbm(c, path);
        drawCoachTimer(c, many, 12, s35, Waiting::None, 0, Tip::Menu);
        snprintf(path, sizeof path, "%s/coach1-menu.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s35, Waiting::None, Tip::Menu);
        snprintf(path, sizeof path, "%s/coach2-menu.pbm", dir);
        writePbm(c, path);
        drawCoachTimer(c, many, 12, s35, Waiting::None, 0, Tip::None, Focus::Rocks);
        snprintf(path, sizeof path, "%s/coach1-rocks.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s35, Waiting::None, Tip::None, Focus::Rocks);
        snprintf(path, sizeof path, "%s/coach2-rocks.pbm", dir);
        writePbm(c, path);
    }

    // a stone being timed: the stopwatch where the awaited time will appear
    drawCompetition(c, league, nl, 1, 1, false, Tip::None, Waiting::BackToHog);
    snprintf(path, sizeof path, "%s/competition-wait-b2h.pbm", dir);
    writePbm(c, path);
    drawLeague(c, league, nl, shots, 1, 1, false, Tip::None, Waiting::BackToHog, Focus::Rocks);
    snprintf(path, sizeof path, "%s/league-rocks.pbm", dir);
    writePbm(c, path);
    // 7s with no second click: an H2H under way, the stopwatch in the H2H box
    drawLeague(c, league, nl, shots, 1, 3, false, Tip::None, Waiting::HogToHogOnly);
    snprintf(path, sizeof path, "%s/league-wait-h2h-only.pbm", dir);
    writePbm(c, path);
    drawCompetition(c, league, nl, 1, 3, false, Tip::None, Waiting::HogToHogOnly);
    snprintf(path, sizeof path, "%s/competition-wait-h2h-only.pbm", dir);
    writePbm(c, path);
    Stone lhalf[sizeof league / sizeof league[0]];
    for (int i = 0; i < nl; ++i) lhalf[i] = league[i];
    lhalf[0].hh = -1;
    drawLeague(c, lhalf, nl, shots, 1, 3, false, Tip::None, Waiting::HogToHog);
    snprintf(path, sizeof path, "%s/league-wait-h2h.pbm", dir);
    writePbm(c, path);
    {
        ShotLog s(ShotLog::kCoachSlots);
        for (int i = 0; i < 35; ++i) s.add(i % 5 != 3 && i % 7 != 5);
        Stone coach[12];
        for (int i = 0; i < 12; ++i) coach[i] = many[i];
        drawCoachTimer(c, coach, 12, s, Waiting::BackToHog);
        snprintf(path, sizeof path, "%s/coach1-wait-b2h.pbm", dir);
        writePbm(c, path);
        coach[0].hh = -1;
        drawCoachRocks(c, coach, 12, s, Waiting::HogToHog);
        snprintf(path, sizeof path, "%s/coach2-wait-h2h.pbm", dir);
        writePbm(c, path);
        drawCoachRocks(c, many, 12, s, Waiting::HogToHogOnly);
        snprintf(path, sizeof path, "%s/coach2-wait-h2h-only.pbm", dir);
        writePbm(c, path);
    }

    {  // an H2H of 20.00s: the narrower fonts, at the top and in the zoom (THEM's column, at the edge)
        Stone slow[sizeof league / sizeof league[0]];
        for (int i = 0; i < nl; ++i) slow[i] = league[i];
        slow[0] = Stone{352, 2000, 4};
        drawLeague(c, slow, nl, shots, 1, 3, false);
        snprintf(path, sizeof path, "%s/league-20.pbm", dir);
        writePbm(c, path);
        drawCompetition(c, slow, nl, 1, 3, false);
        snprintf(path, sizeof path, "%s/competition-20.pbm", dir);
        writePbm(c, path);
        Stone coach[12];
        for (int i = 0; i < 12; ++i) coach[i] = many[i];
        coach[0] = Stone{352, 2000, 4};
        ShotLog s(ShotLog::kCoachSlots);
        drawCoachTimer(c, coach, 12, s, Waiting::None, 4);
        snprintf(path, sizeof path, "%s/coach1-20.pbm", dir);
        writePbm(c, path);
    }

    drawBasic(c, nullptr, 0, false, Tip::BasicIntro);
    snprintf(path, sizeof path, "%s/basic-intro.pbm", dir);
    writePbm(c, path);
    drawBasic(c, nullptr, 0, false);
    snprintf(path, sizeof path, "%s/basic-empty.pbm", dir);
    writePbm(c, path);
    drawBasic(c, nullptr, 0, false, Tip::None, Waiting::BackToHog);
    snprintf(path, sizeof path, "%s/basic-started.pbm", dir);
    writePbm(c, path);

    {  // basic: a row a stone; timing; a 20.00 H2H with a low battery and the undo hint
        drawBasic(c, league, nl, false);
        snprintf(path, sizeof path, "%s/basic.pbm", dir);
        writePbm(c, path);
        drawBasic(c, league, nl, false, Tip::None, Waiting::BackToHog);
        snprintf(path, sizeof path, "%s/basic-wait-b2h.pbm", dir);
        writePbm(c, path);
        drawBasic(c, league, nl, false, Tip::None, Waiting::HogToHogOnly);
        snprintf(path, sizeof path, "%s/basic-wait-h2h-only.pbm", dir);
        writePbm(c, path);
        Stone half[sizeof league / sizeof league[0]];
        for (int i = 0; i < nl; ++i) half[i] = league[i];
        half[0].hh = -1;
        drawBasic(c, half, nl, false, Tip::None, Waiting::HogToHog);
        snprintf(path, sizeof path, "%s/basic-wait-h2h.pbm", dir);
        writePbm(c, path);
        half[0] = Stone{352, 2000, 4};
        drawBasic(c, half, nl, true, Tip::Undo);
        snprintf(path, sizeof path, "%s/basic-20.pbm", dir);
        writePbm(c, path);
        drawBasic(c, league, nl, false, Tip::None, Waiting::None, 4);
        snprintf(path, sizeof path, "%s/basic-scroll4.pbm", dir);
        writePbm(c, path);
        drawBasic(c, league, nl, true, Tip::None, Waiting::None, 99);  // past the end: the oldest four
        snprintf(path, sizeof path, "%s/basic-scroll-end.pbm", dir);
        writePbm(c, path);
        drawBasic(c, league, nl, false, Tip::None, Waiting::BackToHog, 2);
        snprintf(path, sizeof path, "%s/basic-scroll-timing.pbm", dir);
        writePbm(c, path);
        drawBasic(c, league, 2, false, Tip::PowerOff);
        snprintf(path, sizeof path, "%s/basic-few.pbm", dir);
        writePbm(c, path);
    }

    {  // basic XL: the same samples as basic, the two newest B2H times on the screen
        drawBasicXL(c, nullptr, 0, false, Tip::BasicIntro);
        snprintf(path, sizeof path, "%s/basic-xl-intro.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, nullptr, 0, false);
        snprintf(path, sizeof path, "%s/basic-xl-empty.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, nullptr, 0, false, Tip::None, Waiting::BackToHog);
        snprintf(path, sizeof path, "%s/basic-xl-started.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, false);
        snprintf(path, sizeof path, "%s/basic-xl.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, false, Tip::None, Waiting::BackToHog);
        snprintf(path, sizeof path, "%s/basic-xl-wait-b2h.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, false, Tip::None, Waiting::HogToHogOnly);
        snprintf(path, sizeof path, "%s/basic-xl-wait-h2h-only.pbm", dir);
        writePbm(c, path);
        Stone half[sizeof league / sizeof league[0]];
        for (int i = 0; i < nl; ++i) half[i] = league[i];
        half[0].hh = -1;
        drawBasicXL(c, half, nl, false, Tip::None, Waiting::HogToHog);
        snprintf(path, sizeof path, "%s/basic-xl-wait-h2h.pbm", dir);
        writePbm(c, path);
        half[0] = Stone{352, 2000, 4};
        drawBasicXL(c, half, nl, true, Tip::Undo);
        snprintf(path, sizeof path, "%s/basic-xl-20.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, 2, false, Tip::PowerOff);
        snprintf(path, sizeof path, "%s/basic-xl-few.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, false, Tip::None, Waiting::None, 2);
        snprintf(path, sizeof path, "%s/basic-xl-scroll2.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, true, Tip::None, Waiting::None, 99);  // past the end: the oldest stone
        snprintf(path, sizeof path, "%s/basic-xl-scroll-end.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, false, Tip::None, Waiting::BackToHog, 2);
        snprintf(path, sizeof path, "%s/basic-xl-scroll-timing.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, league, nl, false, Tip::None, Waiting::None, 3);  // a B2H and an H2H-only stone
        snprintf(path, sizeof path, "%s/basic-xl-scroll3.pbm", dir);
        writePbm(c, path);
        const Stone seq[] = {{347, -1, 0}, {352, 1391, 0}, {344, -1, 0}, {339, -1, 0}};  // B2H, B2H, B2H, H2H, B2H
        drawBasicXL(c, seq, 4, false);
        snprintf(path, sizeof path, "%s/basic-xl-seq.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, seq + 2, 2, false);  // B2H times only: no black box
        snprintf(path, sizeof path, "%s/basic-xl-b2h-only.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, seq, 4, false, Tip::None, Waiting::BackToHog);
        snprintf(path, sizeof path, "%s/basic-xl-seq-timing.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, seq, 4, false, Tip::None, Waiting::HogToHogOnly);  // the stopwatch on black
        snprintf(path, sizeof path, "%s/basic-xl-seq-h2h-only.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, seq, 4, false, Tip::None, Waiting::HogToHog);  // its B2H in: the H2H's stopwatch below it
        snprintf(path, sizeof path, "%s/basic-xl-seq-wait-h2h.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, seq, 4, false, Tip::None, Waiting::HogToHog, 1);  // scrolled onto the stopwatch
        snprintf(path, sizeof path, "%s/basic-xl-seq-wait-h2h-scroll1.pbm", dir);
        writePbm(c, path);
        const Stone twoHH[] = {{-1, 1402, 0}, {352, 1391, 0}};  // two H2H times together: a white line between
        drawBasicXL(c, twoHH, 2, false);
        snprintf(path, sizeof path, "%s/basic-xl-two-h2h.pbm", dir);
        writePbm(c, path);
        drawBasicXL(c, seq, 1, false);  // one time: the bottom row empty
        snprintf(path, sizeof path, "%s/basic-xl-one.pbm", dir);
        writePbm(c, path);
        const Stone slowB2H[] = {{2012, -1, 0}, {352, 1391, 0}};  // a B2H of 20.00s or more: the narrower font
        drawBasicXL(c, slowB2H, 2, false);
        snprintf(path, sizeof path, "%s/basic-xl-b2h-20.pbm", dir);
        writePbm(c, path);
    }

    drawOffPage(c);
    snprintf(path, sizeof path, "%s/off-page.pbm", dir);
    writePbm(c, path);
    drawOffPage(c, 84, 11);
    snprintf(path, sizeof path, "%s/off-page-games.pbm", dir);
    writePbm(c, path);
    drawOffPage(c, 16, 1);
    snprintf(path, sizeof path, "%s/off-page-one-game.pbm", dir);
    writePbm(c, path);
    drawOffPage(c, 8, 0);
    snprintf(path, sizeof path, "%s/off-page-charge-soon.pbm", dir);
    writePbm(c, path);
    drawOffPage(c, 84);
    snprintf(path, sizeof path, "%s/off-page-charge-percent.pbm", dir);
    writePbm(c, path);
    return 0;
}
