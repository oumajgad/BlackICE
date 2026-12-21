"""The diplomacy screen as scenes (2026-12-19, the scene rework of the country screens).

The screen is laid out wider than its .gui window - from the screen's left edge to where the minimap's plate begins - as
one page of iron hanging from the screens' tabs, in three columns:

  01 NATIONS     the list filters as a segmented bar, the continents as chips, the sort header, the countries' rows
  02 ALIGNMENT   the triangle drawn in code, the countries' markers on it (the engine's), the chosen one ringed
  03 FACTIONS    a card a faction: its picture, name, share of the victory points as a meter, its members' flags
  04 DECISIONS   the decisions' rows
  05 NATION      the chosen country's dossier: its flag waving, name, party, surrender, six figures as tiles, and the
                 tabs Info / Relations / War goals over their lists; its influences under them
  06 ACTIONS     the diplomatic actions as a column of iron keys, the trade automation's switch in the head

Scenes written (interface/openhoi/scenes/):
  dip_page.tscn       country_diplomacy (the page; it drops in from the tabs and goes back up by itself)
  dip_alignment.tscn  alignment (the triangle)
  dip_info.tscn       country_info (the dossier)
  dip_relations.tscn  relation_list_window      dip_goals.tscn  goal_list_window
  dip_nation.tscn     diplomatic_country_entry  dip_faction.tscn  faction_box_window   dip_member.tscn  faction_member_entry
  dip_status.tscn     diplo_status_entry        dip_relation.tscn domesticpanel_relation_entry
  dip_action.tscn     diploactionentry          dip_decision.tscn diplomatic_decision_entry
  dip_alert.tscn      openhoi_decision_alert    dip_drift.tscn    drift_entry

One script for all of them, dispatching on KIND. Every element the engine binds is hosted, bare where the scene draws its
face from window.StateOf, shown where it is the game's own picture (the stocks' icons, the faction pictures, the markers).
Lists are hosted shown, sized by the host (openhoi_size) and their bars bare (openhoi_bar), the scene drawing the rail.
Quiet under the pointer, as the options are: the engine's clicks only.

Usage: python make_diplo_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402

SCRIPT = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/country_diplomacy.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_diplo_scenes.py - change that, not this). The engine builds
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
# The page's columns: nations, the middle, the nation; the margins and gaps between; the first section's head.
const M := 18.0
const GAP := 16.0
const AW := 360.0
const BW := 520.0
const CW := 560.0
const TOP := 80.0
# How far the page reaches past the screen's left edge and foot, and how much it leaves for the minimap's plate.
const EDGE := 16.0
const RIGHT_ROOM := 404.0
# Where the file puts the triangle's origin in its window: the markers stand about it.
const ORIGO := Vector2(568.0, 517.0)
# Widths of rows inside the columns.
const NATION_W := 326.0
const CARD_W := 496.0
# A faction's badge at its corner of the triangle.
const BADGE_W := 210.0
const BADGE_H := 64.0
# A badge on end, beside the triangle's side: as long as this, all upright in it - its picture, its share, its name in
# letters one under another, its members' flags.
const SPINE := 380.0
const WIDE := 536.0
const FILTERS := ['self_button', 'majors_button', 'neighbours_button', 'unaligned_button', 'all_button']
const RESOURCES := ['energy', 'metal', 'raremet', 'oil', 'supplies', 'fuel', 'money']
# A faction's colour by its picture's frame: 1 the Comintern, 2 the Axis, 3 the Allies.
const FACTION_TINT := {1: Color(0.78, 0.16, 0.1), 2: Color(0.72, 0.6, 0.38), 3: Color(0.38, 0.54, 0.78)}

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
var flag: TextureRect
var flag_country := ''
var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var going := false
var sweep := 1.0        # the sections' hairlines drawn out after the page lands
var active := 'all_button'
var was_held := {}
var chips := []         # the continents' buttons, as the engine makes them beside the window
var ring_marker = null   # the chosen country's marker on the triangle, found by the country it shows
var ring_tag := ''
var ring_look := 0.0
var marker_half := Vector2.ZERO   # half a marker: the engine puts a marker's corner, not its middle, on its country's point
var filter_buttons := []
var badge_symbols := {}   # a faction's box: its picture's button, looked up once
var last_turn := 0.0  # [name, button] for the list's filters, which the engine builds in the triangle's window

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
	flag = get_node_or_null('Flag')
	if flag != null:
		var fm := ShaderMaterial.new()
		fm.shader = load(window.ModFile('interface/openhoi/scenes/common/hud_flag.gdshader'))
		flag.material = fm
	_words(['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_DIP_NATIONS', 'OPENHOI_DIP_ALIGNMENT', 'OPENHOI_DIP_FACTIONS',
			'OPENHOI_DIP_DECISIONS', 'OPENHOI_DIP_NATION', 'OPENHOI_DIP_ACTIONS', 'OPENHOI_DIP_INFLUENCES',
			'OPENHOI_DIP_AUTOMATION', 'OPENHOI_DIP_SURRENDER', 'OPENHOI_DIP_VP', 'OPENHOI_DIP_SHOW',
			'OPENHOI_DIP_CONTINENT', 'OPENHOI_DIP_DEMOCRACY', 'OPENHOI_DIP_COMMUNISM', 'OPENHOI_DIP_FASCISM',
			'OPENHOI_DIP_RELATION', 'OPENHOI_DIP_THREAT_US', 'OPENHOI_DIP_THREAT_THEM', 'OPENHOI_DIP_NEUTRALITY',
			'OPENHOI_DIP_OUR_NEUTRALITY', 'OPENHOI_DIP_HIGHEST', 'OPENHOI_DIP_NO_INFLUENCE'])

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

func _collect(n: Node):
	for child in n.get_children():
		if child.has_meta('openhoi_element') and child.get_child_count() > 0:
			el[String(child.name)] = child.get_child(0)
		elif not child.has_meta('openhoi_element') and child is Control and not (child is ColorRect):
			_collect(child)

# The page shown: it drops from under the screens' tabs, as a sheet pulled down by its bookmark; its sections' red lines
# drawn out after it lands.
func _notification(what):
	if KIND != 'page' or what != NOTIFICATION_VISIBILITY_CHANGED or not is_visible_in_tree():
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
	motion.tween_callback(func(): going = false)
	return 0.25

func _height() -> float:
	return get_viewport_rect().size.y - window.global_position.y

func _st(n: String) -> Dictionary:
	var e = el.get(n)
	if e == null:
		return {}
	return window.StateOf(e)

# Where an element stands, in this scene's coordinates.
func _r(n: String) -> Rect2:
	var e = el.get(n)
	if e == null:
		return Rect2()
	return _rect_of(e)

func _rect_of(e: Control) -> Rect2:
	if not e.is_visible_in_tree():
		return Rect2()
	# Through the transforms, so that a scene turned with its window (a faction's badge on end) still finds its elements.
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

func _plain(t: String) -> String:
	return strip.sub(t, '', true).strip_edges()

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
	for n in el:
		var s := _st(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var to := 1.0 if over else 0.0
		var v: float = light[n]
		light[n] = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
	if KIND == 'page':
		position.y = -drop * (_height() + 40.0)
		_watch_presses()
		for c in chips:
			var cs: Dictionary = window.StateOf(c)
			var o: bool = cs.get('hovered', false)
			var key := String(c.name)
			var v2: float = light.get(key, 0.0)
			light[key] = v2 + ((1.0 if o else 0.0) - v2) * min(1.0, delta * 12.0)
	if KIND == 'alignment':
		# The markers are made again with every list, so the chosen one is looked for again when it is gone or the choice
		# has changed - by the country it shows, not by its name, which a marker made as the last one goes has taken.
		ring_look -= delta
		var tag: String = Engine.get_meta('bi_diplomacy_chosen', '')
		if tag != ring_tag or ring_marker == null or not is_instance_valid(ring_marker) or (ring_look <= 0.0 and not ring_marker.is_visible_in_tree()):
			ring_look = 0.25
			ring_tag = tag
			ring_marker = null
			for child in window.get_children():
				if child != self and child is Control and child.is_visible_in_tree() and not child.is_queued_for_deletion():
					if marker_half == Vector2.ZERO and child.size.x > 0.0:
						marker_half = child.size * child.scale / 2.0
					if window.StateOf(child).get('country', '') == tag:
						ring_marker = child
	if KIND == 'faction':
		var turned: float = get_global_transform().get_rotation()
		if abs(turned - last_turn) > 0.01:
			last_turn = turned
			laid = 0
		var sym = el.get('faction_symbol_button')
		if sym != null:
			sym.pivot_offset = sym.size / 2.0
			sym.rotation = -turned
	if KIND == 'info':
		var fs := _st('country_flag')
		var tag: String = fs.get('country', '')
		if tag != flag_country:
			flag_country = tag
			if flag != null:
				flag.texture = fs.get('flag')
			Engine.set_meta('bi_diplomacy_chosen', tag)
		if flag != null:
			flag.position = Vector2(12.0, 40.0)
			flag.size = Vector2(138.0, 92.0)
			flag.visible = flag.texture != null
	queue_redraw()

# Which of the list's filters was pressed last - a press seen as a held button let go under the pointer - so its tab
# stays lit; a continent's chip or a faction lists the countries too, and none of the tabs is lit then.
func _watch_presses():
	var buttons := filter_buttons.duplicate()
	for c in chips:
		buttons.append([String(c.name), c])
	for pair in buttons:
		var s: Dictionary = window.StateOf(pair[1])
		var held: bool = s.get('held', false)
		var key: String = pair[0]
		if was_held.get(key, false) and not held and s.get('hovered', false):
			active = key
		was_held[key] = held

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	match KIND:
		'page': _lay_page()
		'info': _lay_info()
		'nation': _lay_nation()
		'faction': _lay_faction()
		'decision': _lay_decision()
		'action': _put(el.get('button_diploaction'), Vector2(0, 1), Vector2(WIDE, 26))
		'drift':
			_put(el.get('bg_button'), Vector2(0, 0), Vector2(WIDE, 22))
			for n in ['name', 'influence']:
				if el.get(n) != null:
					el[n].scale = Vector2(1.2, 1.2)
			_put(el.get('name'), Vector2(10, 2))
			_put(el.get('influence'), Vector2(WIDE - 90.0, 2))
		'relation':
			# The game's own text, its flags in it, a fifth larger to read.
			for n in ['name', 'value']:
				if el.get(n) != null:
					el[n].scale = Vector2(1.2, 1.2)
			_put(el.get('name'), Vector2(8, 2))
			_put(el.get('value'), Vector2(WIDE - 100.0, 2))
		'relations':
			_put(el.get('sortby_nation_button'), Vector2(0, 0), Vector2(WIDE - 120.0, 20))
			_put(el.get('sortby_relation_button'), Vector2(WIDE - 118.0, 0), Vector2(104, 20))
			var rl = el.get('domestictext_relationlist')
			if rl != null:
				_put(rl, Vector2(0, 24))
				rl.Resize(Vector2(WIDE - 12.0, 240))
		'goals':
			_put(el.get('our_label'), Vector2(8, 2))
			_put(el.get('goals_by_us'), Vector2(8, 20))
			_put(el.get('their_label'), Vector2(8, 58))
			_put(el.get('goals_at_us'), Vector2(8, 76))

func _columns() -> Array:
	var right: float = get_viewport_rect().size.x - RIGHT_ROOM - window.global_position.x
	var ax := M
	var cx: float = max(right - M - CW, ax + AW + GAP + BW + GAP)
	var bx := ax + AW + GAP
	var bw: float = cx - GAP - bx
	return [ax, bx, bw, cx, right]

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
	# 01 Nations: filters, continents, sort header, the list.
	var ix := ax + 10.0
	var iw := AW - 20.0
	var al = el.get('alignment')
	if al != null:
		var fw := (iw - 4.0 * 4.0) / 5.0
		if filter_buttons.is_empty():
			for f in FILTERS:
				var fb = al.TryFindButton(f)
				if fb != null:
					filter_buttons.append([f, fb])
		for i in range(filter_buttons.size()):
			_put(filter_buttons[i][1], Vector2(ix + i * (fw + 4.0), TOP + 42.0), Vector2(fw, 22))
		# The triangle about the middle column's centre, room for the Allies' badge above its apex.
		var origo := Vector2(bx + bw / 2.0, TOP + 114.0 + 146.0)
		var host: Control = al.get_parent()
		var g: Vector2 = get_global_transform() * origo
		host.position = host.get_parent().get_global_transform().affine_inverse() * g - ORIGO - al.position
	var place = get_node_or_null('continent_offset')
	chips.clear()
	if place != null:
		var cw := (iw - 2.0 * 6.0) / 3.0
		var i := 0
		for child in place.get_children():
			if child is Control:
				chips.append(child)
				child.scale = Vector2(cw, 22.0) / child.size if child.size.x > 0.0 else Vector2.ONE
				var at := Vector2(ix + (i % 3) * (cw + 6.0), TOP + 70.0 + (i / 3) * 26.0)
				child.position = at - place.position
				i += 1
	var rows_y: float = TOP + 70.0 + ceil(max(chips.size(), 1) / 3.0) * 26.0 + 6.0
	_put(el.get('sortby_name_button'), Vector2(ix + 40.0, rows_y), Vector2(120, 20))
	_put(el.get('sortby_threat_button'), Vector2(ix + 160.0, rows_y), Vector2(58, 20))
	for i in range(RESOURCES.size()):
		var sb = el.get('sortby_' + RESOURCES[i] + '_button')
		if sb != null:
			_put(sb, Vector2(ix + 223.0 + i * 15.0, rows_y + 4.0))
	var list = el.get('country_listbox')
	if list != null:
		_put(list, Vector2(ix, rows_y + 26.0))
		list.Resize(Vector2(NATION_W + 4.0, foot - 8.0 - (rows_y + 26.0)))
	# The factions about the triangle, on no marker: the Allies over democracy's apex; the Comintern and the Axis standing
	# on end like books' spines at the outer edges of the room beside the triangle's sides - communism's side at the left,
	# reading upwards, fascism's at the right, reading downwards - each known by its picture's frame; one the files add
	# beyond those, over the Allies' at the left.
	var b0 := bx + (bw - BW) / 2.0
	var mid := bx + bw / 2.0
	var fplace = get_node_or_null('faction_start')
	if fplace != null:
		fplace.position = Vector2.ZERO
		var inv: Transform2D = fplace.get_global_transform().affine_inverse() * get_global_transform()
		var extra := 0
		for box in fplace.get_children():
			if not (box is Control):
				continue
			if not badge_symbols.has(box.get_instance_id()):
				badge_symbols[box.get_instance_id()] = box.TryFindButton('faction_symbol_button')
			var sym = badge_symbols[box.get_instance_id()]
			var frame: int = window.StateOf(sym).get('frame', 0) if sym != null else 0
			var at := Vector2(mid - BADGE_W / 2.0, TOP + 42.0)
			var turn := 0.0
			if frame == 1:
				at = Vector2(mid - 262.0, TOP + 56.0 + SPINE)
				turn = -PI / 2.0
			elif frame == 2:
				at = Vector2(mid + 262.0, TOP + 56.0)
				turn = PI / 2.0
			elif frame != 3:
				at = Vector2(mid - 262.0 + 70.0 * extra, TOP + 42.0)
				extra += 1
			box.rotation = turn
			box.position = inv * at
	# 03 Decisions.
	var dl = el.get('decisions_listbox')
	if dl != null:
		var dy := TOP + 484.0 + 40.0
		_put(dl, Vector2(b0 + 12.0, dy))
		dl.Resize(Vector2(CARD_W + 2.0, foot - 8.0 - dy))
	# 05 The nation's dossier, and its influences under it.
	var info = el.get('country_info')
	if info != null:
		_put(info, Vector2(cx, TOP))
	var drift = el.get('drift_list')
	if drift != null:
		_put(drift, Vector2(cx + 12.0, TOP + 610.0))
		drift.Resize(Vector2(WIDE, 44))
	_put(el.get('drift_label'), Vector2(cx + 14.0, TOP + 612.0))
	# 05 Actions, the trade automation's switch in the head.
	_put(el.get('trade_automate_checkbox'), Vector2(cx + CW - 52.0, TOP + 662.0), Vector2(40, 20))
	_put(el.get('trade_automate_checkbox_label'), Vector2(cx + CW - 300.0, TOP + 664.0))
	var act = el.get('diploaction_list')
	if act != null:
		var ay := TOP + 694.0
		_put(act, Vector2(cx + 12.0, ay))
		act.Resize(Vector2(WIDE + 2.0, foot - 8.0 - ay))
	_put(el.get('headline_diplo'), Vector2(28, 30))
	# BlackICE's puppet chip, docked by the engine in its node at the right of 04's head, over the dossier.
	var bp = get_node_or_null('BicePuppet')
	if bp != null:
		bp.position = Vector2(cx + CW - 12.0 - 250.0, TOP + 5.0)
		bp.size = Vector2(250, 26)
		if bp.get_index() != get_child_count() - 1:
			bp.move_to_front()

func _lay_info():
	_put(el.get('country_flag'), Vector2(12, 40), Vector2(138, 92))
	_put(el.get('label_nation'), Vector2(164, 44))
	_put(el.get('ruler_value'), Vector2(166, 96))
	_put(el.get('faction_symbol_icon'), Vector2(CW - 52.0, 44.0))
	_put(el.get('surrender_progress'), Vector2(12, 152), Vector2(CW - 24.0, 6))
	var tw := (CW - 24.0 - 2.0 * 8.0) / 3.0
	var tiles := [['label_relation', 'label_relation_value'], ['label_threat_us', 'label_threat_us_value'],
		['label_threat_them', 'label_threat_them_value'], ['label_neutrality', 'label_neutrality_value'],
		['label_our_neutrality', 'label_our_neutrality_value'], ['label_highest_threat', 'label_highest_threat_value']]
	for i in range(tiles.size()):
		var at := Vector2(12.0 + (i % 3) * (tw + 8.0), 166.0 + (i / 3) * 54.0)
		_put(el.get(tiles[i][0]), at + Vector2(10, 6), Vector2(tw - 20.0, 14))
		_put(el.get(tiles[i][1]), at + Vector2(10, 22))
	_put(el.get('highest_threat_flag'), Vector2(12.0 + 2.0 * (tw + 8.0) + tw - 40.0, 166.0 + 54.0 + 24.0))
	var tabs := ['toggle_diploview_button_country', 'toggle_diploview_button_relation', 'toggle_diploview_button_goals']
	var labels := ['info_label', 'relation_label', 'wargoals_label']
	var tbw := (CW - 24.0 - 2.0 * 4.0) / 3.0
	for i in range(3):
		_put(el.get(tabs[i]), Vector2(12.0 + i * (tbw + 4.0), 280.0), Vector2(tbw, 24))
		_put(el.get(labels[i]), Vector2(12.0 + i * (tbw + 4.0), 284.0))
	var sl = el.get('diplostatus_list')
	if sl != null:
		_put(sl, Vector2(14, 312))
		sl.Resize(Vector2(WIDE - 8.0, 264))
	_put(el.get('relation_list_window'), Vector2(12, 308))
	_put(el.get('goal_list_window'), Vector2(12, 308))

func _lay_nation():
	_put(el.get('country_button'), Vector2(0, 0), Vector2(NATION_W, 30))
	_put(el.get('country_icon'), Vector2(6, 5), Vector2(28, 20))
	_put(el.get('name'), Vector2(42, 6), Vector2(150, 18))
	_put(el.get('threat'), Vector2(176, 7), Vector2(40, 16))
	for i in range(RESOURCES.size()):
		_put(el.get('icon_' + RESOURCES[i]), Vector2(223.0 + i * 15.0, 8))

# A badge on end is laid out upright, in a column 64 wide and SPINE long (u across, v down), and that turned into the
# badge's own coordinates.
func _upright() -> Transform2D:
	if last_turn < -0.5:
		return Transform2D(Vector2(0, 1), Vector2(-1, 0), Vector2(SPINE, 0))
	return Transform2D(Vector2(0, -1), Vector2(1, 0), Vector2(0, 64))

func _lay_faction():
	if abs(last_turn) > 0.5:
		var up := _upright()
		var c: Vector2 = up * Vector2(32, 28)
		_put(el.get('faction_symbol_button'), c - Vector2(22, 22), Vector2(44, 44))
		_put(el.get('name'), up * Vector2(8, 80) if last_turn > 0.0 else up * Vector2(8, 210), Vector2(64, 20))
		_put(el.get('victory_progress'), Vector2(0, 0), Vector2(1, 1))
		# The members' box along the badge, its flags down the column's foot.
		var box = el.get('faction_box')
		if box != null:
			box.size = Vector2(100, 32)
			var host: Control = box.get_parent()
			host.position = (Vector2(4, 16) if last_turn < -0.5 else Vector2(SPINE - 104.0, 16)) - box.position
		return
	var flat_box = el.get('faction_box')
	if flat_box != null:
		flat_box.size = Vector2(146, 32)
	_put(el.get('faction_symbol_button'), Vector2(6, 8), Vector2(44, 44))
	_put(el.get('name'), Vector2(58, 4), Vector2(110, 22))
	_put(el.get('victory_progress'), Vector2(58, 27), Vector2(BADGE_W - 66.0, 3))
	_put(el.get('faction_box'), Vector2(58, 32))

func _lay_decision():
	_put(el.get('name'), Vector2(34, 4), Vector2(CARD_W - 120.0, 22))
	_put(el.get('info_icon'), Vector2(CARD_W - 78.0, 4), Vector2(24, 22))
	_put(el.get('select_button'), Vector2(CARD_W - 48.0, 3), Vector2(44, 24))
	# The alert's tick the engine puts in the row, at its head.
	var tick = window.get_node_or_null('openhoi_decision_alert')
	if tick != null:
		tick.position = Vector2(6, 5)

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page': _draw_page()
		'alignment': _draw_alignment()
		'info': _draw_info()
		'relations': _draw_relations()
		'goals': _draw_goals()
		'nation': _draw_nation()
		'faction': _draw_faction()
		'member': _draw_member()
		'status': _draw_status()
		'relation': _strip(Rect2(0, 0, WIDE - 12.0, 24), 0.0)
		'action': _draw_action()
		'decision': _draw_decision()
		'alert': _draw_alert()
		'drift': _strip(Rect2(0, 0, WIDE, 22), light.get('bg_button', 0.0))

func _cut(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), Vector2(r.end.x, r.end.y - cut),
		Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])

func _cut2(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([r.position + Vector2(0, cut), r.position + Vector2(cut, 0), Vector2(r.end.x, r.position.y),
		Vector2(r.end.x, r.end.y - cut), Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])

func _fit(font: Font, s: String, room: float, px: int, least: int) -> int:
	while px > least and font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
		px -= 1
	return px

func _width(font: Font, s: String, px: int, spacing: float) -> float:
	var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	return w + spacing * max(s.length() - 1, 0)

# Text with letters spaced, from its left or about its centre.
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

# A flag in a dark recess cut at its lower right.
func _flag(tex, r: Rect2, lit: float):
	draw_colored_polygon(_cut(r.grow(2.0), 5.0), Color(0.006, 0.006, 0.008, 0.95))
	if tex != null:
		var c := Color(1, 1, 1, 1).lerp(Color(0.8, 0.78, 0.76, 1), 1.0 - lit)
		draw_texture_rect(tex, r, false, c)
	draw_polyline(_cut(r.grow(2.0), 5.0) + PackedVector2Array([r.grow(2.0).position]), Color(1, 1, 1, 0.08 + 0.2 * lit), 1.0)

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
	draw_colored_polygon(_cut(k, 5.0), base.lerp(Color(0.15, 0.1, 0.092, 0.98), t))
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.05 * t))
	draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 5.0, k.end.y), Color(LIT, (0.9 if chosen else 0.18) + 0.7 * t), 1.0)
	var size := _fit(mono, label, k.size.x - 8.0, px, 8)
	var col := OFF if off else (WHITE if chosen else REST.lerp(WHITE, t))
	_text(mono, label, Vector2(k.get_center().x, k.get_center().y + size * 0.36), size, col, 0.0, 1)

func _chevron(c: Vector2, pointing: float, colour: Color):
	draw_polyline(PackedVector2Array([c + Vector2(-3.0 * pointing, -6.0), c + Vector2(3.0 * pointing, 0.0), c + Vector2(-3.0 * pointing, 6.0)]), colour, 2.0)

func _draw_page():
	var c := _columns()
	var ax: float = c[0]
	var bx: float = c[1]
	var bw: float = c[2]
	var cx: float = c[3]
	var right: float = c[4]
	var foot: float = _height() - 17.0
	# The header.
	var hs := _st('headline_diplo')
	var title: String = _plain(hs.get('text', '')).to_upper()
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
	var lr := _r('mode_arrow_left')
	var rr := _r('mode_arrow_right')
	if lr.size.x > 0.0 and rr.size.x > 0.0:
		var slot := Rect2(lr.position.x - 4.0, lr.position.y - 4.0, rr.end.x - lr.position.x + 8.0, 32.0)
		_text(mono, words['OPENHOI_DIP_AUTOMATION'], Vector2(slot.position.x - 12.0, slot.position.y + 20.0), 10, DIM, 2.5, 2)
		draw_colored_polygon(_cut(slot, 6.0), Color(0.012, 0.012, 0.016, 0.9))
		draw_rect(Rect2(slot.position, Vector2(slot.size.x, 2.0)), Color(0, 0, 0, 0.6))
		_chevron(lr.get_center(), -1.0, REST.lerp(LIT, light.get('mode_arrow_left', 0.0)))
		_chevron(rr.get_center(), 1.0, REST.lerp(LIT, light.get('mode_arrow_right', 0.0)))
		var auto: String = _plain(_st('automation_setting').get('text', '')).to_upper()
		var apx := _fit(mono, auto, slot.size.x - 64.0, 14, 9)
		_text(mono, auto, Vector2(slot.get_center().x, slot.position.y + 21.0), apx, WHITE, 1.5, 1)
	# 01 Nations.
	var a := Rect2(ax, TOP, AW, foot - TOP)
	_section(a, '01', words['OPENHOI_DIP_NATIONS'])
	for pair in filter_buttons:
		var f: String = pair[0]
		var b = pair[1]
		var s: Dictionary = window.StateOf(b)
		if not s.get('shown', false):
			continue
		var t: float = 1.0 if s.get('hovered', false) else 0.0
		_key(_rect_of(b), _plain(s.get('text', '')).to_upper(), t, false, s.get('held', false), active == f, 10)
	for ch in chips:
		var cs: Dictionary = window.StateOf(ch)
		if not cs.get('shown', false):
			continue
		var cr2 := _rect_of(ch)
		var ct: float = light.get(String(ch.name), 0.0)
		var on := active == String(ch.name)
		draw_rect(cr2, Color(0.012, 0.012, 0.016, 0.7).lerp(Color(0.14, 0.06, 0.05, 0.8), max(ct, 1.0 if on else 0.0)))
		draw_rect(Rect2(cr2.position.x, cr2.end.y - 1.0, cr2.size.x, 1.0), Color(LIT, 0.9 if on else 0.15 + 0.6 * ct))
		var cw: String = _plain(cs.get('text', '')).to_upper()
		var cpx := _fit(mono, cw, cr2.size.x - 8.0, 10, 7)
		_text(mono, cw, Vector2(cr2.get_center().x, cr2.get_center().y + 4.0), cpx, WHITE if on else REST.lerp(WHITE, ct), 0.0, 1)
	for sort in ['sortby_name_button', 'sortby_threat_button']:
		var sr := _r(sort)
		if sr.size.x > 0.0:
			var st: float = light.get(sort, 0.0)
			_text(mono, _plain(_st(sort).get('text', '')).to_upper(), Vector2(sr.position.x, sr.position.y + 14.0), 10, DIM.lerp(WHITE, st), 2.0)
	var lr2 := _r('country_listbox')
	if lr2.size.x > 0.0:
		draw_line(Vector2(lr2.position.x, lr2.position.y - 3.0), Vector2(lr2.position.x + NATION_W, lr2.position.y - 3.0), Color(1, 1, 1, 0.06), 1.0)
	_rail('country_listbox')
	# The middle: 02 alignment, 03 factions, 04 decisions.
	_section(Rect2(bx, TOP, bw, 472.0), '02', words['OPENHOI_DIP_ALIGNMENT'], words['OPENHOI_DIP_VP'])
	_section(Rect2(bx, TOP + 484.0, bw, foot - TOP - 484.0), '03', words['OPENHOI_DIP_DECISIONS'])
	_rail('decisions_listbox')
	# The right: 05 the nation, its influences, 06 actions.
	_section(Rect2(cx, TOP, CW, 646.0), '04', words['OPENHOI_DIP_NATION'])
	var dr := Rect2(cx + 12.0, TOP + 588.0, WIDE, 56.0)
	_text(mono, words['OPENHOI_DIP_INFLUENCES'], Vector2(dr.position.x, dr.position.y + 12.0), 10, DIM, 2.5)
	draw_line(Vector2(dr.position.x, dr.position.y + 18.0), Vector2(dr.end.x, dr.position.y + 18.0), Color(1, 1, 1, 0.05), 1.0)
	var ds := _st('drift_label')
	var dtext: String = _plain(ds.get('text', ''))
	if dtext != '':
		_text(text_font, dtext, Vector2(dr.position.x + 2.0, dr.position.y + 40.0), 17, REST)
	_section(Rect2(cx, TOP + 658.0, CW, foot - TOP - 658.0), '05', words['OPENHOI_DIP_ACTIONS'])
	var sw := _r('trade_automate_checkbox')
	if sw.size.x > 0.0:
		var ss := _st('trade_automate_checkbox')
		var on2: bool = ss.get('checked', false)
		var swt: float = light.get('trade_automate_checkbox', 0.0)
		var track := Rect2(sw.position.x, sw.position.y + 3.0, 40.0, 14.0)
		draw_rect(track, Color(0.012, 0.012, 0.016, 0.95).lerp(Color(0.2, 0.05, 0.04, 0.95), 1.0 if on2 else 0.0))
		draw_rect(track, Color(1, 1, 1, 0.08 + 0.2 * swt), false, 1.0)
		var knob := Rect2(track.position.x + (22.0 if on2 else 2.0), track.position.y + 2.0, 16.0, 10.0)
		draw_rect(knob, (LIT if on2 else REST.lerp(WHITE, swt)))
		var ls := _st('trade_automate_checkbox_label')
		_text(mono, _plain(ls.get('text', '')).to_upper(), Vector2(track.position.x - 10.0, track.position.y + 11.0), 10, REST.lerp(WHITE, swt), 2.0, 2)
	_rail('diploaction_list')

func _draw_alignment():
	# Through the markers' middles, so that a country standing on a corner stands on it.
	var o := ORIGO + marker_half
	var top := o + Vector2(0, -146)
	var left := o + Vector2(-200, 200)
	var rgt := o + Vector2(200, 200)
	var tri := PackedVector2Array([top, rgt, left])
	draw_colored_polygon(tri, Color(0.03, 0.03, 0.036, 0.85))
	# Each corner's faction lighting its corner faintly: the Allies above, the Axis at the right, the Comintern at the left.
	for corner in [[top, FACTION_TINT[3]], [rgt, FACTION_TINT[2]], [left, FACTION_TINT[1]]]:
		var p: Vector2 = corner[0]
		var col: Color = corner[1]
		for i in range(7):
			var k := 1.0 - i / 7.0
			var pts := PackedVector2Array()
			for q in [top, rgt, left]:
				pts.append(p.lerp(q, 0.55 * k))
			draw_colored_polygon(pts, Color(col, 0.035))
	# The grid: lines a third and two thirds of the way from each side.
	for i in [1, 2]:
		var f: float = i / 3.0
		draw_line(top.lerp(left, f), top.lerp(rgt, f), Color(1, 1, 1, 0.045), 1.0)
		draw_line(left.lerp(top, f), left.lerp(rgt, f), Color(1, 1, 1, 0.045), 1.0)
		draw_line(rgt.lerp(top, f), rgt.lerp(left, f), Color(1, 1, 1, 0.045), 1.0)
	draw_polyline(tri + PackedVector2Array([top]), Color(1, 1, 1, 0.14), 1.0)
	for p in [top, rgt, left]:
		draw_rect(Rect2(p - Vector2(2, 2), Vector2(4, 4)), LIT)
	# The two lower corners' words outside the sides, clear of the markers on the corners; the apex is named by the Allies'
	# badge over it.
	_text(mono, words['OPENHOI_DIP_COMMUNISM'], left + Vector2(8, -22), 9, FACTION_TINT[1].lerp(REST, 0.5), 1.5, 2)
	_text(mono, words['OPENHOI_DIP_FASCISM'], rgt + Vector2(-8, -22), 9, FACTION_TINT[2].lerp(REST, 0.5), 1.5, 0)
	# The chosen country's marker ringed, the ring breathing slowly.
	if ring_marker != null and is_instance_valid(ring_marker):
		var m: Control = ring_marker
		if m.is_visible_in_tree():
			var mr := Rect2(m.position, m.size * m.scale)
			var c := mr.get_center()
			var b := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 400.0)
			draw_arc(c, mr.size.x * 0.75 + 2.0 * b, 0.0, TAU, 28, Color(LIT, 0.55 + 0.35 * b), 2.0)
			draw_line(c + Vector2(-mr.size.x, 0), c + Vector2(-mr.size.x * 0.8, 0), LIT, 1.0)
			draw_line(c + Vector2(mr.size.x * 0.8, 0), c + Vector2(mr.size.x, 0), LIT, 1.0)

func _draw_info():
	# The banner: the flag waves in its recess (the Flag node over it); the name in stencil; the party in mono.
	_flag(null, Rect2(12, 40, 138, 92), 1.0)
	var ns := _st('label_nation')
	var name: String = _plain(ns.get('text', '')).to_upper()
	var npx := _fit(stencil, name, CW - 164.0 - 64.0, 42, 22)
	_text(stencil, name, Vector2(164, 88), npx, WHITE, 1.5)
	var rs := _st('ruler_value')
	_text(mono, _plain(rs.get('text', '')).to_upper(), Vector2(166, 116), 13, REST, 2.0)
	draw_line(Vector2(164, 124), Vector2(164 + 40.0, 124), RED, 1.0)
	# Surrender: a meter, green while the country stands, red as it gives in.
	var sv: float = _st('surrender_progress').get('value', 1.0)
	_text(mono, words['OPENHOI_DIP_SURRENDER'], Vector2(12, 147), 9, DIM, 2.5)
	_text(mono, str(int(round(100.0 - sv * 100.0))) + '%', Vector2(CW - 12.0, 147), 10, REST, 1.0, 2)
	var bar := Rect2(12, 152, CW - 24.0, 6)
	draw_rect(bar, Color(0, 0, 0, 0.6))
	var stand := bar.size.x * sv
	draw_rect(Rect2(bar.position, Vector2(stand, bar.size.y)), GOOD.darkened(0.25))
	draw_rect(Rect2(bar.position.x + stand, bar.position.y, bar.size.x - stand, bar.size.y), BAD.darkened(0.35))
	# Six figures as tiles.
	var tw := (CW - 24.0 - 2.0 * 8.0) / 3.0
	var tiles := [['label_relation', 'label_relation_value', 'rel'], ['label_threat_us', 'label_threat_us_value', 'threat'],
		['label_threat_them', 'label_threat_them_value', 'threat'], ['label_neutrality', 'label_neutrality_value', 'pct'],
		['label_our_neutrality', 'label_our_neutrality_value', 'pct'], ['label_highest_threat', 'label_highest_threat_value', 'threat']]
	for i in range(tiles.size()):
		var r := Rect2(12.0 + (i % 3) * (tw + 8.0), 166.0 + (i / 3) * 54.0, tw, 48.0)
		draw_colored_polygon(_cut(r, 7.0), Color(0.07, 0.072, 0.08, 0.92))
		draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.06))
		var label: String = _plain(_st(tiles[i][0]).get('text', '')).trim_suffix(':').strip_edges().to_upper()
		_text(mono, label, Vector2(r.position.x + 10.0, r.position.y + 15.0), _fit(mono, label, tw - 20.0, 9, 7), DIM, 1.5)
		var raw: String = _st(tiles[i][1]).get('text', '')
		var figure := _plain(raw)
		var col := WHITE
		if raw.find(char(167) + 'R') >= 0:
			col = BAD
		elif raw.find(char(167) + 'G') >= 0:
			col = GOOD
		_text(mono, figure, Vector2(r.position.x + 10.0, r.position.y + 38.0), 20, col, 1.0)
		# A meter under the figure: relations from -200 to 200 about the middle, the rest from nought to a hundred.
		var v := figure.to_float()
		var m := Rect2(r.position.x + 10.0, r.end.y - 6.0, r.size.x - 28.0, 2.0)
		draw_rect(m, Color(1, 1, 1, 0.06))
		if tiles[i][2] == 'rel':
			var mid := m.position.x + m.size.x / 2.0
			var w := clampf(v / 200.0, -1.0, 1.0) * m.size.x / 2.0
			draw_rect(Rect2(min(mid, mid + w), m.position.y, abs(w), 2.0), GOOD if v >= 0.0 else BAD)
			draw_rect(Rect2(mid, m.position.y - 2.0, 1.0, 6.0), Color(1, 1, 1, 0.2))
		else:
			var share := clampf(v / 100.0, 0.0, 1.0)
			draw_rect(Rect2(m.position, Vector2(m.size.x * share, 2.0)), (MID if tiles[i][2] == 'pct' else BAD.lerp(MID, 0.4)))
	var tf := _st('highest_threat_flag')
	var tfr := _r('highest_threat_flag')
	if tf.get('flag') != null and tfr.size.x > 0.0:
		_flag(tf.get('flag'), Rect2(tfr.position, Vector2(24, 16)), 0.6)
	# The tabs over the list: the shown one lit, as the list it shows says.
	var shown := 0
	if _st('relation_list_window').get('shown', false):
		shown = 1
	elif _st('goal_list_window').get('shown', false):
		shown = 2
	var tabs := ['toggle_diploview_button_country', 'toggle_diploview_button_relation', 'toggle_diploview_button_goals']
	var labels := ['info_label', 'relation_label', 'wargoals_label']
	for i in range(3):
		var r := _r(tabs[i])
		if r.size.x <= 0.0:
			continue
		var t: float = light.get(tabs[i], 0.0)
		var on := i == shown
		if on or t > 0.01:
			draw_colored_polygon(_cut(r, 6.0), Color(0.15, 0.07, 0.06, 0.6 * (1.0 if on else t)))
		draw_rect(Rect2(r.position.x, r.end.y - 2.0, r.size.x, 2.0), Color(LIT, 1.0 if on else 0.12 + 0.5 * t))
		var word: String = _plain(_st(labels[i]).get('text', '')).to_upper()
		_text(mono, word, Vector2(r.get_center().x, r.position.y + 16.0), _fit(mono, word, r.size.x - 10.0, 11, 8), WHITE if on else REST.lerp(WHITE, t), 2.0, 1)
	draw_rect(Rect2(12, 308, WIDE, 270), Color(0.01, 0.01, 0.013, 0.55))
	if shown == 0:
		_rail('diplostatus_list')

func _draw_relations():
	for n in ['sortby_nation_button', 'sortby_relation_button']:
		var r := _r(n)
		if r.size.x > 0.0:
			var t: float = light.get(n, 0.0)
			var word: String = _plain(_st(n).get('text', '')).to_upper()
			var right: bool = n == 'sortby_relation_button'
			_text(mono, word, Vector2(r.end.x - 4.0 if right else r.position.x + 8.0, r.position.y + 14.0), 10, DIM.lerp(WHITE, t), 2.0, 2 if right else 0)
	draw_line(Vector2(0, 21), Vector2(WIDE, 21), Color(1, 1, 1, 0.06), 1.0)
	_rail('domestictext_relationlist')

func _draw_goals():
	for n in ['our_label', 'their_label']:
		var r := _r(n)
		if r.size.x > 0.0 or el.has(n):
			var word: String = _plain(_st(n).get('text', '')).to_upper()
			var y := 14.0 if n == 'our_label' else 70.0
			_text(mono, word, Vector2(8, y), 10, DIM, 2.0)
			draw_line(Vector2(8, y + 4.0), Vector2(WIDE - 8.0, y + 4.0), Color(1, 1, 1, 0.05), 1.0)

func _draw_nation():
	var bs := _st('country_button')
	var t: float = light.get('country_button', 0.0)
	var cs := _st('country_icon')
	var tag: String = cs.get('country', '')
	var chosen: bool = tag != '' and tag == Engine.get_meta('bi_diplomacy_chosen', '')
	var row := Rect2(0, 1, NATION_W, 28)
	if chosen:
		draw_rect(row, Color(0.17, 0.065, 0.055, 0.75))
		draw_rect(Rect2(0, 1, 3, 28), LIT)
	_strip(row, t if not chosen else 0.0)
	_flag(cs.get('flag'), Rect2(8, 6, 27, 18), 1.0 if (chosen or t > 0.3) else 0.5)
	var name: String = _plain(_st('name').get('text', ''))
	_text(text_font, name, Vector2(44, 20), _fit(text_font, name, 132.0, 15, 11), WHITE if chosen else REST.lerp(WHITE, t))
	var threat: String = _plain(_st('threat').get('text', ''))
	var tv := threat.to_float()
	var tc := DIM
	if tv > 0.0:
		tc = MID.lerp(BAD, clampf(tv / 60.0, 0.0, 1.0))
	_text(mono, threat, Vector2(214, 20), 12, tc, 0.5, 2)

func _draw_faction():
	var fs := _st('faction_symbol_button')
	var tint: Color = FACTION_TINT.get(int(fs.get('frame', 0)), REST)
	if abs(last_turn) > 0.5:
		_draw_spine(tint)
		return
	var card := Rect2(0, 0, BADGE_W, BADGE_H)
	draw_colored_polygon(_cut(Rect2(card.position + Vector2(0, 3), card.size), 10.0), Color(0, 0, 0, 0.4))
	draw_colored_polygon(_cut(card, 10.0), Color(0.07, 0.072, 0.08, 0.96))
	draw_rect(Rect2(card.position, Vector2(card.size.x, 1.0)), Color(1, 1, 1, 0.06))
	draw_rect(Rect2(0, 0, 3, card.size.y), tint)
	for i in range(8):
		draw_rect(Rect2(3.0 + i * 6.0, 0, 6, card.size.y), Color(tint, 0.05 * (1.0 - i / 8.0)))
	var name: String = _plain(_st('name').get('text', '')).to_upper()
	_text(stencil, name, Vector2(58, 21), _fit(stencil, name, BADGE_W - 108.0, 19, 12), WHITE, 1.0)
	var v: float = _st('victory_progress').get('value', 0.0)
	var bar := _r('victory_progress')
	if bar.size.x > 0.0:
		_text(mono, str(int(round(v * 100.0))) + '%', Vector2(BADGE_W - 8.0, 20), 14, WHITE, 0.5, 2)
		draw_rect(bar, Color(1, 1, 1, 0.08))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * v, bar.size.y)), tint.lerp(WHITE, 0.15))
		for k in [0.25, 0.5, 0.75]:
			draw_rect(Rect2(bar.position.x + bar.size.x * k, bar.position.y, 1.0, bar.size.y), Color(0, 0, 0, 0.6))

# A badge on end, drawn upright: the card, a band of its faction's colour down its outer side, the share over a short bar
# under the picture, and the name in stencil letters one under another.
func _draw_spine(tint: Color):
	draw_set_transform_matrix(_upright())
	var card := Rect2(0, 0, 64, SPINE)
	draw_colored_polygon(_cut(Rect2(card.position + Vector2(3, 3), card.size), 10.0), Color(0, 0, 0, 0.4))
	draw_colored_polygon(_cut(card, 10.0), Color(0.07, 0.072, 0.08, 0.96))
	draw_rect(Rect2(0, 0, 64, 1), Color(1, 1, 1, 0.06))
	draw_rect(Rect2(0, 0, 64, 3), tint)
	for i in range(8):
		draw_rect(Rect2(0, 3.0 + i * 6.0, 64, 6), Color(tint, 0.05 * (1.0 - i / 8.0)))
	var v: float = _st('victory_progress').get('value', 0.0)
	_text(mono, str(int(round(v * 100.0))) + '%', Vector2(32, 66), 13, WHITE, 0.5, 1)
	draw_rect(Rect2(10, 71, 44, 3), Color(1, 1, 1, 0.08))
	draw_rect(Rect2(10, 71, 44.0 * v, 3), tint.lerp(WHITE, 0.15))
	# The name in stencil letters one under another, large, in a slot sunk into the badge.
	var name: String = _plain(_st('name').get('text', '')).to_upper()
	var step := 19.0
	var px := 21
	if name.length() * step > 172.0:
		step = 172.0 / name.length()
		px = int(max(12.0, step + 2.0))
	var slot := Rect2(12, 84, 40, 186)
	draw_colored_polygon(_cut(slot, 6.0), Color(0.012, 0.012, 0.016, 0.85))
	draw_rect(Rect2(slot.position, Vector2(slot.size.x, 2.0)), Color(0, 0, 0, 0.6))
	var top := slot.position.y + (slot.size.y - name.length() * step) / 2.0 + step * 0.82
	for i in range(name.length()):
		_text(stencil, name.substr(i, 1), Vector2(32, top + i * step), px, WHITE, 0.0, 1)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _draw_member():
	var s := _st('faction_button')
	var r := _r('faction_button')
	if r.size.x <= 0.0:
		return
	var t: float = light.get('faction_button', 0.0)
	var tag: String = s.get('country', '')
	var chosen: bool = tag != '' and tag == Engine.get_meta('bi_diplomacy_chosen', '')
	# Upright whatever its badge's turn: drawn about its middle, turned back.
	draw_set_transform(r.get_center() + Vector2(0, -2.0 * t), -get_global_transform().get_rotation(), Vector2.ONE)
	var f := Rect2(-12.0, -10.0, 24.0, 16.0)
	_flag(s.get('flag'), f, 1.0 if (chosen or t > 0.2) else 0.7)
	if chosen or t > 0.01:
		draw_rect(Rect2(f.position.x, f.end.y + 3.0, f.size.x, 2.0), Color(LIT, 1.0 if chosen else t))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

func _draw_status():
	var raw: String = _st('text').get('text', '')
	var colour := REST
	var x := 6.0
	var parts := raw.split(char(167))
	for i in range(parts.size()):
		var p: String = parts[i]
		if i > 0:
			if p.length() == 0:
				continue
			match p.substr(0, 1):
				'Y', 'O': colour = MID
				'R': colour = BAD
				'G': colour = GOOD
				_: colour = REST
			p = p.substr(1)
		if p.length() > 0:
			draw_string(text_font, Vector2(x, 18), p, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, colour)
			x += text_font.get_string_size(p, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x

func _draw_action():
	var s := _st('button_diploaction')
	var r := _r('button_diploaction')
	if r.size.x <= 0.0 or not s.get('shown', false):
		return
	var t: float = light.get('button_diploaction', 0.0)
	var off: bool = s.get('disabled', false)
	var lift := 1.5 * t - (1.0 if s.get('held', false) else 0.0)
	var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y - 2.0)
	draw_colored_polygon(_cut(k, 6.0), Color(0.085, 0.087, 0.096, 0.96).lerp(Color(0.15, 0.095, 0.088, 0.98), t))
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.05 + 0.05 * t))
	draw_rect(Rect2(k.position.x, k.position.y + 3.0, 3.0, k.size.y - 6.0), OFF if off else RED.lerp(LIT, t))
	var word: String = _plain(s.get('text', '')).to_upper()
	_text(stencil, word, Vector2(k.position.x + 16.0, k.position.y + 19.0), _fit(stencil, word, k.size.x - 50.0, 17, 11), OFF if off else REST.lerp(WHITE, t), 1.5)
	if not off:
		_chevron(Vector2(k.end.x - 16.0 + 2.0 * t, k.get_center().y), 1.0, Color(LIT, 0.3 + 0.7 * t))

func _draw_decision():
	var row := Rect2(0, 0, CARD_W, 30)
	_strip(row, light.get('select_button', 0.0) * 0.6)
	var name: String = _plain(_st('name').get('text', ''))
	var ss := _st('select_button')
	var off: bool = ss.get('disabled', false)
	_text(text_font, name, Vector2(34, 21), _fit(text_font, name, CARD_W - 124.0, 18, 12), DIM if off else REST.lerp(WHITE, light.get('select_button', 0.0)))
	var ir := _r('info_icon')
	if ir.size.x > 0.0:
		var c := ir.get_center()
		draw_arc(c, 8.0, 0.0, TAU, 20, Color(1, 1, 1, 0.22), 1.5)
		_text(mono, '?', c + Vector2(0, 4.5), 12, DIM, 0.0, 1)
	var sr := _r('select_button')
	if sr.size.x > 0.0:
		var t: float = light.get('select_button', 0.0)
		var k := Rect2(sr.position.x, sr.position.y + 1.0 - 1.5 * t, sr.size.x, sr.size.y - 2.0)
		draw_colored_polygon(_cut(k, 5.0), (Color(0.06, 0.06, 0.066, 0.9) if off else Color(0.12, 0.08, 0.072, 0.97).lerp(Color(0.2, 0.08, 0.065, 0.98), t)))
		var col := OFF if off else REST.lerp(WHITE, t)
		var c2 := k.get_center()
		draw_polyline(PackedVector2Array([c2 + Vector2(-6, 0), c2 + Vector2(-2, 4), c2 + Vector2(6, -5)]), col, 2.5)
		if not off:
			draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 5.0, k.end.y), Color(LIT, 0.4 + 0.6 * t), 1.0)

func _draw_alert():
	var s := _st('alert')
	var r := _r('alert')
	if r.size.x <= 0.0:
		return
	var t: float = light.get('alert', 0.0)
	var c := r.get_center()
	var on: bool = s.get('checked', false)
	var col := (MID.lerp(WHITE, t * 0.4) if on else DIM.lerp(REST, t))
	var bell := PackedVector2Array([c + Vector2(-6, 4), c + Vector2(-4.5, 1), c + Vector2(-4.5, -3), c + Vector2(-2.5, -6),
		c + Vector2(2.5, -6), c + Vector2(4.5, -3), c + Vector2(4.5, 1), c + Vector2(6, 4)])
	if on:
		draw_colored_polygon(bell, col)
	else:
		draw_polyline(bell + PackedVector2Array([bell[0]]), col, 1.5)
	draw_rect(Rect2(c + Vector2(-1.5, 5), Vector2(3, 2)), col)
	if not on:
		draw_line(c + Vector2(-7, 7), c + Vector2(7, -7), Color(LIT, 0.7 + 0.3 * t), 1.5)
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


def flag_rect():
    return '\n'.join(['[node name="Flag" type="TextureRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'expand_mode = 1', 'stretch_mode = 0']) + '\n\n'


ROW_SIZES = {'status': 'Vector2(528, 24)', 'relation': 'Vector2(524, 24)', 'decision': 'Vector2(496, 30)',
             'action': 'Vector2(536, 28)', 'drift': 'Vector2(536, 22)'}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_dip"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_dip")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    # window, file, kind, what
    ('country_diplomacy', 'dip_page.tscn', 'page', 'The diplomacy screen, a page hung from the screens\' tabs'),
    ('alignment', 'dip_alignment.tscn', 'alignment', 'The diplomacy screen\'s triangle'),
    ('country_info', 'dip_info.tscn', 'info', 'The diplomacy screen\'s dossier of the chosen country'),
    ('relation_list_window', 'dip_relations.tscn', 'relations', 'The dossier\'s list of relations'),
    ('goal_list_window', 'dip_goals.tscn', 'goals', 'The dossier\'s war goals'),
    ('diplomatic_country_entry', 'dip_nation.tscn', 'nation', 'A row of the diplomacy screen\'s nations'),
    ('faction_box_window', 'dip_faction.tscn', 'faction', 'A faction\'s card on the diplomacy screen'),
    ('faction_member_entry', 'dip_member.tscn', 'member', 'A faction member\'s flag'),
    ('diplo_status_entry', 'dip_status.tscn', 'status', 'A line of the dossier\'s state'),
    ('domesticpanel_relation_entry', 'dip_relation.tscn', 'relation', 'A row of the dossier\'s relations'),
    ('diploactionentry', 'dip_action.tscn', 'action', 'A diplomatic action\'s key'),
    ('diplomatic_decision_entry', 'dip_decision.tscn', 'decision', 'A decision\'s row'),
    ('openhoi_decision_alert', 'dip_alert.tscn', 'alert', 'A decision\'s tick for the alert'),
    ('drift_entry', 'dip_drift.tscn', 'drift', 'A row of the dossier\'s influences'),
]


def bodies():
    page = plate('Page')
    for n in ['headline_diplo', 'automation_setting', 'mode_arrow_left', 'mode_arrow_right', 'close_button',
              'sortby_name_button', 'sortby_threat_button', 'trade_automate_checkbox', 'trade_automate_checkbox_label',
              'drift_label']:
        page += gd_bare(n)
    for r in ['energy', 'metal', 'raremet', 'oil', 'supplies', 'fuel', 'money']:
        page += gd_shown('sortby_%s_button' % r)
    page += gd_shown('alignment')
    page += gd_list('country_listbox') + gd_list('decisions_listbox') + gd_list('diploaction_list')
    page += gd_list('drift_list')
    page += gd_shown('country_info')
    # Where the engine lays what it makes beside the window: the continents' buttons bare, the factions' boxes as they are,
    # the factions' sort buttons (which BlackICE's file switches off) out of sight.
    page += gd_bare('continent_offset') + gd_shown('faction_start')
    page += node('diplomacy_sort_faction_start', meta={'openhoi_element': 'true'}, extra='visible = false')
    # BlackICE's puppet chip: a native page's window the engine docks here (bice/puppet.lua).
    page += '[node name="BicePuppet" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    alignment = ''.join(gd_bare(n) for n in ['self_button', 'majors_button', 'neighbours_button', 'unaligned_button',
                                             'all_button'])
    info = ''.join(gd_bare(n) for n in ['country_flag', 'label_nation', 'ruler_value', 'surrender_progress',
                                        'label_relation', 'label_relation_value', 'label_threat_us', 'label_threat_us_value',
                                        'label_threat_them', 'label_threat_them_value', 'label_neutrality',
                                        'label_neutrality_value', 'label_our_neutrality', 'label_our_neutrality_value',
                                        'label_highest_threat', 'label_highest_threat_value', 'highest_threat_flag',
                                        'toggle_diploview_button_country', 'toggle_diploview_button_relation',
                                        'toggle_diploview_button_goals', 'info_label', 'relation_label', 'wargoals_label'])
    info += gd_shown('faction_symbol_icon') + gd_list('diplostatus_list') + gd_shown('relation_list_window')
    info += gd_shown('goal_list_window') + flag_rect()
    relations = gd_bare('sortby_nation_button') + gd_bare('sortby_relation_button') + gd_list('domestictext_relationlist')
    goals = gd_bare('our_label') + gd_bare('their_label') + gd_shown('goals_by_us') + gd_shown('goals_at_us')
    nation = gd_bare('country_button') + gd_bare('country_icon') + gd_bare('name') + gd_bare('threat')
    nation += ''.join(gd_shown('icon_' + r) for r in ['energy', 'metal', 'raremet', 'oil', 'supplies', 'fuel', 'money'])
    faction = gd_shown('faction_symbol_button') + gd_bare('name') + gd_bare('victory_progress')
    faction += gd_shown('faction_box', {'openhoi_size': 'Vector2(146, 32)'})
    return {
        'page': page, 'alignment': alignment, 'info': info, 'relations': relations, 'goals': goals, 'nation': nation,
        'faction': faction, 'member': gd_bare('faction_button'), 'status': gd_bare('text'),
        'relation': gd_shown('name') + gd_shown('value'), 'action': gd_bare('button_diploaction'),
        'decision': gd_bare('name') + gd_bare('info_icon') + gd_bare('select_button'), 'alert': gd_bare('alert'),
        'drift': gd_bare('bg_button') + gd_shown('name') + gd_shown('influence'),
    }


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        write(out, fname, kind, what, b[kind])
    # The scenes declared, between markers the script rewrites.
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN diplomacy (make_diplo_scenes.py)'
    end = '# END diplomacy'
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
