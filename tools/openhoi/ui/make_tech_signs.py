"""The signs of the Technology screen that OpenHOI3's interface language draws (interface/openhoi/ui/technology.ui): BlackICE's
own figures from its folder buttons (gfx/interface/technologies/*/tech_btn_*.dds), cut out of them, smoothed and brought to the
size they are shown at, those too small for it drawn here - masks, a shape in the red channel over nothing, that a style tints (OpenHOI3's
docs/mechanics/uilanguage.md, section 8.5) - and the arrow heads of the trees. Made by this script alone.

Usage: python make_tech_signs.py <BlackICE checkout>      (needs Pillow)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

# A folder: its button's picture.
FOLDERS = {
    'nation': 'nation/tech_btn_nation', 'industry': 'nation/tech_btn_industry', 'theory': 'nation/tech_btn_theory',
    'construction': 'nation/tech_btn_construction', 'secretweapon': 'nation/tech_btn_secret', 'special': 'nation/tech_btn_special',
    'infantry': 'land/tech_btn_inf', 'artillery': 'land/tech_btn_artillery', 'armour': 'land/tech_btn_armour',
    'special_forces': 'land/tech_btn_sf', 'antitank': 'land/tech_btn_antitank', 'armourII': 'land/tech_btn_armourII',
    'aircraft': 'air/tech_btn_airair', 'armament': 'air/tech_btn_airgrnd', 'payload': 'air/tech_btn_navalair',
    'aircraftsystems': 'air/tech_btn_aircraftsystems', 'avionics': 'air/tech_btn_avionics', 'jet': 'air/tech_btn_jet',
    'submarine': 'naval/tech_btn_submarine', 'smallship': 'naval/tech_btn_escorts', 'transports': 'naval/tech_btn_transports',
    'cruiser': 'naval/tech_btn_cruiser', 'capitalship': 'naval/tech_btn_capital', 'capitalship_II': 'naval/tech_btn_capital_II',
    'carrier': 'naval/tech_btn_carrier', 'blitzkrieg': 'doctrine/tech_btn_strategic_BK', 'deep_battle': 'doctrine/tech_btn_strategic_DB',
    'grand_battle_plan': 'doctrine/tech_btn_strategic_GB', 'superior_firepower': 'doctrine/tech_btn_strategic_SF',
    'naval_doctrine': 'doctrine/tech_btn_naval', 'air_doctrine': 'doctrine/tech_btn_air', 'land_doctrine': 'doctrine/tech_btn_land',
    'unit_training': 'doctrine/tech_btn_unit_training', 'command_structure': 'coc/tech_btn_cmd_structure',
    'division_increase': 'land/tech_btn_div_inc', 'division_decrease': 'land/tech_btn_div_decr',
}
HIGH, WIDE = 56, 112                    # the most a sign may be: shown at half that and more
UP = 16                                 # how many times larger the outline is smoothed at


def figure(path):
    """The dark figure over the button's words, as its own outline: the ground's tone taken off, enlarged, smoothed, cut again."""
    sheet = Image.open(path).convert('L')
    one = sheet.crop((0, 0, sheet.width // 2, sheet.height))
    foot = 24 if one.height > 32 else 18
    part = one.crop((3, 3, one.width - 3, foot))
    big = part.resize((part.width * UP, part.height * UP), Image.BICUBIC).filter(ImageFilter.GaussianBlur(UP * 0.42))
    cut = 58
    dark = big.point(lambda v: 255 if v < cut else 0).filter(ImageFilter.GaussianBlur(UP * 0.3)).point(lambda v: 255 if v > 118 else 0)
    box = dark.getbbox()
    return dark.crop(box) if box else dark


def draw(size, shapes):
    """A sign the buttons' small pictures have not enough of: drawn here, from strokes, discs, rings and shapes."""
    k = 8
    big = Image.new('L', (size[0] * k, size[1] * k), 0)
    d = ImageDraw.Draw(big)

    def at(points):
        return [(x * k, y * k) for x, y in points]
    for shape in shapes:
        kind, ink = shape[0], 0 if shape[-1] == 'cut' else 255
        if kind == 'fill':
            d.polygon(at(shape[1]), fill=ink)
        elif kind == 'line':
            w = shape[2] * k
            d.line(at(shape[1]), fill=ink, width=round(w), joint='curve')
            for x, y in at((shape[1][0], shape[1][-1])):
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=ink)
        elif kind == 'disc':
            (x, y), r = shape[1], shape[2]
            d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=ink)
        elif kind == 'ring':
            (x, y), r = shape[1], shape[2]
            d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], outline=ink, width=round(shape[3] * k))
        elif kind == 'arc':
            (x, y), r = shape[1], shape[2]
            d.arc([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], shape[4], shape[5], fill=ink, width=round(shape[3] * k))
        elif kind == 'sign':                                # one of the figures, so large, there
            (x, y), mask, wide = shape[1], shape[2], shape[3]
            part = mask.resize((round(wide * k), round(wide * k * mask.height / mask.width)), Image.LANCZOS)
            big.paste(ink, (round(x * k), round(y * k)), part)
    return big


