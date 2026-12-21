"""The production screen's small windows as scenes (2026-12-19): the confirmation of a building, transports or escorts
ordered; the convoys' settings, the port a new convoy sails from, a convoy's details; the lend-lease's distribution.

Each is an iron plate floating over the middle of the production page, its shadow all round it, coming up with a short
rise and fade: a title in stencil with its red mark, the content in recesses and tiles, the keys at its foot (the order's
a red plate, as the builders' Start production).

Scenes written (interface/openhoi/scenes/):
  dlg_confirm.tscn   confirm_build              dlg_settings.tscn  convoy_settings
  dlg_ports.tscn     convoy_creation_window     dlg_port.tscn      convoy_province_entry (a port's row)
  dlg_details.tscn   convoy_details             dlg_lend.tscn      lendlease_distribution_window
  dlg_lendrow.tscn   lendlease_country_entry (a country's share of the lend-lease)

Usage: python make_dialog_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in the interface's .gui file
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_dialog_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const TOP := 80.0
const RIGHT_ROOM := 404.0
const SIZES := {'confirm': Vector2(420, 560), 'settings': Vector2(440, 370), 'ports': Vector2(380, 500),
	'details': Vector2(470, 500), 'lend': Vector2(470, 540)}
const RESOURCES := ['energy', 'metal', 'raremat', 'oil', 'supplies', 'fuel']
const LIGHTS := ['selected_brigade_green', 'selected_brigade_orange', 'selected_brigade_red']

var appear := 1.0
var motion: Tween
var row_w := 400.0
var search: LineEdit = null   # the ports' search, the scene's own
var query := ''
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_DLG_CONVOYS', 'OPENHOI_DLG_PORTS', 'OPENHOI_DLG_LEND', 'OPENHOI_DLG_CARGO',
		'OPENHOI_DLG_SHIPS', 'OPENHOI_DLG_NO_LEND', 'OPENHOI_BUILD_PRACTICALS', 'OPENHOI_DLG_AUTOMATION',
		'OPENHOI_DLG_NEW', 'OPENHOI_DLG_SEARCH', 'OPENHOI_DLG_COUNT'])

func _ready():
	_collect(self)
	if SIZES.has(KIND):
		appear = 0.0
	search = get_node_or_null('Search')
	if search != null:
		# A field of the scene's own: no box of its own, the scene draws the recess it sits in.
		for style in ['normal', 'focus', 'read_only']:
			search.add_theme_stylebox_override(style, StyleBoxEmpty.new())
		search.add_theme_font_override('font', text_font)
		search.add_theme_font_size_override('font_size', 16)
		search.add_theme_color_override('font_color', WHITE)
		search.add_theme_color_override('font_placeholder_color', DIM)
		search.add_theme_color_override('caret_color', LIT)
		search.add_theme_color_override('selection_color', Color(LIT, 0.35))
		search.placeholder_text = words['OPENHOI_DLG_SEARCH']
		search.text_changed.connect(_searched)

# The ports listed as the search has it: those whose name holds what is typed, without case.
func _searched(text: String):
	query = text.strip_edges().to_lower()
	var l = el.get('list')
	if l == null:
		return
	if query == '':
		l.ClearFilter()
	else:
		l.Filter(Callable(self, '_port_kept'))

func _port_kept(entry) -> bool:
	return _plain(String(entry.GetText('name'))).to_lower().contains(query)

func _plate_kind() -> bool:
	return SIZES.has(KIND)

# Shown: up out of a little below, fading in.
func _notification(what):
	if not _plate_kind() or what != NOTIFICATION_VISIBILITY_CHANGED or not is_visible_in_tree():
		return
	laid = 0
	if search != null:
		search.text = ''
		query = ''
	if motion != null:
		motion.kill()
	appear = 0.0
	motion = create_tween()
	motion.tween_property(self, 'appear', 1.0, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func _origin() -> Vector2:
	return Engine.get_meta('bi_prod_origin', Vector2(0, 97))

# The plate, in the page's coordinates: about the middle of the page; the ports' list beside the convoys' settings.
func _box() -> Rect2:
	var view := get_viewport_rect().size
	var right: float = view.x - RIGHT_ROOM - _origin().x
	var foot: float = view.y - _origin().y - 17.0
	var size: Vector2 = SIZES.get(KIND, Vector2(400, 400))
	var c := Vector2(right / 2.0, TOP + (foot - TOP) / 2.0)
	if KIND == 'ports':
		var s: Vector2 = SIZES['settings']
		return Rect2(Vector2(c.x + s.x / 2.0 + 16.0, c.y - s.y / 2.0), size)
	return Rect2(c - size / 2.0, size)

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if _plate_kind():
		global_position = _origin() + Vector2(0, 12.0 * (1.0 - appear))
		modulate.a = appear
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	if laid < 12:
		laid += 1
		_lay_out()
	_ease_lights(delta)
	queue_redraw()

func _list_width() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return row_w

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	if _plate_kind():
		var b := _box()
		if plates.has('Plate'):
			var p: ColorRect = plates['Plate']
			var shadow := 22.0
			p.position = b.position - Vector2(shadow, shadow)
			p.size = b.size + Vector2(shadow, shadow) * 2.0
			p.material.set_shader_parameter('size', p.size)
			p.material.set_shader_parameter('open', Vector4(1, 1, 1, 1))
			p.material.set_shader_parameter('shadow', shadow)
			p.material.set_shader_parameter('cut', 18.0)
			p.material.set_shader_parameter('corner', 2.0)
	match KIND:
		'confirm': _lay_confirm()
		'settings': _lay_settings()
		'ports': _lay_ports()
		'details': _lay_details()
		'lend': _lay_lend()
		'port':
			row_w = _list_width()
			_put(el.get('select'), Vector2(0, 1), Vector2(row_w, 30))
		'lendrow':
			row_w = _list_width()
			var bar = el.get('actual_slider')
			if bar != null:
				_put(bar, Vector2(46, 34), Vector2(row_w - 46.0 - 84.0, 16))
			_put(el.get('cancel'), Vector2(row_w - 28.0, 8), Vector2(22, 22))

# The keys at a plate's foot: one at the left, the other - the order, red - at the right.
func _lay_foot(left: String, right: String):
	var b := _box()
	var w := (b.size.x - 40.0 - 12.0) / 2.0
	if left != '':
		_put(el.get(left), Vector2(b.position.x + 20.0, b.end.y - 62.0), Vector2(w, 42))
	if right != '':
		_put(el.get(right), Vector2(b.end.x - 20.0 - w, b.end.y - 62.0), Vector2(w, 42))

func _lay_steppers(y: float, rows: Array):
	var b := _box()
	for i in range(rows.size()):
		var r: Array = rows[i]
		_put(el.get(r[0]), Vector2(b.end.x - 20.0 - 124.0, y + i * 36.0), Vector2(30, 28))
		_put(el.get(r[1]), Vector2(b.end.x - 20.0 - 30.0, y + i * 36.0), Vector2(30, 28))

func _lay_confirm():
	var b := _box()
	_fit_in(el.get('photo'), Rect2(b.position.x + 20.0, b.position.y + 60.0, b.size.x - 40.0, 150.0))
	_lay_steppers(b.position.y + 228.0, [['serial_minus', 'serial_plus'], ['parallel_minus', 'parallell_plus']])
	_fit_in(el.get('on_complete_icon'), Rect2(b.position.x + 140.0, b.position.y + 378.0, 40, 40))
	_lay_foot('cancel', 'accept')

func _lay_settings():
	var b := _box()
	for i in range(3):
		_put(el.get(['auto_resource', 'auto_supply', 'auto_maintain'][i]), Vector2(b.end.x - 20.0 - 52.0, b.position.y + 86.0 + i * 38.0), Vector2(40, 20))
	var w := (b.size.x - 40.0 - 12.0) / 2.0
	_put(el.get('create_resource'), Vector2(b.position.x + 20.0, b.position.y + 238.0), Vector2(w, 36))
	_put(el.get('create_supply'), Vector2(b.end.x - 20.0 - w, b.position.y + 238.0), Vector2(w, 36))
	_lay_foot('', 'close')

func _lay_ports():
	var b := _box()
	_put(el.get('cancel'), Vector2(b.end.x - 20.0 - 30.0, b.position.y + 14.0), Vector2(30, 30))
	if search != null:
		search.position = Vector2(b.position.x + 50.0, b.position.y + 64.0)
		search.size = Vector2(b.size.x - 74.0, 30.0)
	var l = el.get('list')
	if l != null:
		_put(l, Vector2(b.position.x + 18.0, b.position.y + 112.0))
		l.Resize(Vector2(b.size.x - 36.0 - 10.0, b.size.y - 112.0 - 46.0))

func _lay_details():
	var b := _box()
	var tw := (b.size.x - 40.0 - 16.0) / 3.0
	for i in range(RESOURCES.size()):
		var t := Rect2(b.position.x + 20.0 + (i % 3) * (tw + 8.0), b.position.y + 176.0 + (i / 3) * 62.0, tw, 54.0)
		var n: String = RESOURCES[i]
		_fit_in(el.get(n + '_icon'), Rect2(t.position.x + 8.0, t.position.y + 8.0, 22, 22))
		_put(el.get('ship_' + n), Vector2(t.end.x - 48.0, t.position.y + 8.0), Vector2(40, 20))
	for i in range(2):
		var n2: String = ['transports', 'escorts'][i]
		var y := b.position.y + 318.0 + i * 38.0
		_fit_in(el.get(n2 + '_icon'), Rect2(b.position.x + 22.0, y, 34, 28))
		_put(el.get(n2 + '_minus'), Vector2(b.end.x - 20.0 - 124.0, y), Vector2(30, 28))
		_put(el.get(n2 + '_plus'), Vector2(b.end.x - 20.0 - 30.0, y), Vector2(30, 28))
	_lay_foot('cancel', 'close')

func _lay_lend():
	var b := _box()
	var l = el.get('country_list')
	if l != null:
		_put(l, Vector2(b.position.x + 16.0, b.position.y + 58.0))
		l.Resize(Vector2(b.size.x - 32.0 - 10.0, b.size.y - 58.0 - 80.0))
	_lay_foot('', 'close')

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'confirm': _draw_confirm()
		'settings': _draw_settings()
		'ports': _draw_ports()
		'details': _draw_details()
		'lend': _draw_lend()
		'port': _draw_port()
		'lendrow': _draw_lendrow()

# A plate's head: the title in stencil with its red mark and a line under it.
func _head(title: String, note := ''):
	var b := _box()
	draw_rect(Rect2(b.position.x, b.position.y + 16.0, 3.0, 26.0), RED)
	var t := title.to_upper()
	_text(stencil, t, Vector2(b.position.x + 20.0, b.position.y + 38.0), _fit(stencil, t, b.size.x - 90.0, 24, 12, 1.0), WHITE, 1.0)
	if note != '':
		_text(mono, note, Vector2(b.position.x + 20.0, b.position.y + 58.0), _fit(mono, note, b.size.x - 40.0, 11, 8, 1.0), DIM, 1.0)
	draw_line(Vector2(b.position.x + 16.0, b.position.y + 48.0), Vector2(b.end.x - 16.0, b.position.y + 48.0), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(b.position.x + 16.0, b.position.y + 48.0), Vector2(b.position.x + 72.0, b.position.y + 48.0), RED, 1.0)

# The order's key, a red plate, as the builders' Start production.
func _red_key(n: String):
	var ar := _r(n)
	if ar.size.x <= 0.0:
		return
	var s := _st(n)
	var t: float = light.get(n, 0.0)
	var off: bool = s.get('disabled', false)
	var lift := 2.0 * t - (1.0 if s.get('held', false) else 0.0)
	var k := Rect2(ar.position.x, ar.position.y - lift, ar.size.x, ar.size.y)
	draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 3.0 + lift), k.size), 8.0), Color(0, 0, 0, 0.45))
	var base := Color(0.07, 0.07, 0.075, 0.95) if off else Color(0.42, 0.06, 0.045, 0.98).lerp(Color(0.62, 0.09, 0.06, 0.99), t)
	draw_colored_polygon(_cut(k, 8.0), base)
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.12 + 0.1 * t))
	var word: String = _plain(s.get('text', '')).to_upper()
	_text(stencil, word, Vector2(k.get_center().x, k.get_center().y + 8.0), _fit(stencil, word, k.size.x - 24.0, 20, 11, 1.5), OFF if off else WHITE, 1.5, 1)

# A label at the left and a stepper's value between its keys at the right.
func _stepper_row(label: String, value: String, minus: String, plus: String, y: float):
	var b := _box()
	var lw: String = _txt(label).to_upper()
	_text(mono, lw, Vector2(b.position.x + 22.0, y + 19.0), _fit(mono, lw, b.size.x - 190.0, 12, 8, 2.0), REST, 2.0)
	_recess(Rect2(b.end.x - 20.0 - 92.0, y, 60.0, 28.0), 4.0)
	var raw: String = _st(value).get('text', '')
	_text(mono, _plain(raw), Vector2(b.end.x - 20.0 - 62.0, y + 20.0), _fit(mono, _plain(raw), 56.0, 15, 9), _tone(raw, WHITE), 0.0, 1)
	_pm(minus, false)
	_pm(plus, true)

func _draw_confirm():
	var b := _box()
	_head(_txt('label'))
	_recess(Rect2(b.position.x + 20.0, b.position.y + 60.0, b.size.x - 40.0, 150.0), 8.0, 0.7)
	_stepper_row('serial_label', 'serial_value', 'serial_minus', 'serial_plus', b.position.y + 228.0)
	_stepper_row('paralell_label', 'paralell_value', 'parallel_minus', 'parallell_plus', b.position.y + 264.0)
	var lamp := DIM
	for i in range(LIGHTS.size()):
		if _st(LIGHTS[i]).get('shown', false):
			lamp = [GOOD, MID, BAD][i]
	var tw := (b.size.x - 40.0 - 8.0) / 2.0
	for i in range(2):
		var n: String = ['ic_cost', 'build_time'][i]
		var t := Rect2(b.position.x + 20.0 + i * (tw + 8.0), b.position.y + 306.0, tw, 54.0)
		_tile(t)
		if i == 0:
			draw_rect(Rect2(t.position.x, t.position.y + 5.0, 3.0, t.size.y - 10.0), lamp)
		var lw: String = _txt(n + '_label').to_upper()
		_text(mono, lw, Vector2(t.position.x + 12.0, t.position.y + 16.0), _fit(mono, lw, tw - 20.0, 9, 6, 1.5), DIM, 1.5)
		var raw: String = _st(n + '_value').get('text', '')
		_text(mono, _plain(raw), Vector2(t.position.x + 12.0, t.position.y + 42.0), _fit(mono, _plain(raw), tw - 20.0, 19, 10, 0.5), _tone(raw, WHITE), 0.5)
	var pw: String = words['OPENHOI_BUILD_PRACTICALS'].to_upper()
	_text(mono, pw, Vector2(b.position.x + 22.0, b.position.y + 403.0), 10, DIM, 2.0)
	_recess(Rect2(b.position.x + 130.0, b.position.y + 372.0, b.size.x - 150.0, 52.0), 6.0, 0.55)
	var imp: String = _txt('on_complete_impact')
	if imp != '':
		_text(mono, imp, Vector2(b.position.x + 192.0, b.position.y + 404.0), 16, GOOD, 0.5)
	_key_for('cancel')
	_red_key('accept')

func _draw_settings():
	var b := _box()
	_head(words['OPENHOI_DLG_CONVOYS'])
	# What runs by itself: a strip a switch, its words at the left.
	_text(mono, words['OPENHOI_DLG_AUTOMATION'].to_upper(), Vector2(b.position.x + 22.0, b.position.y + 72.0), 9, DIM, 2.5)
	for i in range(3):
		var y := b.position.y + 80.0 + i * 38.0
		var n: String = ['auto_resource', 'auto_supply', 'auto_maintain'][i]
		var label: String = ['a_r_label', 'a_s_label', 'a_m_label'][i]
		var t: float = light.get(n, 0.0)
		var on: bool = _st(n).get('checked', false)
		var strip_r := Rect2(b.position.x + 16.0, y, b.size.x - 32.0, 32.0)
		_tile(strip_r, 5.0)
		draw_rect(Rect2(strip_r.position.x, strip_r.position.y + 5.0, 2.0, strip_r.size.y - 10.0), LIT if on else Color(1, 1, 1, 0.12))
		var word: String = _txt(label)
		_text(text_font, _clip(text_font, word, b.size.x - 110.0, 15), Vector2(b.position.x + 28.0, y + 21.0), 15, (WHITE if on else REST).lerp(WHITE, t))
		_switch(n, '', 0.0)
	# A convoy made by hand: the two keys under their heading.
	_text(mono, words['OPENHOI_DLG_NEW'].to_upper(), Vector2(b.position.x + 22.0, b.position.y + 230.0), 9, DIM, 2.5)
	_key_for('create_resource', '', true)
	_key_for('create_supply', '', true)
	_key_for('close')

func _draw_ports():
	var b := _box()
	_head(_txt('title'))
	# The search: a recess with a glass drawn at its left, the field in it.
	var sr := Rect2(b.position.x + 18.0, b.position.y + 62.0, b.size.x - 36.0, 34.0)
	_recess(sr, 6.0)
	var focused: bool = search != null and search.has_focus()
	draw_line(Vector2(sr.position.x, sr.end.y), Vector2(sr.end.x - 6.0, sr.end.y), Color(LIT, 0.9 if focused else 0.25), 1.0)
	var g := Vector2(sr.position.x + 17.0, sr.get_center().y - 1.0)
	draw_arc(g, 6.0, 0.0, TAU, 16, (WHITE if focused else DIM), 2.0)
	draw_line(g + Vector2(4.5, 4.5), g + Vector2(9.0, 9.0), (WHITE if focused else DIM), 2.5)
	# How many are listed, at the foot.
	var l = el.get('list')
	if l != null:
		var count: String = words['OPENHOI_DLG_COUNT'].to_upper() + '  ' + str(l.Count)
		_text(mono, count, Vector2(b.position.x + 22.0, b.end.y - 18.0), 10, DIM, 2.0)
	draw_line(Vector2(b.position.x + 16.0, b.end.y - 38.0), Vector2(b.end.x - 16.0, b.end.y - 38.0), Color(1, 1, 1, 0.05), 1.0)
	var cr := _r('cancel')
	if cr.size.x > 0.0:
		var t: float = light.get('cancel', 0.0)
		_key(cr, '', t, false, _st('cancel').get('held', false))
		var c := cr.get_center() - Vector2(0, 1.5 * t)
		draw_line(c + Vector2(-5, -5), c + Vector2(5, 5), REST.lerp(WHITE, t), 2.0)
		draw_line(c + Vector2(-5, 5), c + Vector2(5, -5), REST.lerp(WHITE, t), 2.0)
	_rail('list')

func _draw_details():
	var b := _box()
	_head(_txt('convoys_running'), _txt('convoys_available'))
	# The route: whence and whither.
	var from: String = _txt('from_name')
	var to: String = _txt('to_name')
	var r := Rect2(b.position.x + 20.0, b.position.y + 76.0, b.size.x - 40.0, 78.0)
	_tile(r)
	_text(stencil, _clip(stencil, from.to_upper(), r.size.x - 30.0, 20), Vector2(r.position.x + 14.0, r.position.y + 30.0), 20, WHITE, 1.0)
	_text(stencil, _clip(stencil, to.to_upper(), r.size.x - 50.0, 20), Vector2(r.position.x + 40.0, r.position.y + 64.0), 20, WHITE, 1.0)
	draw_polyline(PackedVector2Array([Vector2(r.position.x + 18.0, r.position.y + 38.0), Vector2(r.position.x + 18.0, r.position.y + 57.0), Vector2(r.position.x + 32.0, r.position.y + 57.0)]), LIT, 2.0)
	_chevron(Vector2(r.position.x + 30.0, r.position.y + 57.0), 1.0, LIT)
	# The cargo: a tile a good, what it carries and whether it ships it.
	_text(mono, words['OPENHOI_DLG_CARGO'].to_upper(), Vector2(b.position.x + 22.0, b.position.y + 170.0), 9, DIM, 2.0)
	var tw := (b.size.x - 40.0 - 16.0) / 3.0
	for i in range(RESOURCES.size()):
		var t := Rect2(b.position.x + 20.0 + (i % 3) * (tw + 8.0), b.position.y + 176.0 + (i / 3) * 62.0, tw, 54.0)
		var n: String = RESOURCES[i]
		_tile(t)
		var raw: String = _st(n + '_value').get('text', '')
		_text(mono, _plain(raw), Vector2(t.position.x + 10.0, t.position.y + 44.0), _fit(mono, _plain(raw), tw - 20.0, 15, 9, 0.5), _tone(raw, WHITE), 0.5)
		_switch('ship_' + n, '', 0.0)
	# The ships: transports and escorts, each a stepper.
	_text(mono, words['OPENHOI_DLG_SHIPS'].to_upper(), Vector2(b.position.x + 22.0, b.position.y + 312.0), 9, DIM, 2.0)
	for i in range(2):
		var n2: String = ['transports', 'escorts'][i]
		var y := b.position.y + 318.0 + i * 38.0
		_recess(Rect2(b.end.x - 20.0 - 92.0, y, 60.0, 28.0), 4.0)
		var raw2: String = _st(n2 + '_value').get('text', '')
		_text(mono, _plain(raw2), Vector2(b.end.x - 20.0 - 62.0, y + 20.0), _fit(mono, _plain(raw2), 56.0, 15, 9), _tone(raw2, WHITE), 0.0, 1)
		_pm(n2 + '_minus', false)
		_pm(n2 + '_plus', true)
	_red_key('cancel')
	_key_for('close')

func _draw_lend():
	var b := _box()
	_head(words['OPENHOI_DLG_LEND'])
	_recess(Rect2(b.position.x + 16.0, b.position.y + 56.0, b.size.x - 32.0, b.size.y - 56.0 - 76.0), 6.0, 0.5)
	_rail('country_list')
	_key_for('close')

func _draw_port():
	var t: float = light.get('select', 0.0)
	var r := Rect2(0, 1, row_w, 30)
	draw_rect(r, Color(1, 1, 1, 0.018))
	_strip(r, t)
	_chevron(Vector2(14 + 2.0 * t, 16), 1.0, Color(LIT, 0.35 + 0.65 * t))
	_text(text_font, _clip(text_font, _txt('name'), row_w - 44.0, 17), Vector2(30, 22), 17, REST.lerp(WHITE, t))

func _draw_lendrow():
	var w := row_w
	var fs := _st('flag')
	_strip(Rect2(0, 0, w, 56), 0.0)
	var f := Rect2(8, 8, 30, 20)
	draw_rect(f.grow(2.0), Color(0, 0, 0, 0.8))
	if fs.get('flag') != null:
		draw_texture_rect(fs.get('flag'), f, false)
	_text(text_font, _clip(text_font, _txt('country_name'), w - 150.0, 16), Vector2(46, 22), 16, WHITE)
	var raw: String = _st('actual_IC').get('text', '')
	_text(mono, _plain(raw), Vector2(w - 38.0, 48), 16, _tone(raw, WHITE), 0.5, 2)
	var bar = el.get('actual_slider')
	if bar != null:
		var br := _rect_of(bar)
		if br.size.x > 0.0:
			var s: Dictionary = window.StateOf(bar)
			var t: float = 1.0 if (s.get('hovered', false) or s.get('held', false)) else 0.0
			var groove := Rect2(br.position.x + 10.0, br.get_center().y - 3.0, br.size.x - 20.0, 6.0)
			draw_rect(groove.grow(1.0), Color(SLOT, 0.95))
			var knob = bar.get_node_or_null('Slider')
			var kx := groove.position.x + groove.size.x * float(s.get('value', 0.0))
			if knob != null and knob.is_visible_in_tree():
				kx = _rect_of(knob).get_center().x
			draw_rect(Rect2(groove.position, Vector2(max(kx - groove.position.x, 0.0), groove.size.y)), RED.lerp(LIT, t))
			var kn := Rect2(kx - 5.0, groove.get_center().y - 8.0, 10.0, 16.0)
			draw_rect(kn, Color(0.16, 0.165, 0.18).lerp(Color(0.26, 0.2, 0.18), t))
			draw_rect(Rect2(kn.position.x + 4.0, kn.position.y + 4.0, 2.0, kn.size.y - 8.0), LIT)
	var xr := _r('cancel')
	if xr.size.x > 0.0:
		var t2: float = light.get('cancel', 0.0)
		_key(xr, '', t2, false, _st('cancel').get('held', false))
		var c := xr.get_center() - Vector2(0, 1.5 * t2)
		var xc := Color(BAD, 0.7).lerp(LIT.lightened(0.2), t2)
		draw_line(c + Vector2(-4, -4), c + Vector2(4, 4), xc, 2.0)
		draw_line(c + Vector2(-4, 4), c + Vector2(4, -4), xc, 2.0)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name):
    return node(name, meta={'openhoi_element': '"bare"'})


def gd_shown(name, extra=None):
    meta = {'openhoi_element': 'true'}
    meta.update(extra or {})
    return node(name, meta=meta)


def gd_list(name):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"'})


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


RES = ['energy', 'metal', 'raremat', 'oil', 'supplies', 'fuel']


def search_field():
    return '\n'.join(['[node name="Search" type="LineEdit" parent="."]', 'layout_mode = 0', 'offset_right = 300.0',
                      'offset_bottom = 30.0', 'mouse_filter = 0', 'clear_button_enabled = false']) + '\n\n'


def bodies():
    confirm = plate('Plate') + ''.join(gd_bare(n) for n in [
        'label', 'selected_brigade_green', 'selected_brigade_orange', 'selected_brigade_red', 'ic_cost_label',
        'ic_cost_value', 'build_time_label', 'build_time_value', 'accept', 'cancel', 'serial_plus', 'serial_minus',
        'serial_label', 'serial_value', 'parallell_plus', 'parallel_minus', 'paralell_label', 'paralell_value',
        'on_complete_frame', 'on_complete_impact'])
    confirm += gd_shown('photo') + gd_shown('on_complete_icon')
    settings = plate('Plate') + ''.join(gd_bare(n) for n in [
        'auto_resource', 'a_r_label', 'auto_supply', 'a_s_label', 'auto_maintain', 'a_m_label', 'create_resource',
        'create_supply', 'close'])
    ports = plate('Plate') + gd_bare('title') + gd_list('list') + gd_bare('cancel') + search_field()
    details = plate('Plate') + ''.join(gd_bare(n) for n in [
        'convoys_running', 'convoys_available', 'from_name', 'to_name', 'cancel', 'close', 'transports_minus',
        'transports_plus', 'transports_value', 'escorts_minus', 'escorts_plus', 'escorts_value'])
    details += ''.join(gd_bare(n + '_value') + gd_bare('ship_' + n) + gd_shown(n + '_icon') for n in RES)
    details += gd_shown('transports_icon') + gd_shown('escorts_icon')
    lend = plate('Plate') + gd_list('country_list') + gd_bare('close')
    lendrow = ''.join(gd_bare(n) for n in ['lendlease_entry', 'flag', 'country_name', 'actual_slider', 'actual_IC',
                                           'cancel'])
    return {'confirm': confirm, 'settings': settings, 'ports': ports, 'details': details, 'lend': lend,
            'port': gd_bare('select') + gd_bare('name'), 'lendrow': lendrow}


SCENES = [
    ('confirm_build', 'dlg_confirm.tscn', 'confirm', None, 'The confirmation of a building, transports or escorts'),
    ('convoy_settings', 'dlg_settings.tscn', 'settings', None, 'The convoys\' settings'),
    ('convoy_creation_window', 'dlg_ports.tscn', 'ports', None, 'The ports a new convoy may sail from'),
    ('convoy_province_entry', 'dlg_port.tscn', 'port', 'Vector2(300, 32)', 'A port\'s row'),
    ('convoy_details', 'dlg_details.tscn', 'details', None, 'A convoy\'s details'),
    ('lendlease_distribution_window', 'dlg_lend.tscn', 'lend', None, 'The lend-lease\'s distribution'),
    ('lendlease_country_entry', 'dlg_lendrow.tscn', 'lendrow', 'Vector2(400, 56)', 'A country\'s share of the lend-lease'),
]

WORDS = [
    ('OPENHOI_DLG_CONVOYS', 'Convoys'), ('OPENHOI_DLG_PORTS', 'The port it sails from'),
    ('OPENHOI_DLG_LEND', 'Lend-lease'), ('OPENHOI_DLG_CARGO', 'Cargo'), ('OPENHOI_DLG_SHIPS', 'Ships'),
    ('OPENHOI_DLG_NO_LEND', 'Nobody receives lend-lease'), ('OPENHOI_DLG_AUTOMATION', 'Run by themselves'),
    ('OPENHOI_DLG_NEW', 'A new convoy'), ('OPENHOI_DLG_SEARCH', 'Search the ports'), ('OPENHOI_DLG_COUNT', 'Ports listed'),
]


PROBE_ON = os.environ.get('BI_PROBE') == '1'


def probe(src):
    if not PROBE_ON:
        return src
    src = src.replace('func _draw():\n', 'func _draw():\n\tvar probe_t := Time.get_ticks_usec()\n\t_draw_probed()\n\tget_tree().root.set_meta(\'probe_draw\', get_tree().root.get_meta(\'probe_draw\', 0) + Time.get_ticks_usec() - probe_t)\n\nfunc _draw_probed():\n', 1)
    src = src.replace('func _process(delta):\n', 'func _process(delta):\n\tvar probe_t := Time.get_ticks_usec()\n\t_process_probed(delta)\n\tget_tree().root.set_meta(\'probe_proc\', get_tree().root.get_meta(\'probe_proc\', 0) + Time.get_ticks_usec() - probe_t)\n\nfunc _process_probed(delta):\n', 1)
    return src


def write(out, fname, kind, size, what, body):
    src = esc(probe(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what)))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_dlg"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_dlg")
{('metadata/openhoi_size = ' + size) if size else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, size, what in SCENES:
        write(out, fname, kind, size, what, b[kind])
    path = os.path.join(root, 'localisation/openhoi/dialogs.csv')
    lines = ["#The production screen's small windows' own words for OpenHOI3 (interface/openhoi/scenes/dlg_*.tscn, "
             "make_dialog_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN production dialogs (make_dialog_scenes.py)'
    end = '# END production dialogs'
    # Every copy of the block taken out, each up to its own end, before it is written again.
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (s[0], s[1])
                       for s in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(SCENES), 'scenes')


if __name__ == '__main__':
    main()
