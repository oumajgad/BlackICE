#!/usr/bin/env python3
"""make_restored_map.py <the mod's folder> : the countries' colours of the theme "Classic", the game's own: common/countries.txt and the files it names, written into the block
`theme = restored` of interface/openhoi/maplook.txt between its two marks, because the colours of the first look there would hold otherwise. Run it again when a country is new
or its colour is another."""
import os, re, sys

BEGIN, END = "	# --- the game's own colours begin (made by script of common/countries/'s)\n", "	# --- the game's own colours end\n"


def found(folder, name):
    """A file by its name, case aside, as the game opens it."""
    return next((os.path.join(folder, n) for n in os.listdir(folder) if n.lower() == name.lower()), None)


def colours(root):
    out = {}
    for line in open(os.path.join(root, 'common/countries.txt'), encoding='cp1252'):
        m = re.match(r'\s*([A-Z][A-Z0-9]{2})\s*=\s*"([^"]+)"', line)
        if not m: continue
        folder, name = os.path.split(os.path.join(root, 'common', m[2].replace('\\', '/')))
        path = found(folder, name)
        c = path and re.search(r'^\s*color\s*=\s*\{\s*(\d+)\s+(\d+)\s+(\d+)', open(path, encoding='cp1252').read(), re.M)
        if c: out[m[1]] = c.groups()
        else: print('no colour for', m[1], m[2])
    return out


def main(root):
    path = os.path.join(root, 'interface/openhoi/maplook.txt')
    raw = open(path, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    text = raw.decode('cp1252').replace('\r\n', '\n')
    a, b = text.index(BEGIN), text.index(END)
    c = colours(root)
    text = text[:a] + BEGIN + '	country_colours = {\n' + ''.join('		%s = { %s %s %s }\n' % ((t,) + c[t]) for t in sorted(c)) + '	}\n' + text[b:]
    open(path, 'wb').write(text.replace('\n', nl).encode('cp1252')); print(len(c), 'countries')


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '.')
