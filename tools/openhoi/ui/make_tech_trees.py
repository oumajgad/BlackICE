"""The technology screen's trees for OpenHOI3 (docs/mechanics/technologyscreen.md there, section 8), made of tech_trees.txt beside
this script, which says how one is written: a window a folder, its groups as panels under a heading, a place in them for every
technology, the arrows drawn as lines. The panels are as wide as the page leaves them; their rows are the theme's sizes.

Usage: python make_tech_trees.py <BlackICE checkout> [--check]
       --check says which technologies of technologies/*.txt stand nowhere, and which places name none; nothing is written.
"""
import glob
import os
import re
import sys

UI, GUI, CSV = 'interface/openhoi/ui/technology_trees.ui', 'interface/openhoi/techtrees.gui', 'localisation/openhoi/techtrees.csv'

# The default density's sizes, for which group stands lower than which; the files hold the tokens' names.
ROW, GAP, STEP, HEAD, FOOT, BAND = 50, 6, 20, 38, 8, 22


class Down:
    """A height in the theme's sizes: so many rows, gaps, steps with an arrow in, heads, feet and bands."""
    def __init__(self, row=0, gap=0, step=0, head=0, foot=0, band=0, half=0):
        self.of = (row, gap, step, head, foot, band, half)

    def __add__(self, other):
        return Down(*(a + b for a, b in zip(self.of, other.of)))

    @property
    def units(self):
        return sum(a * b for a, b in zip(self.of, (ROW, GAP, STEP, HEAD, FOOT, BAND, ROW / 2)))

    def __str__(self):
        names = ('@size.tech_row', '@size.tech_gap', '@size.tech_step', '@size.tech_head', '@size.tech_foot', '@size.tech_band')
        parts = ['%s * %d' % (n, a) if a != 1 else n for n, a in zip(names, self.of) if a]
        if self.of[6]:
            parts.append('@size.tech_row * %g' % (self.of[6] / 2))
        return ' + '.join(parts) or '0'


def less(a, b):
    return Down(*(x - y for x, y in zip(a.of, b.of)))


class Group:
    def __init__(self, name, column, span, title):
        self.name, self.column, self.span, self.title = name, column, span, title
        self.cells, self.joins, self.arrows = [], [], []         # (tech, column, top), (column, top, way), (column, top, up)
        self.height, self.rows = Down(head=1), 0

    def row(self, line):
        words = line.split()
        if set(words) <= {'v', 'A', '.'} and ('v' in words or 'A' in words):
            # Between two rows, their gap with it: an arrow in the columns that say so.
            for i, word in enumerate(words):
                if word != '.':
                    self.arrows.append((i, self.height, word == 'A'))
            self.height += Down(step=1)
            self.stepped = True
            return
        if self.rows and not getattr(self, 'stepped', False):
            self.height += Down(gap=1)
        self.stepped = False
        self.rows += 1
        parts = re.split(r'\s+([|<>=])\s+', line.strip())
        column = 0
        for i, part in enumerate(parts):
            if i % 2:
                if part != '|':
                    self.joins.append((column, self.height, part))
                column += 1
            elif part.startswith('^'):
                self.cells.append((part[1:], (self.span - 1) / 2, self.height))
            elif part != '.':
                self.cells.append((part, column, self.height))
        self.height += Down(row=1)


def read(path):
    folders, folder, group, band = [], None, None, False
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'):
            continue
        if line.startswith('== '):
            words = line.split()
            folder = {'name': words[1], 'columns': int(words[2]) if len(words) > 2 else 3, 'groups': [], 'arrows': [], 'floor': Down()}
            folders.append(folder)
            group = None
        elif line.strip() == '--':
            folder['groups'].append(None)
        elif line.startswith('> '):
            folder['arrows'].append(tuple(line.split()[1:3]))
        elif line.startswith('['):
            m = re.match(r'\[(\w+)\] (\d) (\d) "(.*)"', line)
            group = Group(m[1], int(m[2]), int(m[3]), m[4])
            folder['groups'].append(group)
        else:
            group.row(line)
    for folder in folders:
        stand(folder)
    return folders


def stand(folder):
    """Every group under those over it, side by side after a `--`."""
    foot = [Down()] * folder['columns']
    placed = []
    for group in folder['groups']:
        if group is None:
            lowest = max(foot, key=lambda d: d.units)
            foot = [lowest] * folder['columns']
            continue
        over = max(foot[group.column:group.column + group.span], key=lambda d: d.units)
        group.top = over + Down(band=1) if over.units else over
        group.tall = group.height + Down(foot=1)
        for c in range(group.column, group.column + group.span):
            foot[c] = group.top + group.tall
        placed.append(group)
    folder['groups'], folder['height'] = placed, max(foot, key=lambda d: d.units)


