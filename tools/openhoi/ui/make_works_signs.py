#!/usr/bin/env python3
"""make_works_signs.py <the mod's folder> : the small signs of the technology screen in the theme "Classic" (interface/openhoi/ui/restored_works_technology.ui): the heads of the tree's
arrows and the arrow from what a technology asks for to what it gives. White on nothing, tinted where they are drawn; gfx/openhoi/signs/works/. Needs Pillow."""
import os, sys
from PIL import Image, ImageDraw

S = 8


def main(root):
    at = os.path.join(root, 'gfx/openhoi/signs/works'); os.makedirs(at, exist_ok=True)
    def save(name, w, h, points):
        im = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(im).polygon([(x * S, y * S) for x, y in points], fill=255)
        im = im.resize((w, h), Image.LANCZOS); out = Image.new('RGBA', im.size, (255, 255, 255, 0)); out.putalpha(im); return out, os.path.join(at, name + '.png')
    down, path = save('down', 40, 28, [(0, 0), (40, 0), (20, 28)])
    down.save(path, optimize=True)
    for name, turn in (('up', Image.ROTATE_180), ('right', Image.ROTATE_90), ('left', Image.ROTATE_270)):
        down.transpose(turn).save(os.path.join(at, name + '.png'), optimize=True)
    way, path = save('way', 48, 40, [(0, 12), (24, 12), (24, 0), (48, 20), (24, 40), (24, 28), (0, 28)])
    way.save(path, optimize=True)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '.')
