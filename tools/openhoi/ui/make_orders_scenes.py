"""The orders windows a right click on the map brings up for a selected unit, as scenes (2026-12-20):

  land    the province, its missions (Move, Support attack, Strategic redeployment) as keys the whole row wide, each
          with its sign, its words and the game's own description of it under them; when it is to start (the date),
          a synchronised arrival under Move, and whether it is day or night there then; Cancel and Accept
  naval   the province, its missions, the stance and the priority as steppers with their steps shown
  air     two columns: the missions; the area (four shapes as keys with their signs, range / angle / width as sliders,
          the second target's hint), stance and priority, the hours (day / night / both as one switch of three), the
          dates from and to, continuous, day or night there
  a row   a mission: its sign, its name, the game's description of it, chosen lit, one that cannot be given dimmed
  a date  year, month, day and hour, each in its column between its up and down keys

The cards stand beside the unit panel under the tabs (or where the player dragged one by its head), come up from below
and fade in, their rows after them; Accept presses the card down and lifts it off, Cancel drops it away.

Scenes written (interface/openhoi/scenes/):
  ord_land.tscn   land_unit_order     ord_naval.tscn  naval_unit_order    ord_air.tscn  air_unit_order
  ord_row.tscn    order_entry         ord_date.tscn   datewidget

Usage: python make_orders_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/orders.gui or interface/datewidget.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_orders_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from
# how each stands (window.StateOf).

const KIND := '@KIND@'
const TOPG := 104.0       # a card's top on the screen, under the tabs
const HEAD_H := 92.0      # a card's head
const RW := 420.0         # a mission's row
const RH := 50.0
const DW := 200.0         # a date
const DH := 84.0
const FOOT_H := 70.0
# The game's names of the missions, by which a row knows its sign and its description (<name>_DESC).
const ORDER_KEYS := ['MOVE_ORDER', 'SUPPORT_ATTACK', 'ORDER_STRATEGIC_REDEPLOYMENT', 'ORDER_REBASE', 'ORDER_AIR_REBASE',
	'ORDER_RESERVE', 'ORDER_PATROL', 'ORDER_INTERCEPT', 'ORDER_SORTIE', 'ORDER_CONVOY_ESCORT', 'ORDER_CONVOY_RAID',
	'ORDER_TRANSPORT', 'ORDER_INVADE', 'AIRSUP', 'INTERCEPT', 'STRAT_BOMB', 'LOG_BOMB', 'AIRFIELD_BOMB', 'INSTALLATION_BOMB',
	'GROUNDATTACK_BOMB', 'INTERDICT_BOMB', 'PORTSTRIKE_BOMB', 'NAVALSTRIKE_BOMB', 'ORDER_AIR_CONVOY_RAID', 'CAG_DUTY',
	'PARADROP_MISSION', 'NUKE_MISSION', 'REBASE_TO_CAG_MISSION', 'TRANS_SUP_MISSION', 'ORDER_AIR_RESERVE']
const STANCES := ['STAN_AGRESSIVE', 'STAN_DEFENSIVE', 'STAN_PASSIVE']
const SHAPES := ['point_target_button', 'region_target_button', 'cone_target_button', 'circle_target_button']
const SLIDERS := ['range', 'angle', 'width']
const WORDS := ['OPENHOI_ORD_KICK_LAND', 'OPENHOI_ORD_KICK_NAVAL', 'OPENHOI_ORD_KICK_AIR', 'OPENHOI_ORD_MISSION',
	'OPENHOI_ORD_WHEN', 'OPENHOI_ORD_COMMAND', 'OPENHOI_ORD_AREA', 'OPENHOI_ORD_TIME', 'OPENHOI_ORD_FROM', 'OPENHOI_ORD_TO',
	'OPENHOI_ORD_CANNOT', 'OPENHOI_ORD_YEAR', 'OPENHOI_ORD_MONTH', 'OPENHOI_ORD_DAY', 'OPENHOI_ORD_HOUR',
	'OPENHOI_ORD_POINT', 'OPENHOI_ORD_REGION', 'OPENHOI_ORD_CONE', 'OPENHOI_ORD_CIRCLE', 'OPENHOI_ORD_HOURS',
	'OPENHOI_ORD_DRAG']

var lit_names := []
var last_sig := ''
var sig_wait := 0.0
var come := 0.0
var motion: Tween
var going := false
var accepted := false
var press := 0.0           # Accept pressing the card down as it goes
var any_lit := false
var off := Vector2.ZERO    # where the scene stands in its window: the window keeps the file's place, the scene moves
var dragging := false
var row_key := ''          # a row: the game's name of its mission, found once
var row_over := 0.0
var land_row := -1         # a row: whether it is in the land window (-1 not looked yet)
var names := {}            # the missions' names as the game words them, to their keys
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, WORDS)
	# The window keeps its file's place and box; the card is drawn elsewhere, so the window takes no click itself.
	if KIND in ['land', 'naval', 'air']:
		window.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _ready():
	_collect(self)
	match KIND:
		'land': lit_names = ['cancel', 'accept', 'sync_checkbox']
		'naval': lit_names = ['cancel', 'accept', 'decrease_stance_button', 'increase_stance_button',
			'decrease_priority_button', 'increase_priority_button']
		'air': lit_names = ['cancel', 'accept', 'decrease_stance_button', 'increase_stance_button',
			'decrease_priority_button', 'increase_priority_button', 'day_checkbox', 'night_checkbox', 'both_checkbox',
			'continous_checkbox'] + SHAPES + ['range_slider', 'angle_slider', 'width_slider']
		'date': lit_names = ['year_up', 'year_down', 'month_up', 'month_down', 'day_up', 'day_down', 'hour_up', 'hour_down']
	if KIND in ['land', 'naval', 'air']:
		var a = el.get('accept')
		if a != null:
			a.gui_input.connect(_accept_input.bind(a))
		var c = get_node_or_null('Catch')
		if c != null:
			c.gui_input.connect(_drag_input)
	if KIND == 'row':
		# What lies over the row's box hands its press on: the whole row ticks the mission.
		for n in ['name']:
			var e = el.get(n)
			if e != null:
				e.gui_input.connect(_pass_press)
		var f = get_node_or_null('Face')
		if f != null:
			f.gui_input.connect(_pass_press)

func _pass_press(ev):
	var key = el.get('checkbox')
	if key != null and ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		key.Click(ev)
		accept_event()

# A release counts only on the key, as the key's own press does: let go elsewhere and nothing was pressed.
func _accept_input(ev, a: Control):
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and not ev.pressed and not _st('accept').get('disabled', true):
		if Rect2(Vector2.ZERO, a.size).has_point(ev.position):
			accepted = true

# The card is dragged by its head, and the next one comes up where it was left.
func _drag_input(ev):
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		if ev.pressed and get_local_mouse_position().y < HEAD_H:
			dragging = true
			accept_event()
		elif not ev.pressed and dragging:
			dragging = false
			accept_event()
	elif ev is InputEventMouseMotion and dragging:
		var at: Vector2 = _home() + ev.relative
		var view := get_viewport_rect().size
		var ext := _extent()
		at.x = clampf(at.x, 0.0, maxf(0.0, view.x - ext.x))
		at.y = clampf(at.y, 40.0, maxf(40.0, view.y - ext.y))
		Engine.set_meta('bi_ord_at', at)
		accept_event()

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: a card up from below and faded in, its rows after it; a row faded in by its place in the list.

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
	if window == null or not is_visible_in_tree() or not window.visible:
		return
	if KIND == 'row':
		modulate.a = 0.0
		var t := create_tween()
		t.tween_interval(0.07 + 0.035 * clampf(_list_index(), 0.0, 12.0))
		t.tween_property(self, 'modulate:a', 1.0, 0.16)
		return
	if KIND == 'date':
		return
	if motion != null:
		motion.kill()
	going = false
	accepted = false
	press = 0.0
	come = 1.0
	_apply_come()
	motion = create_tween()
	motion.tween_property(self, 'come', 0.0, 0.26).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func _list_index() -> float:
	var p := get_parent()
	if p == null:
		return 0.0
	var w := p.get_parent()
	if w is Control:
		return (w as Control).position.y / RH
	return 0.0

func openhoi_going() -> float:
	if not KIND in ['land', 'naval', 'air']:
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	if accepted:
		# Accepted: the card pressed down like a stamp, then lifted off.
		motion.tween_property(self, 'press', 1.0, 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		motion.tween_property(self, 'come', -1.0, 0.17).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		return 0.25
	motion.tween_property(self, 'come', 1.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	return 0.17

func _home() -> Vector2:
	if Engine.has_meta('bi_ord_at'):
		return Engine.get_meta('bi_ord_at')
	var right: float = _unit_right(500.0)
	return Vector2(right + 12.0, TOPG)

func _apply_come():
	if not KIND in ['land', 'naval', 'air'] or window == null:
		return
	var g: Vector2 = window.global_position
	var view := get_viewport_rect().size
	var home := _home()
	var ext := _extent()
	home.x = clampf(home.x, 0.0, maxf(0.0, view.x - ext.x))
	home.y = clampf(home.y, 40.0, maxf(40.0, view.y - ext.y))
	off = home - g
	pivot_offset = ext / 2.0
	var k := 1.0 - 0.018 * press
	scale = Vector2(k, k)
	position = off + Vector2(0, 26.0 * come)
	modulate.a = 1.0 - absf(come)

# ---------------------------------------------------------------------------------------------------------------------
# Every frame.

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	_apply_come()
	if laid < 12:
		laid += 1
		_lay_out()
	var moved := _lights(delta)
	if KIND == 'row':
		var to := 1.0 if _mouse_in(Rect2(0, 0, RW, RH - 4.0)) and not _st('checkbox').get('disabled', false) else 0.0
		var nv := to if absf(to - row_over) < 0.003 else row_over + (to - row_over) * minf(1.0, delta * 12.0)
		if nv != row_over:
			row_over = nv
			moved = true
	sig_wait -= delta
	if not moved and sig_wait > 0.0 and last_sig != '':
		return
	sig_wait = 0.15
	var sig := _sig()
	if moved or sig != last_sig:
		if sig != last_sig:
			_lay_out()
		last_sig = sig
		queue_redraw()

func _mouse_in(r: Rect2) -> bool:
	var m: Vector2 = get_global_transform_with_canvas().affine_inverse() * get_viewport().get_mouse_position()
	return r.has_point(m)

func _near() -> bool:
	return _mouse_in(Rect2(Vector2(-8, -8), _extent() + Vector2(16, 16)))

func _extent() -> Vector2:
	match KIND:
		'land': return Vector2(470, 700)
		'naval': return Vector2(470, 836)
		'air': return Vector2(914, 858)
		'row': return Vector2(RW, RH)
		'date': return Vector2(DW, DH)
	return size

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
		if s.get('disabled', false):
			held += 2 << (i * 2)
	return held

func _sig() -> String:
	match KIND:
		'land':
			return '%s|%s|%s|%s|%s|%d|%s' % [_txt('title'), _st('sync_checkbox').get('shown', false),
				_st('sync_checkbox').get('checked', false), _txt('daytime_title'), _txt('daytime_icondesc'), _held(),
				_st('orders_list').get('value', 0.0)]
		'naval':
			return '%s|%s|%s|%d|%s' % [_txt('title'), _txt('stance_value'), _txt('priority_value'), _held(),
				_st('orders_list').get('value', 0.0)]
		'air':
			var shapes := ''
			for n in SHAPES:
				shapes += str(_st(n).get('frame', 0))
			var sl := ''
			for n in SLIDERS:
				sl += '%.3f%s,' % [_st(n + '_slider').get('value', 0.0), _txt(n + '_value')]
			return '%s|%s|%s|%s|%s|%d|%s%s%s%s|%s|%s' % [_txt('title'), _txt('stance_value'), _txt('priority_value'), shapes, sl,
				_held(), _st('day_checkbox').get('checked', false), _st('night_checkbox').get('checked', false),
				_st('both_checkbox').get('checked', false), _st('continous_checkbox').get('checked', false),
				_txt('second_target') + _txt('daytime_icondesc'), _st('orders_list').get('value', 0.0)]
		'row':
			return '%s|%s|%s|%s' % [_txt('name'), _st('checkbox').get('checked', false), _st('checkbox').get('disabled', false),
				_st('checkbox').get('held', false)]
		'date':
			return '%s|%d' % [_txt('date'), _held()]
	return ''

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _card_plate(r: Rect2):
	if not plates.has('Panel'):
		return
	var p: ColorRect = plates['Panel']
	var sh := 22.0
	p.position = r.position - Vector2(sh, sh)
	p.size = r.size + Vector2(sh, sh) * 2.0
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.material.set_shader_parameter('size', p.size)
	p.material.set_shader_parameter('open', Vector4(1, 1, 1, 1))
	p.material.set_shader_parameter('shadow', sh)
	p.material.set_shader_parameter('cut', 24.0)
	p.material.set_shader_parameter('corner', 1.0)
	var c = get_node_or_null('Catch')
	if c != null:
		c.position = r.position
		c.size = r.size

func _list_at(at: Vector2, rows: int):
	var list = el.get('orders_list')
	if list != null:
		_put(list, at)
		list.Resize(Vector2(RW + 14.0, rows * RH + 10.0))

func _foot(w: float, h: float):
	var y := h - FOOT_H + 14.0
	_put(el.get('cancel'), Vector2(18, y), Vector2(150, 44))
	_put(el.get('accept'), Vector2(w - 18.0 - 220.0, y), Vector2(220, 44))

# A stepper's keys either side of its value: in a box from x, at y, w wide.
func _stepper(dec: String, inc: String, x: float, y: float, w: float):
	_put(el.get(dec), Vector2(x, y), Vector2(46, 46))
	_put(el.get(inc), Vector2(x + w - 46.0, y), Vector2(46, 46))

func _lay_out():
	match KIND:
		'land':
			var e := _extent()
			_card_plate(Rect2(Vector2.ZERO, e))
			_list_at(Vector2(22, 148), 3)
			var d = get_node_or_null('land_mission_timewidget_start')
			if d != null:
				# The one date, larger: the land window has room for it.
				d.scale = Vector2(1.5, 1.5)
				d.position = Vector2((e.x - DW * 1.5) / 2.0, 388)
			_put(el.get('sync_checkbox'), Vector2(22, 528), Vector2(e.x - 44.0, 34))
			_foot(e.x, e.y)
		'naval':
			var e := _extent()
			_card_plate(Rect2(Vector2.ZERO, e))
			_list_at(Vector2(22, 148), 9)
			var y := 668.0
			_stepper('decrease_stance_button', 'increase_stance_button', 22, y, 206)
			_stepper('decrease_priority_button', 'increase_priority_button', 242, y, 206)
			_foot(e.x, e.y)
		'air':
			var e := _extent()
			_card_plate(Rect2(Vector2.ZERO, e))
			_list_at(Vector2(22, 148), 11)
			var x := 474.0
			var cw := e.x - 22.0 - x
			for i in range(SHAPES.size()):
				_put(el.get(SHAPES[i]), Vector2(x + 8.0 + i * (cw - 16.0) / 4.0, 148), Vector2((cw - 16.0) / 4.0 - 8.0, 58))
			for i in range(SLIDERS.size()):
				_put(el.get(SLIDERS[i] + '_slider'), Vector2(x + 150.0, 228.0 + i * 42.0), Vector2(cw - 166.0, 24))
			_stepper('decrease_stance_button', 'increase_stance_button', x + 8.0, 450, (cw - 24.0) / 2.0)
			_stepper('decrease_priority_button', 'increase_priority_button', x + 16.0 + (cw - 24.0) / 2.0, 450, (cw - 24.0) / 2.0)
			var third := (cw - 16.0) / 3.0
			_put(el.get('day_checkbox'), Vector2(x + 8.0, 572), Vector2(third - 6.0, 36))
			_put(el.get('night_checkbox'), Vector2(x + 8.0 + third, 572), Vector2(third - 6.0, 36))
			_put(el.get('both_checkbox'), Vector2(x + 8.0 + third * 2.0, 572), Vector2(third - 6.0, 36))
			var s = get_node_or_null('mission_timewidget_start')
			if s != null:
				s.position = Vector2(x + 4.0, 666)
			var t = get_node_or_null('mission_timewidget_stop')
			if t != null:
				t.position = Vector2(x + cw - DW - 4.0, 666)
			_put(el.get('continous_checkbox'), Vector2(x + 8.0, 614), Vector2(cw - 16.0, 26))
			_foot(e.x, e.y)
		'row':
			_put(el.get('checkbox'), Vector2(0, 0), Vector2(RW, RH - 4.0))
			_put(el.get('name'), Vector2(0, 0), Vector2(RW, RH - 4.0))
			if land_row < 0:
				land_row = 1 if _in_land() else 0
				_row_identity()
			var f = get_node_or_null('Face')
			if f != null:
				f.position = Vector2.ZERO
				f.size = Vector2(RW, RH - 4.0)
				# The land window's rows say nothing in the game: their description is the scene's tooltip, over the row.
				f.mouse_filter = Control.MOUSE_FILTER_STOP if land_row == 1 else Control.MOUSE_FILTER_IGNORE
				var n = el.get('name')
				if n != null:
					n.mouse_filter = Control.MOUSE_FILTER_IGNORE if land_row == 1 else Control.MOUSE_FILTER_STOP
		'date':
			for i in range(4):
				var part: String = ['year', 'month', 'day', 'hour'][i]
				var x := i * DW / 4.0 + 2.0
				_put(el.get(part + '_up'), Vector2(x, 0), Vector2(DW / 4.0 - 4.0, 24))
				_put(el.get(part + '_down'), Vector2(x, DH - 24.0), Vector2(DW / 4.0 - 4.0, 24))

func _in_land() -> bool:
	var n: Node = get_parent()
	while n != null:
		if String(n.name) == 'land_unit_order':
			return true
		if String(n.name) in ['naval_unit_order', 'air_unit_order']:
			return false
		n = n.get_parent()
	return false

# The row's mission found by its name as the game words it: its sign and its description.
func _row_identity():
	var keeper: Node = (Engine.get_main_loop() as SceneTree).root
	if keeper.has_meta('bi_ord_names'):
		names = keeper.get_meta('bi_ord_names')
	else:
		for k in ORDER_KEYS:
			names[window.Localise(k)] = k
		keeper.set_meta('bi_ord_names', names)
	row_key = names.get(_txt('name'), '')
	var f = get_node_or_null('Face')
	if f != null and land_row == 1:
		f.set_meta('openhoi_tooltip', _desc())

func _desc() -> String:
	if row_key == '':
		return ''
	var d: String = window.Localise(row_key + '_DESC')
	return '' if d == row_key + '_DESC' else d

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'land': _draw_land()
		'naval': _draw_naval()
		'air': _draw_air()
		'row': _draw_row()
		'date': _draw_date()

# The card's head: what it orders, the province in stencil, a grip of three lines where it is dragged.
func _head(kick: String, w: float):
	draw_rect(Rect2(18, 22, 3, 22), RED)
	_text(mono, kick.to_upper(), Vector2(30, 34), 11, DIM, 3.0)
	var title := _txt('title').to_upper()
	_text(stencil, title, Vector2(28, 74), _fit(stencil, title, w - 120.0, 32, 16, 1.4), WHITE, 1.4)
	for i in range(3):
		draw_rect(Rect2(w - 46.0, 30.0 + i * 6.0, 20.0, 2.0), Color(1, 1, 1, 0.12))
	draw_line(Vector2(18, HEAD_H), Vector2(w - 18.0, HEAD_H), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(18, HEAD_H), Vector2(74, HEAD_H), RED, 1.0)

# Cancel as a key of iron, Accept as a plate of red iron: dark where nothing can yet be given.
func _draw_foot(w: float, h: float):
	draw_line(Vector2(18, h - FOOT_H), Vector2(w - 18.0, h - FOOT_H), Color(1, 1, 1, 0.06), 1.0)
	_key_for('cancel', '', false, 14)
	var r := _r('accept')
	if r.size.x <= 0.0:
		return
	var s := _st('accept')
	var t: float = light.get('accept', 0.0)
	var dis: bool = s.get('disabled', false)
	var lift := 0.0 if dis else 2.0 * t - (1.5 if s.get('held', false) else 0.0)
	var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
	draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 3.0 + lift), k.size), 7.0), Color(0, 0, 0, 0.45))
	if not dis:
		draw_rect(Rect2(k.position.x + 12.0, k.end.y + 3.0 + lift, k.size.x - 24.0, 8.0), Color(LIT, 0.16 * t))
	var fill := Color(0.07, 0.07, 0.078, 0.95) if dis else Color(0.44, 0.052, 0.038, 0.98).lerp(Color(0.68, 0.09, 0.062, 1.0), t + 0.6 * press)
	draw_colored_polygon(_cut(k, 7.0), fill)
	draw_rect(Rect2(k.position, Vector2(k.size.x - 7.0, 1.0)), Color(1, 1, 1, 0.05) if dis else Color(1.0, 0.55, 0.45, 0.3 + 0.4 * t))
	var word := _plain(s.get('text', '')).to_upper()
	var px := _fit(stencil, word, k.size.x - 30.0, 24, 13, 3.0)
	_text(stencil, word, Vector2(k.get_center().x, k.get_center().y + px * 0.37), px, OFF if dis else WHITE, 3.0, 1)

# Day or night there at the hour: a sun or a moon and the game's words.
func _daytime(at: Vector2, room: float):
	var desc := _txt('daytime_icondesc')
	if desc == '':
		return
	var night: bool = desc == window.Localise('ORDER_NIGHT')
	var c := at + Vector2(12, -6)
	if night:
		draw_circle(c, 9.0, Color(0.72, 0.78, 0.9))
		draw_circle(c + Vector2(4.5, -3.0), 8.0, Color(0.05, 0.052, 0.06))
	else:
		draw_circle(c, 6.5, MID)
		for i in range(8):
			var a := i * PI / 4.0
			draw_line(c + Vector2(cos(a), sin(a)) * 9.0, c + Vector2(cos(a), sin(a)) * 12.5, MID, 2.0)
	var line := _txt('daytime_title') + ' ' + desc
	_text(text_font, _clip(text_font, line, room - 34.0, 17), at + Vector2(32, 0), 17, REST)

# A stepper: its label, its value large between its keys, its steps as pips under it.
func _draw_stepper(label: String, value: String, dec: String, inc: String, step: int, steps: int, x: float, y: float, w: float):
	_text(mono, label.to_upper(), Vector2(x + w / 2.0, y - 10.0), 11, DIM, 2.5, 1)
	for n in [dec, inc]:
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		_key(r, '', t, _st(n).get('disabled', false), _st(n).get('held', false))
		_chevron(r.get_center() - Vector2(0, 1.5 * t), -1.0 if n == dec else 1.0, REST.lerp(WHITE, t), 2.5)
	_recess(Rect2(x + 52.0, y, w - 104.0, 46), 5.0, 0.9)
	var v := value.to_upper()
	_text(stencil, v, Vector2(x + w / 2.0, y + 31.0), _fit(stencil, v, w - 120.0, 22, 12, 1.5), WHITE, 1.5, 1)
	if steps > 1:
		var pw := 14.0
		var x0 := x + w / 2.0 - (steps * pw + (steps - 1) * 4.0) / 2.0
		for i in range(steps):
			draw_rect(Rect2(x0 + i * (pw + 4.0), y + 54.0, pw, 3.0), LIT if i == step else Color(1, 1, 1, 0.1))

func _stance_step() -> int:
	var v := _txt('stance_value')
	for i in range(STANCES.size()):
		if v == window.Localise(STANCES[i]):
			return i
	return -1

func _draw_land():
	var e := _extent()
	_head(words['OPENHOI_ORD_KICK_LAND'], e.x)
	_section(Rect2(12, 100, e.x - 24.0, 236), '01', words['OPENHOI_ORD_MISSION'])
	_rail('orders_list')
	_section(Rect2(12, 344, e.x - 24.0, 276), '02', words['OPENHOI_ORD_WHEN'])
	# The synchronised arrival, under Move only: a switch the row wide.
	var sr := _r('sync_checkbox')
	if sr.size.x > 0.0:
		var t: float = light.get('sync_checkbox', 0.0)
		_strip(sr, t)
		var on: bool = _st('sync_checkbox').get('checked', false)
		var track := Rect2(sr.position.x + 8.0, sr.position.y + 8.0, 40.0, 18.0)
		draw_colored_polygon(_cut(track, 4.0), Color(0.012, 0.012, 0.016, 0.95).lerp(Color(0.2, 0.05, 0.04, 0.95), 1.0 if on else 0.0))
		var knob := Rect2(track.position.x + (22.0 if on else 2.0), track.position.y + 2.0, 16.0, 14.0)
		draw_colored_polygon(_cut(knob, 3.0), (LIT if on else Color(0.3, 0.3, 0.33)).lerp(WHITE, t * 0.3))
		_text(text_font, _txt('sync_title'), Vector2(sr.position.x + 60.0, sr.position.y + 23.0), 17, (WHITE if on else REST).lerp(WHITE, t))
	_daytime(Vector2(28, 600), e.x - 56.0)
	_draw_foot(e.x, e.y)

func _draw_naval():
	var e := _extent()
	_head(words['OPENHOI_ORD_KICK_NAVAL'], e.x)
	_section(Rect2(12, 100, e.x - 24.0, 506), '01', words['OPENHOI_ORD_MISSION'])
	_rail('orders_list')
	_section(Rect2(12, 614, e.x - 24.0, 140), '02', words['OPENHOI_ORD_COMMAND'], '', 1.0)
	_draw_stepper(_txt('stance_label'), _txt('stance_value'), 'decrease_stance_button', 'increase_stance_button',
		_stance_step(), 3, 22, 668, 206)
	_draw_stepper(_txt('priority_label'), _txt('priority_value'), 'decrease_priority_button', 'increase_priority_button',
		int(_txt('priority_value')), 5, 242, 668, 206)
	_draw_foot(e.x, e.y)

# A sign for an area's shape.
func _shape_sign(n: String, c: Vector2, col: Color):
	match n:
		'point_target_button':
			draw_arc(c, 10.0, 0, TAU, 24, col, 2.0)
			draw_circle(c, 3.0, col)
		'region_target_button':
			var pts := PackedVector2Array()
			for i in range(7):
				var a := i * TAU / 6.0
				pts.append(c + Vector2(cos(a), sin(a)) * Vector2(15, 11))
			draw_polyline(pts, col, 2.0)
			draw_circle(c, 2.5, col)
		'cone_target_button':
			draw_polyline(PackedVector2Array([c + Vector2(-14, 8), c + Vector2(13, -10), c + Vector2(15, 4), c + Vector2(-14, 8)]), col, 2.0)
			draw_circle(c + Vector2(-14, 8), 3.0, col)
		'circle_target_button':
			draw_arc(c, 13.0, 0, TAU, 32, col, 2.0)
			draw_line(c, c + Vector2(13, 0), col, 1.5)
			draw_circle(c, 2.5, col)

# A slider of iron: its track, its fill to the knob, its ticks, its knob; dark when the shape takes no such figure.
func _slider(n: String):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var s := _st(n)
	var t: float = light.get(n, 0.0)
	var dis: bool = s.get('disabled', false)
	var v: float = s.get('value', 0.0)
	var cy := r.get_center().y
	var x0 := r.position.x + 6.0
	var x1 := r.end.x - 6.0
	var xv := lerpf(x0, x1, v)
	draw_rect(Rect2(x0, cy - 3.0, x1 - x0, 6.0), Color(0.008, 0.008, 0.012, 0.95))
	if not dis:
		draw_rect(Rect2(x0, cy - 1.5, xv - x0, 3.0), RED.lerp(LIT, t))
	for i in range(11):
		var x := lerpf(x0, x1, i / 10.0)
		draw_line(Vector2(x, cy + 7.0), Vector2(x, cy + (11.0 if i % 5 == 0 else 9.0)), Color(1, 1, 1, 0.08 if dis or x > xv else 0.3), 1.0)
	if dis:
		return
	var lift := 2.0 * t + (1.0 if s.get('held', false) else 0.0)
	var k := Rect2(xv - 7.0, cy - 13.0 - lift, 14.0, 26.0)
	draw_rect(Rect2(k.position + Vector2(1, 3 + lift), k.size), Color(0, 0, 0, 0.5))
	draw_rect(k, Color(0.16, 0.16, 0.17).lerp(Color(0.28, 0.22, 0.2), t))
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.2 + 0.2 * t))
	draw_rect(Rect2(k.position.x, k.end.y - 2.0, k.size.x, 2.0), LIT)

func _draw_air():
	var e := _extent()
	_head(words['OPENHOI_ORD_KICK_AIR'], e.x)
	var x := 474.0
	var cw := e.x - 22.0 - x
	_section(Rect2(12, 100, 452, e.y - FOOT_H - 110.0), '01', words['OPENHOI_ORD_MISSION'])
	_rail('orders_list')
	# The area: its shapes, its figures, the second target's hint.
	_section(Rect2(x - 4.0, 100, cw + 14.0, 288), '02', words['OPENHOI_ORD_AREA'])
	var shape_words := ['OPENHOI_ORD_POINT', 'OPENHOI_ORD_REGION', 'OPENHOI_ORD_CONE', 'OPENHOI_ORD_CIRCLE']
	for i in range(SHAPES.size()):
		var n: String = SHAPES[i]
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var on: bool = int(_st(n).get('frame', 0)) == 2
		var t: float = light.get(n, 0.0)
		_key(r, '', t, false, _st(n).get('held', false), on)
		var col := (WHITE if on else REST).lerp(WHITE, t)
		_shape_sign(n, Vector2(r.get_center().x, r.position.y + 22.0 - 1.5 * t), col)
		_text(mono, words[shape_words[i]].to_upper(), Vector2(r.get_center().x, r.end.y - 9.0 - 1.5 * t), 10, LIT if on else DIM.lerp(WHITE, t), 1.5, 1)
	for i in range(SLIDERS.size()):
		var n: String = SLIDERS[i]
		var y := 228.0 + i * 42.0
		var dis: bool = _st(n + '_slider').get('disabled', false)
		_text(mono, _txt(n + '_label').to_upper(), Vector2(x + 8.0, y + 11.0), 11, OFF if dis else DIM, 2.0)
		_text(mono, _txt(n + '_value'), Vector2(x + 8.0, y + 30.0), 16, OFF if dis else WHITE, 0.0)
		_slider(n + '_slider')
	var hint := _txt('second_target')
	if hint != '':
		var lines := _wrap(text_font, hint, cw - 24.0, 14)
		for i in range(mini(lines.size(), 2)):
			_text(text_font, lines[i], Vector2(x + 8.0, 366.0 + i * 16.0), 14, DIM)
	# Stance and priority.
	_section(Rect2(x - 4.0, 396, cw + 14.0, 130), '03', words['OPENHOI_ORD_COMMAND'])
	var half := (cw - 24.0) / 2.0
	_draw_stepper(_txt('stance_label'), _txt('stance_value'), 'decrease_stance_button', 'increase_stance_button',
		_stance_step(), 3, x + 8.0, 450, half)
	_draw_stepper(_txt('priority_label'), _txt('priority_value'), 'decrease_priority_button', 'increase_priority_button',
		int(_txt('priority_value')), 5, x + 16.0 + half, 450, half)
	# The hours, one switch of three, and the dates.
	_section(Rect2(x - 4.0, 534, cw + 14.0, e.y - FOOT_H - 538.0), '04', words['OPENHOI_ORD_TIME'])
	var segs := ['day_checkbox', 'night_checkbox', 'both_checkbox']
	var titles := ['day_title', 'night_title', 'both_title']
	for i in range(3):
		var r := _r(segs[i])
		if r.size.x <= 0.0:
			continue
		var on: bool = _st(segs[i]).get('checked', false)
		var t: float = light.get(segs[i], 0.0)
		_key(r, _txt(titles[i]).to_upper(), t, false, _st(segs[i]).get('held', false), on, 13)
	var cont: bool = _st('continous_checkbox').get('checked', false)
	var cr := _r('continous_checkbox')
	if cr.size.x > 0.0:
		var t2: float = light.get('continous_checkbox', 0.0)
		_strip(cr, t2)
		var track := Rect2(cr.position.x + 6.0, cr.position.y + 4.0, 40.0, 18.0)
		draw_colored_polygon(_cut(track, 4.0), Color(0.012, 0.012, 0.016, 0.95).lerp(Color(0.2, 0.05, 0.04, 0.95), 1.0 if cont else 0.0))
		var knob := Rect2(track.position.x + (22.0 if cont else 2.0), track.position.y + 2.0, 16.0, 14.0)
		draw_colored_polygon(_cut(knob, 3.0), (LIT if cont else Color(0.3, 0.3, 0.33)).lerp(WHITE, t2 * 0.3))
		var cw2 := _txt('continous_title').to_upper()
		_text(mono, cw2, Vector2(track.end.x + 12.0, track.position.y + 14.0), 12, (WHITE if cont else REST).lerp(WHITE, t2), 1.5)
	_text(mono, _txt('from_label').to_upper(), Vector2(x + 8.0, 660), 11, OFF if cont else DIM, 2.5)
	_text(mono, _txt('to_label').to_upper(), Vector2(x + cw - DW - 4.0, 660), 11, OFF if cont else DIM, 2.5)
	_daytime(Vector2(x + 8.0, e.y - FOOT_H - 12.0), cw - 16.0)
	_draw_foot(e.x, e.y)

# A mission's sign, drawn: what it does at a glance.
func _sign(key: String, c: Vector2, col: Color):
	match key:
		'MOVE_ORDER', 'ORDER_REBASE', 'ORDER_AIR_REBASE', 'REBASE_TO_CAG_MISSION':
			draw_line(c + Vector2(-11, 0), c + Vector2(9, 0), col, 2.5)
			draw_polyline(PackedVector2Array([c + Vector2(3, -7), c + Vector2(11, 0), c + Vector2(3, 7)]), col, 2.5)
			if key != 'MOVE_ORDER':
				draw_rect(Rect2(c + Vector2(-12, 8), Vector2(24, 2)), col)
		'SUPPORT_ATTACK':
			draw_line(c + Vector2(-12, 0), c + Vector2(4, 0), col, 2.5)
			draw_polyline(PackedVector2Array([c + Vector2(-2, -6), c + Vector2(5, 0), c + Vector2(-2, 6)]), col, 2.5)
			draw_line(c + Vector2(10, -10), c + Vector2(10, 10), col, 3.0)
		'ORDER_STRATEGIC_REDEPLOYMENT':
			draw_line(c + Vector2(-12, -5), c + Vector2(12, -5), col, 1.5)
			draw_line(c + Vector2(-12, 5), c + Vector2(12, 5), col, 1.5)
			for i in range(5):
				draw_line(c + Vector2(-10 + i * 5, -8), c + Vector2(-10 + i * 5, 8), col, 1.5)
		'ORDER_RESERVE', 'ORDER_AIR_RESERVE':
			draw_rect(Rect2(c + Vector2(-7, -8), Vector2(4, 16)), col)
			draw_rect(Rect2(c + Vector2(3, -8), Vector2(4, 16)), col)
		'ORDER_PATROL':
			for i in range(8):
				var a := i * TAU / 8.0
				draw_arc(c, 10.0, a, a + TAU / 16.0, 4, col, 2.0)
			draw_circle(c, 2.5, col)
		'ORDER_INTERCEPT', 'INTERCEPT':
			draw_arc(c, 9.0, 0, TAU, 24, col, 2.0)
			for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
				draw_line(c + d * 5.0, c + d * 13.0, col, 2.0)
		'ORDER_SORTIE':
			draw_polyline(PackedVector2Array([c + Vector2(-6, -10), c + Vector2(-12, -10), c + Vector2(-12, 10), c + Vector2(-6, 10)]), col, 2.0)
			draw_line(c + Vector2(-6, 0), c + Vector2(10, 0), col, 2.5)
			draw_polyline(PackedVector2Array([c + Vector2(4, -6), c + Vector2(11, 0), c + Vector2(4, 6)]), col, 2.5)
		'ORDER_CONVOY_ESCORT', 'CAG_DUTY':
			draw_polyline(PackedVector2Array([c + Vector2(0, -11), c + Vector2(10, -6), c + Vector2(8, 5), c + Vector2(0, 11),
				c + Vector2(-8, 5), c + Vector2(-10, -6), c + Vector2(0, -11)]), col, 2.0)
		'ORDER_CONVOY_RAID', 'ORDER_AIR_CONVOY_RAID':
			for i in range(3):
				draw_rect(Rect2(c + Vector2(-12 + i * 9, 2), Vector2(6, 5)), col)
			draw_line(c + Vector2(-9, -10), c + Vector2(9, 0), col, 2.0)
			draw_line(c + Vector2(9, -10), c + Vector2(-9, 0), col, 2.0)
		'ORDER_TRANSPORT', 'TRANS_SUP_MISSION':
			draw_rect(Rect2(c + Vector2(-9, -6), Vector2(18, 14)), col, false, 2.0)
			draw_line(c + Vector2(-9, -1), c + Vector2(9, -1), col, 1.5)
		'ORDER_INVADE', 'PARADROP_MISSION':
			if key == 'PARADROP_MISSION':
				draw_arc(c + Vector2(0, -2), 11.0, PI, TAU, 16, col, 2.0)
				draw_line(c + Vector2(-11, -2), c + Vector2(0, 10), col, 1.5)
				draw_line(c + Vector2(11, -2), c + Vector2(0, 10), col, 1.5)
			else:
				draw_line(c + Vector2(-12, 8), c + Vector2(12, 8), col, 2.0)
				draw_line(c + Vector2(0, -11), c + Vector2(0, 4), col, 2.5)
				draw_polyline(PackedVector2Array([c + Vector2(-6, -2), c + Vector2(0, 5), c + Vector2(6, -2)]), col, 2.5)
		'AIRSUP':
			draw_polyline(PackedVector2Array([c + Vector2(-12, 2), c + Vector2(0, -8), c + Vector2(12, 2)]), col, 2.5)
			draw_polyline(PackedVector2Array([c + Vector2(-12, 10), c + Vector2(0, 0), c + Vector2(12, 10)]), col, 2.5)
		'NUKE_MISSION':
			draw_circle(c, 3.0, col)
			for i in range(3):
				var a := -PI / 2.0 + i * TAU / 3.0
				var pts := PackedVector2Array([c + Vector2(cos(a - 0.5), sin(a - 0.5)) * 5.0, c + Vector2(cos(a - 0.5), sin(a - 0.5)) * 12.0,
					c + Vector2(cos(a + 0.5), sin(a + 0.5)) * 12.0, c + Vector2(cos(a + 0.5), sin(a + 0.5)) * 5.0])
				draw_colored_polygon(pts, col)
		'':
			draw_circle(c, 3.0, col)
		_:
			# A strike: a bomb falling on its target, which the mission's name says.
			draw_line(c + Vector2(-12, 10), c + Vector2(12, 10), col, 2.0)
			draw_circle(c + Vector2(0, -3), 4.5, col)
			draw_polyline(PackedVector2Array([c + Vector2(-3, -9), c + Vector2(0, -13), c + Vector2(3, -9)]), col, 2.0)
			draw_line(c + Vector2(-4, 5), c + Vector2(-7, 7), col, 1.5)
			draw_line(c + Vector2(4, 5), c + Vector2(7, 7), col, 1.5)

func _draw_row():
	var s := _st('checkbox')
	var on: bool = s.get('checked', false)
	var cannot: bool = s.get('disabled', false)
	var t := row_over
	var r := Rect2(0, 0, RW, RH - 4.0)
	var base := Color(0.06, 0.062, 0.07, 0.9)
	if on:
		base = Color(0.19, 0.06, 0.05, 0.97)
	draw_colored_polygon(_cut(r, 7.0), base.lerp(Color(0.15, 0.09, 0.08, 0.96), t * (0.0 if on else 1.0)))
	draw_rect(Rect2(r.position, Vector2(r.size.x - 7.0, 1.0)), Color(1, 1, 1, 0.05 + 0.05 * t))
	draw_rect(Rect2(0, 6, 3, r.size.y - 12.0), LIT if on else Color(LIT, t) if not cannot else Color(1, 1, 1, 0.06))
	var sr := Rect2(10, 5, 36, 36)
	_recess(sr, 4.0, 0.9)
	var col := OFF if cannot else (WHITE if on else REST.lerp(WHITE, t))
	_sign(row_key, sr.get_center(), col if not on else LIT.lerp(WHITE, 0.25))
	var name := _txt('name')
	var desc := _desc()
	var room := RW - 64.0 - 40.0
	if desc != '':
		_text(text_font, _clip(text_font, name, room, 19), Vector2(58, 21), 19, col)
		_text(text_font, _clip(text_font, desc, room, 13), Vector2(58, 38), 13, OFF if cannot else DIM.lerp(REST, t))
	else:
		_text(text_font, _clip(text_font, name, room, 19), Vector2(58, 30), 19, col)
	# The chosen mission ticked at the right; one that cannot be given said so.
	var tick := Rect2(RW - 34.0, 13, 20, 20)
	if on:
		draw_colored_polygon(_cut(tick, 4.0), Color(LIT, 0.95))
		draw_polyline(PackedVector2Array([tick.position + Vector2(4, 10), tick.position + Vector2(8, 15), tick.position + Vector2(16, 5)]), WHITE, 2.5)
	elif cannot:
		draw_line(tick.position + Vector2(4, 4), tick.end - Vector2(4, 4), Color(1, 1, 1, 0.14), 2.0)
		draw_line(Vector2(tick.position.x + 4, tick.end.y - 4), Vector2(tick.end.x - 4, tick.position.y + 4), Color(1, 1, 1, 0.14), 2.0)
	else:
		draw_rect(tick, Color(1, 1, 1, 0.1 + 0.25 * t), false, 1.0)
	if cannot:
		draw_colored_polygon(_cut(r, 7.0), Color(0, 0, 0, 0.25))

# The date in four columns, each between its up and down keys.
func _draw_date():
	var raw := _txt('date')
	var parts := raw.split(' ', false)
	var dis: bool = _st('year_up').get('disabled', false)
	var labels := ['OPENHOI_ORD_YEAR', 'OPENHOI_ORD_MONTH', 'OPENHOI_ORD_DAY', 'OPENHOI_ORD_HOUR']
	var cols := ['year', 'month', 'day', 'hour']
	_recess(Rect2(0, 24, DW, DH - 48.0), 4.0, 0.95)
	for i in range(4):
		var x := i * DW / 4.0
		var cx := x + DW / 8.0
		for upward in [true, false]:
			var n: String = cols[i] + ('_up' if upward else '_down')
			var r := _r(n)
			if r.size.x <= 0.0:
				continue
			var t: float = light.get(n, 0.0)
			_key(r, '', t, dis, _st(n).get('held', false))
			_vchevron(r.get_center() - Vector2(0, 1.5 * t), 1.0 if upward else -1.0, OFF if dis else REST.lerp(WHITE, t))
		_text(mono, words[labels[i]].to_upper(), Vector2(cx, 34), 8, OFF if dis else DIM, 1.5, 1)
		var v: String = parts[i] if parts.size() == 4 else ''
		if v != '':
			_text(mono, v, Vector2(cx, 54), _fit(mono, v, DW / 4.0 - 6.0, 17, 10, 0.0), OFF if dis else WHITE, 0.0, 1)
		if i > 0:
			draw_line(Vector2(x, 28), Vector2(x, DH - 28.0), Color(1, 1, 1, 0.06), 1.0)
	if parts.size() != 4 and raw != '':
		_text(mono, raw, Vector2(DW / 2.0, 54), _fit(mono, raw, DW - 8.0, 15, 9, 0.0), OFF if dis else WHITE, 0.0, 1)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name, extra_meta=None):
    meta = {'openhoi_element': '"bare"'}
    meta.update(extra_meta or {})
    return node(name, meta=meta)


def gd_list(name, size):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"', 'openhoi_size': size})


def place(name):
    # A host for what the window makes at a positionType of that name (CGuiWindow.AddBeside): the date's.
    return '\n'.join([f'[node name="{name}" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'metadata/openhoi_element = true']) + '\n\n'


def plate():
    return '\n'.join(['[node name="Panel" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n' + \
        '\n'.join(['[node name="Catch" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 0']) + '\n\n'


def face():
    return '\n'.join(['[node name="Face" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2']) + '\n\n'


SIZES = {'row': (420, 50), 'date': (200, 84)}

SCENES = [
    ('land_unit_order', 'ord_land.tscn', 'land', "A land unit's orders"),
    ('naval_unit_order', 'ord_naval.tscn', 'naval', "A fleet's orders"),
    ('air_unit_order', 'ord_air.tscn', 'air', "An air unit's orders"),
    ('order_entry', 'ord_row.tscn', 'row', 'A mission of the orders windows'),
    ('datewidget', 'ord_date.tscn', 'date', "The orders windows' date"),
]

STEPPERS = ['stance_label', 'stance_value', 'decrease_stance_button', 'increase_stance_button', 'priority_label',
            'priority_value', 'decrease_priority_button', 'increase_priority_button']


def bodies():
    foot = gd_bare('cancel') + gd_bare('accept')
    day = gd_bare('daytime_title') + gd_bare('daytime_icon') + gd_bare('daytime_icondesc')
    b = {}
    # Hosts after the list: the date's place, then the window's own keys over it.
    b['land'] = (plate() + gd_bare('title') + gd_list('orders_list', 'Vector2(434, 150)')
                 + place('land_mission_timewidget_start') + gd_bare('sync_title') + gd_bare('sync_checkbox') + day + foot)
    b['naval'] = (plate() + gd_bare('title') + gd_list('orders_list', 'Vector2(434, 450)')
                  + ''.join(gd_bare(n) for n in STEPPERS) + foot)
    b['air'] = (plate() + gd_bare('title') + gd_list('orders_list', 'Vector2(434, 550)')
                + ''.join(gd_bare(n) for n in ['area_selection_title', 'point_target_button', 'region_target_button',
                                                'cone_target_button', 'circle_target_button',
                                                'range_label', 'range_value', 'angle_label', 'angle_value', 'width_label',
                                                'width_value', 'second_target'])
                + ''.join(gd_bare(n) for n in ['range_slider', 'angle_slider', 'width_slider'])
                + ''.join(gd_bare(n) for n in STEPPERS)
                + ''.join(gd_bare(n) for n in ['day_title', 'night_title', 'both_title', 'day_checkbox', 'night_checkbox',
                                                'both_checkbox', 'from_label', 'to_label', 'continous_title',
                                                'continous_checkbox'])
                + place('mission_timewidget_start') + place('mission_timewidget_stop') + day + foot)
    b['row'] = gd_bare('checkbox') + gd_bare('name') + face()
    b['date'] = (gd_bare('date') + ''.join(gd_bare(n) for n in ['year_up', 'year_down', 'month_up', 'month_down',
                                                                  'day_up', 'day_down', 'hour_up', 'hour_down']))
    return b


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    size = SIZES.get(kind)
    meta = f'metadata/openhoi_size = Vector2({size[0]}, {size[1]})' if size else ''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_ord"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_ord")
{meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


WORDS = [
    ('OPENHOI_ORD_KICK_LAND', 'Orders // Land'), ('OPENHOI_ORD_KICK_NAVAL', 'Orders // Fleet'),
    ('OPENHOI_ORD_KICK_AIR', 'Orders // Air'), ('OPENHOI_ORD_MISSION', 'Mission'), ('OPENHOI_ORD_WHEN', 'When'),
    ('OPENHOI_ORD_COMMAND', 'Stance and priority'), ('OPENHOI_ORD_AREA', 'Area'), ('OPENHOI_ORD_TIME', 'Hours and dates'),
    ('OPENHOI_ORD_FROM', 'From'), ('OPENHOI_ORD_TO', 'To'), ('OPENHOI_ORD_CANNOT', 'Not possible'),
    ('OPENHOI_ORD_YEAR', 'Year'), ('OPENHOI_ORD_MONTH', 'Month'), ('OPENHOI_ORD_DAY', 'Day'), ('OPENHOI_ORD_HOUR', 'Hour'),
    ('OPENHOI_ORD_POINT', 'Province'), ('OPENHOI_ORD_REGION', 'Region'), ('OPENHOI_ORD_CONE', 'Cone'),
    ('OPENHOI_ORD_CIRCLE', 'Circle'), ('OPENHOI_ORD_HOURS', 'Hours'), ('OPENHOI_ORD_DRAG', 'Drag'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/orders.csv')
    lines = ["#The orders windows' own words for OpenHOI3 (interface/openhoi/scenes/ord_*; make_orders_scenes.py). "
             "Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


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
    begin = '# BEGIN orders (make_orders_scenes.py)'
    end = '# END orders'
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
