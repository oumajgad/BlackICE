"""The signs of the in-game interface OpenHOI3's interface language draws (interface/openhoi/ui/hud.ui): masks, tinted by
their styles (OpenHOI3's docs/mechanics/uilanguage.md, section 8.5). The red channel is the sign, darker where it is cut
into; the green its badge, tinted by a second colour. Drawn by this script alone, solid, about 2 r across.

    gfx/openhoi/signs/hud/<name>.png     a key's, a map mode's, a tool's, a filter's and a switch's sign, each at its size
    gfx/openhoi/signs/hud/alerts.png     the sixteen alerts in a strip, a frame each, by the alert's number plus one

Usage: python make_hud_signs.py <BlackICE checkout>      (needs Pillow)
"""
import math
import os
import sys

from PIL import Image, ImageDraw

K = 8                                   # drawn this many times larger, then brought down
INK = 255                               # the sign
CUT = 12                                # where it is cut to the iron


class Pen:
    """Draws about a middle, in the sign's own units; a shade is how light of the sign's colour, nought to 255."""

    def __init__(self, size, c, r):
        self.size, self.c, self.r = size, c, r
        self.image = Image.new('RGBA', (size[0] * K, size[1] * K), (255, 0, 0, 0))
        self.d = ImageDraw.Draw(self.image)

    def at(self, x, y):
        return ((self.c[0] + x * self.r) * K, (self.c[1] + y * self.r) * K)

    @staticmethod
    def ink(shade, badge=False):
        return (0, shade, 0, 255) if badge else (shade, 0, 0, 255)

    def poly(self, points, shade=INK, badge=False):
        self.d.polygon([self.at(*p) for p in points], fill=self.ink(shade, badge))

    def rect(self, x, y, w, h, shade=INK):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], shade)

    def line(self, points, width, shade=INK, badge=False):
        pts = [self.at(*p) for p in points]
        w = width * K
        self.d.line(pts, fill=self.ink(shade, badge), width=max(1, int(round(w))), joint='curve')

    def disc(self, x, y, r, shade=INK, badge=False):
        cx, cy = self.at(x, y)
        q = r * self.r * K
        self.d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=self.ink(shade, badge))

    def arc(self, x, y, r, a0, a1, width, shade=INK):
        """A ring's part, its middle line at r: degrees, clockwise from three o'clock."""
        cx, cy = self.at(x, y)
        q = r * self.r * K + width * K / 2
        self.d.arc([cx - q, cy - q, cx + q, cy + q], a0, a1, fill=self.ink(shade), width=int(round(width * K)))

    def inner(self, x, y, scale):
        """A pen for a smaller sign inside this one."""
        pen = Pen.__new__(Pen)
        pen.size, pen.image, pen.d = self.size, self.image, self.d
        pen.c, pen.r = (self.c[0] + x * self.r, self.c[1] + y * self.r), self.r * scale
        return pen

    def done(self):
        # Brought down with its colour times its alpha, so that no edge takes the colour of what is clear.
        return self.image.convert('RGBa').resize(self.size, Image.LANCZOS).convert('RGBA')


def star(r, inner):
    return [((r if i % 2 == 0 else inner) * math.cos(-math.pi / 2 + i * math.pi / 5),
             (r if i % 2 == 0 else inner) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]


def counter(p):
    p.line([(-1, -0.68), (1, -0.68), (1, 0.68), (-1, 0.68), (-1, -0.68), (0, -0.68)], 2.0)
    p.line([(-1, -0.68), (1, 0.68)], 1.6)
    p.line([(-1, 0.68), (1, -0.68)], 1.6)


def badge(p, mark):
    """A small disc on the sign's upper right corner, clear of it, with its mark cut dark."""
    x, y, r = 0.75, -0.7, 0.48
    cx, cy = p.at(x, y)
    q = (r * p.r + 1.0) * K
    p.d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=(0, 0, 0, 0))
    p.disc(x, y, r, INK, badge=True)
    b = p.inner(x, y, r)
    w = 1.5
    if mark in '-+':
        b.line([(-0.55, 0), (0.55, 0)], w, CUT, True)
    if mark == '+':
        b.line([(0, -0.55), (0, 0.55)], w, CUT, True)
    if mark == '^':
        b.line([(-0.5, 0.25), (0, -0.4), (0.5, 0.25)], w, CUT, True)
    if mark == 'x':
        b.line([(-0.42, -0.42), (0.42, 0.42)], w, CUT, True)
        b.line([(0.42, -0.42), (-0.42, 0.42)], w, CUT, True)
    if mark == '!':
        b.line([(0, -0.6), (0, 0.15)], w, CUT, True)
        b.line([(0, 0.4), (0, 0.65)], w, CUT, True)


