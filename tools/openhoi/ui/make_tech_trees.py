"""The technology screen's trees for OpenHOI3 (docs/mechanics/technologyscreen.md there, section 8), made of tech_trees.txt beside
this script, which says how one is written: a window a folder, its groups as panels under a heading, a place in them for every
technology, the arrows drawn as lines. The panels are as wide as the page leaves them; a card is as high as its technology's name
needs, the cards of a row all as high as the highest, a panel as high as its rows, and what stands under one is put by where that ends.

Usage: python make_tech_trees.py <BlackICE checkout> [--check]
       --check says which technologies of technologies/*.txt stand nowhere, and which places name none; nothing is written.
"""
import glob
import os
import re
import sys

UI, GUI, CSV = 'interface/openhoi/ui/technology_trees.ui', 'interface/openhoi/techtrees.gui', 'localisation/openhoi/techtrees.csv'

# The default density's sizes, for which way an arrow goes; the files hold the tokens' names, and layout says how high all of it comes to.
ROW, GAP, STEP, HEAD, FOOT, BAND = 60, 6, 20, 38, 8, 22


class Down:
    """A height in the theme's sizes: so many rows, gaps, steps with an arrow in, heads, feet and bands."""
    def __init__(self, row=0, gap=0, step=0, head=0, foot=0, band=0, half=0):
        self.of = (row, gap, step, head, foot, band, half)

    def __add__(self, other):
        return Down(*(a + b for a, b in zip(self.of, other.of)))

    @property
    def units(self):
        return sum(a * b for a, b in zip(self.of, (ROW, GAP, STEP, HEAD, FOOT, BAND, ROW / 2)))


class Group:
    def __init__(self, name, column, span, title):
        self.name, self.column, self.span, self.title = name, column, span, title
        self.lines = []                 # ('row', gap over it, cells, joins) or ('step', [(column, up)]); cells: (tech, column or None for the middle)
        self.height, self.rows = Down(head=1), 0

    def row(self, line):
        words = line.split()
        if set(words) <= {'v', 'A', '.'} and ('v' in words or 'A' in words):
            # Between two rows, their gap with it: an arrow in the columns that say so.
            self.lines.append(('step', [(i, word == 'A') for i, word in enumerate(words) if word != '.']))
            self.height += Down(step=1)
            self.stepped = True
            return
        over = bool(self.rows) and not getattr(self, 'stepped', False)
        if over:
            self.height += Down(gap=1)
        self.stepped = False
        self.rows += 1
        cells, joins, column = [], [], 0
        for i, part in enumerate(re.split(r'\s+([|<>=])\s+', line.strip())):
            if i % 2:
                column += 1
                if part != '|':
                    joins.append((column, part))
            else:
                cells.append((part[1:], None) if part.startswith('^') else (None if part == '.' else part, column))
        self.lines.append(('row', over, cells, joins))
        self.height += Down(row=1)

    @property
    def techs(self):
        return [tech for line in self.lines if line[0] == 'row' for tech, _ in line[2] if tech]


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
    """Every group under those over it, side by side after a `--`: which stand over which, and how high it all is about."""
    foot, last = [Down()] * folder['columns'], [[] for _ in range(folder['columns'])]
    placed = []
    for group in folder['groups']:
        if group is None:
            lowest = max(foot, key=lambda d: d.units)
            foot = [lowest] * folder['columns']
            last = [list(dict.fromkeys(name for names in last for name in names))] * folder['columns']
            continue
        over = max(foot[group.column:group.column + group.span], key=lambda d: d.units)
        group.under = list(dict.fromkeys(name for names in last[group.column:group.column + group.span] for name in names))
        group.top = over + Down(band=1) if over.units else over
        group.tall = group.height + Down(foot=1)
        for c in range(group.column, group.column + group.span):
            foot[c], last[c] = group.top + group.tall, [group.name]
        placed.append(group)
    folder['groups'] = placed


def across(columns, column, figure=0, gut=None):
    """A place across the tree, or a group's rows: so many columns in, each with the gutter after it."""
    share = column / columns
    figure = round(figure + share * (GUT if gut is None else gut), 2)
    return '%g%s' % (round(share * 100, 3), '%' if not figure else '%% %s %g' % ('+' if figure > 0 else '-', abs(figure))) if share else '%g' % figure


