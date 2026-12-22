"""The order of battle, its second view, the brigade (and unit) card and the sunk ships as scenes (2026-12-20):

  the order of battle   an iron page down the screen's left from under the top bar: the country's title, the second
                        view's key; Collapse / Expand all, Theatre forces, Find selected; the tree of units, each row
                        tinted by its unit's kind, stood in by its level with a branch to its commander's row, the
                        selected unit's row lit
  the second view       the same beside it, with Match views in place of Theatre forces
  the brigade card      at the unit panel's right: the brigade's name (typed into), its picture, experience, what it is,
                        its figures as rows; make pride / sunk ships for a ship
  the sunk ships        a card of the ships a fleet has sunk

Scenes written (interface/openhoi/scenes/):
  oob_page.tscn  oobbrowser                       oob_split.tscn oobbrowser/split_window
  oob_row.tscn   oob_unit_entry/oob_actual_entry  bc_card.tscn   brigade_view     bc_row.tscn brigade_detail
  bc_sunk.tscn   sunk_ships_view                  bc_sunkrow.tscn sunk_ship

Usage: python make_oob_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/oobbrowser.gui or brigadeview.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_oob_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const OW := 452.0         # a view of the order of battle, as wide as its file makes it (the unit panel stands beside it)
const RW := 428.0         # a row of it
const CW := 440.0         # the brigade card
const SW := 400.0         # the sunk ships' card
const KIND_TINT := [Color(0.6, 0.66, 0.36), Color(0.52, 0.62, 0.72), Color(0.88, 0.64, 0.26), Color(0.93, 0.47, 0.2),
	Color(0.66, 0.46, 0.86), Color(0.33, 0.55, 0.9), Color(0.32, 0.78, 0.86)]
const WORDS := ['OPENHOI_OOB_COLLAPSE', 'OPENHOI_OOB_EXPAND', 'OPENHOI_OOB_THEATRES', 'OPENHOI_OOB_FOCUS',
	'OPENHOI_OOB_MATCH', 'OPENHOI_OOB_SECOND', 'OPENHOI_BC_PRIDE', 'OPENHOI_BC_SUNK', 'OPENHOI_BC_SUNK_TITLE']

var lit_names := []
var last_sig := ''
var sig_wait := 0.0       # till the figures are asked again: they change with the game's hours, not every frame
var come := 0.0
var motion: Tween
var going := false
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, WORDS)

func _ready():
	_collect(self)
	match KIND:
		'page': lit_names = ['collapse_button', 'uncollapse_button', 'theatre_forces_button', 'focus_button', 'split_button']
		'split': lit_names = ['collapse_button', 'uncollapse_button', 'match_views_button', 'focus_button']
		'row':
			lit_names = ['drag_button', 'expand_button']
			# The photo and the counter stand over the row's own key and take the mouse (the counter for its tooltip): a
			# click on them chooses the unit as a click on the rest of the row does.
			for n in ['leader_photo', 'counter_type', 'counter_size']:
				var over = el.get(n)
				if over != null:
					over.gui_input.connect(_pass_press)
		'card': lit_names = ['close', 'make_pride', 'sunk']
		'sunk': lit_names = ['close']

# The plate takes no click: its shadow strip at the right lay over the unit panel's key beside the page, which could not
# then shut it. What keeps clicks off the map is a catcher as large as the page itself.
func _catch_plate(r: Rect2):
	var p = plates.get('Panel')
	if p != null and p.mouse_filter != Control.MOUSE_FILTER_IGNORE:
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var c = get_node_or_null('Catch')
	if c != null:
		c.position = r.position
		c.size = r.size

# Handed on to the row's key, as an icon lying over a button hands it its click in the engine: down and up, so that a
# drag from the photo works as one from the rest of the row.
func _pass_press(ev):
	var key = el.get('drag_button')
	if key != null and ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		key.Click(ev)
		accept_event()

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: the pages from the left, the cards beside the panel.

func _moves() -> bool:
	return KIND in ['page', 'split', 'card', 'sunk']

# Where the unit's panel ends at its right, or a fallback where none is up.
func _unit_right(or_else: float) -> float:
	var panel: Rect2 = window.DrawnAtOf('unit_panel')
	return panel.end.x if panel.size.x > 0.0 else or_else

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	last_sig = ''
	laid = 0
	set_process(is_visible_in_tree())
	if window == null or not is_visible_in_tree() or not window.visible or not _moves():
		return
	if motion != null:
		motion.kill()
	if going:
		going = false
	else:
		come = 1.0
	_apply_come()
	motion = create_tween()
	motion.tween_property(self, 'come', 0.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func openhoi_going() -> float:
	if not _moves():
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'come', 1.0, 0.17).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_callback(func(): going = false)
	return 0.18

func _apply_come():
	if not _moves():
		return
	var off := 0.0
	if KIND == 'card' or KIND == 'sunk':
		# Beside the unit panel, wherever it stands (its scene says where its right edge is).
		var right: float = _unit_right(window.global_position.x - 8.0)
		off = right + 8.0 - window.global_position.x
	position = Vector2(off - (60.0 if KIND == 'page' else 30.0) * come, 0)
	modulate.a = 1.0 - come

# ---------------------------------------------------------------------------------------------------------------------
# Every frame.

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	if laid < 12:
		laid += 1
		_lay_out()
	_apply_come()
	var moved := _lights(delta)
	sig_wait -= delta
	if not moved and sig_wait > 0.0 and last_sig != '':
		return
	sig_wait = 0.15
	var sig := _sig()
	if moved or sig != last_sig:
		if KIND == 'page' or KIND == 'split' or KIND == 'row':
			_lay_out()
		last_sig = sig
		queue_redraw()

# Whether the pointer is over this window or near it: away from it, nothing in it is lit, and its keys are not asked.
func _near() -> bool:
	var m: Vector2 = get_global_transform_with_canvas().affine_inverse() * get_viewport().get_mouse_position()
	return Rect2(Vector2(-8, -8), size + Vector2(16, 16)).has_point(m)

var any_lit := false

func _lights(delta: float) -> bool:
	if not any_lit and not _near():
		return false
	var moved := false
	any_lit = false
	for n in lit_names:
		var s := _st(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var to := 1.0 if over else 0.0
		var v: float = light.get(n, 0.0)
		var nv: float = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
		if nv != v:
			light[n] = nv
			moved = true
		if nv > 0.0:
			any_lit = true
	return moved

func _held() -> int:
	var held := 0
	for i in range(lit_names.size()):
		var s := _st(lit_names[i])
		if s.get('held', false):
			held += 1 << (i * 2)
		if s.get('shown', false):
			held += 2 << (i * 2)
	return held

func _sig() -> String:
	match KIND:
		'page', 'split':
			return '%s|%.1f|%s|%d' % [_txt('oob_label'), window.size.y, _st('list').get('value', 0.0), _held()]
		'row':
			var d := _st('drag_button')
			return '%s|%s|%d|%s|%s|%.1f|%d|%s' % [_txt('unit_name'), d.get('frame', 1), _st('expand_button').get('frame', 1),
				d.get('disabled', false), _st('openhoi_branch').get('shown', false), window.position.x, _held(),
				_st('leader_photo').get('shown', false)]
		'card':
			return '%s|%s|%d' % [_txt('label'), _st('subunit_name').get('text', ''), _held()]
		'cardrow':
			return '%s|%s' % [_txt('label'), _st('value').get('text', '')]
		'sunk':
			return '%s|%d' % [_txt('label'), _held()]
		'sunkrow':
			return '%s|%s|%s' % [_txt('name'), _txt('model'), _st('country').get('country', '')]
	return ''

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _counter(e, box: Rect2):
	if e == null or e.size.x <= 0.0:
		return
	var k: float = min(box.size.x / 31.0, box.size.y / 17.0)
	var drawn: Vector2 = Vector2(64.0, 64.0) * k
	_put(e, box.get_center() - Vector2(32.5, 23.5) / 64.0 * drawn, drawn)

func _lay_out():
	match KIND:
		'page', 'split':
			# The page's plate runs well past the screen's left edge, so that leant with the bar its end never shows.
			_lay_card('Panel', Rect2(-120.0 if KIND == 'page' else 0.0, 0, OW + (120.0 if KIND == 'page' else 0.0), window.size.y))
			_catch_plate(Rect2(-120.0 if KIND == 'page' else 0.0, 0, OW + (120.0 if KIND == 'page' else 0.0), window.size.y))
			var y := 58.0
			_put(el.get('collapse_button'), Vector2(14, y), Vector2(128, 32))
			_put(el.get('uncollapse_button'), Vector2(14, y), Vector2(128, 32))
			_put(el.get('theatre_forces_button'), Vector2(150, y), Vector2(136, 32))
			_put(el.get('match_views_button'), Vector2(150, y), Vector2(136, 32))
			_put(el.get('focus_button'), Vector2(294, y), Vector2(128, 32))
			_put(el.get('split_button'), Vector2(OW - 30.0 - 46.0, 12), Vector2(46, 32))
			_put(el.get('list'), Vector2(12, 100))
		'row':
			var ind: float = window.position.x
			_put(el.get('drag_button'), Vector2(0, 1), Vector2(RW - ind - 2.0, 45))
			_put(el.get('expand_button'), Vector2(4, 12), Vector2(22, 22))
			_fit_in(el.get('leader_photo'), Rect2(32, 4, 30, 39))
			_counter(el.get('counter_type'), Rect2(72, 17, 40, 21))
			_counter(el.get('counter_size'), Rect2(72, 18, 40, 21))
			_put(el.get('unit_info'), Vector2(122, 26))
		'card':
			_lay_card('Panel', Rect2(0, 0, CW, 662))
			_catch_plate(Rect2(0, 0, CW, 662))
			_put(el.get('subunit_name'), Vector2(18, 12), Vector2(CW - 18.0 - 30.0 - 40.0 - 10.0, 32))
			_put(el.get('close'), Vector2(CW - 30.0 - 38.0, 12), Vector2(38, 32))
			_fit_in(el.get('photo'), Rect2(18, 58, 286, 150))
			_put(el.get('make_pride'), Vector2(314, 60), Vector2(CW - 18.0 - 314.0, 34))
			_put(el.get('sunk'), Vector2(314, 102), Vector2(CW - 18.0 - 314.0, 34))
			for n in ['unit_experience_land', 'unit_experience_air', 'unit_experience_naval']:
				_fit_in(el.get(n), Rect2(314, 170, CW - 18.0 - 314.0, 30))
			_put(el.get('list'), Vector2(16, 262))
		'cardrow':
			pass
		'sunk':
			_lay_card('Panel', Rect2(0, 0, SW, 500))
			_catch_plate(Rect2(0, 0, SW, 500))
			_put(el.get('close'), Vector2(SW - 30.0 - 38.0, 10), Vector2(38, 32))
			_put(el.get('list'), Vector2(16, 56))
		'sunkrow':
			_counter(el.get('counter_type'), Rect2(8, 9, 40, 21))
			_fit_in(el.get('country'), Rect2(SW - 32.0 - 52.0, 5, 40, 26))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page', 'split': _draw_page()
		'row': _draw_row()
		'card': _draw_card()
		'cardrow': _draw_cardrow()
		'sunk': _draw_sunk()
		'sunkrow': _draw_sunkrow()

func _close_key(n: String):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	_key(r, '', t, false, _st(n).get('held', false))
	var c := r.get_center() - Vector2(0, 1.5 * t)
	var xc := REST.lerp(WHITE, t)
	draw_line(c + Vector2(-6, -6), c + Vector2(6, 6), xc, 2.0)
	draw_line(c + Vector2(-6, 6), c + Vector2(6, -6), xc, 2.0)

func _draw_page():
	var h: float = window.size.y
	if KIND == 'page':
		var title: String = _txt('oob_label').to_upper()
		draw_rect(Rect2(14, 16, 3, 26), RED)
		_text(stencil, title, Vector2(26, 39), _fit(stencil, title, OW - 26.0 - 90.0, 24, 14, 1.4), WHITE, 1.4)
		# The second view's key: two columns side by side.
		var sr := _r('split_button')
		if sr.size.x > 0.0:
			var t: float = light.get('split_button', 0.0)
			var open: bool = int(_st('split_button').get('frame', 1)) == 2
			_key(sr, '', t, false, _st('split_button').get('held', false), open)
			var c := sr.get_center() - Vector2(0, 1.5 * t)
			var col := WHITE if open else REST.lerp(WHITE, t)
			draw_rect(Rect2(c + Vector2(-12, -8), Vector2(10, 16)), col, false, 2.0)
			draw_rect(Rect2(c + Vector2(2, -8), Vector2(10, 16)), col, not open, -1.0 if not open else 2.0)
	else:
		# The second view stands against the first: a hairline where they meet.
		draw_rect(Rect2(0, 10, 2, h - 20.0), Color(0, 0, 0, 0.6))
		var word: String = words['OPENHOI_OOB_SECOND'].to_upper()
		draw_rect(Rect2(14, 16, 3, 26), RED)
		_text(stencil, word, Vector2(26, 39), _fit(stencil, word, OW - 60.0, 24, 14, 1.4), WHITE, 1.4)
	_key_for('collapse_button', words['OPENHOI_OOB_COLLAPSE'].to_upper())
	_key_for('uncollapse_button', words['OPENHOI_OOB_EXPAND'].to_upper())
	_key_for('theatre_forces_button', words['OPENHOI_OOB_THEATRES'].to_upper())
	_key_for('match_views_button', words['OPENHOI_OOB_MATCH'].to_upper())
	_key_for('focus_button', words['OPENHOI_OOB_FOCUS'].to_upper())
	# The tree's well.
	var lr := _r('list')
	var well := Rect2(8, 96, OW - 16.0, max(h - 96.0 - 12.0, 40.0))
	draw_colored_polygon(_cut(well, 10.0), WELL)
	draw_rect(Rect2(well.position, Vector2(well.size.x, 2.0)), Color(0, 0, 0, 0.5))
	_rail('list')

func _draw_row():
	var ind: float = window.position.x
	var d := _st('drag_button')
	var f: int = int(d.get('frame', 1)) - 1
	var kind: int = clamp(f / 2, 0, 6)
	var lit: bool = f % 2 == 1
	var off: bool = d.get('disabled', false)
	var t: float = light.get('drag_button', 0.0)
	var tint: Color = KIND_TINT[kind]
	var r := Rect2(0, 1, RW - ind - 2.0, 44)
	# The branch to the commander's row.
	if _st('openhoi_branch').get('shown', false):
		var bc := Color(1, 1, 1, 0.14)
		draw_line(Vector2(-8, -4), Vector2(-8, 23), bc, 1.0)
		draw_line(Vector2(-8, 23), Vector2(-1, 23), bc, 1.0)
	var base := Color(0.07, 0.072, 0.08, 0.92)
	if lit:
		base = Color(0.16, 0.075, 0.065, 0.96)
	if off:
		base = Color(0.045, 0.045, 0.05, 0.85)
	draw_colored_polygon(_cut(r, 6.0), base.lerp(Color(0.15, 0.1, 0.092, 0.96), t * 0.8))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.05))
	draw_rect(Rect2(r.position.x, r.position.y + 4.0, 3.0, r.size.y - 8.0), tint if not lit else LIT)
	if lit:
		draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 6.0, r.end.y), LIT, 1.0)
	# Open or shut.
	var er := _r('expand_button')
	if er.size.x > 0.0 and _st('expand_button').get('shown', false):
		var et: float = light.get('expand_button', 0.0)
		var open: bool = int(_st('expand_button').get('frame', 1)) == 2
		var c := er.get_center()
		draw_rect(er, Color(0, 0, 0, 0.5))
		draw_rect(er, Color(1, 1, 1, 0.1 + 0.3 * et), false, 1.0)
		var col := REST.lerp(WHITE, et)
		draw_line(c + Vector2(-5, 0), c + Vector2(5, 0), col, 2.0)
		if not open:
			draw_line(c + Vector2(0, -5), c + Vector2(0, 5), col, 2.0)
	var pr := _r('leader_photo')
	if pr.size.x > 0.0:
		draw_rect(pr.grow(1.0), Color(0, 0, 0, 0.6), false, 2.0)
	var name: String = _txt('unit_name')
	_text(text_font, _clip(text_font, name, r.size.x - 122.0 - 8.0, 16), Vector2(122, 21), 16, (OFF if off else REST.lerp(WHITE, 0.5 + 0.5 * max(t, 1.0 if lit else 0.0))))

func _draw_card():
	# The name's slot and the picture's frame.
	_recess(Rect2(14, 10, CW - 14.0 - 30.0 - 38.0 - 14.0, 36), 6.0, 0.9)
	_close_key('close')
	var p := Rect2(18, 58, 286, 150)
	draw_rect(p.grow(4.0), Color(0, 0, 0, 0.75))
	draw_rect(p.grow(4.0), Color(1, 1, 1, 0.1), false, 1.0)
	_key_for('make_pride', words['OPENHOI_BC_PRIDE'].to_upper())
	_key_for('sunk', words['OPENHOI_BC_SUNK'].to_upper())
	# What it is, wrapped.
	var lines := _wrap(text_font, _txt('label'), CW - 36.0, 16)
	for i in range(min(lines.size(), 2)):
		_text(text_font, lines[i], Vector2(18, 232 + 19 * i), 16, REST)
	draw_rect(Rect2(14, 256, CW - 28.0, 1.0), Color(LIT, 0.6))
	_rail('list')

func _draw_cardrow():
	var w: float = size.x
	draw_rect(Rect2(0, 31, w, 1), Color(1, 1, 1, 0.04))
	var label: String = _txt('label')
	var raw: String = _st('value').get('text', '')
	_text(text_font, _clip(text_font, label, w * 0.56, 15), Vector2(8, 21), 15, REST)
	_text(mono, _clip(mono, _plain(raw), w * 0.4, 15), Vector2(w - 8.0, 21), 15, _tone(raw, WHITE), 0.0, 2)

func _draw_sunk():
	var title: String = _txt('label').to_upper()
	if title == '':
		title = words['OPENHOI_BC_SUNK_TITLE'].to_upper()
	draw_rect(Rect2(14, 14, 3, 24), RED)
	_text(stencil, title, Vector2(26, 35), _fit(stencil, title, SW - 26.0 - 80.0, 20, 12, 1.2), WHITE, 1.2)
	_close_key('close')
	var well := Rect2(10, 52, SW - 20.0, 438)
	draw_colored_polygon(_cut(well, 10.0), WELL)
	_rail('list')

func _draw_sunkrow():
	draw_rect(Rect2(0, 33, SW - 32.0, 1), Color(1, 1, 1, 0.04))
	_text(text_font, _clip(text_font, _txt('name'), 150.0, 15), Vector2(56, 22), 15, WHITE)
	_text(text_font, _clip(text_font, _txt('model'), 110.0, 14), Vector2(214, 22), 14, DIM)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name, extra_meta=None):
    meta = {'openhoi_element': '"bare"'}
    meta.update(extra_meta or {})
    return node(name, meta=meta)


def gd_shown(name, extra_meta=None):
    meta = {'openhoi_element': 'true'}
    meta.update(extra_meta or {})
    return node(name, meta=meta)


def gd_list(name, size=None):
    meta = {'openhoi_element': 'true', 'openhoi_bar': '"bare"'}
    if size:
        meta['openhoi_size'] = size
    return node(name, meta=meta)


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n' + \
        '\n'.join(['[node name="Catch" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 0']) + '\n\n'


SIZES = {'cardrow': (408, 32), 'sunkrow': (368, 34)}

SCENES = [
    ('oobbrowser', 'oob_page.tscn', 'page', 'The order of battle'),
    ('oobbrowser/split_window', 'oob_split.tscn', 'split', "The order of battle's second view"),
    ('oob_unit_entry/oob_actual_entry', 'oob_row.tscn', 'row', 'A unit in the order of battle'),
    ('brigade_view', 'bc_card.tscn', 'card', 'The card of a brigade, a ship, a wing or a unit'),
    ('brigade_detail', 'bc_row.tscn', 'cardrow', "A figure on a brigade's card"),
    ('sunk_ships_view', 'bc_sunk.tscn', 'sunk', 'The ships a fleet has sunk'),
    ('sunk_ship', 'bc_sunkrow.tscn', 'sunkrow', 'A ship sunk'),
]


def bodies():
    b = {}
    b['page'] = (plate('Panel') + gd_bare('oob_label') + gd_bare('collapse_button') + gd_bare('uncollapse_button')
                 + gd_bare('theatre_forces_button') + gd_bare('focus_button') + gd_bare('split_button')
                 + gd_list('list') + gd_shown('split_window'))
    b['split'] = (plate('Panel') + gd_bare('collapse_button') + gd_bare('uncollapse_button')
                  + gd_bare('match_views_button') + gd_bare('focus_button') + gd_list('list'))
    b['row'] = (gd_bare('openhoi_branch') + gd_bare('drag_button') + gd_shown('leader_photo') + gd_shown('counter_type')
                + gd_shown('counter_size') + gd_bare('unit_name') + gd_shown('unit_info') + gd_bare('expand_button'))
    b['card'] = (plate('Panel') + gd_shown('photo') + gd_shown('unit_experience_land') + gd_shown('unit_experience_air')
                 + gd_shown('unit_experience_naval') + gd_bare('label')
                 + gd_shown('subunit_name', {'openhoi_picture': 'false'}) + gd_list('list', 'Vector2(408, 390)')
                 + gd_bare('close') + gd_bare('make_pride') + gd_bare('sunk'))
    b['cardrow'] = gd_bare('label') + gd_bare('value')
    b['sunk'] = plate('Panel') + gd_bare('label') + gd_list('list', 'Vector2(368, 424)') + gd_bare('close')
    b['sunkrow'] = gd_shown('counter_type') + gd_shown('country') + gd_bare('name') + gd_bare('model')
    return b


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    size = SIZES.get(kind)
    meta = f'metadata/openhoi_size = Vector2({size[0]}, {size[1]})' if size else ''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_oob"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_oob")
{meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


WORDS = [
    ('OPENHOI_OOB_COLLAPSE', 'Collapse'), ('OPENHOI_OOB_EXPAND', 'Expand all'),
    ('OPENHOI_OOB_THEATRES', 'Theatre forces'), ('OPENHOI_OOB_FOCUS', 'Find selected'),
    ('OPENHOI_OOB_MATCH', 'Match views'), ('OPENHOI_OOB_SECOND', 'Second view'),
    ('OPENHOI_BC_PRIDE', 'Pride of the fleet'), ('OPENHOI_BC_SUNK', 'Ships sunk'),
    ('OPENHOI_BC_SUNK_TITLE', 'Ships sunk'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/oob.csv')
    lines = ["#The order of battle's and the brigade card's own words for OpenHOI3 (interface/openhoi/scenes/oob_*, "
             "bc_*; make_oob_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def strip_motions(root):
    """The DDS-era motions of the order of battle and the cards: the scenes move themselves."""
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    begin = "# BlackICE's own: the unit panel and the order of battle (make_unit_screens.py) - begin"
    end = "# BlackICE's own: the unit panel and the order of battle - end"
    if begin in raw:
        start = raw.index(begin)
        stop = raw.index(end, start)
        stop = raw.index('\n', stop) + 1
        raw = raw[:start] + raw[stop:]
    open(path, 'wb').write(raw.encode('cp1252'))


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        write(out, fname, kind, what, b[kind])
    write_words(root)
    strip_motions(root)
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN oob (make_oob_scenes.py)'
    end = '# END oob'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f)
                       for w, f, _, _ in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(SCENES), 'scenes')


if __name__ == '__main__':
    main()