def oil(p):
    p.disc(0, 0.3, 0.62)
    p.poly([(0, -1), (0.6, 0.15), (-0.6, 0.15)])


def ic(p):
    p.poly([(-1, 0.85), (-1, -0.1), (-0.35, -0.55), (-0.35, -0.1), (0.25, -0.55), (0.25, -0.1), (0.55, -0.1), (0.55, -1),
            (0.9, -1), (0.9, 0.85)])


def supplies(p):
    p.rect(-0.85, -0.75, 1.7, 1.5)
    p.line([(-0.68, -0.58), (0.68, -0.58), (0.68, 0.58), (-0.68, 0.58), (-0.68, -0.58), (0, -0.58)], 1.2, 165)
    p.line([(-0.68, -0.58), (0.68, 0.58)], 1.4, 150)


def manpower(p):
    p.poly([(0.8 * math.cos(a), 0.25 + 0.8 * math.sin(a)) for a in [math.pi + math.pi * i / 16 for i in range(17)]])
    p.rect(-1, 0.2, 2, 0.28)
    p.rect(-0.3, 0.55, 0.6, 0.35, 204)


def letter(p):
    p.rect(-0.75, -0.9, 1.5, 1.6)
    p.line([(-0.45, -0.5), (0.45, -0.5)], 1.0, 165)
    p.line([(-0.45, -0.18), (0.25, -0.18)], 1.0, 165)
    p.disc(0.6, 0.55, 0.36, INK, badge=True)


def unity(p):
    p.poly([(-0.8, -0.85), (0.8, -0.85), (0.8, 0.1), (0, 1), (-0.8, 0.1)])
    p.line([(0, -0.6), (0, 0.65)], 1.4, 150)


def eye(p):
    p.poly([(-1, 0), (-0.5, -0.55), (0.5, -0.55), (1, 0), (0.5, 0.55), (-0.5, 0.55)])
    p.disc(0, 0, 0.38, CUT)
    p.disc(-0.1, -0.1, 0.1)


def flask(p):
    p.poly([(-0.22, -1), (0.22, -1), (0.22, -0.3), (0.85, 0.85), (-0.85, 0.85), (-0.22, -0.3)])
    p.poly([(-0.55, 0.3), (0.55, 0.3), (0.72, 0.72), (-0.72, 0.72)], 120)


def flame(p):
    p.poly([(0, -1), (0.55, -0.1), (0.62, 0.45), (0.3, 0.9), (-0.3, 0.9), (-0.62, 0.45), (-0.4, -0.2), (-0.1, 0.05)])
    p.poly([(0, 0.05), (0.28, 0.5), (0, 0.85), (-0.28, 0.5)], 80)


def swm(p):
    p.arc(0, 0, 0.85, 0, 360, 2)
    p.arc(0, 0, 0.38, 0, 360, 2)
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p.line([(x * 0.55, y * 0.55), (x * 1.2, y * 1.2)], 2)


def ledger(p):
    for i in range(3):
        h = 0.8 + 0.45 * i
        p.rect(-0.95 + i * 0.7, 1 - h, 0.5, h)
    p.line([(-1.1, 1.1), (1.1, 1.1)], 1.5)


def menu(p):
    for i in range(3):
        p.rect(-1, -0.75 + i * 0.65, 2, 0.32)


def wiki(p):
    p.poly([(-1.05, -0.65), (-0.1, -0.4), (-0.1, 0.85), (-1.05, 0.6)])
    p.poly([(1.05, -0.65), (0.1, -0.4), (0.1, 0.85), (1.05, 0.6)])


