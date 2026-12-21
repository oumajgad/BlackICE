"""The top bar's two layouts, shared by make_hud_top.py (the files and pictures both engines read) and make_hud_scenes.py
(OpenHOI3's scene of it). No imports: the scene generator runs without Pillow.

The files' layout (2026-12-21) fits a screen 1280 wide - the original reads only the files, at every width, and at 1366
by 768 the bar of 2026-12-17 ran under its own keys. It is the wide bar stacked: the clock leaves the rail for the
screens' plate under it, left of the tabs; the tabs narrow from 196 to 172; the alerts and the diplomatic offers leave the
rail and the plate's side for a row of their own under the plate, from its left; the keys stay at the rail's right end.

    rail (0 to 60)        nation 4-312 | stocks 328-1096 | ... | keys, the last 152 (OpenHOI3's Wiki key 46 more)
    plate (60 to 104)     clock 14-142 | six tabs 162-1194 | (OpenHOI3: BlackICE's tab after them)
    under it (108 on)     alerts from 16, 40 apart (eight to 336) | offers from 352

OpenHOI3's scene keeps the bar of 2026-12-17 wherever the screen is 1920 wide or more in the interface's units - every
16:9 screen at the interface's own scale: it moves the elements the engine laid out by these files to WIDE's places.
"""

TH = 60                                  # the rail's height

# ----------------------------------------------------------------------------------------- the files' (compact) layout
FLAG = (10, 6, 0.75)                     # x, y, scale of the 93 x 64 shield
NAME = (94, 1)
DATE = (96, 40)
PAUSE = (18, 61)                         # the pause box, 120 x 40, on the plate's left
SPEED = (PAUSE[0] + 8, PAUSE[1] + 22)    # the pips over it
MINUS = (PAUSE[0] + 80, PAUSE[1] + 2)
PLUS = (PAUSE[0] + 100, PAUSE[1] + 2)
STOCK_X = 328
TAB_X, TAB_Y, TAB_W, TAB_H = 162, 63, 172, 34
PLATE_H = 44                             # the plate under the rail, tall enough for the clock
# The keys at the rail's right end (UPPER_RIGHT): the original's three, then OpenHOI3's Wiki key (interface/openhoi/).
KEY_X = {"topbar_menubutton": -50, "topbarbutton_statistics": -96, "swm_open": -142}
WIKI_X = -188
KEYS_WELL = (-152, 3, 148, 54)           # UPPER_RIGHT: x, y, width, height of the keys' well (the original's three)
ALERTS = (16, 108)                       # alerticon_startposition; alerticon_offset 40 apart
OFFERS = (352, 130)                      # diplomessageicon_start, past eight alerts (its button stands 21 higher)

# ----------------------------------------------------------------------------------------- the wide layout (OpenHOI3)
WIDE_MIN = 1920
WIDE_PAUSE = (322, 10)
WIDE_STOCK_X = 466
WIDE_TAB_X, WIDE_TAB_W = 22, 196
WIDE_KEY_X = {"swm_open": -188}
WIDE_WIKI_X = -142
WIDE_ALERTS = (1248, 8)
WIDE_OFFERS = (1362, 82)


def wide_shifts():
    """How far each element moves from the files' place to the wide one, but the tabs (moved and widened by the scene)."""
    clock = (WIDE_PAUSE[0] - PAUSE[0], WIDE_PAUSE[1] - PAUSE[1])
    out = {n: clock for n in ("pause_bg", "speed_indicator", "button_speeddown", "button_speedup")}
    out["swm_open"] = (WIDE_KEY_X["swm_open"] - KEY_X["swm_open"], 0)
    out["topbarbutton_openhoiwiki"] = (WIDE_WIKI_X - WIKI_X, 0)
    out["alerticon"] = (WIDE_ALERTS[0] - ALERTS[0], WIDE_ALERTS[1] - ALERTS[1])
    out["diplomessageicon_button"] = (WIDE_OFFERS[0] - OFFERS[0], WIDE_OFFERS[1] - OFFERS[1])
    return out, (WIDE_STOCK_X - STOCK_X, 0)
