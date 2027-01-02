"""The technology screen's trees for the theme "Classic", as the original has them: every technology at its place in interface/country_technology.gui, and the frames,
lines, arrows and headings of its old pictures drawn - numbers in restored_trees.txt beside this script, not the pictures - so that they are sharp at every size.

Usage: python make_restored_trees.py <BlackICE checkout>
       writes interface/openhoi/ui/restored_works_trees.ui and localisation/openhoi/restored_works_trees.csv, and tells what stands outside its folder's window.
"""
import glob
import os
import re
import sys

UI, CSV = 'interface/openhoi/ui/restored_works_trees.ui', 'localisation/openhoi/restored_works_trees.csv'
# The tree's part of the page, and where the original's own window for the entries stood on it with what an entry's plate is off its corner.
LEFT, TOP, WIDE, HIGH = 234, 60, 790, 518
ENTRY = (-45 + 2, 4 - 4)


def u(n):
    return '"%g * @size.u"' % n if n else '0'


def trees(path):
    out, cur = {}, None
    for line in open(path, encoding='cp1252'):
        words = line.split()
        if not words or words[0].startswith('#'):
            continue
        if words[0] == '==':
            cur = out[words[1]] = dict(x=int(words[2]), y=int(words[3]), parts=[])
        else:
            cur['parts'].append(words)
    return out


def places(root):
    text = re.sub(r'#[^\n]*', '', open(os.path.join(root, 'interface', 'country_technology.gui'), encoding='cp1252').read())
    return {m[1].lower(): (int(m[2]), int(m[3])) for m in
            re.finditer(r'name\s*=\s*"?([\w\-]+)_position"?\s*position\s*=\s*\{\s*x\s*=\s*(-?\d+)\s*y\s*=\s*(-?\d+)', text)}


