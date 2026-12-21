"""The small signs of the keys OpenHOI3's interface language draws (interface/openhoi/ui/): masks, a shape in the red
channel over nothing, that a style tints (OpenHOI3's docs/mechanics/uilanguage.md, section 8.5). Drawn by this script alone.

Usage: python make_signs.py <BlackICE checkout>      (needs Pillow)
"""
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


SIGNS = {
    'close': ((16, 16), lines([[(3, 3), (13, 13)], [(3, 13), (13, 3)]], 2)),
    'search': ((20, 20), lens),
    'up': ((18, 16), lines([[(3, 8), (9, 3), (15, 8)], [(3, 14), (9, 9), (15, 14)]], 2)),
    'down': ((18, 16), lines([[(3, 2), (9, 7), (15, 2)], [(3, 8), (9, 13), (15, 8)]], 2)),
    'sort_up': ((12, 8), lines([[(2, 6), (6, 2), (10, 6)]], 2)),
    'sort_down': ((12, 8), lines([[(2, 2), (6, 6), (10, 2)]], 2)),
    'box': ((20, 20), lines([[(1, 1), (19, 1), (19, 19), (1, 19), (1, 1)]], 1)),
    'tick_box': ((20, 20), lines([[(4, 10), (8, 15), (16, 4)]], 2.5)),
}


def main():
    out = os.path.join(sys.argv[1], 'gfx/openhoi/signs')
    os.makedirs(out, exist_ok=True)
    for name, (size, draw) in SIGNS.items():
        sign(size, draw).save(os.path.join(out, name + '.png'))
    print('wrote', len(SIGNS), 'signs')


if __name__ == '__main__':
    main()