def arrow(x, y, length, w):
    """An arrow to the right, its point `length` from its foot."""
    h = w * 2.6
    return [('line', [(x, y), (x + length - h, y)], w), ('fill', [(x + length - h, y - h), (x + length, y), (x + length - h, y + h)])]


def star(x, y, r, inner, points, turn=-90):
    import math
    out = []
    for i in range(points * 2):
        a = math.radians(turn + i * 180 / points)
        q = r if i % 2 == 0 else r * inner
        out.append((x + q * math.cos(a), y + q * math.sin(a)))
    return out


def cross_hair(x, y, r):
    return [('disc', (x, y), r + 3.5, 'cut'), ('ring', (x, y), r, 2.2), ('line', [(x - r - 3, y), (x + r + 3, y)], 1.8), ('line', [(x, y - r - 3), (x, y + r + 3)], 1.8)]


def drawn(figures):
    """The signs drawn here, and those put together of two."""
    tank, gun, ship = figures['armour'], figures['artillery'], figures['capitalship']
    pins = [('line', [(a, 5), (a, 51)], 3) for a in (18, 28, 38)] + [('line', [(5, a), (51, a)], 3) for a in (18, 28, 38)]
    return {
        'naval_doctrine': draw((46, 56), [('ring', (23, 8), 6, 3.6), ('line', [(23, 14), (23, 50)], 4.6), ('line', [(13, 20), (33, 20)], 4.2),
            ('arc', (23, 32), 20, 4.6, 12, 168), ('fill', [(0, 38), (3, 27), (12, 35)]), ('fill', [(46, 38), (43, 27), (34, 35)])]),
        'construction': draw((62, 56), [('line', [(14, 6), (14, 54)], 3), ('line', [(22, 6), (22, 54)], 3), ('line', [(4, 12), (59, 12)], 3.4),
            ('line', [(18, 2), (59, 12)], 2), ('line', [(18, 2), (4, 12)], 2)] + [('line', [(14, y), (22, y + 8)], 2) for y in range(14, 46, 8)]
            + [('line', [(5, 54), (31, 54)], 3.4), ('line', [(50, 12), (50, 28)], 1.8), ('fill', [(42, 29), (58, 29), (58, 41), (42, 41)]), ('fill', [(2, 12), (10, 12), (10, 21), (2, 21)])]),
        'theory': draw((56, 56), pins + [('fill', [(10, 10), (46, 10), (46, 46), (10, 46)]), ('fill', [(17, 17), (39, 17), (39, 39), (17, 39)], 'cut'),
            ('fill', [(21, 21), (35, 21), (35, 35), (21, 35)])]),
        'secretweapon': draw((40, 56), [('fill', [(20, 0), (27, 12), (28.5, 26), (27, 42), (13, 42), (11.5, 26), (13, 12)]), ('fill', [(13, 30), (3, 46), (3, 53), (14, 44)]),
            ('fill', [(27, 30), (37, 46), (37, 53), (26, 44)]), ('fill', [(16, 45), (24, 45), (20, 56)]), ('disc', (20, 20), 3.2, 'cut')]),
        'blitzkrieg': draw((112, 50), [('sign', (0, 14), tank, 66)] + arrow(70, 32, 42, 7) + [('fill', [(86, 0), (74, 17), (82, 17), (78, 27), (93, 11), (84, 11)])]),
        'deep_battle': draw((100, 56), [('line', [(4 + 30 * i, 8), (24 + 30 * i, 28), (4 + 30 * i, 48)], 8) for i in range(3)]
            + [('line', [(90, 6), (90, 50)], 5)]),
        'grand_battle_plan': draw((108, 56), arrow(2, 9, 66, 5) + arrow(2, 28, 78, 5) + arrow(2, 47, 66, 5) + [('arc', (62, 28), 40, 5, -42, 42)]),
        'superior_firepower': draw((60, 56), [('fill', star(30, 28, 28, 0.52, 9)), ('fill', star(30, 28, 11, 0.5, 9), 'cut')]),
        'land_doctrine': draw((84, 56), [('ring', (12, 43), 8, 4), ('arc', (32, 43), 12, 3.6, 180, 300), ('arc', (47, 20), 15, 3.6, 0, 115),
            ('line', [(62, 20), (62, 15)], 3.6), ('fill', [(53, 17), (71, 17), (62, 4)]), ('line', [(66, 34), (80, 48)], 4), ('line', [(80, 34), (66, 48)], 4)]),
        'unit_training': draw((48, 56), [('fill', [(8, 0), (20, 0), (28, 20), (18, 24)]), ('fill', [(40, 0), (28, 0), (20, 20), (30, 24)]), ('disc', (24, 37), 19),
            ('disc', (24, 37), 15.4, 'cut'), ('fill', star(24, 37.5, 14, 0.42, 5))]),
        'antitank': draw((112, 50), [('sign', (0, 14), gun, 92)] + cross_hair(92, 16, 12)),
        'armourII': draw((112, 54), [('sign', (0, 6), tank, 96)] + cross_hair(94, 18, 12)),
        'capitalship_II': draw((112, 44), [('sign', (14, 0), ship, 90), ('fill', [(0, 20), (112, 20), (112, 23), (0, 23)], 'cut'), ('sign', (0, 21), ship, 112)]),
    }


