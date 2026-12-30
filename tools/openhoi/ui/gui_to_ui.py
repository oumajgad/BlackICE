#!/usr/bin/env python3
"""gui_to_ui.py: a window of the original's interface files written as this mod's .ui declares one, for the theme "Classic".

  gui_to_ui.py --old=<a checkout of BlackICE before the rework> --install=<the game> --list
  gui_to_ui.py --old=... --install=... [--ui=<interface/openhoi/ui>] [--check] <window> [<window>...]

Every element stands where its .gui file puts it, as large as its picture, times `@size.u` (1 in compact: the old size exactly; 1.2 in default). A picture is named by
its file, as the game or the mod has it, and never copied. What the files do not say - how a window comes, which plate is drawn by a shader and not by its old picture,
where a new part of ours goes - is for whoever takes the draft over. The first line under each window tells what it could not place."""
import glob, os, re, struct, sys

ARGS = {a[2:].split('=', 1)[0]: a.split('=', 1)[1] if '=' in a else '' for a in sys.argv[1:] if a.startswith('--')}
NAMES = [a for a in sys.argv[1:] if not a.startswith('--')]
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OLD, INSTALL = ARGS.get('old', ''), ARGS.get('install', '')
UI = ARGS.get('ui') or os.path.join(MOD, 'interface', 'openhoi', 'ui')
if not OLD or not INSTALL:
    sys.exit(__doc__)
LAYERS = [OLD, os.path.join(INSTALL, 'tfh'), INSTALL]

# ---- reading -----------------------------------------------------------------------------------------------------------
TOKEN = re.compile(r'"[^"]*"|[{}=]|[^\s{}="]+')


def parse(text):
    toks = TOKEN.findall(re.sub(r'#[^\n]*', '', text))
    pos = 0

    def block():
        nonlocal pos
        out = []
        while pos < len(toks):
            t = toks[pos]
            if t == '}':
                pos += 1
                return out
            if pos + 1 < len(toks) and toks[pos + 1] == '=':
                key = t.strip('"')
                pos += 2
                if pos < len(toks) and toks[pos] == '{':
                    pos += 1
                    out.append((key.lower(), block()))
                elif pos < len(toks):
                    out.append((key.lower(), toks[pos].strip('"')))
                    pos += 1
            elif t == '{':
                pos += 1
                out.append(('', block()))
            else:
                out.append(('', t.strip('"')))
                pos += 1
        return out
    return block()


def get(node, key, default=''):
    for k, v in node:
        if k == key:
            return v
    return default


def pair(node, key, default=(0, 0)):
    v = get(node, key, None)
    if not isinstance(v, list):
        return default
    d = dict((k, x) for k, x in v if not isinstance(x, list))
    try:
        return float(d.get('x', 0) or 0), float(d.get('y', 0) or 0)
    except ValueError:
        return default


def files(ext, layers):
    seen, out = set(), []
    for layer in layers:
        for p in sorted(glob.glob(os.path.join(glob.escape(layer), 'interface', '*'))):
            n = os.path.basename(p).lower()
            if n.endswith(ext) and n not in seen:
                seen.add(n)
                out.append(p)
    return out


def read(p):
    return open(p, encoding='cp1252', errors='replace').read()


def sprites(layers):
    out, fonts = {}, {}
    for p in files('.gfx', layers):
        def walk(node):
            for k, v in node:
                if isinstance(v, list):
                    n = get(v, 'name')
                    if n and isinstance(n, str) and k.endswith('type'):
                        out.setdefault(n.lower(), (k, v))
                    if k == 'bitmapfont' and n:
                        fonts.setdefault(n.lower(), v)
                    walk(v)
        walk(parse(read(p)))
    return out, fonts


