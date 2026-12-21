"""The theatres screen as scenes (2026-12-20): the page hung from the screens' tabs, as wide as the screen up to the
minimap's plate, as the other country screens are, in three columns:

  the left    01 our theatres, 02 the allied theatres - a row each: the headquarters' shield and name and how its
              plan's power stands (the whole row chooses it)
  the head    03 the chosen theatre across the other two columns - its shield, its name, its three stances with the
              game's own icons, and Go to
  the middle  04 its fronts - a card each: the front's name, the game's picture of it, the stance key, the odds, what it
              needs and its Build key, and Go to
  the right   05 orders - the theatre's immediate needs and Build, its objectives and its current operation;
              06 forces - a row a type, with the game's counter

Scenes written (interface/openhoi/scenes/):
  th_page.tscn     country_theatres          th_row.tscn     theatre_entry
  th_chosen.tscn   selected_theatre          th_front.tscn   area_entry
  th_forces.tscn   openhoi_theatre_forces    th_force.tscn   openhoi_theatre_force_entry

The chosen theatre's window and the forces' window stand at the page's own origin with the page's size, so they lay out
by the same columns (_geo). The page draws every section's well and head; the panels draw what is in them. What they
say to each other goes through Engine metas (bi_th_*).

Usage: python make_theatre_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/country_theatres.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_theatre_scenes.py - change that, not this). The engine
# builds the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script
# from how each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const M := 18.0
const GAP := 16.0
const TOP := 80.0
const EDGE := 16.0
const RIGHT_ROOM := 404.0
const H_HEAD := 150.0
const H_ORDERS := 330.0
const ROW_H := 56.0
const CARD_H := 186.0
const FORCE_H := 34.0
# BlackICE's Readiness, at the foot of the left column (script/openhoi/windows/bice/readiness.lua).
const READY_H := 262.0
const STANCES := [['land_stance', 'land_stance_icon', 'OPENHOI_TH_LAND'], ['air_stance', 'air_stance_icon', 'OPENHOI_TH_AIR'],
	['naval_stance', 'naval_stance_icon', 'OPENHOI_TH_NAVAL']]

var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var going := false
var sweep := 1.0
var lit_names := []     # what lights under the pointer here
var last_sig := ''      # what the scene last drew from: drawn again only when it changes
var top_said := -1.0
var chosen_said := ''
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_TH_OURS', 'OPENHOI_TH_ALLIED', 'OPENHOI_TH_THEATRE',
		'OPENHOI_TH_FRONTS', 'OPENHOI_TH_ORDERS', 'OPENHOI_TH_FORCES', 'OPENHOI_TH_LAND', 'OPENHOI_TH_AIR',
		'OPENHOI_TH_NAVAL', 'OPENHOI_TH_ODDS_1', 'OPENHOI_TH_ODDS_2', 'OPENHOI_TH_ODDS_3', 'OPENHOI_TH_NONE_OURS',
		'OPENHOI_TH_NONE_ALLIED', 'OPENHOI_TH_NO_FRONTS', 'OPENHOI_TH_NO_FORCES', 'OPENHOI_TH_STANCE',
		'OPENHOI_TH_NEEDS', 'OPENHOI_TH_TYPES'])

func _ready():
	_collect(self)
	if KIND == 'page':
		drop = 1.0
	match KIND:
		'page': lit_names = ['close_button']
		'row': lit_names = ['background_button']
		'chosen': lit_names = ['goto_button', 'build']
		'front': lit_names = ['stance', 'goto_button', 'build']

func _is_row() -> bool:
	return KIND in ['row', 'front', 'force']

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	if KIND != 'page':
		set_process(is_visible_in_tree())
		last_sig = ''
		laid = 0
		return
	_page_shown()

# The page shown: it drops from under the screens' tabs, as a sheet pulled down by its bookmark; its sections' red lines
# drawn out after it lands.
func _page_shown():
	if not is_visible_in_tree():
		return
	laid = 0
	if motion != null:
		motion.kill()
	if going:
		going = false
	else:
		drop = 1.0
		sweep = 0.0
		position.y = -_height() - 40.0
	motion = create_tween()
	motion.tween_property(self, 'drop', 0.0, 0.34).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	motion.tween_property(self, 'sweep', 1.0, 0.45).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

# Hidden: the engine holds the window on the screen as long as this says.
func openhoi_going() -> float:
	if KIND != 'page':
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'drop', 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_callback(func(): going = false)
	return 0.25

func _top_y() -> float:
	if KIND == 'page':
		return window.global_position.y
	return float(Engine.get_meta('bi_th_top', 97.0))

func _height() -> float:
	return get_viewport_rect().size.y - _top_y()

# ---------------------------------------------------------------------------------------------------------------------
# The columns, the same for the page and every panel in it: the theatres, the fronts and the orders with the forces;
# the chosen theatre's head over the two last. Wider screens widen every column alike.

func _geo() -> Array:
	var right: float = get_viewport_rect().size.x - RIGHT_ROOM - window.global_position.x
	var k: float = clamp((right - 2.0 * M - 2.0 * GAP) / 1450.0, 0.85, 1.7)
	var aw: float = 330.0 * k
	var ax := M
	var bx: float = ax + aw + GAP
	var rest: float = right - M - bx - GAP
	var bw: float = rest * 0.55
	var cx: float = bx + bw + GAP
	var cw: float = right - M - cx
	var foot: float = _height() - 17.0
	return [ax, aw, bx, bw, cx, cw, foot, right]

func _ours_rect() -> Rect2:
	var g := _geo()
	var h: float = (g[6] - TOP - GAP - (READY_H + GAP if has_node('BiceReadiness') else 0.0)) * 0.5
	return Rect2(g[0], TOP, g[1], h)

func _allied_rect() -> Rect2:
	var g := _geo()
	var o := _ours_rect()
	var y: float = o.end.y + GAP
	var foot: float = g[6] - (READY_H + GAP if has_node('BiceReadiness') else 0.0)
	return Rect2(g[0], y, g[1], foot - y)

func _ready_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[0], g[6] - READY_H, g[1], READY_H)

func _head_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[2], TOP, g[4] + g[5] - g[2], H_HEAD)

func _fronts_rect() -> Rect2:
	var g := _geo()
	var y := TOP + H_HEAD + GAP
	return Rect2(g[2], y, g[3], g[6] - y)

func _orders_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[4], TOP + H_HEAD + GAP, g[5], H_ORDERS)

func _forces_rect() -> Rect2:
	var g := _geo()
	var y := TOP + H_HEAD + GAP + H_ORDERS + GAP
	return Rect2(g[4], y, g[5], g[6] - y)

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
	var moved := _lights(delta)
	if KIND == 'page':
		position.y = -drop * (_height() + 40.0)
		var top: float = window.global_position.y
		if top != top_said:
			top_said = top
			Engine.set_meta('bi_th_top', top)
	if KIND == 'chosen':
		var said: String = _txt('title') + '|' + String(_st('country_icon').get('country', ''))
		if said != chosen_said:
			chosen_said = said
			Engine.set_meta('bi_th_chosen', said)
	var sig := _sig()
	if moved or sig != last_sig:
		last_sig = sig
		queue_redraw()

func _lights(delta: float) -> bool:
	var moved := false
	for n in lit_names:
		var s := _st(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var to := 1.0 if over else 0.0
		var v: float = light.get(n, 0.0)
		var nv: float = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
		if nv != v:
			light[n] = nv
			moved = true
	return moved

func _held() -> int:
	var held := 0
	for i in range(lit_names.size()):
		if _st(lit_names[i]).get('held', false):
			held += 1 << i
	return held

func _count(n: String) -> int:
	var l = el.get(n)
	return l.Count if l != null else 0

# What the scene draws from, as one string.
func _sig() -> String:
	match KIND:
		'page':
			return '%s|%s|%s|%d|%d|%d|%s|%s' % [drop, sweep, _txt('headline_theatres'), _held(), _count('my_theatres'),
				_count('allied_theatres'), _st('my_theatres').get('value', 0.0), _st('allied_theatres').get('value', 0.0)]
		'row':
			return '%s|%s|%s|%s|%d|%s' % [_txt('title'), _st('country_icon').get('country', ''),
				_st('theatre_plupp').get('frame', 0), Engine.get_meta('bi_th_chosen', ''), _held(), _list_width()]
		'chosen':
			var s := ''
			for n in ['title', 'land_stance', 'air_stance', 'naval_stance', 'objective', 'current_operation',
				'immediate_needs_label', 'objective_label', 'current_operation_label']:
				s += _txt(n) + '|'
			return s + '%s|%s|%s|%d|%d|%s' % [_st('country_icon').get('country', ''), _st('build').get('disabled', false),
				_st('goto_button').get('disabled', false), _held(), _count('areas'), _st('areas').get('value', 0.0)]
		'front':
			return '%s|%s|%s|%s|%s|%s|%d|%s' % [_txt('title'), _txt('stance'), _txt('odds_description'),
				_st('current_odds').get('frame', 0), _st('build').get('disabled', false), _txt('goto_button'), _held(),
				_list_width()]
		'forces':
			return '%d|%s' % [_count('forces_list'), _st('forces_list').get('value', 0.0)]
		'force':
			return '%s|%s|%s' % [_txt('count'), _txt('name'), _list_width()]
	return ''

func _list_width() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return 360.0

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	match KIND:
		'page': _lay_page()
		'chosen': _lay_chosen()
		'forces': _lay_forces()
		'row':
			var w := _list_width()
			_put(el.get('background_button'), Vector2.ZERO, Vector2(w, ROW_H - 4.0))
			_put(el.get('country_icon'), Vector2(10, 12), Vector2(42, 28))
		'front': _lay_front()
		'force':
			_put(el.get('counter'), Vector2(12, 5), Vector2(41, 26))

func _lay_page():
	var g := _geo()
	var right: float = g[7]
	_lay_plate('Page', Rect2(-EDGE, -4.0, right + EDGE, _height() + 4.0 + EDGE))
	# Tooltips of this page and what is docked in it to its right, over the blurred map, level with what is hovered.
	set_meta('openhoi_tips_at', right + 34.0)
	_put(el.get('close_button'), Vector2(right - M - 34.0, 20.0), Vector2(34, 34))
	# 07 BlackICE's Readiness, docked by the engine in its node at the left column's foot.
	var bice = get_node_or_null('BiceReadiness')
	if bice != null:
		var rr := _ready_rect()
		bice.position = rr.position
		bice.size = rr.size
	for pair in [['my_theatres', _ours_rect()], ['allied_theatres', _allied_rect()]]:
		var l = el.get(pair[0])
		var r: Rect2 = pair[1]
		if l != null:
			_put(l, r.position + Vector2(12.0, 46.0))
			l.Resize(Vector2(r.size.x - 24.0 - 10.0, r.size.y - 54.0))

func _lay_chosen():
	var h := _head_rect()
	var x: float = h.position.x + 14.0
	_put(el.get('country_icon'), Vector2(x, h.position.y + 48.0), Vector2(72, 48))
	_put(el.get('goto_button'), Vector2(h.end.x - 14.0 - 150.0, h.position.y + 52.0), Vector2(150, 40))
	var sx: float = x + 90.0
	var sw: float = (h.end.x - 14.0 - 150.0 - 16.0 - sx - 2.0 * 10.0) / 3.0
	for i in range(STANCES.size()):
		var tr := Rect2(sx + i * (sw + 10.0), h.position.y + 92.0, sw, 46.0)
		_fit_in(el.get(STANCES[i][1]), Rect2(tr.position.x + 8.0, tr.position.y + 8.0, 30, 30))
	var f := _fronts_rect()
	var areas = el.get('areas')
	if areas != null:
		_put(areas, f.position + Vector2(12.0, 46.0))
		areas.Resize(Vector2(f.size.x - 24.0 - 10.0, f.size.y - 54.0))
	var o := _orders_rect()
	var nd = el.get('immediate_needs')
	if nd != null:
		_put(nd, Vector2(o.position.x + 14.0, o.position.y + 76.0), nd.size * 1.2)
	_put(el.get('build'), Vector2(o.end.x - 14.0 - 120.0, o.position.y + 70.0), Vector2(120, 40))

func _lay_forces():
	var r := _forces_rect()
	var l = el.get('forces_list')
	if l != null:
		_put(l, r.position + Vector2(12.0, 46.0))
		l.Resize(Vector2(r.size.x - 24.0 - 10.0, r.size.y - 54.0))

func _lay_front():
	var w := _list_width()
	_fit_in(el.get('theatres_continent'), Rect2(15, 49, 108, 108))
	_put(el.get('goto_button'), Vector2(w - 12.0 - 96.0, 10.0), Vector2(96, 30))
	_put(el.get('stance'), Vector2(140, 64), Vector2(200, 32))
	_put(el.get('build'), Vector2(w - 12.0 - 104.0, CARD_H - 10.0 - 47.0), Vector2(104, 34))
	var nd = el.get('forces_needs')
	if nd != null:
		_put(nd, Vector2(142, CARD_H - 10.0 - 47.0))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page': _draw_page()
		'row': _draw_row()
		'chosen': _draw_chosen()
		'front': _draw_front()
		'forces': _draw_forces()
		'force': _draw_force()

# How a plan's power stands: the game's three marks as a coloured word in a chip.
func _odds_colour(frame: int) -> Color:
	match frame:
		1: return GOOD
		2: return MID
	return BAD

func _odds_chip(at: Vector2, frame: int, right := false) -> float:
	var word: String = words.get('OPENHOI_TH_ODDS_%d' % clamp(frame, 1, 3), '').to_upper()
	var col := _odds_colour(frame)
	var w: float = _width(mono, word, 11, 1.5) + 22.0
	var r := Rect2(at.x - (w if right else 0.0), at.y, w, 22.0)
	draw_colored_polygon(_cut(r, 5.0), Color(col.r * 0.22, col.g * 0.22, col.b * 0.22, 0.95))
	draw_rect(Rect2(r.position.x, r.position.y, 3.0, r.size.y), col)
	_text(mono, word, Vector2(r.position.x + 12.0, r.position.y + 15.0), 11, col.lerp(WHITE, 0.25), 1.5)
	return w

func _draw_page():
	var title: String = _txt('headline_theatres').to_upper()
	_text(mono, words['OPENHOI_LOBBY_BLACK_ICE'], Vector2(28, 26), 11, DIM, 5.0)
	_text(stencil, title, Vector2(26, 66), 44, WHITE, 2.0)
	draw_line(Vector2(28, 74), Vector2(28 + 64.0 * sweep, 74), RED, 2.0)
	var cr := _r('close_button')
	if cr.size.x > 0.0:
		_key(cr, '', light.get('close_button', 0.0), false, _st('close_button').get('held', false))
		var cc := cr.get_center() - Vector2(0, 1.5 * light.get('close_button', 0.0))
		var xc := REST.lerp(WHITE, light.get('close_button', 0.0))
		draw_line(cc + Vector2(-7, -7), cc + Vector2(7, 7), xc, 2.5)
		draw_line(cc + Vector2(-7, 7), cc + Vector2(7, -7), xc, 2.5)
	var o := _ours_rect()
	var a := _allied_rect()
	_section(o, '01', words['OPENHOI_TH_OURS'], '', sweep)
	_section(a, '02', words['OPENHOI_TH_ALLIED'], '', sweep)
	if _count('my_theatres') == 0:
		_text(text_font, words['OPENHOI_TH_NONE_OURS'], Vector2(o.position.x + 14.0, o.position.y + 70.0), 16, DIM)
	if _count('allied_theatres') == 0:
		_text(text_font, words['OPENHOI_TH_NONE_ALLIED'], Vector2(a.position.x + 14.0, a.position.y + 70.0), 16, DIM)
	_rail('my_theatres')
	_rail('allied_theatres')
	_section(_head_rect(), '03', words['OPENHOI_TH_THEATRE'], '', sweep)
	_section(_fronts_rect(), '04', words['OPENHOI_TH_FRONTS'], '', sweep)
	_section(_orders_rect(), '05', words['OPENHOI_TH_ORDERS'], '', sweep)
	_section(_forces_rect(), '06', words['OPENHOI_TH_FORCES'], '', sweep)

# A theatre of the lists: its shield, its name, how its plan's power stands; the chosen one lit.
func _draw_row():
	var w := _list_width()
	var t: float = light.get('background_button', 0.0)
	var said: String = _txt('title') + '|' + String(_st('country_icon').get('country', ''))
	var chosen: bool = said == String(Engine.get_meta('bi_th_chosen', ''))
	var r := Rect2(0, 0, w, ROW_H - 4.0)
	draw_colored_polygon(_cut(r, 6.0), Color(0.17, 0.075, 0.065, 0.95) if chosen else TILE.lerp(Color(0.14, 0.085, 0.078, 0.96), t))
	draw_rect(Rect2(0, 0, w, 1), Color(1, 1, 1, 0.05 + 0.05 * t))
	draw_rect(Rect2(0, 5, 3, r.size.y - 10.0), LIT if chosen else Color(LIT, 0.8 * t))
	var flag = _st('country_icon').get('flag')
	draw_rect(Rect2(9, 11, 44, 30), Color(0, 0, 0, 0.7))
	if flag != null:
		draw_texture_rect(flag, Rect2(10, 12, 42, 28), false)
	var frame: int = int(_st('theatre_plupp').get('frame', 1))
	var name: String = _txt('title')
	_text(text_font, _clip(text_font, name, w - 66.0 - 12.0, 18), Vector2(64, 25), _fit(text_font, name, w - 78.0, 18, 15), WHITE if chosen or t > 0.5 else REST)
	var col := _odds_colour(frame)
	var word: String = words.get('OPENHOI_TH_ODDS_%d' % clamp(frame, 1, 3), '').to_upper()
	draw_rect(Rect2(64, 34, 18, 6), col)
	_text(mono, word, Vector2(88, 42), 10, col.lerp(WHITE, 0.2), 1.5)

# 03 The chosen theatre, 04 its fronts' list, 05 its orders.
func _draw_chosen():
	var h := _head_rect()
	var x: float = h.position.x + 14.0
	var flag = _st('country_icon').get('flag')
	draw_rect(Rect2(x - 1.0, h.position.y + 47.0, 74, 50), Color(0, 0, 0, 0.75))
	if flag != null:
		draw_texture_rect(flag, Rect2(x, h.position.y + 48.0, 72, 48), false)
	var name: String = _txt('title')
	var gr := _r('goto_button')
	var room: float = (gr.position.x if gr.size.x > 0.0 else h.end.x) - (x + 90.0) - 16.0
	_text(text_font, name, Vector2(x + 90.0, h.position.y + 76.0), _fit(text_font, name, room, 28, 18), WHITE)
	var sx: float = x + 90.0
	var sw: float = (h.end.x - 14.0 - 150.0 - 16.0 - sx - 2.0 * 10.0) / 3.0
	for i in range(STANCES.size()):
		var tr := Rect2(sx + i * (sw + 10.0), h.position.y + 92.0, sw, 46.0)
		_tile(tr)
		_text(mono, words[STANCES[i][2]].to_upper(), Vector2(tr.position.x + 46.0, tr.position.y + 17.0), 9, DIM, 2.0)
		var st: String = _txt(STANCES[i][0])
		_text(text_font, _clip(text_font, st, tr.size.x - 54.0, 16), Vector2(tr.position.x + 46.0, tr.position.y + 37.0), 16, WHITE)
	if gr.size.x > 0.0:
		_key_for('goto_button', '', false, 13)
		_chevron(Vector2(gr.end.x - 16.0, gr.get_center().y - 1.5 * light.get('goto_button', 0.0)), 1.0, LIT, 2.0)
	# 04: the list's rail, or the words for none.
	var f := _fronts_rect()
	if _count('areas') == 0:
		_text(text_font, words['OPENHOI_TH_NO_FRONTS'], Vector2(f.position.x + 14.0, f.position.y + 70.0), 16, DIM)
	_rail('areas')
	# 05: the needs and Build, the objectives, the current operation.
	var o := _orders_rect()
	var ox: float = o.position.x + 14.0
	var ow: float = o.size.x - 28.0
	var needs_box := Rect2(ox - 4.0, o.position.y + 62.0, ow + 8.0, 58.0)
	_recess(needs_box, 6.0, 0.7)
	_text(mono, _txt('immediate_needs_label').to_upper(), Vector2(ox, o.position.y + 56.0), 10, DIM, 2.0)
	_key_for('build', _txt('build_text').to_upper(), false, 13)
	var y: float = o.position.y + 148.0
	for pair in [['objective_label', 'objective'], ['current_operation_label', 'current_operation']]:
		_text(mono, _txt(pair[0]).to_upper(), Vector2(ox, y), 10, DIM, 2.0)
		draw_rect(Rect2(ox, y + 6.0, ow, 1.0), Color(1, 1, 1, 0.06))
		var lines := _wrap(text_font, _txt(pair[1]), ow, 17)
		var n: int = min(lines.size(), 3)
		for i in range(n):
			var line: String = lines[i]
			if i == n - 1 and lines.size() > n:
				line = _clip(text_font, line + ' ...', ow, 17)
			_text(text_font, line, Vector2(ox, y + 30.0 + i * 22.0), 17, WHITE)
		y += 30.0 + 3.0 * 22.0 + 14.0

# A front: its name and Go to, the game's picture of it, the stance key, the odds, what it needs and Build.
func _draw_front():
	var w := _list_width()
	var r := Rect2(0, 0, w, CARD_H - 10.0)
	_tile(r, 10.0)
	draw_rect(Rect2(0, 0, 3, 40), RED)
	var title: String = _txt('title')
	var gr := _r('goto_button')
	var room: float = (gr.position.x if gr.size.x > 0.0 else w) - 28.0
	_text(text_font, _clip(text_font, title, room, 19), Vector2(16, 32), _fit(text_font, title, room, 19, 15), WHITE)
	draw_rect(Rect2(12, 44, w - 24.0, 1.0), Color(1, 1, 1, 0.06))
	# The picture in a dark frame.
	draw_rect(Rect2(13, 51, 112, 112), Color(0, 0, 0, 0.8))
	draw_rect(Rect2(13, 51, 112, 112), Color(1, 1, 1, 0.08), false, 1.0)
	_key_for('goto_button', '', false, 12)
	# The stance: its word over the key.
	_text(mono, words['OPENHOI_TH_STANCE'].to_upper(), Vector2(140, 58), 9, DIM, 2.0)
	var sr := _r('stance')
	if sr.size.x > 0.0:
		_key(sr, _txt('stance').to_upper(), light.get('stance', 0.0), _st('stance').get('disabled', false), _st('stance').get('held', false), false, 12)
		_chevron(Vector2(sr.end.x - 14.0, sr.get_center().y - 1.5 * light.get('stance', 0.0)), 1.0, LIT, 2.0)
	# The odds: the mark as a chip, the sentence beside it.
	var frame: int = int(_st('current_odds').get('frame', 1))
	var ox: float = 140.0 + 200.0 + 14.0
	var cw := _odds_chip(Vector2(ox, 69.0), frame)
	var lines := _wrap(text_font, _txt('odds_description'), w - 14.0 - (ox + cw + 10.0), 15)
	for i in range(min(lines.size(), 2)):
		_text(text_font, lines[i], Vector2(ox + cw + 10.0, 76.0 + i * 18.0), 15, _odds_colour(frame).lerp(WHITE, 0.45))
	# What it needs, in a slot along the foot, and Build.
	var br := _r('build')
	var slot := Rect2(136, CARD_H - 10.0 - 52.0, (br.position.x if br.size.x > 0.0 else w - 12.0) - 136.0 - 10.0, 44.0)
	_recess(slot, 6.0, 0.8)
	_text(mono, words['OPENHOI_TH_NEEDS'].to_upper(), Vector2(140, slot.position.y - 5.0), 9, DIM, 2.0)
	_key_for('build', _txt('build_text').to_upper(), false, 12)

# 06 The forces: the words for none; the list's rail.
func _draw_forces():
	if _count('forces_list') == 0:
		var r := _forces_rect()
		_text(text_font, words['OPENHOI_TH_NO_FORCES'], Vector2(r.position.x + 14.0, r.position.y + 70.0), 16, DIM)
	_rail('forces_list')

# A type of the forces: its counter, how many, its name.
func _draw_force():
	var w := _list_width()
	var r := Rect2(0, 0, w, FORCE_H - 2.0)
	if get_index() % 2 == 0:
		draw_rect(r, Color(1, 1, 1, 0.025))
	draw_rect(Rect2(0, r.end.y - 1.0, w, 1.0), Color(1, 1, 1, 0.04))
	_text(mono, _txt('count'), Vector2(108, 23), 17, LIT.lerp(WHITE, 0.35), 0.0, 2)
	_text(text_font, _clip(text_font, _txt('name'), w - 126.0, 17), Vector2(122, 23), 17, WHITE)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name, parent='.'):
    return node(name, parent=parent, meta={'openhoi_element': '"bare"'})


def gd_shown(name, extra=None):
    meta = {'openhoi_element': 'true'}
    meta.update(extra or {})
    return node(name, meta=meta)


def gd_list(name):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"glide"'})


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


ROW_SIZES = {'row': 'Vector2(300, 56)', 'front': 'Vector2(580, 186)', 'force': 'Vector2(340, 34)'}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_th"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_th")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    # window, file, kind, what
    ('country_theatres', 'th_page.tscn', 'page', 'The theatres screen, a page hung from the screens\' tabs'),
    ('theatre_entry', 'th_row.tscn', 'row', 'A theatre of the theatres screen\'s lists'),
    ('selected_theatre', 'th_chosen.tscn', 'chosen', 'The theatres screen\'s chosen theatre, its fronts and orders'),
    ('area_entry', 'th_front.tscn', 'front', 'A front of the chosen theatre'),
    ('openhoi_theatre_forces', 'th_forces.tscn', 'forces', 'The chosen theatre\'s forces'),
    ('openhoi_theatre_force_entry', 'th_force.tscn', 'force', 'A type of the chosen theatre\'s forces'),
]


def bodies():
    page = plate('Page') + gd_bare('headline_theatres') + gd_list('my_theatres') + gd_list('allied_theatres')
    page += gd_shown('selected_theatre') + gd_bare('close_button')
    page += '[node name="BiceReadiness" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    out = {'page': page}
    out['row'] = gd_bare('country_icon') + gd_bare('title') + gd_bare('theatre_plupp') + gd_bare('background_button')
    chosen = ''.join(gd_bare(n) for n in [
        'country_icon', 'title', 'land_stance', 'air_stance', 'naval_stance', 'forces', 'immediate_needs_label',
        'build_text', 'objective_label', 'objective', 'current_operation_label', 'current_operation'])
    chosen += ''.join(gd_shown(n) for n in ['land_stance_icon', 'air_stance_icon', 'naval_stance_icon'])
    chosen += gd_shown('immediate_needs', {'openhoi_size': 'Vector2(270, 44)'})
    chosen += gd_list('areas') + gd_bare('goto_button') + gd_bare('build')
    out['chosen'] = chosen
    front = gd_shown('theatres_continent') + ''.join(gd_bare(n) for n in ['title', 'odds_description', 'current_odds',
                                                                          'build_text'])
    front += gd_shown('forces_needs', {'openhoi_size': 'Vector2(300, 40)'})
    front += gd_bare('stance') + gd_bare('goto_button') + gd_bare('build')
    out['front'] = front
    out['forces'] = gd_list('forces_list')
    out['force'] = gd_shown('counter') + gd_bare('count') + gd_bare('name')
    return out


WORDS = [
    ('OPENHOI_TH_OURS', 'Our theatres'), ('OPENHOI_TH_ALLIED', 'Allied theatres'), ('OPENHOI_TH_THEATRE', 'Theatre'),
    ('OPENHOI_TH_FRONTS', 'Fronts'), ('OPENHOI_TH_ORDERS', 'Orders'), ('OPENHOI_TH_FORCES', 'Forces'),
    ('OPENHOI_TH_LAND', 'Land'), ('OPENHOI_TH_AIR', 'Air'), ('OPENHOI_TH_NAVAL', 'Naval'),
    ('OPENHOI_TH_ODDS_1', 'Strong'), ('OPENHOI_TH_ODDS_2', 'Even'), ('OPENHOI_TH_ODDS_3', 'Weak'),
    ('OPENHOI_TH_NONE_OURS', 'No theatres of our own'), ('OPENHOI_TH_NONE_ALLIED', 'No allied theatres'),
    ('OPENHOI_TH_NO_FRONTS', 'No fronts facing an enemy'), ('OPENHOI_TH_NO_FORCES', 'No forces'),
    ('OPENHOI_TH_STANCE', 'Stance'), ('OPENHOI_TH_NEEDS', 'Needs'), ('OPENHOI_TH_TYPES', 'Types'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/theatres.csv')
    lines = ["#The theatres screen's own words for OpenHOI3 (interface/openhoi/scenes/th_*.tscn, "
             "make_theatre_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def strip_windows(root):
    """Takes out the engine's drop of the DDS page: the scene drops and goes itself."""
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = "# BlackICE's own: the theatres screen drops from its tab (make_theatre_screen.py) - begin"
    end = "# BlackICE's own: the theatres screen drops from its tab - end"
    removed = 0
    if begin in raw:
        start = raw.index(begin)
        stop = raw.index(end, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
        removed += 1
    while nl + nl + nl in raw:
        raw = raw.replace(nl + nl + nl, nl + nl)
    open(path, 'wb').write(raw.encode('cp1252'))
    return removed


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        write(out, fname, kind, what, b[kind])
    write_words(root)
    print('window blocks taken out of windows.txt:', strip_windows(root))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN theatres (make_theatre_scenes.py)'
    end = '# END theatres'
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