def hourglass(p):
    p.poly([(-0.7, -1), (0.7, -1), (0.08, 0), (0.7, 1), (-0.7, 1), (-0.08, 0)])
    p.poly([(-0.4, -0.72), (0.4, -0.72), (0, -0.2)], CUT)


def abroad(p):
    p.line([(-1, 0.85), (1, -0.15)], 2)
    counter(p.inner(-0.15, -0.1, 0.75))


def decision(p):
    p.arc(0, 0, 0.9, 0, 360, 2)
    p.line([(-0.45, 0.02), (-0.1, 0.4), (0.5, -0.38)], 2.4)


def victory(p):
    p.arc(0, 0, 0.92, 27, 153, 2)
    p.arc(0, 0, 0.92, 207, 333, 2)
    p.poly(star(0.62, 0.26))


def objective(p):
    p.line([(-0.55, -1), (-0.55, 1)], 2)
    p.poly([(-0.5, -1), (0.85, -0.62), (-0.5, -0.2)])


def marked(sign, mark, x=-0.12, y=0.08, scale=0.85):
    def draw(p):
        sign(p.inner(x, y, scale))
        badge(p, mark)
    return draw


# An alert's sign by its frame, the alert's number plus one (OpenHOI3's EAlert): a pact running out, units to deploy, troops
# abroad, a revolt, a faction to invite into, a stock running out, a law to pass, research to start, industry wasted,
# research far ahead of its year, too few troops, supply short, a decision to take, mobilised in peace, the victory
# conditions, the allies' objectives.
ALERTS = [hourglass, marked(counter, '^', -0.1, 0.1), abroad, flame, marked(unity, '+', y=0.05), marked(oil, '!'), letter, flask,
          marked(ic, 'x'), marked(flask, '!'), marked(manpower, '-', y=0.12), marked(supplies, 'x'), decision,
          marked(manpower, '^', y=0.12), victory, objective]


def terrain(p):
    p.poly([(-1, 0.8), (-0.3, -0.6), (0.05, 0.05), (0.4, -0.3), (1, 0.8)])


def terrain2(p):
    p.poly([(-1, 0.8), (-0.35, -0.5), (0.3, 0.8)])
    p.poly([(0.55, -0.9), (1, 0.5), (0.1, 0.5)])
    p.line([(0.55, 0.4), (0.55, 0.85)], 1.5)


def political(p):
    p.line([(-0.7, -1), (-0.7, 1)], 1.5)
    p.rect(-0.6, -1, 1.6, 1.1)


def weather(p):
    p.disc(-0.35, 0.15, 0.48)
    p.disc(0.2, -0.12, 0.6)
    p.rect(-0.8, 0.15, 1.6, 0.48)


def diplomatic(p):
    p.arc(-0.35, 0, 0.55, 0, 360, 1.6)
    p.arc(0.35, 0, 0.55, 0, 360, 1.6)


