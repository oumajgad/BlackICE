"""The mouse cursors of the themes "Military", "Cold War" and "Propaganda Poster", drawn from nothing but Military's dagger.

Each set is the original's thirteen by its names, in gfx/openhoi/cursors/<theme>/, which the theme names (`cursors`): the size, the
hot spot, the frames and the timing of the set in gfx/openhoi/cursors/, so that a state means the same under every theme.
Military: a commando dagger, out of a photograph, a compass while the game is busy. Cold War: a console's
lit pointer and marks, a radar's sweep. Propaganda Poster: an arrow cut from two printed papers, a turning gear.

Usage: python3 make_theme_cursors.py <BlackICE checkout>     (needs Pillow)
"""
import math
import os
import struct
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

K = 8                                              # drawn eight times as large, then brought down
SPEEDS = [8, 7, 6, 5, 4, 50, 5, 6, 7, 8, 9]        # the moves' own steps


def P(points):
    return [(x * K, y * K) for x, y in points]


class Art:
    """What the three have in common: the states, by the marks a theme draws in its own hand."""
    rim, good, bad, sea, plain = (12, 12, 14), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)
    width, rim_width = 1.7, 1

    def canvas(self):
        return Image.new("RGBA", (32 * K, 32 * K), (0, 0, 0, 0))

    def mark(self, img, draw, colour, alpha=1.0):
        """A mark over a rim, so that it is read on any ground."""
        layer = self.canvas()
        draw(ImageDraw.Draw(layer), self.rim + (255,))
        layer = layer.filter(ImageFilter.MaxFilter(int(K * self.rim_width) * 2 + 1))
        draw(ImageDraw.Draw(layer), colour + (255,))
        layer.putalpha(layer.getchannel("A").point(lambda a: int(a * alpha)))
        img.alpha_composite(layer)

    def lines(self, img, strokes, colour, alpha=1.0, width=None):
        w = int(K * (width or self.width))

        def draw(d, c):
            for s in strokes:
                d.line(P(s), fill=c, width=w, joint="curve")
                self.ends(d, s, w, c)
        self.mark(img, draw, colour, alpha)

    def ends(self, d, stroke, w, c):
        for x, y in (stroke[0], stroke[-1]):
            d.ellipse((x * K - w / 2, y * K - w / 2, x * K + w / 2, y * K + w / 2), fill=c)

    def cross(self, img, x, y, r, colour):
        self.lines(img, [[(x - r, y - r), (x + r, y + r)], [(x - r, y + r), (x + r, y - r)]], colour, width=self.width + 0.3)

    def ahead(self, img, shift, alpha, colour):
        self.lines(img, [[(17.6 + shift + i * 4.4, 20.6), (20.8 + shift + i * 4.4, 24.2), (17.6 + shift + i * 4.4, 27.8)] for i in (0, 1)], colour, alpha)

    def corners(self, img, x, y, half, arm, colour):
        self.lines(img, [[(x + a * (half - arm), y + b * half), (x + a * half, y + b * half), (x + a * half, y + b * (half - arm))]
                         for a in (-1, 1) for b in (-1, 1)], colour)

    def ring(self, img, x, y, r, colour, dot=True, ticks=False):
        w = int(K * self.width)

        def draw(d, c):
            d.ellipse(P([(x - r, y - r), (x + r, y + r)]), outline=c, width=w)
            if dot:
                d.ellipse(P([(x - 1, y - 1), (x + 1, y + 1)]), fill=c)
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if ticks else ():
                d.line(P([(x + a * r, y + b * r), (x + a * (r + 2.3), y + b * (r + 2.3))]), fill=c, width=w)
        self.mark(img, draw, colour)

    # what a theme draws anew where its hand is another
    def attack(self, img, t):
        self.ring(img, 23, 23.4, 3 + 1.4 * t, self.bad, ticks=True)

    def objective(self, img):
        self.ring(img, 23.4, 24, 3.6, self.bad)

    def explore(self, img):
        self.ring(img, 23.4, 24, 3.6, self.sea)

    def deploy(self, i, good):
        img = self.canvas()
        self.corners(img, 14, 14, 11 - 5 * i / 8, 3.4, self.good if good else self.bad)
        self.cross(img, 14, 14, 1.7, self.bad) if not good else self.ring(img, 14, 14, 1.2, self.good, dot=False)
        return self.down(img)

    def down(self, img):
        return img.resize((32, 32), Image.LANCZOS)

    def pointer(self, mark=None, dim=False):
        img = self.canvas()
        self.point(img, dim)
        if mark:
            mark(img)
        return self.down(img)

    def shadow(self, img, shape, by=(1.1, 1.3), blur=0.8, alpha=140):
        layer = self.canvas()
        ImageDraw.Draw(layer).polygon(P([(x + by[0], y + by[1]) for x, y in shape]), fill=(0, 0, 0, alpha))
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(K * blur)) if blur else layer)

    def cursors(self):
        ease = [min(1.0, i / 5) if i <= 5 else 1 - (i - 5) / 6 * 0.6 for i in range(11)]
        # file: its frames, its hot spot, sixtieths of a second a frame, its steps' own
        return {
            "normal.cur": ([self.pointer()], (1, 1), None, None),
            "selected.cur": ([self.pointer(lambda im: self.corners(im, 23.4, 24, 3.4, 1.9, self.bad))], (1, 1), None, None),
            "cant_move.cur": ([self.pointer(lambda im: self.cross(im, 23.4, 24, 3.2, self.bad))], (1, 1), None, None),
            "embark.cur": ([self.pointer(lambda im: self.ahead(im, 0, 1, self.sea))], (1, 1), None, None),
            "exploration.cur": ([self.pointer(self.explore)], (1, 1), None, None),
            "objective.cur": ([self.pointer(self.objective)], (1, 1), None, None),
            "deploy_not_valid.cur": ([self.deploy(8, False)], (14, 14), None, None),
            "no_move.ani": ([self.pointer(dim=True)], (1, 1), 10, None),
            "busy.ani": ([self.busy(i, 12) for i in range(12)], (16, 16), 5, None),
            "dragselect.ani": ([self.pointer(lambda im, h=2 + i * 0.6: self.corners(im, 23.4, 24, h, h * 0.55, self.plain)) for i in range(7)], (1, 1), 8, None),
            "friendly_move.ani": ([self.pointer(lambda im, t=t: self.ahead(im, -1.6 + 2.4 * t, 0.4 + 0.6 * t, self.good)) for t in ease], (1, 1), 8, SPEEDS),
            "attack_move.ani": ([self.pointer(lambda im, t=t: self.attack(im, t)) for t in ease], (1, 1), 8, SPEEDS),
            "deploy_valid.ani": ([self.deploy(i, True) for i in range(9)], (14, 14), 7, None),
        }


