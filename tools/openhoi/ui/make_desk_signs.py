"""The signs of the battle plans' keys OpenHOI3's interface language draws (interface/openhoi/ui/desk.ui): masks, tinted by
their styles (OpenHOI3's docs/mechanics/uilanguage.md, section 8.5), the red channel the sign, the green its badge; the
colours' own sign a plain picture. Drawn by this script alone.

    gfx/openhoi/signs/plan/<name>.png

Usage: python make_desk_signs.py <BlackICE checkout>      (needs Pillow)
"""
import math
import os
import sys

from make_hud_signs import CUT, Pen


def plus(p):
    p.line([(-7, 0), (7, 0)], 3)
    p.line([(0, -7), (0, 7)], 3)


def cross(p):
    p.line([(-6, -6), (6, 6)], 3)
    p.line([(-6, 6), (6, -6)], 3)


def disk(p):
    p.poly([(-8, -8), (8, -8), (8, 4), (4, 8), (-8, 8)])
    p.rect(-5, -8, 9, 5, CUT)
    p.rect(-5, 2, 9, 6, CUT)


def pencil(p):
    p.line([(-4, 4), (6, -6)], 4)
    p.poly([(-8, 8), (-7, 2.6), (-2.6, 7)])
    p.line([(5, -5), (8, -8)], 4, badge=True)


def load(p):
    p.line([(0, -8), (0, 3)], 3)
    p.line([(-5, -2), (0, 3.4), (5, -2)], 3)
    p.line([(-8, 2), (-8, 8), (8, 8), (8, 2)], 2)


def bin_(p):
    p.rect(-8, -7, 16, 2)
    p.rect(-3, -9, 6, 2)
    p.poly([(-6, -4), (6, -4), (5, 8), (-5, 8)])
    for x in (-2.5, 0, 2.5):
        p.line([(x, -2), (x, 6)], 1, CUT)


def cursor(p):
    p.poly([(-5 + x, -9 + y) for x, y in ((0, 0), (0, 15), (4, 11), (7, 17), (9, 16), (6, 10), (11, 10))])


def arrow(p):
    way = [(4 + math.cos(a) * 12, 8 + math.sin(a) * 12) for a in (math.pi * (0.95 + k * 0.55 / 8) for k in range(9))]
    p.line(way, 3.5)
    x, y = way[-1]
    p.poly([(x + 6, y - 2), (x - 3, y - 6), (x - 2, y + 5)])


def border(p):
    pts = [(-9, 6), (-4, -2), (1, 3), (5, -6), (9, -2)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        p.line([(ax, ay), (ax + (bx - ax) * 0.6, ay + (by - ay) * 0.6)], 3)


def counter(p):
    p.line([(-9, -6), (9, -6), (9, 6), (-9, 6), (-9, -7)], 2)
    p.line([(-9, -6), (9, 6)], 2)
    p.line([(-9, 6), (9, -6)], 2)


def letter(p):
    """A stencil's T: its arms cut from its stem."""
    p.rect(-7.5, -8, 6.2, 4)
    p.rect(1.3, -8, 6.2, 4)
    p.rect(-2.2, -3, 4.4, 11)
    p.rect(-0.7, -8, 1.4, 4)


def lid(sign):
    return [(x, sign * 5.5 * (1 - (x / 9) ** 2)) for x in (-9 + k * 18 / 12 for k in range(13))]


def eye(p):
    p.line(lid(-1), 2)
    p.line(lid(1), 2)
    p.disc(0, 0, 2.6)


def eye_shut(p):
    p.line(lid(-1), 2)
    p.line([(-8, 6), (8, -6)], 2)


def share(p):
    p.arc(-4, 0, 4.5, 0, 360, 2)
    p.arc(4, 0, 4.5, 0, 360, 2)


def shared(p):
    share(p)
    p.line([(-4, 0), (4, 0)], 2)


def colours(p):
    for i, rgb in enumerate(((199, 51, 41), (77, 128, 199), (97, 168, 87), (219, 184, 77))):
        x, y = -8 + (i % 2) * 9, -8 + (i // 2) * 9
        p.d.polygon([p.at(*q) for q in ((x, y), (x + 7, y), (x + 7, y + 5), (x + 5, y + 7), (x, y + 7))], fill=rgb + (255,))


SIGNS = {
    'new_plan': plus, 'remove_plan': cross, 'save_plan': disk, 'rename_plan': pencil, 'load_plan': load, 'delete_plan': bin_,
    'select': cursor, 'arrows': arrow, 'borders': border, 'icons': counter, 'text': letter, 'colors': colours, 'erase': bin_,
    'pen': pencil, 'seen': eye, 'unseen': eye_shut, 'unshared': share, 'shared': shared,
}


def main():
    out = os.path.join(sys.argv[1], 'gfx/openhoi/signs/plan')
    os.makedirs(out, exist_ok=True)
    for name, draw in SIGNS.items():
        pen = Pen((26, 26), (13, 13), 1)
        draw(pen)
        pen.done().save(os.path.join(out, name + '.png'))
    print('wrote', len(SIGNS), 'signs')


if __name__ == '__main__':
    main()
