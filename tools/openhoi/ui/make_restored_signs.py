#!/usr/bin/env python3
"""make_restored_signs.py <the mod's folder> : the paper clip of the theme "Classic" (interface/openhoi/ui/restored_events.ui), gfx/openhoi/restored/clip.png: one bent wire,
drawn here from its line - a shadow, the wire, the light along its upper left side -, three times as large as it is shown. Needs Pillow."""
import math, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 4                     # drawn so many times larger than the file
W, H = 138, 276           # the file
TURN = -13                # degrees


def wire():
    """The clip's line, in the file's units about its middle: the inner loop's end, down, round, up, over, down the long side, round and up again."""
    p = []
    def arc(cx, cy, r, a, b, n=40): p.extend((cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1))
    p.append((-13, -34)); arc(0, 58, 13, 180, 0); arc(-4, -72, 17, 0, -180); arc(2, 82, 23, 180, 0); p.append((25, -40))
    a = math.radians(TURN); return [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in p]


def drawn(points, width, dx=0.0, dy=0.0):
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    q = [((W / 2 + x + dx) * S, (H / 2 + y + dy) * S) for x, y in points]; r = width * S / 2
    d.line(q, fill=255, width=round(width * S), joint='curve')
    for x, y in q: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return im


def main(root):
    line = wire()
    out = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    shadow = drawn(line, 7, 5, 7).filter(ImageFilter.GaussianBlur(4 * S)).point([round(v * 0.62) for v in range(256)])
    def lay(mask, colour):
        nonlocal out
        flat = Image.new('RGBA', out.size, colour + (0,)); flat.putalpha(mask); out = Image.alpha_composite(out, flat)
    lay(shadow, (0, 0, 0)); lay(drawn(line, 8.6), (52, 53, 48)); lay(drawn(line, 7.0), (134, 136, 126))
    lay(ImageChops.multiply(drawn(line, 3.4, -0.9, -1.0), drawn(line, 7.0)).filter(ImageFilter.GaussianBlur(0.7 * S)), (233, 235, 226))
    lay(ImageChops.multiply(drawn(line, 1.2, -1.2, -1.3), drawn(line, 7.0)), (255, 255, 252))
    at = os.path.join(root, 'gfx/openhoi/restored'); os.makedirs(at, exist_ok=True)
    out.resize((W, H), Image.LANCZOS).save(os.path.join(at, 'clip.png'), optimize=True)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '.')
