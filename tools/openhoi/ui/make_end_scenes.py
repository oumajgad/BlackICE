"""The end of the game as scenes (2026-12-20): back_end and its condition rows.

  the screen   the backdrop darkened from black; the player's shield, the country in stencil and the result struck in;
               the three factions as columns of iron rising one after another - the faction's sign, its name, its
               members' flags, its conditions met of those chosen, each condition a row (met: ticked, with its date),
               its points counted up in large figures and its share of the three's as a bar filling; the winner's column
               lit; Exit last
  a condition  ticked and dated where met, faint where not

Scenes written (interface/openhoi/scenes/):  end_screen.tscn  back_end      end_row.tscn  end_vc_entry

Usage: python make_end_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/backend.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_end_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from
# how each stands (window.StateOf), the rest are the game's own pictures.

const KIND := '@KIND@'
const CW := 1720.0        # the screen's content, scaled to the display
const CH := 1064.0
const COL_W := 548.0      # a faction's column
const COL_Y := 262.0
const COL_H := 700.0
const RW := 500.0         # a condition's row
const RH := 30.0
const FACTIONS := ['allies', 'axis', 'comintern']
const WORDS := ['OPENHOI_END_KICK', 'OPENHOI_END_POINTS', 'OPENHOI_END_WINNER']

var t := 0.0              # seconds since the screen came up
var started := false
var k := 1.0
var any_lit := false
var puff: GradientTexture2D
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, WORDS)

func _ready():
	_collect(self)
	if KIND == 'row':
		modulate.a = 0.0

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if KIND == 'row':
		_row_process(delta)
		return
	t += delta
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	if laid < 12:
		laid += 1
		_lay_out()
	_ease_lights(delta)
	# The whole screen moves for its first seconds; then only when something under the pointer changes.
	if t < 4.0:
		_lay_motion()
	# The smoke drifts on: the screen is drawn every frame, as the menu's sky is.
	queue_redraw()

# A row fades in by its place in its list, after its column has risen.
func _row_process(delta):
	if not started:
		started = true
		var i := 0.0
		var p := get_parent()
		if p != null and p.get_parent() is Control:
			i = (p.get_parent() as Control).position.y / RH
		var tw := create_tween()
		tw.tween_interval(0.9 + 0.045 * clampf(i, 0.0, 20.0))
		tw.tween_property(self, 'modulate:a', 1.0, 0.22)
	set_process(false)
	queue_redraw()

# ---------------------------------------------------------------------------------------------------------------------
# Laying out: the content scaled to fit the display, centred.

func _ease(x: float) -> float:
	var c := clampf(x, 0.0, 1.0)
	return 1.0 - pow(1.0 - c, 3.0)

func _col_x(i: int) -> float:
	return (CW - 3.0 * COL_W - 2.0 * 38.0) / 2.0 + i * (COL_W + 38.0)

# How far a column has risen, nought to one: one after another.
func _rise(i: int) -> float:
	return _ease((t - 0.55 - 0.14 * i) / 0.5)

func _lay_out():
	if KIND != 'screen':
		return
	var view := get_viewport_rect().size
	k = minf(1.0, minf(view.x / (CW + 40.0), view.y / (CH + 30.0)))
	scale = Vector2(k, k)
	position = (view - Vector2(CW, CH) * k) / 2.0
	_fit_in(el.get('player_shield'), Rect2(CW / 2.0 - 44.0, 40, 88, 88))
	_put(el.get('Exit'), Vector2(CW / 2.0 - 160.0, COL_Y + COL_H + 26.0), Vector2(320, 54))
	for i in range(3):
		var f: String = FACTIONS[i]
		var x := _col_x(i)
		_fit_in(el.get(f + '_icon'), Rect2(x + 22.0, COL_Y + 20.0, 58, 58))
		var m = el.get(f + '_members')
		if m != null:
			m.scale = Vector2(1.35, 1.35)
			_put(m, Vector2(x + 96.0, COL_Y + 56.0))
		var g = el.get(f + '_goals')
		if g != null:
			_put(g, Vector2(x + 24.0, COL_Y + 168.0))
			g.Resize(Vector2(RW + 14.0, 15.0 * RH))
	_lay_motion()

# The columns' hosts move with their columns as they rise.
func _lay_motion():
	for i in range(3):
		var f: String = FACTIONS[i]
		var r := _rise(i)
		for n in [f + '_icon', f + '_members', f + '_goals']:
			var e = el.get(n)
			if e != null:
				e.get_parent().modulate.a = r
	var s = el.get('player_shield')
	if s != null:
		s.get_parent().modulate.a = _ease((t - 0.2) / 0.4)
	var x = el.get('Exit')
	if x != null:
		x.get_parent().modulate.a = _ease((t - 1.7) / 0.4)

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	if KIND == 'row':
		_draw_row()
		return
	_draw_screen()

func _winner() -> int:
	for i in range(3):
		if _st(FACTIONS[i] + '_won').get('shown', false):
			return i
	return -1

# The figure at the end of a line the game words: the points of 'Victory points: 394'.
func _figure(s: String) -> int:
	var digits := ''
	for ch in s:
		if ch >= '0' and ch <= '9':
			digits += ch
		elif digits != '' and ch != ',' and ch != '.':
			pass
	return int(digits) if digits != '' else 0

func _draw_screen():
	var view := get_viewport_rect().size
	var whole := Rect2(-position / k, view / k)
	# The backdrop: black, the picture of smoke coming up out of it, darkened at the edges.
	draw_rect(whole, Color.BLACK)
	# Smoke drifting slowly over the dark, a low red glow under it, darker at the edges.
	if puff == null:
		puff = GradientTexture2D.new()
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		puff.gradient = g
		puff.fill = GradientTexture2D.FILL_RADIAL
		puff.fill_from = Vector2(0.5, 0.5)
		puff.fill_to = Vector2(1.0, 0.5)
		puff.width = 128
		puff.height = 128
	var dawn := _ease(t / 1.4)
	var glow := Vector2(whole.size.x * 1.3, whole.size.y * 0.7)
	draw_texture_rect(puff, Rect2(Vector2(whole.get_center().x, whole.end.y) - glow / 2.0, glow), false, Color(0.55, 0.08, 0.05, 0.22 * dawn))
	for i in range(9):
		var seed := float(i) * 1.618
		var drift := Vector2(sin(t * 0.05 + seed) * 120.0 + t * 6.0 * (1.0 if i % 2 == 0 else -1.0), cos(t * 0.04 + seed * 2.0) * 50.0)
		var c := whole.position + Vector2(fposmod(seed * 731.0, whole.size.x), whole.size.y * (0.25 + 0.6 * fposmod(seed * 0.37, 1.0))) + drift
		var sz := Vector2(900.0, 420.0) * (0.8 + 0.5 * fposmod(seed, 1.0))
		draw_texture_rect(puff, Rect2(c - sz / 2.0, sz), false, Color(0.5, 0.5, 0.55, 0.06 * dawn))
	for i in range(10):
		var e := 1.0 - i / 10.0
		draw_rect(Rect2(whole.position.x, whole.position.y + i * 14.0, whole.size.x, 14.0), Color(0, 0, 0, 0.3 * e))
		draw_rect(Rect2(whole.position.x, whole.end.y - (i + 1) * 14.0, whole.size.x, 14.0), Color(0, 0, 0, 0.3 * e))
		draw_rect(Rect2(whole.position.x + i * 18.0, whole.position.y, 18.0, whole.size.y), Color(0, 0, 0, 0.25 * e))
		draw_rect(Rect2(whole.end.x - (i + 1) * 18.0, whole.position.y, 18.0, whole.size.y), Color(0, 0, 0, 0.25 * e))
	# The head: the kicker, the country, the result struck in under a red line drawn out.
	var head := _ease((t - 0.15) / 0.45)
	var kick: String = words['OPENHOI_END_KICK'].to_upper()
	_text(mono, kick, Vector2(CW / 2.0, 22), 12, Color(DIM, head), 5.0, 1)
	var country := _txt('country_value').to_upper()
	var px := _fit(stencil, country, CW - 200.0, 56, 24, 4.0)
	_text(stencil, country, Vector2(CW / 2.0, 190 + 10.0 * (1.0 - head)), px, Color(WHITE, head), 4.0, 1)
	var result := _txt('result').to_upper()
	var strike := _ease((t - 0.4) / 0.35)
	var rw := _width(stencil, result, 28, 3.0)
	var won := _winner()
	var tone := LIT
	_text(stencil, result, Vector2(CW / 2.0, 230), 28, Color(tone, strike), 3.0, 1)
	draw_rect(Rect2(CW / 2.0 - rw / 2.0 - 20.0, 242, (rw + 40.0) * strike, 2.0), Color(RED, 0.9))
	for i in range(3):
		_draw_column(i, i == won)
	_draw_exit()

func _draw_column(i: int, winner: bool):
	var f: String = FACTIONS[i]
	var r := _rise(i)
	if r <= 0.0:
		return
	var x := _col_x(i)
	var y := COL_Y + 30.0 * (1.0 - r)
	var a := r
	var box := Rect2(x, y, COL_W, COL_H)
	# The column's iron, its shadow, its red edge; the winner's lit and warmed.
	draw_colored_polygon(_cut(Rect2(box.position + Vector2(0, 8), box.size), 18.0), Color(0, 0, 0, 0.5 * a))
	draw_colored_polygon(_cut(box, 18.0), Color(0.052, 0.054, 0.062, 0.96 * a).lerp(Color(0.1, 0.045, 0.04, 0.97 * a), 0.6 if winner else 0.0))
	draw_rect(Rect2(box.position, Vector2(box.size.x - 18.0, 1.0)), Color(1, 1, 1, 0.07 * a))
	var edge := LIT if winner else RED
	draw_rect(Rect2(x, y + 10.0, 3.0, COL_H - 20.0), Color(edge, (0.9 if winner else 0.5) * a))
	if winner:
		var pulse := 0.5 + 0.5 * sin(t * 2.2)
		draw_polyline(_cut(box, 18.0) + PackedVector2Array([box.position]), Color(LIT, (0.35 + 0.25 * pulse) * a), 2.0)
		var badge: String = words['OPENHOI_END_WINNER'].to_upper()
		var bw := _width(mono, badge, 12, 3.0) + 24.0
		var b := Rect2(x + COL_W - bw - 30.0, y + 22.0, bw, 26)
		draw_rect(b, Color(LIT, 0.9 * a))
		_text(mono, badge, Vector2(b.get_center().x, b.position.y + 18.0), 12, Color(WHITE, a), 3.0, 1)
	# Its head: sign (the game's picture, placed), name, members.
	_recess(Rect2(x + 18.0, y + 16.0, 66, 66), 6.0, 0.9 * a)
	_text(stencil, _txt(f + '_label').to_upper(), Vector2(x + 96.0, y + 56.0), 34, Color(WHITE, a), 2.5)
	draw_line(Vector2(x + 18.0, y + 124.0), Vector2(x + COL_W - 18.0, y + 124.0), Color(1, 1, 1, 0.06 * a), 1.0)
	draw_line(Vector2(x + 18.0, y + 124.0), Vector2(x + 74.0, y + 124.0), Color(RED, a), 1.0)
	# The conditions: met of chosen, then the list in its well.
	var vc := _txt(f + '_vc').to_upper()
	_text(mono, vc, Vector2(x + 24.0, y + 150.0), 13, Color(REST, a), 2.0)
	_recess(Rect2(x + 18.0, y + 162.0, COL_W - 36.0, 15.0 * RH + 12.0), 8.0, 0.6 * a)
	_rail(f + '_goals')
	# The points, counted up, and the share of the three's as a bar filling.
	var count := _ease((t - 1.1 - 0.12 * i) / 1.3)
	var pts := _figure(_txt(f + '_vp'))
	var py := y + 168.0 + 15.0 * RH + 24.0
	_text(mono, words['OPENHOI_END_POINTS'].to_upper(), Vector2(x + 24.0, py + 8.0), 12, Color(DIM, a), 3.0)
	_text(stencil, str(int(round(pts * count))), Vector2(x + COL_W - 24.0, py + 34.0), 48, Color(WHITE if winner else REST, a), 2.0, 2)
	var share: float = _st(f + '_progress').get('value', 0.0)
	var bar := Rect2(x + 24.0, py + 46.0, COL_W - 48.0, 14.0)
	draw_rect(bar, Color(0.008, 0.008, 0.012, 0.95 * a))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * share * count, bar.size.y)), Color((LIT if winner else RED), a))
	draw_rect(Rect2(bar.position.x, bar.end.y + 2.0, bar.size.x, 1.0), Color(1, 1, 1, 0.07 * a))

func _draw_exit():
	var r := _r('Exit')
	if r.size.x <= 0.0:
		return
	var a := _ease((t - 1.7) / 0.4)
	var s := _st('Exit')
	var tt: float = light.get('Exit', 0.0)
	var lift := 2.0 * tt - (1.5 if s.get('held', false) else 0.0)
	var kk := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
	draw_colored_polygon(_cut(Rect2(kk.position + Vector2(0, 4.0 + lift), kk.size), 8.0), Color(0, 0, 0, 0.5 * a))
	draw_rect(Rect2(kk.position.x + 14.0, kk.end.y + 4.0 + lift, kk.size.x - 28.0, 9.0), Color(LIT, 0.16 * tt * a))
	draw_colored_polygon(_cut(kk, 8.0), Color(0.44, 0.052, 0.038, 0.98 * a).lerp(Color(0.68, 0.09, 0.062, a), tt))
	draw_rect(Rect2(kk.position, Vector2(kk.size.x - 8.0, 1.0)), Color(1.0, 0.55, 0.45, (0.3 + 0.4 * tt) * a))
	var word := _plain(s.get('text', '')).to_upper()
	_text(stencil, word, Vector2(kk.get_center().x, kk.get_center().y + 10.0), 28, Color(WHITE, a), 4.0, 1)

func _draw_row():
	var met: bool = int(_st('background').get('frame', 1)) == 2
	var r := Rect2(0, 1, RW, RH - 3.0)
	draw_rect(r, Color(0.07, 0.072, 0.08, 0.7) if met else Color(0.04, 0.042, 0.048, 0.5))
	draw_rect(Rect2(0, r.end.y - 1.0, RW, 1.0), Color(1, 1, 1, 0.04))
	var box := Rect2(8, 7, 14, 14)
	if met:
		draw_rect(box, Color(GOOD, 0.9))
		draw_polyline(PackedVector2Array([box.position + Vector2(3, 7), box.position + Vector2(6, 11), box.position + Vector2(12, 3)]), Color(0.04, 0.05, 0.04), 2.0)
	else:
		draw_rect(box, Color(1, 1, 1, 0.16), false, 1.0)
	var date := _txt('date')
	var room := RW - 40.0 - (_width(mono, date, 11, 1.0) + 16.0 if date != '' else 0.0)
	_text(text_font, _clip(text_font, _txt('name'), room, 16), Vector2(32, 20), 16, WHITE if met else REST.lerp(DIM, 0.3))
	if date != '':
		_text(mono, date.to_upper(), Vector2(RW - 10.0, 19), 11, GOOD, 1.0, 2)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name):
    return node(name, meta={'openhoi_element': '"bare"'})


def gd_shown(name, extra=None):
    meta = {'openhoi_element': 'true'}
    meta.update(extra or {})
    return node(name, meta=meta)


def gd_list(name):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"', 'openhoi_size': 'Vector2(514, 450)'})


SCENES = [('back_end', 'end_screen.tscn', 'screen', 'The end of the game'),
          ('end_vc_entry', 'end_row.tscn', 'row', "A condition of the end of the game's")]


def bodies():
    screen = (gd_bare('loser_background') + ''.join(gd_bare(f + '_won') for f in ['allies', 'axis', 'comintern'])
              + gd_shown('player_shield') + gd_bare('country_value') + gd_bare('result'))
    for f in ['allies', 'axis', 'comintern']:
        screen += (gd_shown(f + '_icon') + gd_shown(f + '_members', {'openhoi_format': '"left"'}) + gd_bare(f + '_label')
                   + gd_bare(f + '_vc') + gd_list(f + '_goals') + gd_bare(f + '_vp') + gd_bare(f + '_progress'))
    screen += gd_bare('Exit')
    row = gd_bare('background') + gd_bare('name') + gd_bare('date')
    return {'screen': screen, 'row': row}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    meta = 'metadata/openhoi_size = Vector2(500, 30)' if kind == 'row' else ''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_end"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_end")
{meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


WORDS = [('OPENHOI_END_KICK', 'The war is over'), ('OPENHOI_END_POINTS', 'Victory points'),
         ('OPENHOI_END_WINNER', 'Victor')]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/endscreen.csv')
    lines = ["#The end screen's own words for OpenHOI3 (interface/openhoi/scenes/end_*; make_end_scenes.py). "
             "Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def strip_block(raw, begin, end, nl):
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    return raw


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        write(out, fname, kind, what, b[kind])
    write_words(root)
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    raw = strip_block(raw, '# BEGIN end screen (make_end_scenes.py)', '# END end screen', nl)
    lines = ['# BEGIN end screen (make_end_scenes.py)'] + [
        'window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f) for w, f, _, _ in SCENES] + [
        '# END end screen']
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    # The scene comes and goes itself: the window's old motion (a picture of the screen) goes.
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    block = 'window_motion = {' + nl + '\twindow = "back_end"'
    if block in raw:
        start = raw.index(block)
        stop = raw.index(nl + '}' + nl, start) + len(nl + '}' + nl)
        raw = raw[:start] + raw[stop:]
        open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(SCENES), 'scenes')


if __name__ == '__main__':
    main()