def save(mask, size, path):
    small = mask.resize(size, Image.LANCZOS)
    out = Image.new('RGBA', size, (255, 0, 0, 0))
    out.putalpha(small)
    out.save(path)


def head(size, points, path):
    k = 8
    big = Image.new('L', (size[0] * k, size[1] * k), 0)
    ImageDraw.Draw(big).polygon([(x * k, y * k) for x, y in points], fill=255)
    save(big, size, path)


def main(root):
    to = os.path.join(root, 'gfx', 'openhoi', 'signs', 'tech')
    os.makedirs(to, exist_ok=True)
    figures = {name: figure(os.path.join(root, 'gfx', 'interface', 'technologies', source + '.dds')) for name, source in FOLDERS.items()}
    figures.update(drawn(figures))
    for name, mask in figures.items():
        k = min(HIGH / mask.height, WIDE / mask.width)
        save(mask, (max(1, round(mask.width * k)), max(1, round(mask.height * k))), os.path.join(to, name + '.png'))
    # A card's own, small: it may be researched, it is on hold, it waits for leadership, it is ahead of its time.
    save(draw((22, 22), [('fill', [(9, 0), (13, 0), (13, 22), (9, 22)]), ('fill', [(0, 9), (22, 9), (22, 13), (0, 13)])]), (22, 22), os.path.join(to, 'add.png'))
    save(draw((18, 22), [('fill', [(0, 0), (6, 0), (6, 22), (0, 22)]), ('fill', [(12, 0), (18, 0), (18, 22), (12, 22)])]), (18, 22), os.path.join(to, 'held.png'))
    save(draw((22, 28), [('fill', [(2, 0), (20, 0), (20, 3.4), (2, 3.4)]), ('fill', [(2, 24.6), (20, 24.6), (20, 28), (2, 28)]), ('fill', [(4, 4), (18, 4), (12.2, 14), (18, 24), (4, 24), (9.8, 14)]),
        ('fill', [(7.2, 5.6), (14.8, 5.6), (13, 8.8), (9, 8.8)], 'cut')]), (22, 28), os.path.join(to, 'waits.png'))
    save(draw((26, 26), [('ring', (13, 13), 12.6, 3), ('line', [(13, 6.6), (13, 13.4)], 2.8), ('line', [(13, 13.4), (18, 16)], 2.8)]), (26, 26), os.path.join(to, 'early.png'))
    head((12, 8), [(0, 0), (12, 0), (6, 8)], os.path.join(to, 'to_down.png'))
    head((8, 12), [(0, 0), (8, 6), (0, 12)], os.path.join(to, 'to_right.png'))
    head((8, 12), [(8, 0), (0, 6), (8, 12)], os.path.join(to, 'to_left.png'))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
