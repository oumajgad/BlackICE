"""The Statistics window (F7, the ledger) and the Strategic Warfare overview (F8) as scenes (2026-12-20): both a sheet of
iron in the middle of the dimmed screen, rising into place and sinking as they go, by themselves - the engine's fades for
them are taken out of windows.txt.

  The ledger    the header (title, the page's number between its two keys, the close key); at the left an index of
                every page, by its group (overview, economy, politics, military, charts), the page shown lit; at the
                right the page: its table - the columns' heads to sort by, the rows in one scroll with the wheel and a
                rail, figures in mono to the right, the player's own row marked, a leader's row choosing his unit - or
                its four pies as rings with their legends, each slice's words and share on the pointer.
                The engine hands the page over as data (the window's root carries openhoi_draws; CLedgerView.Page()).
  Warfare       the header; the three kinds (naval, air, land) and the three periods as keys; the kind's panel - two
                bands, what they did to us and what we did to them, each a row of cards with its chart drawn here from
                the lines the engine gives (StateOf 'lines'), the totals in mono and the comparison between them; at
                the right the enemies, one row each with its flag, its dates and its line's colour, chosen by a press.

Scenes written (interface/openhoi/scenes/):
  st_ledger.tscn  ledger                st_swm.tscn  swm_window
  st_sub.tscn     swm_window/sub_naval, swm_window/sub_air, swm_window/sub_land
  st_row.tscn     swm_list_entry

Usage: python make_stats_scenes.py <BlackICE checkout>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in the interface files (interface/openhoi/scenes.txt;
# written by tools/openhoi/ui/make_stats_scenes.py - change that, not this).

const KIND := '@KIND@'
var appear := 0.0
var sig_wait := 0.0

# Whether to work out again what the scene draws from: every frame while something moves, else a few times a second -
# the string it is made into is the scene's whole steady cost.
func _look(delta: float, moving: bool) -> bool:
	sig_wait -= delta
	if moving or sig_wait <= 0.0:
		sig_wait = 0.15
		return true
	return false

func _lights_moving() -> bool:
	for n in light:
		var v: float = light[n]
		if v > 0.0 and v < 1.0:
			return true
	return false
var motion: Tween
var going := false
var last_sig := ''
'''

# What the two big windows share: the dimmed screen, the sheet of iron in its middle, rising in and sinking out, its
# header and its close key.
SHEET = r'''
var veil: ColorRect
var sheet: Control
var sheet_w := 1460.0

func _screen() -> Rect2:
	var inv := get_global_transform_with_canvas().affine_inverse()
	var view := get_viewport_rect().size
	return Rect2(inv * Vector2.ZERO, inv.basis_xform(view))

# The sheet: in the screen's middle across, from under the top bar's tabs to near the foot.
func _sheet() -> Rect2:
	var sc := _screen()
	var w: float = min(sheet_w, sc.size.x - 120.0)
	var top: float = sc.position.y + 108.0
	var h: float = sc.end.y - 30.0 - top
	return Rect2(sc.get_center().x - w / 2.0, top + (1.0 - appear) * 28.0, w, h)

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	# While it goes the engine holds it outside its hidden window, which tells it it is shown: its window says.
	if not is_visible_in_tree() or window == null or not window.visible:
		return
	going = false
	_come()

func _come():
	if motion != null:
		motion.kill()
	appear = 0.0
	motion = create_tween()
	motion.tween_property(self, 'appear', 1.0, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_came()

func openhoi_going() -> float:
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'appear', 0.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	return 0.19

# The dimmed screen, the input's sheet and the plate laid where the sheet stands.
func _lay_sheet() -> Rect2:
	modulate.a = appear
	var sc := _screen()
	if veil != null:
		veil.position = sc.position
		veil.size = sc.size
	var s := _sheet()
	if sheet != null:
		sheet.position = s.position
		sheet.size = s.size
	if plates.has('Plate'):
		var p: ColorRect = plates['Plate']
		var shadow := 22.0
		p.position = s.position - Vector2(shadow, shadow)
		p.size = s.size + Vector2(shadow, shadow) * 2.0
		p.material.set_shader_parameter('size', p.size)
		p.material.set_shader_parameter('open', Vector4(1, 1, 1, 1))
		p.material.set_shader_parameter('shadow', shadow)
		p.material.set_shader_parameter('cut', 30.0)
		p.material.set_shader_parameter('corner', 1.0)
	_put(el.get('close_button'), Vector2(s.end.x - 44.0 - 40.0, s.position.y + 26.0), Vector2(40, 40))
	return s

# The sheet's head: a red hairline along its top, the kicker in mono and the title in stencil, a short red line under it.
func _head(s: Rect2, kicker: String, title: String, room: float):
	draw_rect(Rect2(s.position, Vector2(s.size.x - 30.0, 3.0)), RED)
	_text(mono, kicker, Vector2(s.position.x + 36.0, s.position.y + 36.0), 11, Color(LIT, 0.9), 3.0)
	var t := title.to_upper()
	_text(stencil, t, Vector2(s.position.x + 34.0, s.position.y + 84.0), _fit(stencil, t, room, 46, 24, 2.0), WHITE, 2.0)
	draw_line(Vector2(s.position.x + 36.0, s.position.y + 96.0), Vector2(s.position.x + 96.0, s.position.y + 96.0), RED, 2.0)

# The close key: a cross on a key of iron.
func _close_key():
	var r := _r('close_button')
	if r.size.x <= 0.0:
		return
	var t: float = light.get('close_button', 0.0)
	_key(r, '', t, false, _st('close_button').get('held', false))
	var c := r.get_center() - Vector2(0, 1.5 * t)
	var col := REST.lerp(WHITE, t)
	draw_line(c + Vector2(-7, -7), c + Vector2(7, 7), col, 2.0)
	draw_line(c + Vector2(-7, 7), c + Vector2(7, -7), col, 2.0)

# A point of the screen, in this scene's terms, from a control's own event.
func _at(c: Control, e: InputEventMouse) -> Vector2:
	return c.position + e.position

# The screen behind the card, the top bar and every window on the map with it, blurred and darkened, as behind the
# tutorial: a shader reading the screen as copied just before it (VeilCopy).
func _blur_veil():
	if veil == null or veil.material != null:
		return
	var code := char(10).join(PackedStringArray(['shader_type canvas_item;',
		'uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;',
		'varying vec4 tint;',
		'void vertex() { tint = COLOR; }',
		'void fragment() {',
		'	vec2 px = SCREEN_PIXEL_SIZE * 7.0;',
		'	vec3 c = textureLod(screen, SCREEN_UV, 2.5).rgb * 0.4;',
		'	c += textureLod(screen, SCREEN_UV + vec2(px.x, px.y), 2.5).rgb * 0.15;',
		'	c += textureLod(screen, SCREEN_UV + vec2(-px.x, px.y), 2.5).rgb * 0.15;',
		'	c += textureLod(screen, SCREEN_UV + vec2(px.x, -px.y), 2.5).rgb * 0.15;',
		'	c += textureLod(screen, SCREEN_UV + vec2(-px.x, -px.y), 2.5).rgb * 0.15;',
		'	COLOR = vec4(c * 0.42, tint.a);',
		'}']))
	var sh := Shader.new()
	sh.code = code
	var m := ShaderMaterial.new()
	m.shader = sh
	veil.material = m
	veil.color = Color(1, 1, 1, 1)

# The dimmed screen shuts the window when pressed, as clicking off a card does.
func _veil_input(e: InputEvent):
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and appear > 0.9 and not going:
		_shut()
'''

LEDGER = r'''
var ledger
var data := {}
var ver := -1
var titles := []
var rows := []
var units := PackedInt32Array()
var tips := {}
var cols := []
var mine := {}          # the rows that carry the player's name
var col_x0 := []        # where each column stands across the rows, worked out from what it holds
var col_x1 := []
var laid_for := ''
var need := []          # each column's widest cell and head
var clipped := {}       # a row's cells cut to their columns, by row
var off := 0.0          # how far the table is scrolled, in pixels
var want := 0.0
var hover_row := -1
var hover_index := -1
var hover_head := -1
var hover_slice := Vector2i(-1, -1)
var rail_held := false
var rail_from := 0.0
var page_t := 1.0
var page_motion: Tween
var table: Control
var content: Control
var tip: Control
const ROW_H := 32.0
const HEAD_H := 36.0
const GROUPS := [['OPENHOI_LED_OVERVIEW', 0, 5], ['OPENHOI_LED_ECONOMY', 6, 11], ['OPENHOI_LED_POLITICS', 12, 12],
	['OPENHOI_LED_MILITARY', 13, 21], ['OPENHOI_LED_CHARTS', 22, 25]]

func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_LED_TITLE', 'OPENHOI_LED_KICKER', 'OPENHOI_LED_INDEX', 'OPENHOI_LED_OVERVIEW',
		'OPENHOI_LED_ECONOMY', 'OPENHOI_LED_POLITICS', 'OPENHOI_LED_MILITARY', 'OPENHOI_LED_CHARTS', 'OPENHOI_LED_ROWS',
		'OPENHOI_LED_NO_DATA', 'OPENHOI_LED_PAGE', 'OPENHOI_LED_NO_ROWS'])
	ledger = null

func _ready():
	_collect(self)
	veil = get_node_or_null('Veil')
	_blur_veil()
	sheet = get_node_or_null('Sheet')
	table = get_node_or_null('Table')
	content = get_node_or_null('Content')
	tip = get_node_or_null('Tip')
	veil.gui_input.connect(_veil_input)
	sheet.gui_input.connect(func(e): _pointer(sheet, e))
	tip.gui_input.connect(func(e): _pointer(tip, e))
	sheet.mouse_exited.connect(func(): _unhover())

# The screen the window stands under: not there yet as the scene is made.
func _led():
	if ledger == null and window != null:
		ledger = window.get_parent()
	return ledger

func _came():
	# The ledger's tables run to twenty columns: its sheet takes what the screen gives.
	sheet_w = 1760.0
	if _led() != null:
		titles = ledger.Titles()

func _shut():
	if _led() != null:
		ledger.Close()

func _unhover():
	hover_row = -1
	hover_index = -1
	hover_head = -1
	hover_slice = Vector2i(-1, -1)

func _index_rect(s: Rect2) -> Rect2:
	return Rect2(s.position.x + 24.0, s.position.y + 114.0, 318.0, s.size.y - 138.0)

func _main_rect(s: Rect2) -> Rect2:
	return Rect2(s.position.x + 360.0, s.position.y + 114.0, s.size.x - 384.0, s.size.y - 138.0)

# Where the rows stand: under the columns' heads, short of the rail.
func _rows_rect(m: Rect2) -> Rect2:
	return Rect2(m.position.x + 12.0, m.position.y + 48.0 + HEAD_H, m.size.x - 40.0, m.size.y - 60.0 - HEAD_H)

func _pies() -> bool:
	return data.has('pies')

# The page taken from the engine when it has another, the scroll back at the top and the page brought in.
func _take():
	if _led() == null:
		return
	if titles.size() == 0:
		titles = ledger.Titles()
	var v: int = ledger.PageVersion
	if v == ver:
		return
	var turned: bool = ver == -1 or int(data.get('page', -1)) != int(ledger.Page().get('page', -1))
	ver = v
	data = ledger.Page()
	rows = data.get('rows', [])
	units = data.get('units', PackedInt32Array())
	tips = data.get('tips', {})
	cols = data.get('columns', [])
	clipped = {}
	laid_for = ''
	_measure()
	mine = {}
	var player: String = data.get('player', '')
	for i in range(rows.size()):
		var cells: PackedStringArray = rows[i]
		if cells.size() > 0 and (cells[0] == player or (cells.size() > 1 and cells[1] == player)):
			mine[i] = true
	if turned:
		off = 0.0
		want = 0.0
		if page_motion != null:
			page_motion.kill()
		page_t = 0.0
		page_motion = create_tween()
		page_motion.tween_property(self, 'page_t', 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_unhover()

# How wide each column wants to be, at the table's two sizes of type: its longest cell (by letters - one measured, not
# every row) and its head.
func _measure():
	need = []
	for i in range(cols.size()):
		var col: Dictionary = cols[i]
		var numeric: bool = col.get('numeric', false)
		var longest := ''
		for r in range(rows.size()):
			var cells: PackedStringArray = rows[r]
			if i < cells.size() and cells[i].length() > longest.length():
				longest = cells[i]
		var font: Font = mono if numeric else text_font
		var big: float = font.get_string_size(_plain(longest), HORIZONTAL_ALIGNMENT_LEFT, -1, 15 if numeric else 17).x + 22.0
		var small: float = font.get_string_size(_plain(longest), HORIZONTAL_ALIGNMENT_LEFT, -1, 13 if numeric else 15).x + 14.0
		var head := _plain(col.get('header', '')).to_upper()
		var hw: float = _width(mono, head, 11, 0.0) + 26.0 if head != '' else 0.0
		if col.get('icon') != null:
			hw = maxf(hw, 40.0)
		need.append({'big': maxf(big, hw), 'small': maxf(small, hw), 'numeric': numeric, 'head': maxf(hw, 36.0)})

# The columns laid across a width. Figures as wide as they need; words' columns share the rest by what they need, the
# first of them (the names) kept to 170 at least and the others to 96. Where that does not fit at the table's size of
# type it is laid in its smaller one, and failing that the figures shrink towards their heads.
var dense := false

func _lay_columns(width: float):
	var key := '%s|%s' % [ver, width]
	if key == laid_for:
		return
	laid_for = key
	clipped = {}
	col_x0 = []
	col_x1 = []
	var n := cols.size()
	if n == 0 or need.size() < n:
		return
	var room := width - 8.0
	var mins := []
	var first_words := true
	var words_min := 0.0
	for i in range(n):
		if need[i]['numeric']:
			mins.append(0.0)
		else:
			var least: float = 170.0 if first_words else 96.0
			first_words = false
			mins.append(minf(need[i]['big'], least))
			words_min += mins[i]
	dense = false
	var nums := 0.0
	for i in range(n):
		if need[i]['numeric']:
			nums += need[i]['big']
	if nums + words_min > room:
		dense = true
		nums = 0.0
		for i in range(n):
			if need[i]['numeric']:
				nums += need[i]['small']
	var k := 1.0
	if nums + words_min > room and nums > 0.0:
		k = maxf(0.0, room - words_min) / nums
	var widths := []
	var words_need := 0.0
	for i in range(n):
		if need[i]['numeric']:
			var w: float = need[i]['small' if dense else 'big']
			widths.append(maxf(need[i]['head'], w * k) if k < 1.0 else w)
		else:
			widths.append(0.0)
			words_need += need[i]['small' if dense else 'big']
	var used := 0.0
	for w in widths:
		used += w
	var left: float = maxf(words_min, room - used)
	for i in range(n):
		if not need[i]['numeric']:
			var nd: float = need[i]['small' if dense else 'big']
			widths[i] = maxf(mins[i], left * nd / maxf(words_need, 1.0)) if words_need > left else nd
	# What is still spare goes to the words' columns evenly, or failing those to every column.
	used = 0.0
	var words_n := 0
	for i in range(n):
		used += widths[i]
		if not need[i]['numeric']:
			words_n += 1
	var spare: float = maxf(0.0, room - used)
	# Still wider than the room after all that: every column in measure, cut rather than spilling past the edge.
	var fit := 1.0 if used <= room else room / used
	var x := 0.0
	for i in range(n):
		if words_n > 0:
			if not need[i]['numeric']:
				widths[i] += spare / words_n
		else:
			widths[i] += spare / n
		col_x0.append(x)
		x += widths[i] * fit
		col_x1.append(x)

func _room() -> float:
	return table.size.y if table != null else 1.0

func _most() -> float:
	return max(0.0, rows.size() * ROW_H - _room())

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if appear == 0.0 and not going and (motion == null or not motion.is_running()):
		_come()
	_take()
	var s := _lay_sheet()
	var m := _main_rect(s)
	var rr := _rows_rect(m)
	table.position = rr.position + Vector2((1.0 - page_t) * 16.0, 0.0)
	table.size = rr.size
	table.visible = not _pies()
	_lay_columns(rr.size.x)
	table.modulate.a = page_t
	content.position = Vector2((1.0 - page_t) * 16.0, 0.0)
	content.size = get_viewport_rect().size
	content.modulate.a = page_t
	# The page's keys at the head's right: the one before, the number, the next.
	var kx := s.end.x - 44.0 - 40.0 - 28.0
	_put(el.get('next_button'), Vector2(kx - 46.0, s.position.y + 26.0), Vector2(46, 40))
	_put(el.get('previous_button'), Vector2(kx - 46.0 - 104.0 - 46.0, s.position.y + 26.0), Vector2(46, 40))
	want = clamp(want, 0.0, _most())
	off = want if abs(want - off) < 0.5 else off + (want - off) * min(1.0, delta * 16.0)
	_ease_lights(delta)
	var sig := '%s|%s|%s|%s|%s|%s|%s|%s|%s|%s|%s' % [appear, ver, off, hover_row, hover_index, hover_head, hover_slice,
		page_t, s, light.get('close_button', 0.0), light.get('next_button', 0.0) + light.get('previous_button', 0.0)]
	if sig != last_sig:
		last_sig = sig
		queue_redraw()
		table.queue_redraw()
		content.queue_redraw()

# The pointer over the sheet, in this scene's terms: what it is over lit, a press doing what that does, the wheel scrolling.
func _pointer(c: Control, e: InputEvent):
	if not (e is InputEventMouse):
		return
	var p := _at(c, e)
	var s := _sheet()
	var m := _main_rect(s)
	var rr := _rows_rect(m)
	if e is InputEventMouseButton and e.pressed and (e.button_index == MOUSE_BUTTON_WHEEL_UP or e.button_index == MOUSE_BUTTON_WHEEL_DOWN):
		want = clamp(want + (-3.0 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 3.0) * ROW_H, 0.0, _most())
		c.accept_event()
		return
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
		rail_held = false
		return
	if rail_held and e is InputEventMouseMotion:
		var h := _knob_h(rr)
		var travel: float = max(1.0, rr.size.y - h)
		want = clamp(want + e.relative.y / travel * _most(), 0.0, _most())
		off = want
		return
	_unhover()
	_find_hover(p, s, m, rr)
	_lay_tip(p, rr)
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		if hover_index >= 0:
			ledger.Show(hover_index)
		elif hover_head >= 0:
			ledger.Sort(hover_head)
		elif hover_row >= 0 and hover_row < units.size() and units[hover_row] == 1:
			ledger.ChooseRow(hover_row)
		elif _rail_rect(rr).grow(4.0).has_point(p) and _most() > 0.0:
			rail_held = true

func _find_hover(p: Vector2, s: Rect2, m: Rect2, rr: Rect2):
	var ix := _index_rect(s)
	if ix.has_point(p):
		var y := ix.position.y + 52.0
		var step := _index_step(ix)
		for g in GROUPS:
			y += 30.0
			for page in range(int(g[1]), int(g[2]) + 1):
				if p.y >= y and p.y < y + step:
					hover_index = page
					return
				y += step
			y += 6.0
		return
	if _pies():
		hover_slice = _slice_at(p, m)
		return
	if rr.has_point(p):
		var r := int(floor((p.y - rr.position.y + off) / ROW_H))
		if r >= 0 and r < rows.size():
			hover_row = r
		return
	var hy := m.position.y + 46.0
	if p.y >= hy and p.y < hy + HEAD_H and p.x >= rr.position.x and p.x < rr.end.x:
		for i in range(min(cols.size(), col_x0.size())):
			var x0: float = rr.position.x + col_x0[i]
			var x1: float = rr.position.x + col_x1[i]
			if p.x >= x0 and p.x < x1:
				hover_head = i
				return

# The engine's tooltip for what the pointer is over: the cell's own words, or the slice's name and share.
func _lay_tip(p: Vector2, rr: Rect2):
	var words := ''
	var at := Rect2()
	if hover_row >= 0:
		for i in range(min(cols.size(), col_x0.size())):
			var x0: float = rr.position.x + col_x0[i]
			var x1: float = rr.position.x + col_x1[i]
			if p.x >= x0 and p.x < x1 and tips.has(hover_row * 64 + i):
				words = tips[hover_row * 64 + i]
				at = Rect2(x0, rr.position.y + hover_row * ROW_H - off, x1 - x0, ROW_H)
	elif hover_slice.x >= 0:
		var pie: Dictionary = data['pies'][hover_slice.x]
		var sl: Dictionary = pie['slices'][hover_slice.y]
		words = '%s: %d%%' % [_plain(sl['label']), int(sl['percent'])]
		at = Rect2(p - Vector2(2, 2), Vector2(4, 4))
	tip.visible = words != ''
	if words != '':
		tip.position = at.position
		tip.size = at.size
		tip.set_meta('openhoi_tooltip', words)

func _index_step(ix: Rect2) -> float:
	return clamp((ix.size.y - 64.0 - GROUPS.size() * 36.0) / 26.0, 20.0, 27.0)

func _knob_h(rr: Rect2) -> float:
	var total: float = max(1.0, rows.size() * ROW_H)
	return max(34.0, rr.size.y * min(1.0, rr.size.y / total))

func _rail_rect(rr: Rect2) -> Rect2:
	return Rect2(rr.end.x + 10.0, rr.position.y, 6.0, rr.size.y)

# A title with the same title before it gets its number: the two pages of strategic resources.
func _title_of(page: int) -> String:
	if page >= titles.size():
		return ''
	var t: String = _plain(titles[page])
	if page > 0 and titles[page - 1] == titles[page]:
		return t + ' II'
	if page + 1 < titles.size() and titles[page + 1] == titles[page]:
		return t + ' I'
	return t

func _draw():
	if window == null:
		return
	var s := _sheet()
	_head(s, words['OPENHOI_LED_KICKER'].to_upper(), words['OPENHOI_LED_TITLE'], s.size.x - 520.0)
	# The page's number between its keys.
	var page: int = data.get('page', 0)
	var kx := s.end.x - 44.0 - 40.0 - 28.0
	var box := Rect2(kx - 46.0 - 104.0, s.position.y + 26.0, 104.0, 40.0)
	_recess(box, 5.0)
	_text(mono, '%02d / %02d' % [page + 1, int(data.get('count', 26))], Vector2(box.get_center().x, box.position.y + 27.0), 18, WHITE, 1.0, 1)
	_text(mono, words['OPENHOI_LED_PAGE'].to_upper(), Vector2(box.get_center().x, box.position.y - 6.0), 9, DIM, 2.0, 1)
	_page_key('previous_button', -1.0)
	_page_key('next_button', 1.0)
	_close_key()
	_draw_index(_index_rect(s), page)
	var m := _main_rect(s)
	var title := _title_of(page) if titles.size() > 0 else _plain(data.get('title', ''))
	var note := '' if _pies() else '%d %s' % [rows.size(), words['OPENHOI_LED_ROWS']]
	_section(m, '%02d' % (page + 1), title, note, appear)
	if not _pies():
		var rr := _rows_rect(m)
		draw_rect(Rect2(rr.position.x - 4.0, m.position.y + 46.0, rr.size.x + 8.0, HEAD_H), Color(0, 0, 0, 0.35))
		_draw_rail(rr)

func _page_key(n: String, pointing: float):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	_key(r, '', t, false, _st(n).get('held', false))
	_chevron(r.get_center() - Vector2(0, 1.5 * t), pointing, REST.lerp(WHITE, t), 2.5)

func _draw_index(ix: Rect2, page: int):
	_section(ix, '01', words['OPENHOI_LED_INDEX'], '', appear)
	var y := ix.position.y + 52.0
	var step := _index_step(ix)
	for g in GROUPS:
		_text(mono, words[g[0]].to_upper(), Vector2(ix.position.x + 16.0, y + 20.0), 10, Color(LIT, 0.85), 2.5)
		draw_line(Vector2(ix.position.x + 16.0 + _width(mono, words[g[0]].to_upper(), 10, 2.5) + 10.0, y + 16.0),
			Vector2(ix.end.x - 16.0, y + 16.0), Color(1, 1, 1, 0.06), 1.0)
		y += 30.0
		for p in range(int(g[1]), int(g[2]) + 1):
			var r := Rect2(ix.position.x + 8.0, y, ix.size.x - 16.0, step - 2.0)
			var on: bool = p == page
			var t := 1.0 if p == hover_index else 0.0
			if on:
				draw_rect(r, Color(0.2, 0.06, 0.05, 0.75))
				draw_rect(Rect2(r.position.x, r.position.y, 3.0, r.size.y), LIT)
			elif t > 0.0:
				draw_rect(r, Color(0.16, 0.07, 0.06, 0.45))
				draw_rect(Rect2(r.position.x, r.position.y + 2.0, 2.0, r.size.y - 4.0), Color(LIT, 0.8))
			var px := 15 if step >= 24.0 else 14
			var cy := r.position.y + r.size.y / 2.0
			_text(mono, '%02d' % (p + 1), Vector2(r.position.x + 12.0, cy + 4.5), 11, LIT if on else DIM, 1.0)
			var name := _clip(text_font, _title_of(p), r.size.x - 52.0, px)
			_text(text_font, name, Vector2(r.position.x + 42.0, cy + px * 0.36), px, WHITE if on else REST.lerp(WHITE, t))
			y += step
		y += 6.0

func _draw_rail(rr: Rect2):
	if _most() <= 0.0:
		return
	var rail := _rail_rect(rr)
	draw_rect(rail, Color(0, 0, 0, 0.55))
	var h := _knob_h(rr)
	var y: float = rail.position.y + (rail.size.y - h) * (off / _most())
	draw_rect(Rect2(rail.position.x, y, rail.size.x, h), Color(0.5, 0.5, 0.54, 0.85) if not rail_held else WHITE)
	draw_rect(Rect2(rail.position.x, y, rail.size.x, 2.0), LIT)

# The parts drawn in their own nodes: the table's rows in a clipped one, the heads and the pies over the page.
func _draw_part(c: Control):
	if window == null or not is_visible_in_tree():
		return
	if c == table:
		_draw_rows(c)
	elif c == content:
		var s := _sheet()
		var m := _main_rect(s)
		if _pies():
			_draw_pies(c, m)
		else:
			_draw_heads(c, _rows_rect(m), m.position.y + 46.0)

func _ctext(c: Control, font: Font, t: String, at: Vector2, px: int, col: Color, align := 0):
	var x := at.x
	if align == 1:
		x -= font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2.0
	elif align == 2:
		x -= font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	c.draw_string(font, Vector2(x, at.y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)

func _draw_heads(c: Control, rr: Rect2, hy: float):
	var sorted: int = data.get('sort_column', -1)
	var up: bool = data.get('sort_ascending', false)
	for i in range(min(cols.size(), col_x0.size())):
		var col: Dictionary = cols[i]
		var x0: float = rr.position.x + col_x0[i]
		var x1: float = rr.position.x + col_x1[i]
		var lit: bool = i == hover_head
		var on: bool = i == sorted
		if lit:
			c.draw_rect(Rect2(x0 - 2.0, hy, x1 - x0, HEAD_H), Color(0.16, 0.07, 0.06, 0.5))
		var numeric: bool = col.get('numeric', false)
		var x := x0 + 4.0
		var pic = col.get('icon')
		if pic != null:
			var frames: int = col.get('frames', 1)
			var frame: int = col.get('frame', 1)
			var fw: float = pic.get_width() / float(max(frames, 1))
			var fh: float = pic.get_height()
			var k: float = min(24.0 / max(fw, 1.0), 24.0 / max(fh, 1.0))
			var dst := Rect2(x, hy + (HEAD_H - fh * k) / 2.0, fw * k, fh * k)
			if numeric and _plain(col.get('header', '')) == '':
				dst.position.x = x1 - 10.0 - dst.size.x - (12.0 if on else 0.0)
			c.draw_texture_rect_region(pic, dst, Rect2(fw * (frame - 1), 0, fw, fh), Color(1, 1, 1, 0.95 if (lit or on) else 0.75))
			x = dst.end.x + 6.0
		var head := _plain(col.get('header', '')).to_upper()
		if head != '':
			var px := 11
			var room: float = x1 - x - 10.0 - (12.0 if on else 0.0)
			var t := _clip(mono, head, room, px)
			var colour := WHITE if on else (REST if lit else DIM)
			if numeric and pic == null:
				_ctext(c, mono, t, Vector2(x1 - 10.0 - (12.0 if on else 0.0), hy + 22.0), px, colour, 2)
			else:
				_ctext(c, mono, t, Vector2(x, hy + 22.0), px, colour)
		if on:
			var ax := x1 - 12.0
			var ay := hy + HEAD_H / 2.0
			var d := -1.0 if up else 1.0
			c.draw_colored_polygon(PackedVector2Array([Vector2(ax - 4.0, ay - 2.5 * d), Vector2(ax + 4.0, ay - 2.5 * d), Vector2(ax, ay + 3.0 * d)]), LIT)
	c.draw_line(Vector2(rr.position.x - 4.0, hy + HEAD_H), Vector2(rr.end.x + 4.0, hy + HEAD_H), Color(RED, 0.8), 1.0)

func _cells(r: int) -> Array:
	if clipped.has(r):
		return clipped[r]
	var cells: PackedStringArray = rows[r]
	var out := []
	for i in range(min(cells.size(), col_x0.size())):
		var col: Dictionary = cols[i]
		var w: float = col_x1[i] - col_x0[i] - 14.0
		var numeric: bool = col.get('numeric', false)
		var t := _plain(cells[i])
		out.append(_clip(mono if numeric else text_font, t, w, _px(numeric)))
	clipped[r] = out
	return out

# The table's type: figures in mono, words in the text face, a size smaller on a crowded page.
func _px(numeric: bool) -> int:
	if numeric:
		return 13 if dense else 15
	return 15 if dense else 17

func _draw_rows(c: Control):
	if rows.size() == 0:
		var cx: float = c.size.x / 2.0
		_ctext(c, mono, words['OPENHOI_LED_NO_ROWS'].to_upper(), Vector2(cx, 60.0), 13, DIM, 1)
		return
	var rr := Rect2(Vector2.ZERO, c.size)
	var first := int(floor(off / ROW_H))
	var last: int = min(rows.size(), first + int(ceil(rr.size.y / ROW_H)) + 1)
	for r in range(first, last):
		var y := r * ROW_H - off
		var band := Rect2(0, y, rr.size.x, ROW_H)
		if r % 2 == 1:
			c.draw_rect(band, Color(1, 1, 1, 0.022))
		if mine.has(r):
			c.draw_rect(band, Color(0.24, 0.07, 0.05, 0.5))
			c.draw_rect(Rect2(0, y + 3.0, 3.0, ROW_H - 6.0), RED)
		if r == hover_row:
			c.draw_rect(band, Color(0.16, 0.07, 0.06, 0.55))
			c.draw_rect(Rect2(0, y + 3.0, 2.0, ROW_H - 6.0), LIT)
		var cells := _cells(r)
		var lit := r == hover_row or mine.has(r)
		for i in range(cells.size()):
			var col: Dictionary = cols[i]
			var x0: float = col_x0[i]
			var x1: float = col_x1[i]
			if col.get('numeric', false):
				_ctext(c, mono, cells[i], Vector2(x1 - 8.0, y + 21.0), _px(true), WHITE if lit else REST, 2)
			else:
				_ctext(c, text_font, cells[i], Vector2(x0 + 6.0, y + 22.0), _px(false), WHITE if (lit or i == 0) else REST)
		if r < units.size() and units[r] == 1 and r == hover_row:
			var ch := Vector2(rr.size.x - 10.0, y + ROW_H / 2.0)
			c.draw_polyline(PackedVector2Array([ch + Vector2(-3, -6), ch + Vector2(3, 0), ch + Vector2(-3, 6)]), LIT, 2.0)

# The four pies, two by two: each a ring of its slices from three o'clock against the clock, its heading over it and its
# legend beside it.
func _pie_cell(m: Rect2, i: int) -> Rect2:
	var top := m.position.y + 50.0
	var w := (m.size.x - 36.0) / 2.0
	var h := (m.end.y - 14.0 - top - 12.0) / 2.0
	return Rect2(m.position.x + 12.0 + (i % 2) * (w + 12.0), top + (i / 2) * (h + 12.0), w, h)

func _ring(cell: Rect2) -> Array:
	var rad: float = min(cell.size.y - 60.0, cell.size.x * 0.42) / 2.0
	var c := Vector2(cell.position.x + 24.0 + rad, cell.position.y + 46.0 + (cell.size.y - 46.0) / 2.0)
	return [c, rad]

func _slice_at(p: Vector2, m: Rect2) -> Vector2i:
	var pies: Array = data.get('pies', [])
	for i in range(min(pies.size(), 4)):
		var cell := _pie_cell(m, i)
		if not cell.has_point(p):
			continue
		var slices: Array = pies[i]['slices']
		var ring := _ring(cell)
		var c: Vector2 = ring[0]
		var rad: float = ring[1]
		var d := p.distance_to(c)
		if d >= rad * 0.52 and d <= rad + 6.0:
			# Against the clock from three o'clock: on the screen, upwards from the right.
			var a := fposmod(-(p - c).angle(), TAU) / TAU * 100.0
			var run := 0.0
			for j in range(slices.size()):
				run += float(slices[j]['percent'])
				if a < run:
					return Vector2i(i, j)
			return Vector2i(-1, -1)
		# Or the slice's line of the legend.
		var lx := c.x + rad + 32.0
		var ly := cell.position.y + 60.0
		var step := _legend_step(cell, slices.size())
		if p.x >= lx and p.x < cell.end.x - 8.0:
			var j := int(floor((p.y - ly) / step))
			if j >= 0 and j < slices.size():
				return Vector2i(i, j)
	return Vector2i(-1, -1)

func _legend_step(cell: Rect2, n: int) -> float:
	return clamp((cell.size.y - 76.0) / max(n, 1), 18.0, 26.0)

# Slices in colours of the sheet's own, by their place: the pies of a page keep their order (land, air, naval; the types
# as met), so a colour means one thing across the four.
const SLICE_TONES := [Color(0.74, 0.16, 0.12), Color(0.56, 0.62, 0.68), Color(0.86, 0.62, 0.26), Color(0.42, 0.54, 0.32),
	Color(0.32, 0.44, 0.62), Color(0.84, 0.8, 0.7), Color(0.58, 0.3, 0.18), Color(0.24, 0.52, 0.52), Color(0.52, 0.36, 0.56),
	Color(0.94, 0.42, 0.3), Color(0.38, 0.38, 0.42), Color(0.7, 0.7, 0.36), Color(0.2, 0.3, 0.42), Color(0.66, 0.48, 0.42),
	Color(0.3, 0.62, 0.42), Color(0.5, 0.18, 0.2)]

func _tone_slice(j: int) -> Color:
	return SLICE_TONES[j % SLICE_TONES.size()]

func _draw_pies(c: Control, m: Rect2):
	var pies: Array = data.get('pies', [])
	for i in range(min(pies.size(), 4)):
		var cell := _pie_cell(m, i)
		var pie: Dictionary = pies[i]
		c.draw_colored_polygon(_cut(cell, 10.0), Color(0.07, 0.072, 0.08, 0.6))
		c.draw_rect(Rect2(cell.position, Vector2(cell.size.x, 1.0)), Color(1, 1, 1, 0.06))
		var heading := _plain(pie['heading']).to_upper()
		_ctext(c, stencil, _clip(stencil, heading, cell.size.x - 32.0, 18), Vector2(cell.position.x + 16.0, cell.position.y + 30.0), 18, WHITE)
		c.draw_line(Vector2(cell.position.x + 16.0, cell.position.y + 38.0), Vector2(cell.position.x + 52.0, cell.position.y + 38.0), RED, 1.0)
		var slices: Array = pie['slices']
		var ring := _ring(cell)
		var ctr: Vector2 = ring[0]
		var rad: float = ring[1]
		if slices.size() == 0:
			c.draw_arc(ctr, rad * 0.76, 0.0, TAU, 64, Color(1, 1, 1, 0.08), rad * 0.48)
			_ctext(c, mono, words['OPENHOI_LED_NO_DATA'].to_upper(), ctr + Vector2(0, 5), 12, DIM, 1)
			continue
		var run := 0.0
		for j in range(slices.size()):
			var sl: Dictionary = slices[j]
			var share := float(sl['percent'])
			if share <= 0.0:
				continue
			var lit: bool = hover_slice == Vector2i(i, j)
			var a0 := -run / 100.0 * TAU
			var a1 := -(run + share) / 100.0 * TAU
			run += share
			var outer := rad + (6.0 if lit else 0.0)
			var inner := rad * 0.54
			var pts := PackedVector2Array()
			var n: int = max(2, int(abs(a1 - a0) / TAU * 96.0))
			var gap: float = min(0.012, abs(a1 - a0) * 0.2)
			for k in range(n + 1):
				var a: float = lerp(a0 - gap, a1 + gap, float(k) / n)
				pts.append(ctr + Vector2(cos(a), sin(a)) * outer)
			for k in range(n, -1, -1):
				var a: float = lerp(a0 - gap, a1 + gap, float(k) / n)
				pts.append(ctr + Vector2(cos(a), sin(a)) * inner)
			var col := _tone_slice(j)
			c.draw_colored_polygon(pts, col.lightened(0.18) if lit else col)
		c.draw_arc(ctr, rad * 0.54 - 1.0, 0.0, TAU, 64, Color(0, 0, 0, 0.6), 2.0)
		# The share of the slice under the pointer in the ring's middle, else the number of slices.
		if hover_slice.x == i:
			var sl: Dictionary = slices[hover_slice.y]
			_ctext(c, mono, '%d%%' % int(sl['percent']), ctr + Vector2(0, 8), 22, WHITE, 1)
		# The legend.
		var lx := ctr.x + rad + 32.0
		var ly := cell.position.y + 60.0
		var step := _legend_step(cell, slices.size())
		var room: float = cell.end.x - 12.0 - lx
		for j in range(slices.size()):
			var sl: Dictionary = slices[j]
			var y := ly + j * step
			var lit: bool = hover_slice == Vector2i(i, j)
			if lit:
				c.draw_rect(Rect2(lx - 6.0, y, room + 6.0, step - 2.0), Color(0.16, 0.07, 0.06, 0.55))
			c.draw_rect(Rect2(lx, y + step / 2.0 - 5.0, 10.0, 10.0), _tone_slice(j))
			var px := 15 if step >= 22.0 else 13
			_ctext(c, mono, '%d%%' % int(sl['percent']), Vector2(lx + room, y + step / 2.0 + px * 0.36), px - 1, WHITE if lit else REST, 2)
			_ctext(c, text_font, _clip(text_font, _plain(sl['label']), room - 70.0, px), Vector2(lx + 20.0, y + step / 2.0 + px * 0.36), px, WHITE if lit else REST)
'''

SWM = r'''
var warfare
var list_rect := Rect2()
const TABS := ['tab_naval', 'tab_air', 'tab_land']
const SUBS := ['sub_naval', 'sub_air', 'sub_land']
const KEYS := ['tab_naval', 'tab_air', 'tab_land', 'duration_1', 'duration_2', 'duration_3', 'select_all',
	'select_present', 'select_none', 'close_button']

func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_SWM_KICKER', 'OPENHOI_SWM_ENEMIES', 'OPENHOI_SWM_NO_WARS', 'OPENHOI_SWM_KIND',
		'OPENHOI_SWM_PERIOD'])
	warfare = null

func _ready():
	_collect(self)
	veil = get_node_or_null('Veil')
	_blur_veil()
	sheet = get_node_or_null('Sheet')
	veil.gui_input.connect(_veil_input)

func _came():
	pass

func _shut():
	if warfare == null and window != null:
		warfare = window.get_parent()
	if warfare != null:
		warfare.Close()

func _enemies_rect(s: Rect2) -> Rect2:
	return Rect2(s.end.x - 24.0 - 356.0, s.position.y + 114.0, 356.0, s.size.y - 138.0)

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if appear == 0.0 and not going and (motion == null or not motion.is_running()):
		_come()
	var s := _lay_sheet()
	var y := s.position.y + 120.0
	var en := _enemies_rect(s)
	# The periods share what the kinds leave before the enemies.
	var px0 := s.position.x + 24.0 + 3 * 160.0 + 28.0
	var dw: float = minf(178.0, (en.position.x - 18.0 - px0) / 3.0 - 8.0)
	for i in range(3):
		_put(el.get(TABS[i]), Vector2(s.position.x + 24.0 + i * 160.0, y), Vector2(152, 46))
		_put(el.get('duration_%d' % (i + 1)), Vector2(px0 + i * (dw + 8.0), y), Vector2(dw, 46))
	var area := Rect2(s.position.x + 24.0, y + 66.0, en.position.x - 18.0 - (s.position.x + 24.0), s.end.y - 24.0 - (y + 66.0))
	Engine.set_meta('bi_swm_sub', area.size)
	for n in SUBS:
		_put(el.get(n), area.position)
	list_rect = Rect2(en.position.x + 12.0, en.position.y + 50.0, en.size.x - 34.0, en.size.y - 50.0 - 70.0)
	var l = el.get('listbox_countries')
	if l != null:
		_put(l, list_rect.position)
		if l.size != list_rect.size:
			l.Resize(list_rect.size)
	var kw := (en.size.x - 24.0 - 16.0) / 3.0
	for i in range(3):
		_put(el.get(['select_all', 'select_present', 'select_none'][i]), Vector2(en.position.x + 12.0 + i * (kw + 8.0), en.end.y - 56.0), Vector2(kw, 40))
	_ease_lights(delta)
	if not _look(delta, appear < 1.0 or going or _lights_moving()):
		return
	var sig := '%s|%s|%s|%s' % [appear, s, _txt('window_title'), _st('listbox_countries').get('value', 0.0)]
	for n in KEYS:
		sig += '|%s|%s' % [light.get(n, 0.0), _st(n).get('frame', 0)]
	if sig != last_sig:
		last_sig = sig
		queue_redraw()

func _draw():
	if window == null:
		return
	var s := _sheet()
	_head(s, words['OPENHOI_SWM_KICKER'].to_upper(), _txt('window_title'), s.size.x - 160.0)
	_close_key()
	# The kinds: chosen when the engine shows their second frame; the periods when they show their first.
	var y := s.position.y + 120.0
	_text(mono, words['OPENHOI_SWM_KIND'].to_upper(), Vector2(s.position.x + 26.0, y - 8.0), 9, DIM, 2.5)
	_text(mono, words['OPENHOI_SWM_PERIOD'].to_upper(), Vector2(s.position.x + 24.0 + 3 * 160.0 + 30.0, y - 8.0), 9, DIM, 2.5)
	for i in range(3):
		var n: String = TABS[i]
		var label := _txt(n + '_title').to_upper()
		_big_key(n, label, _st(n).get('frame', 1) == 2, stencil, 18)
		var d := 'duration_%d' % (i + 1)
		_big_key(d, _txt(d + '_title').to_upper(), _st(d).get('frame', 2) == 1, mono, 13)
	var en := _enemies_rect(s)
	_section(en, '03', words['OPENHOI_SWM_ENEMIES'], '', appear)
	var l = el.get('listbox_countries')
	if l != null and l.Count == 0:
		_text(mono, words['OPENHOI_SWM_NO_WARS'].to_upper(), Vector2(en.get_center().x, en.position.y + 110.0), 11, DIM, 1.5, 1)
	_rail('listbox_countries')
	for n in ['select_all', 'select_present', 'select_none']:
		_key_for(n, '', false, 12)

# A big key of the kinds or the periods: its words in stencil or mono, a red bar under it when chosen.
func _big_key(n: String, label: String, chosen: bool, font: Font, px: int):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	_key(r, '', t, false, _st(n).get('held', false), chosen)
	var size := _fit(font, label, r.size.x - 20.0, px, 9, 1.5)
	_text(font, label, Vector2(r.get_center().x, r.get_center().y + size * 0.36 - 1.5 * t), size, WHITE if chosen else REST.lerp(WHITE, t), 1.5, 1)
	if chosen:
		draw_rect(Rect2(r.position.x + 10.0, r.end.y - 4.0, r.size.x - 20.0, 3.0), LIT)
'''

SUB = r'''
var kind := ''
var room := Vector2(900, 700)
var fade := 1.0
var fade_motion: Tween
const CHARTS := {
	'sub_naval': [
		['header_our', [['our_header_convoy', 'linechart_our_convoy_ic', 'our_defender_avg_ic', 'our_graph_ic_max', ''],
			['comparator_our'],
			['our_header_attacker', 'linechart_our_enemy_ic', 'our_attacker_avg_ic', 'our_graph_ic_max', ''],
			['OPENHOI_SWM_CARGO_LOST', 'linechart_our_convoy_cargo', 'cargo_desc_our', 'our_cargo_max', 'words']]],
		['header_their', [['their_header_attacker', 'linechart_their_enemy_ic', 'their_attacker_avg_ic', 'their_graph_ic_max', ''],
			['comparator_their'],
			['their_header_convoy', 'linechart_their_convoy_ic', 'their_defender_avg_ic', 'their_graph_ic_max', ''],
			['OPENHOI_SWM_CARGO_SUNK', 'linechart_their_convoy_cargo', 'cargo_desc_their', 'their_cargo_max', 'words']]]],
	'sub_air': [
		['header_our', [['our_province_title', 'linechart_our_province', 'our_province_total_dam', 'our_graph_ic_max', 'our_province_desc'],
			['our_bombers_title', 'linechart_our_bombers', 'our_bombers_total_dam', 'our_graph_ic_max', 'our_bombers_desc']]],
		['header_their', [['their_bombers_title', 'linechart_their_bombers', 'their_bombers_total_dam', 'their_graph_ic_max', 'their_bombers_desc'],
			['their_province_title', 'linechart_their_province', 'their_province_total_dam', 'their_graph_ic_max', 'their_province_desc']]]],
	'sub_land': [
		['ic_title_us', [['header_our', 'linechart_ic_loss_to_us', 'ic_loss_avg_us', 'ic_loss_max_val', ''],
			['comparator_ic'],
			['header_their', 'linechart_ic_loss_to_them', 'ic_loss_avg_them', 'ic_loss_max_val', '']]],
		['man_title_us', [['header_our', 'linechart_man_loss_to_us', 'man_loss_avg_us', 'man_loss_max_val', ''],
			['comparator_man'],
			['header_their', 'linechart_man_loss_to_them', 'man_loss_avg_them', 'man_loss_max_val', '']]]],
}
const SIGN_W := 60.0

func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_SWM_CARGO_LOST', 'OPENHOI_SWM_CARGO_SUNK'])
	kind = String(w.name)

func _ready():
	_collect(self)

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED or window == null:
		return
	if not is_visible_in_tree() or not window.visible:
		return
	# A kind chosen: its panel comes up out of the dark.
	if fade_motion != null:
		fade_motion.kill()
	fade = 0.0
	fade_motion = create_tween()
	fade_motion.tween_property(self, 'fade', 1.0, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

# The two bands, one over the other, and each band's cards along it: a comparison's sign between two cards.
func _bands() -> Array:
	var out := []
	var h := (room.y - 16.0) / 2.0
	for b in range(2):
		out.append(Rect2(0, b * (h + 16.0), room.x, h))
	return out

func _cards(band: Rect2, row: Array) -> Array:
	var signs := 0
	for c in row:
		if c.size() == 1:
			signs += 1
	var cards := row.size() - signs
	var gaps := row.size() - 1 - signs * 2
	var w: float = (band.size.x - 24.0 - signs * (SIGN_W + 16.0) - maxi(gaps, 0) * 14.0) / maxi(cards, 1)
	var x := band.position.x + 12.0
	var out := []
	for i in range(row.size()):
		var c: Array = row[i]
		if c.size() == 1:
			out.append(Rect2(x, band.position.y + 50.0, SIGN_W, band.size.y - 62.0))
			x += SIGN_W + 8.0
		else:
			out.append(Rect2(x, band.position.y + 50.0, w, band.size.y - 62.0))
			x += w + (8.0 if i + 1 < row.size() and row[i + 1].size() == 1 else 14.0)
	return out

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	room = Engine.get_meta('bi_swm_sub', room)
	modulate.a = fade
	var bands := _bands()
	var spec: Array = CHARTS.get(kind, [])
	for b in range(min(spec.size(), 2)):
		var row: Array = spec[b][1]
		var rects := _cards(bands[b], row)
		for i in range(row.size()):
			var c: Array = row[i]
			if c.size() == 1:
				continue
			_put(el.get(c[1]), _chart_rect(rects[i], c).position, _chart_rect(rects[i], c).size)
	if not _look(delta, fade < 1.0):
		return
	var sig := '%s|%s' % [room, fade]
	for b in range(min(spec.size(), 2)):
		sig += _txt(spec[b][0])
		for c in spec[b][1]:
			if c.size() == 1:
				sig += '|%s' % _st(c[0]).get('frame', 0)
			else:
				sig += '|%s|%s|%s|%s' % [_txt(c[2]), _txt(c[3]), _st(c[1]).get('lines', []).size(), _txt(c[4]) if c[4] != '' and c[4] != 'words' else '']
				sig += str(_st(c[1]).get('lines', []).hash())
	if sig != last_sig:
		last_sig = sig
		queue_redraw()

# Where a card's chart stands: under its title, over its figures.
func _chart_rect(card: Rect2, c: Array) -> Rect2:
	var foot := 64.0 if c[4] != '' else 40.0
	return Rect2(card.position.x + 12.0, card.position.y + 44.0, card.size.x - 24.0, card.size.y - 44.0 - foot)

func _draw():
	if window == null:
		return
	var bands := _bands()
	var spec: Array = CHARTS.get(kind, [])
	for b in range(min(spec.size(), 2)):
		var band: Rect2 = bands[b]
		_section(band, '%02d' % (b + 1), _txt(spec[b][0]), '', 1.0)
		var row: Array = spec[b][1]
		var rects := _cards(band, row)
		for i in range(row.size()):
			var c: Array = row[i]
			if c.size() == 1:
				_sign(rects[i], int(_st(c[0]).get('frame', 3)))
			else:
				_card(rects[i], c)

# A comparison between two cards: more, less or about the same, in a ring.
func _sign(r: Rect2, frame: int):
	var c := r.get_center()
	draw_circle(c, 22.0, Color(0.012, 0.012, 0.016, 0.9))
	draw_arc(c, 22.0, 0.0, TAU, 40, Color(LIT, 0.7), 1.5)
	var col := MID
	if frame == 1:
		draw_polyline(PackedVector2Array([c + Vector2(-6, -9), c + Vector2(6, 0), c + Vector2(-6, 9)]), col, 3.0)
	elif frame == 2:
		draw_polyline(PackedVector2Array([c + Vector2(6, -9), c + Vector2(-6, 0), c + Vector2(6, 9)]), col, 3.0)
	else:
		draw_line(c + Vector2(-8, -4), c + Vector2(8, -4), col, 3.0)
		draw_line(c + Vector2(-8, 4), c + Vector2(8, 4), col, 3.0)

# A card: its title, the most its chart reaches, the chart itself drawn from the lines the engine gave, its total in mono
# and, where it has them, its words under it.
func _card(r: Rect2, c: Array):
	_tile(r, 8.0)
	var title: String = words.get(c[0], '') if c[0].begins_with('OPENHOI_') else _txt(c[0])
	_text(text_font, _clip(text_font, title, r.size.x * 0.55, 18), Vector2(r.position.x + 14.0, r.position.y + 28.0), 18, WHITE)
	var most := _txt(c[3])
	_text(mono, _clip(mono, most, r.size.x * 0.42, 11), Vector2(r.end.x - 14.0, r.position.y + 26.0), 11, DIM, 0.0, 2)
	var ch := _chart_rect(r, c)
	_recess(ch, 4.0, 0.95)
	for k in range(1, 4):
		var gy := ch.position.y + ch.size.y * k / 4.0
		draw_line(Vector2(ch.position.x + 4.0, gy), Vector2(ch.end.x - 4.0, gy), Color(1, 1, 1, 0.045), 1.0)
	var lines: Array = _st(c[1]).get('lines', [])
	var inner := ch.grow(-8.0)
	for line in lines:
		var pts: PackedFloat32Array = line[0]
		var col: Color = line[1]
		if pts.size() < 2:
			continue
		var poly := PackedVector2Array()
		for k in range(pts.size()):
			poly.append(Vector2(inner.position.x + inner.size.x * k / float(pts.size() - 1), inner.end.y - inner.size.y * clamp(pts[k], 0.0, 1.0)))
		var flat := true
		for v in pts:
			if v > 0.001:
				flat = false
		if flat:
			col = Color(0.5, 0.5, 0.54)
		draw_polyline(poly, Color(col, 0.18), 6.0, true)
		draw_polyline(poly, col, 2.0, true)
	var y := ch.end.y + 26.0
	if c[4] == 'words':
		var lines_of := _wrap(text_font, _txt(c[2]), r.size.x - 28.0, 15)
		for k in range(min(lines_of.size(), 3)):
			_text(text_font, lines_of[k], Vector2(r.position.x + 14.0, ch.end.y + 22.0 + k * 19.0), 15, REST)
		return
	_text(mono, _txt(c[2]), Vector2(r.position.x + 14.0, y), 16, WHITE)
	if c[4] != '':
		var lines_of := _wrap(text_font, _txt(c[4]), r.size.x - 28.0, 14)
		for k in range(min(lines_of.size(), 2)):
			_text(text_font, lines_of[k], Vector2(r.position.x + 14.0, y + 20.0 + k * 18.0), 14, REST)
'''

ROW = r'''
const ROW_W := 322.0
const ROW_H := 62.0

func openhoi_ready(w):
	_kit_ready(w, [])

func _ready():
	_collect(self)
	appear = 1.0

func _button() -> String:
	if _st('background_button_past').get('shown', false):
		return 'background_button_past'
	return 'background_button_present'

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	var b := _button()
	_put(el.get('background_button_present'), Vector2.ZERO, Vector2(ROW_W, ROW_H - 4.0))
	_put(el.get('background_button_past'), Vector2.ZERO, Vector2(ROW_W, ROW_H - 4.0))
	_ease_lights(delta)
	if not _look(delta, _lights_moving()):
		return
	var s := _st(b)
	var sig := '%s|%s|%s|%s|%s|%s' % [light.get(b, 0.0), s.get('checked', false), _txt('country'), _txt('date_begin'),
		_txt('date_end'), _st('color_icon').get('colour', Color.BLACK)]
	if sig != last_sig:
		last_sig = sig
		queue_redraw()

func _draw():
	if window == null:
		return
	var b := _button()
	var s := _st(b)
	var on: bool = s.get('checked', false)
	var past: bool = b == 'background_button_past'
	var t: float = light.get(b, 0.0)
	var r := Rect2(0, 0, ROW_W, ROW_H - 4.0)
	draw_colored_polygon(_cut(r, 7.0), Color(0.07, 0.072, 0.08, 0.92).lerp(Color(0.15, 0.1, 0.092, 0.96), t))
	if on:
		draw_colored_polygon(_cut(r, 7.0), Color(0.22, 0.06, 0.05, 0.55))
		draw_rect(Rect2(0, 4.0, 3.0, r.size.y - 8.0), LIT)
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.06))
	var fs := _st('country_flag')
	var flag = fs.get('flag')
	var fr := Rect2(14.0, 12.0, 42.0, 28.0)
	draw_rect(fr.grow(2.0), Color(0, 0, 0, 0.8))
	if flag != null:
		draw_texture_rect(flag, fr, false, Color(1, 1, 1, 1.0 if not past else 0.6))
	var name := _clip(text_font, _txt('country'), ROW_W - 72.0 - 46.0, 18)
	_text(text_font, name, Vector2(68.0, 27.0), 18, (WHITE if on else REST.lerp(WHITE, t)) if not past else DIM.lerp(REST, t))
	_text(mono, _txt('date_begin') + '  ' + _txt('date_end'), Vector2(68.0, 47.0), 10, DIM, 0.5)
	# The enemy's line on the charts, in its colour.
	var col: Color = _st('color_icon').get('colour', Color(0.5, 0.5, 0.5))
	var ly := 22.0
	draw_line(Vector2(ROW_W - 40.0, ly), Vector2(ROW_W - 14.0, ly), Color(col, 0.25), 6.0)
	draw_line(Vector2(ROW_W - 40.0, ly), Vector2(ROW_W - 14.0, ly), Color(col, 1.0 if on else 0.45), 2.0)
	# A box ticked where the enemy is drawn on the charts.
	var box := Rect2(ROW_W - 34.0, 34.0, 14.0, 14.0)
	draw_rect(box, Color(0.012, 0.012, 0.016, 0.95))
	draw_rect(box, Color(1, 1, 1, 0.14 + 0.2 * t), false, 1.0)
	if on:
		draw_rect(box.grow(-3.0), LIT)
'''

SCRIPTS = {
    'ledger': HEAD + KIT + SHEET + LEDGER,
    'swm': HEAD + KIT + SHEET + SWM,
    'sub': HEAD + KIT + SUB,
    'row': HEAD + KIT + ROW,
}
SCRIPT = SCRIPTS['ledger']

PART = '''extends Control
# A part of the statistics window drawn by the window's scene (its table's rows, clipped; its heads and pies).
func _draw():
	get_parent()._draw_part(self)
'''


def bare(name, extra=None):
    meta = {'openhoi_element': '"bare"'}
    meta.update(extra or {})
    return node(name, meta=meta)


def shown(name):
    return node(name, meta={'openhoi_element': 'true'})


def own(name, filt, extra=()):
    lines = [f'[node name="{name}" type="Control" parent="."]', 'layout_mode = 0', f'mouse_filter = {filt}']
    lines += list(extra)
    return '\n'.join(lines) + '\n\n'


def veil():
    return '\n'.join(['[node name="VeilCopy" type="BackBufferCopy" parent="."]', 'show_behind_parent = true',
                      'copy_mode = 2']) + '\n\n' + '\n'.join(['[node name="Veil" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(0, 0, 0, 0.66)']) + '\n\n'


def plate():
    return '\n'.join(['[node name="Plate" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


def write(out, fname, kind, what, body, root_meta='', parts=False):
    src = esc(SCRIPTS[kind].replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    sub = ''
    if parts:
        sub = f'''
[sub_resource type="GDScript" id="GDScript_part"]
script/source = "{esc(PART)}"
'''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_st"]
script/source = "{src}"
{sub}
[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_st")
{root_meta}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def bodies():
    led = veil() + plate()
    led += own('Sheet', 0)
    led += own('Content', 2, ['script = SubResource("GDScript_part")'])
    led += own('Table', 2, ['clip_contents = true', 'script = SubResource("GDScript_part")'])
    led += own('Tip', 1, ['visible = false'])
    led += ''.join(bare(n) for n in ['previous_button', 'next_button', 'close_button'])
    swm = veil() + plate() + own('Sheet', 0)
    swm += ''.join(bare(n) for n in ['window_title', 'tab_naval_title', 'tab_air_title', 'tab_land_title',
                                     'duration_1_title', 'duration_2_title', 'duration_3_title'])
    swm += ''.join(shown(n) for n in ['sub_naval', 'sub_air', 'sub_land'])
    swm += node('listbox_countries', meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"',
                                            'openhoi_size': 'Vector2(322, 400)'})
    swm += ''.join(bare(n) for n in ['tab_naval', 'tab_air', 'tab_land', 'duration_1', 'duration_2', 'duration_3',
                                     'select_all', 'select_present', 'select_none', 'close_button'])
    names = set()
    for spec in SUB_NAMES.values():
        names |= spec
    sub = ''.join(bare(n) for n in sorted(names))
    row = ''.join(bare(n) for n in ['color_icon', 'country_flag', 'country', 'date_begin', 'date_end',
                                    'background_button_present', 'background_button_past'])
    return led, swm, sub, row


# Every element any of the three panels has: one scene serves them all, each hosting what its window has.
SUB_NAMES = {
    'all': {'header_our', 'header_their', 'our_header_convoy', 'our_header_attacker', 'their_header_convoy',
            'their_header_attacker', 'linechart_our_convoy_ic', 'linechart_our_enemy_ic', 'linechart_our_convoy_cargo',
            'linechart_their_convoy_ic', 'linechart_their_enemy_ic', 'linechart_their_convoy_cargo', 'comparator_our',
            'comparator_their', 'our_defender_avg_ic', 'our_attacker_avg_ic', 'their_defender_avg_ic',
            'their_attacker_avg_ic', 'our_graph_ic_max', 'our_cargo_max', 'their_graph_ic_max', 'their_cargo_max',
            'cargo_desc_our', 'cargo_desc_their', 'linechart_our_bombers', 'linechart_our_province',
            'linechart_their_bombers', 'linechart_their_province', 'our_province_title', 'our_bombers_title',
            'their_bombers_title', 'their_province_title', 'our_province_total_dam', 'our_bombers_total_dam',
            'their_province_total_dam', 'their_bombers_total_dam', 'our_province_desc', 'our_bombers_desc',
            'their_bombers_desc', 'their_province_desc', 'linechart_ic_loss_to_us', 'linechart_ic_loss_to_them',
            'linechart_man_loss_to_us', 'linechart_man_loss_to_them', 'ic_loss_max_val', 'man_loss_max_val',
            'ic_loss_avg_us', 'ic_loss_avg_them', 'man_loss_avg_us', 'man_loss_avg_them', 'comparator_ic',
            'comparator_man', 'ic_title_us', 'ic_title_them', 'man_title_us', 'man_title_them'},
}

WORDS = [
    ('OPENHOI_LED_TITLE', 'Statistics'), ('OPENHOI_LED_KICKER', 'Black ICE // ledger'), ('OPENHOI_LED_INDEX', 'Pages'),
    ('OPENHOI_LED_OVERVIEW', 'Overview'), ('OPENHOI_LED_ECONOMY', 'Economy'), ('OPENHOI_LED_POLITICS', 'Politics'),
    ('OPENHOI_LED_MILITARY', 'Military'), ('OPENHOI_LED_CHARTS', 'Charts'), ('OPENHOI_LED_ROWS', 'rows'),
    ('OPENHOI_LED_NO_DATA', 'No data'), ('OPENHOI_LED_PAGE', 'Page'), ('OPENHOI_LED_NO_ROWS', 'Nothing to show yet'),
    ('OPENHOI_SWM_KICKER', 'Black ICE // warfare'), ('OPENHOI_SWM_ENEMIES', 'Enemies'),
    ('OPENHOI_SWM_NO_WARS', 'No wars fought yet'), ('OPENHOI_SWM_KIND', 'Theatre of war'),
    ('OPENHOI_SWM_PERIOD', 'Over'), ('OPENHOI_SWM_CARGO_LOST', 'Cargo lost'), ('OPENHOI_SWM_CARGO_SUNK', 'Cargo sunk'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/statistics.csv')
    lines = ["#The statistics and strategic warfare windows' own words for OpenHOI3 (interface/openhoi/scenes/st_*.tscn, "
             "make_stats_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


SCENES = [
    ('ledger', 'st_ledger.tscn'), ('swm_window', 'st_swm.tscn'), ('swm_window/sub_naval', 'st_sub.tscn'),
    ('swm_window/sub_air', 'st_sub.tscn'), ('swm_window/sub_land', 'st_sub.tscn'), ('swm_list_entry', 'st_row.tscn'),
]


def strip_motions(root):
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = "# BlackICE's own: the statistics and strategic warfare windows fade (make_stats_screens.py) - begin"
    end = "# BlackICE's own: the statistics and strategic warfare windows fade - end"
    if begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
        open(path, 'wb').write(raw.encode('cp1252'))
        return 1
    return 0


def declare(root):
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN statistics (make_stats_scenes.py)'
    end = '# END statistics'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f)
                       for w, f in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    led, swm, sub, row = bodies()
    write(out, 'st_ledger.tscn', 'ledger', 'The Statistics window (the ledger)', led, 'metadata/openhoi_draws = true',
          parts=True)
    write(out, 'st_swm.tscn', 'swm', 'The Strategic Warfare overview', swm)
    write(out, 'st_sub.tscn', 'sub', 'A kind of the Strategic Warfare overview (naval, air or land)', sub)
    write(out, 'st_row.tscn', 'row', 'An enemy of the Strategic Warfare overview',
          row, 'metadata/openhoi_size = Vector2(322, 62)')
    write_words(root)
    declare(root)
    print('motions taken out:', strip_motions(root))


if __name__ == '__main__':
    main()