def folders(root):
    """The technologies of each folder, in the files' order."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, 'technologies', '*.txt'))):
        text, depth, name = re.sub(r'#[^\n]*', '', open(path, encoding='cp1252', errors='replace').read()), 0, ''
        for m in re.finditer(r'([\w\-]+)\s*=\s*(\{|"?[\w\-.]+"?)|\}', text):
            if m[0] == '}':
                depth -= 1
                continue
            if depth == 1 and m[1].lower() == 'folder':
                out.setdefault(m[2].strip('"').replace('_folder', ''), []).append(name)
            if m[2] == '{':
                if depth == 0:
                    name = m[1]
                depth += 1
    return out


COLOURS = ('black', 'red', 'yellow', 'dark')


def inks(tree):
    """The tree's frames, lines and arrow heads with their colours, put right: the old pictures are read to a pixel or two, so an end that stops short of the line it belongs to is
    taken to it, a frame read twice is one, and a head that stands alone gets its stem."""
    frames, lines, heads = [], [], []
    for w in tree['parts']:
        colour = w[-1] if w[-1] in COLOURS else ''
        n = [int(v) for v in w[1:] if re.fullmatch(r'-?\d+', v)]
        if w[0] == 'frame':
            if n[2] - n[0] <= 4:
                lines.append(['v', colour, n[0], n[1], n[3]])
            elif n[3] - n[1] <= 4:
                lines.append(['h', colour, n[1], n[0], n[2]])
            elif not any(c == colour and sum(abs(a - b) for a, b in zip(f, n)) <= 7 for c, f in frames):
                frames.append((colour, n))
        elif w[0] == 'line':
            lines.append(['h', colour, n[2], n[0], n[1]] if w[1] == 'h' else ['v', colour, n[0], n[1], n[2]])
        elif w[0] == 'arrow':
            heads.append((w[1], colour, n[0], n[1]))
    sides = [('v', c, x, f[1], f[3] - 2) for c, f in frames if c != 'dark' for x in (f[0], f[2] - 2)] + [('h', c, y, f[0], f[2] - 2) for c, f in frames if c != 'dark' for y in (f[1], f[3] - 2)]
    # Two lines beside each other, no wider apart than a line, are one.
    for i, a in enumerate(lines):
        for b in lines[:i]:
            if a[0] == b[0] and a[1] == b[1] and abs(a[2] - b[2]) <= 5 and min(a[4], b[4]) - max(a[3], b[3]) > -8:
                a[2] = b[2]
    for i, a in enumerate(lines):
        for at in (3, 4):
            if any((w in ('left', 'right')) == (a[0] == 'h') and abs((x if a[0] == 'h' else y) - a[at]) <= min(9, abs((x if a[0] == 'h' else y) - a[7 - at])) and abs((y if a[0] == 'h' else x) - a[2]) <= 4 for w, c, x, y in heads):
                continue                     # there it has its head
            near = [o[2] for j, o in enumerate(lines) if j != i and o[0] != a[0] and abs(o[2] - a[at]) <= 9 and o[3] - 9 <= a[2] <= o[4] + 9]
            near += [o[2] for o in sides if o[0] != a[0] and abs(o[2] - a[at]) <= 9 and o[3] - 4 <= a[2] <= o[4] + 4]
            if near:
                a[at] = min(near, key=lambda v: abs(v - a[at]))
    # A head without a line behind it: from the nearest line or frame there, else a short one.
    for way, colour, x, y in heads:
        kind, tail, across, back = ('h', x, y, way == 'right') if way in ('left', 'right') else ('v', y, x, way == 'down')
        if any(k == kind and abs(a - across) <= 4 and e - s >= 3 and s - 9 <= tail <= e + 9 for k, c, a, s, e in lines):
            continue
        found = [a for k, c, a, s, e in lines + sides if k != kind and s - 3 <= across <= e + 3 and 4 <= (tail - a if back else a - tail) <= 60]
        far = (max(found) if back else min(found)) if found else tail - 12 if back else tail + 12
        lines.append([kind, colour, across, far, tail - 4] if back else [kind, colour, across, tail + 4, far])
    return frames, lines, heads


def window(name, tree, techs, at, csv):
    x0, y0 = tree['x'] - LEFT, tree['y'] - TOP
    over, frames, heads, words = [], [], [], []
    found, lines, arrows = inks(tree)
    for colour, n in found:
        frames.append((colour, 'rule = { over = yes style = wk_frame%s left = %s top = %s width = %s height = %s hit = none }' % ('_' + colour if colour else '', u(x0 + n[0]), u(y0 + n[1]), u(n[2] - n[0]), u(n[3] - n[1]))))
    for kind, colour, a, s, e in lines:
        # As far as the outer edge of the line it ends at, so that a corner is whole.
        box = (s, a, e - s + 2, 2) if kind == 'h' else (a, s, 2, e - s + 2)
        over.append(('_' + colour if colour else '', 'left = %s top = %s width = %s height = %s' % (u(x0 + box[0]), u(y0 + box[1]), u(box[2]), u(box[3]))))
    for way, colour, x, y in arrows:
        box = {'down': (x - 4, y - 5, 10, 7), 'up': (x - 4, y - 1, 10, 7), 'right': (x - 5, y - 4, 7, 10), 'left': (x - 1, y - 4, 7, 10)}[way]
        heads.append('rule = { over = yes style = wk_arrow_%s%s left = %s top = %s width = %s height = %s hit = none }' % ((way, '_' + colour if colour else '') + tuple(map(u, (x0 + box[0], y0 + box[1], box[2], box[3])))))
    for w in tree['parts']:
        if w[0] == 'head':
            key = 'OPENHOI_WK_TREE_%s_%d' % (name, len(words) + 1)
            csv.append('%s;%s;;;;;;;;;;;;;x' % (key, ' '.join(w[3:])))
            words.append('label = { over = yes style = wk_tree_head text = "%s" left = %s top = %s hit = none }' % (key, u(x0 + int(w[1])), u(y0 + int(w[2]) - 3)))
    out = ['window = {', '\tname = "openhoi_techtree_%s_folder"  theme = restored' % name, '\twidth = %s  height = %s' % (u(WIDE), u(HIGH)), '\tfree = { width = fill  height = fill  hit = none']
    out += ['\t\t' + f for colour, f in frames if colour == 'dark']
    out += ['\t\trule = { over = yes style = wk_line_under %s hit = none }' % box for colour, box in over]
    out += ['\t\t' + f for colour, f in frames if colour != 'dark']
    out += ['\t\trule = { over = yes style = wk_line%s %s hit = none }' % line for line in over]
    out += ['\t\t' + part for part in heads + words]
    lost = []
    for tech in techs:
        if tech.lower() not in at:
            lost.append(tech)
            continue
        x, y = at[tech.lower()]
        x, y = x + ENTRY[0] - LEFT, y + ENTRY[1] - TOP
        wide = 200
        if name == 'special':                # four columns side by side, a little too wide for the plate: they ran over the research at its right
            x, wide = 2 + round((x - 3) / 200) * 196, 196
        if not (0 <= x <= WIDE - wide and 0 <= y <= HIGH - 36):
            print('%s: %s stands at %d,%d, outside' % (name, tech, x, y))
        out.append('\t\tplace = { over = yes name = "%s_position" as = stack left = %s top = %s item = { width = fill height = fill } width = %s height = %s }' % (tech, u(x), u(y), u(wide), u(36)))
    if lost:
        print('%s: no place for %s' % (name, ', '.join(lost)))
    out += ['\t\tplace = { over = yes name = "openhoi_tech_others" as = column left = 0 bottom = 0 width = %s item = { width = fill height = %s } }' % (u(200), u(36)), '\t}', '}', '']
    return out


def main(root):
    at, techs, csv = places(root), folders(root), ['#The headings of the technology trees in the theme Classic (tools/openhoi/ui/restored_trees.txt). Read by OpenHOI3 alone;;;;;;;;;;;;;x']
    ui = ['# The theme "Classic": the technology screen\'s trees as the original has them, a window a folder. MADE by tools/openhoi/ui/make_restored_trees.py of',
          '# restored_trees.txt beside it: change that and run it again. Its looks - wk_frame, wk_line and their kind - are restored_works_technology.ui\'s.', '', 'requires = { theme_window }', '']
    for name, tree in trees(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'restored_trees.txt')).items():
        ui += window(name, tree, techs.get(name, []), at, csv)
    for path, text, end in ((UI, ui, '\n'), (CSV, csv, '\r\n')):
        with open(os.path.join(root, path), 'w', encoding='cp1252', newline='') as file:
            file.write(end.join(text) + end)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
