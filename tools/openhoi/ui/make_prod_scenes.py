"""The production screen as scenes (2026-12-19, the scene rework of the country screens).

The screen is laid out as the diplomacy screen's is - one page of iron hanging from the screens' tabs, from the screen's
left edge to where the minimap's plate begins - in three columns:

  01 INDUSTRY    the IC as a large figure, the sliders' automation in a slot, and the six sliders: the game's own icon,
                 the title, the need as a key, a groove drawn in code with the share filled red, the amount large
  02 RESOURCES   the seven stocks and the bombs as tiles with the game's own icons, the strategic resources under them
  03 NEW ORDERS  three large keys - division, air wing, flotilla - with their signs drawn in code, and four small ones
  04 QUEUE       the build queue: a row a line, its state a coloured edge, the counter, the name, the date and a
                 progress bar, the IC, the priority keys and cancel
  05 NEEDS       what the theatres ask for, Theatre Forces and the automatic deployment's switch
  06 CONVOYS     the free transports and escorts, a new convoy's key, the convoys' rows
  07 TRADE       the trade routes' rows

Scenes written (interface/openhoi/scenes/):
  prod_page.tscn      country_production (the page; it drops in from the tabs and goes back up by itself)
  prod_slider.tscn    domesticpanel_slider (one of the six; the engine puts them in the page's domestic_eco_slider_start)
  prod_queue.tscn     queue_entry            prod_need.tscn    ai_need_entry
  prod_convoy.tscn    convoy_entry           prod_trade.tscn   production_trade_item
  prod_opener_sliders.tscn, prod_opener_trade.tscn  BlackICE's two openers (Sliders AI, Trade AI), windows of their own
                      that the engine puts beside the screen: they stand where the page says (Engine meta bi_prod_*)

One script for all of them, dispatching on KIND. Every element the engine binds is hosted, bare where the scene draws its
face from window.StateOf, shown where it is the game's own picture (the stocks' icons, the counters, the sliders' icons).
Lists are hosted shown, sized by the host (openhoi_size) and their bars bare (openhoi_bar), the scene drawing the rail.
Quiet under the pointer: the engine's clicks only.

Usage: python make_prod_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402

SCRIPT = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/country_production.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_prod_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const STENCIL := 'gfx/fonts/bi_menu_foot.ttf'
const MONO := 'gfx/fonts/bi_mono.ttf'
const TEXT := 'gfx/fonts/bi_text.ttf'
const RED := Color(0.72, 0.09, 0.07)
const LIT := Color(0.93, 0.16, 0.12)
const REST := Color(0.745, 0.76, 0.79)
const WHITE := Color(0.95, 0.93, 0.89)
const DIM := Color(0.46, 0.47, 0.51)
const OFF := Color(0.3, 0.3, 0.33)
const GOOD := Color(0.52, 0.78, 0.46)
const BAD := Color(0.96, 0.36, 0.28)
const MID := Color(0.93, 0.74, 0.38)
const WELL := Color(0.018, 0.018, 0.022, 0.62)
const TILE := Color(0.07, 0.072, 0.08, 0.92)
const SLOT := Color(0.012, 0.012, 0.016, 0.9)
# The page's columns: industry, the middle, the right; the margins and gaps between; the first section's head.
const M := 18.0
const GAP := 16.0
const AW := 400.0
const CW := 400.0
const LEAST_MIDDLE := 560.0
const TOP := 80.0
# How far the page reaches past the screen's left edge, and the room the minimap's plate takes at the right.
const EDGE := 16.0
const RIGHT_ROOM := 404.0
# Industry: the IC's block, the sliders from under it, a slider's row; the bar's length and its file's own.
const SLIDERS_Y := 128.0
const SLIDER_ROW := 64.0
const BAR_W := 234.0
const BAR_FILE := Vector2(396, 16)
const BAR_ENDS := 16.0
const VALUE_W := 84.0
const IND_H := 128.0 + 6.0 * 64.0 + 10.0
# Resources: a tile's height and the gap between.
const TILE_H := 48.0
const TILE_GAP := 6.0
const ORDERS_H := 172.0
const NEEDS_H := 262.0
# BlackICE's Industry card, between the convoys and the trade (script/openhoi/windows/bice/industry.lua).
const BICE_H := 146.0
const CONVOYS_H := 222.0
const RESOURCES := ['energy', 'metal', 'rm', 'oil', 'supplies', 'fuel', 'money', 'nuke']
const SLIDER_ICONS := ['slider_icon_upgrades', 'slider_icon_reinf', 'slider_icon_supplies', 'slider_icon_production',
	'slider_icon_cgoods', 'slider_icon_lendlease']
const BIG_KEYS := [['build_division_button', 'OPENHOI_PROD_DIVISION', 'D', 'division'],
	['build_air_button', 'OPENHOI_PROD_AIR', 'A', 'air'], ['build_ship_button', 'OPENHOI_PROD_FLOTILLA', 'F', 'ship']]
const SMALL_KEYS := [['brig_attach', 'OPENHOI_PROD_BRIGADE', 'B', 'brigade'],
	['underground', 'OPENHOI_PROD_RESISTANCE', '', 'star'], ['convoy', 'OPENHOI_PROD_TRANSPORTS', '', 'cargo'],
	['escort', 'OPENHOI_PROD_ESCORTS', '', 'escort']]
const PRIO := ['max_prio', 'prio', 'non_prio', 'max_non_prio']

var window
var stencil: FontFile
var mono: FontFile
var text_font: FontFile
var el := {}            # an element's name: the element the engine built in its host here
var light := {}         # a hoverable's light, nought to one, eased
var plates := {}
var words := {}         # this scene's own words, localised once
var strip := RegEx.new()
var laid := 0           # frames laid out since shown; laid every frame for a few, then on a new screen size
var last_view := Vector2.ZERO
var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var going := false
var sweep := 1.0        # the sections' hairlines drawn out after the page lands
var row_w := 560.0      # a row's width: its list's, found as it is laid out
var knob: Control = null    # a slider's knob, the scrollbar's own child

func openhoi_ready(w):
	window = w
	stencil = _font(STENCIL)
	mono = _font(MONO)
	text_font = _font(TEXT)
	strip.compile('§.')
	var iron = load(window.ModFile('interface/openhoi/scenes/common/hud_iron.gdshader'))
	for child in get_children():
		if child is ColorRect and child.has_meta('plate'):
			var m := ShaderMaterial.new()
			m.shader = iron
			child.material = m
			plates[String(child.name)] = child
	_words(['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_DIP_AUTOMATION', 'OPENHOI_PROD_INDUSTRY', 'OPENHOI_PROD_RESOURCES',
			'OPENHOI_PROD_ORDERS', 'OPENHOI_PROD_QUEUE', 'OPENHOI_PROD_NEEDS', 'OPENHOI_PROD_CONVOYS', 'OPENHOI_PROD_TRADE',
			'OPENHOI_PROD_SLIDERS', 'OPENHOI_PROD_ON_SCHEDULE', 'OPENHOI_PROD_SHORT', 'OPENHOI_PROD_NOT_STARTED',
			'OPENHOI_PROD_COL_ORDER', 'OPENHOI_PROD_COL_DONE', 'OPENHOI_PROD_COL_IC', 'OPENHOI_PROD_COL_PRIORITY',
			'OPENHOI_PROD_DIVISION', 'OPENHOI_PROD_AIR', 'OPENHOI_PROD_FLOTILLA', 'OPENHOI_PROD_BRIGADE',
			'OPENHOI_PROD_RESISTANCE', 'OPENHOI_PROD_TRANSPORTS', 'OPENHOI_PROD_ESCORTS', 'OPENHOI_PROD_NEW_CONVOY',
			'OPENHOI_PROD_FREE', 'OPENHOI_PROD_UNIT', 'OPENHOI_PROD_BUILD'])

# A typeface read from the mod once and kept for every scene after (a list's rows are made by the dozen: each reading
# its own three files stalled the frame).
func _font(path: String) -> FontFile:
	# Kept on the scene tree's root, which is freed before the renderer is: kept on the engine, the typefaces outlived it
	# and their glyphs' textures were reported leaked as the game quit.
	var keeper: Node = (Engine.get_main_loop() as SceneTree).root
	var key := 'bi_font_' + path.get_file().get_basename()
	if keeper.has_meta(key):
		return keeper.get_meta(key)
	var font := FontFile.new()
	font.load_dynamic_font(window.ModFile(path))
	keeper.set_meta(key, font)
	return font

# The scene's words, localised once for every scene after: kept by key.
func _words(keys: Array):
	var keeper: Node = (Engine.get_main_loop() as SceneTree).root
	var kept: Dictionary = keeper.get_meta('bi_words', {})
	for k in keys:
		if not kept.has(k):
			kept[k] = window.Localise(k)
	keeper.set_meta('bi_words', kept)
	words = kept

func _ready():
	_collect(self)
	for n in el:
		light[n] = 0.0
	if KIND == 'page':
		drop = 1.0
	if KIND.begins_with('opener'):
		modulate.a = 0.0

func _collect(n: Node):
	for child in n.get_children():
		if child.has_meta('openhoi_element') and child.get_child_count() > 0:
			el[String(child.name)] = child.get_child(0)
		elif not child.has_meta('openhoi_element') and child is Control and not (child is ColorRect):
			_collect(child)

# The page shown: it drops from under the screens' tabs, as a sheet pulled down by its bookmark; its sections' red lines
# drawn out after it lands.
func _notification(what):
	if KIND != 'page' or what != NOTIFICATION_VISIBILITY_CHANGED:
		return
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
	motion.tween_property(self, 'sweep', 1.0, 0.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

# The page hidden: the engine holds it on the screen as long as this says, and it goes back up under the tabs.
func openhoi_going() -> float:
	if KIND != 'page':
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'drop', 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_callback(func():
		going = false
		_publish(false))
	return 0.25

func _height() -> float:
	return get_viewport_rect().size.y - window.global_position.y

func _st(n: String) -> Dictionary:
	var e = el.get(n)
	if e == null:
		return {}
	return window.StateOf(e)

func _txt(n: String) -> String:
	return _plain(_st(n).get('text', ''))

# Where an element stands, in this scene's coordinates.
func _r(n: String) -> Rect2:
	var e = el.get(n)
	if e == null:
		return Rect2()
	return _rect_of(e)

func _rect_of(e: Control) -> Rect2:
	if not e.is_visible_in_tree():
		return Rect2()
	var t: Transform2D = get_global_transform().affine_inverse() * e.get_global_transform()
	return Rect2(t.origin, e.size * t.get_scale())

# An element moved so that it stands at a point of this scene, sized to fill a rectangle where one is given: its host
# moved, the element scaled.
func _put(e, at: Vector2, size := Vector2.ZERO):
	if e == null:
		return
	var host: Control = e.get_parent()
	if size != Vector2.ZERO and e.size.x > 0.0 and e.size.y > 0.0:
		e.scale = size / e.size
	var g: Vector2 = get_global_transform() * at
	var local: Vector2 = host.get_parent().get_global_transform().affine_inverse() * g
	host.position = local - e.position

# A picture of the game's own fitted into a box, kept in proportion, about the box's middle.
func _fit_in(e, box: Rect2):
	if e == null or e.size.x <= 0.0 or e.size.y <= 0.0:
		return
	var k: float = min(box.size.x / e.size.x, box.size.y / e.size.y)
	_put(e, box.get_center() - e.size * k / 2.0, e.size * k)

func _plain(t: String) -> String:
	return strip.sub(t, '', true).strip_edges()

# The colour a figure's text asks for by its escapes: the first of red, green or yellow in it, or the base.
func _tone(raw: String, base: Color) -> Color:
	var parts := raw.split(char(167))
	for i in range(1, parts.size()):
		var c := parts[i].substr(0, 1)
		if c == 'R':
			return BAD
		if c == 'G':
			return GOOD
		if c == 'Y' or c == 'O':
			return MID
	return base

func _process(delta):
	if window == null:
		return
	if KIND.begins_with('opener'):
		_follow_page()
	if not is_visible_in_tree():
		return
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	if laid < 12:
		laid += 1
		_lay_out()
	for n in el:
		var s := _st(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var to := 1.0 if over else 0.0
		var v: float = light[n]
		light[n] = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
	if KIND == 'page':
		position.y = -drop * (_height() + 40.0)
		_publish(true)
	queue_redraw()

# ---------------------------------------------------------------------------------------------------------------------
# BlackICE's openers: windows of their own beside the screen, put where the page keeps room for them.

# The page says where each opener stands, in the screen's coordinates, every frame it is up - so that they come and go
# with it - and takes that back when it has gone.
func _publish(up: bool):
	if not up:
		for k in ['bi_prod_opener_sliders', 'bi_prod_opener_trade']:
			if Engine.has_meta(k):
				Engine.remove_meta(k)
		return
	var c := _columns()
	var ax: float = c[0]
	var cx: float = c[3]
	var foot: float = _height() - 17.0
	var g := get_global_transform()
	# Where the page stands, for the order windows that come up in its place (make_build_scenes.py).
	Engine.set_meta('bi_prod_origin', window.global_position)
	Engine.set_meta('bi_prod_opener_sliders', Rect2(g * Vector2(ax + AW - 12.0 - 214.0, TOP + 88.0), Vector2(214, 32)))
	Engine.set_meta('bi_prod_opener_trade', Rect2(g * Vector2(cx + 12.0, foot - 40.0), Vector2(CW - 24.0, 28)))

func _follow_page():
	var key := 'bi_prod_' + KIND
	var b = el.get('open')
	if b == null:
		return
	var host: Control = b.get_parent()
	if not Engine.has_meta(key):
		modulate.a = 0.0
		host.visible = false
		return
	host.visible = true
	modulate.a = min(1.0, modulate.a + get_process_delta_time() * 6.0)
	var r: Rect2 = Engine.get_meta(key)
	var at: Vector2 = get_global_transform().affine_inverse() * r.position
	_put(b, at, r.size)
	queue_redraw()

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

# The sliders' automation's slot, beside the IC's tile, level with its top; Sliders AI under it, level with its foot.
func _slider_slot(ax: float) -> Rect2:
	return Rect2(ax + AW - 12.0 - 214.0, TOP + 44.0, 214.0, 36.0)

func _columns() -> Array:
	var right: float = get_viewport_rect().size.x - RIGHT_ROOM - window.global_position.x
	var ax := M
	var cx: float = max(right - M - CW, ax + AW + GAP + LEAST_MIDDLE + GAP)
	var bx := ax + AW + GAP
	var bw: float = cx - GAP - bx
	return [ax, bx, bw, cx, right]

# A row's width, its list's: the first parent wide enough to be the list, less its rail's room.
func _list_width() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return row_w

func _lay_out():
	match KIND:
		'page': _lay_page()
		'slider': _lay_slider()
		'queue': _lay_queue()
		'need': _lay_need()
		'convoy': _lay_convoy()
		'trade': _lay_trade()

func _lay_page():
	var c := _columns()
	var ax: float = c[0]
	var bx: float = c[1]
	var bw: float = c[2]
	var cx: float = c[3]
	var right: float = c[4]
	var foot: float = _height() - 17.0
	# Tooltips of this page and what is docked in it to its right, over the blurred map, level with what is hovered.
	set_meta('openhoi_tips_at', right + 34.0)
	if plates.has('Page'):
		var r: ColorRect = plates['Page']
		var shadow := 26.0
		r.position = Vector2(-EDGE, -4.0 - shadow)
		r.size = Vector2(right + EDGE + shadow, _height() + 4.0 + EDGE + shadow)
		r.material.set_shader_parameter('size', r.size)
		r.material.set_shader_parameter('open', Vector4(0, 1, 1, 0))
		r.material.set_shader_parameter('shadow', shadow)
		r.material.set_shader_parameter('cut', 26.0)
		r.material.set_shader_parameter('corner', 1.0)
	# The header: the automation's slot and the close key at the right.
	var close_at := Vector2(right - M - 34.0, 20.0)
	_put(el.get('close_button'), close_at, Vector2(34, 34))
	_put(el.get('mode_arrow_right'), Vector2(close_at.x - 44.0, 25.0), Vector2(24, 24))
	_put(el.get('mode_arrow_left'), Vector2(close_at.x - 214.0, 25.0), Vector2(24, 24))
	_put(el.get('automation_setting'), Vector2(close_at.x - 186.0, 30.0))
	_put(el.get('headline_prod'), Vector2(28, 30))
	# 01 Industry: the IC, the sliders' automation in a slot at the right, the six sliders.
	_put(el.get('ic_value'), Vector2(ax + 12.0, TOP + 44.0), Vector2(160, 60))
	var slot := _slider_slot(ax)
	_put(el.get('slider_arrow_left'), Vector2(slot.position.x + 4.0, slot.position.y + 6.0), Vector2(24, 24))
	_put(el.get('slider_arrow_right'), Vector2(slot.end.x - 28.0, slot.position.y + 6.0), Vector2(24, 24))
	_put(el.get('slider_automation_setting'), Vector2(slot.position.x + 30.0, slot.position.y + 10.0))
	var place = get_node_or_null('domestic_eco_slider_start')
	if place != null:
		place.position = Vector2.ZERO
		var i := 0
		for child in place.get_children():
			if child is Control:
				# The bar's left end, under the slider's title: the row from the icon at its left.
				child.position = Vector2(ax + 12.0 + 44.0, TOP + SLIDERS_Y + i * SLIDER_ROW + 38.0)
				i += 1
	for i in range(SLIDER_ICONS.size()):
		_fit_in(el.get(SLIDER_ICONS[i]), Rect2(ax + 14.0, TOP + SLIDERS_Y + i * SLIDER_ROW + 14.0, 34, 34))
	# 02 Resources: two columns of tiles, the strategic resources under them.
	var ry := TOP + IND_H + 12.0
	var tw := (AW - 24.0 - 8.0) / 2.0
	for i in range(RESOURCES.size()):
		var t := Rect2(ax + 12.0 + (i % 2) * (tw + 8.0), ry + 44.0 + (i / 2) * (TILE_H + TILE_GAP), tw, TILE_H)
		var n: String = RESOURCES[i]
		var label := n + '_label'
		var value := n + '_value'
		if n == 'nuke':
			label = 'nukes_label'
			value = 'nukes_value'
		_fit_in(el.get(n + '_icon'), Rect2(t.position.x + 6.0, t.position.y + 7.0, 34, 34))
		_put(el.get(label), Vector2(t.position.x + 48.0, t.position.y + 4.0), Vector2(tw - 54.0, 14))
		_put(el.get(value), Vector2(t.position.x + 48.0, t.position.y + 18.0), Vector2(tw - 54.0, 26))
	var sy := ry + 44.0 + 4.0 * (TILE_H + TILE_GAP) + 4.0
	_put(el.get('strat_resources_label'), Vector2(ax + 14.0, sy + 2.0))
	var sr = el.get('strat_resources')
	if sr != null:
		sr.size = Vector2(AW - 24.0 - 12.0, 34)
		_put(sr, Vector2(ax + 18.0, sy + 20.0))
	# 03 New orders: three large keys, four small under them.
	var kw := (bw - 24.0 - 2.0 * 8.0) / 3.0
	for i in range(BIG_KEYS.size()):
		_put(el.get(BIG_KEYS[i][0]), Vector2(bx + 12.0 + i * (kw + 8.0), TOP + 44.0), Vector2(kw, 74))
	var sw := (bw - 24.0 - 3.0 * 8.0) / 4.0
	for i in range(SMALL_KEYS.size()):
		_put(el.get(SMALL_KEYS[i][0]), Vector2(bx + 12.0 + i * (sw + 8.0), TOP + 126.0), Vector2(sw, 34))
	# 04 The queue.
	var qy := TOP + ORDERS_H + 12.0
	var ql = el.get('build_queue')
	if ql != null:
		_put(ql, Vector2(bx + 12.0, qy + 62.0))
		ql.Resize(Vector2(bw - 24.0 - 10.0, foot - 8.0 - (qy + 62.0)))
	# 05 Needs: the list, Theatre Forces and the deployment's switch at its foot.
	var nl = el.get('ai_need_queue')
	if nl != null:
		_put(nl, Vector2(cx + 12.0, TOP + 44.0))
		nl.Resize(Vector2(CW - 24.0 - 10.0, NEEDS_H - 44.0 - 50.0))
	_put(el.get('theatres_assign_button'), Vector2(cx + 12.0, TOP + NEEDS_H - 42.0), Vector2(150, 30))
	_put(el.get('auto_deployment_checkbox'), Vector2(cx + CW - 12.0 - 40.0, TOP + NEEDS_H - 36.0), Vector2(40, 20))
	_put(el.get('auto_deployment_label'), Vector2(cx + 200.0, TOP + NEEDS_H - 34.0))
	_put(el.get('theatres_calc_button'), Vector2(cx, TOP), Vector2(1, 1))
	# 06 Convoys: the free ships as two figures, a new convoy's key, the list.
	var cy := TOP + NEEDS_H + 12.0
	_fit_in(el.get('icon_transport_small'), Rect2(cx + 18.0, cy + 48.0, 26, 20))
	_put(el.get('transports_value'), Vector2(cx + 50.0, cy + 48.0), Vector2(90, 20))
	_fit_in(el.get('icon_escort_small'), Rect2(cx + 148.0, cy + 48.0, 26, 20))
	_put(el.get('escorts_value'), Vector2(cx + 180.0, cy + 48.0), Vector2(90, 20))
	_put(el.get('convoy_button'), Vector2(cx + CW - 12.0 - 124.0, cy + 42.0), Vector2(124, 32))
	var cl = el.get('convoy_queue')
	if cl != null:
		_put(cl, Vector2(cx + 12.0, cy + 82.0))
		cl.Resize(Vector2(CW - 24.0 - 10.0, CONVOYS_H - 82.0 - 10.0))
	# 08 BlackICE's Industry, docked by the engine in its node.
	var bice = get_node_or_null('BiceIndustry')
	if bice != null:
		bice.position = Vector2(cx, cy + CONVOYS_H + 12.0)
		bice.size = Vector2(CW, BICE_H)
	# 07 Trade: its columns' heads over the list, BlackICE's Trade AI at the foot.
	var ty := cy + CONVOYS_H + 12.0 + (BICE_H + 12.0 if bice != null else 0.0)
	_put(el.get('trades_label'), Vector2(cx + 20.0, ty + 44.0))
	# Over the rows' own columns: a row is the list's width, its icons 196 and 110 from its right.
	var lw := CW - 24.0 - 10.0 - 4.0
	_put(el.get('export_label'), Vector2(cx + 12.0 + lw - 196.0, ty + 44.0))
	_put(el.get('import_label'), Vector2(cx + 12.0 + lw - 110.0, ty + 44.0))
	var tl = el.get('trade_list')
	if tl != null:
		_put(tl, Vector2(cx + 12.0, ty + 64.0))
		tl.Resize(Vector2(CW - 24.0 - 10.0, foot - 52.0 - (ty + 64.0)))

# A slider: the window's corner is the bar's left end, its title and need above it, its amount at its right. The bar
# itself stays where its file puts it - the engine lays the limit's marker by it - and is drawn out to BAR_W.
func _lay_slider():
	var bar = el.get('actual_slider')
	if bar != null:
		# The bar's own length and place, whichever slider's file it is (production's, the technology screen's).
		bar.scale = Vector2(BAR_W / bar.size.x, 22.0 / bar.size.y)
		bar.get_parent().position = Vector2(0, -3.0) - bar.position
		knob = bar.get_node_or_null('Slider')
	_put(el.get('title'), Vector2(0, -30.0), Vector2(BAR_W - 104.0, 16))
	_put(el.get('ic_need_button'), Vector2(BAR_W - 98.0, -32.0), Vector2(98, 22))
	_put(el.get('need'), Vector2(BAR_W - 94.0, -30.0), Vector2(90, 16))
	_put(el.get('value'), Vector2(BAR_W + 14.0, -32.0), Vector2(VALUE_W, 44))

func _lay_queue():
	row_w = _list_width()
	var w := row_w
	var ct = el.get('counter_type')
	if ct != null:
		_put(ct, Vector2(32, 23) - ct.size / 2.0)
	_put(el.get('unit_name'), Vector2(62, 4), Vector2(max(w - 400.0, 80.0), 20))
	_put(el.get('original_country'), Vector2(62, 28), Vector2(20, 13))
	for i in range(PRIO.size()):
		_put(el.get(PRIO[i]), Vector2(w - 26.0 - 8.0 - 89.0 + i * 23.0, 12), Vector2(20, 22))
	_put(el.get('cancel'), Vector2(w - 26.0, 12), Vector2(22, 22))

func _lay_need():
	row_w = _list_width()
	var w := row_w
	_put(el.get('name'), Vector2(10, 4), Vector2(w - 96.0, 20))
	_put(el.get('needs'), Vector2(10, 27))
	_put(el.get('build'), Vector2(w - 74.0, 10), Vector2(70, 28))

func _lay_convoy():
	row_w = _list_width()
	var w := row_w
	_put(el.get('select'), Vector2(0, 0), Vector2(w, 26))
	var icons := ['icon_energy_mini', 'icon_metal_mini', 'icon_raremat_mini', 'icon_oil_mini', 'icon_supplies_mini', 'icon_fuel_mini']
	for i in range(icons.size()):
		_put(el.get(icons[i]), Vector2(w - 170.0 + i * 16.0, 5))

func _lay_trade():
	row_w = _list_width()
	var w := row_w
	var nm = el.get('name')
	if nm != null:
		nm.scale = Vector2(1.15, 1.15)
		_put(nm, Vector2(8, 4))
	_put(el.get('inactive_icon'), Vector2(w - 222.0, 6))
	var gives = el.get('purchase_box')
	if gives != null:
		gives.size = Vector2(80, 24)
		_put(gives, Vector2(w - 196.0, 2))
	var gets = el.get('sales_box')
	if gets != null:
		gets.size = Vector2(80, 24)
		_put(gets, Vector2(w - 110.0, 2))
	_put(el.get('cancel'), Vector2(w - 24.0, 4), Vector2(20, 20))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page': _draw_page()
		'slider': _draw_slider()
		'queue': _draw_queue()
		'need': _draw_need()
		'convoy': _draw_convoy()
		'trade': _draw_trade()
		'opener_sliders', 'opener_trade': _draw_opener()

func _cut(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), Vector2(r.end.x, r.end.y - cut),
		Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])

# The largest size from px down to least at which the text, its letters spaced, fits the room.
func _fit(font: Font, s: String, room: float, px: int, least: int, spacing := 0.0) -> int:
	while px > least and _width(font, s, px, spacing) > room:
		px -= 1
	return px

func _width(font: Font, s: String, px: int, spacing: float) -> float:
	var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	return w + spacing * max(s.length() - 1, 0)

# Text with letters spaced, from its left, about its centre or to its right.
func _text(font: Font, s: String, at: Vector2, px: int, colour: Color, spacing := 0.0, align := 0):
	var x := at.x
	if align == 1:
		x -= _width(font, s, px, spacing) / 2.0
	elif align == 2:
		x -= _width(font, s, px, spacing)
	if spacing == 0.0:
		draw_string(font, Vector2(x, at.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, colour)
		return
	for ch in s:
		draw_string(font, Vector2(x, at.y), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, px, colour)
		x += font.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + spacing

# Text cut with an ellipsis to the room it has.
func _clip(font: Font, s: String, room: float, px: int) -> String:
	if font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x <= room:
		return s
	var t := s
	while t.length() > 1 and font.get_string_size(t + '...', HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
		t = t.substr(0, t.length() - 1)
	return t.strip_edges() + '...'

# A section of the page: a well sunk into the iron, its head - a red index in mono and the title in stencil - and a red
# line under the head, drawn out as the page lands.
func _section(r: Rect2, index: String, title: String, note := ''):
	draw_colored_polygon(_cut(r, 12.0), WELL)
	draw_rect(Rect2(r.position, Vector2(r.size.x, 2.0)), Color(0, 0, 0, 0.5))
	draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 12.0, r.end.y), Color(1, 1, 1, 0.05), 1.0)
	draw_rect(Rect2(r.position.x, r.position.y + 6.0, 3.0, 22.0), RED)
	_text(mono, index, Vector2(r.position.x + 12.0, r.position.y + 23.0), 11, Color(LIT, 0.9), 1.0)
	_text(stencil, title.to_upper(), Vector2(r.position.x + 36.0, r.position.y + 26.0), 22, WHITE, 1.5)
	if note != '':
		_text(mono, note.to_upper(), Vector2(r.end.x - 12.0, r.position.y + 22.0), 9, DIM, 2.0, 2)
	var y := r.position.y + 34.0
	var long := (r.size.x - 20.0) * sweep
	draw_line(Vector2(r.position.x + 10.0, y), Vector2(r.position.x + 10.0 + long, y), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(r.position.x + 10.0, y), Vector2(r.position.x + 10.0 + min(long, 56.0), y), RED, 1.0)

# A row's strip: a faint band and a line under it; warmed and marked at its left under the pointer.
func _strip(r: Rect2, t: float):
	draw_rect(Rect2(r.position.x, r.end.y - 1.0, r.size.x, 1.0), Color(1, 1, 1, 0.035))
	if t > 0.01:
		draw_rect(r, Color(0.16, 0.07, 0.06, 0.45 * t))
		draw_rect(Rect2(r.position.x, r.position.y + 2.0, 2.0, r.size.y - 4.0), Color(LIT, t))

# A recess sunk into the iron, its upper edge in shadow.
func _recess(r: Rect2, cut := 6.0, a := 0.9):
	draw_colored_polygon(_cut(r, cut), Color(SLOT, a))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 2.0)), Color(0, 0, 0, 0.6))

# A tile standing a little out of its well.
func _tile(r: Rect2, cut := 7.0):
	draw_colored_polygon(_cut(r, cut), TILE)
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.06))

# A list's rail drawn where its bare bar takes the mouse, at the list's right edge.
func _rail(list_name: String):
	var e = el.get(list_name)
	if e == null:
		return
	var s: Dictionary = window.StateOf(e)
	if not s.get('scrolls', false):
		return
	var r := _rect_of(e)
	var x := r.end.x + 5.0
	draw_rect(Rect2(x, r.position.y, 3.0, r.size.y), Color(0, 0, 0, 0.5))
	var view: float = s.get('view', 1.0)
	var h: float = max(r.size.y * view, 18.0)
	var y: float = r.position.y + (r.size.y - h) * float(s.get('value', 0.0))
	draw_rect(Rect2(x, y, 3.0, h), Color(0.5, 0.5, 0.54, 0.8))
	draw_rect(Rect2(x, y, 3.0, 2.0), LIT)

# A key of iron with words: lifted and lit from below under the pointer, greyed where it may not be pressed.
func _key(r: Rect2, label: String, t: float, off: bool, held := false, chosen := false, px := 11):
	var lift := 1.5 * t - (1.0 if held else 0.0)
	var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
	draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 2.0 + lift), k.size), 5.0), Color(0, 0, 0, 0.35))
	var base := Color(0.095, 0.097, 0.107, 0.97)
	if chosen:
		base = Color(0.17, 0.075, 0.065, 0.98)
	if off:
		base = Color(0.06, 0.06, 0.066, 0.9)
	draw_colored_polygon(_cut(k, 5.0), base.lerp(Color(0.15, 0.1, 0.092, 0.98), t))
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.05 * t))
	if not off:
		draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 5.0, k.end.y), Color(LIT, (0.9 if chosen else 0.18) + 0.7 * t), 1.0)
	if label != '':
		var size := _fit(mono, label, k.size.x - 12.0, px, 7, 1.0)
		var col := OFF if off else (WHITE if chosen else REST.lerp(WHITE, t))
		_text(mono, label, Vector2(k.get_center().x, k.get_center().y + size * 0.36), size, col, 1.0, 1)

func _chevron(c: Vector2, pointing: float, colour: Color, w := 2.0):
	draw_polyline(PackedVector2Array([c + Vector2(-3.0 * pointing, -6.0), c + Vector2(3.0 * pointing, 0.0), c + Vector2(-3.0 * pointing, 6.0)]), colour, w)

func _vchevron(c: Vector2, up: float, colour: Color):
	draw_polyline(PackedVector2Array([c + Vector2(-5.0, 2.5 * up), c + Vector2(0.0, -2.5 * up), c + Vector2(5.0, 2.5 * up)]), colour, 2.0)

# A bar of the slot's automation kind: two arrows and a word between, in a slot sunk into the iron.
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

# A switch of iron: a track, red when on, its knob at the side it is set to.
func _switch(n: String, label_name: String, room: float):
	var sw := _r(n)
	if sw.size.x <= 0.0:
		return
	var on: bool = _st(n).get('checked', false)
	var t: float = light.get(n, 0.0)
	var off: bool = _st(n).get('disabled', false)
	var track := Rect2(sw.position.x, sw.position.y + 3.0, 40.0, 14.0)
	draw_rect(track, Color(0.012, 0.012, 0.016, 0.95).lerp(Color(0.2, 0.05, 0.04, 0.95), 1.0 if on else 0.0))
	draw_rect(track, Color(1, 1, 1, 0.08 + 0.2 * t), false, 1.0)
	var knob_r := Rect2(track.position.x + (22.0 if on else 2.0), track.position.y + 2.0, 16.0, 10.0)
	draw_rect(knob_r, OFF if off else (LIT if on else REST.lerp(WHITE, t)))
	var word: String = _txt(label_name).to_upper()
	_text(mono, word, Vector2(track.position.x - 10.0, track.position.y + 11.0), _fit(mono, word, room, 10, 6, 2.0), REST.lerp(WHITE, t), 2.0, 2)

# A NATO frame, the sign a land unit stands in.
func _frame(c: Vector2, w: float, h: float, col: Color, stroke := 3.0):
	var r := Rect2(c - Vector2(w, h) / 2.0, Vector2(w, h))
	draw_rect(r, col, false, stroke)
	return r

# The signs of what a key orders, drawn in code: solid, at the stencil's weight.
func _sign(kind: String, c: Vector2, s: float, col: Color):
	match kind:
		'division':
			var r: Rect2 = _frame(c + Vector2(0, 4.0 * s), 42.0 * s, 26.0 * s, col, 3.0)
			draw_line(r.position, r.end, col, 3.0)
			draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.position.y), col, 3.0)
			for dx in [-7.0, 7.0]:
				var p := c + Vector2(dx * s, -17.0 * s)
				draw_line(p + Vector2(-4, -4) * s, p + Vector2(4, 4) * s, col, 2.5)
				draw_line(p + Vector2(-4, 4) * s, p + Vector2(4, -4) * s, col, 2.5)
		'brigade':
			var r2: Rect2 = _frame(c + Vector2(0, 4.0 * s), 30.0 * s, 18.0 * s, col, 2.5)
			draw_line(r2.position, r2.end, col, 2.0)
			draw_line(Vector2(r2.position.x, r2.end.y), Vector2(r2.end.x, r2.position.y), col, 2.0)
			var q := c + Vector2(0, -11.0 * s)
			draw_line(q + Vector2(-3, -3) * s, q + Vector2(3, 3) * s, col, 2.0)
			draw_line(q + Vector2(-3, 3) * s, q + Vector2(3, -3) * s, col, 2.0)
		'air':
			# A propeller's blades in a frame: two loops meeting at its middle.
			var r3: Rect2 = _frame(c + Vector2(0, 2.0 * s), 42.0 * s, 26.0 * s, col, 3.0)
			var m := r3.get_center()
			for side in [-1.0, 1.0]:
				var pts := PackedVector2Array()
				for i in range(17):
					var a := TAU * i / 16.0
					pts.append(m + Vector2(side * (7.0 + 7.0 * cos(a)) * s, 5.0 * sin(a) * s))
				draw_polyline(pts, col, 2.5)
		'ship':
			# A warship's side: the hull, the bridge and a funnel, a gun forward.
			var b := c + Vector2(0, 6.0 * s)
			var hull := PackedVector2Array([b + Vector2(-26, -4) * s, b + Vector2(26, -4) * s, b + Vector2(20, 6) * s,
				b + Vector2(-22, 6) * s])
			draw_colored_polygon(hull, col)
			draw_rect(Rect2(b + Vector2(-8, -12) * s, Vector2(14, 8) * s), col)
			draw_rect(Rect2(b + Vector2(-4, -19) * s, Vector2(5, 7) * s), col)
			draw_rect(Rect2(b + Vector2(9, -9) * s, Vector2(7, 5) * s), col)
			draw_line(b + Vector2(16, -7) * s, b + Vector2(25, -9) * s, col, 2.0)
		'cargo':
			var b2 := c + Vector2(0, 5.0 * s)
			draw_colored_polygon(PackedVector2Array([b2 + Vector2(-16, -3) * s, b2 + Vector2(16, -3) * s,
				b2 + Vector2(12, 4) * s, b2 + Vector2(-13, 4) * s]), col)
			draw_rect(Rect2(b2 + Vector2(-11, -9) * s, Vector2(7, 6) * s), col)
			draw_rect(Rect2(b2 + Vector2(-2, -9) * s, Vector2(7, 6) * s), col)
			draw_rect(Rect2(b2 + Vector2(8, -12) * s, Vector2(4, 9) * s), col)
		'escort':
			var b3 := c + Vector2(0, 5.0 * s)
			draw_colored_polygon(PackedVector2Array([b3 + Vector2(-16, -3) * s, b3 + Vector2(18, -3) * s,
				b3 + Vector2(12, 4) * s, b3 + Vector2(-13, 4) * s]), col)
			draw_rect(Rect2(b3 + Vector2(-5, -9) * s, Vector2(8, 6) * s), col)
			draw_rect(Rect2(b3 + Vector2(-2, -13) * s, Vector2(3, 4) * s), col)
			draw_line(b3 + Vector2(8, -5) * s, b3 + Vector2(15, -7) * s, col, 2.0)
			draw_line(b3 + Vector2(-12, -5) * s, b3 + Vector2(-18, -7) * s, col, 2.0)
		'star':
			# The resistance's star.
			var pts2 := PackedVector2Array()
			for i in range(10):
				var a2 := -PI / 2.0 + PI * i / 5.0
				var rad := (11.0 if i % 2 == 0 else 4.6) * s
				pts2.append(c + Vector2(cos(a2), sin(a2)) * rad)
			draw_colored_polygon(pts2, col)

func _draw_page():
	var c := _columns()
	var ax: float = c[0]
	var bx: float = c[1]
	var bw: float = c[2]
	var cx: float = c[3]
	var right: float = c[4]
	var foot: float = _height() - 17.0
	# The header.
	var title: String = _txt('headline_prod').to_upper()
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
	_draw_industry(ax)
	_draw_resources(ax)
	_draw_orders(bx, bw)
	# 04 The queue: its legend in the head, the columns' names over the list.
	var qy := TOP + ORDERS_H + 12.0
	var q := Rect2(bx, qy, bw, foot - qy)
	_section(q, '04', words['OPENHOI_PROD_QUEUE'])
	var lx := q.end.x - 12.0
	for item in [[words['OPENHOI_PROD_NOT_STARTED'], BAD], [words['OPENHOI_PROD_SHORT'], MID], [words['OPENHOI_PROD_ON_SCHEDULE'], GOOD]]:
		var word: String = String(item[0]).to_upper()
		_text(mono, word, Vector2(lx, qy + 22.0), 9, DIM, 1.5, 2)
		lx -= _width(mono, word, 9, 1.5) + 8.0
		draw_rect(Rect2(lx - 3.0, qy + 14.0, 3.0, 10.0), item[1])
		lx -= 18.0
	var hy := qy + 54.0
	var lw := bw - 24.0 - 10.0
	_text(mono, words['OPENHOI_PROD_COL_ORDER'].to_upper(), Vector2(bx + 12.0 + 62.0, hy), 9, DIM, 2.0)
	_text(mono, words['OPENHOI_PROD_COL_DONE'].to_upper(), Vector2(bx + 12.0 + lw - 325.0, hy), 9, DIM, 2.0)
	_text(mono, words['OPENHOI_PROD_COL_IC'].to_upper(), Vector2(bx + 12.0 + lw - 131.0, hy), 9, DIM, 2.0, 2)
	_text(mono, words['OPENHOI_PROD_COL_PRIORITY'].to_upper(), Vector2(bx + 12.0 + lw - 123.0, hy), 9, DIM, 2.0)
	draw_line(Vector2(bx + 12.0, hy + 5.0), Vector2(bx + 12.0 + lw, hy + 5.0), Color(1, 1, 1, 0.06), 1.0)
	_rail('build_queue')
	_page_needs(cx)
	_page_convoys(cx)
	_page_trade(cx, foot)

func _draw_industry(ax: float):
	var r := Rect2(ax, TOP, AW, IND_H)
	_section(r, '01', words['OPENHOI_PROD_INDUSTRY'])
	# The IC, large, its word under it.
	var ic := Rect2(ax + 12.0, TOP + 44.0, 170.0, 76.0)
	_tile(ic)
	draw_rect(Rect2(ic.position.x, ic.position.y + 6.0, 3.0, ic.size.y - 12.0), RED)
	var fig: String = _txt('ic_value')
	_text(stencil, fig, Vector2(ic.position.x + 14.0, ic.position.y + 50.0), _fit(stencil, fig, 112.0, 50, 26, 2.0), WHITE, 2.0)
	var fw := _width(stencil, fig, _fit(stencil, fig, 112.0, 50, 26, 2.0), 2.0)
	_text(stencil, 'IC', Vector2(ic.position.x + 22.0 + fw, ic.position.y + 50.0), 22, DIM, 1.0)
	var it: String = _txt('IC_title').to_upper()
	_text(mono, it, Vector2(ic.position.x + 14.0, ic.end.y - 9.0), _fit(mono, it, ic.size.x - 24.0, 9, 6, 2.0), DIM, 2.0)
	# The sliders' automation: its word over the setting, inside the slot.
	var slot := _slider_slot(ax)
	if _r('slider_arrow_left').size.x > 0.0:
		_recess(slot)
		_chevron(_r('slider_arrow_left').get_center(), -1.0, REST.lerp(LIT, light.get('slider_arrow_left', 0.0)))
		_chevron(_r('slider_arrow_right').get_center(), 1.0, REST.lerp(LIT, light.get('slider_arrow_right', 0.0)))
		_text(mono, words['OPENHOI_PROD_SLIDERS'].to_upper(), Vector2(slot.get_center().x, slot.position.y + 13.0), 8, DIM, 2.5, 1)
		var auto: String = _txt('slider_automation_setting').to_upper()
		_text(mono, auto, Vector2(slot.get_center().x, slot.position.y + 29.0), _fit(mono, auto, slot.size.x - 64.0, 13, 8, 1.5), WHITE, 1.5, 1)
	# The sliders' rows: a strip each under the slider the engine lays there.
	for i in range(6):
		var y := TOP + SLIDERS_Y + i * SLIDER_ROW
		draw_rect(Rect2(ax + 10.0, y + SLIDER_ROW - 1.0, AW - 20.0, 1.0), Color(1, 1, 1, 0.035))

func _draw_resources(ax: float):
	var ry := TOP + IND_H + 12.0
	var sy := ry + 44.0 + 4.0 * (TILE_H + TILE_GAP) + 4.0
	_section(Rect2(ax, ry, AW, sy + 66.0 - ry), '02', words['OPENHOI_PROD_RESOURCES'])
	var tw := (AW - 24.0 - 8.0) / 2.0
	for i in range(RESOURCES.size()):
		var t := Rect2(ax + 12.0 + (i % 2) * (tw + 8.0), ry + 44.0 + (i / 2) * (TILE_H + TILE_GAP), tw, TILE_H)
		var n: String = RESOURCES[i]
		var label := n + '_label'
		var value := n + '_value'
		if n == 'nuke':
			label = 'nukes_label'
			value = 'nukes_value'
		var lt: float = max(light.get(value, 0.0), light.get(n + '_icon', 0.0))
		_tile(t)
		if lt > 0.01:
			draw_rect(Rect2(t.position.x, t.position.y + 4.0, 2.0, t.size.y - 8.0), Color(LIT, lt))
		var lw: String = _txt(label).to_upper()
		_text(mono, lw, Vector2(t.position.x + 48.0, t.position.y + 16.0), _fit(mono, lw, tw - 56.0, 9, 6, 2.0), DIM, 2.0)
		# The stock in white, and the day's change after it in the colour of the way it went.
		var raw: String = _st(value).get('text', '')
		var open := raw.find('(')
		var stock := _plain(raw.substr(0, open)) if open >= 0 else _plain(raw)
		var change := _plain(raw.substr(open)) if open >= 0 else ''
		var px := _fit(mono, stock + ' ' + change, tw - 58.0, 18, 11)
		_text(mono, stock, Vector2(t.position.x + 48.0, t.position.y + 39.0), px, WHITE, 0.5)
		if change != '':
			var sw2 := _width(mono, stock, px, 0.5) + 8.0
			_text(mono, change, Vector2(t.position.x + 48.0 + sw2, t.position.y + 39.0), max(px - 3, 9), _tone(raw.substr(open), DIM), 0.5)
	var sl: String = _txt('strat_resources_label').to_upper()
	_text(mono, sl, Vector2(ax + 14.0, sy + 12.0), _fit(mono, sl, AW - 28.0, 9, 6, 2.0), DIM, 2.0)
	_recess(Rect2(ax + 12.0, sy + 17.0, AW - 24.0, 40.0), 6.0, 0.6)

func _draw_orders(bx: float, bw: float):
	_section(Rect2(bx, TOP, bw, ORDERS_H), '03', words['OPENHOI_PROD_ORDERS'])
	for key in BIG_KEYS:
		var n: String = key[0]
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var s := _st(n)
		var t: float = light.get(n, 0.0)
		var off: bool = s.get('disabled', false)
		var held: bool = s.get('held', false)
		var lift := 2.0 * t - (1.0 if held else 0.0)
		var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
		draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 3.0 + lift), k.size), 10.0), Color(0, 0, 0, 0.4))
		draw_colored_polygon(_cut(k, 10.0), Color(0.085, 0.087, 0.096, 0.97).lerp(Color(0.16, 0.095, 0.085, 0.98), t))
		draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.07 + 0.05 * t))
		# Light from under the key's foot, warmer under the pointer.
		for j in range(6):
			draw_rect(Rect2(k.position.x, k.end.y - 6.0 - j * 4.0, k.size.x - 10.0, 4.0), Color(LIT, (0.035 + 0.07 * t) * (1.0 - j / 6.0)))
		draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 10.0, k.end.y), Color(LIT, 0.5 + 0.5 * t), 2.0)
		var col := OFF if off else REST.lerp(WHITE, t)
		_sign(key[3], Vector2(k.position.x + 42.0, k.get_center().y), 1.0, col)
		var word: String = words[key[1]].to_upper()
		_text(stencil, word, Vector2(k.position.x + 80.0, k.get_center().y + 9.0), _fit(stencil, word, k.size.x - 112.0, 24, 13, 1.5), col, 1.5)
		if key[2] != '':
			var tag := Rect2(k.end.x - 26.0, k.position.y + 8.0, 16.0, 16.0)
			draw_rect(tag, Color(1, 1, 1, 0.08), false, 1.0)
			_text(mono, key[2], Vector2(tag.get_center().x, tag.end.y - 4.0), 10, DIM.lerp(WHITE, t), 0.0, 1)
	for key in SMALL_KEYS:
		var n2: String = key[0]
		var r2 := _r(n2)
		if r2.size.x <= 0.0:
			continue
		var s2 := _st(n2)
		var t2: float = light.get(n2, 0.0)
		var off2: bool = s2.get('disabled', false)
		_key(r2, '', t2, off2, s2.get('held', false))
		var lift2 := 1.5 * t2 - (1.0 if s2.get('held', false) else 0.0)
		var col2 := OFF if off2 else REST.lerp(WHITE, t2)
		_sign(key[3], Vector2(r2.position.x + 24.0, r2.get_center().y - lift2), 0.72, col2)
		var w2: String = words[key[1]].to_upper()
		_text(mono, w2, Vector2(r2.position.x + 46.0, r2.get_center().y + 4.0 - lift2), _fit(mono, w2, r2.size.x - 54.0, 11, 7, 1.5), col2, 1.5)

func _page_needs(cx: float):
	_section(Rect2(cx, TOP, CW, NEEDS_H), '05', words['OPENHOI_PROD_NEEDS'])
	_rail('ai_need_queue')
	draw_line(Vector2(cx + 10.0, TOP + NEEDS_H - 50.0), Vector2(cx + CW - 10.0, TOP + NEEDS_H - 50.0), Color(1, 1, 1, 0.05), 1.0)
	var tr := _r('theatres_assign_button')
	if tr.size.x > 0.0:
		var s := _st('theatres_assign_button')
		_key(tr, _plain(s.get('text', '')).to_upper(), light.get('theatres_assign_button', 0.0), s.get('disabled', false), s.get('held', false), false, 11)
	_switch('auto_deployment_checkbox', 'auto_deployment_label', CW - 12.0 - 40.0 - 10.0 - 172.0)

func _page_convoys(cx: float):
	var cy := TOP + NEEDS_H + 12.0
	_section(Rect2(cx, cy, CW, CONVOYS_H), '06', words['OPENHOI_PROD_CONVOYS'], words['OPENHOI_PROD_FREE'])
	for pair in [['icon_transport_small', 'transports_value', cx + 12.0], ['icon_escort_small', 'escorts_value', cx + 142.0]]:
		var t := Rect2(pair[2], cy + 42.0, 124.0, 32.0)
		_tile(t, 5.0)
		var raw: String = _st(pair[1]).get('text', '')
		var fig := _plain(raw)
		var open := fig.find('(')
		var have := fig.substr(0, open).strip_edges() if open >= 0 else fig
		_text(mono, have, Vector2(t.position.x + 40.0, t.position.y + 22.0), 17, WHITE, 0.5)
		if open >= 0:
			_text(mono, fig.substr(open), Vector2(t.position.x + 44.0 + _width(mono, have, 17, 0.5), t.position.y + 22.0), 12, GOOD, 0.5)
	var nr := _r('convoy_button')
	if nr.size.x > 0.0:
		var s := _st('convoy_button')
		var t2: float = light.get('convoy_button', 0.0)
		_key(nr, '', t2, s.get('disabled', false), s.get('held', false), true)
		var lift := 1.5 * t2 - (1.0 if s.get('held', false) else 0.0)
		var c := Vector2(nr.position.x + 18.0, nr.get_center().y - lift)
		draw_line(c + Vector2(-5, 0), c + Vector2(5, 0), WHITE, 2.5)
		draw_line(c + Vector2(0, -5), c + Vector2(0, 5), WHITE, 2.5)
		var w: String = words['OPENHOI_PROD_NEW_CONVOY'].to_upper()
		_text(mono, w, Vector2(nr.position.x + 32.0, nr.get_center().y + 4.0 - lift), _fit(mono, w, nr.size.x - 40.0, 11, 8, 1.5), WHITE, 1.5)
	var lr := _r('convoy_queue')
	if lr.size.x > 0.0:
		draw_line(Vector2(lr.position.x, lr.position.y - 4.0), Vector2(lr.end.x, lr.position.y - 4.0), Color(1, 1, 1, 0.06), 1.0)
	_rail('convoy_queue')

func _page_trade(cx: float, foot: float):
	var ty := TOP + NEEDS_H + 12.0 + CONVOYS_H + 12.0 + (BICE_H + 12.0 if has_node('BiceIndustry') else 0.0)
	_section(Rect2(cx, ty, CW, foot - ty), '07', words['OPENHOI_PROD_TRADE'])
	for n in ['trades_label', 'export_label', 'import_label']:
		var r := _r(n)
		if el.has(n):
			var word: String = _txt(n).to_upper()
			_text(mono, word, Vector2(r.position.x, ty + 56.0), 9, DIM, 2.0)
	draw_line(Vector2(cx + 12.0, ty + 61.0), Vector2(cx + CW - 22.0, ty + 61.0), Color(1, 1, 1, 0.06), 1.0)
	_rail('trade_list')
	draw_line(Vector2(cx + 10.0, foot - 50.0), Vector2(cx + CW - 10.0, foot - 50.0), Color(1, 1, 1, 0.05), 1.0)

# ---------------------------------------------------------------------------------------------------------------------
# The rows.

func _draw_slider():
	var bar = el.get('actual_slider')
	if bar == null:
		return
	var s: Dictionary = window.StateOf(bar)
	var held: bool = s.get('held', false)
	var over: bool = s.get('hovered', false)
	var locked: bool = s.get('disabled', false)
	var t: float = 1.0 if (over or held) else 0.0
	var br := _rect_of(bar)
	if br.size.x <= 0.0:
		return
	# The title, the need as a key, the amount.
	var title: String = _txt('title').to_upper()
	_text(mono, title, Vector2(0, -16.0), _fit(mono, title, BAR_W - 112.0, 13, 8, 1.5), REST.lerp(WHITE, t), 1.5)
	var nr := _r('ic_need_button')
	if nr.size.x > 0.0:
		var nt: float = light.get('ic_need_button', 0.0)
		_recess(nr, 5.0, 0.85)
		draw_rect(Rect2(nr.position.x, nr.position.y + 4.0, 2.0, nr.size.y - 8.0), Color(MID, 0.6 + 0.4 * nt))
		var need: String = _txt('need')
		_text(mono, need, Vector2(nr.position.x + 10.0, nr.position.y + 15.0), _fit(mono, need, nr.size.x - 16.0, 11, 8), REST.lerp(WHITE, nt), 0.5)
	var vr := Rect2(BAR_W + 14.0, -32.0, VALUE_W, 44.0)
	_recess(vr, 7.0)
	var raw: String = _st('value').get('text', '')
	var fig := _plain(raw)
	_text(mono, fig, Vector2(vr.end.x - 8.0, vr.position.y + 31.0), _fit(mono, fig, VALUE_W - 14.0, 24, 14), _tone(raw, WHITE), 0.5, 2)
	# The bar: its ends as small keys, a groove between with the share filled red, the knob of iron.
	var k: float = BAR_W / bar.size.x
	var less := Rect2(br.position.x, br.position.y, BAR_ENDS * k, br.size.y)
	var more := Rect2(br.end.x - BAR_ENDS * k, br.position.y, BAR_ENDS * k, br.size.y)
	for end in [[less, -1.0], [more, 1.0]]:
		var e: Rect2 = end[0]
		var c := e.get_center()
		draw_line(c + Vector2(-3.5, 0), c + Vector2(3.5, 0), DIM.lerp(REST, t), 2.0)
		if end[1] > 0.0:
			draw_line(c + Vector2(0, -3.5), c + Vector2(0, 3.5), DIM.lerp(REST, t), 2.0)
	var groove := Rect2(less.end.x + 3.0, br.get_center().y - 3.0, more.position.x - less.end.x - 6.0, 6.0)
	draw_rect(groove.grow_individual(1, 2, 1, 2), Color(SLOT, 0.95))
	draw_rect(Rect2(groove.position.x - 1.0, groove.position.y - 2.0, groove.size.x + 2.0, 2.0), Color(0, 0, 0, 0.6))
	var kx := groove.position.x
	if knob != null and knob.is_visible_in_tree():
		var kr := _rect_of(knob)
		kx = kr.get_center().x
	var fill := Rect2(groove.position, Vector2(max(kx - groove.position.x, 0.0), groove.size.y))
	draw_rect(fill, (OFF if locked else RED.lerp(LIT, t)))
	draw_rect(Rect2(fill.position, Vector2(fill.size.x, 1.0)), Color(1, 1, 1, 0.12))
	for q in [0.25, 0.5, 0.75]:
		draw_rect(Rect2(groove.position.x + groove.size.x * q, groove.end.y + 3.0, 1.0, 3.0), Color(1, 1, 1, 0.12))
	# The limit the slider may not go under, as a tick across the groove.
	var lim = el.get('limit')
	if lim != null and _st('limit').get('shown', false):
		var u: float = lim.position.x + lim.size.x / 2.0
		var lx: float = br.position.x + u * k
		draw_rect(Rect2(lx - 1.0, groove.position.y - 5.0, 2.0, groove.size.y + 10.0), MID)
	var kn := Rect2(kx - 5.0, groove.get_center().y - 9.0 - (1.5 if held else 0.0), 10.0, 18.0)
	draw_rect(Rect2(kn.position + Vector2(0, 2), kn.size), Color(0, 0, 0, 0.45))
	draw_rect(kn, Color(0.16, 0.165, 0.18).lerp(Color(0.26, 0.2, 0.18), t))
	draw_rect(Rect2(kn.position, Vector2(kn.size.x, 1.0)), Color(1, 1, 1, 0.25))
	draw_rect(Rect2(kn.position.x + 4.0, kn.position.y + 4.0, 2.0, kn.size.y - 8.0), (DIM if locked else LIT))
	if locked:
		# Locked: a small padlock at the bar's right, above it.
		var p := Vector2(BAR_W - 8.0, -2.0 - 22.0)
		draw_rect(Rect2(p + Vector2(-5, 0), Vector2(10, 7)), MID)
		draw_arc(p, 3.5, PI, TAU, 8, MID, 1.5)

func _draw_queue():
	var w := row_w
	var row := Rect2(0, 0, w, 46)
	var any := 0.0
	for n in PRIO + ['cancel']:
		any = max(any, light.get(n, 0.0))
	_strip(row, any * 0.5)
	# Its state as the row's coloured edge: on schedule, short of IC, not started.
	var state := DIM
	if _st('production_queue_green').get('shown', false):
		state = GOOD
	elif _st('production_queue_orange').get('shown', false):
		state = MID
	elif _st('production_queue_red').get('shown', false):
		state = BAD
	draw_rect(Rect2(0, 4, 3, 38), state)
	for j in range(5):
		draw_rect(Rect2(3.0 + j * 5.0, 4, 5, 38), Color(state, 0.03 * (1.0 - j / 5.0)))
	_recess(Rect2(10, 8, 44, 30), 5.0, 0.6)
	# The name, and under it whom it is for and how many follow.
	var name: String = _txt('unit_name')
	var nw: float = max(w - 400.0, 80.0)
	_text(text_font, _clip(text_font, name, nw, 17), Vector2(62, 21), 17, WHITE)
	var x := 62.0
	var os := _st('original_country')
	if os.get('shown', false) and os.get('flag') != null:
		draw_texture_rect(os.get('flag'), Rect2(62, 28, 20, 13), false)
		draw_rect(Rect2(62, 28, 20, 13), Color(1, 1, 1, 0.15), false, 1.0)
		x += 26.0
	var under: String = _txt('unit_target')
	var series: String = _txt('series_info')
	if under != '':
		_text(mono, _clip(mono, under, nw - (x - 62.0) - 50.0, 11), Vector2(x, 39), 11, DIM, 0.5)
		x += _width(mono, _clip(mono, under, nw - (x - 62.0) - 50.0, 11), 11, 0.5) + 10.0
	if series != '':
		_text(mono, series, Vector2(x, 39), 11, MID, 0.5)
	# When it is done, and how far the one being built has got.
	var px := w - 325.0
	var date: String = _txt('eta_date')
	_text(mono, date, Vector2(px, 20), _fit(mono, date, 120.0, 12, 8, 0.5), REST, 0.5)
	var v: float = _st('prodqueue_progress').get('value', 0.0)
	var bar := Rect2(px, 28, 120, 5)
	draw_rect(bar, Color(0, 0, 0, 0.6))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * v, bar.size.y)), state.darkened(0.1))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * v, 1.0)), Color(1, 1, 1, 0.2))
	_text(mono, str(int(round(v * 100.0))) + '%', Vector2(px, 43), 10, DIM, 0.5)
	# What a day of it costs, and how much of that it got.
	var ic: String = _txt('ic_cost')
	_text(mono, ic, Vector2(w - 131.0, 20), _fit(mono, ic, 62.0, 13, 9, 0.5), WHITE, 0.5, 2)
	var speed: String = _txt('production_speed')
	_text(mono, speed, Vector2(w - 131.0, 38), 11, state, 0.5, 2)
	# The priority keys: to the top, up, down, to the bottom; cancel in red.
	for i in range(PRIO.size()):
		var n: String = PRIO[i]
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		var off: bool = _st(n).get('disabled', false)
		_key(r, '', t, off, _st(n).get('held', false))
		var col := OFF if off else DIM.lerp(WHITE, t)
		var c := r.get_center() - Vector2(0, 1.5 * t)
		var up := 1.0 if i < 2 else -1.0
		_vchevron(c + Vector2(0, 1.5 * up if i % 3 == 0 else 0.0), up, col)
		if i == 0:
			draw_line(c + Vector2(-5, -5), c + Vector2(5, -5), col, 2.0)
		elif i == 3:
			draw_line(c + Vector2(-5, 5), c + Vector2(5, 5), col, 2.0)
	var xr := _r('cancel')
	if xr.size.x > 0.0:
		var t2: float = light.get('cancel', 0.0)
		_key(xr, '', t2, false, _st('cancel').get('held', false))
		var c2 := xr.get_center() - Vector2(0, 1.5 * t2)
		var xc := Color(BAD, 0.7).lerp(LIT.lightened(0.2), t2)
		draw_line(c2 + Vector2(-4.5, -4.5), c2 + Vector2(4.5, 4.5), xc, 2.0)
		draw_line(c2 + Vector2(-4.5, 4.5), c2 + Vector2(4.5, -4.5), xc, 2.0)

func _draw_need():
	var w := row_w
	var t: float = light.get('build', 0.0)
	_strip(Rect2(0, 0, w, 48), t * 0.5)
	var name: String = _txt('name')
	_text(text_font, _clip(text_font, name, w - 100.0, 16), Vector2(10, 20), 16, REST.lerp(WHITE, t))
	var br := _r('build')
	if br.size.x > 0.0:
		var s := _st('build')
		_key(br, words['OPENHOI_PROD_BUILD'].to_upper(), t, s.get('disabled', false), s.get('held', false), true, 11)

func _draw_convoy():
	var w := row_w
	var t: float = light.get('select', 0.0)
	_strip(Rect2(0, 0, w, 26), t)
	var raw: String = _st('convoy_name').get('text', '')
	var name := _plain(raw)
	_text(text_font, _clip(text_font, name, w - 190.0, 15), Vector2(10, 18), 15, _tone(raw, REST).lerp(WHITE, t * 0.5))
	var ll: String = _txt('lend_lease')
	if ll != '':
		_text(mono, ll, Vector2(w - 170.0, 17), 10, DIM, 0.5)
	var nraw: String = _st('num_convoys').get('text', '')
	_text(mono, _plain(nraw), Vector2(w - 8.0, 18), 13, _tone(nraw, WHITE), 0.5, 2)

func _draw_trade():
	var w := row_w
	var t: float = light.get('cancel', 0.0)
	_strip(Rect2(0, 0, w, 28), t * 0.5)
	var xr := _r('cancel')
	if xr.size.x > 0.0:
		_key(xr, '', t, false, _st('cancel').get('held', false))
		var c := xr.get_center() - Vector2(0, 1.5 * t)
		var xc := Color(BAD, 0.7).lerp(LIT.lightened(0.2), t)
		draw_line(c + Vector2(-4, -4), c + Vector2(4, 4), xc, 2.0)
		draw_line(c + Vector2(-4, 4), c + Vector2(4, -4), xc, 2.0)

func _draw_opener():
	var b = el.get('open')
	if b == null or not b.get_parent().visible:
		return
	var r := _r('open')
	if r.size.x <= 0.0:
		return
	var s := _st('open')
	var t: float = light.get('open', 0.0)
	_key(r, '', t, s.get('disabled', false), s.get('held', false))
	var lift := 1.5 * t - (1.0 if s.get('held', false) else 0.0)
	# A small gear: BlackICE's automatons.
	var c := Vector2(r.position.x + 16.0, r.get_center().y - lift)
	var col := MID.lerp(WHITE, t)
	for i in range(6):
		var a := TAU * i / 6.0
		draw_line(c + Vector2(cos(a), sin(a)) * 4.0, c + Vector2(cos(a), sin(a)) * 7.5, col, 2.5)
	draw_arc(c, 4.5, 0.0, TAU, 12, col, 2.0)
	var word: String = _plain(s.get('text', '')).to_upper()
	_text(mono, word, Vector2(r.position.x + 30.0, r.get_center().y + 4.0 - lift), _fit(mono, word, r.size.x - 38.0, 11, 8, 1.5), REST.lerp(WHITE, t), 1.5)
'''


def gd_bare(name):
    return node(name, meta={'openhoi_element': '"bare"'})


def gd_shown(name, extra=None):
    meta = {'openhoi_element': 'true'}
    meta.update(extra or {})
    return node(name, meta=meta)


def gd_list(name, bare_bar=True):
    meta = {'openhoi_element': 'true'}
    if bare_bar:
        meta['openhoi_bar'] = '"glide"'
    return node(name, meta=meta)


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


ROW_SIZES = {'queue': 'Vector2(560, 46)', 'need': 'Vector2(360, 48)', 'convoy': 'Vector2(360, 26)',
             'trade': 'Vector2(360, 28)', 'slider': 'Vector2(340, 64)'}


PROBE_ON = os.environ.get('BI_PROBE') == '1'


def probe(src):
    if not PROBE_ON:
        return src
    src = src.replace('func _draw():\n', 'func _draw():\n\tvar probe_t := Time.get_ticks_usec()\n\t_draw_probed()\n\tget_tree().root.set_meta(\'probe_draw\', get_tree().root.get_meta(\'probe_draw\', 0) + Time.get_ticks_usec() - probe_t)\n\nfunc _draw_probed():\n', 1)
    src = src.replace('func _process(delta):\n', 'func _process(delta):\n\tvar probe_t := Time.get_ticks_usec()\n\t_process_probed(delta)\n\tget_tree().root.set_meta(\'probe_proc\', get_tree().root.get_meta(\'probe_proc\', 0) + Time.get_ticks_usec() - probe_t)\n\nfunc _process_probed(delta):\n', 1)
    return src


def write(out, fname, kind, what, body):
    src = esc(probe(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what)))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_prod"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_prod")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    # window, file, kind, what
    ('country_production', 'prod_page.tscn', 'page', 'The production screen, a page hung from the screens\' tabs'),
    ('domesticpanel_slider', 'prod_slider.tscn', 'slider', 'A slider of the production screen'),
    ('queue_entry', 'prod_queue.tscn', 'queue', 'A line of the build queue'),
    ('ai_need_entry', 'prod_need.tscn', 'need', 'A theatre\'s need'),
    ('convoy_entry', 'prod_convoy.tscn', 'convoy', 'A convoy\'s row'),
    ('production_trade_item', 'prod_trade.tscn', 'trade', 'A trade route\'s row'),
    ('openhoi_blackice_prodsliders_opener', 'prod_opener_sliders.tscn', 'opener_sliders',
     'BlackICE\'s Sliders AI key on the production screen'),
    ('openhoi_blackice_tradeai_opener', 'prod_opener_trade.tscn', 'opener_trade',
     'BlackICE\'s Trade AI key on the production screen'),
]

RESOURCES = ['energy', 'metal', 'rm', 'oil', 'supplies', 'fuel', 'money']


def bodies():
    page = plate('Page')
    bare = ['headline_prod', 'automation_setting', 'mode_arrow_left', 'mode_arrow_right', 'close_button', 'ic_value',
            'IC_title', 'slider_automation_setting', 'slider_arrow_left', 'slider_arrow_right',
            'nukes_label', 'nukes_value', 'strat_resources_label', 'build_division_button', 'build_air_button',
            'build_ship_button', 'brig_attach', 'underground', 'convoy', 'escort', 'theatres_assign_button',
            'theatres_calc_button', 'auto_deployment_checkbox', 'auto_deployment_label', 'transports_value',
            'escorts_value', 'convoy_button', 'trades_label', 'export_label', 'import_label']
    for r in RESOURCES:
        bare += [r + '_label', r + '_value']
    for n in bare:
        page += gd_bare(n)
    for n in [r + '_icon' for r in RESOURCES] + ['nuke_icon', 'icon_transport_small', 'icon_escort_small',
                                                 'slider_icon_upgrades', 'slider_icon_reinf', 'slider_icon_supplies',
                                                 'slider_icon_production', 'slider_icon_cgoods', 'slider_icon_lendlease']:
        page += gd_shown(n)
    page += gd_shown('strat_resources', {'openhoi_size': 'Vector2(364, 34)'})
    page += gd_list('build_queue') + gd_list('ai_need_queue') + gd_list('convoy_queue') + gd_list('trade_list')
    page += '[node name="BiceIndustry" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    # Where the engine lays the six sliders it makes beside the window.
    page += gd_shown('domestic_eco_slider_start')
    slider = ''.join(gd_bare(n) for n in ['title', 'ic_need_button', 'need', 'value', 'limit'])
    slider += gd_bare('actual_slider')
    queue = ''.join(gd_bare(n) for n in ['production_queue_red', 'production_queue_orange', 'production_queue_green',
                                         'production_queue_naval', 'production_queue_division', 'production_queue_air',
                                         'production_queue_buildings', 'prodqueue_progress', 'eta_date',
                                         'production_speed', 'series_info', 'original_country', 'ic_cost', 'unit_name',
                                         'unit_target', 'cancel', 'max_prio', 'prio', 'non_prio', 'max_non_prio'])
    queue += gd_shown('counter_type')
    need = gd_bare('name') + gd_shown('needs', {'openhoi_size': 'Vector2(272, 20)'}) + gd_bare('build') + gd_bare('build_text')
    convoy = gd_bare('select') + gd_bare('convoy_name') + gd_bare('lend_lease') + gd_bare('num_convoys')
    convoy += ''.join(gd_shown(n) for n in ['icon_energy_mini', 'icon_metal_mini', 'icon_raremat_mini', 'icon_oil_mini',
                                            'icon_supplies_mini', 'icon_fuel_mini'])
    trade = gd_shown('name') + gd_shown('inactive_icon') + gd_shown('purchase_box', {'openhoi_size': 'Vector2(80, 24)'})
    trade += gd_shown('sales_box', {'openhoi_size': 'Vector2(80, 24)'}) + gd_bare('cancel')
    return {'page': page, 'slider': slider, 'queue': queue, 'need': need, 'convoy': convoy, 'trade': trade,
            'opener_sliders': gd_bare('open'), 'opener_trade': gd_bare('open')}


WORDS = [
    ('OPENHOI_PROD_INDUSTRY', 'INDUSTRY'), ('OPENHOI_PROD_RESOURCES', 'RESOURCES'), ('OPENHOI_PROD_ORDERS', 'NEW ORDERS'),
    ('OPENHOI_PROD_QUEUE', 'PRODUCTION QUEUE'), ('OPENHOI_PROD_NEEDS', 'THEATRE NEEDS'), ('OPENHOI_PROD_CONVOYS', 'CONVOYS'),
    ('OPENHOI_PROD_TRADE', 'TRADE'), ('OPENHOI_PROD_SLIDERS', 'SLIDERS'), ('OPENHOI_PROD_ON_SCHEDULE', 'On schedule'),
    ('OPENHOI_PROD_SHORT', 'Short of IC'), ('OPENHOI_PROD_NOT_STARTED', 'Not started'),
    ('OPENHOI_PROD_COL_ORDER', 'Order'), ('OPENHOI_PROD_COL_DONE', 'Done by'), ('OPENHOI_PROD_COL_IC', 'IC a day'),
    ('OPENHOI_PROD_COL_PRIORITY', 'Priority'), ('OPENHOI_PROD_DIVISION', 'Division'), ('OPENHOI_PROD_AIR', 'Air wing'),
    ('OPENHOI_PROD_FLOTILLA', 'Flotilla'), ('OPENHOI_PROD_BRIGADE', 'Brigade'), ('OPENHOI_PROD_RESISTANCE', 'Resistance'),
    ('OPENHOI_PROD_TRANSPORTS', 'Transports'), ('OPENHOI_PROD_ESCORTS', 'Escorts'),
    ('OPENHOI_PROD_NEW_CONVOY', 'New convoy'), ('OPENHOI_PROD_FREE', 'Free ships'), ('OPENHOI_PROD_UNIT', 'Unit'),
    ('OPENHOI_PROD_BUILD', 'Build'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/production.csv')
    lines = ["#The production screen's own words for OpenHOI3 (interface/openhoi/scenes/prod_*.tscn, "
             "make_prod_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        write(out, fname, kind, what, b[kind])
    write_words(root)
    # The scenes declared, between markers the script rewrites.
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN production (make_prod_scenes.py)'
    end = '# END production'
    # Every copy of the block taken out, each up to its own end, before it is written again.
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