def head(x, y, way):
    """An arrow's head on a line's end: down, up, right or left onto a place."""
    return ('rule = { style = tree_%s left = "%s" top = "%s" width = %d height = %d hit = none }'
            % (way, x, y, *((12, 8) if way in ('down', 'up') else (8, 12))))


def line(x, y, w, h):
    return 'rule = { style = tree_line left = "%s" top = "%s" width = "%s" height = "%s" hit = none }' % (x, y, w, h)


def edge(group, of):
    return 'sibling:%s.%s' % (group.name, of)


def between(folder, one, other):
    """The arrow from one group to another: straight down, straight across, or out at the side and down on it."""
    n = folder['columns']
    half = '%s + @size.tech_head + @size.tech_row / 2' % edge(one, 'top')          # the middle of its first card
    first = one.top + Down(head=1, half=1)
    low, high = max(one.column, other.column), min(one.column + one.span, other.column + other.span)
    if low < high and other.top.units >= (one.top + one.tall).units:
        x = (low + high) / 2
        return [line(across(n, x, -GUT / 2 - 1), edge(one, 'bottom'), 2, '%s - %s' % (edge(other, 'top'), edge(one, 'bottom'))),
                head(across(n, x, -GUT / 2 - 6), edge(other, 'top') + ' - 6', 'down')]
    right = other.column >= one.column + one.span
    if not right and other.column + other.span > one.column:
        raise SystemExit('%s: no way from %s to %s' % (folder['name'], one.name, other.name))
    if other.top.units <= first.units <= (other.top + other.tall).units:
        # The middle of the first card of whichever stands lower, no lower than the one it leaves ends.
        half = 'min(max(%s, %s) + @size.tech_head + @size.tech_row / 2, %s - @size.tech_foot - 12)' % (edge(one, 'top'), edge(other, 'top'), edge(one, 'bottom'))
        gutter = one.column + one.span if right else other.column + other.span      # the columns begin right of it
        ends = other.column if right else one.column
        return [line(across(n, gutter, -GUT), half + ' - 1', across(n, ends - gutter, GUT), 2),
                head(across(n, ends, -6) if right else across(n, gutter, -GUT - 2), half + ' - 6', 'right' if right else 'left')]
    if other.top.units <= first.units:
        raise SystemExit('%s: %s stands over %s' % (folder['name'], other.name, one.name))
    x = other.column + (0.5 if right else other.span - 0.5)
    way = (line(across(n, one.column + one.span, -GUT), half + ' - 1', across(n, x - one.column - one.span, GUT / 2 + 1), 2) if right
           else line(across(n, x, -GUT / 2 - 1), half + ' - 1', across(n, one.column - x, GUT / 2 + 1), 2))
    return [way, line(across(n, x, -GUT / 2 - 1), half, 2, '%s - %s - @size.tech_head - @size.tech_row / 2' % (edge(other, 'top'), edge(one, 'top'))),
            head(across(n, x, -GUT / 2 - 6), edge(other, 'top') + ' - 6', 'down')]


GUT = 28        # @size.tech_gut, which every density has alike
PAD = 8         # @size.tech_foot at a group's sides
BETWEEN = GUT + 2 * PAD     # between two cards of a row


