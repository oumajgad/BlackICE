"""The top bar's layout in the files both engines read (interface/topbar.gui, alerts.gui, menubar.gui), for make_hud_top.py,
which writes them and their pictures. OpenHOI3 lays its own bar out in interface/openhoi/ui/hud.ui.

It fits a screen 1280 wide (2026-12-21) - the original reads only the files, at every width, and at 1366 by 768 the one long
rail of 2026-12-17 ran under its own keys: the clock stands on the screens' plate under the rail, left of the tabs; the alerts
and the diplomatic offers have a row of their own under the plate, from its left; the keys stay at the rail's right end.

    rail (0 to 60)        nation 4-312 | stocks 328-1096 | ... | keys, the last 152
    plate (60 to 104)     clock 14-142 | six tabs 162-1194
    under it (108 on)     alerts from 16, 40 apart (eight to 336) | offers from 352
"""

TH = 60                                  # the rail's height

# -------------------------------------------------------------------------------------------------- the layout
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
# The keys at the rail's right end (UPPER_RIGHT): the original's three; OpenHOI3's Wiki key's place in interface/openhoi/topbar.gui.
KEY_X = {"topbar_menubutton": -50, "topbarbutton_statistics": -96, "swm_open": -142}
WIKI_X = -188
KEYS_WELL = (-152, 3, 148, 54)           # UPPER_RIGHT: x, y, width, height of the keys' well (the original's three)
ALERTS = (16, 108)                       # alerticon_startposition; alerticon_offset 40 apart
OFFERS = (352, 130)                      # diplomessageicon_start, past eight alerts (its button stands 21 higher)