KINDS = {'windowtype': 'window', 'eu3dialogtype': 'window', 'guibuttontype': 'button', 'icontype': 'icon', 'instanttextboxtype': 'text', 'textboxtype': 'text', 'listboxtype': 'list',
         'checkboxtype': 'checkbox', 'scrollbartype': 'scrollbar', 'overlappingelementsboxtype': 'box', 'editboxtype': 'edit', 'shieldtype': 'shield', 'positiontype': 'place'}


def windows(layers):
    """Every window of the files, by its name; and by parent/name; and the positions."""
    top, places = {}, {}

    def walk(node, parent, file):
        for k, v in node:
            if not isinstance(v, list):
                continue
            n = get(v, 'name')
            if k in ('windowtype', 'eu3dialogtype') and n:
                top.setdefault(n.lower(), (v, parent, file))
                if parent:
                    top.setdefault((parent + '/' + n).lower(), (v, parent, file))
                walk(v, n, file)
            elif k == 'positiontype' and n:
                places.setdefault(n.lower(), v)
            elif k == 'guitypes':
                walk(v, parent, file)
    for p in files('.gui', layers):
        walk(parse(read(p)), '', os.path.basename(p))
    return top, places


# ---- pictures ----------------------------------------------------------------------------------------------------------
_found = {}


def find(path):
    """A picture as the game finds it: by its name, case aside, .dds for .tga and the other way round; the path as the mod would write it, and its size."""
    path = path.replace('\\', '/').replace('//', '/').strip()
    key = path.lower()
    if key in _found:
        return _found[key]
    stem, _ = os.path.splitext(path)
    for layer in [MOD] + LAYERS:
        at = layer
        parts = stem.split('/')
        for part in parts[:-1]:
            try:
                at = next((os.path.join(at, d) for d in os.listdir(at) if d.lower() == part.lower()), None)
            except OSError:
                at = None
            if at is None:
                break
        if at is None:
            continue
        names = {f.lower(): f for f in _list(at)}
        for ext in (os.path.splitext(path)[1].lower(), '.dds', '.tga', '.png'):
            f = names.get(parts[-1].lower() + ext)
            if f:
                size = measure(os.path.join(at, f))
                if size:
                    rel = os.path.relpath(os.path.join(at, f), layer).replace(os.sep, '/')
                    _found[key] = (rel, size)
                    return _found[key]
    _found[key] = None
    return None


_lists = {}


def _list(d):
    if d not in _lists:
        _lists[d] = os.listdir(d)
    return _lists[d]


def measure(p):
    with open(p, 'rb') as f:
        h = f.read(32)
    if h[:4] == b'DDS ':
        hgt, wid = struct.unpack('<II', h[12:20])
        return wid, hgt
    if h[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', h[16:24])
    if len(h) > 18:
        return struct.unpack('<HH', h[12:16])
    return None


# ---- writing -----------------------------------------------------------------------------------------------------------
FROM = {'': 'upper_left', 'upper_left': 'upper_left', 'upper_right': 'upper_right', 'lower_left': 'lower_left', 'lower_right': 'lower_right', 'center': 'centre',
        'center_up': 'centre_up', 'center_down': 'centre_down'}
# A sprite of the old files that the theme's own shared parts draw sharp: the style, and whether the element's words are written over it.
SHARED = {}
_shared = os.path.join(HERE, 'classic_parts.txt')
if os.path.exists(_shared):
    for line in open(_shared, encoding='utf-8'):
        line = line.split('#')[0].split()
        if len(line) >= 2:
            SHARED[line[0].lower()] = line[1]


def num(v):
    return ('%g' % round(v, 2))


def L(v):
    return '0' if v == 0 else '"%s * @size.u"' % num(v)


def of_font(name):
    return 'o_' + re.sub(r'\W', '_', {'standard_font': 'arial12'}.get(name.lower(), name.lower()))


def meet(a, b):
    return a[0] == b[0] and a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]