class Military(Art):
    """A commando dagger, its point the hot spot, out of a photograph (dagger.png: cut out, stood upright, its grip made brown); a brass compass while busy."""
    rim, good, bad, sea, plain = (24, 20, 10), (150, 196, 92), (228, 70, 44), (108, 172, 214), (246, 236, 204)
    LENGTH, LEAN, WIDER, LAMP = 33, 27, 1.55, 0.25   # in the cursor's pixels; degrees off the upright; how much broader than true, or it were a line; how strong the lamp from the left

    def __init__(self):
        cut = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagger.png")).convert("RGBA")
        k = (cut.height - 6) / (self.LENGTH * K)
        s, c = math.sin(math.radians(self.LEAN)), math.cos(math.radians(self.LEAN))
        # a point of the canvas, from the hot spot: along the dagger and across it
        across, along = (c * k / self.WIDER, -s * k / self.WIDER), (s * k, c * k)
        size = (32 * K, 32 * K)
        way = across + (cut.width / 2 - K * sum(across),) + along + (-K * sum(along),)
        self.mask = cut.getchannel("A").transform(size, Image.AFFINE, way, Image.BICUBIC)
        body = cut.convert("RGB").filter(ImageFilter.GaussianBlur(k * 0.6)).transform(size, Image.AFFINE, way, Image.BICUBIC)
        lamp = Image.new("L", size)
        lamp.putdata([int(128 - 127 * max(-1, min(1, ((x - K) * c - (y - K) * s) / (4.5 * K))) * self.LAMP) for y in range(size[1]) for x in range(size[0])])
        self.body = ImageChops.overlay(body, Image.merge("RGB", (lamp, lamp, lamp)))

    def pointer(self, mark=None, dim=False):
        rim = self.mask.filter(ImageFilter.MaxFilter(int(K * 0.95) * 2 + 1))
        fallen = Image.new("L", rim.size)
        fallen.paste(rim, (int(1.1 * K), int(1.3 * K)))
        img = self.canvas()
        for colour, alpha in (((0, 0, 0), fallen.filter(ImageFilter.GaussianBlur(K * 0.8)).point(lambda a: a // 2)), ((16, 13, 8), rim)):
            layer = Image.new("RGBA", img.size, colour + (255,))
            layer.putalpha(alpha)
            img.alpha_composite(layer)
        body = self.body.convert("RGBA")
        body.putalpha(self.mask)
        img.alpha_composite(body)
        small = self.down(img)
        alpha, rgb = small.getchannel("A"), small.convert("RGB").filter(ImageFilter.UnsharpMask(0.8, 110, 0))
        if dim:
            rgb = ImageEnhance.Brightness(Image.blend(rgb.convert("L").convert("RGB"), rgb, 0.25)).enhance(0.62)
            alpha = alpha.point(lambda a: int(a * 0.85))
        small = rgb.convert("RGBA")
        small.putalpha(alpha)
        if mark:
            img = self.canvas()
            mark(img)
            small.alpha_composite(self.down(img))
        return small

    def busy(self, i, n):
        img = self.canvas()
        d = ImageDraw.Draw(img)
        for r, c in ((13.4, self.rim), (12.4, (184, 146, 63)), (10.6, self.rim), (9.9, (226, 214, 176))):
            d.ellipse(P([(16 - r, 16 - r), (16 + r, 16 + r)]), fill=c + (255,))
        for a in range(8):
            x, y = math.sin(a * math.pi / 4), -math.cos(a * math.pi / 4)
            d.line(P([(16 + x * 9.2, 16 + y * 9.2), (16 + x * (6.9 if a % 2 == 0 else 8), 16 + y * (6.9 if a % 2 == 0 else 8))]), fill=(70, 58, 32, 255), width=K)
        turn = i * 2 * math.pi / n
        x, y = math.sin(turn), -math.cos(turn)
        for s, c in ((1, (200, 38, 24)), (-1, (40, 40, 36))):
            d.polygon(P([(16 + x * 8 * s, 16 + y * 8 * s), (16 - y * 2.1, 16 + x * 2.1), (16 + y * 2.1, 16 - x * 2.1)]), fill=c + (255,))
        d.ellipse(P([(15, 15), (17, 17)]), fill=(184, 146, 63, 255))
        return self.down(img)


class ColdWar(Art):
    """A console's pointer: a lit line round dark glass, square-cut marks in the tubes' colours."""
    rim, good, bad, sea, plain = (3, 16, 16), (120, 240, 190), (255, 96, 58), (120, 206, 255), (214, 240, 228)
    width = 1.5
    ARROW = [(1, 1), (1, 20.6), (6.2, 16), (16.2, 16)]

    def ends(self, d, stroke, w, c):
        for x, y in (stroke[0], stroke[-1]):
            d.rectangle((x * K - w / 2, y * K - w / 2, x * K + w / 2, y * K + w / 2), fill=c)

    def point(self, img, dim):
        lit = (112, 136, 130) if dim else (150, 250, 208)
        glow = self.canvas()
        ImageDraw.Draw(glow).polygon(P(self.ARROW), fill=(0, 10, 10, 255))
        img.alpha_composite(glow.filter(ImageFilter.MaxFilter(K + 1)).filter(ImageFilter.GaussianBlur(K * 0.5)))
        d = ImageDraw.Draw(img)
        d.polygon(P(self.ARROW), fill=lit + (255,))
        d.polygon(P([(2.6, 4.7), (2.6, 17.1), (5.6, 14.4), (12.3, 14.4)]), fill=((22, 38, 38) if dim else (8, 52, 50)) + (255,))
        d.rectangle(P([(3.8, 11), (5.4, 12.6)]), fill=(lit if dim else (255, 183, 74)) + (255,))

    def attack(self, img, t):
        self.corners(img, 23, 23.4, 3.2 + 1.5 * t, 1.8, self.bad)
        self.lines(img, [[(22.6, 23.4), (23.4, 23.4)]], self.bad)

    def objective(self, img):
        self.lines(img, [[(23.4, 19.8), (27.4, 24), (23.4, 28.2), (19.4, 24), (23.4, 19.8)]], (255, 183, 74))

    def explore(self, img):
        self.lines(img, [[(23.4, 19.8), (27.4, 24), (23.4, 28.2), (19.4, 24), (23.4, 19.8)]], self.sea)

    def busy(self, i, n):
        img = self.canvas()
        d = ImageDraw.Draw(img)
        d.ellipse(P([(2.6, 2.6), (29.4, 29.4)]), fill=(3, 16, 16, 255))
        d.ellipse(P([(4, 4), (28, 28)]), fill=(8, 44, 42, 255), outline=(143, 208, 186, 255), width=int(K * 1.3))
        d.ellipse(P([(10.4, 10.4), (21.6, 21.6)]), outline=(52, 112, 100, 255), width=int(K * 0.7))
        for k in range(9):                           # the sweep, its tail fading behind it
            a = i * 360 / n - 90 - k * 11
            d.pieslice(P([(5.4, 5.4), (26.6, 26.6)]), a - 11.5, a, fill=tuple(int(g + (l - g) * (1 - k / 9) ** 1.4) for g, l in zip((8, 44, 42), (128, 245, 196))) + (255,))
        d.rectangle(P([(20, 9.5), (21.9, 11.4)]), fill=(255, 183, 74, 255))
        d.rectangle(P([(15.2, 15.2), (16.8, 16.8)]), fill=(214, 250, 236, 255))
        return self.down(img)


class Poster(Art):
    """An arrow cut from two printed papers, folded down its middle, a hard ink shadow beside it."""
    rim, good, bad, sea, plain = (24, 43, 80), (140, 200, 112), (206, 58, 32), (92, 148, 206), (246, 234, 202)
    width, rim_width = 2.0, 0.9
    ARROW = [(1, 1), (1.6, 20.8), (6.7, 17.2), (11.2, 26), (15.6, 23.6), (11.1, 15.2), (17.2, 13)]

    def ends(self, d, stroke, w, c):                 # cut, not drawn: no round ends
        pass

    def point(self, img, dim):
        self.shadow(img, self.ARROW, by=(1.7, 1.7), blur=0, alpha=170)
        d = ImageDraw.Draw(img)
        d.polygon(P(self.ARROW), fill=self.rim + (255,))
        cream, red, deep = ((206, 200, 184), (150, 142, 132), (124, 118, 112)) if dim else ((247, 236, 206), (208, 58, 32), (150, 34, 18))
        d.polygon(P([(1.9, 3), (2.4, 19), (7.1, 15.6), (11.7, 24.6), (14.2, 23.2), (9.6, 14.6), (15, 12.7)]), fill=cream + (255,))
        d.polygon(P([(3, 5.4), (3.4, 16.8), (6.6, 14.5), (7.6, 12.7)]), fill=red + (255,))
        d.polygon(P([(3, 5.4), (7.6, 12.7), (8.1, 13.9), (12.2, 12.3)]), fill=deep + (255,))

    def attack(self, img, t):                        # a burst, as the posters print one
        r, n = 4.2 + 1.6 * t, 8
        star = [(23 + math.sin(math.pi * k / n) * (r if k % 2 == 0 else r * 0.52), 23.4 - math.cos(math.pi * k / n) * (r if k % 2 == 0 else r * 0.52)) for k in range(2 * n)]
        self.mark(img, lambda d, c: d.polygon(P(star), fill=c), self.bad)
        ImageDraw.Draw(img).ellipse(P([(21.9, 22.3), (24.1, 24.5)]), fill=(247, 236, 206, 255))

    def objective(self, img):                        # a small flag
        self.mark(img, lambda d, c: d.polygon(P([(20.6, 19.4), (28.2, 21.9), (20.6, 24.4)]), fill=c), self.bad)
        self.lines(img, [[(20.2, 19), (20.2, 29)]], self.plain, width=1.4)

    def busy(self, i, n):
        """A gear going round: eight teeth, one tooth on in the twelve frames, and a hand that goes the whole way."""
        img = self.canvas()

        def gear(d, c, grow=0.0):
            for k in range(8):
                a = 2 * math.pi * (k + i / n) / 8
                x, y = math.sin(a), -math.cos(a)
                w0, w1 = 2.9 + grow, 2.1 + grow
                d.polygon(P([(16 + x * 7 - y * w0, 16 + y * 7 + x * w0), (16 + x * (12 + grow) - y * w1, 16 + y * (12 + grow) + x * w1),
                             (16 + x * (12 + grow) + y * w1, 16 + y * (12 + grow) - x * w1), (16 + x * 7 + y * w0, 16 + y * 7 - x * w0)]), fill=c)
            d.ellipse(P([(16 - 9.2 - grow, 16 - 9.2 - grow), (16 + 9.2 + grow, 16 + 9.2 + grow)]), fill=c)
        d = ImageDraw.Draw(img)
        gear(d, self.rim + (255,), 1.3)
        gear(d, (208, 58, 32, 255))
        d.ellipse(P([(9.8, 9.8), (22.2, 22.2)]), fill=(247, 236, 206, 255))
        a = 2 * math.pi * i / n
        x, y = math.sin(a), -math.cos(a)
        d.polygon(P([(16 + x * 5.6, 16 + y * 5.6), (16 - y * 1.7 - x * 1.6, 16 + x * 1.7 - y * 1.6), (16 + y * 1.7 - x * 1.6, 16 - x * 1.7 - y * 1.6)]), fill=self.rim + (255,))
        return self.down(img)


def cur(img, hot):
    """One 32-bit picture as a cursor file holds it: its rows bottom up, then its mask."""
    w, h = img.size
    rgba = img.tobytes()
    pixels, mask = bytearray(), bytearray()
    for y in range(h - 1, -1, -1):
        bits = bytearray((w + 31) // 32 * 4)
        for x in range(w):
            r, g, b, a = rgba[(y * w + x) * 4:(y * w + x) * 4 + 4]
            pixels += bytes((b, g, r, a))
            if a == 0:
                bits[x // 8] |= 0x80 >> (x % 8)
        mask += bits
    body = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, w * h * 4, 0, 0, 0, 0) + bytes(pixels + mask)
    return struct.pack("<HHH", 0, 2, 1) + struct.pack("<BBBBHHII", w, h, 0, 0, hot[0], hot[1], len(body), 22) + body


def chunk(name, body):
    return name + struct.pack("<I", len(body)) + body + (b"\0" if len(body) & 1 else b"")


def ani(frames, hot, jiffies, steps):
    body = b"ACON" + chunk(b"anih", struct.pack("<9I", 36, len(frames), len(steps or frames), 32, 32, 32, 1, jiffies, 1))
    if steps:
        body += chunk(b"rate", struct.pack("<%dI" % len(steps), *steps))
    body += chunk(b"LIST", b"fram" + b"".join(chunk(b"icon", cur(frame, hot)) for frame in frames))
    return b"RIFF" + struct.pack("<I", len(body)) + body


def main():
    for theme, art in (("military", Military()), ("cold_war", ColdWar()), ("poster", Poster())):
        folder = os.path.join(sys.argv[1], "gfx", "openhoi", "cursors", theme)
        os.makedirs(folder, exist_ok=True)
        for name, (frames, hot, jiffies, steps) in art.cursors().items():
            with open(os.path.join(folder, name), "wb") as file:
                file.write(cur(frames[0], hot) if jiffies is None else ani(frames, hot, jiffies, steps))


if __name__ == "__main__":
    main()