def more(text, figure):
    """An expression with so much more, or less."""
    return text if not figure else '%s %s %g' % (text, '+' if figure > 0 else '-', abs(figure)) if text != '0' else '%g' % figure


def across(columns, column, figure=0):
    """A place across the tree: so many columns in, each with the gutter after it."""
    share = column / columns
    figure = round(figure + share * GUT, 2)
    return '%g%s' % (round(share * 100, 3), '%' if not figure else '%% %s %g' % ('+' if figure > 0 else '-', abs(figure))) if share else '%g' % figure


def lines(points, columns):
    """A line through points, each a column with a figure more and a height; a head at its end."""
    out = []
    for (x1, m1, y1, n1), (x2, m2, y2, n2) in zip(points, points[1:]):
        if (x1, m1) == (x2, m2):
            up = (y2.units + n2) < (y1.units + n1)
            (ya, na), (yb, nb) = ((y2, n2), (y1, n1)) if up else ((y1, n1), (y2, n2))
            high = more(str(less(yb, ya)), nb - na)
            out.append('rule = { style = tree_line left = "%s" top = "%s" width = 2 height = "%s" hit = none }'
                       % (across(columns, x1, m1 - 1), more(str(ya), na), high))
        else:
            (xa, ma), (xb, mb) = sorted([(x1, m1), (x2, m2)], key=lambda p: (p[0], p[1]))
            wide = across(columns, xb - xa, mb - ma)
            out.append('rule = { style = tree_line left = "%s" top = "%s" width = "%s" height = 2 hit = none }'
                       % (across(columns, xa, ma), more(str(y1), n1 - 1), wide))
    (x1, m1, y1, n1), (x2, m2, y2, n2) = points[-2:]
    if (x1, m1) == (x2, m2):
        up = (y2.units + n2) < (y1.units + n1)
        out.append('rule = { style = %s left = "%s" top = "%s" width = 12 height = 8 hit = none }'
                   % ('tree_up' if up else 'tree_down', across(columns, x2, m2 - 6), more(str(y2), n2 - (2 if up else 6))))
    else:
        right = (x2, m2) > (x1, m1)
        out.append('rule = { style = %s left = "%s" top = "%s" width = 8 height = 12 hit = none }'
                   % ('tree_right' if right else 'tree_left', across(columns, x2, m2 - (6 if right else 2)), more(str(y2), n2 - 6)))
    return out


def between(folder, one, other):
    """The arrow from one group to another: straight down, straight across, or out at the side and down on it."""
    n, half = folder['columns'], '@size.tech_gut'
    first = one.top + Down(head=1, half=1)
    low, high = max(one.column, other.column), min(one.column + one.span, other.column + other.span)
    if low < high and other.top.units >= (one.top + one.tall).units:
        x = (low + high) / 2 if other.span <= one.span or one.span == 1 else (low + high) / 2
        return lines([(x, -GUT / 2, one.top + one.tall, 0), (x, -GUT / 2, other.top, 0)], n)
    right = other.column >= one.column + one.span
    if not right and other.column + other.span > one.column:
        raise SystemExit('%s: no way from %s to %s' % (folder['name'], one.name, other.name))
    if other.top.units <= first.units <= (other.top + other.tall).units:
        a = (one.column + one.span, -GUT) if right else (one.column, 0)
        b = (other.column, 0) if right else (other.column + other.span, -GUT)
        return lines([(a[0], a[1], first, 0), (b[0], b[1], first, 0)], n)
    x = other.column + (0.5 if right else other.span - 0.5)
    start = (one.column + one.span, -GUT) if right else (one.column, 0)
    if other.top.units > first.units:
        return lines([(start[0], start[1], first, 0), (x, -GUT / 2, first, 0), (x, -GUT / 2, other.top, 0)], n)
    raise SystemExit('%s: %s stands over %s' % (folder['name'], other.name, one.name))


GUT = 28        # @size.tech_gut, which every density has alike
PAD = 8         # @size.tech_foot at a group's sides


