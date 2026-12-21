"""The battle plans window, the Strategic Effects window and the go-to box as scenes (2026-12-20):

  battle plans      a card over the minimap: its tabs (current, historical, saved), the plans' list, the actions at its
                    foot (or the name being typed), the tool column at its left with the options' grid beside it and the
                    text prompt under that; its rows: shown or not, flag, title, file, shared or not
  strategic effects a card under the screens' tabs: the two tabs, the list; its rows: the element's tile, the name,
                    the values, the "?" for what it needs, the tally and its bar - or, for an event's, when it ends
  go-to box         a card over the minimap: the name or number typed, the provinces it could be, Go to and Cancel

Scenes written (interface/openhoi/scenes/):
  bp_window.tscn  battleplans_window                    bp_row.tscn     battleplan_entry
  bp_tools.tscn   battleplans_window/tools              bp_options.tscn tools/options_window
  bp_text.tscn    battleplans_window/text_prompt_window bp_actions.tscn battleplans_window/actions_list_*
  bp_pen.tscn     openhoi_plan_pen
  se_window.tscn  modifier_window                       se_row.tscn     modifier_entry
  se_tabs.tscn    openhoi_modifier_tabs                 se_expiry.tscn  openhoi_modifier_expiry
  se_effects.tscn openhoi_modifier_effects              se_line.tscn    openhoi_modifier_effect_line
  gt_window.tscn  goto_box                              gt_row.tscn     goto_box/save_game_entry

Usage: python make_desk_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/battleplansinterface.gui,
# interface/modifier_interface.gui, interface/openhoi/modifiertabs.gui or interface/goto.gui (interface/openhoi/scenes.txt;
# written by tools/openhoi/ui/make_desk_scenes.py - change that, not this). The engine builds the elements it binds by name in
# the nodes of their names here: bare ones have their faces drawn by this script from how each stands
# (window.StateOf), the rest are the game's own pictures and words.

const KIND := '@KIND@'
const CW := 384.0         # the battle plans' card
const CH := 410.0
const HEAD_H := 58.0
const BRW := 352.0        # a plan's row
const BRH := 48.0
const KEY := 40.0         # a tool's key
const KEY_STEP := 44.0
const SW := 900.0         # the Strategic Effects card
const TOPG := 104.0       # its top on the screen, under the tabs
const SRW := 856.0        # an effect's row
const SRH := 112.0
const GW := 340.0         # the go-to card
const GH := 452.0
const GRW := 300.0        # a province's row
const GRH := 34.0
const TOOLS := ['select', 'arrows', 'borders', 'icons', 'colors', 'text', 'erase']
const ACTIONS := ['new_plan', 'remove_plan', 'save_plan', 'rename_plan', 'load_plan', 'delete_plan']
const WORDS := ['OPENHOI_MODIFIER_SEARCH_HINT', 'OPENHOI_DESK_KICKER', 'OPENHOI_BP_TITLE', 'BP_TAB_CURRENT', 'BP_TAB_HISTORICAL', 'OPENHOI_BP_SAVED',
	'OPENHOI_BP_NAME_HINT', 'OPENHOI_BP_TEXT_HINT', 'OPENHOI_BP_NO_FILE', 'MODIFIERS_ACHIEVMENTS',
	'OPENHOI_MODIFIERS_EVENT', 'OPENHOI_SE_IN_FORCE', 'OPENHOI_SE_NOT_IN_FORCE', 'OPENHOI_GT_TITLE', 'OPENHOI_GT_HINT',
	'OPENHOI_GT_FOUND']

var lit_names := []
var last_sig := ''
var sig_wait := 0.0
var come := 0.0
var motion: Tween
var going := false
var any_lit := false
var off := Vector2.ZERO   # where the scene stands in its window, the Strategic Effects card being put under the tabs
var drawn_keys := []      # the option keys the engine put in this scene's place, for the options' grid
var dragging := false
const SEARCH_W := 300.0   # the Strategic Effects search's slot
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, WORDS)
	# A card not moved by a drag takes no click in its window's own box, which the file puts elsewhere.
	if KIND == 'se_win':
		w.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _ready():
	_collect(self)
	match KIND:
		'bp_win': lit_names = ['close_button', 'tab_current', 'tab_historical', 'tab_saved', 'save_confirm', 'save_cancel']
		'bp_row': lit_names = ['background_button', 'visibility', 'share_with_allies']
		'bp_tools': lit_names = TOOLS.duplicate()
		'bp_text': lit_names = ['apply']
		'bp_acts': lit_names = ACTIONS.duplicate()
		'se_win': lit_names = ['close_button']
		'se_row': lit_names = ['modifier_info']
		'se_tabs': lit_names = ['strategic_tab', 'event_tab']
		'gt_win': lit_names = ['goto', 'cancel']
		'gt_row': lit_names = ['game']
	var c = get_node_or_null('Catch')
	if c != null:
		c.mouse_filter = Control.MOUSE_FILTER_STOP
		c.gui_input.connect(_catch_input)

# The two cards over the minimap stand higher than their windows' boxes in the file, clear of the minimap's keys: the
# engine drags a window held inside its box, and the card is dragged here where it is held outside it.
func _lift() -> Vector2:
	match KIND:
		'bp_win': return Vector2(0, -110)
		'gt_win': return Vector2(0, -100)
	return Vector2.ZERO

func _catch_input(ev):
	if not KIND in ['bp_win', 'gt_win']:
		return
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		dragging = ev.pressed
		accept_event()
	elif ev is InputEventMouseMotion and dragging:
		var view := get_viewport_rect().size
		var card := Vector2(CW, CH) if KIND == 'bp_win' else Vector2(GW, GH)
		var at: Vector2 = window.global_position + _lift() + ev.relative
		at.x = clampf(at.x, 0.0, view.x - card.x)
		at.y = clampf(at.y, 0.0, view.y - card.y)
		window.global_position = at - _lift()
		accept_event()

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: the two cards over the minimap rise into place, the Strategic Effects card drops from the tabs as the
# screens do; the tools come out of the card's side. Each goes the way it came, quicker.

func _moves() -> bool:
	return KIND in ['bp_win', 'se_win', 'gt_win', 'bp_tools', 'bp_text']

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
	motion.tween_property(self, 'come', 0.0, 0.24 if KIND in ['bp_tools', 'bp_text'] else 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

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
	if not _moves() or window == null:
		return
	var view := get_viewport_rect().size
	match KIND:
		'se_win':
			var g: Vector2 = window.global_position
			off = Vector2(roundf((view.x - SW) / 2.0) - g.x, TOPG - g.y)
			position = off + Vector2(0, -22.0 * come)
			_place_tabs()
		'bp_win', 'gt_win':
			position = _lift() + Vector2(0, 26.0 * come)
		_:
			position = Vector2(16.0 * come, 0)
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
	if _moves():
		_apply_come()
	if laid < 12:
		laid += 1
		_lay_out()
	var moved := _lights(delta)
	sig_wait -= delta
	if not moved and sig_wait > 0.0 and last_sig != '':
		return
	sig_wait = 0.12
	var sig := _sig()
	if moved or sig != last_sig:
		if sig != last_sig:
			_lay_out()
		last_sig = sig
		queue_redraw()

func _extent() -> Rect2:
	match KIND:
		'bp_win': return Rect2(-420, 0, CW + 420.0, CH)
		'bp_row': return Rect2(0, 0, BRW, BRH)
		'bp_tools': return Rect2(-360, 0, 420, KEY_STEP * 8.0 + 20.0)
		'bp_options': return Rect2(-20, -20, 400, 280)
		'bp_text': return Rect2(0, 0, 280, 110)
		'bp_acts': return Rect2(0, 0, 320, 40)
		'se_win': return Rect2(0, 0, SW, _se_height())
		'se_row': return Rect2(0, 0, SRW, SRH)
		'se_tabs': return Rect2(0, 0, 460, 40)
		'se_search': return Rect2(0, 0, SEARCH_W, 40)
		'gt_win': return Rect2(0, 0, GW, GH)
		'gt_row': return Rect2(0, 0, GRW, GRH)
	return Rect2(Vector2.ZERO, size)

func _near() -> bool:
	var m: Vector2 = get_global_transform_with_canvas().affine_inverse() * get_viewport().get_mouse_position()
	return _extent().grow(8.0).has_point(m)

# The option keys are made by the engine in this scene's place: looked for again while there are none, or one went.
func _option_keys() -> Array:
	if KIND != 'bp_options':
		return []
	var host = get_node_or_null('openhoi_option_keys')
	if host == null:
		return []
	if drawn_keys.size() != host.get_child_count():
		drawn_keys = host.get_children()
	return drawn_keys

func _lights(delta: float) -> bool:
	if not any_lit and not _near():
		return false
	var moved := false
	any_lit = false
	var names: Array = lit_names
	if KIND == 'bp_tools':
		names = lit_names + ['@pen']
	for n in names:
		var s: Dictionary = _pen_state() if n == '@pen' else _st(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var to := 1.0 if over else 0.0
		var v: float = light.get(n, 0.0)
		var nv: float = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
		if nv != v:
			light[n] = nv
			moved = true
		if nv > 0.0:
			any_lit = true
	if KIND == 'bp_options':
		var keys := _option_keys()
		for i in range(keys.size()):
			var s: Dictionary = window.StateOf(keys[i])
			var to := 1.0 if s.get('hovered', false) and s.get('shown', false) else 0.0
			var v: float = light.get(i, 0.0)
			var nv: float = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
			if nv != v:
				light[i] = nv
				moved = true
			if nv > 0.0:
				any_lit = true
	return moved

func _held() -> int:
	var held := 0
	for i in range(lit_names.size()):
		var s := _st(lit_names[i])
		if s.get('held', false):
			held += 1 << (i * 3)
		if s.get('disabled', false):
			held += 2 << (i * 3)
		if s.get('shown', false):
			held += 4 << (i * 3)
	return held

func _sig() -> String:
	match KIND:
		'bp_win':
			return '%d|%s|%s|%s|%s|%.0f' % [_held(), _st('tab_current').get('frame', 0), _st('tab_historical').get('frame', 0),
				_st('tab_saved').get('frame', 0), _st('listbox_plans').get('value', 0.0), _txt('save_confirm').length()]
		'bp_row':
			return '%d|%s|%s|%s|%s|%s' % [_held(), _txt('title'), _txt('file_path'), _st('background_button').get('checked', false),
				_st('visibility').get('frame', 0), _st('share_with_allies').get('frame', 0)]
		'bp_tools':
			return '%d|%s|%s' % [_held(), _chosen_tool(), _pen_state().get('held', false)]
		'bp_options':
			var keys := _option_keys()
			var sig := '%d|%s' % [keys.size(), _chosen_option(keys)]
			for k in keys:
				var s: Dictionary = window.StateOf(k)
				sig += '|%s%s%s' % [s.get('shown', false), s.get('frame', 0), s.get('held', false)]
			return sig
		'bp_text':
			return '%d|%s' % [_held(), String(_st('text_editbox').get('text', ''))]
		'bp_acts':
			return '%d' % _held()
		'se_win':
			# The heading is drawn from the tab the tabs' scene publishes, so its turn redraws the card.
			return '%d|%s|%.0f|%s' % [_held(), _st('modifier_list').get('value', 0.0), get_viewport_rect().size.y,
				Engine.get_meta('bi_se_events', false)]
		'se_row':
			return '%d|%s|%s|%s|%s|%s|%s' % [_held(), _txt('modifier_name'), _txt('modifier_status'), _st('modifier_progress').get('value', 0.0),
				_st('modifier_entry_bg').get('disabled', false), _st('modifier_strip').get('shown', false), _effect_lines()]
		'se_tabs':
			return '%d|%s' % [_held(), _st('strategic_tab').get('frame', 0)]
		'se_search':
			return String(_st('search_text').get('text', ''))
		'se_exp':
			return _txt('modifier_expires_label')
		'se_fx':
			return '%s' % _st('modifier_effect_list').get('value', 0.0)
		'gt_win':
			return '%d|%s|%s' % [_held(), String(_st('goto_edit').get('text', '')), _st('provinces').get('value', 0.0)]
		'gt_row':
			return '%d|%s' % [_held(), _txt('game')]
	return ''

# ---------------------------------------------------------------------------------------------------------------------
# What stands how.

# The tool chosen: the engine sets the marker where the chosen key is, the pen's where its window stands.
func _chosen_tool() -> String:
	var m = el.get('marker')
	if m == null or not _st('marker').get('shown', false):
		return ''
	for n in TOOLS:
		var e = el.get(n)
		if e != null and e.position.is_equal_approx(m.position):
			return n
	var pw = window.get_node_or_null('openhoi_plan_pen')
	if pw != null and pw.position.is_equal_approx(m.position):
		return 'pen'
	return ''

func _pen_button():
	var pw = window.get_node_or_null('openhoi_plan_pen') if KIND == 'bp_tools' else null
	if pw == null:
		return null
	var host = pw.find_child('pen', true, false)
	if host == null or host.get_child_count() == 0:
		return null
	return host.get_child(0)

func _pen_state() -> Dictionary:
	var b = _pen_button()
	if b == null:
		return {}
	return window.StateOf(b)

func _chosen_option(keys: Array) -> int:
	var m = el.get('marker')
	if m == null or not _st('marker').get('shown', false):
		return -1
	for i in range(keys.size()):
		if keys[i].position.is_equal_approx(m.position):
			return i
	return -1

func _effect_lines() -> int:
	var fx = window.get_node_or_null('openhoi_modifier_effects') if KIND == 'se_row' else null
	return 0 if fx == null or not fx.visible else 1

func _se_height() -> float:
	return minf(get_viewport_rect().size.y - TOPG - 28.0, 880.0)

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _scaled(e, at: Vector2, k: float):
	if e == null:
		return
	e.scale = Vector2(k, k)
	_put(e, at)

func _card_plate(r: Rect2):
	var p = plates.get('Panel')
	if p == null:
		return
	var sh := 22.0
	p.position = r.position - Vector2(sh, sh)
	p.size = r.size + Vector2(sh, sh) * 2.0
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.material.set_shader_parameter('size', p.size)
	p.material.set_shader_parameter('open', Vector4(1, 1, 1, 1))
	p.material.set_shader_parameter('shadow', sh)
	p.material.set_shader_parameter('cut', 22.0)
	p.material.set_shader_parameter('corner', 1.0)
	var c = get_node_or_null('Catch')
	if c != null:
		c.position = r.position
		c.size = r.size

# The tabs the engine puts in the Strategic Effects window, under its head, and its search at the row's right.
func _place_tabs():
	var tabs = window.get_node_or_null('openhoi_modifier_tabs') if KIND == 'se_win' else null
	if tabs != null:
		tabs.position = position + Vector2(22, HEAD_H + 8.0)
	var search = window.get_node_or_null('openhoi_modifier_search') if KIND == 'se_win' else null
	if search != null:
		search.position = position + Vector2(SW - 22.0 - SEARCH_W, HEAD_H + 6.0)

func _lay_out():
	match KIND:
		'bp_win':
			_card_plate(Rect2(0, 0, CW, CH))
			_put(el.get('close_button'), Vector2(CW - 18.0 - 36.0, 12), Vector2(36, 34))
			var tw := (CW - 36.0 - 12.0) / 3.0
			var tabs := ['tab_current', 'tab_historical', 'tab_saved']
			for i in range(3):
				_put(el.get(tabs[i]), Vector2(18.0 + i * (tw + 6.0), HEAD_H + 8.0), Vector2(tw, 34))
			var list = el.get('listbox_plans')
			if list != null:
				_put(list, Vector2(16, HEAD_H + 58.0))
				list.Resize(Vector2(BRW + 4.0, CH - HEAD_H - 58.0 - 66.0))
			for n in ['actions_list_current', 'actions_list_historical', 'actions_list_saved']:
				_put(el.get(n), Vector2(18, CH - 52.0))
			_put(el.get('save_editbox'), Vector2(26, CH - 49.0), Vector2(CW - 36.0 - 196.0 - 16.0, 30))
			_put(el.get('save_confirm'), Vector2(CW - 18.0 - 188.0, CH - 52.0), Vector2(100, 36))
			_put(el.get('save_cancel'), Vector2(CW - 18.0 - 82.0, CH - 52.0), Vector2(82, 36))
			_put(el.get('tools'), Vector2(-KEY - 22.0, 10))
			_put(el.get('text_prompt_window'), Vector2(-KEY - 22.0 - 16.0 - 270.0, 250))
		'bp_row':
			_put(el.get('background_button'), Vector2(0, 2), Vector2(BRW, BRH - 4.0))
			_put(el.get('visibility'), Vector2(8, 10), Vector2(30, 28))
			_fit_in(el.get('flag'), Rect2(46, 12, 36, 24))
			_put(el.get('share_with_allies'), Vector2(BRW - 40.0, 10), Vector2(32, 28))
		'bp_tools':
			for i in range(TOOLS.size()):
				_put(el.get(TOOLS[i]), Vector2(0, i * KEY_STEP), Vector2(KEY, KEY))
			var pw = window.get_node_or_null('openhoi_plan_pen')
			if pw != null:
				pw.position = Vector2(0, TOOLS.size() * KEY_STEP)
			_put(el.get('options_window'), Vector2(-14.0 - 330.0, 0))
		'bp_pen':
			_put(el.get('pen'), Vector2.ZERO, Vector2(KEY, KEY))
		'bp_text':
			_put(el.get('text_editbox'), Vector2(16, 22), Vector2(238, 30))
			_put(el.get('apply'), Vector2(14, 64), Vector2(242, 34))
		'bp_acts':
			var x := 0.0
			for n in ACTIONS:
				var e = el.get(n)
				if e != null:
					_put(e, Vector2(x, 0), Vector2(44, 36))
					x += 50.0
		'se_win':
			var h := _se_height()
			_card_plate(Rect2(0, 0, SW, h))
			_put(el.get('close_button'), Vector2(SW - 18.0 - 36.0, 12), Vector2(36, 34))
			var list = el.get('modifier_list')
			if list != null:
				var top := HEAD_H + (56.0 if window.get_node_or_null('openhoi_modifier_tabs') != null else 8.0)
				_put(list, Vector2(18, top + 6.0))
				list.Resize(Vector2(SRW + 14.0, h - top - 24.0))
			_place_tabs()
		'se_row':
			_put(el.get('modifier_info'), Vector2(SRW - 150.0, 16), Vector2(34, 34))
			_fit_in(el.get('modifier_strip'), Rect2(16, 16, 80, 80))
			_scaled(el.get('modifier_effect'), Vector2(322, 14), 1.2)
			var fx = window.get_node_or_null('openhoi_modifier_effects')
			if fx != null:
				fx.position = Vector2(316, 10)
			var ex = window.get_node_or_null('openhoi_modifier_expiry')
			if ex != null:
				ex.position = Vector2(112, 70)
		'se_tabs':
			_put(el.get('strategic_tab'), Vector2(0, 0), Vector2(220, 36))
			_put(el.get('event_tab'), Vector2(228, 0), Vector2(220, 36))
		'se_search':
			_put(el.get('search_text'), Vector2(12, 7), Vector2(SEARCH_W - 46.0, 28))
		'se_exp':
			_scaled(el.get('modifier_expires_date'), Vector2(0, 16), 1.25)
		'se_fx':
			var list = el.get('modifier_effect_list')
			if list != null:
				_put(list, Vector2(8, 4))
				list.Resize(Vector2(360, 94))
		'se_line':
			_scaled(el.get('modifier_effect_line'), Vector2(4, 1), 1.22)
		'gt_win':
			_card_plate(Rect2(0, 0, GW, GH))
			_put(el.get('goto_edit'), Vector2(56, HEAD_H + 18.0), Vector2(GW - 56.0 - 26.0, 30))
			var list = el.get('provinces')
			if list != null:
				_put(list, Vector2(18, HEAD_H + 74.0))
				list.Resize(Vector2(GRW + 10.0, GH - HEAD_H - 74.0 - 70.0))
			var kw := (GW - 36.0 - 10.0) / 2.0
			_put(el.get('goto'), Vector2(18, GH - 54.0), Vector2(kw, 38))
			_put(el.get('cancel'), Vector2(18.0 + kw + 10.0, GH - 54.0), Vector2(kw, 38))
		'gt_row':
			_put(el.get('game'), Vector2(0, 1), Vector2(GRW, GRH - 2.0))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'bp_win': _draw_bp_win()
		'bp_row': _draw_bp_row()
		'bp_tools': _draw_bp_tools()
		'bp_options': _draw_bp_options()
		'bp_text': _draw_bp_text()
		'bp_acts': _draw_bp_acts()
		'se_win': _draw_se_win()
		'se_row': _draw_se_row()
		'se_tabs': _draw_se_tabs()
		'se_search': _draw_se_search()
		'se_exp': _draw_se_exp()
		'se_fx': _draw_se_fx()
		'gt_win': _draw_gt_win()
		'gt_row': _draw_gt_row()

# A card's head: the red mark, the kicker, the title in stencil; a line under it.
func _head(title: String, w: float):
	draw_rect(Rect2(18, 16, 3, 30), RED)
	_text(mono, words['OPENHOI_DESK_KICKER'].to_upper(), Vector2(30, 24), 9, DIM, 3.0)
	var t := title.to_upper()
	_text(stencil, t, Vector2(29, 51), _fit(stencil, t, w - 29.0 - 70.0, 24, 14, 1.4), WHITE, 1.4)
	draw_line(Vector2(14, HEAD_H), Vector2(w - 14.0, HEAD_H), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(14, HEAD_H), Vector2(72, HEAD_H), RED, 1.0)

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

# A tab key: the chosen one lit, red at its foot; the engine gives it the first frame.
func _tab(n: String, label: String):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var on: bool = int(_st(n).get('frame', 0)) == 1
	_key(r, label.to_upper(), light.get(n, 0.0), false, _st(n).get('held', false), on, 12)

# A slot that is typed into: sunk, a red line along its foot, the hint where it is empty.
func _field(r: Rect2, typed: String, hint: String):
	draw_colored_polygon(_cut(r, 5.0), Color(0.012, 0.012, 0.016, 0.95))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 2.0)), Color(0, 0, 0, 0.6))
	draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x - 5.0, 1.0), Color(LIT, 0.65))
	if typed == '' and hint != '':
		_text(mono, hint.to_upper(), Vector2(r.position.x + 12.0, r.get_center().y + 4.0), 10, OFF, 1.5)

# ----- signs drawn for the keys, about a centre, in the stencil's weight

func _i_plus(c: Vector2, col: Color):
	draw_line(c + Vector2(-7, 0), c + Vector2(7, 0), col, 3.0)
	draw_line(c + Vector2(0, -7), c + Vector2(0, 7), col, 3.0)

func _i_cross(c: Vector2, col: Color):
	draw_line(c + Vector2(-6, -6), c + Vector2(6, 6), col, 3.0)
	draw_line(c + Vector2(-6, 6), c + Vector2(6, -6), col, 3.0)

func _i_disk(c: Vector2, col: Color):
	draw_colored_polygon(_cut(Rect2(c - Vector2(8, 8), Vector2(16, 16)), 4.0), col)
	draw_rect(Rect2(c + Vector2(-5, -8), Vector2(9, 5)), Color(0.08, 0.08, 0.09))
	draw_rect(Rect2(c + Vector2(-5, 2), Vector2(10, 6)), Color(0.08, 0.08, 0.09))

func _i_pencil(c: Vector2, col: Color):
	var a := c + Vector2(-7, 7)
	var b := c + Vector2(6, -6)
	draw_line(a + Vector2(3, -3), b, col, 4.0)
	draw_colored_polygon(PackedVector2Array([a, a + Vector2(1, -5), a + Vector2(5, -1)]), col)
	draw_line(b + Vector2(-1, 1), b + Vector2(2, -2), Color(LIT, col.a), 4.0)

func _i_load(c: Vector2, col: Color):
	draw_line(c + Vector2(0, -8), c + Vector2(0, 3), col, 3.0)
	draw_polyline(PackedVector2Array([c + Vector2(-5, -2), c + Vector2(0, 3), c + Vector2(5, -2)]), col, 3.0)
	draw_polyline(PackedVector2Array([c + Vector2(-8, 2), c + Vector2(-8, 8), c + Vector2(8, 8), c + Vector2(8, 2)]), col, 2.0)

func _i_bin(c: Vector2, col: Color):
	draw_rect(Rect2(c + Vector2(-8, -7), Vector2(16, 2)), col)
	draw_rect(Rect2(c + Vector2(-3, -9), Vector2(6, 2)), col)
	draw_colored_polygon(PackedVector2Array([c + Vector2(-6, -4), c + Vector2(6, -4), c + Vector2(5, 8), c + Vector2(-5, 8)]), col)
	for k in [-2.5, 0.0, 2.5]:
		draw_line(c + Vector2(k, -2), c + Vector2(k, 6), Color(0.08, 0.08, 0.09), 1.0)

func _i_cursor(c: Vector2, col: Color):
	var o := c + Vector2(-5, -8)
	draw_colored_polygon(PackedVector2Array([o, o + Vector2(0, 15), o + Vector2(4, 11), o + Vector2(7, 17), o + Vector2(9, 16), o + Vector2(6, 10), o + Vector2(11, 10)]), col)

func _i_arrow(c: Vector2, col: Color):
	var pts := PackedVector2Array()
	for k in range(9):
		var a := PI * 0.95 + k * PI * 0.55 / 8.0
		pts.append(c + Vector2(4, 8) + Vector2(cos(a), sin(a)) * 12.0)
	draw_polyline(pts, col, 3.5)
	var tip := pts[pts.size() - 1]
	draw_colored_polygon(PackedVector2Array([tip + Vector2(5, -3), tip + Vector2(-4, -6), tip + Vector2(-2, 4)]), col)

func _i_border(c: Vector2, col: Color):
	var pts := [c + Vector2(-9, 6), c + Vector2(-4, -2), c + Vector2(1, 3), c + Vector2(5, -6), c + Vector2(9, -2)]
	for i in range(pts.size() - 1):
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		draw_line(a, a.lerp(b, 0.6), col, 3.0)

func _i_counter(c: Vector2, col: Color):
	var r := Rect2(c - Vector2(9, 6), Vector2(18, 12))
	draw_rect(r, col, false, 2.0)
	draw_line(r.position, r.end, col, 2.0)
	draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y), col, 2.0)

func _i_colours(c: Vector2, t: float):
	var cols := [Color(0.78, 0.2, 0.16), Color(0.3, 0.5, 0.78), Color(0.38, 0.66, 0.34), Color(0.86, 0.72, 0.3)]
	for i in range(4):
		var p := c + Vector2(-8.0 + (i % 2) * 9.0, -8.0 + (i / 2) * 9.0)
		draw_colored_polygon(_cut(Rect2(p, Vector2(7, 7)), 2.0), Color(cols[i]).lerp(WHITE, 0.15 * t))

func _i_text(c: Vector2, col: Color):
	_text(stencil, 'T', c + Vector2(0, 8), 22, col, 0.0, 1)

func _i_eye(c: Vector2, open: bool, col: Color):
	var top := PackedVector2Array()
	var bottom := PackedVector2Array()
	for k in range(9):
		var x := -9.0 + k * 18.0 / 8.0
		var y := 5.5 * (1.0 - pow(x / 9.0, 2.0))
		top.append(c + Vector2(x, -y))
		bottom.append(c + Vector2(x, y))
	draw_polyline(top, col, 2.0)
	if open:
		draw_polyline(bottom, col, 2.0)
		draw_circle(c, 2.6, col)
	else:
		draw_line(c + Vector2(-8, 6), c + Vector2(8, -6), col, 2.0)

func _i_share(c: Vector2, on: bool, col: Color):
	draw_arc(c + Vector2(-4, 0), 4.5, 0.0, TAU, 14, col, 2.0)
	draw_arc(c + Vector2(4, 0), 4.5, 0.0, TAU, 14, col, 2.0)
	if on:
		draw_line(c + Vector2(-4, 0), c + Vector2(4, 0), col, 2.0)

func _i_glass(c: Vector2, col: Color):
	draw_arc(c + Vector2(-2, -2), 6.5, 0.0, TAU, 20, col, 2.5)
	draw_line(c + Vector2(3, 3), c + Vector2(8, 8), col, 3.0)

# An iron key with a sign: lifted and lit under the pointer, red when it is the one chosen.
func _sign_key(r: Rect2, sign: String, t: float, off: bool, held: bool, chosen := false, flag := false):
	_key(r, '', t, off, held, chosen)
	var c := r.get_center() - Vector2(0, 1.5 * t)
	var col := OFF if off else (WHITE if chosen else REST.lerp(WHITE, t))
	match sign:
		'new_plan': _i_plus(c, col)
		'remove_plan': _i_cross(c, col)
		'save_plan': _i_disk(c, col)
		'rename_plan', 'pen': _i_pencil(c, col)
		'load_plan': _i_load(c, col)
		'delete_plan', 'erase': _i_bin(c, col)
		'select': _i_cursor(c, col)
		'arrows': _i_arrow(c, col)
		'borders': _i_border(c, col)
		'icons': _i_counter(c, col)
		'colors': _i_colours(c, t)
		'text': _i_text(c, col)
		'eye': _i_eye(c, flag, col)
		'share': _i_share(c, flag, col)
	if chosen:
		draw_rect(Rect2(r.position.x - 6.0, r.position.y + 6.0, 3.0, r.size.y - 12.0), LIT)

# ----- battle plans

func _draw_bp_win():
	_head(words['OPENHOI_BP_TITLE'], CW)
	_close_key('close_button')
	_tab('tab_current', words['BP_TAB_CURRENT'])
	_tab('tab_historical', words['BP_TAB_HISTORICAL'])
	_tab('tab_saved', words['OPENHOI_BP_SAVED'])
	var top := HEAD_H + 52.0
	_recess(Rect2(10, top, CW - 20.0, CH - top - 62.0), 8.0, 0.55)
	_rail('listbox_plans')
	var fy := CH - 60.0
	draw_line(Vector2(14, fy), Vector2(CW - 14.0, fy), Color(1, 1, 1, 0.05), 1.0)
	# Naming a plan: the box it is typed into and its two keys, in the actions' place.
	if _st('save_editbox').get('shown', false):
		_field(Rect2(18, CH - 52.0, CW - 36.0 - 196.0, 36), String(_st('save_editbox').get('text', '')), words['OPENHOI_BP_NAME_HINT'])
		var cr := _r('save_confirm')
		if cr.size.x > 0.0:
			var t: float = light.get('save_confirm', 0.0)
			_key(cr, _plain(_txt('save_confirm')).to_upper(), t, false, _st('save_confirm').get('held', false), false, 11)
			draw_rect(Rect2(cr.position.x, cr.position.y + 6.0, 2.0, cr.size.y - 12.0), Color(LIT, 0.7 + 0.3 * t))
		_key_for('save_cancel', '', false, 11)

func _draw_bp_row():
	var r := Rect2(0, 2, BRW, BRH - 4.0)
	var t: float = light.get('background_button', 0.0)
	var on: bool = _st('background_button').get('checked', false)
	var base := Color(0.06, 0.062, 0.07, 0.9)
	if on:
		base = Color(0.15, 0.07, 0.06, 0.95)
	draw_colored_polygon(_cut(r, 6.0), base.lerp(Color(0.15, 0.09, 0.08, 0.96), t * 0.7))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.05 + 0.04 * t))
	draw_rect(Rect2(r.position.x, r.position.y + 6.0, 2.0, r.size.y - 12.0), Color(LIT, 1.0 if on else t))
	var vr := _r('visibility')
	if vr.size.x > 0.0:
		var seen: bool = int(_st('visibility').get('frame', 1)) == 1
		var vt: float = light.get('visibility', 0.0)
		_i_eye(vr.get_center(), seen, (REST if seen else OFF).lerp(WHITE, vt))
	draw_rect(Rect2(44, 10, 40, 28), Color(0, 0, 0, 0.5))
	var title := _txt('title')
	var file := _txt('file_path')
	var room := BRW - 96.0 - 46.0
	var tone := (WHITE if on else REST).lerp(WHITE, t)
	if file == '':
		_text(text_font, _clip(text_font, title, room, 17), Vector2(94, 31), 17, tone)
	else:
		_text(text_font, _clip(text_font, title, room, 16), Vector2(94, 23), 16, tone)
		_text(mono, _clip(mono, file.to_upper(), room, 9), Vector2(94, 38), 9, DIM, 1.0)
	var sr := _r('share_with_allies')
	if sr.size.x > 0.0:
		var shared: bool = int(_st('share_with_allies').get('frame', 2)) == 1
		var st2: float = light.get('share_with_allies', 0.0)
		_i_share(sr.get_center(), shared, (LIT if shared else OFF).lerp(WHITE, st2 * 0.6))

func _draw_bp_tools():
	var chosen := _chosen_tool()
	var pen = _pen_button()
	var count := TOOLS.size() + (1 if pen != null else 0)
	# The column's plate: dark iron the keys stand in.
	var plate := Rect2(-8, -8, KEY + 16.0, count * KEY_STEP + 12.0)
	draw_colored_polygon(_cut(Rect2(plate.position + Vector2(3, 5), plate.size), 10.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut(plate, 10.0), Color(0.055, 0.057, 0.064, 0.97))
	draw_rect(Rect2(plate.position, Vector2(plate.size.x, 1.0)), Color(1, 1, 1, 0.06))
	draw_rect(Rect2(plate.end.x - 2.0, plate.position.y + 10.0, 2.0, plate.size.y - 20.0), Color(RED, 0.6))
	for n in TOOLS:
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var s := _st(n)
		_sign_key(r, n, light.get(n, 0.0), s.get('disabled', false), s.get('held', false), chosen == n)
	if pen != null:
		var pr := _rect_of(pen)
		if pr.size.x > 0.0:
			var ps := _pen_state()
			_sign_key(pr, 'pen', light.get('@pen', 0.0), false, ps.get('held', false), chosen == 'pen')

func _draw_bp_options():
	var keys := _option_keys()
	var chosen := _chosen_option(keys)
	var box := Rect2()
	var any := false
	for k in keys:
		if not window.StateOf(k).get('shown', false):
			continue
		var r := _rect_of(k)
		box = r if not any else box.merge(r)
		any = true
	if not any:
		return
	var plate := box.grow(9.0)
	draw_colored_polygon(_cut(Rect2(plate.position + Vector2(3, 5), plate.size), 10.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut(plate, 10.0), Color(0.055, 0.057, 0.064, 0.97))
	draw_rect(Rect2(plate.position, Vector2(plate.size.x, 1.0)), Color(1, 1, 1, 0.06))
	for i in range(keys.size()):
		var s: Dictionary = window.StateOf(keys[i])
		if not s.get('shown', false):
			continue
		var r := _rect_of(keys[i]).grow(-1.0)
		var t: float = light.get(i, 0.0)
		var on := i == chosen
		draw_colored_polygon(_cut(r, 4.0), Color(0.012, 0.012, 0.016, 0.95))
		# The game's own picture of the option - a line's style, an icon, a colour - without its bevelled frame.
		var pic = s.get('picture')
		var frames: int = max(int(s.get('frames', 1)), 1)
		var frame: int = clampi(int(s.get('frame', 1)), 1, frames)
		if pic != null:
			var fw: float = float(pic.get_width()) / frames
			var fh: float = float(pic.get_height())
			var inset := Vector2(fw, fh) * 0.14
			var src := Rect2(Vector2((frame - 1) * fw, 0) + inset, Vector2(fw, fh) - inset * 2.0)
			draw_texture_rect_region(pic, r.grow(-3.0), src, Color(1, 1, 1, 0.92 + 0.08 * t))
		draw_rect(r, Color(LIT, 0.95) if on else Color(1, 1, 1, 0.08 + 0.3 * t), false, 2.0 if on else 1.0)

func _draw_bp_text():
	var r := Rect2(0, 0, 270, 108)
	draw_colored_polygon(_cut(Rect2(r.position + Vector2(3, 5), r.size), 10.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut(r, 10.0), Color(0.055, 0.057, 0.064, 0.97))
	draw_rect(Rect2(r.position.x, r.position.y + 8.0, 2.0, r.size.y - 16.0), RED)
	_field(Rect2(10, 16, 250, 40), String(_st('text_editbox').get('text', '')), words['OPENHOI_BP_TEXT_HINT'])
	_key_for('apply', '', false, 11)

func _draw_bp_acts():
	for n in ACTIONS:
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var s := _st(n)
		if not s.get('shown', false):
			continue
		_sign_key(r, n, light.get(n, 0.0), s.get('disabled', false), s.get('held', false))
		if n in ['remove_plan', 'delete_plan']:
			draw_rect(Rect2(r.position.x, r.position.y + 6.0, 2.0, r.size.y - 12.0), Color(BAD, 0.6 + 0.4 * light.get(n, 0.0)))

# ----- Strategic Effects

func _draw_se_win():
	var h := _se_height()
	var events: bool = Engine.get_meta('bi_se_events', false)
	_head(words['OPENHOI_MODIFIERS_EVENT'] if events else words['MODIFIERS_ACHIEVMENTS'], SW)
	_close_key('close_button')
	var top := HEAD_H + (56.0 if window.get_node_or_null('openhoi_modifier_tabs') != null else 8.0)
	_recess(Rect2(12, top, SW - 24.0, h - top - 14.0), 8.0, 0.5)
	_rail('modifier_list')

# The search: a sunk slot the engine's box types into, its hint while it is empty, a glass at its right.
func _draw_se_search():
	var r := Rect2(0, 2, SEARCH_W, 36)
	_field(r, String(_st('search_text').get('text', '')), words.get('OPENHOI_MODIFIER_SEARCH_HINT', ''))
	var c := Vector2(r.end.x - 20.0, r.get_center().y - 1.0)
	draw_arc(c + Vector2(-2, -2), 6.0, 0.0, TAU, 18, DIM, 2.0)
	draw_line(c + Vector2(2.5, 2.5), c + Vector2(7, 7), DIM, 2.5)

func _draw_se_tabs():
	_tab('strategic_tab', words['MODIFIERS_ACHIEVMENTS'])
	_tab('event_tab', words['OPENHOI_MODIFIERS_EVENT'])

func _draw_se_row():
	var r := Rect2(0, 3, SRW, SRH - 6.0)
	var absent: bool = _st('modifier_entry_bg').get('disabled', false)
	var triggered: bool = _st('modifier_strip').get('shown', false)
	draw_colored_polygon(_cut(r, 8.0), Color(0.06, 0.062, 0.07, 0.92) if not absent else Color(0.045, 0.046, 0.052, 0.9))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.05))
	draw_rect(Rect2(r.position.x, r.position.y + 8.0, 3.0, r.size.y - 16.0), Color(LIT, 0.9) if not absent else Color(1, 1, 1, 0.08))
	if triggered:
		_recess(Rect2(12, 12, 88, 88), 6.0, 0.95)
	# The name, broken into lines that fit; under it whether it is in force.
	var name := _txt('modifier_name')
	var lines := _wrap(text_font, name, 196.0, 19)
	var y := 34.0
	for i in range(min(lines.size(), 3)):
		_text(text_font, lines[i], Vector2(112, y), 19, REST if absent else WHITE)
		y += 22.0
	if triggered:
		var state_word: String = words['OPENHOI_SE_NOT_IN_FORCE'] if absent else words['OPENHOI_SE_IN_FORCE']
		_text(mono, state_word.to_upper(), Vector2(112, SRH - 16.0), 9, OFF if absent else Color(LIT, 0.95), 2.0)
	# The values' well.
	_recess(Rect2(310, 10, 386, SRH - 20.0), 6.0, 0.6 if not absent else 0.4)
	if not triggered:
		return
	# What it needs: the question key, the tally and its bar.
	var ir := _r('modifier_info')
	if ir.size.x > 0.0:
		var t: float = light.get('modifier_info', 0.0)
		_key(ir, '', t, false, false)
		_text(stencil, '?', ir.get_center() + Vector2(0, 8.0 - 1.5 * t), 20, REST.lerp(WHITE, t), 0.0, 1)
	var tally := _txt('modifier_status')
	_text(mono, tally, Vector2(SRW - 70.0, 42), 20, WHITE if not absent else REST, 0.0, 1)
	var share: float = clampf(float(_st('modifier_progress').get('value', 0.0)), 0.0, 1.0)
	var bar := Rect2(SRW - 150.0, 66, 132, 12)
	draw_rect(bar, Color(0.012, 0.012, 0.016, 0.95))
	var segs := 12
	var gap := 2.0
	var sw: float = (bar.size.x - gap * (segs - 1)) / segs
	for k in range(segs):
		var lit: bool = (k + 0.5) / segs <= share
		var col := (GOOD if share >= 0.999 else MID) if lit else Color(1, 1, 1, 0.06)
		draw_rect(Rect2(bar.position.x + k * (sw + gap), bar.position.y + 2.0, sw, bar.size.y - 4.0), col)

func _draw_se_exp():
	_text(mono, _txt('modifier_expires_label').to_upper(), Vector2(0, 11), 10, DIM, 1.5)

func _draw_se_fx():
	_rail('modifier_effect_list')

# ----- the go-to box

func _draw_gt_win():
	_head(words['OPENHOI_GT_TITLE'], GW)
	var fr := Rect2(18, HEAD_H + 12.0, GW - 36.0, 42)
	_field(fr, String(_st('goto_edit').get('text', '')), '')
	_i_glass(Vector2(fr.position.x + 20.0, fr.get_center().y), Color(LIT, 0.9))
	if String(_st('goto_edit').get('text', '')) == '':
		_text(mono, words['OPENHOI_GT_HINT'].to_upper(), Vector2(fr.position.x + 40.0, fr.get_center().y + 4.0), 10, OFF, 1.5)
	var top := HEAD_H + 66.0
	_recess(Rect2(12, top, GW - 24.0, GH - top - 66.0), 8.0, 0.55)
	_rail('provinces')
	var fy := GH - 62.0
	draw_line(Vector2(14, fy), Vector2(GW - 14.0, fy), Color(1, 1, 1, 0.05), 1.0)
	var gr := _r('goto')
	if gr.size.x > 0.0:
		var s := _st('goto')
		var t: float = light.get('goto', 0.0)
		var off2: bool = s.get('disabled', false)
		_key(gr, _plain(_txt('goto')).to_upper(), t, off2, s.get('held', false), false, 13)
		if not off2:
			draw_rect(Rect2(gr.position.x, gr.position.y + 6.0, 2.0, gr.size.y - 12.0), Color(LIT, 0.7 + 0.3 * t))
			_chevron(Vector2(gr.end.x - 16.0, gr.get_center().y - 1.5 * t), 1.0, Color(LIT, 0.8 + 0.2 * t))
	_key_for('cancel', '', false, 13)

func _draw_gt_row():
	var r := Rect2(0, 1, GRW, GRH - 2.0)
	var t: float = light.get('game', 0.0)
	_strip(r, t)
	_text(text_font, _clip(text_font, _txt('game'), GRW - 44.0, 17), Vector2(12, 24), 17, REST.lerp(WHITE, t))
	if t > 0.01:
		_chevron(Vector2(GRW - 16.0, r.get_center().y), 1.0, Color(LIT, t))
'''

TABS_PART = r'''
func _publish_tab():
	Engine.set_meta('bi_se_events', int(_st('event_tab').get('frame', 0)) == 1)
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


def gd_list(name, size):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"', 'openhoi_size': size})


def plate():
    return '\n'.join(['[node name="Panel" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n' + \
        '\n'.join(['[node name="Catch" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 0']) + '\n\n'


SIZES = {'bp_row': (352, 48), 'se_row': (856, 112), 'se_line': (356, 19), 'gt_row': (300, 34)}

SCENES = [
    ('battleplans_window', 'bp_window.tscn', 'bp_win', 'The battle plans window'),
    ('battleplan_entry', 'bp_row.tscn', 'bp_row', "A plan's row of the battle plans window"),
    ('battleplans_window/tools', 'bp_tools.tscn', 'bp_tools', "The battle plans' tools"),
    ('tools/options_window', 'bp_options.tscn', 'bp_options', "A battle plan tool's options"),
    ('battleplans_window/text_prompt_window', 'bp_text.tscn', 'bp_text', "The battle plans' text prompt"),
    ('battleplans_window/actions_list_current', 'bp_actions.tscn', 'bp_acts', "The battle plans' actions"),
    ('battleplans_window/actions_list_historical', 'bp_actions.tscn', 'bp_acts', "The battle plans' actions"),
    ('battleplans_window/actions_list_saved', 'bp_actions.tscn', 'bp_acts', "The battle plans' actions"),
    ('openhoi_plan_pen', 'bp_pen.tscn', 'bp_pen', "The battle plans' pen key"),
    ('modifier_window', 'se_window.tscn', 'se_win', 'The Strategic Effects window'),
    ('modifier_entry', 'se_row.tscn', 'se_row', "A row of the Strategic Effects window"),
    ('openhoi_modifier_tabs', 'se_tabs.tscn', 'se_tabs', "The Strategic Effects window's tabs"),
    ('openhoi_modifier_search', 'se_search.tscn', 'se_search', "The Strategic Effects window's search"),
    ('openhoi_modifier_expiry', 'se_expiry.tscn', 'se_exp', "When an event's effect ends"),
    ('openhoi_modifier_effects', 'se_effects.tscn', 'se_fx', "A strategic effect's values"),
    ('openhoi_modifier_effect_line', 'se_line.tscn', 'se_line', "A line of a strategic effect's values"),
    ('goto_box', 'gt_window.tscn', 'gt_win', 'The go-to box'),
    ('goto_box/save_game_entry', 'gt_row.tscn', 'gt_row', "A province's row of the go-to box"),
]


def bodies():
    b = {}
    b['bp_win'] = (plate() + ''.join(gd_bare(n) for n in ['close_button', 'tab_current', 'tab_historical', 'tab_saved',
                                                          'save_confirm', 'save_cancel'])
                   + gd_shown('save_editbox', {'openhoi_picture': 'false'})
                   + gd_list('listbox_plans', 'Vector2(356, 230)')
                   + ''.join(gd_shown(n) for n in ['actions_list_current', 'actions_list_historical', 'actions_list_saved',
                                                   'text_prompt_window', 'tools']))
    b['bp_row'] = (gd_bare('background_button') + gd_shown('flag') + gd_bare('title') + gd_bare('file_path')
                   + gd_bare('visibility') + gd_bare('share_with_allies'))
    b['bp_tools'] = ''.join(gd_bare(n) for n in ['select', 'arrows', 'borders', 'icons', 'colors', 'text', 'erase', 'marker']) \
        + gd_shown('options_window')
    b['bp_options'] = gd_bare('openhoi_option_keys') + gd_bare('marker')
    b['bp_text'] = gd_shown('text_editbox', {'openhoi_picture': 'false'}) + gd_bare('apply')
    b['bp_acts'] = ''.join(gd_bare(n) for n in ['new_plan', 'remove_plan', 'save_plan', 'rename_plan', 'load_plan', 'delete_plan'])
    b['bp_pen'] = gd_bare('pen')
    b['se_win'] = plate() + gd_bare('close_button') + gd_list('modifier_list', 'Vector2(870, 600)')
    b['se_row'] = (gd_bare('modifier_entry_bg') + gd_shown('modifier_strip') + gd_bare('modifier_name')
                   + gd_shown('modifier_effect') + gd_bare('modifier_info') + gd_bare('modifier_progress')
                   + gd_bare('modifier_status'))
    b['se_tabs'] = gd_bare('strategic_tab') + gd_bare('event_tab')
    # The box types and keeps the keyboard as the engine has it; its text drawn by the engine in the file's font (made
    # light in modifiertabs.gui), its field and hint here.
    b['se_search'] = gd_bare('search_hint') + gd_shown('search_text', {'openhoi_picture': 'false'})
    b['se_exp'] = gd_bare('modifier_expires_label') + gd_shown('modifier_expires_date')
    b['se_fx'] = gd_list('modifier_effect_list', 'Vector2(360, 88)')
    b['se_line'] = gd_shown('modifier_effect_line')
    b['gt_win'] = (plate() + gd_bare('goto') + gd_bare('cancel') + gd_shown('goto_edit', {'openhoi_picture': 'false'})
                   + gd_list('provinces', 'Vector2(310, 250)'))
    b['gt_row'] = gd_bare('game')
    return b


def write(out, fname, kind, what, body):
    script = SCRIPT
    if kind == 'se_tabs':
        # The tabs say which is chosen for the window's title.
        script = script.replace("\t\t'se_tabs':\n\t\t\treturn '%d|%s' % [_held(), _st('strategic_tab').get('frame', 0)]",
                                "\t\t'se_tabs':\n\t\t\t_publish_tab()\n\t\t\treturn '%d|%s' % [_held(), _st('strategic_tab').get('frame', 0)]") + TABS_PART
    src = esc(script.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    size = SIZES.get(kind)
    meta = f'metadata/openhoi_size = Vector2({size[0]}, {size[1]})' if size else ''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_dk"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_dk")
{meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


WORDS = [
    ('OPENHOI_DESK_KICKER', 'Black Ice'), ('OPENHOI_BP_TITLE', 'Battle plans'), ('OPENHOI_BP_SAVED', 'Saved'),
    ('OPENHOI_BP_NAME_HINT', 'Name the plan'), ('OPENHOI_BP_TEXT_HINT', 'Words to put on the map'),
    ('OPENHOI_BP_NO_FILE', 'Not saved'), ('OPENHOI_SE_IN_FORCE', 'In force'), ('OPENHOI_SE_NOT_IN_FORCE', 'Not in force'),
    ('OPENHOI_GT_TITLE', 'Go to province'), ('OPENHOI_GT_HINT', 'A name or a number'), ('OPENHOI_GT_FOUND', 'Provinces'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/desk.csv')
    lines = ["#The battle plans', Strategic Effects' and go-to box's own words for OpenHOI3 (interface/openhoi/scenes/bp_*, "
             "se_*, gt_*; make_desk_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    written = set()
    for window, fname, kind, what in SCENES:
        if fname not in written:
            write(out, fname, kind, what, b[kind])
            written.add(fname)
    write_words(root)
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN desk (make_desk_scenes.py)'
    end = '# END desk'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f)
                       for w, f, _, _ in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    # The DDS era's fades taken out of windows.txt: a scene moves itself, and an engine motion reads the screen.
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    for name in ('battleplans_window', 'modifier_window', 'goto_box'):
        head = 'window_motion = {' + nl + '\twindow = "%s"' % name
        while head in raw:
            start = raw.index(head)
            stop = raw.index(nl + '}' + nl, start) + len(nl + '}' + nl)
            raw = raw[:start] + raw[stop:]
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(written), 'scenes')


if __name__ == '__main__':
    main()
