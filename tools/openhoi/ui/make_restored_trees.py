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


def window(name, tree, techs, at, csv):
    x0, y0 = tree['x'] - LEFT, tree['y'] - TOP
    lines, frames, heads, words = [], [], [], []
    for w in tree['parts']:
        colour = '_' + w[-1] if w[-1] in COLOURS else ''
        n = [int(v) for v in w[1:] if re.fullmatch(r'-?\d+', v)]
        if w[0] == 'frame':
            frames.append('rule = { over = yes style = wk_frame%s left = %s top = %s width = %s height = %s hit = none }' % (colour, u(x0 + n[0]), u(y0 + n[1]), u(n[2] - n[0]), u(n[3] - n[1])))
        elif w[0] == 'line':
            box = (n[0], n[2], n[1] - n[0], 2) if w[1] == 'h' else (n[0], n[1], 2, n[2] - n[1])
            lines.append((colour, 'left = %s top = %s width = %s height = %s' % (u(x0 + box[0]), u(y0 + box[1]), u(box[2]), u(box[3]))))
        elif w[0] == 'arrow':
            x, y = n[0], n[1]
            box = {'down': (x - 4, y - 5, 10, 7), 'up': (x - 4, y - 1, 10, 7), 'right': (x - 5, y - 4, 7, 10), 'left': (x - 1, y - 4, 7, 10)}[w[1]]
            heads.append('rule = { over = yes style = wk_arrow_%s%s left = %s top = %s width = %s height = %s hit = none }' % ((w[1], colour) + tuple(map(u, (x0 + box[0], y0 + box[1], box[2], box[3])))))
        elif w[0] == 'head':
            key = 'OPENHOI_WK_TREE_%s_%d' % (name, len(words) + 1)
            csv.append('%s;%s;;;;;;;;;;;;;x' % (key, ' '.join(w[3:])))
            words.append('label = { over = yes style = wk_tree_head text = "%s" left = %s top = %s hit = none }' % (key, u(x0 + n[0]), u(y0 + n[1] - 5)))
    out = ['window = {', '\tname = "openhoi_techtree_%s_folder"  theme = restored' % name, '\twidth = %s  height = %s' % (u(WIDE), u(HIGH)), '\tfree = { width = fill  height = fill  hit = none']
    out += ['\t\t' + f for f in frames if '_dark' in f]
    out += ['\t\trule = { over = yes style = wk_line_under %s hit = none }' % box for colour, box in lines]
    out += ['\t\t' + f for f in frames if '_dark' not in f]
    out += ['\t\trule = { over = yes style = wk_line%s %s hit = none }' % line for line in lines]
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
            x, wide = 2 + round((x - 3) / 200) * 197, 197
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