def rows(g):
    """A group's rows: its cards side by side, the arrows across between them, and the steps with an arrow down."""
    out, middle = [], False
    for kind, *of in g.lines:
        if kind == 'step':
            out.append('free = { width = fill  height = @size.tech_step  hit = none')
            for column, up in of[0]:
                # From one in the middle to the two under it: inside the edges of the one.
                x, figure = column + 0.5, -BETWEEN / 2 + ((BETWEEN + 2) * (1 if column == 0 else -1) if middle else 0)
                out += ['\t' + line(across(g.span, x, figure - 1, BETWEEN), 0, 2, '100%'),
                        '\t' + head(across(g.span, x, figure - 6, BETWEEN), '0 - 2' if up else '100% - 6', 'up' if up else 'down')]
            out.append('}')
            continue
        over, cells, joins = of
        middle = cells[0][1] is None and g.span > 1
        margin = 'margin = { @size.tech_gap 0 0 0 }  ' if over else ''
        place = 'use = { template = tree_place of = "%s" }'
        if middle:
            out.append('row = { width = fill  %sjustify = centre  stack = { width = "%s" ' % (margin, across(g.span, 1, -BETWEEN, BETWEEN)) + place % cells[0][0] + ' } }')
            continue
        grid = 'grid = { width = fill  %scolumns = %d  gap = "@size.tech_gut + 2 * @size.tech_foot"  align = stretch' % ('' if joins else margin, g.span)
        inner = [place % tech if tech else 'spacer = { height = 1 }' for tech, _ in cells]
        if not joins:
            out += [grid] + ['\t' + cell for cell in inner] + ['}']
            continue
        out += ['stack = { width = fill  ' + margin, '\t' + grid] + ['\t\t' + cell for cell in inner] + ['\t}', '\tfree = { width = fill  height = fill  over = yes  hit = none']
        for column, way in joins:
            out.append('\t\t' + line(across(g.span, column, -BETWEEN, BETWEEN), '50% - 1', BETWEEN, 2))
            if way in '>=':
                out.append('\t\t' + head(across(g.span, column, -6, BETWEEN), '50% - 6', 'right'))
            if way in '<=':
                out.append('\t\t' + head(across(g.span, column, -BETWEEN - 2, BETWEEN), '50% - 6', 'left'))
        out += ['\t}', '}']
    return out


def window(folder):
    n = folder['columns']
    out = ['window = {', '\tname = "openhoi_techtree_%s_folder"' % folder['name'],
           '\tsample_width = 1030', '\tcolumn = { width = "clamp(screen.right - @size.right_room - max(screen.right - 1920, 0) * @number.room_beside - 2 * @size.margin - @size.gap - @size.tech_right - 2 * @size.tech_pad - 22, 700, @size.tech_tree_most)"',
           '\tfree = { width = fill']
    by = {g.name: g for g in folder['groups']}
    for g in folder['groups']:
        ends = [edge(by[name], 'bottom') for name in g.under]
        top = '0' if not ends else '%s + @size.tech_band' % (ends[0] if len(ends) == 1 else 'max(%s)' % ', '.join(ends))
        out.append('\t\tuse = { template = tree_group group = "%s" title = "OPENHOI_TREE_%s_%s" x = "%s" y = "%s" w = "%s" rows = {'
                   % (g.name, folder['name'], g.name, across(n, g.column), top, across(n, g.span, -GUT)))
        out += ['\t\t\t' + row for row in rows(g)] + ['\t\t} }']
    for one, other in folder['arrows']:
        out += ['\t\t' + part for part in between(folder, by[one], by[other])]
    out += ['\t}', '\tplace = { name = "openhoi_tech_others" as = grid columns = 3 gap = @size.tech_gut width = fill item = { width = fill height = "@size.tech_row * 1.5" } }',
            '\t}', '}', '']
    return out


def main(root, check):
    folders = read(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tech_trees.txt'))
    if check:
        stands = {t.lower(): f['name'] for f in folders for g in f['groups'] for t in g.techs}
        twice = [t for t in stands if sum(1 for f in folders for g in f['groups'] for c in g.techs if c.lower() == t) > 1]
        has, names = {}, set()
        for path in glob.glob(os.path.join(root, 'technologies', '*.txt')):
            text, depth, name = re.sub(r'#[^\n]*', '', open(path, encoding='cp1252', errors='replace').read()), 0, ''
            for m in re.finditer(r'([\w\-]+)\s*=\s*(\{|"?[\w\-.]+"?)|\}', text):
                if m[0] == '}':
                    depth -= 1
                    continue
                if depth == 1 and m[1].lower() == 'folder':
                    names.add(name)
                    has[name.lower()] = m[2].strip('"').replace('_folder', '')
                if m[2] == '{':
                    if depth == 0:
                        name = m[1]
                    depth += 1
        print('no place:', sorted(t for t in has if t not in stands))
        print('in another folder:', sorted(t for t in has if t in stands and stands[t] != has[t]))
        print('no such technology:', sorted(t for t in stands if t not in has))
        print('named twice:', twice)
        print('written otherwise:', sorted(t for f in folders for g in f['groups'] for t in g.techs if t.lower() in has and t not in names))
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
