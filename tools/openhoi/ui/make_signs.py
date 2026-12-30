"""The small signs of the keys OpenHOI3's interface language draws (interface/openhoi/ui/): masks, a shape in the red
channel over nothing, that a style tints (OpenHOI3's docs/mechanics/uilanguage.md, section 8.5). Drawn by this script alone.

Usage: python make_signs.py <BlackICE checkout>      (needs Pillow)
"""
import math
import os
import sys

from PIL import Image, ImageDraw

K = 8                                   # drawn this many times larger, then brought down


def sign(size, draw):
    big = Image.new('L', (size[0] * K, size[1] * K), 0)
    draw(ImageDraw.Draw(big), K)
    alpha = big.resize(size, Image.LANCZOS)
    out = Image.new('RGBA', size, (255, 0, 0, 0))
    out.putalpha(alpha)
    return out


def lines(points, width):
    def draw(d, k):
        for line in points:
            pts = [(x * k, y * k) for x, y in line]
            d.line(pts, fill=255, width=int(width * k), joint='curve')
            r = width * k / 2
            for x, y in (pts[0], pts[-1]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return draw


def lens(d, k):
    d.ellipse([2 * k, 2 * k, 14 * k, 14 * k], outline=255, width=2 * k)
    lines([[(12.6, 12.6), (18, 18)]], 2.6)(d, k)


def bell(d, k):
    d.pieslice([3 * k, 2 * k, 13 * k, 13 * k], 180, 360, fill=255)
    d.polygon([(3 * k, 7 * k), (13 * k, 7 * k), (14.5 * k, 14 * k), (1.5 * k, 14 * k)], fill=255)
    d.ellipse([6 * k, 14 * k, 10 * k, 17.5 * k], fill=255)


def skull(d, k):
    """A skull from the front: the crown, the jaw with its teeth apart, two sockets and a nose cut out."""
    d.ellipse([3 * k, 2 * k, 23 * k, 19 * k], fill=255)
    d.rounded_rectangle([7.5 * k, 14 * k, 18.5 * k, 24 * k], 2 * k, fill=255)
    for x in (9.3, 16.7):
        d.ellipse([(x - 2.7) * k, 8.6 * k, (x + 2.7) * k, 14.2 * k], fill=0)
    d.polygon([(13 * k, 14 * k), (11.4 * k, 17.2 * k), (14.6 * k, 17.2 * k)], fill=0)
    for x in (10.6, 13, 15.4):
        d.rectangle([(x - 0.45) * k, 20 * k, (x + 0.45) * k, 24.2 * k], fill=0)


def about(d, k):
    d.ellipse([1 * k, 1 * k, 17 * k, 17 * k], outline=255, width=int(1.2 * k))
    d.arc([6 * k, 4.5 * k, 12 * k, 10 * k], 180, 90, fill=255, width=int(1.8 * k))
    d.line([(9 * k, 9.2 * k), (9 * k, 11.2 * k)], fill=255, width=int(1.8 * k))
    d.ellipse([8 * k, 12.4 * k, 10 * k, 14.4 * k], fill=255)


def cards(front):
    """A pile of cards: the two behind, or the one in front of them, apart so that a style may lift it."""
    def draw(d, k):
        for i in ((2,) if front else (0, 1)):
            x, y = 7 - 3 * i, 1 + 3 * i
            d.rectangle([x * k, y * k, (x + 16) * k, (y + 11) * k], fill=0, outline=(255, 215, 150)[2 - i], width=k)
    return draw


def moving(out):
    """A card by the pile and an arrow from the pile to it, or from it to the pile."""
    def draw(d, k):
        d.rectangle([1 * k, 6 * k, 13 * k, 14 * k], fill=0, outline=140, width=k)
        d.rectangle([3 * k, 3 * k, 15 * k, 11 * k], fill=0, outline=255, width=k)
        tip, tail, head = (24, 17, 20.5) if out else (17, 24, 20.5)
        lines([[(tail, 7), (tip, 7)], [(head, 3.5), (tip, 7), (head, 10.5)]], 1.6)(d, k)
    return draw


def shut(d, k):
    """The pile, and a cross beside it: all of it closed."""
    d.rectangle([1 * k, 6 * k, 13 * k, 14 * k], fill=0, outline=140, width=k)
    d.rectangle([3 * k, 3 * k, 15 * k, 11 * k], fill=0, outline=255, width=k)
    lines([[(18, 4), (24, 10)], [(18, 10), (24, 4)]], 1.6)(d, k)


def lock(d, k):
    d.arc([5 * k, 1.5 * k, 19 * k, 17 * k], 180, 360, fill=255, width=int(3 * k))
    d.rectangle([5 * k, 9 * k, 8 * k, 13 * k], fill=255)
    d.rectangle([16 * k, 9 * k, 19 * k, 13 * k], fill=255)
    d.rectangle([2 * k, 12.5 * k, 22 * k, 26 * k], fill=255)


def crosses(d, k, at, reach, width):
    for x, y in at:
        lines([[(x - reach, y - reach), (x + reach, y + reach)], [(x - reach, y + reach), (x + reach, y - reach)]], width)(d, k)


def framed(cx, cy, w, h, stroke):
    """A NATO counter's frame about a point, crossed by an infantryman's straps."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    return lines([[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]], stroke), \
        lines([[(x0, y0), (x1, y1)], [(x0, y1), (x1, y0)]], stroke)


def division(d, k):
    for part in framed(28, 26, 42, 26, 3):
        part(d, k)
    crosses(d, k, ((21, 5.5), (35, 5.5)), 4, 2.5)


def brigade(d, k):
    for part in framed(14, 15, 22, 13, 1.8):
        part(d, k)
    crosses(d, k, ((14, 4),), 2.4, 1.6)


def wing(d, k):
    """A propeller's two blades in a counter's frame."""
    framed(28, 24, 42, 26, 3)[0](d, k)
    for side in (-1, 1):
        d.ellipse([(28 + side * 7 - 7.8) * k, 17.8 * k, (28 + side * 7 + 7.8) * k, 30.2 * k], outline=255, width=int(2.5 * k))


def solid(c, s, polygons, boxes, strokes):
    """A ship's side: its hull, what stands on it, its guns."""
    def draw(d, k):
        at = lambda p: ((c[0] + p[0] * s) * k, (c[1] + p[1] * s) * k)
        for polygon in polygons:
            d.polygon([at(p) for p in polygon], fill=255)
        for x, y, w, h in boxes:
            d.rectangle([at((x, y)), at((x + w, y + h))], fill=255)
        for a, b in strokes:
            d.line([at(a), at(b)], fill=255, width=int(2 * max(s, 0.8) * k))
    return draw


FLOTILLA = solid((28, 28), 1, [[(-26, -4), (26, -4), (20, 6), (-22, 6)]],
                 [(-8, -12, 14, 8), (-4, -19, 5, 7), (9, -9, 7, 5)], [((16, -7), (25, -9))])
TRANSPORTS = solid((14, 15), 0.78, [[(-16, -3), (16, -3), (12, 4), (-13, 4)]],
                   [(-11, -9, 7, 6), (-2, -9, 7, 6), (8, -12, 4, 9)], [])
ESCORTS = solid((14, 15), 0.72, [[(-16, -3), (18, -3), (12, 4), (-13, 4)]],
                [(-5, -9, 8, 6), (-2, -13, 3, 4)], [((8, -5), (15, -7)), ((-12, -5), (-18, -7))])


def star(d, k):
    d.polygon([((14 + math.cos(-math.pi / 2 + math.pi * i / 5) * r) * k, (12 + math.sin(-math.pi / 2 + math.pi * i / 5) * r) * k)
               for i, r in ((i, 9 if i % 2 == 0 else 3.8) for i in range(10))], fill=255)


# ---- the unit panel's keys: each about the middle of a sign 26 by 24 ----

def centred(size, polygons=(), strokes=(), boxes=(), rings=()):
    """Polygons filled, strokes (points, width), boxes (x y w h) and rings (x y r width; no width: filled) about a sign's middle."""
    cx, cy = size[0] / 2, size[1] / 2

    def draw(d, k):
        for polygon in polygons:
            d.polygon([((cx + x) * k, (cy + y) * k) for x, y in polygon], fill=255)
        for x, y, w, h in boxes:
            d.rectangle([(cx + x) * k, (cy + y) * k, (cx + x + w) * k, (cy + y + h) * k], fill=255)
        for x, y, r, width in rings:
            box = [(cx + x - r) * k, (cy + y - r) * k, (cx + x + r) * k, (cy + y + r) * k]
            d.ellipse(box, fill=None if width else 255, outline=255 if width else None, width=int(width * k) if width else 0)
        for points, width in strokes:
            lines([[(cx + x, cy + y) for x, y in points]], width)(d, k)
    return size, draw


def link(x):
    return [(x, -4), (x + 11, -4), (x + 11, 4), (x, 4), (x, -4)]


def higher(marks):
    """A plus over a higher command's marks."""
    strokes = [([(0, -11), (0, -3)], 2.2), ([(-4, -7), (4, -7)], 2.2)]
    for i in range(marks):
        x = -marks * 2.5 + 5 * i
        strokes += [([(x + 0.5, 2.5), (x + 4, 8.5)], 1.2), ([(x + 4, 2.5), (x + 0.5, 8.5)], 1.2)]
    return centred((32, 24), strokes=strokes)


def aboard(plane, out):
    """A hull or an aeroplane, an arrow down into it or up out of it."""
    if plane:
        polygons, boxes = [[(-10, 3), (-1, -1), (8, 3), (-1, 5)]], []
        strokes = [([(-1, -3), (-1, 9)], 2.2)]
    else:
        polygons, boxes, strokes = [[(-12, 3), (10, 3), (6, 9), (-8, 9)]], [(-4, -1, 6, 4)], []
    tip, tail = (-10, -2) if out else (-3, -11)
    back = 3 if out else -3
    strokes += [([(10, tail), (10, tip)], 1.8), ([(7, tip + back), (10, tip), (13, tip + back)], 1.8)]
    return centred((30, 24), polygons, strokes, boxes)


def points(count, outer, inner):
    return [(math.cos(-math.pi / 2 + math.pi * i / count) * (inner if i % 2 else outer),
             math.sin(-math.pi / 2 + math.pi * i / count) * (inner if i % 2 else outer)) for i in range(count * 2)]


def arc(x, y, r, a, b, n=14):
    return [(x + math.cos(a + (b - a) * i / n) * r, y + math.sin(a + (b - a) * i / n) * r) for i in range(n + 1)]


UNIT = {
    'unit/attach': centred((28, 24), strokes=[(link(-12), 1.8), (link(1), 1.8), ([(-6, 0), (6, 0)], 1.8)]),
    'unit/detach': centred((32, 24), strokes=[(link(-14), 1.8), (link(3), 1.8)]),
    'unit/create_corps': higher(3), 'unit/create_army': higher(4),
    'unit/create_armygroup': higher(5), 'unit/create_theatre': higher(6),
    'unit/edit': centred((26, 24), [[(-9.5, 9.5), (-8.5, 5.5), (-5.5, 8.5)]], [([(-6, 6), (7, -7)], 4)]),
    'unit/priority': centred((26, 24), [points(5, 10, 4.2)]),
    'unit/reinforce': centred((30, 24), [[(-11, 9), (-10, 0), (0, 0), (1, 9)]],
                              [([(8, -3), (8, 7)], 2.2), ([(3, 2), (13, 2)], 2.2)], rings=[(-5, -6, 3.5, 0)]),
    'unit/upgrade': centred((26, 24), [[(0, -10), (8, -1), (-8, -1)]], boxes=[(-3, -1, 6, 10)]),
    'unit/load_ship': aboard(False, False), 'unit/unload_ship': aboard(False, True),
    'unit/load_plane': aboard(True, False), 'unit/unload_plane': aboard(True, True),
    'unit/reorganise': centred((26, 24), strokes=[([(-9, -4), (8, -4)], 2.2), ([(5, -8.5), (9, -4), (5, 0.5)], 2),
                                                  ([(9, 4), (-8, 4)], 2.2), ([(-5, -0.5), (-9, 4), (-5, 8.5)], 2)]),
    'unit/merge': centred((26, 24), strokes=[([(-9, -7), (0, 0), (-9, 7)], 2.2), ([(0, 0), (8, 0)], 2.2),
                                             ([(4, -5), (9, 0), (4, 5)], 2)]),
    # what ends a unit is a skull and never a cross, which only shuts; how wide a brigade stands in a battle
    'unit/disband': ((26, 26), skull),
    'unit/width': centred((22, 12), strokes=[([(-8, 0), (8, 0)], 1.8), ([(-5, -4), (-9, 0), (-5, 4)], 1.8), ([(5, -4), (9, 0), (5, 4)], 1.8)]),
    'unit/new': centred((28, 28), strokes=[([(-9, 0), (-2, 0)], 2.2), ([(7, -7), (-2, 0), (7, 7)], 2.2),
                                           ([(4, -11), (8.5, -7), (4, -3)], 1.8), ([(4, 3), (8.5, 7), (4, 11)], 1.8)]),
    'unit/give': centred((24, 18), strokes=[([(-8, 0), (7, 0)], 2.2), ([(3, -5), (8, 0), (3, 5)], 2.2)]),
    'unit/take': centred((24, 18), strokes=[([(8, 0), (-7, 0)], 2.2), ([(-3, -5), (-8, 0), (-3, 5)], 2.2)]),
    'unit/small_upgrade': centred((18, 18), [[(0, -8), (7, 0), (-7, 0)]], boxes=[(-2.5, 0, 5, 7)]),
    # where it is; the order of battle; the leader's kind: a general's star, an admiral's anchor, an air marshal's wings
    'unit/here': centred((14, 14), rings=[(0, 0, 4.3, 3.4)]),
    'unit/order_of_battle': centred((26, 24), strokes=[([(0, -6), (0, -2)], 2), ([(-8, 1), (-8, -2), (8, -2), (8, 1)], 2)],
                                    boxes=[(-5, -12, 10, 6), (-11, 1, 7, 5), (4, 1, 7, 5)]),
    'unit/open': centred((16, 14), strokes=[([(-6, -5.5), (-1, 0), (-6, 5.5)], 1.5), ([(0, -5.5), (5, 0), (0, 5.5)], 1.5)]),
    'unit/shut': centred((16, 14), strokes=[([(6, -5.5), (1, 0), (6, 5.5)], 1.5), ([(0, -5.5), (-5, 0), (0, 5.5)], 1.5)]),
    # the order of battle's: one view or two, a branch open or shut
    'unit/one_view': centred((28, 20), strokes=[([(-11, -7), (-3, -7), (-3, 7), (-11, 7), (-11, -7)], 1.8)], boxes=[(2, -8, 10, 16)]),
    'unit/two_views': centred((28, 20), strokes=[([(-11, -7), (-3, -7), (-3, 7), (-11, 7), (-11, -7)], 1.8),
                                                 ([(3, -7), (11, -7), (11, 7), (3, 7), (3, -7)], 1.8)]),
    'unit/branch_open': centred((14, 14), boxes=[(-5, -1, 10, 2)]),
    'unit/branch_shut': centred((14, 14), boxes=[(-5, -1, 10, 2), (-1, -5, 2, 10)]),
    'unit/general': centred((22, 20), [points(5, 9, 3.8)]),
    'unit/admiral': centred((22, 22), strokes=[([(0, -4.5), (0, 8)], 1.8), ([(-5, -2), (5, -2)], 1.6),
                                               (arc(0, 1, 7, 0.25, math.pi - 0.25), 1.8), ([(-7, 3), (-8.5, 0.5)], 1.6),
                                               ([(7, 3), (8.5, 0.5)], 1.6)], rings=[(0, -7, 2.9, 1.4)]),
    'unit/marshal': centred((26, 14), strokes=[([(side * 4, -2.5 + i * 2.6), (side * (11 - i * 2.2), -5 + i * 3.2)], 1.6)
                                               for side in (-1, 1) for i in range(3)], rings=[(0, 0, 2.6, 0)]),
}


SIGNS = {
    'route': ((20, 24), lines([[(3, 2), (3, 17), (16, 17)], [(11, 12), (16, 17), (11, 22)]], 2)),
    'retreat': ((20, 14), lines([[(2, 7), (18, 7)], [(7, 2), (2, 7), (7, 12)]], 2)),
    'order_division': ((56, 44), division),
    'order_air': ((56, 44), wing),
    'order_ship': ((56, 44), FLOTILLA),
    'order_brigade': ((28, 24), brigade),
    'order_resistance': ((28, 24), star),
    'order_transports': ((28, 24), TRANSPORTS),
    'order_escorts': ((28, 24), ESCORTS),
    'lock': ((24, 28), lock),
    'tick': ((30, 24), lines([[(4, 13), (11, 20), (26, 4)]], 4)),
    'to_top': ((18, 16), lines([[(3, 2.5), (15, 2.5)], [(3, 13), (9, 7), (15, 13)]], 2)),
    'to_bottom': ((18, 16), lines([[(3, 13.5), (15, 13.5)], [(3, 3), (9, 9), (15, 3)]], 2)),
    'one_up': ((18, 16), lines([[(3, 11), (9, 5), (15, 11)]], 2)),
    'one_down': ((18, 16), lines([[(3, 5), (9, 11), (15, 5)]], 2)),
    'card_out': ((26, 18), moving(True)),
    'card_in': ((26, 18), moving(False)),
    'cards_close': ((26, 18), shut),
    'cards_behind': ((26, 20), cards(False)),
    'cards_front': ((26, 20), cards(True)),
    'close': ((16, 16), lines([[(3, 3), (13, 13)], [(3, 13), (13, 3)]], 2)),
    # a panel made as large as the page, two arrows to the corners; and back in its place, the two towards each other
    'widen': ((18, 18), lines([[(10.8, 2.5), (15.5, 2.5), (15.5, 7.2)], [(15.2, 2.8), (10.6, 7.4)], [(7.2, 15.5), (2.5, 15.5), (2.5, 10.8)], [(2.8, 15.2), (7.4, 10.6)]], 2)),
    'narrow': ((18, 18), lines([[(10.8, 2.6), (10.8, 7.2), (15.4, 7.2)], [(11, 7), (15.8, 2.2)], [(7.2, 15.4), (7.2, 10.8), (2.6, 10.8)], [(7, 11), (2.2, 15.8)]], 2)),
    'search': ((20, 20), lens),
    'up': ((18, 16), lines([[(3, 8), (9, 3), (15, 8)], [(3, 14), (9, 9), (15, 14)]], 2)),
    'down': ((18, 16), lines([[(3, 2), (9, 7), (15, 2)], [(3, 8), (9, 13), (15, 8)]], 2)),
    'sort_up': ((12, 8), lines([[(2, 6), (6, 2), (10, 6)]], 2)),
    'sort_down': ((12, 8), lines([[(2, 2), (6, 6), (10, 2)]], 2)),
    'box': ((20, 20), lines([[(1, 1), (19, 1), (19, 19), (1, 19), (1, 1)]], 1)),
    'arrow_left': ((14, 14), lines([[(9, 2), (4, 7), (9, 12)]], 2)),
    'arrow_right': ((14, 14), lines([[(5, 2), (10, 7), (5, 12)]], 2)),
    'step_left': ((16, 18), lines([[(12, 2), (4, 9), (12, 16)]], 2)),
    'step_right': ((16, 18), lines([[(4, 2), (12, 9), (4, 16)]], 2)),
    'chevron': ((8, 12), lines([[(2, 2), (6, 6), (2, 10)]], 1.6)),
    'bell': ((16, 18), bell),
    'about': ((18, 18), about),
    'tick_box': ((20, 20), lines([[(4, 10), (8, 15), (16, 4)]], 2.5)),
}


# ---- the orders' windows: a mission's sign by the game's name of it, an area's shape, the day and the night ----

def mission(polygons=(), strokes=(), boxes=(), rings=()):
    return centred((28, 28), polygons, strokes, boxes, rings)


def ring(r, width, a=0, b=2 * math.pi, y=0):
    return (arc(0, y, r, a, b, 28), width)


def box(x, y, w, h, width):
    return ([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], width)


ARROW = [([(-11, 0), (9, 0)], 2.5), ([(3, -7), (11, 0), (3, 7)], 2.5)]
TO_BASE = mission(strokes=ARROW, boxes=[(-12, 8, 24, 2)])
RESERVE = mission(boxes=[(-7, -8, 4, 16), (3, -8, 4, 16)])
SIGHT = mission(strokes=[ring(9, 2)] + [([(x * 5, y * 5), (x * 13, y * 13)], 2) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))])
SHIELD = mission(strokes=[([(0, -11), (10, -6), (8, 5), (0, 11), (-8, 5), (-10, -6), (0, -11)], 2)])
RAID = mission(strokes=[([(-9, -10), (9, 0)], 2), ([(9, -10), (-9, 0)], 2)], boxes=[(-12 + i * 9, 2, 6, 5) for i in range(3)])
CARGO = mission(strokes=[box(-9, -6, 18, 14, 2), ([(-9, -1), (9, -1)], 1.5)])
# A bombing mission's target: a factory, a lorry of supplies, a runway, a radar's dish, a tank, a column on the move held up, a ship, a port's anchor.
FACTORY = mission(polygons=[[(-12, 10), (-12, 0), (-6, -5), (-6, 0), (0, -5), (0, 0), (5, -4), (5, -12), (9, -12), (9, 0), (12, 0), (12, 10)]])
LORRY = mission(polygons=[[(-13, -7), (2, -7), (2, 5), (-13, 5)], [(4, -3), (9, -3), (13, 1), (13, 5), (4, 5)]], rings=[(-7, 8, 3, 0), (8, 8, 3, 0)])
RUNWAY = mission(strokes=[([(-4, -12), (-9, 12)], 2), ([(4, -12), (9, 12)], 2), ([(0, -11), (0, -7)], 2), ([(0, -3), (0, 2)], 2), ([(0, 6), (0, 11)], 2)])
RADAR = mission(strokes=[(arc(3, -4, 11, math.pi * 0.42, math.pi * 1.08, 24), 2.5), ([(0, -1), (7, -8)], 1.8), ([(-3, 6), (-7, 12), (3, 12), (-1, 5)], 2)], rings=[(8, -9, 2, 0)])
TANK = mission(polygons=[[(-13, 2), (13, 2), (9, 9), (-9, 9)], [(-6, -5), (4, -5), (6, 1), (-8, 1)]], strokes=[([(4, -2), (14, -4)], 2)])
HELD_UP = mission(strokes=[([(-12, -7), (-5, 0), (-12, 7)], 2.5), ([(-4, -7), (3, 0), (-4, 7)], 2.5), ([(10, -11), (10, 11)], 3)])
SHIP = mission(polygons=[[(-13, 3), (13, 3), (9, 10), (-9, 10)], [(-6, -3), (5, -3), (5, 2), (-6, 2)]], strokes=[([(0, -11), (0, -3)], 2), ([(5, 0), (10, -2)], 1.8)])
ANCHOR = mission(rings=[(0, -10, 3, 1.2)], strokes=[([(0, -7), (0, 10)], 2.2), ([(-5, -3), (5, -3)], 2.2), (arc(0, 0, 10, math.pi * 0.08, math.pi * 0.92, 24), 2.2)])
ORDER = {
    'MOVE_ORDER': mission(strokes=ARROW),
    'SUPPORT_ATTACK': mission(strokes=[([(-12, 0), (4, 0)], 2.5), ([(-2, -6), (5, 0), (-2, 6)], 2.5), ([(10, -10), (10, 10)], 3)]),
    'ORDER_STRATEGIC_REDEPLOYMENT': mission(strokes=[([(-12, y), (12, y)], 1.5) for y in (-5, 5)]
                                            + [([(-10 + i * 5, -8), (-10 + i * 5, 8)], 1.5) for i in range(5)]),
    'ORDER_REBASE': TO_BASE, 'ORDER_AIR_REBASE': TO_BASE, 'REBASE_TO_CAG_MISSION': TO_BASE,
    'ORDER_RESERVE': RESERVE, 'ORDER_AIR_RESERVE': RESERVE,
    'ORDER_PATROL': mission(rings=[(0, 0, 2.5, 0)], strokes=[(arc(0, 0, 10, i * math.pi / 4, i * math.pi / 4 + math.pi / 8, 4), 2)
                                                            for i in range(8)]),
    'ORDER_INTERCEPT': SIGHT, 'INTERCEPT': SIGHT,
    'ORDER_SORTIE': mission(strokes=[([(-6, -10), (-12, -10), (-12, 10), (-6, 10)], 2), ([(-6, 0), (10, 0)], 2.5),
                                     ([(4, -6), (11, 0), (4, 6)], 2.5)]),
    'ORDER_CONVOY_ESCORT': SHIELD, 'ORDER_CONVOY_ESCORT_NTYPE': SHIELD, 'CAG_DUTY': SHIELD,
    'ORDER_CONVOY_RAID': RAID, 'ORDER_AIR_CONVOY_RAID': RAID,
    'ORDER_TRANSPORT': CARGO, 'TRANS_SUP_MISSION': CARGO,
    'ORDER_INVADE': mission(strokes=[([(-12, 8), (12, 8)], 2), ([(0, -11), (0, 4)], 2.5), ([(-6, -2), (0, 5), (6, -2)], 2.5)]),
    'PARADROP_MISSION': mission(strokes=[ring(11, 2, math.pi, 2 * math.pi, -2), ([(-11, -2), (0, 10)], 1.5), ([(11, -2), (0, 10)], 1.5)]),
    'AIRSUP': mission(strokes=[([(-12, 2), (0, -8), (12, 2)], 2.5), ([(-12, 10), (0, 0), (12, 10)], 2.5)]),
    'NUKE_MISSION': mission(rings=[(0, 0, 3, 0)], polygons=[[(math.cos(-math.pi / 2 + i * 2 * math.pi / 3 + t) * r,
                                                              math.sin(-math.pi / 2 + i * 2 * math.pi / 3 + t) * r)
                                                             for t, r in ((-0.5, 5), (-0.5, 12), (0.5, 12), (0.5, 5))] for i in range(3)]),
    'STRAT_BOMB': FACTORY, 'LOG_BOMB': LORRY, 'AIRFIELD_BOMB': RUNWAY, 'INSTALLATION_BOMB': RADAR, 'GROUNDATTACK_BOMB': TANK,
    'INTERDICT_BOMB': HELD_UP, 'PORTSTRIKE_BOMB': ANCHOR, 'NAVALSTRIKE_BOMB': SHIP,
    # the one of a list that is chosen: the ring each has, the dot in it
    'choice': mission(strokes=[ring(8, 1.6)]), 'chosen': mission(rings=[(0, 0, 4.5, 0)]),
    'area_point': mission(rings=[(0, 0, 3, 0)], strokes=[ring(10, 2)]),
    'area_region': centred((34, 28), rings=[(0, 0, 2.5, 0)],
                           strokes=[([(math.cos(i * math.pi / 3) * 15, math.sin(i * math.pi / 3) * 11) for i in range(7)], 2)]),
    'area_cone': centred((34, 28), rings=[(-14, 8, 3, 0)], strokes=[([(-14, 8), (13, -10), (15, 4), (-14, 8)], 2)]),
    'area_circle': mission(rings=[(0, 0, 2.5, 0)], strokes=[ring(12.5, 2), ([(0, 0), (12.5, 0)], 1.5)]),
    'day': mission(rings=[(0, 0, 6.5, 0)], strokes=[([(math.cos(i * math.pi / 4) * 9, math.sin(i * math.pi / 4) * 9),
                                                     (math.cos(i * math.pi / 4) * 12.5, math.sin(i * math.pi / 4) * 12.5)], 2) for i in range(8)]),
    'more': mission(strokes=[([(-6, -9), (6, 0), (-6, 9)], 3)]), 'less': mission(strokes=[([(6, -9), (-6, 0), (6, 9)], 3)]),
    'same': mission(strokes=[([(-8, -4), (8, -4)], 3), ([(-8, 4), (8, 4)], 3)]),
    'night': mission(polygons=[arc(0, 0, 9.5, math.pi * 0.02, math.pi * 1.48, 40) + arc(5, -3.5, 8, math.pi * 1.18, math.pi * 0.32, 30)]),
}


# The way of an attack, twice as large as a battle's marker draws it.
def back_round(d, k):
    """An arrow turned back on itself: to where it was."""
    d.arc([3 * k, 4 * k, 19 * k, 20 * k], 200, 110, fill=255, width=2 * k)
    d.polygon([(1 * k, 3 * k), (1 * k, 11.5 * k), (9 * k, 11.5 * k)], fill=255)


SIGNS['reset'] = ((22, 22), back_round)
SIGNS['battle_way'] = ((36, 22), lines([[(4, 18), (18, 4), (32, 18)]], 5))


def main():
    out = os.path.join(sys.argv[1], 'gfx/openhoi/signs')
    os.makedirs(os.path.join(out, 'unit'), exist_ok=True)
    os.makedirs(os.path.join(out, 'order'), exist_ok=True)
    SIGNS.update(UNIT)
    SIGNS.update({'order/' + name: made for name, made in ORDER.items()})
    for name, (size, draw) in SIGNS.items():
        sign(size, draw).save(os.path.join(out, name + '.png'))
    print('wrote', len(SIGNS), 'signs')


if __name__ == '__main__':
    main()