def region(p):
    for i in range(4):
        p.rect(-0.9 + (i % 2) * 0.95, -0.9 + (i // 2) * 0.95, 0.82, 0.82)


def infra(p):
    p.line([(-0.45, -1), (-0.45, 1)], 1.4)
    p.line([(0.45, -1), (0.45, 1)], 1.4)
    for i in range(4):
        p.line([(-0.8, -0.75 + i * 0.5), (0.8, -0.75 + i * 0.5)], 1.2)


def theatre(p):
    p.poly([(0, -1), (0.25, 0), (0, 1), (-0.25, 0)])
    p.poly([(-1, 0), (0, -0.25), (1, 0), (0, 0.25)])


def air(p):
    p.poly([(0, -1), (0.15, -0.15), (1, 0.05), (1, 0.3), (0.15, 0.2), (0.12, 0.65), (0.4, 0.9), (-0.4, 0.9), (-0.12, 0.65),
            (-0.15, 0.2), (-1, 0.3), (-1, 0.05), (-0.15, -0.15)])


def naval(p):
    p.poly([(-1, 0.15), (1, 0.15), (0.75, 0.65), (-0.8, 0.65)])
    p.rect(-0.35, -0.3, 0.7, 0.45)
    p.rect(-0.05, -0.85, 0.18, 0.6)


def leadership(p):
    p.poly(star(1, 0.42))


def rare(p):
    p.poly([(-1, -0.25), (-0.5, -0.8), (0.5, -0.8), (1, -0.25), (0, 0.95)])
    p.line([(-1, -0.25), (1, -0.25)], 1.2, 140)
    p.line([(-0.3, -0.25), (0, 0.95)], 1.0, 180)
    p.line([(0.3, -0.25), (0, 0.95)], 1.0, 180)


def plans(p):
    p.line([(-1, 0.7), (-0.2, 0.1), (0.5, -0.35)], 2.2)
    p.poly([(1, -0.75), (0.15, -0.65), (0.7, 0.05)])


def planlist(p):
    for i in range(3):
        p.rect(-1, -0.75 + i * 0.65, 0.3, 0.3)
        p.rect(-0.5, -0.72 + i * 0.65, 1.5, 0.24)


def effects(p):
    for i, x in enumerate((0.9, 0.2, 1.2)):
        y = -0.7 + i * 0.7
        p.line([(-1, y), (1, y)], 1.4)
        p.rect(-0.7 + x - 0.18, y - 0.3, 0.36, 0.6)


def goto(p):
    p.arc(-0.2, -0.2, 0.58, 0, 360, 2)
    p.line([(0.22, 0.22), (0.9, 0.9)], 2.6)


def minus(p):
    p.line([(-0.7, 0), (0.7, 0)], 2)


def plus(p):
    minus(p)
    p.line([(0, -0.7), (0, 0.7)], 2)


def less(p):
    p.line([(-0.65, 0), (0.65, 0)], 1.4)


def more(p):
    less(p)
    p.line([(0, -0.65), (0, 0.65)], 1.4)


def combat(p):
    p.line([(-0.85, -0.85), (0.85, 0.85)], 2)
    p.line([(0.85, -0.85), (-0.85, 0.85)], 2)
    p.line([(-0.75, 0.25), (-0.25, 0.75)], 2)
    p.line([(0.75, 0.25), (0.25, 0.75)], 2)


def event(p):
    p.rect(-0.7, -0.9, 1.4, 1.8)
    p.line([(0, -0.55), (0, 0.25)], 1.8, CUT)
    p.line([(0, 0.45), (0, 0.65)], 1.8, CUT)


def others(p):
    for i in range(3):
        p.disc((i - 1) * 0.7, 0, 0.22)


def bomb(p):
    p.poly([(0, -0.95), (0.35, -0.55), (0.35, 0.2), (0, 0.55), (-0.35, 0.2), (-0.35, -0.55)])


def bombus(p):
    bomb(p)
    p.line([(-1, 1), (-0.6, 0.7), (0.6, 0.7), (1, 1)], 1.5)


def bombthem(p):
    bomb(p)
    p.line([(-1, -0.95), (1, -0.95)], 1.8)


def chevron_left(p):
    p.line([(0.25, -0.5), (-0.25, 0), (0.25, 0.5)], 2)


def chevron_right(p):
    p.line([(-0.25, -0.5), (0.25, 0), (-0.25, 0.5)], 2)


def chevron_up(p):
    p.line([(-0.5, 0.25), (0, -0.25), (0.5, 0.25)], 2)


def chevron_down(p):
    p.line([(-0.5, -0.25), (0, 0.25), (0.5, -0.25)], 2)


def strike(p):
    p.line([(-0.78, 0.67), (0.78, -0.67)], 1.6)


def cap(p):
    p.poly([(-1.1, -0.3), (0, -0.9), (1.1, -0.3), (0, 0.3)])
    p.poly([(-0.6, 0), (0.6, 0), (0.6, 0.6), (0, 0.9), (-0.6, 0.6)])
    p.line([(0.9, -0.2), (0.9, 0.7)], 1.5)
    p.disc(0.9, 0.8, 0.18)


def no_focus(p):
    p.arc(0, 0, 0.86, 0, 360, 1.5)
    p.line([(-0.57, 0.57), (0.57, -0.57)], 1.5)


def ground_forces(p):
    p.arc(0, 0.25, 0.8, 180, 360, 1.5)
    p.line([(-1, 0.25), (1, 0.25)], 1.5)
    p.line([(-0.4, 0.25), (-0.25, 0.75)], 1.5)


def air_force(p):
    p.line([(0, -1), (0, 1)], 1.5)
    p.line([(-1, -0.05), (1, -0.05)], 1.5)
    p.line([(-0.45, 0.75), (0.45, 0.75)], 1.5)


def navy(p):
    p.line([(0, -0.6), (0, 1)], 1.5)
    p.arc(0, -0.78, 0.2, 0, 360, 1.5)
    p.line([(-0.45, -0.25), (0.45, -0.25)], 1.5)
    p.arc(0, 0.2, 0.8, 11, 169, 1.5)


def gear(p):
    p.arc(0, 0, 0.55, 0, 360, 1.5)
    for i in range(8):
        a = i * math.pi / 4
        p.line([(math.cos(a) * 0.62, math.sin(a) * 0.62), (math.cos(a), math.sin(a))], 2)


def science(p):
    p.line([(-0.22, -1), (-0.22, -0.2), (-0.8, 0.85), (0.8, 0.85), (0.22, -0.2), (0.22, -1)], 1.5)
    p.line([(-0.5, 0.3), (0.5, 0.3)], 1.5, 160)


def health(p):
    p.rect(-0.22, -0.85, 0.44, 1.7)
    p.rect(-0.85, -0.22, 1.7, 0.44)


def pick(p):
    p.line([(-0.7, 0.9), (0.4, -0.3)], 1.5)
    p.arc(0.2, -0.1, 0.75, 189, 342, 2)


def play(p):
    p.poly([(-0.68, -0.95), (0.95, 0), (-0.68, 0.95)])


def pause(p):
    p.rect(-0.72, -0.95, 0.5, 1.9)
    p.rect(0.22, -0.95, 0.5, 1.9)


def swords(p):
    p.line([(-0.86, 0.86), (0.86, -0.86)], 1.6)
    p.line([(-0.86, -0.86), (0.86, 0.86)], 1.6)
    p.line([(-0.86, 0.14), (-0.14, 0.86)], 1.6)
    p.line([(0.86, 0.14), (0.14, 0.86)], 1.6)


# The national focuses by the mod's own keys (the ones BiceData.NatFocus gives): the rest a pick.
FOCUSES = {'ground_forces': ground_forces, 'air_force': air_force, 'navy': navy, 'economy': gear, 'science': science,
           'health_and_education': health}

# name: (its square's side, r, the sign)
SIGNS = {
    # the rail's keys, the clock's, the outliner's handle
    'swm': (26, 9, swm), 'ledger': (26, 9, ledger), 'menu': (26, 9, menu), 'wiki': (26, 9, wiki),
    'slower': (14, 6.4, minus), 'faster': (14, 6.4, plus),
    'play': (22, 9, play), 'pause': (22, 9, pause),
    'open_left': (14, 10, chevron_left), 'shut_right': (14, 10, chevron_right), 'open_up': (14, 10, chevron_up), 'shut_down': (14, 10, chevron_down),
    # the map modes
    'terrain': (18, 7, terrain), 'terrain2': (18, 7, terrain2), 'political': (18, 7, political), 'weather': (18, 7, weather),
    'espionage': (18, 7, eye), 'revolt': (18, 7, flame), 'diplomatic': (18, 7, diplomatic), 'region': (18, 7, region),
    'supply': (18, 7, supplies), 'infra': (18, 7, infra), 'victory_points': (18, 7, leadership), 'theatre': (18, 7, theatre),
    'air': (18, 7, air), 'naval': (18, 7, naval), 'economy': (18, 7, ledger), 'resources': (18, 7, rare),
    # the tools beside the minimap
    'plans': (22, 8, plans), 'planlist': (22, 8, planlist), 'goals': (22, 8, victory), 'effects': (22, 8, effects), 'goto': (22, 8, goto),
    'zoomin': (22, 8, plus), 'zoomout': (22, 8, minus), 'strike': (22, 9, strike),
    # BlackICE's readouts and its tab
    'cap': (26, 10, cap), 'no_focus': (18, 7, no_focus), 'swords': (18, 7, swords), 'ic_days': (18, 7, gear),
    'more': (11, 4.5, more), 'less': (11, 4.5, less),
    # the log's filters and the outliner's switches
    'combat': (22, 7.5, combat), 'diplomacy': (22, 7.5, letter), 'unit': (22, 7.5, lambda p: counter(p.inner(0, 0, 0.9))),
    'province': (22, 7.5, objective), 'event': (22, 7.5, event), 'others': (22, 7.5, others),
    'wing': (22, 7.5, air), 'fleet': (22, 7.5, naval), 'aircombat': (22, 7.5, marked(air, 'x', -0.15, 0.12, 0.8)),
    'navalcombat': (22, 7.5, marked(naval, 'x', -0.15, 0.15)), 'bombus': (22, 7.5, bombus), 'bombthem': (22, 7.5, bombthem),
}


def emblem(root):
    """BlackICE's emblem, after the mod's own logo: two thick square brackets framing it (green, for a second tint), an
    eagle's head over its wings, spread as bands of feathers running out past the frame, and ICE large under them."""
    from PIL import ImageFont
    size, u = (32, 26), 0.62
    k = 16
    im = Image.new('RGBA', (size[0] * k, size[1] * k), (255, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = size[0] / 2, size[1] / 2

    def box(x0, y0, x1, y1, ink):
        d.rectangle([(cx + min(x0, x1) * u) * k, (cy + y0 * u) * k, (cx + max(x0, x1) * u) * k, (cy + y1 * u) * k], fill=ink)
    green, red, dark = (0, 255, 0, 255), (255, 0, 0, 255), (12, 0, 0, 255)
    for s in (-1, 1):
        box(s * 19, -19, s * 14, 19, green)
        for y in (-19, 14):
            box(s * 19, y, s * 8.5, y + 5, green)
        box(s * 8.5, -19, s * 11.5, -11, green)
        box(s * 8.5, 11, s * 11.5, 19, green)
    for s in (-1, 1):
        for i in range(4):
            y = -9.5 + i * 3
            a, b = (cx + s * 3.5 * u, cy + y * u), (cx + s * (23 - i * 2.2) * u, cy + (y + 1.2) * u)
            for width, ink in ((2.4, dark), (1.7, red)):
                d.line([(a[0] * k, a[1] * k), (b[0] * k, b[1] * k)], fill=ink, width=int(width * u * k))
    d.polygon([((cx + x * u) * k, (cy + y * u) * k) for x, y in ((2.6, -17), (3.4, -12), (2.4, -8.5), (-1.8, -8), (-2.6, -11.2), (-5.6, -11.4),
                                                                (-4.4, -13), (-2.2, -13.4), (-1, -16.6))], fill=red)
    font = ImageFont.truetype(os.path.join(root, 'gfx/fonts/bi_menu_foot.ttf'), int(12.5 * u * k))
    for dx, dy, ink in ((0.6, 1, dark), (0, 0, red)):
        d.text(((cx + dx * u) * k, (cy + (11 + dy) * u) * k), 'ICE', font=font, fill=ink, anchor='ms')
    return im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')


def draw(side, r, sign):
    pen = Pen((side, side), (side / 2, side / 2), r)
    sign(pen)
    return pen.done()


def main():
    out = os.path.join(sys.argv[1], 'gfx/openhoi/signs/hud')
    os.makedirs(out, exist_ok=True)
    for name, (side, r, sign) in SIGNS.items():
        draw(side, r, sign).save(os.path.join(out, name + '.png'))
    side = 30
    strip = Image.new('RGBA', (side * len(ALERTS), side), (255, 0, 0, 0))
    for i, sign in enumerate(ALERTS):
        strip.paste(draw(side, 10, sign), (i * side, 0))
    strip.save(os.path.join(out, 'alerts.png'))
    for name, sign in FOCUSES.items():
        draw(18, 7, sign).save(os.path.join(out, 'focus_' + name + '.png'))
        draw(34, 13.5, sign).save(os.path.join(out, 'focus_' + name + '_big.png'))
    draw(18, 7, pick).save(os.path.join(out, 'focus_other.png'))
    draw(34, 13.5, pick).save(os.path.join(out, 'focus_natural_resources_big.png'))
    emblem(sys.argv[1]).save(os.path.join(out, 'emblem.png'))
    print('wrote', len(SIGNS) + 2 * len(FOCUSES) + 4, 'signs')


if __name__ == '__main__':
    main()
