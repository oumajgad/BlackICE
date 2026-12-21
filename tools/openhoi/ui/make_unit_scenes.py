"""The unit panel as scenes (2026-12-20): the panel of a selected unit at the screen's left, under the top bar, beside
the order of battle's tab - one plate of iron down which the engine's list lays its entries, each entry a scene:

  the units above   one row each, tinted by their kind, the highest first
  the header        the leader's picture (the key to the leader window), the unit's name (typed into), its kind, its
                    counter, the leader's name, strength and organisation as two long bars
  the status        where it is (the key to go there), attrition, speed, supplies and fuel, width, weight, supplied from,
                    the status signs
  the order         what it is doing, the key that cancels it
  a headquarters'   the AI's objectives, its three stances, power and assets
  the keys          attach / detach, a higher command, the theatre's editing, priority / reinforce / upgrade, loading
                    on ships and aeroplanes, disband, a new unit - each a square key with its sign drawn in code
  the brigades      a row each: counter, name, level and type, width, experience, the upgrade key, men, bars
  the units under   a row each, tinted by their kind: counter, name, order, objective, men, bars; Select all
  what it carries   a fleet's or an air unit's passengers
  its battles       a row each: both flags, the battle, its course

Scenes written (interface/openhoi/scenes/):
  up_panel.tscn single_unitpanel     up_parent.tscn sup_parent_unit_entry   up_header.tscn unitpanel
  up_status.tscn sup_unit_status     up_orders.tscn sup_current_orders      up_objectives.tscn sup_objectives
  up_stance.tscn sup_unit_stance     up_stancerow.tscn sup_stance_change    up_power.tscn sup_power_ratios
  up_desired.tscn sup_desired_assets up_buttons.tscn sup_buttons_window     up_brigades.tscn sup_subunits
  up_brigade.tscn subunit_entry      up_children.tscn sup_children          up_child.tscn childunit_entry
  up_loaded.tscn sup_loaded          up_loadrow.tscn loadedunit_entry       up_combat.tscn combat_entry
  up_upgrade.tscn single_unitpanel/select_upgrade_window                    up_uprow.tscn select_upgrade_entry
  up_stancewin.tscn single_unitpanel/sup_stance_change_window

The panel comes in from the left and goes back to it (openhoi_going; the engine holds it up while it goes), slides
beside the order of battle when that opens, and each entry fades up as it is made.

Usage: python make_unit_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

TAB = 34      # the order of battle's tab, down the screen's left edge
W = 460       # an entry's width

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/single_unitpanel.gui or unitpanel.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_unit_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const TAB := @TAB@.0      # the order of battle's tab, down the screen's left edge; the entries stand right of it
const TAB_PAST := 120.0   # how far the tab runs on past the screen's left edge
const W := @W@.0          # an entry's width
# A unit's kind, as its rows' pictures give it by their frame: division, corps, army, army group, theatre, fleet, air.
const KIND_TINT := [Color(0.6, 0.66, 0.36), Color(0.52, 0.62, 0.72), Color(0.88, 0.64, 0.26), Color(0.93, 0.47, 0.2),
	Color(0.66, 0.46, 0.86), Color(0.33, 0.55, 0.9), Color(0.32, 0.78, 0.86)]
const KIND_WORD := ['OPENHOI_UP_KIND_0', 'OPENHOI_UP_KIND_1', 'OPENHOI_UP_KIND_2', 'OPENHOI_UP_KIND_3',
	'OPENHOI_UP_KIND_4', 'OPENHOI_UP_KIND_5', 'OPENHOI_UP_KIND_6']
const WORDS := ['OPENHOI_UP_KIND_0', 'OPENHOI_UP_KIND_1', 'OPENHOI_UP_KIND_2', 'OPENHOI_UP_KIND_3', 'OPENHOI_UP_KIND_4',
	'OPENHOI_UP_KIND_5', 'OPENHOI_UP_KIND_6', 'OPENHOI_UP_ATTRITION', 'OPENHOI_UP_SPEED', 'OPENHOI_UP_SUPPLIES',
	'OPENHOI_UP_FUEL', 'OPENHOI_UP_WIDTH', 'OPENHOI_UP_WEIGHT', 'OPENHOI_UP_ORDER', 'OPENHOI_UP_STRENGTH',
	'OPENHOI_UP_ORG', 'OPENHOI_UP_SELECT', 'OPENHOI_UP_SELECT_ALL', 'OPENHOI_UP_LAND', 'OPENHOI_UP_AIR',
	'OPENHOI_UP_OOB', 'OPENHOI_UP_AI', 'OPENHOI_UP_REORG', 'OPENHOI_UP_AGGRESSION', 'OPENHOI_UP_POWER_OURS',
	'OPENHOI_UP_POWER_THEIRS', 'OPENHOI_UP_LEADER', 'OPENHOI_UP_NO_LEADER', 'OPENHOI_UP_CANCEL', 'OPENHOI_UP_LOCATION']

var lit_names := []
var last_sig := ''
var sig_wait := 0.0       # till the figures are asked again: they change with the game's hours, not every frame
var come := 0.0           # an entry fading up as it is made, a panel coming in: nought at rest, one away
var motion: Tween
var going := false
var slide := 0.0          # the panel's way to its new place beside the order of battle
var last_x := -99999.0
var pending := false      # a window the engine has just placed, to be placed again once it has
var last_right := -1.0    # where the panel's right edge was last said to be
var scroll := 0.0         # the panel's list scrolled up this far, where it is longer than the room under it
var scroll_to := 0.0
var room := 0.0           # the panel's room, from its top to the screen's foot
var content := 0.0        # how long its list is
var scrolls_from := false # the list told where its part that scrolls begins
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, WORDS)

func _ready():
	_collect(self)
	match KIND:
		'panel': lit_names = ['oob_button']
		'parent': lit_names = ['unit']
		'header': lit_names = ['leader_button', 'only_unit_from_selection_button', 'remove_unit_from_selection_button']
		'status': lit_names = ['unit_location_button']
		'orders': lit_names = ['cancel_order_button']
		'objectives': lit_names = ['automate_checkbox', 'reorg_hq_checkbox', 'aggression_checkbox']
		'stance', 'stancerow': lit_names = ['stance']
		'buttons': lit_names = BUTTONS.keys()
		'brigade': lit_names = ['select', 'upgrade_button']
		'children': lit_names = ['select_all_childunits']
		'child', 'loadrow', 'combat': lit_names = ['select']
		'loaded': lit_names = ['select_land', 'select_air']
		'uprow': lit_names = ['target']
		'multi': lit_names = MULTI.keys() + ['close_multiunit']
		'reorg': lit_names = ['closebutton']
		'reorg_l', 'reorg_r': lit_names = ['transferbutton']
	if not KIND in ['panel', 'upgrade', 'mupgrade', 'stancewin', 'multi', 'reorg']:
		# An entry fades up as the panel makes it.
		come = 1.0
		motion = create_tween()
		motion.tween_property(self, 'come', 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: the panel comes in from the left and goes back to it.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	last_sig = ''
	laid = 0
	set_process(is_visible_in_tree())
	if window == null or not is_visible_in_tree() or not window.visible:
		return
	if KIND == 'panel' or KIND == 'multi' or KIND == 'reorg':
		_shown()
	elif KIND == 'upgrade' or KIND == 'mupgrade' or KIND == 'stancewin':
		pending = true
		come = 1.0
		if motion != null:
			motion.kill()
		motion = create_tween()
		motion.tween_property(self, 'come', 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func _shown():
	if motion != null:
		motion.kill()
	if going:
		going = false
	else:
		come = 1.0
	motion = create_tween()
	motion.tween_property(self, 'come', 0.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func openhoi_going() -> float:
	if KIND != 'panel' and KIND != 'multi' and KIND != 'reorg':
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'come', 1.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_callback(func(): going = false)
	return 0.19

func _apply_come(delta: float):
	if KIND == 'panel':
		# Beside the order of battle: the engine moves the window at once; the panel eases after it.
		var x: float = window.global_position.x
		if last_x > -99998.0 and abs(x - last_x) > 0.5:
			slide += last_x - x
		last_x = x
		slide = 0.0 if abs(slide) < 0.4 else slide * (1.0 - min(1.0, delta * 13.0))
		position.x = slide - 60.0 * come
		modulate.a = 1.0 - come
	elif KIND == 'multi':
		position.x = -60.0 * come
		modulate.a = 1.0 - come
	elif KIND == 'reorg':
		# Beside the panel of the units selected, under the top bar.
		var right: float = Engine.get_meta('bi_up_right', window.global_position.x - 10.0)
		var off := Vector2(right + 10.0 - window.global_position.x, 104.0 - window.global_position.y)
		position = off + Vector2(-30.0 * come, 0)
		modulate.a = 1.0 - come
	elif KIND == 'upgrade' or KIND == 'mupgrade' or KIND == 'stancewin':
		position.y = -10.0 * come
		modulate.a = 1.0 - come
	else:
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
	if pending:
		pending = false
		_place_beside()
	if KIND == 'panel':
		_scroll_step(delta)
	_apply_come(delta)
	if KIND == 'panel' or KIND == 'multi':
		# Where the panel's right edge stands, for the cards that come up beside it.
		var right: float = (get_global_transform() * Vector2(TAB + W if KIND == 'panel' else TAB + W, 0)).x
		if abs(right - last_right) > 0.5:
			last_right = right
			Engine.set_meta('bi_up_right', right)
			# And for the windows declared in interface/openhoi/ui/, which stand by it as window:unitpanel.
			window.TellDrawnAt('unitpanel', Rect2(right - W, 0, W, get_viewport_rect().size.y))
	var moved := _lights(delta)
	sig_wait -= delta
	if not moved and sig_wait > 0.0 and last_sig != '':
		return
	sig_wait = 0.15
	var sig := _sig()
	if moved or sig != last_sig:
		last_sig = sig
		if KIND in ['panel', 'brigades', 'children', 'loaded', 'multi', 'objectives']:
			_lay_out()
		queue_redraw()

# Whether the pointer is over this window or near it: away from it, nothing in it is lit, and its keys are not asked.
func _near() -> bool:
	if KIND == 'multi':
		return true        # its close key stands under the rows, past its window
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
		if s.get('checked', false):
			held += 2 << (i * 2)
	return held

func _bars_sig() -> String:
	return '%.3f|%.3f' % [float(_st('str_bar').get('value', 0.0)), float(_st('org_bar').get('value', 0.0))]

func _sig() -> String:
	match KIND:
		'panel':
			return '%d|%d' % [int(_content_bottom()), _held()]
		'parent':
			return '%s|%d|%d' % [_st('unit').get('text', ''), _st('unit').get('frame', 1), _held()]
		'header':
			return '%s|%s|%s|%d|%s|%s|%s|%d' % [_txt('unitleader'), _txt('unitstrength'), _bars_sig(),
				_st('unitpanel_bg').get('frame', 1), _st('leader_button').get('disabled', false),
				_st('only_unit_from_selection_button').get('shown', false),
				_st('remove_unit_from_selection_button').get('shown', false), _held()]
		'status':
			return '%s|%s|%s|%s|%s|%.3f|%.3f|%d' % [_txt('unitlocation'), _txt('unitattrition'), _txt('speed'),
				_txt('unitbase'), _txt('unit_weight'), float(_st('supply_status').get('value', 0.0)),
				float(_st('fuel_status').get('value', 0.0)), _held()]
		'orders':
			return '%s|%s|%d' % [_st('orders').get('text', ''), _st('cancel_order_button').get('disabled', false), _held()]
		'objectives':
			return '%s|%s|%s|%s|%d' % [_txt('objectives'), _st('aggression_slider').get('shown', false),
				_st('objectives').get('shown', false), _st('reorg_hq_checkbox').get('shown', false), _held()]
		'stance', 'stancerow':
			return '%s|%s|%d' % [_txt('stance'), _st('stance').get('disabled', false), _held()]
		'power':
			return '%s|%s|%.3f|%.3f' % [_txt('our_power_text'), _txt('enemy_power_text'),
				float(_st('our_power_value').get('value', 0.0)), float(_st('enemy_power_value').get('value', 0.0))]
		'desired':
			return _st('desired').get('text', '')
		'buttons':
			var s := ''
			for n in BUTTONS:
				var st := _st(n)
				s += '%s%s' % [1 if st.get('shown', false) else 0, 1 if st.get('disabled', false) else 0]
			return '%s|%d' % [s, _held()]
		'brigades':
			return '%s|%s|%.1f' % [_txt('header'), _txt('positioning'), size.y]
		'brigade':
			return '%s|%s|%s|%s|%s|%s|%s|%s|%d' % [_txt('subunit_name'), _txt('subunit_type'), _txt('subunit_level'),
				_st('subunit_amount').get('text', ''), _bars_sig(), _st('upgrade_button').get('shown', false),
				_st('upgrade_button').get('disabled', false), _st('upgrade_button').get('frame', 1), _held()]
		'children':
			return '%s|%s|%s|%d' % [_txt('header'), _txt('str'), size.y, _held()]
		'child', 'loadrow':
			return '%s|%s|%s|%s|%s|%d|%d' % [_st('name').get('text', ''), _st('order').get('text', ''),
				_txt('objective'), _txt('str'), _bars_sig(), _st('select').get('frame', 1), _held()]
		'loaded':
			return '%s|%s|%s|%d' % [_txt('header'), _st('select_land').get('shown', false),
				_st('select_air').get('shown', false), _held()]
		'combat':
			return '%s|%.3f|%d' % [_txt('desc'), float(_st('progress').get('value', 0.0)), _held()]
		'upgrade', 'mupgrade', 'stancewin':
			return '%d' % [_list_count()]
		'reorg':
			return '%s|%s|%s|%s|%s|%s|%.0f|%d' % [_txt('unitname_1'), _txt('unitname_2'), _txt('positioning_left'),
				_txt('positioning_right'), _txt('ships_ratio_left'), _txt('ships_ratio_right'), get_viewport_rect().size.y, _held()]
		'reorg_l', 'reorg_r':
			return '%s|%s|%s|%s|%s|%s|%d' % [_txt('subunit_name'), _txt('subunit_type'), _txt('subunit_level'),
				_txt('subunit_strength'), _bars_sig(), _st('transferbutton').get('disabled', false), _held()]
		'multi':
			var m := ''
			for n in MULTI:
				var st := _st(n)
				m += '%s%s' % [1 if st.get('shown', false) else 0, 1 if st.get('disabled', false) else 0]
			return '%s|%s|%d|%d' % [m, _txt('desc'), int(_rows_bottom()), _held()]
		'uprow':
			return '%s|%d' % [_txt('target'), _held()]
	return ''

# A unit's kind from its picture's frame (the engine picks a frame a kind, from one).
func _kind(n: String) -> int:
	return clamp(int(_st(n).get('frame', 1)) - 1, 0, 6)

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

# A unit's counter: the game's 64-pixel picture holds its sign in a patch 31 wide and 17 high, 17 in and 15 down; the
# picture is scaled so that the sign fills the box.
func _counter(e, box: Rect2):
	if e == null or e.size.x <= 0.0:
		return
	var k: float = min(box.size.x / 31.0, box.size.y / 17.0)
	var drawn: Vector2 = Vector2(64.0, 64.0) * k
	_put(e, box.get_center() - Vector2(32.5, 23.5) / 64.0 * drawn, drawn)

func _counters(box: Rect2):
	_counter(el.get('counter_type'), box)
	_counter(el.get('counter_size'), box.grow_individual(0, -1.5, 0, 1.5))

# The header as a row of several selected units: the one key that selects that unit alone is up only there.
func _row_mode() -> bool:
	return KIND == 'header' and _st('only_unit_from_selection_button').get('shown', false)

const ROW_H := 40.0      # a row of several selected units (the file's unitlist_offset)

func _lay_row():
	for n in ['leader_photo', 'leader_button', 'leader_types', 'exp_force', 'unit_activity']:
		var e = el.get(n)
		if e != null:
			e.get_parent().visible = false
	_counters(Rect2(14, 12, 40, 21))
	_put(el.get('unitname'), Vector2(84, 6), Vector2(196, 28))
	_put(el.get('remove_unit_from_selection_button'), Vector2(W - 12.0 - 30.0, 6), Vector2(30, 28))
	_put(el.get('only_unit_from_selection_button'), Vector2(W - 12.0 - 30.0 - 6.0 - 58.0, 6), Vector2(58, 28))

# Where the rows of several selected units end, in this scene's terms (the engine lays them under the panel's window).
func _rows_bottom() -> float:
	var p = window.get_parent()
	if p == null:
		return 0.0
	var bottom := 0.0
	for c in p.get_children():
		if c != window and c is Control and c.visible and c.has_method('StateOf'):
			var t: Transform2D = get_global_transform().affine_inverse() * c.get_global_transform()
			bottom = max(bottom, t.origin.y + ROW_H)
	return bottom

# The panel's list: the units above, the header, the status, the order and the keys stay; the brigades and all under
# them scroll together in the room left under those, the wheel over them moving them (the engine's ScrollFrom).
func _scroll_step(_delta: float):
	var l = el.get('list')
	if l == null:
		return
	if not scrolls_from:
		scrolls_from = true
		l.ScrollFrom('sup_subunits')
	var top: float = (get_global_transform() * Vector2.ZERO).y
	var r: float = max(get_viewport_rect().size.y - top - 22.0, 240.0)
	if r != room:
		room = r
		l.Resize(Vector2(470, room))
	var shown: float = float(l.ScrolledTop) + min(float(l.ScrolledLength), float(l.ScrolledRoom))
	var off: float = float(l.ScrolledOffset)
	if abs(shown - content) > 0.5 or off != scroll:
		content = shown
		scroll = off
		_lay_card('Panel', Rect2(TAB, 0, W, max(content, 40.0) + 10.0))
		queue_redraw()

# Where the entries the list holds end, in this scene's terms: the panel's plate goes down to there.
func _content_bottom() -> float:
	var l = el.get('list')
	if l == null:
		return 0.0
	var bottom := 0.0
	var stack := [l]
	var depth := 0
	while not stack.is_empty() and depth < 3:
		var next := []
		for n in stack:
			for c in n.get_children():
				if not (c is Control) or not c.visible:
					continue
				if c.has_method('StateOf'):
					var r := _rect_of(c)
					bottom = max(bottom, r.end.y)
				else:
					next.append(c)
		stack = next
		depth += 1
	return bottom

func _list_count() -> int:
	var l = el.get('list')
	if l == null:
		return 0
	return int(l.Count)

func _lay_out():
	match KIND:
		'panel':
			_put(el.get('list'), Vector2(TAB, 0))
			# The tab, and the key under it, run on past the screen's left edge: leant with the bar as the map scrolls by that
			# edge, the panel moves off it, and the tab must still be under a pointer held against it.
			_put(el.get('oob_button'), Vector2(-TAB_PAST, 60), Vector2(TAB - 4.0 + TAB_PAST, 220))
			_lay_card('Panel', Rect2(TAB, 0, W, max(content, 40.0) + 10.0))
		'parent':
			_put(el.get('unit'), Vector2.ZERO, Vector2(W, 30))
		'header':
			if _row_mode():
				_lay_row()
				return
			_fit_in(el.get('leader_photo'), Rect2(12, 12, 80, 104))
			_put(el.get('leader_button'), Vector2(12, 12), Vector2(80, 104))
			_put(el.get('unitname'), Vector2(102, 10), Vector2(214, 30))
			_put(el.get('only_unit_from_selection_button'), Vector2(W - 30.0 - 34.0 - 6.0 - 66.0, 12), Vector2(66, 28))
			_put(el.get('remove_unit_from_selection_button'), Vector2(W - 30.0 - 34.0, 12), Vector2(34, 28))
			_counters(Rect2(W - 18.0 - 60.0, 60, 60, 27))
			_fit_in(el.get('leader_types'), Rect2(104, 70, 22, 22))
			_fit_in(el.get('exp_force'), Rect2(W - 18.0 - 60.0 - 32.0, 58, 24, 30))
			_fit_in(el.get('unit_activity'), Rect2(104, 94, 140, 22))
		'status':
			_put(el.get('unit_location_button'), Vector2(12, 8), Vector2(214, 34))
			_put(el.get('unitlocation'), Vector2(42, 15))
			_put(el.get('unitattrition'), Vector2(240, 14))
			_put(el.get('speed'), Vector2(346, 14))
			_put(el.get('unitbase'), Vector2(240, 62))
			_fit_in(el.get('unit_cw_strip'), Rect2(20, 92, 110, 14))
			var x := 240.0
			for n in ['unitstatus_combinedarms', 'unitstatus_moving', 'unitstatus_delay', 'unitstatus_nuke',
					'unitstatus_dugin', 'unitstatus_distance']:
				var e = el.get(n)
				if e != null and e.visible:
					_fit_in(e, Rect2(x, 86, 26, 26))
					x += 32.0
				elif e != null:
					_put(e, Vector2(x, 86))
		'orders':
			_put(el.get('orders'), Vector2(24, 26))
			_put(el.get('cancel_order_button'), Vector2(W - 12.0 - 40.0, 8), Vector2(40, 38))
		'objectives':
			# The AI's key, aggression's and its slider as one group: in the middle, or at the left where the
			# headquarters' reorganising key stands at the right.
			var reorg: bool = _st('reorg_hq_checkbox').get('shown', false)
			var x0: float = 12.0 if reorg else (W - OBJ_W) / 2.0
			_put(el.get('automate_checkbox'), Vector2(x0, 6), Vector2(44, 30))
			_put(el.get('objectives'), Vector2(x0 + 52.0, 13))
			_put(el.get('aggression_checkbox'), Vector2(x0 + 52.0, 6), Vector2(108, 30))
			_fit_in(el.get('tac_aggro_bg'), Rect2(x0 + 168.0, 8, 206, 26))
			_fit_in(el.get('tac_aggro_slider_bg'), Rect2(x0 + 176.0, 12, 190, 18))
			_put(el.get('aggression_slider'), Vector2(x0 + 168.0, 12))
			_put(el.get('reorg_hq_checkbox'), Vector2(W - 12.0 - 80.0, 6), Vector2(80, 30))
		'stance', 'stancerow':
			_put(el.get('stance'), Vector2(12, 4), Vector2(W - 24.0, 30 if KIND == 'stance' else 26))
		'power':
			_put(el.get('our_power_value'), Vector2(12, 28), Vector2(W / 2.0 - 24.0, 8))
			_put(el.get('enemy_power_value'), Vector2(W / 2.0 + 8.0, 28), Vector2(W / 2.0 - 24.0, 8))
		'desired':
			_put(el.get('desired'), Vector2(12, 6))
		'buttons':
			for n in BUTTONS:
				var x: float = BUTTONS[n]
				_put(el.get(n), Vector2(x, 10), Vector2(38, 38))
		'brigades', 'children', 'loaded':
			_put(el.get('list'), Vector2(0, 36))
			if KIND == 'children':
				_put(el.get('select_all_childunits'), Vector2(W - 12.0 - 96.0, 4), Vector2(96, 28))
				var l = el.get('list')
				if l != null:
					l.Resize(Vector2(W, max(size.y - 36.0, 0.0)))
			if KIND == 'loaded':
				_put(el.get('select_land'), Vector2(W - 12.0 - 172.0, 4), Vector2(82, 28))
				_put(el.get('select_air'), Vector2(W - 12.0 - 84.0, 4), Vector2(84, 28))
				var l2 = el.get('list')
				if l2 != null:
					l2.Resize(Vector2(W, max(size.y - 36.0, 0.0)))
		'brigade':
			# Its name over its level and type; the reserve sign, the width and the experience along the second line, larger;
			# the upgrade key, the men and the two bars at the right.
			_put(el.get('select'), Vector2.ZERO, Vector2(W, 60))
			_counters(Rect2(14, 19, 50, 26))
			_fit_in(el.get('unit_pride_star'), Rect2(4, 4, 15, 15))
			_put(el.get('subunit_name'), Vector2(78, 8))
			_fit_in(el.get('unitstatus_reserve'), Rect2(226, 35, 18, 18))
			_fit_in(el.get('unit_cw_strip'), Rect2(250, 39, 62, 12))
			_fit_in(el.get('unit_experience'), Rect2(W - 32.0 - 58.0, 37, 58, 18))
			_put(el.get('upgrade_button'), Vector2(W - 32.0 - 58.0 - 44.0, 15), Vector2(32, 32))
		'child', 'loadrow':
			var h := 60.0 if KIND == 'child' else 52.0
			_put(el.get('select'), Vector2.ZERO, Vector2(W, h))
			_counters(Rect2(16, 18, 48, 25))
			_fit_in(el.get('unit_pride_star'), Rect2(6, 4, 14, 14))
			_put(el.get('name'), Vector2(78, 6))
		'combat':
			_put(el.get('select'), Vector2.ZERO, Vector2(W, 46))
			_fit_in(el.get('attacker_flag'), Rect2(12, 7, 42, 28))
			_fit_in(el.get('defender_flag'), Rect2(W - 12.0 - 42.0, 7, 42, 28))
		'multi':
			# Only the window's foot shows under the top bar's tabs: the keys there, the words and the close key in a strip
			# under the rows.
			var right: float = TAB + W
			var bottom: float = max(_rows_bottom(), 48.0)
			_put(el.get('close_multiunit'), Vector2(right - 12.0 - 32.0, bottom + 6.0), Vector2(32, 28))
			for n in MULTI:
				_put(el.get(n), Vector2(MULTI[n], 11), Vector2(34, 32))
			_lay_card('Panel', Rect2(0, 8, right, bottom + 40.0 - 8.0))
		'reorg':
			var lh: float = max(get_viewport_rect().size.y - 104.0 - 140.0 - 24.0, 120.0)
			_put(el.get('closebutton'), Vector2(RW - 30.0 - 38.0, 12), Vector2(38, 32))
			for side in [['left_list', 16.0], ['right_list', 16.0 + RCOL + RGAP]]:
				var l4 = el.get(side[0])
				if l4 != null:
					_put(l4, Vector2(side[1], 140))
					l4.Resize(Vector2(RCOL, lh))
			_lay_card('Panel', Rect2(0, 0, RW, 140.0 + lh + 16.0))
		'reorg_l', 'reorg_r':
			var left: bool = KIND == 'reorg_l'
			var cx: float = 12.0 if left else 50.0
			_counters(Rect2(cx, 15, 44, 23))
			_put(el.get('transferbutton'), Vector2(RCOL - 44.0 if left else 6.0, 8), Vector2(36, 34))
		'upgrade', 'mupgrade':
			var l3 = el.get('list')
			if l3 != null:
				l3.Resize(Vector2(240, max(_list_count(), 1) * 34.0))
		'stancewin':
			_put(el.get('list'), Vector2(12, 38))
		'uprow':
			_put(el.get('target'), Vector2(4, 2), Vector2(232, 30))

# The upgrade list beside the panel, at the height the engine gave it beside its brigade.
func _place_beside():
	if KIND == 'mupgrade':
		var ml = el.get('list')
		if ml != null:
			var mh: Control = ml.get_parent()
			var mg: Vector2 = ml.global_position
			mh.global_position += Vector2(Engine.get_meta('bi_up_right', mg.x) + 10.0 - mg.x, 0)
		return
	if KIND != 'upgrade':
		return
	var l = el.get('list')
	if l == null:
		return
	var host: Control = l.get_parent()
	var g: Vector2 = l.global_position
	# The engine gives the list its brigade's place in the panel's terms: the panel's own place added, beside its right.
	var panel = window.get_parent()
	while panel != null and not panel.has_method('StateOf'):
		panel = panel.get_parent()
	var top: float = g.y + (panel.global_position.y if panel != null else 0.0) - 8.0
	var tall: float = max(_list_count(), 1) * 34.0 + 20.0
	top = min(top, get_viewport_rect().size.y - tall - 8.0)
	var right: float = Engine.get_meta('bi_up_right', g.x) + 10.0
	host.global_position += Vector2(right - g.x, top - g.y)

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

const BUTTONS := {'attach_button': 12.0, 'detach_button': 12.0, 'create_corps': 54.0, 'create_army': 54.0,
	'create_armygroup': 54.0, 'create_theatre': 54.0, 'edit_theatre': 96.0, 'prio_checkbox': 144.0,
	'reinf_checkbox': 186.0, 'upgrade_checkbox': 228.0, 'load_button': 276.0, 'unload_button': 276.0,
	'load_plane_button': 318.0, 'unload_plane_button': 318.0, 'disbandbutton': 366.0, 'newunitbutton': 408.0}

func _draw():
	if window == null:
		return
	match KIND:
		'panel': _draw_panel()
		'parent': _draw_parent()
		'header': _draw_header()
		'status': _draw_status()
		'orders': _draw_orders()
		'objectives': _draw_objectives()
		'stance', 'stancerow': _draw_stance()
		'power': _draw_power()
		'desired': _draw_desired()
		'buttons': _draw_buttons()
		'brigades', 'children', 'loaded': _draw_head()
		'brigade': _draw_brigade()
		'child', 'loadrow': _draw_child()
		'combat': _draw_combat()
		'upgrade', 'mupgrade': _draw_card(_r('list'))
		'multi': _draw_multi()
		'reorg': _draw_reorg()
		'reorg_l', 'reorg_r': _draw_reorg_row()
		'stancewin': _draw_card(_r('list'))
		'uprow': _draw_uprow()

# A hairline across the plate between two entries.
func _divide():
	draw_rect(Rect2(10, 0, W - 20.0, 1.0), Color(0, 0, 0, 0.55))
	draw_rect(Rect2(10, 1, W - 20.0, 1.0), Color(1, 1, 1, 0.035))

# A small mono label over a figure.
func _label(s: String, at: Vector2, colour := DIM.lerp(REST, 0.35)):
	_text(mono, s.to_upper(), at, 11, colour, 1.6)

# Strength and organisation as two upright bars at a row's right.
func _bars(x: float, y: float, h: float):
	var s: float = clamp(float(_st('str_bar').get('value', 0.0)), 0.0, 1.0)
	var o: float = clamp(float(_st('org_bar').get('value', 0.0)), 0.0, 1.0)
	for i in range(2):
		var v: float = s if i == 0 else o
		var r := Rect2(x + 10.0 * i - 2.0, y, 7.0, h)
		draw_rect(r, Color(0, 0, 0, 0.75))
		draw_rect(Rect2(r.position.x, r.end.y - r.size.y * v, r.size.x, r.size.y * v), GOOD if i == 0 else MID)

# A long bar with its label and share: strength, organisation, supplies, fuel.
func _long_bar(r: Rect2, label: String, v: float, colour: Color):
	# Tight, so that SUPPLIES and its share fit the narrow bars of the status.
	_text(mono, label.to_upper(), r.position + Vector2(0, 10), 11, DIM.lerp(REST, 0.35), 0.8)
	var b := Rect2(r.position.x, r.position.y + 15.0, r.size.x, r.size.y - 15.0)
	draw_rect(b, Color(0, 0, 0, 0.75))
	draw_rect(Rect2(b.position, Vector2(b.size.x * clamp(v, 0.0, 1.0), b.size.y)), colour)
	draw_rect(Rect2(b.position, Vector2(b.size.x, 1.0)), Color(1, 1, 1, 0.06))
	_text(mono, '%d%%' % int(round(v * 100.0)), r.position + Vector2(r.size.x, 11), 13, WHITE, 0.5, 2)

func _draw_panel():
	# The rail of the part that scrolls, where it is longer than its room.
	var l = el.get('list')
	if l != null and float(l.ScrolledLength) > float(l.ScrolledRoom) + 0.5:
		var x: float = TAB + W - 7.0
		var top: float = float(l.ScrolledTop) + 4.0
		var span: float = float(l.ScrolledRoom) - 8.0
		draw_rect(Rect2(x, top, 3, span), Color(0, 0, 0, 0.55))
		var h: float = max(span * float(l.ScrolledRoom) / float(l.ScrolledLength), 24.0)
		var y: float = top + (span - h) * (scroll / max(float(l.ScrolledLength) - float(l.ScrolledRoom), 1.0))
		draw_rect(Rect2(x, y, 3, h), Color(0.5, 0.5, 0.54, 0.85))
		draw_rect(Rect2(x, y, 3, 2), LIT)
	# The order of battle's tab, down the screen's left edge.
	var tr := _r('oob_button')
	if tr.size.x > 0.0:
		var t: float = light.get('oob_button', 0.0)
		var tab := Rect2(tr.position.x - 4.0, tr.position.y, tr.size.x + 4.0, tr.size.y)
		# A card of iron hung from past the screen's edge: its right corners cut, its edges drawn, the red mark inside.
		var x0: float = tab.position.x
		var x1: float = tab.end.x
		var y0: float = tab.position.y
		var y1: float = tab.end.y
		var edge := PackedVector2Array([Vector2(x0, y0), Vector2(x1 - 8.0, y0), Vector2(x1, y0 + 8.0), Vector2(x1, y1 - 8.0),
			Vector2(x1 - 8.0, y1), Vector2(x0, y1)])
		var shade := PackedVector2Array()
		for q in edge:
			shade.append(q + Vector2(2.0, 3.0))
		draw_colored_polygon(shade, Color(0, 0, 0, 0.4))
		draw_colored_polygon(edge, Color(0.075, 0.077, 0.086, 0.97).lerp(Color(0.15, 0.09, 0.08, 0.98), t))
		draw_polyline(edge, Color(1, 1, 1, 0.10 + 0.08 * t), 1.0)
		draw_line(Vector2(x0, y0 + 1.0), Vector2(x1 - 8.0, y0 + 1.0), Color(1, 1, 1, 0.05), 1.0)
		draw_line(Vector2(x1 - 4.0, y0 + 16.0), Vector2(x1 - 4.0, y1 - 16.0), Color(LIT, 0.35 + 0.6 * t), 2.0)
		# Upright letters, one under another, then the sign of the order of battle.
		var word: String = words['OPENHOI_UP_OOB'].to_upper()
		var cx: float = tab.end.x - TAB / 2.0
		var y: float = tab.position.y + 44.0
		for ch in word:
			if ch == ' ':
				y += 8.0
				continue
			_text(stencil, ch, Vector2(cx, y), 15, REST.lerp(WHITE, t), 0.0, 1)
			y += 17.0
		var c := Vector2(cx, tab.end.y - 26.0)
		var col := REST.lerp(WHITE, t)
		draw_rect(Rect2(c + Vector2(-5, -12), Vector2(10, 6)), col)
		draw_line(c + Vector2(0, -6), c + Vector2(0, -2), col, 2.0)
		draw_line(c + Vector2(-8, -2), c + Vector2(8, -2), col, 2.0)
		draw_rect(Rect2(c + Vector2(-11, 1), Vector2(7, 5)), col)
		draw_rect(Rect2(c + Vector2(4, 1), Vector2(7, 5)), col)
		_chevron(Vector2(cx - 3.0, tab.position.y + 20.0), 1.0, Color(LIT, 0.5 + 0.5 * t), 1.5)
		_chevron(Vector2(cx + 3.0, tab.position.y + 20.0), 1.0, Color(LIT, 0.5 + 0.5 * t), 1.5)

func _draw_parent():
	var t: float = light.get('unit', 0.0)
	var k := _kind('unit')
	var tint: Color = KIND_TINT[k]
	_divide()
	if t > 0.01:
		draw_rect(Rect2(0, 0, W, 30), Color(0.16, 0.07, 0.06, 0.45 * t))
	draw_rect(Rect2(10, 7, 3, 16), tint)
	var raw: String = _st('unit').get('text', '')
	var kind_word: String = words[KIND_WORD[k]].to_upper()
	var room: float = W - 30.0 - 20.0 - _width(mono, kind_word, 9, 2.0) - 16.0
	_text(text_font, _clip(text_font, _plain(raw), room, 16), Vector2(22, 21), 16, _tone(raw, REST).lerp(WHITE, t * 0.6))
	_text(mono, kind_word, Vector2(W - 30.0, 19), 9, Color(tint, 0.85), 2.0, 2)

func _draw_header():
	if _row_mode():
		_draw_row_head()
		return
	_divide()
	var k := _kind('unitpanel_bg')
	var tint: Color = KIND_TINT[k]
	# A band of the unit's kind along the top.
	draw_rect(Rect2(0, 2, W, 3), Color(tint, 0.8))
	# The leader's picture, framed: the key to the leader window.
	var p := Rect2(12, 12, 80, 104)
	var lt: float = light.get('leader_button', 0.0)
	draw_rect(p.grow(3.0), Color(0, 0, 0, 0.85))
	draw_rect(p.grow(3.0), Color(LIT, 0.25 + 0.75 * lt) if not _st('leader_button').get('disabled', false) else Color(1, 1, 1, 0.08), false, 1.0)
	if lt > 0.01:
		var tag := Rect2(p.position.x, p.end.y - 16.0, p.size.x, 16.0)
		draw_rect(tag, Color(0.05, 0.02, 0.02, 0.85 * lt))
		_text(mono, words['OPENHOI_UP_LEADER'].to_upper(), Vector2(tag.get_center().x, tag.end.y - 4.0), 9, Color(WHITE, lt), 1.5, 1)
	# The unit's kind over its name's line.
	_text(mono, words[KIND_WORD[k]].to_upper(), Vector2(104, 57), 12, tint, 2.0)
	# The leader.
	var leader: String = _txt('unitleader')
	if leader == '':
		leader = words['OPENHOI_UP_NO_LEADER']
	var lts := _st('leader_types')
	if lts.get('shown', false):
		_leader_sign(int(lts.get('frame', 1)), Rect2(104, 70, 22, 22).get_center(), MID)
	var lx: float = 130.0 if lts.get('shown', false) else 104.0
	_text(text_font, _clip(text_font, leader, W - 18.0 - 72.0 - 36.0 - lx, 16), Vector2(lx, 87), 16, REST)
	# The keys at the top right.
	_key_for('only_unit_from_selection_button', words['OPENHOI_UP_SELECT'].to_upper())
	var xr := _r('remove_unit_from_selection_button')
	if xr.size.x > 0.0 and _st('remove_unit_from_selection_button').get('shown', false):
		var t: float = light.get('remove_unit_from_selection_button', 0.0)
		_key(xr, '', t, false, _st('remove_unit_from_selection_button').get('held', false))
		var c := xr.get_center() - Vector2(0, 1.5 * t)
		var xc := REST.lerp(WHITE, t)
		draw_line(c + Vector2(-6, -6), c + Vector2(6, 6), xc, 2.0)
		draw_line(c + Vector2(-6, 6), c + Vector2(6, -6), xc, 2.0)
	# Men, large, over the two bars.
	var men: String = _txt('unitstrength')
	_text(mono, men, Vector2(W - 18.0, 110), _fit(mono, men, 150.0, 24, 14), WHITE, 0.0, 2)
	_long_bar(Rect2(104, 118, (W - 104.0 - 18.0) / 2.0 - 8.0, 22), words['OPENHOI_UP_STRENGTH'], float(_st('str_bar').get('value', 0.0)), GOOD)
	_long_bar(Rect2(104 + (W - 104.0 - 18.0) / 2.0 + 8.0, 118, (W - 104.0 - 18.0) / 2.0 - 8.0, 22), words['OPENHOI_UP_ORG'], float(_st('org_bar').get('value', 0.0)), MID)

func _draw_status():
	_divide()
	# Where it is: the key that takes the map there.
	var lr := _r('unit_location_button')
	if lr.size.x > 0.0:
		var t: float = light.get('unit_location_button', 0.0)
		_key(lr, '', t, false, _st('unit_location_button').get('held', false))
		var c := Vector2(lr.position.x + 16.0, lr.get_center().y - 1.5 * t)
		draw_circle(c, 6.0, Color(LIT, 0.9))
		draw_circle(c, 2.5, Color(0.05, 0.02, 0.02))
		var where: String = _txt('unitlocation')
		_text(text_font, _clip(text_font, where, lr.size.x - 40.0, 17), Vector2(lr.position.x + 32.0, lr.get_center().y + 6.0 - 1.5 * t), 17, REST.lerp(WHITE, t))
	# Attrition and speed.
	for pair in [['OPENHOI_UP_ATTRITION', 'unitattrition', 240.0], ['OPENHOI_UP_SPEED', 'speed', 346.0]]:
		var r := Rect2(pair[2], 8, 100, 40)
		_tile(r, 5.0)
		_label(words[pair[0]], r.position + Vector2(8, 13))
		var raw: String = _st(pair[1]).get('text', '')
		_text(mono, _plain(raw), r.position + Vector2(8, 33), 17, _tone(raw, WHITE))
	# Supplies and fuel.
	_long_bar(Rect2(12, 52, 102, 26), words['OPENHOI_UP_SUPPLIES'], float(_st('supply_status').get('value', 0.0)), GOOD)
	_long_bar(Rect2(124, 52, 102, 26), words['OPENHOI_UP_FUEL'], float(_st('fuel_status').get('value', 0.0)), MID)
	# Supplied from.
	var base: String = _txt('unitbase')
	var lines := _wrap(text_font, base, 200.0, 15)
	for i in range(min(lines.size(), 2)):
		_text(text_font, lines[i], Vector2(240, 66 + 17 * i), 15, REST)
	# Width and weight, where the unit has them.
	if _st('unit_cw_strip').get('shown', false):
		_label(words['OPENHOI_UP_WIDTH'], Vector2(12, 92))
	var wt: String = _txt('unit_weight')
	if wt != '' and _st('unit_weight').get('shown', false):
		_label(words['OPENHOI_UP_WEIGHT'], Vector2(140, 92))
		_text(mono, wt, Vector2(140, 110), 15, WHITE)

func _draw_orders():
	_divide()
	var r := Rect2(12, 8, W - 24.0 - 48.0, 38)
	_recess(r, 6.0, 0.9)
	draw_rect(Rect2(r.position.x, r.position.y + 6.0, 3.0, r.size.y - 12.0), RED)
	_label(words['OPENHOI_UP_ORDER'], r.position + Vector2(12, 13))
	var raw: String = _st('orders').get('text', '')
	_text(text_font, _clip(text_font, _plain(raw), r.size.x - 24.0, 17), r.position + Vector2(12, 32), 17, _tone(raw, WHITE))
	var cr := _r('cancel_order_button')
	if cr.size.x > 0.0 and _st('cancel_order_button').get('shown', false):
		var t: float = light.get('cancel_order_button', 0.0)
		var off: bool = _st('cancel_order_button').get('disabled', false)
		_key(cr, '', t, off, _st('cancel_order_button').get('held', false))
		var c := cr.get_center() - Vector2(0, 1.5 * t)
		var xc := OFF if off else REST.lerp(WHITE, t)
		draw_line(c + Vector2(-7, -7), c + Vector2(7, 7), xc, 2.5)
		draw_line(c + Vector2(-7, 7), c + Vector2(7, -7), xc, 2.5)

const OBJ_W := 374.0      # the AI's group: its key, aggression's key and the slider

func _draw_objectives():
	_divide()
	_key_for('automate_checkbox', words['OPENHOI_UP_AI'].to_upper(), _st('automate_checkbox').get('checked', false))
	_key_for('aggression_checkbox', words['OPENHOI_UP_AGGRESSION'].to_upper(), _st('aggression_checkbox').get('checked', false), 11)
	_key_for('reorg_hq_checkbox', words['OPENHOI_UP_REORG'].to_upper(), _st('reorg_hq_checkbox').get('checked', false), 10)
	if _st('objectives').get('shown', false):
		var o: String = _txt('objectives')
		var ox: float = _r('automate_checkbox').end.x + 8.0
		_text(text_font, _clip(text_font, o, W - ox - 100.0, 16), Vector2(ox, 27), 16, REST)

func _draw_stance():
	if KIND == 'stance':
		_divide()
	var r := _r('stance')
	if r.size.x <= 0.0:
		return
	var s := _st('stance')
	var t: float = light.get('stance', 0.0)
	_key(r, '', t, s.get('disabled', false), s.get('held', false))
	var word: String = _txt('stance')
	_text(text_font, _clip(text_font, word, r.size.x - 40.0, 16), Vector2(r.position.x + 12.0, r.get_center().y + 6.0 - 1.5 * t), 16, REST.lerp(WHITE, t))
	if KIND == 'stance':
		_vchevron(Vector2(r.end.x - 16.0, r.get_center().y - 1.5 * t), -1.0, Color(LIT, 0.6 + 0.4 * t))

func _draw_power():
	_divide()
	for pair in [['our_power_text', 'our_power_value', 12.0, GOOD], ['enemy_power_text', 'enemy_power_value', W / 2.0 + 8.0, BAD]]:
		var x: float = pair[2]
		var word: String = _txt(pair[0])
		_text(mono, _clip(mono, word.to_upper(), W / 2.0 - 24.0, 9), Vector2(x, 20), 9, DIM)
		var b := Rect2(x, 28, W / 2.0 - 24.0, 8)
		draw_rect(b, Color(0, 0, 0, 0.75))
		draw_rect(Rect2(b.position, Vector2(b.size.x * clamp(float(_st(pair[1]).get('value', 0.0)), 0.0, 1.0), b.size.y)), pair[3])

func _draw_desired():
	_divide()
	var lines := _wrap(text_font, _plain(_st('desired').get('text', '')), W - 24.0, 15)
	for i in range(min(lines.size(), 3)):
		_text(text_font, lines[i], Vector2(12, 22 + 18 * i), 15, REST)

# A row of several selected units.
func _draw_row_head():
	var k := _kind('unitpanel_bg')
	var r := Rect2(0, 1, W, ROW_H - 3.0)
	draw_colored_polygon(_cut(r, 6.0), Color(0.07, 0.072, 0.08, 0.95))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.05))
	draw_rect(Rect2(4, 6, 3, ROW_H - 13.0), KIND_TINT[k])
	_bars(62.0, 6.0, ROW_H - 14.0)
	var men: String = _txt('unitstrength')
	_text(mono, men, Vector2(W - 12.0 - 30.0 - 6.0 - 58.0 - 10.0, 26), _fit(mono, men, 80.0, 15, 10), WHITE, 0.0, 2)
	_key_for('only_unit_from_selection_button', words['OPENHOI_UP_SELECT'].to_upper())
	var xr := _r('remove_unit_from_selection_button')
	if xr.size.x > 0.0:
		var t: float = light.get('remove_unit_from_selection_button', 0.0)
		_key(xr, '', t, false, _st('remove_unit_from_selection_button').get('held', false))
		var c := xr.get_center() - Vector2(0, 1.5 * t)
		var xc := REST.lerp(WHITE, t)
		draw_line(c + Vector2(-5, -5), c + Vector2(5, 5), xc, 2.0)
		draw_line(c + Vector2(-5, 5), c + Vector2(5, -5), xc, 2.0)

# The panel of several selected units: its words, its keys; the rows the engine lays under it.
const MULTI := {'upgrade_all': 12.0, 'prio_checkbox': 49.0, 'reinf_checkbox': 86.0, 'upgrade_checkbox': 123.0,
	'detach_multiunit': 166.0, 'highercomm_multiunit': 203.0, 'unmount_multiunit': 240.0,
	'load_on_air_multiunit': 277.0, 'load_multiunit': 314.0, 'reorganizebutton': 357.0, 'mergebutton': 394.0,
	'disband_multiunit': 437.0}
const MULTI_SIGN := {'upgrade_all': 'upgrade_checkbox', 'detach_multiunit': 'detach_button',
	'highercomm_multiunit': 'create_corps', 'unmount_multiunit': 'unload_button', 'load_on_air_multiunit':
	'load_plane_button', 'load_multiunit': 'load_button', 'reorganizebutton': 'reorganise', 'mergebutton': 'merge',
	'disband_multiunit': 'disbandbutton'}

func _draw_multi():
	var bottom: float = max(_rows_bottom(), 48.0)
	var desc: String = _txt('desc').to_upper()
	draw_rect(Rect2(10, bottom + 2.0, TAB + W - 20.0, 1.0), Color(1, 1, 1, 0.05))
	draw_rect(Rect2(12, bottom + 10.0, 3, 20), RED)
	_text(stencil, desc, Vector2(22, bottom + 27.0), _fit(stencil, desc, TAB + W - 22.0 - 70.0, 17, 11, 1.2), WHITE, 1.2)
	var cr := _r('close_multiunit')
	if cr.size.x > 0.0:
		var t: float = light.get('close_multiunit', 0.0)
		_key(cr, '', t, false, _st('close_multiunit').get('held', false))
		var c := cr.get_center() - Vector2(0, 1.5 * t)
		var xc := REST.lerp(WHITE, t)
		draw_line(c + Vector2(-6, -6), c + Vector2(6, 6), xc, 2.0)
		draw_line(c + Vector2(-6, 6), c + Vector2(6, -6), xc, 2.0)
	for n in MULTI:
		var st := _st(n)
		if not st.get('shown', false):
			continue
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var t2: float = light.get(n, 0.0)
		var off: bool = st.get('disabled', false)
		var on: bool = st.get('checked', false) or (n == 'upgrade_all' and int(st.get('frame', 1)) == 2)
		_key(r, '', t2, off, st.get('held', false), on)
		var col: Color = OFF if off else (WHITE if on else REST.lerp(WHITE, t2))
		if n == 'disband_multiunit' and not off:
			col = BAD.lerp(WHITE, t2 * 0.4)
		if n == 'upgrade_all' and not off:
			col = MID.lerp(WHITE, t2 * 0.5)
		_sign(MULTI_SIGN.get(n, n), r.get_center() - Vector2(0, 1.5 * t2), col)
	draw_rect(Rect2(10, 46.5, TAB + W - 20.0, 1.0), Color(LIT, 0.5))

# The reorganising of two units: their brigades in two columns, each a key to the other side.
const RCOL := 380.0
const RGAP := 56.0
const RW := 16.0 + RCOL + RGAP + RCOL + 16.0

func _draw_reorg():
	var title: String = _txt('reorg_label').to_upper()
	draw_rect(Rect2(16, 16, 3, 26), RED)
	_text(stencil, title, Vector2(28, 39), _fit(stencil, title, RW - 28.0 - 90.0, 24, 14, 1.4), WHITE, 1.4)
	var cr := _r('closebutton')
	if cr.size.x > 0.0:
		var t: float = light.get('closebutton', 0.0)
		_key(cr, '', t, false, _st('closebutton').get('held', false))
		var c := cr.get_center() - Vector2(0, 1.5 * t)
		var xc := REST.lerp(WHITE, t)
		draw_line(c + Vector2(-6, -6), c + Vector2(6, 6), xc, 2.0)
		draw_line(c + Vector2(-6, 6), c + Vector2(6, -6), xc, 2.0)
	# The two units' heads, and the trade between them.
	for side in [['unitname_1', 'positioning_left', 'ships_ratio_left', 16.0], ['unitname_2', 'positioning_right', 'ships_ratio_right', 16.0 + RCOL + RGAP]]:
		var x: float = side[3]
		var r := Rect2(x, 54, RCOL, 80)
		_tile(r, 6.0)
		_text(text_font, _clip(text_font, _txt(side[0]), RCOL - 24.0, 19), Vector2(x + 12.0, 82), 19, WHITE)
		var y := 104.0
		for n in [side[1], side[2]]:
			if _st(n).get('shown', false) and _txt(n) != '':
				_text(text_font, _clip(text_font, _txt(n), RCOL - 24.0, 14), Vector2(x + 12.0, y), 14, DIM)
				y += 18.0
	var mid := Vector2(16.0 + RCOL + RGAP / 2.0, 94)
	draw_line(mid + Vector2(-14, -5), mid + Vector2(13, -5), REST, 2.0)
	_chevron(mid + Vector2(11, -5), 1.0, REST)
	draw_line(mid + Vector2(14, 5), mid + Vector2(-13, 5), REST, 2.0)
	_chevron(mid + Vector2(-11, 5), -1.0, REST)
	# The wells under the columns.
	var lh: float = max(get_viewport_rect().size.y - 104.0 - 140.0 - 24.0, 120.0)
	for x in [16.0, 16.0 + RCOL + RGAP]:
		draw_colored_polygon(_cut(Rect2(x - 4.0, 136, RCOL + 8.0, lh + 8.0), 8.0), WELL)
	_rail('left_list')
	_rail('right_list')

func _draw_reorg_row():
	var left: bool = KIND == 'reorg_l'
	var t: float = light.get('transferbutton', 0.0)
	draw_rect(Rect2(4, 49, RCOL - 8.0, 1), Color(1, 1, 1, 0.04))
	if t > 0.01:
		draw_rect(Rect2(0, 0, RCOL, 49), Color(0.16, 0.07, 0.06, 0.45 * t))
	var cx: float = 12.0 if left else 50.0
	draw_rect(Rect2(cx - 2.0, 9, 50, 32), Color(0, 0, 0, 0.35))
	var nx: float = cx + 56.0
	var right_end: float = RCOL - 52.0 if left else RCOL - 8.0
	var men: String = _txt('subunit_strength')
	var mw: float = _width(mono, men, 15, 0.0)
	_text(text_font, _clip(text_font, _txt('subunit_name'), right_end - 30.0 - mw - 8.0 - nx, 16), Vector2(nx, 22), 16, REST.lerp(WHITE, 0.6 + 0.4 * t))
	var lvl: String = _txt('subunit_level')
	_text(mono, lvl, Vector2(nx, 41), 12, MID)
	_text(text_font, _clip(text_font, _txt('subunit_type'), 170.0, 14), Vector2(nx + _width(mono, lvl, 12, 0.0) + 8.0, 41), 14, DIM)
	_text(mono, men, Vector2(right_end - 22.0, 30), 15, WHITE, 0.0, 2)
	_bars(right_end - 16.0, 8.0, 34.0)
	var kr := _r('transferbutton')
	if kr.size.x > 0.0:
		var off: bool = _st('transferbutton').get('disabled', false)
		_key(kr, '', t, off, _st('transferbutton').get('held', false))
		var c := kr.get_center() - Vector2(0, 1.5 * t)
		var col := OFF if off else REST.lerp(WHITE, t)
		var d: float = 1.0 if left else -1.0
		draw_line(c + Vector2(-7 * d, 0), c + Vector2(6 * d, 0), col, 2.5)
		_chevron(c + Vector2(4 * d, 0), d, col)

# The square keys, each with its sign drawn here.
func _draw_buttons():
	_divide()
	for n in BUTTONS:
		var s := _st(n)
		if not s.get('shown', false):
			continue
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		var off: bool = s.get('disabled', false)
		var on: bool = s.get('checked', false)
		_key(r, '', t, off, s.get('held', false), on)
		var col: Color = OFF if off else (WHITE if on else REST.lerp(WHITE, t))
		if n == 'disbandbutton' and not off:
			col = BAD.lerp(WHITE, t * 0.4)
		_sign(n, r.get_center() - Vector2(0, 1.5 * t), col)

# The leader's kind, drawn here: the file's picture for it is older art, its air marshal an explorer with a telescope.
# A general a star, an admiral an anchor, an air marshal a pair of wings about a roundel.
func _leader_sign(frame: int, c: Vector2, col: Color):
	if frame == 2:
		draw_arc(c + Vector2(0, -7), 2.6, 0.0, TAU, 12, col, 1.6)
		draw_line(c + Vector2(0, -4.5), c + Vector2(0, 8), col, 1.8)
		draw_line(c + Vector2(-5, -2), c + Vector2(5, -2), col, 1.6)
		draw_arc(c + Vector2(0, 1), 7.0, 0.25, PI - 0.25, 12, col, 1.8)
		draw_line(c + Vector2(-7, 3), c + Vector2(-8.5, 0.5), col, 1.6)
		draw_line(c + Vector2(7, 3), c + Vector2(8.5, 0.5), col, 1.6)
	elif frame == 3:
		draw_circle(c, 2.6, col)
		for side in [-1.0, 1.0]:
			for i in range(3):
				var y := -2.5 + i * 2.6
				draw_line(c + Vector2(side * 4.0, y), c + Vector2(side * (11.0 - i * 2.2), y - 2.5 + i * 0.6), col, 1.6)
	else:
		var pts := PackedVector2Array()
		for k in range(10):
			var a := -PI / 2.0 + k * PI / 5.0
			var rr := 9.0 if k % 2 == 0 else 3.8
			pts.append(c + Vector2(cos(a), sin(a)) * rr)
		draw_colored_polygon(pts, col)

func _sign(n: String, c: Vector2, col: Color):
	match n:
		'attach_button', 'detach_button':
			# Two links, joined or apart.
			var gap: float = 0.0 if n == 'attach_button' else 3.0
			draw_rect(Rect2(c + Vector2(-11 - gap, -4), Vector2(11, 8)), col, false, 2.0)
			draw_rect(Rect2(c + Vector2(gap, -4), Vector2(11, 8)), col, false, 2.0)
			if n == 'attach_button':
				draw_line(c + Vector2(-5, 0), c + Vector2(5, 0), col, 2.0)
		'create_corps', 'create_army', 'create_armygroup', 'create_theatre':
			# A plus over the higher command's marks.
			var marks := {'create_corps': 3, 'create_army': 4, 'create_armygroup': 5, 'create_theatre': 6}
			draw_line(c + Vector2(0, -11), c + Vector2(0, -3), col, 2.5)
			draw_line(c + Vector2(-4, -7), c + Vector2(4, -7), col, 2.5)
			var m: int = marks[n]
			var x0: float = -float(m) * 2.5
			for i in range(m):
				var x: float = x0 + 5.0 * i
				draw_line(c + Vector2(x, 2), c + Vector2(x + 4, 9), col, 1.5)
				draw_line(c + Vector2(x + 4, 2), c + Vector2(x, 9), col, 1.5)
		'edit_theatre':
			# A pencil.
			draw_line(c + Vector2(-8, 8), c + Vector2(7, -7), col, 4.0)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-8, 8), c + Vector2(-10, 10), c + Vector2(-6, 9)]), col)
		'prio_checkbox':
			# A star.
			var pts := PackedVector2Array()
			for i in range(10):
				var a := -PI / 2.0 + i * PI / 5.0
				var rr: float = 10.0 if i % 2 == 0 else 4.2
				pts.append(c + Vector2(cos(a), sin(a)) * rr)
			draw_colored_polygon(pts, col)
		'reinf_checkbox':
			# A man and a plus.
			draw_circle(c + Vector2(-4, -6), 3.5, col)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-10, 9), c + Vector2(-9, 0), c + Vector2(1, 0), c + Vector2(2, 9)]), col)
			draw_line(c + Vector2(8, -3), c + Vector2(8, 7), col, 2.5)
			draw_line(c + Vector2(3, 2), c + Vector2(13, 2), col, 2.5)
		'upgrade_checkbox':
			# An arrow up.
			draw_colored_polygon(PackedVector2Array([c + Vector2(0, -10), c + Vector2(8, -1), c + Vector2(-8, -1)]), col)
			draw_rect(Rect2(c + Vector2(-3, -1), Vector2(6, 10)), col)
		'load_button', 'unload_button', 'load_plane_button', 'unload_plane_button':
			var up: bool = n.begins_with('unload')
			if n.ends_with('plane_button'):
				# An aeroplane.
				draw_line(c + Vector2(-9, 3), c + Vector2(9, 3), col, 2.0)
				draw_line(c + Vector2(0, -3), c + Vector2(0, 9), col, 2.5)
				draw_colored_polygon(PackedVector2Array([c + Vector2(-8, 3), c + Vector2(0, -1), c + Vector2(8, 3), c + Vector2(0, 5)]), col)
			else:
				# A hull.
				draw_colored_polygon(PackedVector2Array([c + Vector2(-11, 3), c + Vector2(11, 3), c + Vector2(7, 9), c + Vector2(-7, 9)]), col)
				draw_rect(Rect2(c + Vector2(-3, -1), Vector2(6, 4)), col)
			# Aboard or ashore.
			if up:
				draw_line(c + Vector2(10, -2), c + Vector2(10, -11), col, 2.0)
				_vchevron(c + Vector2(10, -9), 1.0, col)
			else:
				draw_line(c + Vector2(10, -11), c + Vector2(10, -2), col, 2.0)
				_vchevron(c + Vector2(10, -4), -1.0, col)
		'reorganise':
			# Two units trading their brigades.
			draw_line(c + Vector2(-9, -4), c + Vector2(8, -4), col, 2.5)
			_chevron(c + Vector2(6, -4), 1.0, col)
			draw_line(c + Vector2(9, 4), c + Vector2(-8, 4), col, 2.5)
			_chevron(c + Vector2(-6, 4), -1.0, col)
		'merge':
			# Two made one.
			draw_line(c + Vector2(-9, -7), c + Vector2(0, 0), col, 2.5)
			draw_line(c + Vector2(-9, 7), c + Vector2(0, 0), col, 2.5)
			draw_line(c + Vector2(0, 0), c + Vector2(8, 0), col, 2.5)
			_chevron(c + Vector2(7, 0), 1.0, col)
		'disbandbutton':
			draw_line(c + Vector2(-8, -8), c + Vector2(8, 8), col, 3.0)
			draw_line(c + Vector2(-8, 8), c + Vector2(8, -8), col, 3.0)
		'newunitbutton':
			# One divided into two.
			draw_line(c + Vector2(-9, 0), c + Vector2(-2, 0), col, 2.5)
			draw_line(c + Vector2(-2, 0), c + Vector2(7, -7), col, 2.5)
			draw_line(c + Vector2(-2, 0), c + Vector2(7, 7), col, 2.5)
			_chevron(c + Vector2(7, -7), 1.0, col)
			_chevron(c + Vector2(7, 7), 1.0, col)

# The head of a list's entry: its count in stencil, a figure at its right.
func _draw_head():
	_divide()
	draw_rect(Rect2(0, 4, W, 30), Color(0, 0, 0, 0.32))
	draw_rect(Rect2(12, 10, 3, 18), RED)
	var head: String = _txt('header').to_upper()
	var right := ''
	if KIND == 'brigades':
		right = _txt('positioning')
	elif KIND == 'children':
		right = _txt('str')
	var room: float = W - 24.0 - 20.0
	if KIND == 'children':
		room -= 110.0
	if KIND == 'loaded':
		room -= 180.0
	_text(stencil, head, Vector2(22, 27), _fit(stencil, head, room - _width(mono, right, 14, 0.0) - 10.0, 19, 12, 1.2), WHITE, 1.2)
	if right != '':
		var rx: float = W - 18.0 - (110.0 if KIND == 'children' else 0.0)
		_text(mono, right, Vector2(rx, 26), 14, REST, 0.0, 2)
	if KIND == 'children':
		_key_for('select_all_childunits', words['OPENHOI_UP_SELECT_ALL'].to_upper(), false, 10)
	if KIND == 'loaded':
		_key_for('select_land', words['OPENHOI_UP_LAND'].to_upper(), false, 10)
		_key_for('select_air', words['OPENHOI_UP_AIR'].to_upper(), false, 10)

func _row(h: float, t: float, tint := Color(0, 0, 0, 0)):
	draw_rect(Rect2(8, h - 1.0, W - 16.0, 1.0), Color(1, 1, 1, 0.04))
	if t > 0.01:
		draw_rect(Rect2(0, 0, W, h - 1.0), Color(0.16, 0.07, 0.06, 0.5 * t))
		draw_rect(Rect2(0, 3, 2, h - 7.0), Color(LIT, t))
	if tint.a > 0.0:
		draw_rect(Rect2(6, 6, 3, h - 13.0), tint)
	# The counter's slot.
	draw_rect(Rect2(12, 8, 56, h - 17.0), Color(0, 0, 0, 0.35))

func _draw_brigade():
	var t: float = light.get('select', 0.0)
	_row(60.0, t)
	var name: String = _txt('subunit_name')
	_text(text_font, _clip(text_font, name, W - 32.0 - 58.0 - 52.0 - 78.0, 18), Vector2(78, 26), 18, REST.lerp(WHITE, 0.75 + 0.25 * t))
	var lvl: String = _txt('subunit_level')
	var typ: String = _txt('subunit_type')
	_text(mono, lvl, Vector2(78, 49), 13, MID)
	var tx: float = 78.0 + _width(mono, lvl, 13, 0.0) + 8.0
	_text(text_font, _clip(text_font, typ, 220.0 - tx, 15), Vector2(tx, 49), 15, REST.lerp(DIM, 0.35))
	var raw: String = _st('subunit_amount').get('text', '')
	_text(mono, _plain(raw), Vector2(W - 32.0, 30), 18, _tone(raw, WHITE), 0.0, 2)
	_bars(W - 22.0, 9.0, 42.0)
	# The upgrade key, amber where something better may be had.
	var ur := _r('upgrade_button')
	var us := _st('upgrade_button')
	if ur.size.x > 0.0 and us.get('shown', false):
		var ut: float = light.get('upgrade_button', 0.0)
		var off: bool = us.get('disabled', false)
		var open: bool = int(us.get('frame', 1)) == 2
		_key(ur, '', ut, off, us.get('held', false), open)
		var c := ur.get_center() - Vector2(0, 1.5 * ut)
		var col := OFF if off else MID.lerp(WHITE, ut * 0.5)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -8), c + Vector2(7, 0), c + Vector2(-7, 0)]), col)
		draw_rect(Rect2(c + Vector2(-2.5, 0), Vector2(5, 7)), col)

func _draw_child():
	var h := 60.0 if KIND == 'child' else 52.0
	var t: float = light.get('select', 0.0)
	var tint: Color = KIND_TINT[_kind('select')] if KIND == 'child' else Color(0, 0, 0, 0)
	_row(h, t, tint)
	var raw: String = _st('name').get('text', '')
	_text(text_font, _clip(text_font, _plain(raw), W - 110.0 - 78.0, 17), Vector2(78, 23), 17, _tone(raw, REST).lerp(WHITE, 0.6 + 0.4 * t))
	var order: String = _st('order').get('text', '')
	_text(text_font, _clip(text_font, _plain(order), W - 60.0 - 78.0, 14), Vector2(78, 41), 14, _tone(order, REST))
	if KIND == 'child':
		var obj: String = _txt('objective')
		if obj != '':
			_text(text_font, _clip(text_font, obj, W - 60.0 - 78.0, 13), Vector2(78, 56), 13, DIM)
	var men: String = _txt('str')
	if men != '':
		_text(mono, men, Vector2(W - 32.0, 24), 16, WHITE, 0.0, 2)
	_bars(W - 24.0, 8.0, h - 18.0)

func _draw_combat():
	var t: float = light.get('select', 0.0)
	_divide()
	if t > 0.01:
		draw_rect(Rect2(0, 0, W, 46), Color(0.16, 0.07, 0.06, 0.5 * t))
	var desc: String = _txt('desc')
	_text(text_font, _clip(text_font, desc, W - 140.0, 15), Vector2(W / 2.0, 22), 15, REST.lerp(WHITE, t), 0.0, 1)
	var bar := Rect2(66, 30, W - 132.0, 6)
	var share: float = clamp(float(_st('progress').get('value', 0.5)), 0.0, 1.0)
	draw_rect(bar, Color(0, 0, 0, 0.75))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * share, bar.size.y)), Color(0.93, 0.42, 0.16))
	draw_rect(Rect2(bar.position.x + bar.size.x * share, bar.position.y, bar.size.x * (1.0 - share), bar.size.y), Color(0.3, 0.48, 0.26))
	for n in ['attacker_flag', 'defender_flag']:
		var r := _r(n)
		if r.size.x > 0.0:
			draw_rect(r.grow(1.5), Color(0, 0, 0, 0.8), false, 2.0)

# A small card of iron behind a list that comes up over the panel.
func _draw_card(r: Rect2):
	if r.size.x <= 0.0:
		return
	var n: int = max(_list_count(), 1)
	var row_h: float = 34.0 if KIND == 'upgrade' else 30.0
	var card := Rect2(r.position.x - 8.0, r.position.y - 8.0, r.size.x + 16.0, n * row_h + 16.0)
	draw_colored_polygon(_cut(Rect2(card.position + Vector2(4, 6), card.size), 10.0), Color(0, 0, 0, 0.5))
	draw_colored_polygon(_cut(card, 10.0), Color(0.07, 0.072, 0.08, 0.98))
	draw_rect(Rect2(card.position, Vector2(card.size.x, 2.0)), RED)
	draw_rect(Rect2(card.position + Vector2(0, 2), Vector2(card.size.x, 1.0)), Color(1, 1, 1, 0.06))

func _draw_uprow():
	var r := _r('target')
	if r.size.x <= 0.0:
		return
	var s := _st('target')
	var t: float = light.get('target', 0.0)
	_key(r, '', t, s.get('disabled', false), s.get('held', false))
	var word: String = _txt('target')
	_text(text_font, _clip(text_font, word, r.size.x - 20.0, 15), Vector2(r.position.x + 10.0, r.get_center().y + 5.0 - 1.5 * t), 15, REST.lerp(WHITE, t))
'''

SCRIPT = HEAD.replace('@TAB@', str(TAB)).replace('@W@', str(W)) + KIT + PART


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
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


# Each entry's size: the engine stacks the entries by it (the list keeps its entries' own heights). The brigades', the
# units under it and what it carries are as high as their rows; theirs is the most they may have.
SIZES = {
    'parent': (W, 30), 'header': (W, 146), 'status': (W, 118), 'orders': (W, 54), 'objectives': (W, 42),
    'stance': (W, 38), 'stancerow': (W - 24, 30), 'power': (W, 44), 'desired': (W, 64), 'buttons': (W, 58),
    'brigades': (W, 36 + 60 * 60), 'brigade': (W, 60), 'children': (W, 36 + 80 * 60), 'child': (W, 60),
    'loaded': (W, 36 + 40 * 52), 'loadrow': (W, 52), 'combat': (W, 46), 'uprow': (240, 34),
    'reorg_l': (380, 50), 'reorg_r': (380, 50),
}

SCENES = [
    ('single_unitpanel', 'up_panel.tscn', 'panel', "A selected unit's panel"),
    ('sup_parent_unit_entry', 'up_parent.tscn', 'parent', 'A unit above the one selected'),
    ('unitpanel', 'up_header.tscn', 'header', "The unit panel's header"),
    ('sup_unit_status', 'up_status.tscn', 'status', "The unit's status"),
    ('sup_current_orders', 'up_orders.tscn', 'orders', "The unit's order"),
    ('sup_objectives', 'up_objectives.tscn', 'objectives', "A headquarters' objectives for the AI"),
    ('sup_unit_stance', 'up_stance.tscn', 'stance', "One of an AI headquarters' stances"),
    ('sup_stance_change', 'up_stancerow.tscn', 'stancerow', 'A stance it may be given'),
    ('sup_power_ratios', 'up_power.tscn', 'power', "An AI headquarters' power against the enemy's"),
    ('sup_desired_assets', 'up_desired.tscn', 'desired', 'What an AI headquarters asks for'),
    ('sup_buttons_window', 'up_buttons.tscn', 'buttons', "The unit's keys"),
    ('sup_subunits', 'up_brigades.tscn', 'brigades', "The unit's brigades"),
    ('subunit_entry', 'up_brigade.tscn', 'brigade', 'A brigade'),
    ('sup_children', 'up_children.tscn', 'children', 'The units under it'),
    ('childunit_entry', 'up_child.tscn', 'child', 'A unit under it'),
    ('sup_loaded', 'up_loaded.tscn', 'loaded', 'What a fleet or an air unit carries'),
    ('loadedunit_entry', 'up_loadrow.tscn', 'loadrow', 'A unit carried'),
    ('combat_entry', 'up_combat.tscn', 'combat', 'A battle the unit is in'),
    ('single_unitpanel/select_upgrade_window', 'up_upgrade.tscn', 'upgrade', 'What a brigade may be upgraded to'),
    ('select_upgrade_entry', 'up_uprow.tscn', 'uprow', 'A type a brigade may become'),
    ('single_unitpanel/sup_stance_change_window', 'up_stancewin.tscn', 'stancewin', 'The stances an AI may be given'),
    ('multi_unitpanel', 'up_multi.tscn', 'multi', 'The panel of several selected units'),
    ('multi_unitpanel/upgrades_window', 'up_mupgrade.tscn', 'mupgrade', "What the selection's brigades may become"),
    ('reorg_window', 'up_reorg.tscn', 'reorg', 'Two units reorganised: their brigades side by side'),
    ('reorg_entry', 'up_reorg_l.tscn', 'reorg_l', "A brigade of the left unit"),
    ('reorg_entry_right', 'up_reorg_r.tscn', 'reorg_r', "A brigade of the right unit"),
]


def bodies():
    b = {}
    b['panel'] = plate('Panel') + gd_list('list', 'Vector2(470, 1200)') + gd_bare('oob_button') + gd_shown(
        'select_upgrade_window') + gd_shown('sup_stance_change_window')
    b['parent'] = gd_bare('unit')
    b['header'] = (gd_bare('unitpanel_bg') + gd_shown('leader_photo') + gd_bare('leader_button')
                   + gd_shown('counter_type') + gd_shown('counter_size') + gd_bare('leader_types')
                   + gd_shown('exp_force') + gd_shown('unit_activity')
                   + ''.join(gd_bare(n) for n in ['unitleader', 'unitstrength', 'org_bar', 'str_bar'])
                   + gd_shown('unitname', {'openhoi_picture': 'false'})
                   + gd_bare('only_unit_from_selection_button') + gd_bare('remove_unit_from_selection_button'))
    b['status'] = (gd_bare('unit_location_button')
                   + ''.join(gd_bare(n) for n in ['unitlocation', 'unitattrition', 'speed', 'unitbase', 'unit_weight',
                                                  'supply_status', 'fuel_status'])
                   + ''.join(gd_shown(n) for n in ['unit_cw_strip', 'unitstatus_combinedarms', 'unitstatus_moving',
                                                   'unitstatus_delay', 'unitstatus_nuke', 'unitstatus_dugin',
                                                   'unitstatus_distance']))
    b['orders'] = gd_bare('orders') + gd_bare('cancel_order_button')
    b['objectives'] = (gd_shown('tac_aggro_bg') + gd_shown('tac_aggro_slider_bg') + gd_shown('aggression_slider')
                       + gd_bare('objectives') + gd_bare('automate_checkbox') + gd_bare('aggression_checkbox')
                       + gd_bare('reorg_hq_checkbox'))
    b['stance'] = gd_bare('stance')
    b['stancerow'] = gd_bare('stance')
    b['power'] = ''.join(gd_bare(n) for n in ['our_power_value', 'enemy_power_value', 'our_power_text',
                                              'enemy_power_text'])
    b['desired'] = gd_bare('desired')
    b['buttons'] = ''.join(gd_bare(n) for n in ['attach_button', 'detach_button', 'create_corps', 'create_army',
                                                'create_armygroup', 'create_theatre', 'edit_theatre', 'prio_checkbox',
                                                'reinf_checkbox', 'upgrade_checkbox', 'load_button', 'unload_button',
                                                'load_plane_button', 'unload_plane_button', 'disbandbutton',
                                                'newunitbutton'])
    b['brigades'] = (gd_bare('bg_label_brigade', {'openhoi_size': f'Vector2({W}, 36)'}) + gd_bare('header')
                     + gd_bare('positioning') + gd_list('list', f'Vector2({W}, 400)'))
    b['brigade'] = (gd_bare('select') + gd_shown('counter_type') + gd_shown('counter_size') + gd_shown('unit_pride_star')
                    + ''.join(gd_bare(n) for n in ['subunit_name', 'subunit_amount', 'subunit_level', 'subunit_type',
                                                   'org_bar', 'str_bar'])
                    + gd_shown('unit_cw_strip') + gd_shown('unit_experience') + gd_shown('unitstatus_reserve')
                    + gd_bare('upgrade_button'))
    b['children'] = (gd_bare('children_label_bg', {'openhoi_size': f'Vector2({W}, 36)'}) + gd_bare('header')
                     + gd_bare('str') + gd_list('list', f'Vector2({W}, 540)') + gd_bare('select_all_childunits'))
    b['child'] = (gd_bare('select') + gd_shown('counter_type') + gd_shown('counter_size') + gd_shown('unit_pride_star')
                  + ''.join(gd_bare(n) for n in ['name', 'str', 'order', 'objective', 'org_bar', 'str_bar']))
    b['loaded'] = (gd_bare('bg_loadedunits', {'openhoi_size': f'Vector2({W}, 36)'}) + gd_bare('header')
                   + gd_list('list', f'Vector2({W}, 260)') + gd_bare('select_land') + gd_bare('select_air'))
    b['loadrow'] = (gd_bare('select') + gd_shown('counter_type') + gd_shown('counter_size')
                    + ''.join(gd_bare(n) for n in ['name', 'order', 'objective', 'org_bar', 'str_bar']))
    b['combat'] = gd_bare('select') + gd_bare('desc') + gd_shown('attacker_flag') + gd_shown('defender_flag') + gd_bare(
        'progress')
    b['upgrade'] = gd_list('list', 'Vector2(240, 300)')
    b['uprow'] = gd_bare('target')
    b['stancewin'] = gd_list('list', f'Vector2({W - 24}, 160)')
    b['multi'] = (plate('Panel') + gd_bare('desc') + gd_bare('close_multiunit')
                  + ''.join(gd_bare(n) for n in ['upgrade_all', 'prio_checkbox', 'reinf_checkbox', 'upgrade_checkbox',
                                                 'detach_multiunit', 'highercomm_multiunit', 'unmount_multiunit',
                                                 'load_on_air_multiunit', 'load_multiunit', 'reorganizebutton',
                                                 'mergebutton', 'disband_multiunit'])
                  + gd_shown('upgrades_window'))
    b['mupgrade'] = gd_list('list', 'Vector2(240, 300)')
    b['reorg'] = (plate('Panel') + ''.join(gd_bare(n) for n in ['reorg_label', 'positioning_left', 'positioning_right',
                                                               'ships_ratio_left', 'ships_ratio_right', 'unitname_1',
                                                               'unitname_2', 'closebutton'])
                  + gd_list('left_list', 'Vector2(380, 500)') + gd_list('right_list', 'Vector2(380, 500)'))
    row = (gd_shown('counter_type') + gd_shown('counter_size')
           + ''.join(gd_bare(n) for n in ['subunit_name', 'subunit_type', 'subunit_level', 'subunit_strength',
                                          'org_bar', 'str_bar', 'transferbutton']))
    b['reorg_l'] = row
    b['reorg_r'] = row
    return b


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    size = SIZES.get(kind)
    meta = f'metadata/openhoi_size = Vector2({size[0]}, {size[1]})' if size else ''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_up"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_up")
{meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


WORDS = [
    ('OPENHOI_UP_KIND_0', 'Division'), ('OPENHOI_UP_KIND_1', 'Corps'), ('OPENHOI_UP_KIND_2', 'Army'),
    ('OPENHOI_UP_KIND_3', 'Army group'), ('OPENHOI_UP_KIND_4', 'Theatre'), ('OPENHOI_UP_KIND_5', 'Fleet'),
    ('OPENHOI_UP_KIND_6', 'Air'), ('OPENHOI_UP_ATTRITION', 'Attrition'), ('OPENHOI_UP_SPEED', 'Speed'),
    ('OPENHOI_UP_SUPPLIES', 'Supplies'), ('OPENHOI_UP_FUEL', 'Fuel'), ('OPENHOI_UP_WIDTH', 'Width'),
    ('OPENHOI_UP_WEIGHT', 'Weight'), ('OPENHOI_UP_ORDER', 'Order'), ('OPENHOI_UP_STRENGTH', 'Strength'),
    ('OPENHOI_UP_ORG', 'Organisation'), ('OPENHOI_UP_SELECT', 'Only'), ('OPENHOI_UP_SELECT_ALL', 'Select all'),
    ('OPENHOI_UP_LAND', 'Land'), ('OPENHOI_UP_AIR', 'Air'), ('OPENHOI_UP_OOB', 'OOB'), ('OPENHOI_UP_AI', 'AI'),
    ('OPENHOI_UP_REORG', 'Reorganise'), ('OPENHOI_UP_AGGRESSION', 'Aggression'),
    ('OPENHOI_UP_POWER_OURS', 'Our power'), ('OPENHOI_UP_POWER_THEIRS', 'Their power'),
    ('OPENHOI_UP_LEADER', 'Leader'), ('OPENHOI_UP_NO_LEADER', 'No leader'), ('OPENHOI_UP_CANCEL', 'Cancel'),
    ('OPENHOI_UP_LOCATION', 'Location'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/unitpanel.csv')
    lines = ["#The unit panel's own words for OpenHOI3 (interface/openhoi/scenes/up_*.tscn, "
             "make_unit_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def strip_motions(root):
    """The DDS-era block of window motions for the unit panel and the order of battle: the scenes move themselves."""
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    for name in ['single_unitpanel']:
        key = 'window = "%s"' % name
        if key not in raw:
            continue
        at = raw.index(key)
        start = raw.rindex('window_motion', 0, at)
        line_start = raw.rindex('\n', 0, start) + 1
        depth = 0
        i = raw.index('{', start)
        while True:
            if raw[i] == '{':
                depth += 1
            elif raw[i] == '}':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        end = raw.index('\n', i) + 1
        raw = raw[:line_start] + raw[end:]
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
    begin = '# BEGIN unitpanel (make_unit_scenes.py)'
    end = '# END unitpanel'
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
