"""The two signs of the seas convoys keep out of, on the keys they are marked with (interface/openhoi/ui/convoys.ui), as OpenHOI3
draws them on the map (its docs/mechanics/ownconvoys.md, section 7): a yellow triangle to avoid, a red disc with a white bar
never to enter. In their own colours, no masks. Drawn by this script alone.

    gfx/openhoi/signs/sea_avoid.png, gfx/openhoi/signs/sea_never.png     20 by 20

Usage: python make_convoy_signs.py <BlackICE checkout>      (needs Pillow)
"""
import os
import sys

from PIL import Image, ImageDraw

SIZE = 20
K = 8                                   # drawn this many times larger, then brought down
EDGE = (13, 13, 13, 255)
AVOID = (255, 224, 26, 255)
NEVER = (217, 13, 20, 255)
WHITE = (255, 255, 255, 255)


def sign(draw):
    image = Image.new('RGBA', (SIZE * K, SIZE * K), (0, 0, 0, 0))
    draw(ImageDraw.Draw(image))
    return image.convert('RGBa').resize((SIZE, SIZE), Image.LANCZOS).convert('RGBA')


def triangle(d, size, colour):
    x, y = 10, 11.2
    d.polygon([((x + a * size) * K, (y + b * size) * K) for a, b in ((0, -1), (1, 0.72), (-1, 0.72))], fill=colour)


def box(d, x0, y0, x1, y1, colour):
    d.rectangle([x0 * K, y0 * K, x1 * K - 1, y1 * K - 1], fill=colour)


def avoid(d):
    triangle(d, 10, EDGE)
    triangle(d, 7.4, AVOID)
    box(d, 9.1, 8, 10.9, 12.4, EDGE)
    box(d, 9.1, 13.3, 10.9, 15, EDGE)


def never(d):
    for r, colour in ((9.6, EDGE), (8.3, NEVER)):
        d.ellipse([(10 - r) * K, (10 - r) * K, (10 + r) * K, (10 + r) * K], fill=colour)
    box(d, 5, 8.4, 15, 11.6, WHITE)


if __name__ == '__main__':
    folder = os.path.join(sys.argv[1], 'gfx', 'openhoi', 'signs')
    sign(avoid).save(os.path.join(folder, 'sea_avoid.png'))
    sign(never).save(os.path.join(folder, 'sea_never.png'))