def written(node):
    """A block as it is written."""
    out = []
    for k, v in node:
        if isinstance(v, list):
            out.append((k + ' = ' if k else '') + '{ ' + written(v) + ' }')
        else:
            q = v if re.fullmatch(r'[A-Za-z0-9_.@#%-]+', v) and not v.startswith('#') else '"%s"' % v
            out.append((k + ' = ' if k else '') + q)
    return ' '.join(out)


# What the common declaration says of a window that is no look: carried over as it is.
KEPT = ('facts', 'veil', 'deck', 'remember', 'known_as', 'tilt', 'tooltips', 'layer', 'prepare')


def placed_names(lines):
    return {n.lower() for l in lines for n in re.findall(r'name = "([^"]+)"', l)}


class Port:
    def __init__(self):
        self.old, self.places = windows(LAYERS)
        self.new, _ = windows([MOD] + LAYERS[1:])
        self.sprites, self.fonts = sprites(LAYERS)
        self.now, _ = sprites([MOD] + LAYERS[1:])
        self.declared, self.with_place, self.placed, self.used, self.omits, self.kept = {}, set(), {}, set(), {}, {}
        for p in sorted(glob.glob(os.path.join(glob.escape(UI), '*.ui'))):
            if os.path.basename(p).startswith('restored'):
                continue
            node = parse(read(p))
            for k, v in node:
                if k == 'window' and isinstance(v, list) and get(v, 'name'):
                    n = get(v, 'name')
                    self.declared[n.lower()] = (n, os.path.basename(p))
                    if get(v, 'place', None) is not None:
                        self.with_place.add(n.lower())
                    names = []
                    self.kept[n.lower()] = [(k2, v2) for k2, v2 in v if k2 in KEPT or k2 == 'grip']
                    self.omits[n.lower()] = [x for _, x in get(v, 'omit', []) if isinstance(x, str)] if isinstance(get(v, 'omit', None), list) else []

                    def places(x):
                        for kk, vv in x:
                            if isinstance(vv, list):
                                if kk == 'place' and get(vv, 'name'):
                                    names.append(get(vv, 'name'))
                                places(vv)
                    places(v)
                    self.placed[n.lower()] = names

    def sprite(self, name):
        kind, node = self.sprites.get(name.lower(), ('', []))
        tex = get(node, 'texturefile') or get(node, 'texturefile1')
        try:
            frames = int(float(get(node, 'noofframes', '1') or 1))
        except ValueError:
            frames = 1
        found = find(tex) if tex else None
        return kind, found, max(1, frames)

    def same(self, name):
        """Whether the sprite is today what it was: then the element's own picture is the old one."""
        a, b = self.sprites.get(name.lower()), self.now.get(name.lower())
        return a is not None and b is not None and get(a[1], 'texturefile').lower().replace('.tga', '.dds') == get(b[1], 'texturefile').lower().replace('.tga', '.dds')

    def text_keys(self, node, font):
        self.used.add(font.lower())
        fmt = get(node, 'format', 'left').lower()
        return 'as = @text.%s' % of_font(font), {'centre': 'centre', 'center': 'centre', 'right': 'right'}.get(fmt, '')

    def element(self, kind, v, now, today=None):
        # An element drawn `own` lies over every word its window writes: only what has no picture of its own that can be read - a flag cut to its shield, a bar, a ring - is.
        name = get(v, 'name')
        x, y = pair(v, 'position')
        o = FROM.get(get(v, 'orientation', '').lower(), 'upper_left')
        at = 'at = { %s %s }' % (L(x), L(y)) + ('' if o == 'upper_left' else ' from = ' + o)
        if name.lower() not in now and kind != 'rule':
            return None
        sname = get(v, 'spritetype') or get(v, 'quadtexturesprite') or ''
        try:
            scale = float(get(v, 'scale', '1') or 1)
        except ValueError:
            scale = 1
        if kind in ('icon', 'button', 'checkbox', 'shield'):
            skind, pic, frames = self.sprite(sname)
            w, h = (pic[1][0] / frames * scale, pic[1][1] * scale) if pic else (pair(v, 'size') if get(v, 'size', None) else (16, 16))
            if skind in ('progressbartype',):
                w, h = pair(self.sprites[sname.lower()][1], 'size', (w, h))
            box = 'width = %s height = %s' % (L(w), L(h))
            shared = SHARED.get(sname.lower())
            words = get(v, 'buttontext') or get(v, 'buttonfont')
            note = '' if pic or skind else '   # its picture %s was not found' % (sname or '(none)')
            its = today is not None and (get(today, 'spritetype') or get(today, 'quadtexturesprite')).lower() == sname.lower() and self.same(sname)
            if kind == 'shield' or skind in ('progressbartype', 'piecharttype', 'maskedshieldtype', 'linecharttype'):
                return '%s = { name = "%s" draw = own fit = stretch %s %s }%s' % (kind, name, at, box, note)
            if kind == 'icon' and its:
                return 'icon = { name = "%s" style = old_given %s %s }' % (name, at, box)
            if shared:
                style = shared
                if kind == 'button' and words:
                    style = shared + '_' + of_font(get(v, 'buttonfont') or 'Arial12') if shared.startswith('old_') else shared
                    self.used.add((get(v, 'buttonfont') or 'Arial12').lower())
                return '%s = { name = "%s" style = %s %s %s }%s' % (kind, name, style, at, box, note)
            if not pic:
                return '%s = { name = "%s" style = old_none %s %s }%s' % (kind, name, at, box, note)
            extra = ' frames = %d' % frames if frames > 1 else ''
            if kind == 'icon':
                fr = extra + (' frame = "[element:%s.frame]"' % name if frames > 1 else '')
                return 'icon = { name = "%s" style = old_picture layers = { pic = { file = "%s"%s } } %s %s }' % (name, pic[0], fr, at, box)
            if kind == 'checkbox':
                return 'checkbox = { name = "%s" style = old_check layers = { pic = { file = "%s"%s } tick = { file = "%s"%s } } %s %s }' % (name, pic[0], extra, pic[0], extra, at, box)
            style = 'old_key'
            if words:
                font = get(v, 'buttonfont') or 'Arial12'
                self.used.add(font.lower())
                style = 'old_key_' + of_font(font)
            return 'button = { name = "%s" style = %s layers = { pic = { file = "%s"%s } light = { file = "%s"%s } } %s %s }' % (name, style, pic[0], extra, pic[0], extra, at, box)
        if kind in ('text', 'edit'):
            font = get(v, 'font', 'Arial12')
            keys, align = self.text_keys(v, font)
            bx, by = pair(v, 'bordersize')
            w = float(get(v, 'maxwidth', '0') or 0)
            h = float(get(v, 'maxheight', '0') or 0)
            if get(v, 'size', None) is not None and not w:
                w, h = pair(v, 'size')
            if o == 'upper_left' or kind == 'edit':
                at = 'at = { %s %s }' % (L(x + bx), L(y + by)) + ('' if o == 'upper_left' else ' from = ' + o)
            w = max(8, w - 2 * bx) if w else 200
            if kind == 'edit':
                return 'edit = { name = "%s" style = old_typed typed_in = "%s" draw = both %s width = %s height = %s }' % (name, font, at, L(w), L(h or 18))
            lines = int(h // 14) if h >= 100 or re.search('desc|info|_text$|blurb', name.lower()) and h >= 28 else 1      # the files give 64 to a text of one line
            fit = 'fit = wrap lines = %d' % lines if lines > 1 else 'fit = shrink least = 11 lines = 1'
            tex = find(get(v, 'texturefile')) if get(v, 'texturefile') else None
            return 'text = { name = "%s" draw = face %s%s codes = theme %s width = %s%s %s }%s' % (
                name, keys, ' align = ' + align if align else '', at, L(w), ' height = ' + L(h) + ' valign = top' if h and lines > 1 else '', fit, '   # stood on ' + tex[0] if tex else '')
        if kind == 'list':
            w, h = pair(v, 'size')
            gap = float(get(v, 'spacing', '0') or 0)
            bx, by = pair(v, 'bordersize')
            pic = self.sprite(get(v, 'background'))[1] if get(v, 'background') else None
            # The original begins a list's rows its border's first number in from the box, across and down: the box is moved by that.
            if o == 'upper_left' and bx:
                at = 'at = { %s %s }' % (L(x + bx), L(y + bx)); w -= bx; h -= bx
            return 'list = { name = "%s" draw = own %s width = %s height = %s scroll = glide gap = %s border = 0 rail = { style = old_rail thumb = old_thumb width = %s gap = 0 } }%s' % (
                name, at, L(w + (bx if get(v, 'scrollbartype') else 0)), L(h), L(gap), L(15), '   # on ' + pic[0] if pic else '')
        if kind == 'box':
            w, h = pair(v, 'size')
            fmt = get(v, 'format', 'left').lower()
            return 'stack = { %s width = %s height = %s  box = { name = "%s" width = fill height = fill from = %s } }' % (at, L(w), L(h), name, {'right': 'right', 'center': 'centre', 'centre': 'centre'}.get(fmt, 'left'))
        if kind == 'scrollbar':
            w, h = pair(v, 'size')
            across = get(v, 'horizontal', '0') in ('1', 'yes')
            return 'scrollbar = { name = "%s" style = old_groove thick = %s inset = 0 %s width = %s height = %s thumb = { style = old_slide width = %s } }' % (name, num(5), at, L(w), L(h), L(20 if across else 16))
        if kind == 'window':
            return 'window = { name = "%s" %s }' % (name, at)
        return None

    def wide(self, v):
        pic = self.sprite(get(v, 'spritetype'))[1]
        return bool(pic) and pic[1][0] >= 1200

    def box(self, v, kind):
        """Where an element of the original's stands, roughly: for what lies over what."""
        x, y = pair(v, 'position')
        o = get(v, 'orientation', 'UPPER_LEFT').lower()
        if kind in ('text', 'edit'):
            w, h = float(get(v, 'maxwidth', '100') or 100), float(get(v, 'maxheight', '14') or 14)
        elif kind in ('icon', 'button', 'checkbox', 'shield'):
            _, pic, frames = self.sprite(get(v, 'spritetype') or get(v, 'quadtexturesprite') or '')
            w, h = (pic[1][0] / frames, pic[1][1]) if pic else (16, 16)
        else:
            w, h = pair(v, 'size')
        return o, x, y, x + w, y + h

    def window(self, name):
        key = name.lower()
        if key not in self.old:
            return '# %s: the original has no such window\n' % name
        v, parent, file = self.old[key]
        bare = get(v, 'name')
        shown, source = self.declared.get(key, (name, '?'))
        now_v = self.new.get(key, self.new.get(bare.lower(), (None,)))[0]
        now = {get(c, 'name').lower() for k, c in (now_v or []) if isinstance(c, list) and k in KINDS}
        out, missing = [], []
        w, h = pair(v, 'size')
        x, y = pair(v, 'position')
        o = FROM.get(get(v, 'orientation', '').lower(), 'upper_left')
        full = get(v, 'fullscreen', 'no').lower() == 'yes'
        # A country's page: its plate is 1280 by 720, and begins 85 to the left of the window's corner and 7 under it. The plate, the men and the mist are the theme's own, as
        # Production has them; the old background picture is left out, and its wells are drawn where it had them (`rst_tray`).
        page = any(isinstance(c, list) and get(c, 'name').lower() == 'bg_countryskin' for _, c in v)
        grounds = []
        head = ['	name = "%s"  theme = restored' % shown]
        if (parent or '/' in name) and key not in self.with_place:
            head.append('	width = %s  height = %s' % (L(w), L(h)))
        elif page:
            head.append('	style = page')
            head.append('	place = { left = "(screen.right - 1280 * @size.u) / 2"  top = "host.top + @size.page_down"  width = "1280 * @size.u"  height = "720 * @size.u"  keep = { "@size.under_tabs" 4 4 4 } }')
            head.append('	enter = page_comes  leave = page_goes  tooltips = aside  prepare = at_load')
        elif key in self.with_place:
            if full:
                head.append('	place = { left = 0 top = 0 width = "screen.right" height = "screen.bottom" }')
            else:
                def edge(size, d, where):
                    lo, hi = ('left', 'right') if where == 'x' else ('top', 'bottom')
                    end = 'screen.width' if where == 'x' else 'screen.height'
                    mid = {'centre': where == 'x' or True, 'centre_up': where == 'x', 'centre_down': where == 'x'}.get(o, False)
                    far = (hi in o) if where == 'x' else ('lower' in o or o == 'centre_down')
                    if mid:
                        return '"%s / 2 + %s * @size.u"' % (end, num(d))
                    if far:
                        return '"%s + %s * @size.u"' % (end, num(d))
                    return L(d)
                head.append('	place = { left = %s  top = %s  width = %s  height = %s  keep = { 4 4 4 4 } }  enter = old_comes  leave = old_goes' % (edge(w, x, 'x'), edge(h, y, 'y'), L(w), L(h)))
        else:
            head.append('	height = %s  sample_width = %s' % (L(h), num(max(1, w))))
        back = get(v, 'background')
        lines, taken, keys = [], [], []
        # A list of the original's draws a row's keys a little over the row (y = -10, -20): here the row begins at them.
        up = 0
        if not parent and '/' not in name and key not in self.with_place:
            up = -min([0] + [pair(c, 'position')[1] for k, c in v if isinstance(c, list) and KINDS.get(k) in ('button', 'checkbox', 'icon') and get(c, 'orientation', 'upper_left').lower() == 'upper_left'])
        for k, c in v:
            if not isinstance(c, list) or k not in KINDS:
                continue
            n = get(c, 'name')
            kind = KINDS[k]
            if back and n.lower() == back.lower() and kind in ('button', 'icon'):
                skind, pic, frames = self.sprite(get(c, 'spritetype') or get(c, 'quadtexturesprite'))
                shared = SHARED.get((get(c, 'spritetype') or get(c, 'quadtexturesprite')).lower())
                if shared:
                    lines.append('rule = { style = %s left = 0 top = 0 right = 0 bottom = 0 }' % shared)
                elif pic:
                    fit = 'tile' if skind == 'tilespritetype' else 'nine' if skind == 'corneredtilespritetype' else 'stretch'
                    name = get(c, 'spritetype') or get(c, 'quadtexturesprite')
                    lines.append('rule = { style = old_picture layers = { pic = { %s fit = %s } } left = 0 top = 0 right = 0 bottom = 0 }     # %s' % ('sprite = "%s"' % name if fit == 'nine' and self.same(name) else 'file = "%s"' % pic[0], fit, pic[0]))
                continue
            if up:
                c = [(k2, [(a, str(float(b) + (up if a == 'y' else 0))) for a, b in v2]) if k2 == 'position' and isinstance(v2, list) else (k2, v2) for k2, v2 in c]
            if page:
                if n.lower().startswith('bg_') and kind == 'icon' and self.wide(c):
                    grounds.append(n)
                    if n.lower() != 'bg_countryskin':
                        found = self.sprite(get(c, 'spritetype'))[1]
                        lines.append('# the old ground %s: %s' % (n, found[0] if found else '?'))
                    continue
                c = [(k2, [(a, str(float(b) + ((-75 if 'RIGHT' in get(c, 'orientation', '').upper() else 85) if a == 'x' else -7))) for a, b in v2]) if k2 == 'position' and isinstance(v2, list) and get(v, 'x') is not None else (k2, v2) for k2, v2 in c]
            then = next((x for kk, x in (now_v or []) if isinstance(x, list) and kk in KINDS and get(x, 'name').lower() == n.lower()), None)
            made = self.element(kind, c, now, then)
            if made:
                # Its words then, where the file has others today.
                word = 'text' if kind == 'text' else 'buttontext'
                if then is not None and kind in ('text', 'button') and get(c, word).strip() and get(c, word) != get(then, word) and ' draw = own' not in made:
                    made = made.replace('name = "%s"' % n, 'name = "%s" text = "%s"' % (n, get(c, word)), 1)
                box = self.box(c, kind)
                over = bool(lines)          # the original draws its elements one over the other in the order written
                pressed = any(meet(box, b) for b in keys)
                if over and ' over = ' not in made:
                    made = made.replace(' = { ', ' = { over = yes ', 1)
                if pressed and kind in ('text', 'icon'):
                    made = made.replace(' over = yes ', ' over = yes hit = none ', 1) if ' over = yes ' in made else made.replace(' = { ', ' = { hit = none ', 1)
                lines.append(made)
                taken.append(box)
                if kind in ('button', 'checkbox'):
                    keys.append(box)
            else:
                missing.append(n)
        for p in self.placed.get(key, []):
            pos = self.places.get(p.lower())
            if pos:
                px, py = pair(pos, 'position')
                if page:
                    px, py = px + 85, py - 7
                lines.append('place = { name = "%s" as = free at = { %s %s } }     # what its screen makes there: its keys are those of %s' % (p, L(px), L(py), source))
        left = [n for n in grounds if n.lower() != 'bg_countryskin'] + [n for n in ([back] if back else []) + sorted(n for n in now if n.startswith('bi_')) if n.lower() in now] + self.omits.get(key, [])
        left = list(dict.fromkeys(n.lower() for n in left if n and n.lower() not in placed_names(lines)))
        if left:
            head.append('	omit = { %s }' % ' '.join(left))
        for k, x in self.kept.get(key, []):
            if k == 'grip':
                head.append('	grip = "plate"')
            elif not (page and k in ('tooltips', 'prepare')):
                head.append('	%s = %s' % (k, '{ ' + written(x) + ' }' if isinstance(x, list) else written([('', x)])))
        olds = {get(c, 'name').lower() for k, c in v if isinstance(c, list) and k in KINDS}
        ours = sorted(n for n in now if n and n not in olds)
        body = ('		use = { template = rst_men left = 0 top = 0 right = 0 bottom = 0 }\n' if page else '') + '\n'.join('		' + l for l in lines)
        note = '# %s, %s of %s' % (shown, file, source)
        if ours:
            note += '\n#   the original has not: ' + ', '.join(ours)
        if missing:
            note += '\n#   not in the .gui file any more: ' + ', '.join(missing)
        size = 'width = fill  height = fill'
        return '%s\nwindow = {\n%s\n	free = { %s%s\n%s\n	}\n}\n' % (note, '\n'.join(head), 'name = "plate" ' if any(k == 'grip' for k, _ in self.kept.get(key, [])) else '', size, body)


def main():
    port = Port()
    if 'list' in ARGS:
        for key, (name, source) in sorted(port.declared.items(), key=lambda e: (e[1][1], e[0])):
            v = port.old.get(key) or port.old.get(key.split('/')[-1])
            n = sum(1 for k, c in v[0] if isinstance(c, list) and k in KINDS) if v else 0
            print('%s\t%s\t%s\t%d' % (source, name, v[2] if v else '-', n))
        return
    for name in NAMES:
        print(port.window(name))
    if 'fonts' in ARGS:
        for f in sorted(port.used):
            print('#', f, get(port.fonts.get(f, []), 'fontname'), get(port.fonts.get(f, []), 'color'))


main()
