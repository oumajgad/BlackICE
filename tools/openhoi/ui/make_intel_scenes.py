"""The intelligence screen as scenes (2026-12-20): the page hung from the screens' tabs, as wide as the screen up to the
minimap's plate, as diplomacy's, production's, technology's and politics' are, in four columns:

  the left    01 the home front - our flag, the free spies, our figures, our spies' priority at home and the three
              missions at home; 02 the lists - the tabs, the factions, the continents that fill the nations' list
  the second  03 the nations - the sort heads and every listed country's row: flag, name, threat, covert points,
              spies, priority (the whole row chooses the country; the priority steps with left and right clicks)
  the third   04 the target - its flag, name, faction, spies (a bar of ten), our priority there, covert points and the
              coup; 05 our missions there; 06 its parties as a ring (the game's pie laid over it for its tooltips)
  the right   07 the estimates - fourteen figures with the game's icons; 08 the research seen; 09 its state - its
              production seen or its cabinet, one column of cards

Scenes written (interface/openhoi/scenes/):
  int_page.tscn       country_espionage                   int_home.tscn      own_country_info
  int_target.tscn     country_espionage/country_info      int_tabs.tscn      country_info_sections
  int_faction.tscn    espionage_faction_box_window        int_nation.tscn    espionage_country_entry
  int_mission.tscn    spy_mission_entry                   int_prod.tscn      spy_production_queue_entry
  int_research.tscn   espionage_research_entry            int_minister.tscn  foreign_minister_entry

country_info is a window name of the diplomacy screen's too: the target's scene is declared for the window inside
country_espionage alone (OpenHOI3 takes a scene declared for 'parent/window' before one for the bare name).

The nested windows stand at the page's own origin (the files lay them at nought, the page's size), so each nested
scene lays out by the same columns as the page (_geo). The page draws every section's well and head; the nested scenes
draw what is in them. What they say to each other goes through Engine metas (bi_int_*).

Usage: python make_intel_scenes.py <BlackICE checkout>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/country_espionage.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_intel_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const M := 18.0
const GAP := 16.0
const TOP := 80.0
const EDGE := 16.0
const RIGHT_ROOM := 404.0
# The sections' heights: the home front, the target, its missions, the estimates, the research.
const H_HOME := 522.0
const H_TARGET := 278.0
const H_MISSIONS := 364.0
const H_EST := 248.0
const H_RES := 222.0
# The rows' heights, as the lists count them.
const NATION_H := 36.0
const MISSION_H := 38.0
const PROD_H := 48.0
const RES_H := 24.0
const FMIN_H := 62.0
const WHEEL := 62.0
# The estimates: each figure's element, its icon's and its word, the left column first.
const ESTIMATES := [
	['national_unity_number', 'icon_national_unity', 'OPENHOI_INT_E_UNITY'],
	['manpower_number', 'icon_manpower', 'OPENHOI_INT_E_MANPOWER'],
	['dissent_number', 'icon_dissent', 'OPENHOI_INT_E_DISSENT'],
	['ic_number', 'icon_ic_small', 'OPENHOI_INT_E_IC'],
	['supplies_number', 'icon_supplies_small', 'OPENHOI_INT_E_SUPPLIES'],
	['fuel_number', 'icon_fuel_small', 'OPENHOI_INT_E_FUEL'],
	['money_number', 'icon_money_small', 'OPENHOI_INT_E_MONEY'],
	['leadership_number', 'icon_leadership', 'OPENHOI_INT_E_LEADERSHIP'],
	['diplomacy_number', 'icon_diplomacy', 'OPENHOI_INT_E_DIPLOMACY'],
	['espionage_number', 'icon_espionage', 'OPENHOI_INT_E_ESPIONAGE'],
	['energy_number', 'icon_energy_small', 'OPENHOI_INT_E_ENERGY'],
	['metal_number', 'icon_metal_small', 'OPENHOI_INT_E_METAL'],
	['raremat_number', 'icon_raremat_small', 'OPENHOI_INT_E_RAREMAT'],
	['oil_number', 'icon_oil_small', 'OPENHOI_INT_E_OIL'],
]
const RESEARCH := [['current_research_label', 'current_research'], ['top_tech_label', 'top_tech'],
	['weak_tech_label', 'weak_tech']]
const FILTERS := ['majors_button', 'neighbours_button', 'unaligned_button', 'all_button']
const SORTS := ['sortby_name_button', 'sortby_threat_button', 'sortby_covert_button', 'sortby_spy_level_button',
	'sortby_spy_priority_button']

var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var going := false
var sweep := 1.0
var lit_names := []     # what lights under the pointer here
var last_sig := ''      # what the scene last drew from: drawn again only when it changes
var chips := []         # the continents' buttons, as the engine makes them beside the window
var fac_buttons := []   # the factions' buttons, in their boxes
var active := ''        # the list's filter pressed last
var was_held := {}
var top_said := -1.0
var hover := -1         # the ring's slice under the pointer
var slices_ref = null
var chosen_said := ''
var state_view: Control
var state_canvas: Control
var state_scroll := 0.0
var state_aim := 0.0   # where the wheel sent their state; state_scroll eases to it
var state_total := 0.0
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_DIP_AUTOMATION', 'OPENHOI_INT_HOME', 'OPENHOI_INT_LISTS',
		'OPENHOI_INT_NATIONS', 'OPENHOI_INT_TARGET', 'OPENHOI_INT_MISSIONS', 'OPENHOI_INT_PARTIES',
		'OPENHOI_INT_ESTIMATES', 'OPENHOI_INT_RESEARCH', 'OPENHOI_INT_STATE', 'OPENHOI_INT_PRIO_0', 'OPENHOI_INT_PRIO_1',
		'OPENHOI_INT_PRIO_2', 'OPENHOI_INT_PRIO_3', 'OPENHOI_INT_SHOW', 'OPENHOI_INT_FACTIONS',
		'OPENHOI_INT_CONTINENTS', 'OPENHOI_INT_HOME_MISSIONS', 'OPENHOI_INT_NONE_SEEN', 'OPENHOI_INT_NONE_KNOWN',
		'OPENHOI_INT_E_UNITY', 'OPENHOI_INT_E_MANPOWER', 'OPENHOI_INT_E_DISSENT', 'OPENHOI_INT_E_IC',
		'OPENHOI_INT_E_SUPPLIES', 'OPENHOI_INT_E_FUEL', 'OPENHOI_INT_E_MONEY', 'OPENHOI_INT_E_LEADERSHIP',
		'OPENHOI_INT_E_DIPLOMACY', 'OPENHOI_INT_E_ESPIONAGE', 'OPENHOI_INT_E_ENERGY', 'OPENHOI_INT_E_METAL',
		'OPENHOI_INT_E_RAREMAT', 'OPENHOI_INT_E_OIL', 'OPENHOI_INT_PRIORITY'])

func _ready():
	_collect(self)
	state_view = get_node_or_null('StateView')
	if state_view != null:
		state_canvas = state_view.get_node('StateCanvas')
	set_process_input(KIND == 'target')
	if KIND == 'page':
		drop = 1.0
	match KIND:
		'page': lit_names = ['close_button', 'mode_arrow_left', 'mode_arrow_right'] + FILTERS + SORTS
		'home': lit_names = ['own_priority']
		'target': lit_names = ['target_priority', 'attempt_coup_button']
		'tabs': lit_names = ['button_viewproduction', 'button_viewministers']
		'faction': lit_names = ['faction_symbol_button']
		'nation': lit_names = ['country_button', 'country_icon', 'priority']
		'mission': lit_names = ['priority']

# The pointer in this scene's terms, from the viewport's own (the interface's canvas layer makes the canvas's wrong).
func _mouse() -> Vector2:
	return get_global_transform_with_canvas().affine_inverse() * get_viewport().get_mouse_position()

func _is_row() -> bool:
	return KIND in ['nation', 'mission', 'prod', 'research', 'fmin', 'faction']

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	if KIND != 'page':
		# The many, and the panels in the page: none of them busy while out of sight.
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
	# Opened again while it went: it comes back down from where it got to.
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

# Where the page's window stands down the screen: the page's own, said to the panels in it (which ride its drop).
func _top_y() -> float:
	if KIND == 'page':
		return window.global_position.y
	return float(Engine.get_meta('bi_int_top', 97.0))

func _height() -> float:
	return get_viewport_rect().size.y - _top_y()

# ---------------------------------------------------------------------------------------------------------------------
# The columns, the same for the page and every panel in it: the home front and the lists, the nations, the target, and
# the estimates, research and state. Wider screens widen every column alike.

func _geo() -> Array:
	var right: float = get_viewport_rect().size.x - RIGHT_ROOM - window.global_position.x
	var k: float = clamp((right - 2.0 * M - 3.0 * GAP) / 1428.0, 0.85, 1.7)
	var aw: float = 292.0 * k
	var bw: float = 418.0 * k
	var ax := M
	var bx: float = ax + aw + GAP
	var cx: float = bx + bw + GAP
	var cw: float = (right - M - cx - GAP) / 2.0
	var dx: float = cx + cw + GAP
	var foot: float = _height() - 17.0
	return [ax, aw, bx, bw, cx, cw, dx, cw, foot, right]

func _home_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[0], TOP, g[1], H_HOME)

func _lists_rect() -> Rect2:
	var g := _geo()
	var y := TOP + H_HOME + GAP
	return Rect2(g[0], y, g[1], g[8] - y)

func _nations_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[2], TOP, g[3], g[8] - TOP)

func _target_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[4], TOP, g[5], H_TARGET)

func _missions_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[4], TOP + H_TARGET + GAP, g[5], H_MISSIONS)

func _parties_rect() -> Rect2:
	var g := _geo()
	var y := TOP + H_TARGET + GAP + H_MISSIONS + GAP
	return Rect2(g[4], y, g[5], g[8] - y)

func _est_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[6], TOP, g[7], H_EST)

func _res_rect() -> Rect2:
	var g := _geo()
	return Rect2(g[6], TOP + H_EST + GAP, g[7], H_RES)

func _state_rect() -> Rect2:
	var g := _geo()
	var y := TOP + H_EST + GAP + H_RES + GAP
	return Rect2(g[6], y, g[7], g[8] - y)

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
			Engine.set_meta('bi_int_top', top)
		_watch_presses(delta)
	if KIND == 'target':
		var tag: String = String(_st('country_flag').get('country', ''))
		if tag != chosen_said:
			chosen_said = tag
			Engine.set_meta('bi_int_chosen', tag)
		if state_canvas != null:
			state_aim = clamp(state_aim, 0.0, max(0.0, state_total - state_view.size.y))
			state_scroll = state_aim if abs(state_aim - state_scroll) < 0.5 else lerpf(state_scroll, state_aim, minf(1.0, delta * 14.0))
			state_canvas.position.y = -state_scroll
			_lay_state()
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
			held += 1 << (i % 30)
	return held

# Which of the list's fillers was pressed last - a press seen as a held button let go under the pointer - so its key
# stays lit: a tab, a faction or a continent.
func _watch_presses(delta: float):
	var buttons := []
	for f in FILTERS:
		if el.get(f) != null:
			buttons.append([f, el[f]])
	for i in range(chips.size()):
		buttons.append(['cont_%d' % i, chips[i]])
	for i in range(fac_buttons.size()):
		buttons.append(['fac_%d' % i, fac_buttons[i]])
	for pair in buttons:
		var b = pair[1]
		if b == null or not is_instance_valid(b):
			continue
		var s: Dictionary = window.StateOf(b)
		var held: bool = s.get('held', false)
		var key: String = pair[0]
		if was_held.get(key, false) and not held and s.get('hovered', false):
			if active != key:
				active = key
				Engine.set_meta('bi_int_active', key)
		was_held[key] = held
		if key.begins_with('cont_'):
			var o: bool = s.get('hovered', false)
			var v: float = light.get(key, 0.0)
			var nv: float = v + ((1.0 if o else 0.0) - v) * min(1.0, delta * 12.0)
			if abs(nv - v) > 0.002:
				light[key] = nv
				last_sig = ''

# What the scene draws from, as one string.
func _sig() -> String:
	match KIND:
		'page':
			return '%s|%s|%s|%s|%s|%d|%s|%d' % [drop, sweep, _txt('automation_setting'), _txt('headline_espionage'),
				active, _held(), _st('country_listbox').get('value', 0.0), chips.size()]
		'home':
			var s := ''
			for n in ['label_nation', 'value_free_spies', 'value_active_spies', 'value_active_foreign_spies',
				'value_partisan_efficiency', 'value_spies_caught', 'value_our_neutrality']:
				s += String(_st(n).get('text', '')) + '|'
			return s + '%s|%s|%s|%d' % [_st('own_priority').get('frame', 0), _st('foreign_spy_actions_indicator').get('shown', false),
				_st('country_flag').get('country', ''), _held()]
		'target':
			var pie := _st('political_popularity_chart')
			var sl = pie.get('slices')
			if not is_same(sl, slices_ref):
				slices_ref = sl
				hover = -2
			var h := _hovered_slice()
			var changed := h != hover
			hover = h
			var s := ''
			for e in ESTIMATES:
				s += String(_st(e[0]).get('text', '')) + '|'
			for n in ['label_nation', 'value_active_spies', 'covert_ops_value', 'units_label']:
				s += String(_st(n).get('text', '')) + '|'
			return s + '%s|%s|%s|%s|%d|%s|%s|%s' % [_st('spy_bar').get('frame', 0), _st('target_priority').get('frame', 0),
				_st('attempt_coup_button').get('disabled', false), chosen_said, _held(), hover, changed, state_scroll]
		'tabs':
			return '%s|%s|%d' % [_st('button_viewproduction').get('frame', 0), _st('button_viewministers').get('frame', 0), _held()]
		'faction':
			return '%s|%s|%d' % [_txt('faction_symbol_button'), Engine.get_meta('bi_int_active', ''), _held()]
		'nation':
			return '%s|%s|%s|%s|%s|%s|%s|%d|%s' % [_txt('name'), _st('threat').get('text', ''), _st('covert').get('text', ''),
				_st('spy_level').get('text', ''), _st('priority').get('frame', 0), _st('country_icon').get('country', ''),
				Engine.get_meta('bi_int_chosen', ''), _held(), _list_width()]
		'mission':
			return '%s|%s|%d|%s' % [_txt('title'), _st('priority').get('frame', 0), _held(), _list_width()]
		'prod':
			return '%s|%s|%s|%s|%s' % [_txt('unit_name'), _txt('series_info'), _txt('unit_target'),
				_st('prodqueue_progress').get('value', 0.0), _list_width()]
		'research':
			return '%s|%s' % [_st('label').get('text', ''), _list_width()]
		'fmin':
			return '%s|%s|%s|%s|%s' % [_txt('title'), _txt('name'), _txt('personality'),
				_st('legend_color').get('colour', Color.WHITE), _list_width()]
	return ''

func _list_width() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return 360.0

# The ring's slice under the pointer; -1 for none.
func _hovered_slice() -> int:
	var sl: Array = _st('political_popularity_chart').get('slices', [])
	var rr := _ring_rect()
	var off := _mouse() - rr.get_center()
	var radius := rr.size.x / 2.0
	if off.length() <= radius + 6.0 and off.length() >= radius * 0.55:
		var turn := fposmod(atan2(-off.y, off.x) / TAU, 1.0) * 100.0
		var start := 0.0
		for i in range(sl.size()):
			start += float(sl[i][0])
			if turn < start:
				return i
	return -1

func _ring_rect() -> Rect2:
	var p := _parties_rect()
	var d: float = clamp(p.size.y - 62.0, 90.0, 170.0)
	return Rect2(p.position.x + 20.0, p.position.y + 46.0, d, d)

# The wheel over the cabinet's cards scrolls them.
func _input(event):
	if not (event is InputEventMouseButton) or not event.pressed or state_view == null or not is_visible_in_tree():
		return
	if event.button_index != MOUSE_BUTTON_WHEEL_UP and event.button_index != MOUSE_BUTTON_WHEEL_DOWN:
		return
	if state_total <= 0.0:
		return
	var at: Vector2 = state_view.get_global_transform_with_canvas().affine_inverse() * event.position
	if not Rect2(Vector2.ZERO, state_view.size).has_point(at):
		return
	state_aim += WHEEL * (-1.0 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0)
	get_viewport().set_input_as_handled()

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	match KIND:
		'page': _lay_page()
		'home': _lay_home()
		'target': _lay_target()
		'tabs': _lay_tabs()
		'faction':
			var k: Vector2 = Engine.get_meta('bi_int_fkey', Vector2(96, 30))
			_put(el.get('faction_symbol_button'), Vector2.ZERO, k)
		'nation':
			var w := _list_width()
			_put(el.get('country_button'), Vector2.ZERO, Vector2(w, NATION_H - 2.0))
			_put(el.get('country_icon'), Vector2(8, 6), Vector2(36, 24))
			_put(el.get('priority'), Vector2(w - 62.0, 4.0), Vector2(60, NATION_H - 10.0))
		'mission':
			_put(el.get('priority'), Vector2.ZERO, Vector2(_list_width(), MISSION_H - 4.0))
		'prod':
			_fit_in(el.get('counter_type'), Rect2(8, 6, 48, 34))
		'fmin':
			_fit_in(el.get('photo'), Rect2(8, 4, 40, FMIN_H - 10.0))

func _lay_page():
	var g := _geo()
	var right: float = g[9]
	_lay_plate('Page', Rect2(-EDGE, -4.0, right + EDGE, _height() + 4.0 + EDGE))
	# Tooltips of this page and what is docked in it to its right, over the blurred map, level with what is hovered.
	set_meta('openhoi_tips_at', right + 34.0)
	# The header: the automation's slot and the close key at the right.
	var close_at := Vector2(right - M - 34.0, 20.0)
	_put(el.get('close_button'), close_at, Vector2(34, 34))
	_put(el.get('mode_arrow_right'), Vector2(close_at.x - 44.0, 25.0), Vector2(24, 24))
	_put(el.get('mode_arrow_left'), Vector2(close_at.x - 214.0, 25.0), Vector2(24, 24))
	_put(el.get('automation_setting'), Vector2(close_at.x - 186.0, 30.0))
	# 02 The lists: the four tabs in two rows, the factions in one, the continents in two columns.
	var l := _lists_rect()
	var iw: float = l.size.x - 24.0
	var x0: float = l.position.x + 12.0
	var tw: float = (iw - 6.0) / 2.0
	for i in range(FILTERS.size()):
		_put(el.get(FILTERS[i]), Vector2(x0 + (i % 2) * (tw + 6.0), l.position.y + 62.0 + (i / 2) * 36.0), Vector2(tw, 30))
	var fplace = get_node_or_null('espionage_faction_start')
	if fplace != null:
		fplace.position = Vector2.ZERO
		var boxes := []
		for box in fplace.get_children():
			if box is Control:
				boxes.append(box)
		var n: int = max(boxes.size(), 1)
		var fw: float = (iw - 6.0 * (n - 1)) / n
		Engine.set_meta('bi_int_fkey', Vector2(fw, 30))
		fac_buttons.clear()
		for i in range(boxes.size()):
			boxes[i].position = Vector2(x0 + i * (fw + 6.0), l.position.y + 160.0)
			fac_buttons.append(boxes[i].TryFindButton('faction_symbol_button'))
	var place = get_node_or_null('espionage_continent_offset')
	chips.clear()
	if place != null:
		place.position = Vector2.ZERO
		var cw: float = (iw - 6.0) / 2.0
		var i := 0
		for child in place.get_children():
			if child is Control:
				chips.append(child)
				child.scale = Vector2(cw, 26.0) / child.size if child.size.x > 0.0 else Vector2.ONE
				child.position = Vector2(x0 + (i % 2) * (cw + 6.0), l.position.y + 222.0 + (i / 2) * 30.0)
				i += 1
	# 03 The nations: the sort heads over the list's columns.
	var nr := _nations_rect()
	var lx: float = nr.position.x + 12.0
	var lw: float = nr.size.x - 24.0 - 10.0
	var list = el.get('country_listbox')
	if list != null:
		_put(list, Vector2(lx, TOP + 74.0))
		list.Resize(Vector2(lw, g[8] - 8.0 - (TOP + 74.0)))
	var heads := _heads(lx, lw - 4.0)
	for i in range(SORTS.size()):
		var h: Rect2 = heads[i]
		_put(el.get(SORTS[i]), h.position, h.size)

# The sort heads' places over the rows' columns: name, threat, covert points, spies, priority.
func _heads(x: float, w: float) -> Array:
	var y := TOP + 46.0
	return [Rect2(x + 50.0, y, w - 50.0 - 210.0, 24.0), Rect2(x + w - 206.0, y, 48.0, 24.0),
		Rect2(x + w - 156.0, y, 48.0, 24.0), Rect2(x + w - 106.0, y, 42.0, 24.0), Rect2(x + w - 62.0, y, 60.0, 24.0)]

func _lay_home():
	var r := _home_rect()
	var w: float = r.size.x - 24.0
	var x: float = r.position.x + 12.0
	_put(el.get('value_free_spies'), Vector2(x, r.position.y + 100.0), Vector2(w, 74))
	var rows := ['value_active_spies', 'value_active_foreign_spies', 'value_partisan_efficiency', 'value_spies_caught',
		'value_our_neutrality']
	for i in range(rows.size()):
		_put(el.get(rows[i]), Vector2(x, r.position.y + 186.0 + i * 31.0), Vector2(w, 28))
	_put(el.get('foreign_spy_actions_indicator'), Vector2(x + w - 92.0, r.position.y + 186.0 + 3.0 * 31.0 + 2.0), Vector2(24, 24))
	_put(el.get('own_priority'), Vector2(x, r.position.y + 348.0), Vector2(w, 40))
	var ml = el.get('our_spy_missions')
	if ml != null:
		_put(ml, Vector2(x, r.position.y + 418.0))
		ml.Resize(Vector2(w, 3.0 * MISSION_H + 2.0))

func _lay_target():
	var t := _target_rect()
	var x: float = t.position.x + 12.0
	var w: float = t.size.x - 24.0
	_fit_in(el.get('faction_symbol_icon'), Rect2(t.end.x - 14.0 - 46.0, t.position.y + 46.0, 46, 46))
	_put(el.get('value_active_spies'), Vector2(x, t.position.y + 118.0), Vector2(84, 46))
	_put(el.get('spy_bar'), Vector2(x + 96.0, t.position.y + 128.0), Vector2(w - 96.0, 26))
	_put(el.get('target_priority'), Vector2(x, t.position.y + 176.0), Vector2(w, 40))
	_put(el.get('covert_ops_value'), Vector2(x, t.position.y + 226.0), Vector2(w - 186.0, 40))
	_put(el.get('attempt_coup_button'), Vector2(t.end.x - 12.0 - 176.0, t.position.y + 228.0), Vector2(176, 36))
	var m := _missions_rect()
	var sl = el.get('spy_missions')
	if sl != null:
		_put(sl, m.position + Vector2(12.0, 46.0))
		sl.Resize(Vector2(m.size.x - 24.0 - 10.0, m.size.y - 56.0))
	_put(el.get('political_popularity_chart'), _ring_rect().position, _ring_rect().size)
	# 07 The estimates: two columns of seven tiles.
	for i in range(ESTIMATES.size()):
		var tr := _est_tile(i)
		_put(el.get(ESTIMATES[i][0]), tr.position, tr.size)
		_fit_in(el.get(ESTIMATES[i][1]), Rect2(tr.position.x + 5.0, tr.position.y + 3.0, 22, 22))
	# 08 The research seen: three short lists under their words.
	var rs := _res_rect()
	for i in range(RESEARCH.size()):
		var list = el.get(RESEARCH[i][1])
		if list != null:
			_put(list, Vector2(rs.position.x + 12.0, rs.position.y + 60.0 + i * 56.0))
			list.Resize(Vector2(rs.size.x - 24.0 - 10.0, 2.0 * RES_H))
	_lay_state()

func _est_tile(i: int) -> Rect2:
	var e := _est_rect()
	var cw: float = (e.size.x - 24.0 - 8.0) / 2.0
	return Rect2(e.position.x + 12.0 + (i / 7) * (cw + 8.0), e.position.y + 46.0 + (i % 7) * 28.0, cw, 25.0)

# 09 Their state: the production seen in a list, or the cabinet as one column of cards the wheel scrolls.
func _state_list_rect() -> Rect2:
	var s := _state_rect()
	return Rect2(s.position.x + 12.0, s.position.y + 120.0, s.size.x - 24.0 - 10.0, s.size.y - 128.0)

func _lay_state():
	var lr := _state_list_rect()
	var q = el.get('unit_queue')
	if q != null and laid < 12:
		_put(q, lr.position)
		q.Resize(lr.size)
	if state_view == null:
		return
	state_view.position = lr.position
	state_view.size = lr.size
	var y := 0.0
	for n in ['minister_list1', 'minister_list2']:
		var l = el.get(n)
		if l == null:
			continue
		var h: float = l.Count * FMIN_H
		var host: Control = l.get_parent()
		host.position = Vector2(0.0, y) - l.position
		if l.size.y != max(h, 1.0) or l.size.x != lr.size.x:
			l.Resize(Vector2(lr.size.x, max(h, 1.0)))
		y += h
	state_total = y

func _lay_tabs():
	var s := _state_rect()
	var kw: float = (s.size.x - 24.0 - 6.0) / 2.0
	_put(el.get('button_viewproduction'), Vector2(s.position.x + 12.0, s.position.y + 46.0), Vector2(kw, 32))
	_put(el.get('button_viewministers'), Vector2(s.position.x + 18.0 + kw, s.position.y + 46.0), Vector2(kw, 32))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page': _draw_page()
		'home': _draw_home()
		'target': _draw_target()
		'tabs': _draw_tabs()
		'faction': _draw_faction()
		'nation': _draw_nation()
		'mission': _draw_mission()
		'prod': _draw_prod()
		'research': _draw_research()
		'fmin': _draw_fmin()

# A priority as three blocks, as many lit as it stands; brighter under the pointer.
func _pips(at: Vector2, frame: int, t: float, big := false):
	var bw := 17.0 if big else 12.0
	var bh := 14.0 if big else 10.0
	var n: int = clamp(frame - 1, 0, 3)
	for i in range(3):
		var x: float = at.x + i * (bw + 4.0)
		var pts := PackedVector2Array([Vector2(x + 4.0, at.y - bh / 2.0), Vector2(x + bw + 4.0, at.y - bh / 2.0),
			Vector2(x + bw, at.y + bh / 2.0), Vector2(x, at.y + bh / 2.0)])
		if i < n:
			draw_colored_polygon(pts, LIT.lerp(Color(1.0, 0.55, 0.4), 0.35 * t))
		else:
			draw_colored_polygon(pts, Color(0, 0, 0, 0.6))
			pts.append(pts[0])
			draw_polyline(pts, Color(1, 1, 1, 0.1 + 0.2 * t), 1.0)

func _pips_w(big := false) -> float:
	return 3.0 * (17.0 if big else 12.0) + 8.0 + 4.0

# A whole row a priority key: its words at the left, the blocks and the level's word at the right.
func _priority_row(n: String, label: String):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var s := _st(n)
	var t: float = light.get(n, 0.0)
	var off: bool = s.get('disabled', false)
	_recess(r, 6.0, 0.85)
	draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x, 1.0), Color(LIT, 0.15 + 0.75 * t))
	if t > 0.01:
		draw_rect(r, Color(0.16, 0.07, 0.06, 0.4 * t))
	var frame: int = int(s.get('frame', 1))
	var word: String = words.get('OPENHOI_INT_PRIO_%d' % clamp(frame - 1, 0, 3), '').to_upper()
	var px := r.position.x + 12.0
	_text(text_font, _clip(text_font, label, r.size.x - _pips_w(true) - 96.0, 17), Vector2(px, r.get_center().y + 6.0), 17, OFF if off else REST.lerp(WHITE, t))
	var bx: float = r.end.x - 12.0 - _pips_w(true)
	_pips(Vector2(bx, r.get_center().y), frame, t, true)
	_text(mono, word, Vector2(bx - 10.0, r.get_center().y + 5.0), 11, DIM if frame <= 1 else MID, 1.5, 2)

func _draw_page():
	# The header.
	var title: String = _txt('headline_espionage').to_upper()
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
	_stepper()
	_section(_home_rect(), '01', words['OPENHOI_INT_HOME'], '', sweep)
	_draw_lists()
	_section(_nations_rect(), '03', words['OPENHOI_INT_NATIONS'], '', sweep)
	var nr := _nations_rect()
	var heads := _heads(nr.position.x + 12.0, nr.size.x - 24.0 - 10.0 - 4.0)
	for i in range(SORTS.size()):
		var h: Rect2 = heads[i]
		var word: String = _plain(_st(SORTS[i]).get('text', '')).to_upper()
		var t: float = light.get(SORTS[i], 0.0)
		var px := _fit(mono, word, h.size.x - 4.0, 10, 7, 1.0)
		if i == 0:
			_text(mono, word, Vector2(h.position.x, h.position.y + 16.0), px, DIM.lerp(WHITE, t), 1.0)
		else:
			_text(mono, word, Vector2(h.get_center().x, h.position.y + 16.0), px, DIM.lerp(WHITE, t), 1.0, 1)
	draw_line(Vector2(nr.position.x + 12.0, TOP + 72.0), Vector2(nr.end.x - 12.0, TOP + 72.0), Color(1, 1, 1, 0.06), 1.0)
	_rail('country_listbox')
	_section(_target_rect(), '04', words['OPENHOI_INT_TARGET'], '', sweep)
	_section(_missions_rect(), '05', words['OPENHOI_INT_MISSIONS'], '', sweep)
	_section(_parties_rect(), '06', words['OPENHOI_INT_PARTIES'], '', sweep)
	_section(_est_rect(), '07', words['OPENHOI_INT_ESTIMATES'], '', sweep)
	_section(_res_rect(), '08', words['OPENHOI_INT_RESEARCH'], '', sweep)
	_section(_state_rect(), '09', words['OPENHOI_INT_STATE'], '', sweep)

func _stepper():
	var lr := _r('mode_arrow_left')
	var rr := _r('mode_arrow_right')
	if lr.size.x <= 0.0 or rr.size.x <= 0.0:
		return
	var slot := Rect2(lr.position.x - 4.0, lr.position.y - 3.0, rr.end.x - lr.position.x + 8.0, 30.0)
	_text(mono, words['OPENHOI_DIP_AUTOMATION'], Vector2(slot.position.x - 12.0, slot.position.y + 20.0), 10, DIM, 2.5, 2)
	_recess(slot)
	_chevron(lr.get_center(), -1.0, REST.lerp(LIT, light.get('mode_arrow_left', 0.0)))
	_chevron(rr.get_center(), 1.0, REST.lerp(LIT, light.get('mode_arrow_right', 0.0)))
	var auto: String = _txt('automation_setting').to_upper()
	var apx := _fit(mono, auto, slot.size.x - 64.0, 14, 9, 1.5)
	_text(mono, auto, Vector2(slot.get_center().x, slot.position.y + 20.0), apx, WHITE, 1.5, 1)

# 02 The lists: the tabs, the factions (drawn by their own boxes) and the continents as chips.
func _draw_lists():
	var l := _lists_rect()
	_section(l, '02', words['OPENHOI_INT_LISTS'], '', sweep)
	var x0: float = l.position.x + 12.0
	_text(mono, words['OPENHOI_INT_SHOW'].to_upper(), Vector2(x0, l.position.y + 54.0), 9, DIM, 2.0)
	for f in FILTERS:
		var s := _st(f)
		if not s.get('shown', false):
			continue
		_key(_r(f), _plain(s.get('text', '')).to_upper(), light.get(f, 0.0), s.get('disabled', false), s.get('held', false), active == f, 11)
	_text(mono, words['OPENHOI_INT_FACTIONS'].to_upper(), Vector2(x0, l.position.y + 152.0), 9, DIM, 2.0)
	_text(mono, words['OPENHOI_INT_CONTINENTS'].to_upper(), Vector2(x0, l.position.y + 214.0), 9, DIM, 2.0)
	for i in range(chips.size()):
		var ch = chips[i]
		if not is_instance_valid(ch):
			continue
		var cs: Dictionary = window.StateOf(ch)
		if not cs.get('shown', false):
			continue
		var r := _rect_of(ch)
		var key := 'cont_%d' % i
		var t: float = light.get(key, 0.0)
		var on := active == key
		draw_rect(r, Color(0.012, 0.012, 0.016, 0.7).lerp(Color(0.14, 0.06, 0.05, 0.8), max(t, 1.0 if on else 0.0)))
		draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x, 1.0), Color(LIT, 0.9 if on else 0.15 + 0.6 * t))
		var word: String = _plain(cs.get('text', '')).to_upper()
		var px := _fit(mono, word, r.size.x - 10.0, 11, 7, 1.0)
		_text(mono, word, Vector2(r.get_center().x, r.get_center().y + 4.0), px, WHITE if on else REST.lerp(WHITE, t), 1.0, 1)

func _draw_faction():
	var s := _st('faction_symbol_button')
	var r := _r('faction_symbol_button')
	if r.size.x <= 0.0:
		return
	var on: bool = false
	var boxes = get_parent()
	if boxes != null:
		var i := 0
		for b in boxes.get_children():
			if b == window:
				on = Engine.get_meta('bi_int_active', '') == 'fac_%d' % i
			if b is Control:
				i += 1
	_key(r, _plain(s.get('text', '')).to_upper(), light.get('faction_symbol_button', 0.0), false, s.get('held', false), on, 11)

# 01 The home front.
func _draw_home():
	var r := _home_rect()
	var x: float = r.position.x + 12.0
	var w: float = r.size.x - 24.0
	var flag = _st('country_flag').get('flag')
	draw_rect(Rect2(x, r.position.y + 46.0, 62, 42), Color(0, 0, 0, 0.75))
	if flag != null:
		draw_texture_rect(flag, Rect2(x + 1.0, r.position.y + 47.0, 60, 40), false)
	var name: String = _txt('label_nation')
	_text(text_font, _clip(text_font, name, w - 76.0, 22), Vector2(x + 74.0, r.position.y + 75.0), _fit(text_font, name, w - 76.0, 22, 16), WHITE)
	# The free spies, large.
	var fr := Rect2(x, r.position.y + 100.0, w, 74.0)
	_tile(fr)
	draw_rect(Rect2(fr.position.x, fr.position.y + 8.0, 3.0, fr.size.y - 16.0), RED)
	_text(mono, _txt('label_free_spies').to_upper(), Vector2(fr.position.x + 16.0, fr.position.y + 26.0), 10, DIM, 2.0)
	var fraw: String = _st('value_free_spies').get('text', '')
	_text(mono, _plain(fraw), Vector2(fr.end.x - 16.0, fr.end.y - 16.0), 40, _tone(fraw, WHITE), 1.0, 2)
	# Our figures.
	var rows := [['label_active_spies', 'value_active_spies'], ['label_active_foreign_spies', 'value_active_foreign_spies'],
		['label_partisan_efficiency', 'value_partisan_efficiency'], ['label_spies_caught', 'value_spies_caught'],
		['label_our_neutrality', 'value_our_neutrality']]
	for i in range(rows.size()):
		var y: float = r.position.y + 186.0 + i * 31.0
		var rr := Rect2(x, y, w, 28.0)
		var over: bool = rr.has_point(_mouse())
		_strip(rr, 0.5 if over else 0.0)
		var lab: String = _txt(rows[i][0])
		_text(text_font, _clip(text_font, lab, w - 110.0, 16), Vector2(x + 8.0, y + 20.0), 16, REST)
		var raw: String = _st(rows[i][1]).get('text', '')
		_text(mono, _plain(raw), Vector2(rr.end.x - 8.0, y + 20.0), 16, _tone(raw, WHITE), 0.5, 2)
	if _st('foreign_spy_actions_indicator').get('shown', false):
		var ir := _r('foreign_spy_actions_indicator')
		if ir.size.x > 0.0:
			draw_colored_polygon(_cut(ir, 5.0), Color(LIT, 0.9))
			_text(mono, '!', Vector2(ir.get_center().x, ir.get_center().y + 6.0), 16, WHITE, 0.0, 1)
	_priority_row('own_priority', _txt('label_spies_priority'))
	_text(mono, words['OPENHOI_INT_HOME_MISSIONS'].to_upper(), Vector2(x, r.position.y + 410.0), 9, DIM, 2.0)
	_rail('our_spy_missions')

# 04 to 09: the chosen country.
func _draw_target():
	var t := _target_rect()
	var x: float = t.position.x + 12.0
	var w: float = t.size.x - 24.0
	var flag = _st('country_flag').get('flag')
	draw_rect(Rect2(x, t.position.y + 44.0, 82, 56), Color(0, 0, 0, 0.75))
	if flag != null:
		draw_texture_rect(flag, Rect2(x + 1.0, t.position.y + 45.0, 80, 54), false)
	var room: float = w - 96.0 - (56.0 if _st('faction_symbol_icon').get('shown', false) else 0.0)
	var name: String = _txt('label_nation')
	var npx := _fit(text_font, name, room, 26, 17)
	var lines := _wrap(text_font, name, room, npx)
	var ny: float = t.position.y + (74.0 if lines.size() == 1 else 64.0)
	for line in lines.slice(0, 2):
		_text(text_font, line, Vector2(x + 96.0, ny), npx, WHITE)
		ny += npx + 3.0
	# The spies there: the figure in its colour, a bar of ten.
	var sraw: String = _st('value_active_spies').get('text', '')
	_text(mono, _txt('label_active_spies').to_upper(), Vector2(x, t.position.y + 124.0), 9, DIM, 2.0)
	_text(mono, _plain(sraw), Vector2(x, t.position.y + 158.0), 30, _tone(sraw, WHITE), 0.5)
	var br := _r('spy_bar')
	# Its ten cells cut at a corner, so only where each is wider than its cut (a narrow interface leaves the column thin).
	if br.size.x > 9.0 * 4.0 + 10.0 * 7.0:
		var level: int = clamp(int(_st('spy_bar').get('frame', 1)) - 1, 0, 10)
		var pw: float = (br.size.x - 9.0 * 4.0) / 10.0
		for i in range(10):
			var pr := Rect2(br.position.x + i * (pw + 4.0), br.position.y + 6.0, pw, br.size.y - 8.0)
			draw_colored_polygon(_cut(pr, 3.0), _tone(sraw, MID) if i < level else Color(0, 0, 0, 0.55))
			if i >= level:
				draw_rect(pr, Color(1, 1, 1, 0.06), false, 1.0)
	_priority_row('target_priority', _txt('target_priority_label'))
	# Covert points, and the coup.
	var craw: String = _st('covert_ops_value').get('text', '')
	_text(mono, _txt('covert_ops_label').to_upper(), Vector2(x, t.position.y + 240.0), 9, DIM, 2.0)
	_text(mono, _plain(craw), Vector2(x, t.position.y + 266.0), 22, _tone(craw, WHITE), 0.5)
	var coup := _st('attempt_coup_button')
	if coup.get('shown', false):
		var off: bool = coup.get('disabled', false)
		_key(_r('attempt_coup_button'), _plain(coup.get('text', '')).to_upper(), light.get('attempt_coup_button', 0.0), off, coup.get('held', false), not off, 12)
	_rail('spy_missions')
	_draw_ring()
	# 07 The estimates.
	for i in range(ESTIMATES.size()):
		var tr := _est_tile(i)
		_tile(tr, 5.0)
		var word: String = words.get(ESTIMATES[i][2], '')
		var raw: String = _st(ESTIMATES[i][0]).get('text', '')
		var fig: String = _plain(raw)
		var fpx := _fit(mono, fig, tr.size.x * 0.42, 14, 10)
		var fw: float = _width(mono, fig, fpx, 0.0)
		_text(text_font, _clip(text_font, word, tr.size.x - 40.0 - fw - 10.0, 14), Vector2(tr.position.x + 32.0, tr.position.y + 18.0), 14, REST)
		_text(mono, fig, Vector2(tr.end.x - 8.0, tr.position.y + 18.0), fpx, _tone(raw, WHITE), 0.0, 2)
	# 08 The research seen.
	var rs := _res_rect()
	for i in range(RESEARCH.size()):
		var y: float = rs.position.y + 54.0 + i * 56.0
		_text(mono, _txt(RESEARCH[i][0]).to_upper(), Vector2(rs.position.x + 12.0, y), 9, DIM, 2.0)
		var list = el.get(RESEARCH[i][1])
		if list != null and list.Count == 0:
			_text(text_font, words['OPENHOI_INT_NONE_KNOWN'], Vector2(rs.position.x + 22.0, y + 24.0), 14, OFF)
	# 09 Their state: what the list shows, its words over it.
	var s := _state_rect()
	var label: String = _txt('units_label')
	_text(text_font, _clip(text_font, label, s.size.x - 24.0, 17), Vector2(s.position.x + 12.0, s.position.y + 106.0), 17, WHITE)
	draw_line(Vector2(s.position.x + 12.0, s.position.y + 114.0), Vector2(s.end.x - 12.0, s.position.y + 114.0), Color(1, 1, 1, 0.06), 1.0)
	var q = el.get('unit_queue')
	var mins: int = 0
	for n in ['minister_list1', 'minister_list2']:
		var l = el.get(n)
		if l != null:
			mins += l.Count
	if q != null and q.Count == 0 and mins == 0:
		_text(text_font, words['OPENHOI_INT_NONE_SEEN'], Vector2(s.position.x + 22.0, s.position.y + 146.0), 15, OFF)
	_rail('unit_queue')
	_state_rail()

func _state_rail():
	if state_view == null or state_total <= state_view.size.y + 1.0:
		return
	var r := Rect2(state_view.position, state_view.size)
	var x := r.end.x + 5.0
	draw_rect(Rect2(x, r.position.y, 3.0, r.size.y), Color(0, 0, 0, 0.5))
	var h: float = max(r.size.y * r.size.y / state_total, 18.0)
	var y: float = r.position.y + (r.size.y - h) * state_scroll / max(state_total - r.size.y, 1.0)
	draw_rect(Rect2(x, y, 3.0, h), Color(0.5, 0.5, 0.54, 0.8))
	draw_rect(Rect2(x, y, 3.0, 2.0), LIT)

# 06 The parties: a ring of their shares, the one under the pointer named by the game's tooltip and its share in the
# middle; each share in its colour beside the ring.
func _draw_ring():
	var p := _parties_rect()
	var rr := _ring_rect()
	var c := rr.get_center()
	var outer: float = rr.size.x / 2.0
	var inner: float = outer * 0.6
	var sl: Array = _st('political_popularity_chart').get('slices', [])
	draw_circle(c, outer + 4.0, Color(0, 0, 0, 0.45))
	var start := 0.0
	for i in range(sl.size()):
		var pct: float = float(sl[i][0])
		if pct <= 0.0:
			continue
		var col: Color = _seen(sl[i][1])
		var a0: float = start / 100.0
		var a1: float = (start + pct) / 100.0
		start += pct
		var grow := 5.0 if i == hover else 0.0
		var lit := col.lerp(Color(1, 1, 1), 0.15) if i == hover else col.darkened(0.12)
		var pts := PackedVector2Array()
		var steps: int = max(2, int((a1 - a0) * 120.0))
		for k in range(steps + 1):
			var a: float = lerp(a0, a1, float(k) / steps) * TAU
			pts.append(c + Vector2(cos(a), -sin(a)) * (outer + grow))
		for k in range(steps, -1, -1):
			var a: float = lerp(a0, a1, float(k) / steps) * TAU
			pts.append(c + Vector2(cos(a), -sin(a)) * inner)
		draw_colored_polygon(pts, lit)
		var e := Vector2(cos(a0 * TAU), -sin(a0 * TAU))
		draw_line(c + e * inner, c + e * (outer + grow), Color(0.02, 0.02, 0.025, 0.9), 2.0)
	draw_arc(c, inner, 0.0, TAU, 64, Color(0, 0, 0, 0.7), 2.0)
	var biggest := -1
	for i in range(sl.size()):
		if biggest < 0 or float(sl[i][0]) > float(sl[biggest][0]):
			biggest = i
	var shown := hover if hover >= 0 else biggest
	if shown >= 0 and shown < sl.size():
		var col2: Color = _seen(sl[shown][1])
		_text(mono, '%d%%' % int(sl[shown][0]), c + Vector2(0, 9.0), 24, col2.lerp(WHITE, 0.35), 0.5, 1)
	# The shares beside the ring, largest first, in two columns where they need them.
	var order := []
	for i in range(sl.size()):
		if float(sl[i][0]) > 0.0:
			order.append(i)
	order.sort_custom(func(a, b): return float(sl[a][0]) > float(sl[b][0]))
	var lx: float = rr.end.x + 24.0
	var room: float = p.end.x - 14.0 - lx
	var per: int = max(1, int((p.end.y - 14.0 - (rr.position.y + 4.0)) / 24.0))
	var cols: int = 2 if order.size() > per and room > 150.0 else 1
	var cw: float = room / cols
	for j in range(min(order.size(), per * cols)):
		var i: int = order[j]
		var col3: Color = _seen(sl[i][1])
		var y: float = rr.position.y + 4.0 + (j % per) * 24.0
		var x: float = lx + (j / per) * cw
		var on := i == hover
		draw_rect(Rect2(x, y + 3.0, 10.0, 14.0), col3.lerp(Color(1, 1, 1), 0.2) if on else col3)
		_text(mono, '%d%%' % int(sl[i][0]), Vector2(x + 18.0, y + 15.0), 14, WHITE if on else REST, 0.5)

# A party's colour as drawn on the dark well: one near black lifted to a dark grey, so its share shows.
func _seen(col: Color) -> Color:
	var l: float = col.get_luminance()
	if l < 0.16:
		return col.lerp(Color(0.42, 0.42, 0.45), (0.16 - l) / 0.16 * 0.8)
	return col

func _draw_tabs():
	for n in ['button_viewproduction', 'button_viewministers']:
		var s := _st(n)
		if not s.get('shown', false):
			continue
		var lab := 'view_production_label' if n == 'button_viewproduction' else 'view_minister_label'
		var chosen: bool = int(s.get('frame', 1)) == 2
		_key(_r(n), _txt(lab).to_upper(), light.get(n, 0.0), s.get('disabled', false), s.get('held', false), chosen, 12)

# A country of the list: its flag, its name, the threat it is to us, our covert points and spies there, our priority.
func _draw_nation():
	var w := _list_width()
	var t: float = max(light.get('country_button', 0.0), max(light.get('country_icon', 0.0), light.get('priority', 0.0)))
	var tag: String = String(_st('country_icon').get('country', ''))
	var chosen: bool = tag != '' and tag == Engine.get_meta('bi_int_chosen', '')
	var r := Rect2(0, 0, w, NATION_H - 2.0)
	if chosen:
		draw_colored_polygon(_cut(r, 6.0), Color(0.17, 0.075, 0.065, 0.95))
		draw_rect(Rect2(0, 3, 3, r.size.y - 6.0), LIT)
	_strip(r, t * 0.8)
	var flag = _st('country_icon').get('flag')
	draw_rect(Rect2(7, 5, 38, 26), Color(0, 0, 0, 0.7))
	if flag != null:
		draw_texture_rect(flag, Rect2(8, 6, 36, 24), false)
	var name: String = _txt('name')
	_text(text_font, _clip(text_font, name, w - 54.0 - 214.0, 17), Vector2(54, 24), 17, WHITE if chosen or t > 0.5 else REST)
	var cols := [['threat', w - 182.0], ['covert', w - 132.0], ['spy_level', w - 85.0]]
	for c in cols:
		var raw: String = _st(c[0]).get('text', '')
		_text(mono, _plain(raw), Vector2(c[1], 23.0), 14, _tone(raw, REST), 0.0, 1)
	var pt: float = light.get('priority', 0.0)
	_pips(Vector2(w - 56.0, NATION_H / 2.0 - 1.0), int(_st('priority').get('frame', 1)), pt)

# A mission: its name, the whole row our priority for it.
func _draw_mission():
	var w := _list_width()
	var t: float = light.get('priority', 0.0)
	var r := Rect2(0, 0, w, MISSION_H - 4.0)
	draw_colored_polygon(_cut(r, 6.0), TILE.lerp(Color(0.14, 0.085, 0.078, 0.96), t))
	draw_rect(Rect2(0, 0, w, 1), Color(1, 1, 1, 0.05 + 0.05 * t))
	var frame: int = int(_st('priority').get('frame', 1))
	draw_rect(Rect2(0, 6, 2, r.size.y - 12.0), Color(LIT, 0.9) if frame > 1 else Color(1, 1, 1, 0.08 + 0.5 * t))
	var title: String = _txt('title')
	_text(text_font, _clip(text_font, title, w - 24.0 - _pips_w() - 12.0, 16), Vector2(12, 23), 16, WHITE if frame > 1 or t > 0.5 else REST)
	_pips(Vector2(w - 10.0 - _pips_w(), r.size.y / 2.0), frame, t)

# A unit seen being built: its counter, name, how many more follow, its progress.
func _draw_prod():
	var w := _list_width()
	var r := Rect2(0, 0, w, PROD_H - 4.0)
	_tile(r)
	var name: String = _txt('unit_name')
	var series: String = _txt('series_info')
	var sw: float = _width(mono, series, 13, 0.5) if series != '' else 0.0
	_text(text_font, _clip(text_font, name, w - 66.0 - sw - 20.0, 16), Vector2(64, 21), 16, WHITE)
	if series != '':
		_text(mono, series, Vector2(w - 10.0, 21), 13, MID, 0.5, 2)
	var target: String = _txt('unit_target')
	var share: float = float(_st('prodqueue_progress').get('value', 0.0))
	var bar := Rect2(64, 30, w - 76.0, 6)
	draw_rect(bar, Color(0, 0, 0, 0.6))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * clamp(share, 0.0, 1.0), bar.size.y)), Color(0.62, 0.62, 0.66, 0.9))
	if target != '':
		_text(mono, _clip(mono, target.to_upper(), w - 80.0, 9), Vector2(64, 46), 9, DIM, 1.0)

# A line of what the spies know of its research.
func _draw_research():
	var w := _list_width()
	var raw: String = _st('label').get('text', '')
	draw_rect(Rect2(2, 8, 4, 4), RED)
	var line: String = _plain(raw)
	_text(text_font, _clip(text_font, line, w - 20.0, 15), Vector2(14, 17), 15, _tone(raw, REST))

# A post of its cabinet: the portrait, the post, the minister, his personality.
func _draw_fmin():
	var w := _list_width()
	var h := FMIN_H - 6.0
	var card := Rect2(0, 0, w, h)
	draw_colored_polygon(_cut(card, 8.0), TILE)
	draw_rect(Rect2(0, 0, w, 1), Color(1, 1, 1, 0.06))
	var col: Color = _st('legend_color').get('colour', OFF)
	draw_rect(Rect2(0, 0, 3, h), col)
	draw_rect(Rect2(7, 3, 42, h - 6.0), Color(0, 0, 0, 0.7))
	var post: String = _txt('title').to_upper()
	_text(mono, _clip(mono, post, w - 70.0, 10), Vector2(58, 16), 10, LIT, 1.0)
	_text(text_font, _clip(text_font, _txt('name'), w - 70.0, 18), Vector2(58, 36), 18, WHITE)
	_text(text_font, _clip(text_font, _txt('personality'), w - 70.0, 14), Vector2(58, 52), 14, MID)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name, parent='.'):
    return node(name, parent=parent, meta={'openhoi_element': '"bare"'})


def gd_shown(name, parent='.'):
    return node(name, parent=parent, meta={'openhoi_element': 'true'})


def gd_list(name, parent='.'):
    return node(name, parent=parent, meta={'openhoi_element': 'true', 'openhoi_bar': '"glide"'})


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


def state_view():
    out = '\n'.join(['[node name="StateView" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                     'clip_contents = true']) + '\n\n'
    out += '\n'.join(['[node name="StateCanvas" type="Control" parent="StateView"]', 'layout_mode = 0',
                      'mouse_filter = 2']) + '\n\n'
    for n in ['minister_list1', 'minister_list2']:
        out += gd_list(n, parent='StateView/StateCanvas')
    return out


ROW_SIZES = {'nation': 'Vector2(400, 36)', 'mission': 'Vector2(300, 38)', 'prod': 'Vector2(340, 48)',
             'research': 'Vector2(340, 24)', 'fmin': 'Vector2(340, 62)'}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_int"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_int")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    # window, file, kind, what
    ('country_espionage', 'int_page.tscn', 'page', 'The intelligence screen, a page hung from the screens\' tabs'),
    ('own_country_info', 'int_home.tscn', 'home', 'The intelligence screen\'s home front'),
    ('country_espionage/country_info', 'int_target.tscn', 'target', 'The intelligence screen\'s chosen country'),
    ('country_info_sections', 'int_tabs.tscn', 'tabs', 'The chosen country\'s production and cabinet tabs'),
    ('espionage_faction_box_window', 'int_faction.tscn', 'faction', 'A faction\'s key of the intelligence lists'),
    ('espionage_country_entry', 'int_nation.tscn', 'nation', 'A country of the intelligence screen\'s list'),
    ('spy_mission_entry', 'int_mission.tscn', 'mission', 'A spies\' mission and our priority for it'),
    ('spy_production_queue_entry', 'int_prod.tscn', 'prod', 'A unit the spies see being built'),
    ('espionage_research_entry', 'int_research.tscn', 'research', 'A line of what the spies know of research'),
    ('foreign_minister_entry', 'int_minister.tscn', 'fmin', 'A post of the chosen country\'s cabinet'),
]

ESTIMATES = [('national_unity_number', 'icon_national_unity'), ('manpower_number', 'icon_manpower'),
             ('dissent_number', 'icon_dissent'), ('ic_number', 'icon_ic_small'),
             ('supplies_number', 'icon_supplies_small'), ('fuel_number', 'icon_fuel_small'),
             ('money_number', 'icon_money_small'), ('leadership_number', 'icon_leadership'),
             ('diplomacy_number', 'icon_diplomacy'), ('espionage_number', 'icon_espionage'),
             ('energy_number', 'icon_energy_small'), ('metal_number', 'icon_metal_small'),
             ('raremat_number', 'icon_raremat_small'), ('oil_number', 'icon_oil_small')]


def bodies():
    page = plate('Page')
    for n in ['headline_espionage', 'automation_setting', 'mode_arrow_left', 'mode_arrow_right', 'close_button',
              'majors_button', 'neighbours_button', 'unaligned_button', 'all_button', 'sortby_name_button',
              'sortby_threat_button', 'sortby_covert_button', 'sortby_spy_level_button', 'sortby_spy_priority_button']:
        page += gd_bare(n)
    page += gd_list('country_listbox')
    # Where the engine lays what it makes beside the window: the continents' buttons bare, the factions' boxes as they
    # are (each drawn by its own scene).
    page += gd_bare('espionage_continent_offset') + gd_shown('espionage_faction_start')
    page += gd_shown('own_country_info') + gd_shown('country_info')
    out = {'page': page}
    home = ''.join(gd_bare(n) for n in [
        'country_flag', 'label_nation', 'label_active_foreign_spies', 'value_active_foreign_spies', 'label_active_spies',
        'value_active_spies', 'label_partisan_efficiency', 'value_partisan_efficiency', 'label_spies_caught',
        'value_spies_caught', 'label_our_neutrality', 'value_our_neutrality', 'label_spies_priority',
        'label_free_spies', 'value_free_spies', 'own_priority', 'foreign_spy_actions_indicator'])
    out['home'] = home + gd_list('our_spy_missions')
    target = ''.join(gd_bare(n) for n in [
        'country_flag', 'label_nation', 'label_active_spies', 'value_active_spies', 'spy_bar', 'target_priority_label',
        'covert_ops_label', 'covert_ops_value', 'current_research_label', 'top_tech_label', 'weak_tech_label',
        'units_label', 'political_popularity_chart'])
    target += ''.join(gd_bare(num) for num, _ in ESTIMATES) + ''.join(gd_shown(icon) for _, icon in ESTIMATES)
    target += gd_shown('faction_symbol_icon')
    for n in ['spy_missions', 'current_research', 'top_tech', 'weak_tech', 'unit_queue']:
        target += gd_list(n)
    target += state_view()
    target += gd_shown('country_info_sections')
    # The keys last, over the figures they share rows with.
    target += gd_bare('target_priority') + gd_bare('attempt_coup_button')
    out['target'] = target
    out['tabs'] = ''.join(gd_bare(n) for n in ['view_production_label', 'view_minister_label', 'button_viewproduction',
                                                 'button_viewministers'])
    out['faction'] = gd_bare('faction_symbol_button')
    out['nation'] = ''.join(gd_bare(n) for n in ['name', 'threat', 'covert', 'spy_level', 'country_button',
                                                   'country_icon', 'priority'])
    out['mission'] = gd_bare('title') + gd_bare('priority')
    out['prod'] = gd_shown('counter_type') + ''.join(gd_bare(n) for n in ['prodqueue_progress', 'series_info',
                                                                          'unit_name', 'unit_target'])
    out['research'] = gd_bare('label')
    out['fmin'] = gd_shown('photo') + ''.join(gd_bare(n) for n in ['legend_color', 'title', 'name', 'personality'])
    return out


WORDS = [
    ('OPENHOI_INT_HOME', 'Home front'), ('OPENHOI_INT_LISTS', 'Lists'), ('OPENHOI_INT_NATIONS', 'Nations'),
    ('OPENHOI_INT_TARGET', 'Target'), ('OPENHOI_INT_MISSIONS', 'Missions'), ('OPENHOI_INT_PARTIES', 'Parties'),
    ('OPENHOI_INT_ESTIMATES', 'Estimates'), ('OPENHOI_INT_RESEARCH', 'Research'), ('OPENHOI_INT_STATE', 'Their state'),
    ('OPENHOI_INT_PRIO_0', 'None'), ('OPENHOI_INT_PRIO_1', 'Low'), ('OPENHOI_INT_PRIO_2', 'Medium'),
    ('OPENHOI_INT_PRIO_3', 'High'), ('OPENHOI_INT_PRIORITY', 'Priority'), ('OPENHOI_INT_SHOW', 'Show'),
    ('OPENHOI_INT_FACTIONS', 'Factions'), ('OPENHOI_INT_CONTINENTS', 'Continents'),
    ('OPENHOI_INT_HOME_MISSIONS', 'Missions at home'), ('OPENHOI_INT_NONE_SEEN', 'Nothing seen'),
    ('OPENHOI_INT_NONE_KNOWN', 'Nothing known'),
    ('OPENHOI_INT_E_UNITY', 'National unity'), ('OPENHOI_INT_E_MANPOWER', 'Manpower'),
    ('OPENHOI_INT_E_DISSENT', 'Dissent'), ('OPENHOI_INT_E_IC', 'Industry'), ('OPENHOI_INT_E_SUPPLIES', 'Supplies'),
    ('OPENHOI_INT_E_FUEL', 'Fuel'), ('OPENHOI_INT_E_MONEY', 'Money'), ('OPENHOI_INT_E_LEADERSHIP', 'Leadership'),
    ('OPENHOI_INT_E_DIPLOMACY', 'Diplomats'), ('OPENHOI_INT_E_ESPIONAGE', 'Spies'), ('OPENHOI_INT_E_ENERGY', 'Energy'),
    ('OPENHOI_INT_E_METAL', 'Metal'), ('OPENHOI_INT_E_RAREMAT', 'Rare materials'), ('OPENHOI_INT_E_OIL', 'Crude oil'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/intelligence.csv')
    lines = ["#The intelligence screen's own words for OpenHOI3 (interface/openhoi/scenes/int_*.tscn, "
             "make_intel_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def strip_windows(root):
    """Takes out the engine's drop of the DDS page and the view over its ministers: the scenes do both themselves."""
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    removed = 0
    begin = "# BlackICE's own: the intelligence screen's ministers as one column (make_intel_screen.py) - begin"
    end = "# BlackICE's own: the intelligence screen's ministers as one column - end"
    if begin in raw:
        start = raw.index(begin)
        stop = raw.index(end, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
        removed += 1
    motion = ('window_motion = {' + nl + '\twindow = "country_espionage"' + nl)
    if motion in raw:
        start = raw.index(motion)
        stop = raw.index(nl + '}' + nl, start) + len(nl + '}' + nl)
        # Its comment above goes with it.
        head = raw.rfind(nl + nl, 0, start)
        raw = raw[:head + len(nl + nl)] + raw[stop:]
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
    begin = '# BEGIN intelligence (make_intel_scenes.py)'
    end = '# END intelligence'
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