def window(folder):
    n = folder['columns']
    out = ['window = {', '\tname = "openhoi_techtree_%s_folder"' % folder['name'],
           '\tsample_width = 1030', '\tcolumn = { width = "clamp(screen.right - @size.right_room - 2 * @size.margin - @size.gap - @size.tech_right - 2 * @size.tech_pad - 22, 700, @size.tech_tree_most)"  gap = @size.tech_band',
           '\tfree = { width = fill  height = "%s"' % folder['height']]
    by = {g.name: g for g in folder['groups']}
    for g in folder['groups']:
        out.append('\t\tuse = { template = tree_group title = "OPENHOI_TREE_%s_%s" x = "%s" y = "%s" w = "%s" h = "%s" }'
                   % (folder['name'], g.name, across(n, g.column), g.top, across(n, g.span, -GUT), g.tall))
        for tech, column, top in g.cells:
            out.append('\t\tuse = { template = tree_place of = "%s" x = "%s" y = "%s" w = "%s" }'
                       % (tech, across(n, g.column + column, PAD), g.top + top, across(n, 1, -GUT - 2 * PAD)))
        for column, top, up in g.arrows:
            # Out of the card above and onto the one below, or the other way.
            # From one in the middle to the two under it: inside the edges of the one.
            middle = [c for _, c, t in g.cells if t.units + ROW == top.units] == [0.5] and g.span == 2
            x, more = g.column + column + 0.5, -GUT / 2 + ((GUT + PAD + 10) * (1 if column == 0 else -1) if middle else 0)
            ends = [(x, more, g.top + top, 0), (x, more, g.top + top + Down(step=1), 0)]
            out += ['\t\t' + line for line in lines(ends[::-1] if up else ends, n)]
        for column, top, way in g.joins:
            a, b = (g.column + column + 1, -GUT - PAD, g.top + top + Down(half=1), 0), (g.column + column + 1, PAD, g.top + top + Down(half=1), 0)
            out += ['\t\t' + line for line in lines([b, a] if way == '<' else [a, b], n)]
            if way == '=':
                out.append('\t\t' + lines([b, a], n)[-1])
    for one, other in folder['arrows']:
        out += ['\t\t' + line for line in between(folder, by[one], by[other])]
    out += ['\t}', '\tplace = { name = "openhoi_tech_others" as = grid columns = 3 gap = @size.tech_gut width = fill item = { width = fill height = @size.tech_row } }',
            '\t}', '}', '']
    return out


def main(root, check):
    folders = read(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tech_trees.txt'))
    if check:
        stands = {t.lower(): f['name'] for f in folders for g in f['groups'] for t, _, _ in g.cells}
        twice = [t for t in stands if sum(1 for f in folders for g in f['groups'] for c in g.cells if c[0].lower() == t) > 1]
        has = {}
        for path in glob.glob(os.path.join(root, 'technologies', '*.txt')):
            text, depth, name = re.sub(r'#[^\n]*', '', open(path, encoding='cp1252', errors='replace').read()), 0, ''
            for m in re.finditer(r'([\w\-]+)\s*=\s*(\{|"?[\w\-.]+"?)|\}', text):
                if m[0] == '}':
                    depth -= 1
                    continue
                if depth == 1 and m[1].lower() == 'folder':
                    has[name.lower()] = m[2].strip('"').replace('_folder', '')
                if m[2] == '{':
                    if depth == 0:
                        name = m[1]
                    depth += 1
        print('no place:', sorted(t for t in has if t not in stands))
        print('in another folder:', sorted(t for t in has if t in stands and stands[t] != has[t]))
        print('no such technology:', sorted(t for t in stands if t not in has))
        print('named twice:', twice)
        return
    ui = ['# The technology screen\'s trees, a window a folder. MADE by tools/openhoi/ui/make_tech_trees.py of tech_trees.txt beside it:',
          '# change that and run it again. Its looks - tree_group, tree_line and their kind - are technology.ui\'s.', '']
    gui = ['# OpenHOI3 only (enhanced): a window for each folder of the technology screen, that',
           '# interface/openhoi/ui/technology_trees.ui draws. MADE by tools/openhoi/ui/make_tech_trees.py. The original never opens this folder.',
           'guiTypes = {']
    csv = ['#The headings of the technology trees\' groups (tools/openhoi/ui/tech_trees.txt). Read by OpenHOI3 alone;;;;;;;;;;;;;x']
    for folder in folders:
        ui += window(folder)
        gui += ['\twindowType = {', '\t\tname = "openhoi_techtree_%s_folder"' % folder['name'], '\t\tbackGround = ""', '\t\tposition = { x = 0 y = 0 }',
                '\t\tsize = { x = 1030 y = 600 }', '\t\tmoveable = 0', '\t\tdontRender = ""', '\t\thorizontalBorder = ""', '\t\tverticalBorder = ""',
                '\t\tfullScreen = no', '\t\tOrientation = "UPPER_LEFT"']
        for g in folder['groups']:
            csv.append('OPENHOI_TREE_%s_%s;%s;;;;;;;;;;;;;x' % (folder['name'], g.name, g.title))
        gui.append('\t}')
    gui.append('}')
    for path, text, end in ((UI, ui, '\n'), (GUI, gui, '\n'), (CSV, csv, '\r\n')):
        with open(os.path.join(root, path), 'w', encoding='cp1252', newline='') as file:
            file.write(end.join(text) + end)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.', '--check' in sys.argv)
