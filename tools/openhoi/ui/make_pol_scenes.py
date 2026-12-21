"""The politics screen as scenes (2026-12-20): the page hung from the screens' tabs, as wide as the screen up to the
minimap's plate, as diplomacy's, production's and technology's are, in three columns:

  the left    01 the government - its kind, the elections line, the ruling party, the faction's sign, and the
              mobilisation key at its foot; 02 the laws - a row a law group, its law in force, a press opening its choice
  the middle  03 the cabinet - a card a post: the portrait, the post, the minister, Replace, personality, every effect
  the right   04 the parties - a ring of their popularity (a tooltip a party through the game's own pie, laid over it)
              over a table of each party's popularity and organisation; 05 strategic warfare; 06 occupation - the
              occupied countries' policies, Liberate and Create puppet

The five choices (a minister, a law, a policy, a puppet, a country to liberate) are cards over the dimmed page, rising
into place and sinking as they go, by themselves (no engine motions: their window_motions are taken out of windows.txt).

Scenes written (interface/openhoi/scenes/):
  pol_page.tscn       country_politics           pol_minister.tscn   minister_entry (a cabinet card)
  pol_law.tscn        current_law_entry          pol_policy.tscn     current_policy_entry
  pol_party.tscn      political_legend_item      pol_org.tscn        org_chart (lays the organisation bars)
  pol_sw.tscn         strat_warfare              pol_choose_*.tscn   the five choice windows
  pol_mrow.tscn       minister_select_entry      pol_lrow.tscn       possible_law_entry
  pol_prow.tscn       possible_policy_entry      pol_crow.tscn       puppet_entry, liberate_entry

What the page and its rows say to each other goes through Engine metas (bi_pol_*): the page's rectangle (the choices'
veil), the pie's slices and the hovered party, the parties' names, the organisation bars' figures and where each row
draws its bar (where the org scene lays the game's bar, for its tooltip). A party is matched across them by its colour.

Usage: python make_pol_scenes.py <BlackICE checkout>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/country_politics.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_pol_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const M := 18.0
const GAP := 16.0
const TOP := 80.0
const EDGE := 16.0
const RIGHT_ROOM := 404.0
# The left column's width, the right column's; the government's height, the parties', strategic warfare's.
const AW := 400.0
const CW := 420.0
const GOV_H := 236.0
const SW_H := 150.0
const OCC_H := 200.0
# BlackICE's National Focus, under the laws (script/openhoi/windows/bice/focus.lua).
const FOCUS_H := 214.0
const BLD_H := 226.0
# A cabinet card's height (the rows' own, as the lists count them), a party's line, the ring's breadth.
const CARD_H := 136.0
const PARTY_H := 32.0
const RING := 210.0
const WHEEL := 72.0
# The choices: each window's title, list, cancel key and description, and the words over its title.
const CHOICE := {
	'cmin': ['minister_position', 'minister_list_select_new', 'cancel', '', 'OPENHOI_POL_K_MINISTER'],
	'claw': ['category', 'law_list', 'cancel', '', 'OPENHOI_POL_K_LAW'],
	'cpol': ['category', 'policy_list', 'cancel', '', 'OPENHOI_POL_K_POLICY'],
	'cpup': ['label_puppet', 'select_list', 'back_button', 'description', 'OPENHOI_POL_K_PUPPET'],
	'clib': ['label_liberate', 'select_list', 'back_button', 'description', 'OPENHOI_POL_K_LIBERATE'],
}
const CARD_W := 680.0

var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var going := false
var sweep := 1.0
var appear := 1.0       # a choice coming forward: nought away, one in place
var lit_names := []     # what lights under the pointer here
var last_sig := ''      # what the scene last drew from: drawn again only when it changes
var hover := -1         # the ring's slice under the pointer
var slices_ref = null
var veil: ColorRect
var bars := {}          # the organisation bars, by their names
var seen_frame := 0
var cab_view: Control
var cab_canvas: Control
var cab_scroll := 0.0
var cab_aim := 0.0   # where the wheel sent the cabinet; cab_scroll eases to it
var cab_total := 0.0
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_DIP_AUTOMATION', 'OPENHOI_POL_GOVERNMENT', 'OPENHOI_POL_LAWS',
		'OPENHOI_POL_CABINET', 'OPENHOI_POL_PARTIES', 'OPENHOI_POL_WARFARE', 'OPENHOI_POL_OCCUPATION',
		'OPENHOI_POL_RULING', 'OPENHOI_POL_POPULARITY', 'OPENHOI_POL_ORGANISATION', 'OPENHOI_POL_PARTY',
		'OPENHOI_POL_CONVOYS', 'OPENHOI_POL_ALLIES', 'OPENHOI_POL_BOMBING', 'OPENHOI_POL_ENACT', 'OPENHOI_POL_APPLY',
		'OPENHOI_POL_IN_FORCE', 'OPENHOI_POL_NONE_OCCUPIED', 'OPENHOI_POL_K_MINISTER', 'OPENHOI_POL_K_LAW',
		'OPENHOI_POL_K_POLICY', 'OPENHOI_POL_K_PUPPET', 'OPENHOI_POL_K_LIBERATE', 'OPENHOI_POL_CHOOSE',
		'OPENHOI_POL_VACANT', 'OPENHOI_POL_SELECT', 'OPENHOI_POL_NOT_ALLOWED', 'OPENHOI_POL_EFFECTS'])

func _ready():
	_collect(self)
	veil = get_node_or_null('Veil')
	cab_view = get_node_or_null('CabView')
	if cab_view != null:
		cab_canvas = cab_view.get_node('CabCanvas')
	set_process_input(KIND == 'page')
	if veil != null:
		veil.gui_input.connect(_veil_input)
	if KIND == 'page':
		drop = 1.0
	match KIND:
		'page': lit_names = ['close_button', 'mode_arrow_left', 'mode_arrow_right', 'mobilize', 'demobilize', 'revolt',
			'liberate_country', 'create_puppet']
		'minister', 'mrow': lit_names = ['replace_minister']
		'law', 'lrow', 'prow': lit_names = ['select_button']
		'policy': lit_names = ['select_button', 'country_icon']
		'crow': lit_names = ['vassal_selection_button', 'selection_button']
		'cmin', 'claw', 'cpol': lit_names = ['cancel']
		'cpup', 'clib': lit_names = ['back_button']
	if KIND == 'org':
		for n in el:
			if String(n).ends_with('_org'):
				bars[n] = el[n]

# The pointer in this scene's terms, from the viewport's own (the interface's canvas layer makes the canvas's wrong).
func _mouse() -> Vector2:
	return get_global_transform_with_canvas().affine_inverse() * get_viewport().get_mouse_position()

func _is_choice() -> bool:
	return CHOICE.has(KIND)

func _is_row() -> bool:
	return KIND in ['minister', 'law', 'policy', 'party', 'mrow', 'lrow', 'prow', 'crow']

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	if _is_row() or KIND == 'org' or KIND == 'sw':
		# The many: none of them busy while out of sight.
		set_process(is_visible_in_tree())
		last_sig = ''
		laid = 0
		return
	if KIND == 'page':
		_page_shown()
	elif _is_choice():
		# While it goes the engine holds it outside its hidden window, which tells it it is shown: its window says.
		if not is_visible_in_tree() or window == null or not window.visible:
			return
		going = false
		laid = 0
		if motion != null:
			motion.kill()
		appear = 0.0
		motion = create_tween()
		motion.tween_property(self, 'appear', 1.0, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

# The page shown: it drops from under the screens' tabs, as a sheet pulled down by its bookmark; its sections' red lines
# and the parties' ring drawn out after it lands.
func _page_shown():
	if not is_visible_in_tree():
		if not going:
			_publish(false)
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
	if KIND == 'page':
		going = true
		if motion != null:
			motion.kill()
		motion = create_tween()
		motion.tween_property(self, 'drop', 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		motion.tween_callback(func():
			going = false
			_publish(false))
		return 0.25
	if _is_choice():
		going = true
		if motion != null:
			motion.kill()
		motion = create_tween()
		motion.tween_property(self, 'appear', 0.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		return 0.19
	return 0.0

func _height() -> float:
	return get_viewport_rect().size.y - window.global_position.y

# ---------------------------------------------------------------------------------------------------------------------
# Every frame.

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	if KIND == 'org':
		_follow_rows()
		return
	if KIND == 'party':
		_publish_party()
	if KIND == 'policy':
		Engine.set_meta('bi_pol_occupied', Engine.get_process_frames())
	if laid < 12 or _is_choice() or KIND == 'sw':
		laid += 1
		_lay_out()
	if _is_choice():
		modulate.a = appear
	var moved := _lights(delta)
	if KIND == 'page':
		position.y = -drop * (_height() + 40.0)
		_publish(true)
		if cab_canvas != null:
			cab_aim = clamp(cab_aim, 0.0, max(0.0, cab_total - cab_view.size.y))
			cab_scroll = cab_aim if abs(cab_aim - cab_scroll) < 0.5 else lerpf(cab_scroll, cab_aim, minf(1.0, delta * 14.0))
			cab_canvas.position.y = -cab_scroll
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

# What the scene draws from, as one string.
func _sig() -> String:
	match KIND:
		'page':
			var pie := _st('political_popularity_chart')
			var sl = pie.get('slices')
			if not is_same(sl, slices_ref):
				slices_ref = sl
				hover = -2
			var h := _hovered_slice()
			var changed := h != hover
			hover = h
			return '%s|%s|%s|%s|%s|%s|%s|%s|%d|%d|%s|%s' % [cab_scroll, drop, sweep, _txt('government_type'), _txt('government_desc'),
				_txt('ruling_ideology'), _txt('automation_setting'), _txt('headline_politics'), hover, _held(),
				changed, _occupied_seen()]
		'minister', 'mrow':
			return '%s|%s|%s|%s|%s|%s|%d|%s|%s' % [_txt('title'), _txt('name'), _txt('personality'),
				_st('ability').get('text', ''), _st('legend_color').get('colour', Color.WHITE),
				_st('legend_color').get('shown', false), _held(), _st('replace_minister').get('disabled', false),
				_list_width()]
		'law':
			return '%s|%s|%d|%s' % [_txt('category'), _txt('which'), _held(), _list_width()]
		'policy':
			return '%s|%s|%s|%d|%s' % [_txt('country'), _txt('which'), _st('country_icon').get('country', ''), _held(),
				_list_width()]
		'party':
			return '%s|%s|%s|%s|%s' % [_txt('title'), _st('legend_color').get('colour', Color.WHITE), _party_figures(),
				_row_over(), _list_width()]
		'lrow', 'prow':
			return '%s|%s|%s|%s|%d|%s' % [_txt('name'), _st('effect').get('text', ''),
				_st('current_indicator').get('shown', false), _st('select_button').get('disabled', false), _held(),
				_list_width()]
		'crow':
			return '%s|%s|%s|%d|%s' % [_txt('name'), _txt('provinces'), _flag_country(), _held(), _list_width()]
		'sw':
			return '%s|%s|%s' % [_st('convoys_val').get('text', ''), _st('allies_val').get('text', ''),
				_st('bombs_val').get('text', '')]
	if _is_choice():
		var c: Array = CHOICE.get(KIND, ['', '', '', '', ''])
		var list := _st(String(c[1]))
		return '%s|%s|%s|%s|%d|%s' % [appear, _txt(String(c[0])), _txt(String(c[3])), list.get('value', 0.0), _held(),
			list.get('scrolls', false)]
	return ''

func _list_width() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return 360.0

# ---------------------------------------------------------------------------------------------------------------------
# The page's columns, and what it says to the windows beside it and in it.

func _cols() -> Array:
	var right: float = get_viewport_rect().size.x - RIGHT_ROOM - window.global_position.x
	var ax := M
	var cx: float = right - M - CW
	var bx: float = ax + AW + GAP
	var bw: float = cx - GAP - bx
	var foot: float = _height() - 17.0
	return [ax, bx, bw, cx, right, foot]

func _gov_rect() -> Rect2:
	return Rect2(M, TOP, AW, GOV_H)

func _laws_rect() -> Rect2:
	var c := _cols()
	var foot: float = c[5] - (FOCUS_H + GAP if has_node('BiceFocus') else 0.0)
	return Rect2(M, TOP + GOV_H + GAP, AW, foot - (TOP + GOV_H + GAP))

func _focus_rect() -> Rect2:
	var c := _cols()
	return Rect2(M, c[5] - FOCUS_H, AW, FOCUS_H)

func _cab_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[1], TOP, c[2], c[5] - TOP - GAP - OCC_H - (BLD_H + GAP if has_node('BiceBuildings') else 0.0))

func _bld_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[1], c[5] - OCC_H - GAP - BLD_H, c[2], BLD_H)

func _occ_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[1], c[5] - OCC_H, c[2], OCC_H)

func _parties_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[3], TOP, CW, c[5] - TOP - GAP - SW_H)

func _sw_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[3], c[5] - SW_H, CW, SW_H)

func _ring_rect() -> Rect2:
	var p := _parties_rect()
	return Rect2(p.position.x + 18.0, p.position.y + 50.0, RING, RING)

func _publish(up: bool):
	if not up:
		for k in ['bi_pol_page', 'bi_pol_slices', 'bi_pol_hover', 'bi_pol_sw_w']:
			if Engine.has_meta(k):
				Engine.remove_meta(k)
		return
	var c := _cols()
	var g := get_global_transform()
	Engine.set_meta('bi_pol_page', Rect2(g * Vector2(-EDGE, 0.0), Vector2(c[4] + EDGE, _height())))
	Engine.set_meta('bi_pol_slices', _st('political_popularity_chart').get('slices', []))
	Engine.set_meta('bi_pol_hover', _slice_colour(hover))
	Engine.set_meta('bi_pol_sw_w', CW - 24.0)

func _slice_colour(i: int) -> String:
	var sl: Array = _st('political_popularity_chart').get('slices', [])
	if i < 0 or i >= sl.size():
		return ''
	var col: Color = sl[i][1]
	return col.to_html(false)

# The ring's slice under the pointer, or that of the party's line under it; -1 for none.
func _hovered_slice() -> int:
	var sl: Array = _st('political_popularity_chart').get('slices', [])
	var rr := _ring_rect()
	var off := _mouse() - rr.get_center()
	var radius := RING / 2.0
	if off.length() <= radius + 6.0 and off.length() >= radius * 0.55:
		var turn := fposmod(atan2(-off.y, off.x) / TAU, 1.0) * 100.0
		var start := 0.0
		for i in range(sl.size()):
			start += float(sl[i][0])
			if turn < start:
				return i
	var row: String = Engine.get_meta('bi_pol_row_hover', '')
	if row != '':
		for i in range(sl.size()):
			var col: Color = sl[i][1]
			if col.to_html(false) == row:
				return i
	return -1

func _occupied_seen() -> bool:
	return Engine.get_process_frames() - int(Engine.get_meta('bi_pol_occupied', -10)) < 3

# The wheel over the cabinet scrolls it, while no choice is up over the page.
func _input(event):
	if not (event is InputEventMouseButton) or not event.pressed or cab_view == null or not is_visible_in_tree():
		return
	if event.button_index != MOUSE_BUTTON_WHEEL_UP and event.button_index != MOUSE_BUTTON_WHEEL_DOWN:
		return
	var at: Vector2 = cab_view.get_global_transform_with_canvas().affine_inverse() * event.position
	if not Rect2(Vector2.ZERO, cab_view.size).has_point(at):
		return
	for w in ['minister_select_win', 'law_selection_window', 'policy_selection_window', 'puppet_select', 'liberate_select']:
		var e = el.get(w)
		if e != null and e.visible:
			return
	cab_aim += WHEEL * (-1.0 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0)
	get_viewport().set_input_as_handled()

# The cabinet's rail at its view's right.
func _cab_rail():
	if cab_view == null or cab_total <= cab_view.size.y + 1.0:
		return
	var r := Rect2(cab_view.position, cab_view.size)
	var x := r.end.x + 5.0
	draw_rect(Rect2(x, r.position.y, 3.0, r.size.y), Color(0, 0, 0, 0.5))
	var h: float = max(r.size.y * r.size.y / cab_total, 18.0)
	var y: float = r.position.y + (r.size.y - h) * cab_scroll / max(cab_total - r.size.y, 1.0)
	draw_rect(Rect2(x, y, 3.0, h), Color(0.5, 0.5, 0.54, 0.8))
	draw_rect(Rect2(x, y, 3.0, 2.0), LIT)

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	match KIND:
		'page': _lay_page()
		'minister': _lay_minister()
		'mrow': _lay_mrow()
		'law': _put(el.get('select_button'), Vector2(0, 0), Vector2(_list_width(), 52))
		'policy': _lay_policy()
		'lrow', 'prow': _lay_lrow()
		'crow': _lay_crow()
		'sw': _lay_sw()
	if _is_choice():
		_lay_choice()

func _lay_page():
	var c := _cols()
	var right: float = c[4]
	_lay_plate('Page', Rect2(-EDGE, -4.0, right + EDGE, _height() + 4.0 + EDGE))
	# Tooltips of this page and what is docked in it to its right, over the blurred map, level with what is hovered.
	set_meta('openhoi_tips_at', right + 34.0)
	# The header: the automation's slot and the close key at the right.
	var close_at := Vector2(right - M - 34.0, 20.0)
	_put(el.get('close_button'), close_at, Vector2(34, 34))
	_put(el.get('mode_arrow_right'), Vector2(close_at.x - 44.0, 25.0), Vector2(24, 24))
	_put(el.get('mode_arrow_left'), Vector2(close_at.x - 214.0, 25.0), Vector2(24, 24))
	_put(el.get('automation_setting'), Vector2(close_at.x - 186.0, 30.0))
	# 01 The government: the faction's sign at its upper right, the mobilisation key along its foot.
	var gov := _gov_rect()
	_fit_in(el.get('faction_symbol_icon'), Rect2(gov.end.x - 14.0 - 60.0, gov.position.y + 46.0, 60, 60))
	var key := Rect2(gov.position.x + 14.0, gov.end.y - 14.0 - 38.0, gov.size.x - 28.0, 38.0)
	for n in ['mobilize', 'demobilize', 'revolt']:
		_put(el.get(n), key.position, key.size)
	# 07 BlackICE's National Focus, docked by the engine in its node under the laws.
	var bice = get_node_or_null('BiceFocus')
	if bice != null:
		var fr := _focus_rect()
		bice.position = fr.position
		bice.size = fr.size
	# 08 BlackICE's Minister Buildings, docked by the engine in its node between the cabinet and occupation.
	var blds = get_node_or_null('BiceBuildings')
	if blds != null:
		var br := _bld_rect()
		blds.position = br.position
		blds.size = br.size
	# 02 The laws.
	var laws := _laws_rect()
	var ll = el.get('laws_listbox')
	if ll != null:
		_put(ll, laws.position + Vector2(12.0, 48.0))
		ll.Resize(Vector2(laws.size.x - 24.0 - 10.0, laws.size.y - 60.0))
	# 03 The cabinet: one column of cards, the game's two lists one under the other on a canvas the wheel scrolls.
	var cab := _cab_rect()
	if cab_view != null:
		cab_view.position = cab.position + Vector2(12.0, 48.0)
		cab_view.size = Vector2(cab.size.x - 24.0 - 12.0, cab.size.y - 58.0)
		var y := 0.0
		for n in ['minister_list1', 'minister_list2']:
			var l = el.get(n)
			if l == null:
				continue
			var h: float = l.Count * CARD_H
			var host: Control = l.get_parent()
			host.position = Vector2(0.0, y) - l.position
			l.Resize(Vector2(cab_view.size.x, max(h, 1.0)))
			y += h
		cab_total = y
	# 04 The parties: the game's pie over the ring, for its tooltips; the table under it.
	var rr := _ring_rect()
	_put(el.get('political_popularity_chart'), rr.position, rr.size)
	var parties := _parties_rect()
	var pl = el.get('political_legend')
	if pl != null:
		_put(pl, Vector2(parties.position.x + 12.0, rr.end.y + 46.0))
		pl.Resize(Vector2(parties.size.x - 24.0, parties.end.y - 12.0 - (rr.end.y + 46.0)))
	# 05 Strategic warfare: its own window, laid out by its scene.
	var sw := _sw_rect()
	_put(el.get('strat_warfare'), sw.position + Vector2(12.0, 46.0))
	# 06 Occupation: the occupied countries, Liberate and Create puppet along its foot.
	var occ := _occ_rect()
	var kw := 176.0
	_put(el.get('create_puppet'), Vector2(occ.end.x - 12.0 - kw, occ.position.y + 6.0), Vector2(kw, 28))
	_put(el.get('liberate_country'), Vector2(occ.end.x - 22.0 - 2.0 * kw, occ.position.y + 6.0), Vector2(kw, 28))
	var pol = el.get('policies_listbox')
	if pol != null:
		_put(pol, occ.position + Vector2(12.0, 46.0))
		pol.Resize(Vector2(occ.size.x - 24.0 - 10.0, occ.size.y - 56.0))

func _lay_minister():
	var w := _list_width()
	_fit_in(el.get('photo'), Rect2(14, 10, 64, 84))
	_put(el.get('replace_minister'), Vector2.ZERO, Vector2(w, CARD_H - 8.0))

func _lay_mrow():
	var w := _list_width()
	_fit_in(el.get('photo'), Rect2(16, 12, 64, 86))
	_put(el.get('replace_minister'), Vector2.ZERO, Vector2(w, 106))

func _lay_policy():
	var w := _list_width()
	_put(el.get('country_icon'), Vector2(10, 9), Vector2(48, 32))
	var kw: float = min(300.0, w * 0.5)
	_put(el.get('select_button'), Vector2(w - 8.0 - kw, 13.0), Vector2(kw, 26))

func _lay_lrow():
	var w := _list_width()
	_put(el.get('select_button'), Vector2(w - 14.0 - 128.0, 14.0), Vector2(128, 34))

func _lay_crow():
	var w := _list_width()
	for n in ['vassal_selection_button', 'selection_button']:
		_put(el.get(n), Vector2(0, 0), Vector2(w, 70))

func _sw_w() -> float:
	return float(Engine.get_meta('bi_pol_sw_w', 380.0))

func _lay_sw():
	var w := _sw_w()
	var tw: float = (w - 16.0) / 3.0
	var i := 0
	for n in ['convoys_icon', 'allies_icon', 'bombs_icon']:
		_fit_in(el.get(n), Rect2(i * (tw + 8.0) + 10.0, 14.0, 40, 40))
		i += 1

# A choice: the veil over the page, the card in its middle, rising into place as it comes.
func _card_rect() -> Rect2:
	var pr: Rect2 = Engine.get_meta('bi_pol_page', Rect2(0, 0, 1500, 980))
	var o: Vector2 = get_global_transform().affine_inverse() * pr.position
	var h: float = pr.size.y - 150.0
	return Rect2(o.x + (pr.size.x - CARD_W) / 2.0, o.y + 80.0 + (1.0 - appear) * 36.0, CARD_W, h)

func _lay_choice():
	var pr: Rect2 = Engine.get_meta('bi_pol_page', Rect2(0, 0, 1500, 980))
	var o: Vector2 = get_global_transform().affine_inverse() * pr.position
	if veil != null:
		veil.position = o
		veil.size = pr.size
	var c: Array = CHOICE.get(KIND, ['', '', '', '', ''])
	var card := _card_rect()
	var top := 112.0 if String(c[3]) != '' else 92.0
	var list = el.get(String(c[1]))
	if list != null:
		_put(list, card.position + Vector2(26.0, top))
		list.Resize(Vector2(card.size.x - 52.0 - 10.0, card.size.y - top - 76.0))
	_put(el.get(String(c[2])), Vector2(card.get_center().x - 90.0, card.end.y - 54.0), Vector2(180, 36))

# A press on the veil, away from the card: as Cancel.
func _veil_input(event):
	if not (event is InputEventMouseButton) or event.button_index != MOUSE_BUTTON_LEFT or event.pressed:
		return
	if _card_rect().has_point(_mouse()):
		return
	var c: Array = CHOICE.get(KIND, ['', '', '', '', ''])
	var b = el.get(String(c[2]))
	if b == null:
		return
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	b.Click(press)
	press.pressed = false
	b.Click(press)

# ---------------------------------------------------------------------------------------------------------------------
# The parties: each line says its name and colour, finds its share of the pie and its organisation by its colour, and
# says where it draws the organisation bar, for the game's bar (and its tooltip) to be laid there.

func _colour() -> Color:
	return _st('legend_color').get('colour', Color.WHITE)

func _party_figures() -> String:
	var key := _colour().to_html(false)
	var pct := -1.0
	for s in Engine.get_meta('bi_pol_slices', []):
		var col: Color = s[1]
		if col.to_html(false) == key:
			pct = float(s[0])
	var org: float = -1.0
	var orgs: Dictionary = Engine.get_meta('bi_pol_org', {})
	if orgs.has(key):
		org = float(orgs[key])
	return '%s|%s|%s' % [pct, org, Engine.get_meta('bi_pol_hover', '') == key]

func _row_over() -> bool:
	return Rect2(Vector2.ZERO, Vector2(_list_width(), PARTY_H)).has_point(_mouse())

func _publish_party():
	var key := _colour().to_html(false)
	var names: Dictionary = Engine.get_meta('bi_pol_names', {})
	if names.get(key, '') != _txt('title'):
		names[key] = _txt('title')
		Engine.set_meta('bi_pol_names', names)
	var rects: Dictionary = Engine.get_meta('bi_pol_orgrect', {})
	var w := _list_width()
	var bar := Rect2(get_global_transform() * Vector2(w * 0.7, 6.0), Vector2(w * 0.3 - 4.0, PARTY_H - 10.0))
	if rects.get(key, Rect2()) != bar:
		rects[key] = bar
		Engine.set_meta('bi_pol_orgrect', rects)
	var over := _row_over()
	var was: String = Engine.get_meta('bi_pol_row_hover', '')
	if over and was != key:
		Engine.set_meta('bi_pol_row_hover', key)
	elif not over and was == key:
		Engine.set_meta('bi_pol_row_hover', '')

# The organisation chart's window: its bars' figures said by colour, each bar laid where its party's line draws it.
func _follow_rows():
	var orgs := {}
	var rects: Dictionary = Engine.get_meta('bi_pol_orgrect', {})
	var inv := get_global_transform().affine_inverse()
	for n in bars:
		var s := _st(n)
		var key: String = Color(s.get('colour', Color.WHITE)).to_html(false)
		orgs[key] = s.get('value', 0.0)
		var host: Control = bars[n].get_parent()
		if rects.has(key):
			var r: Rect2 = rects[key]
			host.visible = true
			_put(bars[n], inv * r.position, r.size)
		else:
			host.visible = false
	var was: Dictionary = Engine.get_meta('bi_pol_org', {})
	if was != orgs:
		Engine.set_meta('bi_pol_org', orgs)

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page': _draw_page()
		'minister': _draw_minister()
		'mrow': _draw_mrow()
		'law': _draw_law()
		'policy': _draw_policy()
		'party': _draw_party()
		'lrow', 'prow': _draw_lrow()
		'crow': _draw_crow()
		'sw': _draw_sw()
	if _is_choice():
		_draw_choice()

# Text in runs of the colours its escapes ask for, from its left.
func _rich(font: Font, raw: String, at: Vector2, px: int, base: Color, spacing := 0.0) -> float:
	var x := at.x
	var col := base
	var parts := raw.split(char(167))
	for i in range(parts.size()):
		var part: String = parts[i]
		if i > 0:
			var code := part.substr(0, 1)
			part = part.substr(1)
			if code == 'R':
				col = BAD
			elif code == 'G':
				col = GOOD
			elif code == 'Y' or code == 'O':
				col = MID
			else:
				col = base
		if part == '':
			continue
		_text(font, part, Vector2(x, at.y), px, col, spacing)
		x += _width(font, part, px, spacing)
	return x

# Lines of a text with escapes, each cut to its room, in one or two columns from a point; how many were drawn.
func _effect_lines(raw: String, at: Vector2, room: Vector2, px: int, step: float, cols: int) -> int:
	var lines := []
	for line in raw.split(char(10)):
		if _plain(line) != '':
			lines.append(line)
	var per: int = max(1, int(room.y / step))
	var cw: float = room.x / cols - (12.0 if cols > 1 else 0.0)
	var drawn := 0
	for i in range(lines.size()):
		var col: int = i / per
		if col >= cols:
			break
		var y: float = at.y + (i % per) * step
		var line: String = lines[i]
		if _width(text_font, _plain(line), px, 0.0) > cw:
			line = _clip(text_font, _plain(line), cw, px)
		_rich(text_font, line, Vector2(at.x + col * (cw + 12.0), y), px, REST)
		drawn += 1
	return drawn

func _stepper(left: String, right: String, word: String, label: String):
	var lr := _r(left)
	var rr := _r(right)
	if lr.size.x <= 0.0 or rr.size.x <= 0.0:
		return
	var slot := Rect2(lr.position.x - 4.0, lr.position.y - 3.0, rr.end.x - lr.position.x + 8.0, 30.0)
	if label != '':
		_text(mono, label, Vector2(slot.position.x - 12.0, slot.position.y + 20.0), 10, DIM, 2.5, 2)
	_recess(slot)
	_chevron(lr.get_center(), -1.0, REST.lerp(LIT, light.get(left, 0.0)))
	_chevron(rr.get_center(), 1.0, REST.lerp(LIT, light.get(right, 0.0)))
	var auto: String = word.to_upper()
	var apx := _fit(mono, auto, slot.size.x - 64.0, 14, 9, 1.5)
	_text(mono, auto, Vector2(slot.get_center().x, slot.position.y + 20.0), apx, WHITE, 1.5, 1)

func _draw_page():
	# The header.
	var title: String = _txt('headline_politics').to_upper()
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
	_stepper('mode_arrow_left', 'mode_arrow_right', _txt('automation_setting'), words['OPENHOI_DIP_AUTOMATION'])
	_draw_government()
	var laws := _laws_rect()
	_section(laws, '02', words['OPENHOI_POL_LAWS'], '', sweep)
	_rail('laws_listbox')
	var cab := _cab_rect()
	_section(cab, '03', words['OPENHOI_POL_CABINET'], '', sweep)
	_cab_rail()
	_draw_parties()
	_section(_sw_rect(), '05', words['OPENHOI_POL_WARFARE'], '', sweep)
	var occ := _occ_rect()
	_section(occ, '06', words['OPENHOI_POL_OCCUPATION'], '', sweep)
	_rail('policies_listbox')
	if not _occupied_seen():
		var none: String = words['OPENHOI_POL_NONE_OCCUPIED']
		_text(text_font, none, Vector2(occ.get_center().x, occ.position.y + 82.0), 15, DIM, 0.0, 1)
	_key_for('liberate_country')
	_key_for('create_puppet')

func _draw_government():
	var gov := _gov_rect()
	_section(gov, '01', words['OPENHOI_POL_GOVERNMENT'], '', sweep)
	var x := gov.position.x + 16.0
	var room: float = gov.size.x - 32.0 - (70.0 if _st('faction_symbol_icon').get('shown', false) else 0.0)
	var kind: String = _txt('government_type')
	_text(text_font, kind, Vector2(x, gov.position.y + 72.0), _fit(text_font, kind, room, 26, 16), WHITE)
	var desc: String = _txt('government_desc')
	var y := gov.position.y + 96.0
	for line in _wrap(text_font, desc, room, 15).slice(0, 2):
		_text(text_font, line, Vector2(x, y), 15, REST)
		y += 19.0
	# The ruling party, in its colour.
	var col: Color = _st('ruling_ideology_icon').get('colour', REST)
	var ry := gov.position.y + 142.0
	_recess(Rect2(x - 4.0, ry, gov.size.x - 24.0, 32.0), 5.0, 0.7)
	draw_rect(Rect2(x, ry + 6.0, 4.0, 20.0), col)
	var lab: String = words['OPENHOI_POL_RULING'].to_upper()
	_text(mono, lab, Vector2(x + 14.0, ry + 20.0), 9, DIM, 2.0)
	var party: String = _txt('ruling_ideology')
	var px0: float = x + 24.0 + _width(mono, lab, 9, 2.0)
	_text(text_font, _clip(text_font, party, gov.end.x - 20.0 - px0, 16), Vector2(px0, ry + 22.0), 16, col.lerp(WHITE, 0.45))
	# Mobilise, demobilise or rise: whichever the game shows.
	for n in ['mobilize', 'demobilize', 'revolt']:
		var s := _st(n)
		if s.get('shown', false):
			var r := _r(n)
			var t: float = light.get(n, 0.0)
			var off: bool = s.get('disabled', false)
			_key(r, _plain(s.get('text', '')).to_upper(), t, off, s.get('held', false), n != 'demobilize' and not off, 14)

func _draw_parties():
	var p := _parties_rect()
	_section(p, '04', words['OPENHOI_POL_PARTIES'], '', sweep)
	var rr := _ring_rect()
	var c := rr.get_center()
	var outer := RING / 2.0
	var inner := outer * 0.6
	var sl: Array = _st('political_popularity_chart').get('slices', [])
	draw_circle(c, outer + 4.0, Color(0, 0, 0, 0.45))
	var start := 0.0
	var total := 0.0
	for s in sl:
		total += float(s[0])
	for i in range(sl.size()):
		var pct: float = float(sl[i][0])
		if pct <= 0.0:
			continue
		var col: Color = sl[i][1]
		var a0: float = start / 100.0 * sweep
		var a1: float = (start + pct) / 100.0 * sweep
		start += pct
		var grow := 6.0 if i == hover else 0.0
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
	draw_arc(c, outer + 1.0, 0.0, TAU, 96, Color(1, 1, 1, 0.06), 1.0)
	# The middle: the party under the pointer, else the ruling one - its share.
	var shown := hover
	var ruling: Color = _st('ruling_ideology_icon').get('colour', REST)
	if shown < 0:
		for i in range(sl.size()):
			var col2: Color = sl[i][1]
			if col2.to_html(false) == ruling.to_html(false):
				shown = i
	if shown >= 0 and shown < sl.size():
		var col3: Color = sl[shown][1]
		var fig := '%d%%' % int(sl[shown][0])
		_text(mono, fig, c + Vector2(0, 8.0), 26, col3.lerp(WHITE, 0.35), 0.5, 1)
		var lab: String = (words['OPENHOI_POL_RULING'] if hover < 0 else words['OPENHOI_POL_POPULARITY']).to_upper()
		_text(mono, lab, c + Vector2(0, 26.0), 8, DIM, 1.5, 1)
	# Beside the ring: the party it shows, named, and its standing.
	var nx: float = rr.end.x + 22.0
	var names: Dictionary = Engine.get_meta('bi_pol_names', {})
	if shown >= 0 and shown < sl.size():
		var col4: Color = sl[shown][1]
		var key := col4.to_html(false)
		var name: String = names.get(key, '')
		var room: float = p.end.x - 16.0 - nx
		var ny: float = rr.position.y + 40.0
		draw_rect(Rect2(nx, ny - 18.0, 4.0, 46.0), col4)
		var lines := _wrap(text_font, name, room - 14.0, 18)
		for line in lines.slice(0, 2):
			_text(text_font, line, Vector2(nx + 14.0, ny), 18, WHITE)
			ny += 22.0
		var orgs: Dictionary = Engine.get_meta('bi_pol_org', {})
		var y2: float = rr.position.y + 112.0
		_text(mono, words['OPENHOI_POL_POPULARITY'].to_upper(), Vector2(nx, y2), 9, DIM, 2.0)
		_text(mono, '%d%%' % int(sl[shown][0]), Vector2(p.end.x - 16.0, y2 + 2.0), 15, MID, 0.5, 2)
		if orgs.has(key):
			_text(mono, words['OPENHOI_POL_ORGANISATION'].to_upper(), Vector2(nx, y2 + 26.0), 9, DIM, 2.0)
			_text(mono, '%d%%' % int(round(float(orgs[key]) * 100.0)), Vector2(p.end.x - 16.0, y2 + 28.0), 15, MID, 0.5, 2)
	# The table's heads.
	var hy: float = rr.end.y + 36.0
	var tw: float = p.size.x - 24.0
	var tx: float = p.position.x + 12.0
	_text(mono, words['OPENHOI_POL_PARTY'].to_upper(), Vector2(tx + 12.0, hy), 9, DIM, 2.0)
	_text(mono, words['OPENHOI_POL_POPULARITY'].to_upper(), Vector2(tx + tw * 0.44, hy), 9, DIM, 2.0)
	_text(mono, words['OPENHOI_POL_ORGANISATION'].to_upper(), Vector2(tx + tw * 0.7, hy), 9, DIM, 2.0)
	draw_line(Vector2(tx, hy + 6.0), Vector2(tx + tw, hy + 6.0), Color(1, 1, 1, 0.06), 1.0)

# A party's line: its colour, its name, its share of the people and its organisation as bars.
func _draw_party():
	var w := _list_width()
	var col := _colour()
	var key := col.to_html(false)
	var over: bool = _row_over() or Engine.get_meta('bi_pol_hover', '') == key
	_strip(Rect2(0, 0, w, PARTY_H - 1.0), 0.7 if over else 0.0)
	draw_rect(Rect2(4, 5, 4, PARTY_H - 11.0), col)
	var name: String = _txt('title')
	_text(text_font, _clip(text_font, name, w * 0.42 - 20.0, 15), Vector2(16, 21), 15, WHITE if over else REST)
	var pct := -1.0
	for s in Engine.get_meta('bi_pol_slices', []):
		var c2: Color = s[1]
		if c2.to_html(false) == key:
			pct = float(s[0])
	var pr := Rect2(w * 0.44, 12, w * 0.26 - 40.0, 8)
	draw_rect(pr, Color(0, 0, 0, 0.55))
	if pct > 0.0:
		draw_rect(Rect2(pr.position, Vector2(pr.size.x * pct / 100.0, pr.size.y)), col.darkened(0.05))
	_text(mono, '%d%%' % int(max(pct, 0.0)), Vector2(w * 0.7 - 6.0, 21), 13, REST, 0.0, 2)
	var orgs: Dictionary = Engine.get_meta('bi_pol_org', {})
	var org: float = float(orgs.get(key, 0.0))
	var orr := Rect2(w * 0.7, 12, w * 0.3 - 44.0, 8)
	draw_rect(orr, Color(0, 0, 0, 0.55))
	draw_rect(Rect2(orr.position, Vector2(orr.size.x * org, orr.size.y)), col.lerp(Color(0.6, 0.6, 0.6), 0.35))
	_text(mono, '%d%%' % int(round(org * 100.0)), Vector2(w - 4.0, 21), 13, REST, 0.0, 2)

# A card of the cabinet: the post's portrait, its name, the minister, Replace, his personality and every effect.
func _draw_minister():
	var w := _list_width()
	var h := CARD_H - 8.0
	var card := Rect2(0, 0, w, h)
	var t: float = light.get('replace_minister', 0.0)
	draw_colored_polygon(_cut(Rect2(2, 3, w, h), 10.0), Color(0, 0, 0, 0.4))
	draw_colored_polygon(_cut(card, 10.0), TILE.lerp(Color(0.12, 0.08, 0.075, 0.95), t * 0.6))
	draw_rect(Rect2(0, 0, w, 1), Color(1, 1, 1, 0.07))
	var vacant: bool = not _st('legend_color').get('shown', false)
	var col: Color = OFF if vacant else _colour()
	draw_rect(Rect2(0, 0, 4, h), col)
	for j in range(6):
		draw_rect(Rect2(4.0 + j * 6.0, 0, 6, h), Color(col, 0.035 * (1.0 - j / 6.0)))
	# The portrait in a sunk frame.
	draw_rect(Rect2(12, 8, 68, 88), Color(0, 0, 0, 0.75))
	draw_rect(Rect2(12, 8, 68, 88), Color(1, 1, 1, 0.1), false, 1.0)
	var post: String = _txt('title').to_upper()
	var proom: float = max(330.0, w * 0.48) - 94.0 - 14.0
	var ppx := _fit(mono, post, proom, 12, 8, 1.0)
	while post.length() > 4 and _width(mono, post, ppx, 1.0) > proom:
		post = post.substr(0, post.length() - 2) + '.'
	_text(mono, post, Vector2(94, 28), ppx, LIT, 1.0)
	var split: float = max(330.0, w * 0.48)
	var name: String = _txt('name')
	_text(text_font, _clip(text_font, name, split - 94.0 - 12.0, 23), Vector2(94, 56), 23, OFF if vacant else WHITE)
	var pers: String = _txt('personality')
	for line in _wrap(text_font, pers, split - 94.0 - 14.0, 17).slice(0, 2):
		_text(text_font, line, Vector2(94, 84), 17, MID)
		break
	var rs := _st('replace_minister')
	if rs.get('shown', false):
		_key(Rect2(12, 100, 68, 22), _plain(rs.get('text', '')).to_upper(), t, rs.get('disabled', false), rs.get('held', false), false, 10)
	# Every effect, at the right of a hairline.
	var raw: String = _st('ability').get('text', '')
	draw_line(Vector2(split, 14), Vector2(split, h - 14.0), Color(1, 1, 1, 0.06), 1.0)
	_text(mono, words['OPENHOI_POL_EFFECTS'].to_upper(), Vector2(split + 14.0, 26), 10, DIM, 2.0)
	_effect_lines(raw, Vector2(split + 14.0, 50), Vector2(w - split - 26.0, h - 40.0), 15, 18.0, 1)

# A minister to choose: as the card, wider, with Select.
func _draw_mrow():
	var w := _list_width()
	var h := 112.0
	var t: float = light.get('replace_minister', 0.0)
	_strip(Rect2(0, 0, w, h), t * 0.7)
	draw_colored_polygon(_cut(Rect2(0, 0, w, h - 6.0), 8.0), Color(0.06, 0.062, 0.07, 0.9))
	var shown: bool = _st('legend_color').get('shown', false)
	var col: Color = _colour() if shown else OFF
	draw_rect(Rect2(0, 0, 4, h - 6.0), col)
	draw_rect(Rect2(14, 10, 68, 90), Color(0, 0, 0, 0.75))
	draw_rect(Rect2(14, 10, 68, 90), Color(1, 1, 1, 0.1), false, 1.0)
	var room: float = w - 96.0 - 150.0
	_text(text_font, _clip(text_font, _txt('name'), room, 22), Vector2(96, 34), 22, WHITE)
	_text(text_font, _clip(text_font, _txt('personality'), room, 16), Vector2(96, 57), 16, MID)
	_effect_lines(_st('ability').get('text', ''), Vector2(96, 80), Vector2(w - 96.0 - 16.0, 34.0), 14, 16.0, 2)
	var s := _st('replace_minister')
	_key(Rect2(w - 14.0 - 120.0, 14.0, 120, 32), _plain(s.get('text', '')).to_upper(), t, s.get('disabled', false), s.get('held', false), true, 12)

# A law group: its name above its law in force, the whole line a key to change it.
func _draw_law():
	var w := _list_width()
	var t: float = light.get('select_button', 0.0)
	var r := Rect2(0, 0, w, 52)
	draw_colored_polygon(_cut(r, 7.0), TILE.lerp(Color(0.14, 0.085, 0.078, 0.96), t))
	draw_rect(Rect2(0, 0, w, 1), Color(1, 1, 1, 0.05 + 0.05 * t))
	draw_rect(Rect2(0, 8, 2, 36), Color(LIT, 0.25 + 0.75 * t))
	var cat: String = _txt('category').to_upper()
	_text(mono, _clip(mono, cat, w - 60.0, 10), Vector2(14, 20), 10, DIM.lerp(REST, t), 1.5)
	var law: String = _txt('which')
	_text(text_font, _clip(text_font, law, w - 56.0, 17), Vector2(14, 42), 17, WHITE.lerp(Color(1, 0.92, 0.88), t))
	_chevron(Vector2(w - 22.0, 26.0), 1.0, REST.lerp(LIT, t), 2.0)

# An occupied country: its flag, its name, its policy as a key to change it.
func _draw_policy():
	var w := _list_width()
	var t: float = light.get('select_button', 0.0)
	_strip(Rect2(0, 0, w, 52), t * 0.6)
	var flag = _st('country_icon').get('flag')
	if flag != null:
		draw_rect(Rect2(9, 8, 50, 34), Color(0, 0, 0, 0.7))
		draw_texture_rect(flag, Rect2(10, 9, 48, 32), false)
	_text(text_font, _clip(text_font, _txt('country'), w - 90.0 - min(300.0, w * 0.5), 17), Vector2(70, 31), 17, WHITE)
	var kr := _r('select_button')
	if kr.size.x > 0.0:
		_recess(kr, 5.0, 0.8)
		draw_rect(Rect2(kr.position.x, kr.end.y - 1.0, kr.size.x, 1.0), Color(LIT, 0.2 + 0.7 * t))
		_text(mono, _clip(mono, _txt('which').to_upper(), kr.size.x - 34.0, 11), Vector2(kr.position.x + 10.0, kr.position.y + 17.0), 11, REST.lerp(WHITE, t), 1.0)
		_chevron(Vector2(kr.end.x - 12.0, kr.get_center().y), 1.0, REST.lerp(LIT, t), 2.0)

# A law or policy to choose: its name, every effect, Enact (or Apply); the one in force marked.
func _draw_lrow():
	var w := _list_width()
	var h := 184.0
	var t: float = light.get('select_button', 0.0)
	var current: bool = _st('current_indicator').get('shown', false)
	draw_colored_polygon(_cut(Rect2(0, 0, w, h - 8.0), 8.0), Color(0.06, 0.062, 0.07, 0.9).lerp(Color(0.13, 0.08, 0.072, 0.95), t * 0.7))
	draw_rect(Rect2(0, 0, 4, h - 8.0), LIT if current else Color(1, 1, 1, 0.08))
	var name: String = _txt('name')
	var off: bool = _st('select_button').get('disabled', false)
	_text(text_font, _clip(text_font, name, w - 18.0 - 160.0, 20), Vector2(18, 36), 20, WHITE if not off or current else REST)
	if current:
		var tag: String = words['OPENHOI_POL_IN_FORCE'].to_upper()
		var tr := Rect2(18, 46, _width(mono, tag, 9, 2.0) + 16.0, 18)
		draw_rect(tr, Color(LIT, 0.85))
		_text(mono, tag, Vector2(tr.position.x + 8.0, tr.position.y + 13.0), 9, WHITE, 2.0)
	_text(mono, words['OPENHOI_POL_EFFECTS'].to_upper(), Vector2(18, 82), 9, DIM, 2.0)
	draw_line(Vector2(18, 88), Vector2(w - 18.0, 88), Color(1, 1, 1, 0.05), 1.0)
	_effect_lines(_st('effect').get('text', ''), Vector2(18, 106), Vector2(w - 36.0, h - 112.0), 14, 17.0, 2)
	var word: String = words['OPENHOI_POL_ENACT' if KIND == 'lrow' else 'OPENHOI_POL_APPLY'].to_upper()
	var s := _st('select_button')
	if current:
		word = words['OPENHOI_POL_IN_FORCE'].to_upper()
	_key(_r('select_button'), word, t, off, s.get('held', false), not off, 13)

func _flag_country() -> String:
	for n in ['vassal_selection_button', 'selection_button']:
		var s := _st(n)
		if s.get('found', false):
			return String(s.get('country', ''))
	return ''

# A country to make a puppet of, or to liberate: its flag, name and provinces, the whole line a key.
func _draw_crow():
	var w := _list_width()
	var b := 'vassal_selection_button' if _st('vassal_selection_button').get('found', false) else 'selection_button'
	var t: float = light.get(b, 0.0)
	draw_colored_polygon(_cut(Rect2(0, 0, w, 64), 7.0), Color(0.06, 0.062, 0.07, 0.9).lerp(Color(0.14, 0.085, 0.078, 0.96), t))
	draw_rect(Rect2(0, 6, 2, 52), Color(LIT, 0.25 + 0.75 * t))
	var flag = _st(b).get('flag')
	draw_rect(Rect2(13, 9, 70, 46), Color(0, 0, 0, 0.75))
	if flag != null:
		draw_texture_rect(flag, Rect2(14, 10, 68, 44), false)
	_text(text_font, _clip(text_font, _txt('name'), w - 96.0 - 60.0, 19), Vector2(98, 30), 19, WHITE.lerp(Color(1, 0.92, 0.88), t))
	var prov: String = _txt('provinces')
	if prov != '':
		_text(text_font, _clip(text_font, prov, w - 96.0 - 60.0, 14), Vector2(98, 50), 14, REST)
	_chevron(Vector2(w - 24.0, 32.0), 1.0, REST.lerp(LIT, t), 2.0)

# Strategic warfare: three tiles, each the game's sign, its figure in its colour, its name.
func _draw_sw():
	var w := _sw_w()
	var tw: float = (w - 16.0) / 3.0
	var keys := ['OPENHOI_POL_CONVOYS', 'OPENHOI_POL_ALLIES', 'OPENHOI_POL_BOMBING']
	var vals := ['convoys_val', 'allies_val', 'bombs_val']
	for i in range(3):
		var r := Rect2(i * (tw + 8.0), 0, tw, 84)
		_tile(r)
		var raw: String = _st(vals[i]).get('text', '')
		var fig: String = _plain(raw)
		_text(mono, fig, Vector2(r.end.x - 10.0, r.position.y + 42.0), _fit(mono, fig, tw - 66.0, 22, 12, 0.5), _tone(raw, WHITE), 0.5, 2)
		var word: String = words[keys[i]].to_upper()
		_text(mono, word, Vector2(r.position.x + 10.0, r.end.y - 12.0), _fit(mono, word, tw - 20.0, 10, 7, 2.0), DIM, 2.0)

# A choice: the dimmed page, the card over it - the kind of choice small and red, its title in stencil, the list.
func _draw_choice():
	var c: Array = CHOICE.get(KIND, ['', '', '', '', ''])
	var card := _card_rect()
	if veil != null:
		veil.color = Color(0.008, 0.008, 0.012, 0.66)
	draw_colored_polygon(_cut(Rect2(card.position + Vector2(8, 10), card.size), 18.0), Color(0, 0, 0, 0.5))
	draw_colored_polygon(_cut(card, 18.0), Color(0.052, 0.053, 0.06, 0.985))
	draw_rect(Rect2(card.position, Vector2(card.size.x, 3.0)), RED)
	draw_rect(Rect2(card.position + Vector2(0, 3), Vector2(card.size.x, 1.0)), Color(1, 1, 1, 0.08))
	var x := card.position.x + 26.0
	var kicker: String = words.get(String(c[4]), '').to_upper()
	_text(mono, kicker, Vector2(x, card.position.y + 32.0), 11, LIT, 3.0)
	var title: String = _txt(String(c[0])).to_upper()
	_text(stencil, title, Vector2(x, card.position.y + 70.0), _fit(stencil, title, card.size.x - 52.0, 34, 18, 1.5), WHITE, 1.5)
	var y := card.position.y + 78.0
	if String(c[3]) != '':
		var desc: String = _txt(String(c[3]))
		_text(text_font, _clip(text_font, desc, card.size.x - 52.0, 15), Vector2(x, y + 20.0), 15, REST)
		y += 26.0
	draw_line(Vector2(x, y + 6.0), Vector2(card.end.x - 26.0, y + 6.0), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(x, y + 6.0), Vector2(x + 56.0, y + 6.0), RED, 1.0)
	_rail(String(c[1]))
	draw_line(Vector2(x, card.end.y - 66.0), Vector2(card.end.x - 26.0, card.end.y - 66.0), Color(1, 1, 1, 0.05), 1.0)
	_key_for(String(c[2]), '', false, 13)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name, parent='.'):
    return node(name, parent=parent, meta={'openhoi_element': '"bare"'})


def gd_shown(name, extra=None, parent='.'):
    meta = {'openhoi_element': 'true'}
    meta.update(extra or {})
    return node(name, parent=parent, meta=meta)


def gd_list(name):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"glide"'})


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


def cab_view():
    out = '\n'.join(['[node name="CabView" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'clip_contents = true']) + '\n\n'
    out += '\n'.join(['[node name="CabCanvas" type="Control" parent="CabView"]', 'layout_mode = 0',
                       'mouse_filter = 2']) + '\n\n'
    for n in ['minister_list1', 'minister_list2']:
        out += node(n, parent='CabView/CabCanvas', meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"'})
    return out


def veil():
    return '\n'.join(['[node name="Veil" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(0, 0, 0, 0.66)']) + '\n\n'


ROW_SIZES = {'minister': 'Vector2(600, 136)', 'law': 'Vector2(360, 56)', 'policy': 'Vector2(380, 56)',
             'party': 'Vector2(390, 32)', 'mrow': 'Vector2(610, 116)', 'lrow': 'Vector2(610, 188)',
             'prow': 'Vector2(610, 188)', 'crow': 'Vector2(610, 70)'}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_pol"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_pol")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


CHOICES = [
    ('minister_select_win', 'pol_choose_minister.tscn', 'cmin', 'The choice of a minister for a post'),
    ('law_selection_window', 'pol_choose_law.tscn', 'claw', 'The choice of a law'),
    ('policy_selection_window', 'pol_choose_policy.tscn', 'cpol', 'The choice of an occupation policy'),
    ('puppet_select', 'pol_choose_puppet.tscn', 'cpup', 'The choice of a country to make a puppet of'),
    ('liberate_select', 'pol_choose_liberate.tscn', 'clib', 'The choice of a country to liberate'),
]

SCENES = [
    # window, file, kind, what
    ('country_politics', 'pol_page.tscn', 'page', 'The politics screen, a page hung from the screens\' tabs'),
    ('minister_entry', 'pol_minister.tscn', 'minister', 'A card of the cabinet'),
    ('current_law_entry', 'pol_law.tscn', 'law', 'A law group and its law in force'),
    ('current_policy_entry', 'pol_policy.tscn', 'policy', 'An occupied country and its policy'),
    ('political_legend_item', 'pol_party.tscn', 'party', 'A party\'s line of the parties\' table'),
    ('org_chart', 'pol_org.tscn', 'org', 'The parties\' organisation bars, laid on the parties\' lines'),
    ('strat_warfare', 'pol_sw.tscn', 'sw', 'Strategic warfare\'s three figures'),
    ('minister_select_entry', 'pol_mrow.tscn', 'mrow', 'A minister to choose'),
    ('possible_law_entry', 'pol_lrow.tscn', 'lrow', 'A law to choose'),
    ('possible_policy_entry', 'pol_prow.tscn', 'prow', 'An occupation policy to choose'),
    ('puppet_entry', 'pol_crow.tscn', 'crow', 'A country to make a puppet of'),
    ('liberate_entry', 'pol_crow2.tscn', 'crow', 'A country to liberate'),
] + CHOICES

ORG_BARS = ['national_socialist_org', 'fascistic_org', 'paternal_autocrat_org', 'social_conservative_org',
            'market_liberal_org', 'social_democrat_org', 'social_liberal_org', 'left_wing_radical_org', 'leninist_org',
            'stalinist_org']


def bodies():
    page = plate('Page')
    for n in ['headline_politics', 'automation_setting', 'mode_arrow_left', 'mode_arrow_right', 'close_button',
              'government_type', 'government_desc', 'ruling_ideology', 'ruling_ideology_icon', 'mobilize',
              'demobilize', 'revolt', 'political_popularity_chart', 'liberate_country', 'create_puppet']:
        page += gd_bare(n)
    page += gd_shown('faction_symbol_icon')
    for n in ['laws_listbox', 'political_legend', 'policies_listbox']:
        page += gd_list(n)
    page += cab_view()
    page += gd_shown('org_chart') + gd_shown('strat_warfare')
    page += '[node name="BiceFocus" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    page += '[node name="BiceBuildings" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    # The choices last: drawn over everything of the page.
    for w, _, _, _ in CHOICES:
        page += gd_shown(w)
    out = {'page': page}
    out['minister'] = ''.join(gd_bare(n) for n in ['legend_color', 'title', 'name', 'personality', 'ability',
                                                     'replace_minister']) + gd_shown('photo')
    out['mrow'] = ''.join(gd_bare(n) for n in ['legend_color', 'name', 'personality', 'ability',
                                                 'replace_minister']) + gd_shown('photo')
    out['law'] = ''.join(gd_bare(n) for n in ['category', 'which', 'select_button'])
    out['policy'] = ''.join(gd_bare(n) for n in ['country_icon', 'country', 'select_button', 'which'])
    out['party'] = ''.join(gd_bare(n) for n in ['legend_color', 'title'])
    out['org'] = ''.join(gd_bare(n) for n in ORG_BARS)
    out['sw'] = ''.join(gd_shown(n) for n in ['convoys_icon', 'allies_icon', 'bombs_icon']) + \
        ''.join(gd_bare(n) for n in ['convoys_val', 'allies_val', 'bombs_val'])
    out['lrow'] = ''.join(gd_bare(n) for n in ['current_indicator', 'possible_indicator', 'name', 'effect',
                                                 'select_button'])
    out['prow'] = out['lrow']
    out['crow_puppet'] = ''.join(gd_bare(n) for n in ['vassal_selection_button', 'name', 'provinces'])
    out['crow_liberate'] = ''.join(gd_bare(n) for n in ['selection_button', 'name'])
    choice = {'cmin': ['minister_position', 'minister_list_select_new', 'cancel'],
              'claw': ['category', 'law_list', 'cancel'], 'cpol': ['category', 'policy_list', 'cancel'],
              'cpup': ['label_puppet', 'select_list', 'back_button', 'description'],
              'clib': ['label_liberate', 'select_list', 'back_button', 'description']}
    for k, names in choice.items():
        body = veil()
        for n in names:
            body += gd_list(n) if n.endswith('list') or n.endswith('_new') else gd_bare(n)
        out[k] = body
    return out


WORDS = [
    ('OPENHOI_POL_GOVERNMENT', 'Government'), ('OPENHOI_POL_LAWS', 'Laws'), ('OPENHOI_POL_CABINET', 'Cabinet'),
    ('OPENHOI_POL_PARTIES', 'Parties'), ('OPENHOI_POL_WARFARE', 'Strategic warfare'),
    ('OPENHOI_POL_OCCUPATION', 'Occupation'), ('OPENHOI_POL_RULING', 'Ruling party'),
    ('OPENHOI_POL_POPULARITY', 'Popularity'), ('OPENHOI_POL_ORGANISATION', 'Organisation'),
    ('OPENHOI_POL_PARTY', 'Party'), ('OPENHOI_POL_CONVOYS', 'Convoys sunk'), ('OPENHOI_POL_ALLIES', 'Allied losses'),
    ('OPENHOI_POL_BOMBING', 'Bombing'), ('OPENHOI_POL_ENACT', 'Enact'), ('OPENHOI_POL_APPLY', 'Apply'),
    ('OPENHOI_POL_IN_FORCE', 'In force'), ('OPENHOI_POL_NONE_OCCUPIED', 'No occupied countries'),
    ('OPENHOI_POL_K_MINISTER', 'Appoint a minister'), ('OPENHOI_POL_K_LAW', 'Change the law'),
    ('OPENHOI_POL_K_POLICY', 'Occupation policy'), ('OPENHOI_POL_K_PUPPET', 'Create a puppet'),
    ('OPENHOI_POL_K_LIBERATE', 'Liberate a country'), ('OPENHOI_POL_CHOOSE', 'Choose one'),
    ('OPENHOI_POL_VACANT', 'Vacant'), ('OPENHOI_POL_SELECT', 'Select'), ('OPENHOI_POL_NOT_ALLOWED', 'Not allowed'),
    ('OPENHOI_POL_EFFECTS', 'Effects'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/politics.csv')
    lines = ["#The politics screen's own words for OpenHOI3 (interface/openhoi/scenes/pol_*.tscn, "
             "make_pol_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


# The engine's motions of the DDS page and its choices, which the scenes now do themselves (no more tricks).
OLD_WINDOWS = ['country_politics', 'minister_select_win', 'law_selection_window', 'policy_selection_window',
               'puppet_select', 'liberate_select']


def strip_windows(root):
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    out = []
    i = 0
    removed = 0
    while i < len(lines):
        line = lines[i]
        if re.match(r'^(window_motion|window_view) = \{', line):
            j = i
            depth = 0
            block = []
            while True:
                block.append(lines[j])
                depth += lines[j].count('{') - lines[j].count('}')
                j += 1
                if depth == 0:
                    break
            name = re.search(r'window = "(\w+)"', nl.join(block))
            if name and name.group(1) in OLD_WINDOWS:
                # Its comment lines above go with it.
                while out and out[-1].startswith('#') and not out[-1].startswith('# BlackICE\'s own'):
                    out.pop()
                removed += 1
                i = j
                continue
            out += block
            i = j
            continue
        out.append(line)
        i += 1
    open(path, 'wb').write(nl.join(out).encode('cp1252'))
    return removed


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        body = b[kind] if kind != 'crow' else b['crow_puppet' if window == 'puppet_entry' else 'crow_liberate']
        write(out, fname, kind, what, body)
    write_words(root)
    print('window blocks taken out of windows.txt:', strip_windows(root))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN politics (make_pol_scenes.py)'
    end = '# END politics'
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
