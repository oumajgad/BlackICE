"""The leader window, its rows, its trait filter and its search as scenes (2026-12-20):

  the window        beside the unit panel, under the tabs: the unit's leader as a card (portrait, name, skill with
                    his max, rank as stars, traits, promote / demote), the sort keys and the search and filter keys,
                    the search strip when it is open, the list, and at its foot No leader, Unassign all and the
                    auto-assign switch
  a leader's row    portrait, name, traits, skill, rank, where he is deployed, promote / demote; the whole row
                    chooses him, dimmed where the unit may not take him
  the trait filter  a card beside the window: a tick for each trait
  the search        a strip under the sort keys: the text, and Names / Traits / Deployed

Scenes written (interface/openhoi/scenes/):
  ld_panel.tscn   leader_selection_panel          ld_row.tscn     leader_entry_land, _naval, _air
  ld_filter.tscn  leader_trait_filters            ld_frow.tscn    leader_trait_filter_entry
  ld_key.tscn     openhoi_leader_search_button    ld_search.tscn  openhoi_leader_search
  ld_deploy.tscn  openhoi_leader_deployment

Usage: python make_leader_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/unitpanel.gui or
# interface/openhoi/leadersearch.gui (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_leader_scenes.py - change
# that, not this). The engine builds the elements it binds by name in the nodes of their names here: bare ones have
# their faces drawn by this script from how each stands (window.StateOf), the rest are the game's own pictures.

const KIND := '@KIND@'
const LW := 700.0         # the window
const RW := 668.0         # a row
const RH := 80.0          # a row's height
const FW := 300.0         # the trait filter
const TOPG := 104.0       # the window's top on the screen, under the tabs
const HEAD_H := 132.0     # the leader's card
const BAR_Y := 142.0      # the sort keys
const SEARCH_H := 70.0    # the search strip, where it is open
const FOOT_H := 64.0
const SORTS := ['sort_name', 'sort_skill', 'sort_rank', 'sort_traits']
const WORDS := ['OPENHOI_LD_TITLE', 'OPENHOI_LD_COMMANDS', 'OPENHOI_LD_NONE', 'OPENHOI_LD_SKILL', 'OPENHOI_LD_RANK',
	'OPENHOI_LD_FILTER', 'OPENHOI_LD_SEARCH', 'OPENHOI_LD_FILTER_TITLE', 'OPENHOI_LD_SEARCH_HINT', 'OPENHOI_LD_DEPLOYED',
	'OPENHOI_LD_CANNOT']

var lit_names := []
var last_sig := ''
var sig_wait := 0.0
var come := 0.0
var motion: Tween
var going := false
var any_lit := false
var rail_hover := false   # the pointer over the list's rail
var rail_held := false    # the rail pressed and dragged
var grab := 0.0           # where on the thumb it was taken
var last_offset := -1.0   # how far the list was scrolled when last drawn
var off := Vector2.ZERO   # where the scene stands in its window: the window keeps the file's place, the scene moves
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, WORDS)

func _ready():
	_collect(self)
	match KIND:
		'panel': lit_names = ['promote', 'demote', 'sort_name', 'sort_skill', 'sort_rank', 'sort_traits', 'back_button',
			'noleader_button', 'removeall_button', 'auto_assign', 'filter_traits']
		'row':
			lit_names = ['leader_button', 'promote', 'demote']
			# The portrait lies over the row's key and takes the mouse for its tooltip: a click on it chooses him as a click
			# on the rest of the row does.
			var over = el.get('photo')
			if over != null:
				over.gui_input.connect(_pass_press)
		'frow': lit_names = ['background']
		'key': lit_names = ['search']
		'search': lit_names = ['search_names', 'search_traits', 'search_deployed']

func _pass_press(ev):
	var key = el.get('leader_button')
	if key != null and ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		key.Click(ev)
		accept_event()

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: the window and the filter from the left beside what they stand by, faded in.

func _moves() -> bool:
	return KIND in ['panel', 'filter']

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	if KIND == 'filter':
		Engine.set_meta('bi_ld_filter_open', is_visible_in_tree())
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
	motion.tween_property(self, 'come', 0.0, 0.26).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func openhoi_going() -> float:
	if not _moves():
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'come', 1.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_callback(func(): going = false)
	return 0.19

func _apply_come():
	if not _moves() or window == null:
		return
	var g: Vector2 = window.global_position
	if KIND == 'panel':
		# Beside the unit panel, wherever it stands (its scene publishes its right edge), under the tabs.
		var right: float = Engine.get_meta('bi_up_right', g.x - 10.0)
		off = Vector2(right + 10.0 - g.x, TOPG - g.y)
		Engine.set_meta('bi_ld_right', right + 10.0 + LW)
	else:
		off = Vector2(Engine.get_meta('bi_ld_right', g.x) + 10.0 - g.x, TOPG - g.y)
	position = off + Vector2(-34.0 * come, 0)
	modulate.a = 1.0 - come
	_place_search()

# The search's key and strip are the leader window's own children, not the scene's: they are put where the scene stands
# each frame, so they go with it when the unit panel beside it moves.
func _place_search():
	if KIND != 'panel':
		return
	var key = _search_key()
	if key != null:
		key.position = position + Vector2(LW - 18.0 - 96.0 - 8.0 - 48.0, BAR_Y)
	var s = _search_window()
	if s != null:
		s.position = position + Vector2(18, BAR_Y + 44.0)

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
	# The list scrolled by the wheel, eased, or by the rail: the rail drawn again each frame it moves.
	var lst = el.get('leaderlist') if KIND == 'panel' else (el.get('filterslist') if KIND == 'filter' else null)
	if lst != null:
		var o: float = float(lst.ScrolledOffset)
		if o != last_offset:
			last_offset = o
			moved = true
		var to := 1.0 if rail_hover or rail_held else 0.0
		var v: float = light.get('rail', 0.0)
		if v != to:
			light['rail'] = to if absf(to - v) < 0.02 else v + (to - v) * minf(1.0, delta * 14.0)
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

func _near() -> bool:
	var m: Vector2 = get_global_transform_with_canvas().affine_inverse() * get_viewport().get_mouse_position()
	return Rect2(Vector2(-8, -8), _extent() + Vector2(16, 16)).has_point(m)

func _extent() -> Vector2:
	match KIND:
		'panel': return Vector2(LW, _height())
		'row': return Vector2(RW, RH)
		'filter': return Vector2(FW, _filter_height())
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
		'panel':
			return '%s|%s|%s|%s|%s|%d|%s|%.0f' % [_txt('selected_leader_name'), _txt('selected_leader_skill'),
				_st('selected_leader_rank').get('frame', 0), _st('auto_assign').get('checked', false), _search_open(),
				_held(), Engine.get_meta('bi_ld_sort', '') + str(Engine.get_meta('bi_ld_filter_open', false)) + str(_st('leaderlist').get('value', 0.0)), get_viewport_rect().size.y]
		'row':
			return '%s|%s|%s|%s|%d|%s' % [_txt('leader_name'), _txt('leader_skill'), _st('leader_rank').get('frame', 0),
				_st('leader_rank').get('shown', false), _held(), _deployed()]
		'frow':
			return '%s|%s|%d' % [_txt('trait_name'), _st('background').get('checked', false), _held()]
		'filter':
			return '%s|%.0f' % [_st('filterslist').get('value', 0.0), get_viewport_rect().size.y]
		'key':
			return '%d|%s' % [_held(), _st('search').get('hovered', false)]
		'search':
			return '%d|%s|%s|%s|%s' % [_held(), _st('search_names').get('checked', false), _st('search_traits').get('checked', false),
				_st('search_deployed').get('checked', false), _txt('search_text')]
		'deploy':
			return '%s|%s' % [_txt('deployed_unit'), _txt('deployed_location')]
	return ''

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _height() -> float:
	return get_viewport_rect().size.y - TOPG - 24.0

func _filter_height() -> float:
	return minf(_height(), 620.0)

func _search_window():
	return window.get_node_or_null('openhoi_leader_search') if KIND == 'panel' else null

func _search_key():
	return window.get_node_or_null('openhoi_leader_search_button') if KIND == 'panel' else null

func _search_open() -> bool:
	var s = _search_window()
	return s != null and s.visible

func _deployed() -> bool:
	var d = window.get_node_or_null('openhoi_leader_deployment') if KIND == 'row' else null
	return d != null and d.visible

func _list_top() -> float:
	return BAR_Y + 46.0 + (SEARCH_H if _search_open() else 0.0)

# A box of the game's pictures at a point, enlarged: its width given by its host's openhoi_size.
func _scaled(e, at: Vector2, k: float):
	if e == null:
		return
	e.scale = Vector2(k, k)
	_put(e, at)

# The sort keys say which way the list is sorted: the engine keeps that for the run, the scene follows its presses.
func _hook_sorts():
	if KIND != 'panel' or has_meta('hooked'):
		return
	for n in SORTS:
		var k = el.get(n)
		if k != null:
			k.gui_input.connect(_sort_pressed.bind(n, k))
			set_meta('hooked', true)

# Only a release on the key sorts, as the engine's key does: let go elsewhere and the arrow stays.
func _sort_pressed(ev, n: String, k: Control):
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and not ev.pressed and Rect2(Vector2.ZERO, k.size).has_point(ev.position):
		var cur: String = Engine.get_meta('bi_ld_sort', 'sort_name|0')
		if cur.begins_with(n + '|'):
			Engine.set_meta('bi_ld_sort', n + ('|0' if cur.ends_with('|1') else '|1'))
		else:
			Engine.set_meta('bi_ld_sort', n + '|0')
		last_sig = ''

func _lay_out():
	_hook_sorts()
	match KIND:
		'panel':
			var h := _height()
			_catch_plate(Rect2(0, 0, LW, h))
			_put(el.get('back_button'), Vector2(LW - 18.0 - 36.0, 14), Vector2(36, 34))
			_fit_in(el.get('selected_photo'), Rect2(18, 20, 76, 98))
			_scaled(el.get('selected_leader_traits'), Vector2(122, 80), 1.3)
			_fit_in(el.get('gaintrait_info'), Rect2(LW - 18.0 - 36.0 - 44.0, 16, 30, 30))
			_put(el.get('promote'), Vector2(LW - 18.0 - 100.0, 78), Vector2(48, 40))
			_put(el.get('demote'), Vector2(LW - 18.0 - 48.0, 78), Vector2(48, 40))
			# The sort keys, then the search's key and the filter's at the right.
			var xs := [18.0, 252.0, 352.0, 444.0]
			var ws := [226.0, 92.0, 84.0, 84.0]
			for i in range(SORTS.size()):
				_put(el.get(SORTS[i]), Vector2(xs[i], BAR_Y), Vector2(ws[i], 34))
			_put(el.get('filter_traits'), Vector2(LW - 18.0 - 96.0, BAR_Y), Vector2(96, 34))
			_place_search()
			var top := _list_top()
			var list = el.get('leaderlist')
			if list != null:
				_put(list, Vector2(12, top))
				list.Resize(Vector2(RW + 12.0, h - FOOT_H - 8.0 - top))
				_smooth(list)
				_place_rail(list)
			var fy := h - FOOT_H + 14.0
			_put(el.get('noleader_button'), Vector2(18, fy), Vector2(168, 36))
			_put(el.get('removeall_button'), Vector2(194, fy), Vector2(168, 36))
			_put(el.get('auto_assign'), Vector2(388, fy + 6.0), Vector2(46, 24))
		'row':
			_put(el.get('leader_button'), Vector2(0, 2), Vector2(RW - 74.0, RH - 6.0))
			_fit_in(el.get('photo'), Rect2(10, 7, 52, RH - 20.0))
			# The traits' box lays its icons some way under its own top: set high enough that they sit inside the card.
			_scaled(el.get('leader_traits'), Vector2(76, 28), 1.15)
			_fit_in(el.get('gaintrait_info'), Rect2(RW - 74.0 - 30.0, 10, 22, 22))
			_put(el.get('promote'), Vector2(RW - 66.0, 6), Vector2(58, 32))
			_put(el.get('demote'), Vector2(RW - 66.0, 42), Vector2(58, 32))
			var d = window.get_node_or_null('openhoi_leader_deployment')
			if d != null:
				d.position = Vector2(388, 44)
		'filter':
			var h := _filter_height()
			_catch_plate(Rect2(0, 0, FW, h))
			var list = el.get('filterslist')
			if list != null:
				_put(list, Vector2(12, 62))
				list.Resize(Vector2(FW - 18.0, h - 62.0 - 12.0))
				_smooth(list)
				_place_rail(list)
		'frow':
			_put(el.get('background'), Vector2(0, 1), Vector2(FW - 30.0, 32))
		'key':
			_put(el.get('search'), Vector2(0, 0), Vector2(48, 34))
		'search':
			_put(el.get('search_text'), Vector2(16, 15), Vector2(296, 26))
			_put(el.get('search_names'), Vector2(340, 16), Vector2(96, 24))
			_put(el.get('search_traits'), Vector2(440, 16), Vector2(96, 24))
			_put(el.get('search_deployed'), Vector2(540, 16), Vector2(110, 24))

# The list's rail inside the window, over the strip at the list's right where its bare bar takes the mouse: the rows
# end 12 short of the list's edge.
func _rail_in(list_name: String):
	var e = el.get(list_name)
	if e == null or float(e.ScrolledLength) <= float(e.ScrolledRoom) + 0.5:
		return
	var r := _rail_rect(e)
	var t: float = light.get('rail', 0.0)
	draw_rect(Rect2(r.position.x + 5.0, r.position.y + 2.0, 3.0, r.size.y - 4.0), Color(0, 0, 0, 0.55))
	var k := _thumb(e, r)
	draw_rect(Rect2(r.position.x + 5.0 - t, k.x, 3.0 + 2.0 * t, k.y), Color(0.5, 0.5, 0.54, 0.85).lerp(Color(0.8, 0.8, 0.84, 0.95), t))
	draw_rect(Rect2(r.position.x + 5.0 - t, k.x, 3.0 + 2.0 * t, 2.0), LIT)

# Every entry of a list scrolled together by the wheel, eased, a pixel at a time - not a whole row a notch (the engine's
# ScrollFrom with no name).
func _smooth(list):
	if not list.has_meta('bi_smooth'):
		list.set_meta('bi_smooth', true)
		list.ScrollFrom('')

# The rail at the list's right: the strip its rows leave, 14 wide, from its top to its foot, in this scene's terms.
func _rail_rect(list) -> Rect2:
	var r := _rect_of(list)
	return Rect2(r.end.x - 13.0, r.position.y, 13.0, r.size.y)

# The thumb on the rail: where it begins and how long it is.
func _thumb(list, r: Rect2) -> Vector2:
	var length: float = float(list.ScrolledLength)
	var room: float = float(list.ScrolledRoom)
	var span := r.size.y - 4.0
	var h: float = maxf(span * room / maxf(length, 1.0), 28.0)
	var y: float = r.position.y + 2.0 + (span - h) * (float(list.ScrolledOffset) / maxf(length - room, 1.0))
	return Vector2(y, h)

# A control over the rail that takes the pointer: pressed or dragged, the list goes where the thumb is put, at once.
func _place_rail(list):
	var rail: Control = get_node_or_null('Rail')
	if rail == null:
		rail = Control.new()
		rail.name = 'Rail'
		rail.mouse_filter = Control.MOUSE_FILTER_STOP
		rail.mouse_default_cursor_shape = Control.CURSOR_ARROW
		add_child(rail)
		rail.gui_input.connect(_rail_input.bind(list))
		rail.mouse_entered.connect(func(): rail_hover = true)
		rail.mouse_exited.connect(func(): rail_hover = false)
	var r := _rail_rect(list)
	rail.position = r.position
	rail.size = r.size
	rail.visible = float(list.ScrolledLength) > float(list.ScrolledRoom) + 0.5

func _rail_input(ev, list):
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		rail_held = ev.pressed
		if ev.pressed:
			var k := _thumb(list, _rail_rect(list))
			var at: float = ev.position.y + _rail_rect(list).position.y
			# Grabbed by the thumb it keeps its hold where it was taken; pressed off it, the thumb's middle comes there.
			grab = at - k.x if at >= k.x and at <= k.x + k.y else k.y * 0.5
			_rail_to(list, at)
		accept_event()
	elif ev is InputEventMouseMotion and rail_held:
		_rail_to(list, ev.position.y + _rail_rect(list).position.y)
		accept_event()

func _rail_to(list, at: float):
	var r := _rail_rect(list)
	var k := _thumb(list, r)
	var span := r.size.y - 4.0 - k.y
	var share := clampf((at - grab - r.position.y - 2.0) / maxf(span, 1.0), 0.0, 1.0)
	list.ScrollToOffset(share * maxf(float(list.ScrolledLength) - float(list.ScrolledRoom), 0.0), false)
	queue_redraw()

# The window stands free beside the unit panel: a card with its edges and shadow on every side. The plate takes no
# click; a catcher as large as the window keeps clicks off the map.
func _catch_plate(r: Rect2):
	var p = plates.get('Panel')
	if p != null:
		var sh := 22.0
		p.position = r.position - Vector2(sh, sh)
		p.size = r.size + Vector2(sh, sh) * 2.0
		p.material.set_shader_parameter('size', p.size)
		p.material.set_shader_parameter('open', Vector4(1, 1, 1, 1))
		p.material.set_shader_parameter('shadow', sh)
		p.material.set_shader_parameter('cut', 24.0)
		p.material.set_shader_parameter('corner', 1.0)
		if p.mouse_filter != Control.MOUSE_FILTER_IGNORE:
			p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var c = get_node_or_null('Catch')
	if c != null:
		c.position = r.position
		c.size = r.size

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'panel': _draw_panel()
		'row': _draw_row()
		'filter': _draw_filter()
		'frow': _draw_frow()
		'key': _draw_key()
		'search': _draw_search()
		'deploy': _draw_deploy()

# A rank as stars, as many lit as it is, of four.
func _stars(c: Vector2, rank: int, r: float, lit: Color):
	for i in range(4):
		var p := c + Vector2((i - 1.5) * r * 2.3, 0)
		var pts := PackedVector2Array()
		for k in range(10):
			var a := -PI / 2.0 + k * PI / 5.0
			var rr := r if k % 2 == 0 else r * 0.45
			pts.append(p + Vector2(cos(a), sin(a)) * rr)
		draw_colored_polygon(pts, lit if i < rank else Color(1, 1, 1, 0.07))

# A chevron up or down in a key: promote, demote.
func _rank_key(n: String, up: bool):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var s := _st(n)
	var t: float = light.get(n, 0.0)
	_key(r, '', t, s.get('disabled', false), s.get('held', false))
	var c := r.get_center() - Vector2(0, 1.5 * t)
	var col := OFF if s.get('disabled', false) else (GOOD if up else BAD).lerp(WHITE, t * 0.5)
	var d := -1.0 if up else 1.0
	for k in range(2):
		var y := c.y + d * (k * 6.0 - 3.0)
		draw_polyline(PackedVector2Array([Vector2(c.x - 7.0, y - d * 4.0), Vector2(c.x, y + d * 1.0), Vector2(c.x + 7.0, y - d * 4.0)]), col, 2.0)

# A skill as the window writes it, 2 (8): the skill large, his max small beside it.
func _skill(raw: String, at: Vector2, px: int, colour: Color):
	var s := _plain(raw)
	var cut := s.find(' (')
	var main := s if cut < 0 else s.substr(0, cut)
	var rest := '' if cut < 0 else s.substr(cut)
	_text(mono, main, at, px, colour, 0.0)
	if rest != '':
		_text(mono, rest, at + Vector2(_width(mono, main, px, 0.0) + 4.0, 0), int(px * 0.6), DIM, 0.0)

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

func _draw_panel():
	var h := _height()
	# The leader's card: his portrait in a recess, the kicker, his name, his skill, his rank, his traits.
	_recess(Rect2(14, 16, 84, 106), 6.0, 0.95)
	draw_rect(Rect2(112, 20, 3, 22), RED)
	_text(mono, words['OPENHOI_LD_COMMANDS'].to_upper(), Vector2(124, 30), 10, DIM, 2.5)
	var name := _txt('selected_leader_name')
	var none: bool = name == '' or _st('selected_leader_rank').get('frame', 0) == 0 and _plain(_txt('selected_leader_skill')) == '0'
	var shown_name: String = (name if name != '' else words['OPENHOI_LD_NONE']).to_upper()
	# The name in the room left of the skill: smaller as it grows, and on two lines where even so it would run into it.
	var room := LW - 18.0 - 100.0 - 150.0 - 16.0 - 122.0
	var px := _fit(stencil, shown_name, room, 30, 20, 1.2)
	var ink := WHITE if not none else REST
	if _width(stencil, shown_name, px, 1.2) <= room:
		_text(stencil, shown_name, Vector2(122, 64), px, ink, 1.2)
	else:
		var lines := _wrap(stencil, shown_name, room - 8.0, 20)
		for i in range(mini(lines.size(), 2)):
			_text(stencil, lines[i], Vector2(122, 56 + i * 24), 20, ink, 1.2)
	_text(mono, words['OPENHOI_LD_SKILL'].to_upper(), Vector2(LW - 18.0 - 100.0 - 150.0, 30), 9, DIM, 2.0)
	_skill(_txt('selected_leader_skill'), Vector2(LW - 18.0 - 100.0 - 150.0, 60), 26, WHITE)
	_stars(Vector2(LW - 18.0 - 100.0 - 32.0, 70), int(_st('selected_leader_rank').get('frame', 0)), 6.5, MID)
	_rank_key('promote', true)
	_rank_key('demote', false)
	_close_key('back_button')
	draw_line(Vector2(14, HEAD_H), Vector2(LW - 14.0, HEAD_H), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(14, HEAD_H), Vector2(70, HEAD_H), RED, 1.0)
	# The sort keys: the one the list is sorted by lit, its way shown by a chevron.
	var sorted: String = Engine.get_meta('bi_ld_sort', 'sort_name|0')
	var labels := ['NAME', 'SKILL', 'RANK', 'TRAITS']
	for i in range(SORTS.size()):
		var n: String = SORTS[i]
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var on: bool = sorted.begins_with(n + '|')
		var t: float = light.get(n, 0.0)
		var label: String = _plain(_txt(n))
		if label == '':
			label = labels[i]
		_key(r, label.to_upper(), t, false, _st(n).get('held', false), on, 12)
		if on:
			var down: bool = sorted.ends_with('|1')
			_vchevron(Vector2(r.end.x - 14.0, r.get_center().y), 1.0 if down else -1.0, LIT)
	var fr := _r('filter_traits')
	if fr.size.x > 0.0:
		_key(fr, words['OPENHOI_LD_FILTER'].to_upper(), light.get('filter_traits', 0.0), false, _st('filter_traits').get('held', false),
			Engine.get_meta('bi_ld_filter_open', false), 12)
	# The list's well, its rail; the foot.
	var top := _list_top()
	_recess(Rect2(10, top - 6.0, LW - 20.0, h - FOOT_H - top), 8.0, 0.55)
	_rail_in('leaderlist')
	var fy := h - FOOT_H
	draw_line(Vector2(14, fy), Vector2(LW - 14.0, fy), Color(1, 1, 1, 0.06), 1.0)
	_key_for('noleader_button', '', false, 12)
	var rr := _r('removeall_button')
	if rr.size.x > 0.0:
		var t2: float = light.get('removeall_button', 0.0)
		_key(rr, _plain(_txt('removeall_button')).to_upper(), t2, false, _st('removeall_button').get('held', false), false, 12)
		draw_rect(Rect2(rr.position.x, rr.position.y + 6.0, 2.0, rr.size.y - 12.0), Color(BAD, 0.7 + 0.3 * t2))
	var sw := _r('auto_assign')
	if sw.size.x > 0.0:
		var on2: bool = _st('auto_assign').get('checked', false)
		var t3: float = light.get('auto_assign', 0.0)
		var track := Rect2(sw.position.x, sw.position.y + 2.0, 44.0, 20.0)
		draw_colored_polygon(_cut(track, 4.0), Color(0.012, 0.012, 0.016, 0.92).lerp(Color(0.2, 0.05, 0.04, 0.95), 1.0 if on2 else 0.0))
		var knob := Rect2(track.position.x + (24.0 if on2 else 2.0), track.position.y + 2.0, 18.0, 16.0)
		draw_colored_polygon(_cut(knob, 3.0), (LIT if on2 else Color(0.3, 0.3, 0.33)).lerp(WHITE, t3 * 0.3))
		_text(mono, _plain(_txt('assign_label')).to_upper(), Vector2(sw.position.x + 56.0, sw.position.y + 17.0), 12, (WHITE if on2 else REST).lerp(WHITE, t3), 1.0)

func _draw_row():
	var s := _st('leader_button')
	var t: float = light.get('leader_button', 0.0)
	var cannot: bool = s.get('disabled', false)
	var r := Rect2(0, 2, RW - 74.0, RH - 6.0)
	# A card lifted off the list's well: its shadow under it, lighter iron than the well, its edge drawn round.
	draw_colored_polygon(_cut(Rect2(r.position + Vector2(0, 3), r.size), 7.0), Color(0, 0, 0, 0.45))
	var card := _cut(r, 7.0)
	draw_colored_polygon(card, Color(0.112, 0.115, 0.128, 0.98).lerp(Color(0.18, 0.105, 0.09, 0.99), t))
	var ring := card.duplicate()
	ring.append(card[0])
	draw_polyline(ring, Color(1, 1, 1, 0.11 + 0.1 * t), 1.0)
	draw_rect(Rect2(r.position + Vector2(1, 1), Vector2(r.size.x - 8.0, 1.0)), Color(1, 1, 1, 0.07 + 0.05 * t))
	draw_rect(Rect2(r.position.x, r.position.y + 6.0, 2.0, r.size.y - 12.0), Color(LIT, t) if not cannot else Color(1, 1, 1, 0.08))
	_recess(Rect2(7, 5, 58, RH - 14.0), 5.0, 0.9)
	var name := _txt('leader_name')
	var tone := (REST if cannot else WHITE.lerp(Color(1, 0.95, 0.9), t))
	_text(text_font, _clip(text_font, name, 290.0, 20), Vector2(76, 30), 20, tone)
	if cannot:
		_text(mono, words['OPENHOI_LD_CANNOT'].to_upper(), Vector2(76 + minf(_width(text_font, name, 20, 0.0), 290.0) + 12.0, 29), 9, OFF, 1.5)
	# Skill and rank in their columns at the right of the name.
	_skill(_txt('leader_skill'), Vector2(392, 32), 24, OFF.lerp(REST, 0.6) if cannot else WHITE)
	_stars(Vector2(530, 24), int(_st('leader_rank').get('frame', 0)) if _st('leader_rank').get('shown', false) else 0, 6.0, MID if not cannot else DIM)
	_rank_key('promote', true)
	_rank_key('demote', false)
	if cannot:
		draw_colored_polygon(_cut(r, 7.0), Color(0, 0, 0, 0.32))

func _draw_filter():
	var h := _filter_height()
	draw_rect(Rect2(14, 18, 3, 24), RED)
	_text(stencil, words['OPENHOI_LD_FILTER_TITLE'].to_upper(), Vector2(26, 40), 22, WHITE, 1.4)
	_recess(Rect2(8, 56, FW - 16.0, h - 64.0), 7.0, 0.55)
	_rail_in('filterslist')

func _draw_frow():
	var r := Rect2(0, 1, FW - 30.0, 32)
	var t: float = light.get('background', 0.0)
	var on: bool = _st('background').get('checked', false)
	_strip(r, t)
	var box := Rect2(8, 8, 18, 18)
	draw_colored_polygon(_cut(box, 3.0), Color(0.012, 0.012, 0.016, 0.95))
	draw_rect(box, Color(1, 1, 1, 0.12 + 0.2 * t), false, 1.0)
	if on:
		draw_polyline(PackedVector2Array([Vector2(11, 17), Vector2(15, 22), Vector2(23, 11)]), LIT, 2.5)
	_text(text_font, _clip(text_font, _txt('trait_name'), FW - 80.0, 17), Vector2(36, 23), 17, (WHITE if on else REST).lerp(WHITE, t))

func _draw_key():
	var r := _r('search')
	if r.size.x <= 0.0:
		return
	var t: float = light.get('search', 0.0)
	var open: bool = window.get_parent() != null and window.get_parent().get_node_or_null('openhoi_leader_search') != null and window.get_parent().get_node('openhoi_leader_search').visible
	_key(r, '', t, false, _st('search').get('held', false), open)
	var c := r.get_center() + Vector2(-2, -2 - 1.5 * t)
	var col := (WHITE if open else REST).lerp(WHITE, t)
	draw_arc(c, 7.0, 0.0, TAU, 20, col, 2.0)
	draw_line(c + Vector2(5, 5), c + Vector2(11, 11), col, 2.5)

func _draw_search():
	var r := Rect2(0, 0, RW, SEARCH_H - 10.0)
	draw_colored_polygon(_cut(r, 7.0), Color(0.05, 0.052, 0.06, 0.96))
	draw_rect(Rect2(r.position.x, r.position.y + 6.0, 2.0, r.size.y - 12.0), RED)
	var tr := Rect2(10, 10, 308, 36)
	draw_colored_polygon(_cut(tr, 5.0), Color(0.012, 0.012, 0.016, 0.95))
	draw_rect(Rect2(tr.position.x, tr.end.y - 1.0, tr.size.x, 1.0), Color(LIT, 0.6))
	var typed: String = String(_st('search_text').get('text', ''))
	if typed == '':
		_text(mono, words['OPENHOI_LD_SEARCH_HINT'].to_upper(), Vector2(20, 33), 11, OFF, 1.5)
	for n in ['search_names', 'search_traits', 'search_deployed']:
		var k := _r(n)
		if k.size.x <= 0.0:
			continue
		var on: bool = _st(n).get('checked', false)
		var t: float = light.get(n, 0.0)
		var box := Rect2(k.position.x, k.position.y + 2.0, 20, 20)
		draw_colored_polygon(_cut(box, 3.0), Color(0.012, 0.012, 0.016, 0.95))
		draw_rect(box, Color(1, 1, 1, 0.12 + 0.25 * t), false, 1.0)
		if on:
			draw_polyline(PackedVector2Array([box.position + Vector2(4, 10), box.position + Vector2(8, 15), box.position + Vector2(16, 4)]), LIT, 2.5)
		_text(mono, _plain(_txt(n + '_label')).to_upper(), Vector2(box.end.x + 8.0, box.position.y + 15.0), 11, (WHITE if on else REST).lerp(WHITE, t), 1.0)

func _draw_deploy():
	var unit := _txt('deployed_unit')
	if unit == '':
		return
	draw_rect(Rect2(-12, 2, 2, 26), Color(0.62, 0.8, 0.95, 0.7))
	_text(text_font, _clip(text_font, unit, 196.0, 14), Vector2(0, 13), 14, Color(0.62, 0.8, 0.95))
	_text(mono, _clip(mono, _txt('deployed_location').to_upper(), 196.0, 10), Vector2(0, 28), 10, DIM, 1.0)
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


SIZES = {'row': (668, 80), 'frow': (270, 34)}

SCENES = [
    ('leader_selection_panel', 'ld_panel.tscn', 'panel', 'The window a leader is chosen in'),
    ('leader_entry_land', 'ld_row.tscn', 'row', "A general's row of the leader window"),
    ('leader_entry_naval', 'ld_row.tscn', 'row', "An admiral's row of the leader window"),
    ('leader_entry_air', 'ld_row.tscn', 'row', "An air marshal's row of the leader window"),
    ('leader_trait_filters', 'ld_filter.tscn', 'filter', "The leader window's trait filter"),
    ('leader_trait_filter_entry', 'ld_frow.tscn', 'frow', "A trait of the leader window's filter"),
    ('openhoi_leader_search_button', 'ld_key.tscn', 'key', "The leader window's search key"),
    ('openhoi_leader_search', 'ld_search.tscn', 'search', "The leader window's search"),
    ('openhoi_leader_deployment', 'ld_deploy.tscn', 'deploy', 'Where a leader of the list is deployed'),
]


def bodies():
    b = {}
    b['panel'] = (plate('Panel') + gd_shown('selected_photo') + gd_bare('selected_leader_name') + gd_bare('selected_leader_skill')
                  + gd_bare('selected_leader_rank') + gd_shown('selected_leader_traits', {'openhoi_size': 'Vector2(330, 32)', 'openhoi_format': '"left"'})
                  + gd_shown('gaintrait_info')
                  + gd_bare('promote') + gd_bare('demote') + ''.join(gd_bare(n) for n in
                  ['sort_name', 'sort_skill', 'sort_rank', 'sort_traits', 'back_button', 'noleader_button',
                   'removeall_button', 'auto_assign', 'assign_label', 'filter_traits'])
                  + gd_list('leaderlist', 'Vector2(682, 480)'))
    b['row'] = (gd_bare('leader_button') + gd_shown('photo') + gd_bare('leader_name') + gd_bare('leader_skill')
                + gd_bare('leader_rank') + gd_shown('leader_traits', {'openhoi_size': 'Vector2(260, 30)', 'openhoi_format': '"left"'})
                + gd_shown('gaintrait_info') + gd_bare('promote')
                + gd_bare('demote'))
    b['filter'] = plate('Panel') + gd_list('filterslist', 'Vector2(282, 500)')
    b['frow'] = gd_bare('background') + gd_bare('trait_name')
    b['key'] = gd_bare('search')
    b['search'] = (''.join(gd_bare(n) for n in ['search_names', 'search_names_label', 'search_traits', 'search_traits_label',
                                                 'search_deployed', 'search_deployed_label'])
                   + gd_shown('search_text', {'openhoi_picture': 'false'}))
    b['deploy'] = gd_bare('deployed_unit') + gd_bare('deployed_location')
    return b


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    size = SIZES.get(kind)
    meta = f'metadata/openhoi_size = Vector2({size[0]}, {size[1]})' if size else ''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_ld"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_ld")
{meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


WORDS = [
    ('OPENHOI_LD_TITLE', 'Leaders'), ('OPENHOI_LD_COMMANDS', 'In command'), ('OPENHOI_LD_NONE', 'No leader'),
    ('OPENHOI_LD_SKILL', 'Skill'), ('OPENHOI_LD_RANK', 'Rank'), ('OPENHOI_LD_FILTER', 'Filter'),
    ('OPENHOI_LD_SEARCH', 'Search'), ('OPENHOI_LD_FILTER_TITLE', 'Trait filter'),
    ('OPENHOI_LD_SEARCH_HINT', 'Type a name or a trait'), ('OPENHOI_LD_DEPLOYED', 'Deployed'),
    ('OPENHOI_LD_CANNOT', 'Rank too high'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/leaders.csv')
    lines = ["#The leader window's own words for OpenHOI3 (interface/openhoi/scenes/ld_*; make_leader_scenes.py). "
             "Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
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
    begin = '# BEGIN leaders (make_leader_scenes.py)'
    end = '# END leaders'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f)
                       for w, f, _, _ in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(written), 'scenes')


if __name__ == '__main__':
    main()
