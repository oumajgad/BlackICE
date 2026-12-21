"""The technology screen as scenes (2026-12-19): the page hung from the screens' tabs, as wide as the screen up to the
minimap's plate, as diplomacy's and production's are, in two columns:

  the main column  02 the home of the folders (big tiles in six groups) or, a folder open, its tree - the folder's own
                   picture and a card a technology, zoomed in from the home like a phone's screens, dragged with the
                   left button and scrolled with the wheel; 04 the theories and practicals, or the chosen technology in
                   their place - its picture, its description in a dark well that scrolls, what its level does, the
                   difficulty, the year and Start research as a red plate
  the right        03 the four leadership sliders with BlackICE's LS Sliders AI key; 05 the research queue

A card says at a glance how its technology stands: can be researched (amber edge, bright), on the queue (red edge),
researched (green edge, a tick), locked (sunk, grey, a padlock).

Scenes written (interface/openhoi/scenes/):
  tech_page.tscn     country_technology            tech_entry.tscn   tech_entry (a card of the tree)
  tech_skill.tscn    tech_category_skill_entry     tech_detail.tscn  tech_details (the chosen technology)
  tech_queue.tscn    current_research_entry        tech_home.tscn    openhoi_tech_home
  tech_bar.tscn      openhoi_tech_bar              tech_opener.tscn  openhoi_blackice_lssliders_opener
  tech_slider.tscn   tech_slider (production's slider scene, make_prod_scenes.py)

The page publishes where its parts stand for the windows beside it (Engine metas bi_tech_main, bi_tech_opener,
bi_tech_low) and takes them back when it has gone; it asks the home's own window whether it is up. The old engine
motions and the scrolled view of the DDS page are taken out of windows.txt, and techhome.gui is written here: the tiles
carry BlackICE's own folder buttons' pictures, whose signs the home draws.

Usage: python make_tech_scenes.py <BlackICE checkout>
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402
import make_prod_scenes  # noqa: E402

GROUPS = [('OPENHOI_TECH_G_NATION', ['nation', 'industry', 'theory', 'construction', 'secretweapon', 'special']),
          ('OPENHOI_TECH_G_LAND', ['infantry', 'artillery', 'armour', 'special_forces', 'antitank', 'armourII']),
          ('OPENHOI_TECH_G_AIR', ['aircraft', 'armament', 'payload', 'aircraftsystems', 'avionics', 'jet']),
          ('OPENHOI_TECH_G_NAVAL', ['submarine', 'smallship', 'transports', 'cruiser', 'capitalship', 'capitalship_II',
                                    'carrier']),
          ('OPENHOI_TECH_G_DOCTRINES', ['blitzkrieg', 'deep_battle', 'grand_battle_plan', 'superior_firepower',
                                        'naval_doctrine', 'air_doctrine', 'land_doctrine', 'unit_training']),
          ('OPENHOI_TECH_G_COMMAND', ['command_structure', 'division_increase', 'division_decrease'])]
FOLDERS = [f + '_folder' for _, fs in GROUPS for f in fs]

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/country_technology.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_tech_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const FOLDERS := @FOLDERS@
const GROUPS := @GROUPS@
const M := 18.0
const GAP := 16.0
const TOP := 80.0
const EDGE := 16.0
const RIGHT_ROOM := 404.0
# The right column's width; the low section's height (the skills, or the chosen technology); leadership's height.
const CW := 400.0
const LOW_H := 236.0
const LEAD_H := 376.0
const SLIDER_ROW := 64.0
# The first slider's bar, down from the section's top.
const BAR_Y := 110.0
# The tree: its margin in its view, the least and most it is enlarged, a step of the wheel, the drag's dead zone.
const PAD := 14.0
const LEAST_K := 1.0
const MOST_K := 1.6
const WHEEL := 70.0
const DEAD := 6.0
# The skills: their rows, a cell's height, a cell's least and most width.
const SKILL_ROWS := 5
const SKILL_CELL_H := 34.0
const LEAD_ICONS := ['icon_research', 'icon_espionage', 'icon_diplomacy', 'icon_leadership']
const SKILL_LABELS := ['label_land', 'label_naval', 'label_air', 'label_doctrines', 'label_industry', 'label_secret']
const ENTRY_BGS := ['bg_oneshot', 'bg_endless', 'bg_cant', 'bg_finnished']
const QUEUE_BGS := ['bg_current_green', 'bg_current_orange', 'bg_current_red']
const QPRIO := ['tech_prio_maxup', 'tech_prio_up', 'tech_prio_down', 'tech_prio_maxdown']
const CARD := Rect2(2, -4, 200, 36)

var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var going := false
var sweep := 1.0
var row_w := 360.0
var text_msdf: FontFile
var mono_msdf: FontFile
# The tree's view: the clipped window onto the folder, the canvas the folder's picture and cards stand on.
var view_node: Control
var canvas: Control
var tree_k := 1.3
var scroll := Vector2.ZERO
var scroll_aim := Vector2.ZERO   # where the wheel sent the tree; scroll eases to it, a drag moves both
var open := 0.0         # the tree shown: nought at the home, one open
var change := 1.0       # another folder fading in
var shown_folder := ''
var bounds := Rect2()
var counted := -1
var left_down := false
var dragging := false
var drag_from := Vector2.ZERO
var drag_last := Vector2.ZERO
var skill_heads := []   # [x, words] over each group of skills
var skills_counted := -1
# The home and the bar: zoom and fade.
var zoom := 1.0
# The chosen technology: its description broken into lines, the first shown.
var desc_raw := ''
var desc_lines := []
var desc_top := 0
var desc_rect := Rect2()
var glyphs: Control
var lit_names := []     # what lights under the pointer here
var last_sig := ''      # what the scene last drew from: drawn again only when it changes
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_DIP_AUTOMATION', 'OPENHOI_TECH_CATEGORIES', 'OPENHOI_TECH_FOLDERS',
		'OPENHOI_TECH_CHOOSE', 'OPENHOI_TECH_DRAG', 'OPENHOI_TECH_LEADERSHIP', 'OPENHOI_TECH_RESEARCH',
		'OPENHOI_TECH_SKILLS', 'OPENHOI_TECH_PICK', 'OPENHOI_TECH_QUEUED', 'OPENHOI_TECH_DONE', 'OPENHOI_TECH_LOCKED',
		'OPENHOI_TECH_OPEN', 'OPENHOI_TECH_NOT_QUEUED', 'OPENHOI_TECH_DESCRIPTION', 'OPENHOI_TECH_EFFECTS',
		'OPENHOI_TECH_DIFFICULTY', 'OPENHOI_TECH_YEAR', 'OPENHOI_TECH_GIVES', 'OPENHOI_TECH_HELPED', 'OPENHOI_TECH_BACK',
		'OPENHOI_TECH_PROJECTS', 'OPENHOI_TECH_G_NATION', 'OPENHOI_TECH_G_LAND', 'OPENHOI_TECH_G_AIR',
		'OPENHOI_TECH_G_NAVAL', 'OPENHOI_TECH_G_DOCTRINES', 'OPENHOI_TECH_G_COMMAND', 'OPENHOI_TECH_S_LAND',
		'OPENHOI_TECH_S_NAVAL', 'OPENHOI_TECH_S_AIR', 'OPENHOI_TECH_S_DOCTRINES', 'OPENHOI_TECH_S_INDUSTRY',
		'OPENHOI_TECH_S_SECRET'] + FOLDERS.map(func(f): return 'openhoi_techfolder_' + f))
	if KIND == 'entry' or KIND == 'page':
		text_msdf = _msdf(TEXT)
		mono_msdf = _msdf(MONO)

# A typeface drawn from distance fields, for what is drawn enlarged: the tree's cards stand on a canvas the page enlarges.
func _msdf(path: String) -> FontFile:
	var keeper: Node = (Engine.get_main_loop() as SceneTree).root
	var key := 'bi_msdf_' + path.get_file().get_basename()
	if keeper.has_meta(key):
		return keeper.get_meta(key)
	var font := FontFile.new()
	font.load_dynamic_font(window.ModFile(path))
	font.multichannel_signed_distance_field = true
	font.msdf_pixel_range = 8
	font.msdf_size = 48
	keeper.set_meta(key, font)
	return font

func _ready():
	_collect(self)
	view_node = get_node_or_null('View')
	if view_node != null:
		canvas = view_node.get_node('Canvas')
	glyphs = get_node_or_null('Glyphs')
	if KIND == 'page':
		drop = 1.0
	if KIND == 'opener':
		modulate.a = 0.0
	set_process_input(KIND == 'page' or KIND == 'detail')
	match KIND:
		'page': lit_names = ['close_button', 'mode_arrow_left', 'mode_arrow_right']
		'entry': lit_names = ENTRY_BGS
		'queue': lit_names = QUEUE_BGS + QPRIO + ['cancel']
		'detail': lit_names = ['close', 'start']
		'home': lit_names = FOLDERS.map(func(f): return 'openhoi_techhome_' + f)
		'bar': lit_names = ['openhoi_tech_back']
		'opener': lit_names = ['open']

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	if KIND == 'entry' or KIND == 'skill' or KIND == 'queue':
		# The many: none of them busy while out of sight (the tree keeps every folder's cards, hidden).
		set_process(is_visible_in_tree())
		last_sig = ''
		return
	if KIND == 'page':
		_page_shown()
	elif KIND == 'home' or KIND == 'bar':
		# While it goes the engine holds it outside its hidden window, which tells it it is shown: its window says.
		if not is_visible_in_tree() or window == null or not window.visible:
			return
		going = false
		if KIND == 'home':
			_zoom_to(1.12, 0.0, 1.0, 1.0, 0.32)
			return
		if motion != null:
			motion.kill()
		modulate.a = 0.0
		motion = create_tween()
		motion.tween_property(self, 'modulate:a', 1.0, 0.2)
	elif KIND == 'detail' and is_visible_in_tree():
		if motion != null:
			motion.kill()
		modulate.a = 0.0
		motion = create_tween()
		motion.tween_property(self, 'modulate:a', 1.0, 0.18)
		desc_top = 0

# The page shown: it drops from under the screens' tabs, as a sheet pulled down by its bookmark; its sections' red lines
# drawn out after it lands.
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
	motion.tween_property(self, 'sweep', 1.0, 0.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

# The home grows past the eye and fades as a folder opens, and comes back down as it is left: a phone's screens.
func _zoom_to(z0: float, a0: float, z1: float, a1: float, time: float):
	if motion != null:
		motion.kill()
	zoom = z0
	modulate.a = a0
	motion = create_tween().set_parallel(true)
	motion.tween_property(self, 'zoom', z1, time).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	motion.tween_property(self, 'modulate:a', a1, time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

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
	if KIND == 'home':
		going = true
		_zoom_to(zoom, modulate.a, 1.12, 0.0, 0.24)
		return 0.25
	if KIND == 'bar':
		going = true
		if motion != null:
			motion.kill()
		motion = create_tween()
		motion.tween_property(self, 'modulate:a', 0.0, 0.14)
		return 0.15
	return 0.0

# Whether the home of the folders is up: its own window, beside the page's in the screen's window.
var home_window: Control = null

func _home_up() -> bool:
	if home_window == null or not is_instance_valid(home_window):
		home_window = window.get_node_or_null('openhoi_tech_home')
		if home_window == null:
			return false
	return home_window.visible

func _height() -> float:
	return get_viewport_rect().size.y - window.global_position.y

# ---------------------------------------------------------------------------------------------------------------------
# Every frame.

func _process(delta):
	if window == null:
		return
	if KIND == 'opener':
		_follow_page()
	if not is_visible_in_tree():
		return
	if KIND == 'home' or KIND == 'bar':
		if not Engine.has_meta('bi_tech_main'):
			return
		var main: Rect2 = Engine.get_meta('bi_tech_main')
		global_position = main.position
		size = main.size
		if KIND == 'home':
			pivot_offset = size / 2.0
			scale = Vector2.ONE * zoom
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
		_publish(true)
		_follow_tree(delta)
		_follow_skills()
	# Drawn again only when something it shows has changed: the tree's cards and the skills are many.
	var sig := _sig()
	if moved or sig != last_sig:
		last_sig = sig
		queue_redraw()
		if glyphs != null:
			glyphs.queue_redraw()

# The lights of what lights here, eased: whether any moved.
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

# What the scene draws from, as one string.
func _sig() -> String:
	match KIND:
		'entry':
			var q: bool = _st('tech_status_researching').get('shown', false)
			var parts := [q, _st('name').get('text', ''), _st('year').get('text', ''), _st('difficulty').get('text', ''),
				_st('progress').get('value', 0.0), _st(ENTRY_BGS[0]).get('shown', false), _st(ENTRY_BGS[1]).get('shown', false),
				_st(ENTRY_BGS[2]).get('shown', false), _st(ENTRY_BGS[3]).get('shown', false), _held()]
			# A card on the queue breathes.
			if q:
				parts.append(Time.get_ticks_msec() / 40)
			return str(parts)
		'skill':
			return str([_st('skill').get('text', ''), _st('tech_skill_indicator').get('frame', 0), Engine.get_meta('bi_tech_cell_w', 0.0)])
		'queue':
			return str([_st('name').get('text', ''), _st('level').get('text', ''), _st('data').get('text', ''),
				_st('progress').get('value', 0.0), _st(QUEUE_BGS[0]).get('shown', false), _st(QUEUE_BGS[1]).get('shown', false),
				_st(QUEUE_BGS[2]).get('shown', false), row_w, _held()])
		'detail':
			return str([_st('name').get('text', ''), _st('name_expl').get('text', ''), _st('desc').get('text', ''), desc_top,
				_st('start').get('text', ''), _st('start').get('disabled', false), _st('tech_status_finnished').get('shown', false),
				_st('tech_status_researching').get('shown', false), _st('difficulty').get('text', ''), _st('year').get('text', ''),
				_st('effects').get('value', 0.0), _st('effects').get('scrolls', false), _held()])
		'home':
			return str([size, _held()])
		'bar':
			return str([_st('openhoi_tech_folder').get('text', ''), size, _held()])
		'page':
			return str([sweep, open, scroll, bounds, _st('leader_ship_label').get('text', ''),
				_st('current_research_label').get('text', ''), _st('automation_setting').get('text', ''),
				_home_up(), _st('tech_details').get('shown', false), skill_heads.size(),
				_st('current_research').get('value', 0.0), _st('current_research').get('scrolls', false), _held(), last_view])
	return str(Time.get_ticks_msec())

# Which of what lights here is held down.
func _held() -> int:
	var held := 0
	for i in range(lit_names.size()):
		if _st(lit_names[i]).get('held', false):
			held += 1 << (i % 30)
	return held

# ---------------------------------------------------------------------------------------------------------------------
# The page's columns, and what it says to the windows beside it.

func _cols() -> Array:
	var right: float = get_viewport_rect().size.x - RIGHT_ROOM - window.global_position.x
	var ax := M
	var cx: float = right - M - CW
	var aw: float = cx - GAP - ax
	var foot: float = _height() - 17.0
	return [ax, aw, cx, right, foot]

func _main_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[0], TOP, c[1], c[4] - LOW_H - GAP - TOP)

func _low_rect() -> Rect2:
	var c := _cols()
	return Rect2(c[0], c[4] - LOW_H, c[1], LOW_H)

func _publish(up: bool):
	if not up:
		for k in ['bi_tech_main', 'bi_tech_opener']:
			if Engine.has_meta(k):
				Engine.remove_meta(k)
		return
	var c := _cols()
	var g := get_global_transform()
	var main := _main_rect()
	Engine.set_meta('bi_tech_main', Rect2(g * main.position, main.size))
	Engine.set_meta('bi_tech_low', _low_rect().size)
	Engine.set_meta('bi_tech_opener', Rect2(g * Vector2(c[2] + 12.0, TOP + BAR_Y + 3.0 * SLIDER_ROW + 28.0), Vector2(CW - 24.0, 30)))

func _follow_page():
	var b = el.get('open')
	if b == null:
		return
	var host: Control = b.get_parent()
	if not Engine.has_meta('bi_tech_opener'):
		modulate.a = 0.0
		host.visible = false
		return
	host.visible = true
	modulate.a = min(1.0, modulate.a + get_process_delta_time() * 6.0)
	var r: Rect2 = Engine.get_meta('bi_tech_opener')
	_put(b, get_global_transform().affine_inverse() * r.position, r.size)
	queue_redraw()

# ---------------------------------------------------------------------------------------------------------------------
# The tree: the folder's picture and its cards on a canvas, enlarged to the view's width, dragged and scrolled.

func _follow_tree(delta: float):
	if view_node == null:
		return
	var home_up: bool = _home_up()
	var to := 0.0 if home_up else 1.0
	open = to if abs(to - open) < 0.002 else open + (to - open) * min(1.0, delta * 9.0)
	var folder := ''
	for f in FOLDERS:
		var e = el.get('bg_tech_' + f)
		if e != null and e.visible:
			folder = f
			break
	if folder != shown_folder:
		# Another folder: back at its top; straight from the queue, it fades in.
		if shown_folder != '' and open > 0.98:
			change = 0.0
		shown_folder = folder
		scroll = Vector2.ZERO
		scroll_aim = Vector2.ZERO
		counted = -1
	change = min(1.0, change + delta / 0.22)
	var tt = el.get('tech_tree')
	if tt != null and tt.get_child_count() != counted:
		counted = tt.get_child_count()
		_measure()
	view_node.visible = open > 0.01
	view_node.modulate.a = open * (0.25 + 0.75 * change)
	_place_canvas()

# What the folder covers on the canvas: its picture and its cards.
func _measure():
	var inv: Transform2D = canvas.get_global_transform().affine_inverse()
	var r := Rect2()
	var first := true
	var parts := []
	var pic = el.get('bg_tech_' + shown_folder)
	if pic != null:
		parts.append(pic)
	var tt = el.get('tech_tree')
	if tt != null:
		for child in tt.get_children():
			if child is Control and child.visible:
				parts.append(child)
	for p in parts:
		var t: Transform2D = inv * p.get_global_transform()
		var pr := Rect2(t.origin, p.size * t.get_scale())
		if p != pic:
			pr = Rect2(t.origin + CARD.position, CARD.size)
		r = pr if first else r.merge(pr)
		first = false
	bounds = r
	var vs := view_node.size
	if bounds.size.x > 0.0:
		tree_k = clamp((vs.x - 2.0 * PAD) / bounds.size.x, LEAST_K, MOST_K)

func _room() -> Vector2:
	var vs := view_node.size
	return Vector2(max(0.0, bounds.size.x * tree_k + 2.0 * PAD - vs.x), max(0.0, bounds.size.y * tree_k + 2.0 * PAD - vs.y))

func _place_canvas():
	var room := _room()
	scroll_aim = scroll_aim.clamp(Vector2.ZERO, room)
	if scroll.distance_to(scroll_aim) < 0.5:
		scroll = scroll_aim
	else:
		scroll = scroll.lerp(scroll_aim, minf(1.0, get_process_delta_time() * 14.0))
	scroll = scroll.clamp(Vector2.ZERO, room)
	var vs := view_node.size
	var lead := Vector2(PAD, PAD)
	if room.x <= 0.0:
		lead.x = (vs.x - bounds.size.x * tree_k) / 2.0
	var z: float = lerp(0.86, 1.0, 1.0 - pow(1.0 - open, 3.0)) * lerp(0.97, 1.0, change)
	var c := vs / 2.0
	canvas.scale = Vector2.ONE * tree_k * z
	canvas.position = c + (lead - bounds.position * tree_k - scroll - c) * z

func _on_top() -> bool:
	var hovered: Control = get_viewport().gui_get_hovered_control()
	return hovered == null or view_node.is_ancestor_of(hovered) or hovered == view_node or hovered == plates.get('Page')

func _input(event):
	if KIND == 'detail':
		_detail_input(event)
		return
	if KIND != 'page' or view_node == null or not is_visible_in_tree() or open < 0.98:
		return
	var inv: Transform2D = view_node.get_global_transform_with_canvas().affine_inverse()
	if event is InputEventMouseButton:
		var inside: bool = Rect2(Vector2.ZERO, view_node.size).has_point(inv * event.position) and _on_top()
		if (event.button_index == MOUSE_BUTTON_WHEEL_UP or event.button_index == MOUSE_BUTTON_WHEEL_DOWN) and event.pressed and inside:
			var step := -WHEEL if event.button_index == MOUSE_BUTTON_WHEEL_UP else WHEEL
			if event.shift_pressed:
				scroll_aim.x += step
			else:
				scroll_aim.y += step
			get_viewport().set_input_as_handled()
		elif event.button_index == MOUSE_BUTTON_LEFT or event.button_index == MOUSE_BUTTON_RIGHT or event.button_index == MOUSE_BUTTON_MIDDLE:
			# The left button is the cards' own - a press, a double press - until the mouse moves with it held.
			left_down = event.pressed and inside
			drag_from = event.position
			drag_last = event.position
			if not event.pressed:
				dragging = false
			elif inside and event.button_index != MOUSE_BUTTON_LEFT:
				dragging = true
				get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and left_down:
		if not dragging:
			if event.position.distance_to(drag_from) < DEAD:
				return
			dragging = true
			_cancel_holds(canvas)
		var moved: Vector2 = event.position - drag_last
		drag_last = event.position
		scroll -= moved / view_node.get_global_transform_with_canvas().get_scale()
		scroll_aim = scroll
		get_viewport().set_input_as_handled()

func _cancel_holds(n: Node):
	for child in n.get_children():
		if child.has_method('CancelHold'):
			child.CancelHold()
		_cancel_holds(child)

# ---------------------------------------------------------------------------------------------------------------------
# The skills: grouped as BlackICE's band groups them, each group in columns of five under its name.

func _follow_skills():
	var cats = el.get('tech_categories')
	if cats == null or cats.get_child_count() == skills_counted:
		return
	skills_counted = cats.get_child_count()
	_lay_skills()

func _lay_skills():
	var cats = el.get('tech_categories')
	if cats == null:
		return
	var low := _low_rect()
	var heads := []
	for n in SKILL_LABELS:
		var lab = cats.get_node_or_null(n)
		if lab != null:
			lab.visible = false
			heads.append([lab.position.x, n])
	if heads.is_empty():
		return
	var groups := []
	for h in heads:
		groups.append([])
	for child in cats.get_children():
		if not (child is Control) or String(child.name).begins_with('label_'):
			continue
		if not child.has_meta('bi_at'):
			child.set_meta('bi_at', child.position)
		var at: Vector2 = child.get_meta('bi_at')
		var g := 0
		for i in range(heads.size()):
			if heads[i][0] <= at.x + 24.0:
				g = i
		groups[g].append(child)
	var cols := 0
	for g in groups:
		g.sort_custom(func(a, b):
			var pa: Vector2 = a.get_meta('bi_at')
			var pb: Vector2 = b.get_meta('bi_at')
			return pa.x < pb.x or (pa.x == pb.x and pa.y < pb.y))
		cols += int(ceil(g.size() / float(SKILL_ROWS)))
	var room: float = low.size.x - 24.0 - 14.0 * (groups.size() - 1)
	var cell: float = clamp(room / max(cols, 1), 64.0, 120.0)
	Engine.set_meta('bi_tech_cell_w', cell)
	skill_heads = []
	var x := 0.0
	for i in range(groups.size()):
		var g: Array = groups[i]
		if g.is_empty():
			continue
		skill_heads.append([x, String(heads[i][1]).trim_prefix('label_')])
		for j in range(g.size()):
			g[j].position = Vector2(x + (j / SKILL_ROWS) * cell, 22.0 + (j % SKILL_ROWS) * SKILL_CELL_H)
		x += int(ceil(g.size() / float(SKILL_ROWS))) * cell + 14.0

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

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
		'entry': _lay_entry()
		'skill': _lay_skill()
		'detail': _lay_detail()
		'queue': _lay_queue()
		'home': _lay_home()
		'bar': _lay_bar()

func _lay_page():
	var c := _cols()
	var ax: float = c[0]
	var aw: float = c[1]
	var cx: float = c[2]
	var right: float = c[3]
	_lay_plate('Page', Rect2(-EDGE, -4.0, right + EDGE, _height() + 4.0 + EDGE))
	# Tooltips of this page and what is docked in it to its right, over the blurred map, level with what is hovered.
	set_meta('openhoi_tips_at', right + 34.0)
	# The header: the automation's slot and the close key at the right.
	var close_at := Vector2(right - M - 34.0, 20.0)
	_put(el.get('close_button'), close_at, Vector2(34, 34))
	_put(el.get('mode_arrow_right'), Vector2(close_at.x - 44.0, 25.0), Vector2(24, 24))
	_put(el.get('mode_arrow_left'), Vector2(close_at.x - 214.0, 25.0), Vector2(24, 24))
	_put(el.get('automation_setting'), Vector2(close_at.x - 186.0, 30.0))
	# 02 The tree's view, inside its well under the head; the folders' pictures with their headings made bold.
	var main := _main_rect()
	var heads = load(window.ModFile('interface/openhoi/scenes/common/tech_heads.gdshader'))
	for f in FOLDERS:
		var pic = el.get('bg_tech_' + f)
		if pic != null and pic.material == null:
			var m := ShaderMaterial.new()
			m.shader = heads
			pic.material = m
			for child in pic.get_children():
				if child is CanvasItem:
					child.use_parent_material = true
	if view_node != null:
		view_node.position = main.position + Vector2(8.0, 42.0)
		view_node.size = main.size - Vector2(16.0, 50.0)
		counted = -1
	# 04 The skills, or the chosen technology in their place.
	var low := _low_rect()
	_put(el.get('tech_categories'), low.position + Vector2(12.0, 44.0))
	_put(el.get('tech_details'), low.position)
	skills_counted = -1
	# 03 Leadership: the four sliders, each with its sign at its left.
	var place = get_node_or_null('leadership_slider_start')
	if place != null:
		place.position = Vector2.ZERO
		var i := 0
		for child in place.get_children():
			if child is Control:
				child.position = Vector2(cx + 12.0 + 44.0, TOP + BAR_Y + i * SLIDER_ROW)
				i += 1
	for i in range(LEAD_ICONS.size()):
		_fit_in(el.get(LEAD_ICONS[i]), Rect2(cx + 14.0, TOP + BAR_Y + i * SLIDER_ROW - 26.0, 34, 34))
	# 05 The research queue.
	var ry := TOP + LEAD_H + GAP
	var foot: float = c[4]
	var list = el.get('current_research')
	if list != null:
		_put(list, Vector2(cx + 12.0, ry + 76.0))
		list.Resize(Vector2(CW - 24.0 - 10.0, foot - 12.0 - (ry + 76.0)))

func _lay_entry():
	var r := CARD
	for n in ENTRY_BGS:
		_put(el.get(n), r.position, r.size)
	_put(el.get('icon_finish_type'), Vector2(r.position.x + 10.0, r.position.y + 19.0), Vector2(14, 14))
	# The category pictures stand 18 across and 16 down in their entries.
	_put(el.get('input_box'), Vector2(r.position.x + 28.0 - 18.0, r.position.y + 15.0 - 16.0))

func _lay_skill():
	_fit_in(el.get('tech_cat_icon'), Rect2(0, 2, 26, 26))

func _lay_detail():
	var w := _detail_size().x
	var h := _detail_size().y
	_put(el.get('close'), Vector2(w - 12.0 - 30.0, 6.0), Vector2(30, 24))
	var y0 := 46.0
	var y1 := h - 10.0
	# The photo, its own frame cut off by a clip a little inside it, in the tones of an old print.
	var ph = el.get('photo')
	var clip = get_node_or_null('PhotoClip')
	if ph != null and clip != null:
		clip.position = Vector2.ZERO
		clip.size = _detail_size()
		_fit_in(ph, Rect2(16, y0 + 4.0, 176, y1 - y0 - 8.0))
		var pr := _rect_of(ph)
		var inset: float = 4.0 * pr.size.x / max(ph.size.x, 1.0)
		clip.position = pr.position + Vector2(inset, inset)
		clip.size = pr.size - Vector2(inset, inset) * 2.0
		_fit_in(ph, Rect2(16, y0 + 4.0, 176, y1 - y0 - 8.0))
		if ph.material == null:
			var m := ShaderMaterial.new()
			m.shader = load(window.ModFile('interface/openhoi/scenes/common/hud_print.gdshader'))
			ph.material = m
			# The picture itself is drawn by a child of the icon.
			for child in ph.get_children():
				if child is CanvasItem:
					child.use_parent_material = true
	var rx := w - 12.0 - 250.0
	_put(el.get('icon_finish_type'), Vector2(rx + 8.0, y0 + 10.0), Vector2(26, 26))
	# The category pictures stand 18 across and 16 down in their entries.
	_put(el.get('input_box'), Vector2(rx + 118.0 - 18.0, y0 + 52.0 - 16.0))
	_put(el.get('start'), Vector2(rx + 20.0, y0 + 84.0), Vector2(210, 38))
	var m := _detail_middle()
	var fx: float = m[1]
	var fw: float = m[2]
	var list = el.get('effects')
	if list != null:
		list.scale = Vector2(1.15, 1.15)
		_put(list, Vector2(fx + 10.0, y0 + 26.0))
		list.Resize(Vector2((fw - 26.0) / 1.15, (y1 - y0 - 34.0) / 1.15))

func _detail_size() -> Vector2:
	return Engine.get_meta('bi_tech_low', Vector2(1000, LOW_H))

# The middle of the chosen technology: the description's well, and what its level does.
func _detail_middle() -> Array:
	var w := _detail_size().x
	var mx0 := 16.0 + 176.0 + 14.0
	var mx1 := w - 12.0 - 250.0 - 14.0
	var mw: float = mx1 - mx0 - 12.0
	var dw: float = floor(mw * 0.54)
	return [mx0, mx0 + dw + 12.0, mw - dw, dw]

func _lay_queue():
	row_w = _list_width()
	var w := row_w
	for n in QUEUE_BGS:
		_put(el.get(n), Vector2.ZERO, Vector2(w, 58))
	for i in range(QPRIO.size()):
		_put(el.get(QPRIO[i]), Vector2(w - 8.0 - 24.0 - 6.0 - (4 - i) * 23.0, 30), Vector2(21, 21))
	_put(el.get('cancel'), Vector2(w - 8.0 - 24.0, 30), Vector2(24, 21))

# The home: six columns of tiles under the groups' names, filling the tree's well.
func _home_tiles() -> Dictionary:
	var out := {}
	var cols := GROUPS.size()
	var gap := 12.0
	var tw: float = (size.x - 24.0 - gap * (cols - 1)) / cols
	var most := 0
	for g in GROUPS:
		most = max(most, g[1].size())
	var th: float = clamp((size.y - 86.0 - 8.0 * (most - 1)) / most, 34.0, 66.0)
	for i in range(cols):
		var fs: Array = GROUPS[i][1]
		for j in range(fs.size()):
			out[fs[j] + '_folder'] = Rect2(12.0 + i * (tw + gap), 72.0 + j * (th + 8.0), tw, th)
	return out

func _lay_home():
	var tiles := _home_tiles()
	for f in tiles:
		_put(el.get('openhoi_techhome_' + f), tiles[f].position, tiles[f].size)

func _lay_bar():
	# Level with the section's red mark and index beside it.
	_put(el.get('openhoi_tech_back'), Vector2(38, 4), Vector2(150, 26))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'page': _draw_page()
		'entry': _draw_entry()
		'skill': _draw_skill()
		'detail': _draw_detail()
		'queue': _draw_queue()
		'home': _draw_home()
		'bar': _draw_bar()
		'opener': _draw_opener()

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
	var c := _cols()
	var ax: float = c[0]
	var aw: float = c[1]
	var cx: float = c[2]
	var foot: float = c[4]
	# The header.
	var title: String = _txt('headline_tech').to_upper()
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
	# 02 The folders, or the open one's tree: its head is the bar's, beside it.
	var main := _main_rect()
	var home_up: bool = _home_up()
	if home_up:
		var note: String = str(FOLDERS.size()) + ' ' + words['OPENHOI_TECH_FOLDERS'] + '  -  ' + words['OPENHOI_TECH_CHOOSE']
		_section(main, '02', words['OPENHOI_TECH_CATEGORIES'], note, sweep)
	else:
		_section(main, '02', '', '', sweep)
		_legend(Vector2(main.end.x - 12.0, main.position.y + 22.0))
		draw_rect(Rect2(view_node.position, view_node.size), Color(0, 0, 0, 0.28 * open))
		_tree_rails()
	# 04 The skills, or the chosen technology.
	var low := _low_rect()
	if _st('tech_details').get('shown', false):
		_section(low, '04', '', '', sweep)
	else:
		_section(low, '04', words['OPENHOI_TECH_SKILLS'], words['OPENHOI_TECH_PICK'], sweep)
		var cats = el.get('tech_categories')
		if cats != null:
			var o: Vector2 = _rect_of(cats).position
			for h in skill_heads:
				var word: String = words.get('OPENHOI_TECH_S_' + String(h[1]).to_upper(), String(h[1])).to_upper()
				_text(mono, word, o + Vector2(h[0], 10.0), 10, DIM, 2.5)
				draw_line(o + Vector2(h[0], 15.0), o + Vector2(h[0] + 22.0, 15.0), Color(RED, 0.8), 1.0)
	# 03 Leadership.
	var lead := Rect2(cx, TOP, CW, LEAD_H)
	_section(lead, '03', words['OPENHOI_TECH_LEADERSHIP'], '', sweep)
	var raw: String = _st('leader_ship_label').get('text', '')
	var parts := raw.split(':', true, 1)
	if parts.size() == 2:
		var label: String = _plain(parts[0]).to_upper()
		_text(mono, label, Vector2(cx + 14.0, TOP + 62.0), 10, DIM, 1.5)
		var fig := _plain(parts[1])
		_text(mono, fig, Vector2(cx + CW - 14.0, TOP + 64.0), 18, MID, 0.5, 2)
	draw_line(Vector2(cx + 12.0, TOP + 72.0), Vector2(cx + CW - 12.0, TOP + 72.0), Color(1, 1, 1, 0.05), 1.0)
	# 05 Research: how many projects of how many the research can carry, the queue under it.
	var ry := TOP + LEAD_H + GAP
	var res := Rect2(cx, ry, CW, foot - ry)
	_section(res, '05', words['OPENHOI_TECH_RESEARCH'], '', sweep)
	# BlackICE's research efficiency, docked by the engine in its node at the heading's right.
	var bice = get_node_or_null('BiceResearch')
	if bice != null:
		bice.position = Vector2(cx + CW - 12.0 - 190.0, ry + 6.0)
		bice.size = Vector2(190.0, 26.0)
	var proj: String = _st('current_research_label').get('text', '')
	_recess(Rect2(cx + 12.0, ry + 44.0, CW - 24.0, 26.0), 5.0, 0.7)
	_rich(mono, proj, Vector2(cx + 22.0, ry + 62.0), 12, REST, 0.3)
	_rail('current_research')
	# Glyphs drawn once unseen, so that the cards' first drawing makes none.
	if text_msdf != null and laid < 3:
		draw_string(text_msdf, Vector2(-500, -500), 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789:/()-.', HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1, 1, 1, 0))
		draw_string(mono_msdf, Vector2(-500, -500), '0123456789/()IVX ', HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1, 1, 1, 0))

# The cards' colours, said once in the tree's head.
func _legend(at: Vector2):
	var x := at.x
	for item in [[words['OPENHOI_TECH_LOCKED'], Color(0.36, 0.36, 0.4)], [words['OPENHOI_TECH_DONE'], GOOD],
			[words['OPENHOI_TECH_QUEUED'], LIT], [words['OPENHOI_TECH_OPEN'], MID]]:
		var word: String = String(item[0]).to_upper()
		_text(mono, word, Vector2(x, at.y), 9, REST, 1.5, 2)
		x -= _width(mono, word, 9, 1.5) + 8.0
		draw_rect(Rect2(x - 3.0, at.y - 9.0, 3.0, 11.0), item[1])
		x -= 20.0

# Where the tree is scrolled, as rails at the view's right and foot.
func _tree_rails():
	if view_node == null or bounds.size.x <= 0.0:
		return
	var room := _room()
	var vr := Rect2(view_node.position, view_node.size)
	var a := 0.8 * open
	if room.y > 0.0:
		var h: float = vr.size.y * vr.size.y / (vr.size.y + room.y)
		var y: float = vr.position.y + (vr.size.y - h) * scroll.y / room.y
		draw_rect(Rect2(vr.end.x - 4.0, vr.position.y, 3.0, vr.size.y), Color(0, 0, 0, 0.5 * a))
		draw_rect(Rect2(vr.end.x - 4.0, y, 3.0, h), Color(0.5, 0.5, 0.54, a))
		draw_rect(Rect2(vr.end.x - 4.0, y, 3.0, 2.0), Color(LIT, a))
	if room.x > 0.0:
		var w: float = vr.size.x * vr.size.x / (vr.size.x + room.x)
		var x: float = vr.position.x + (vr.size.x - w) * scroll.x / room.x
		draw_rect(Rect2(vr.position.x, vr.end.y - 4.0, vr.size.x, 3.0), Color(0, 0, 0, 0.5 * a))
		draw_rect(Rect2(x, vr.end.y - 4.0, w, 3.0), Color(0.5, 0.5, 0.54, a))

# ---------------------------------------------------------------------------------------------------------------------
# A card of the tree.

func _draw_entry():
	var shown := ''
	for n in ENTRY_BGS:
		if _st(n).get('shown', false):
			shown = n
			break
	if shown == '':
		return
	var state := 'open'
	if shown == 'bg_finnished':
		state = 'done'
	elif shown == 'bg_cant':
		state = 'cant'
	var queued: bool = _st('tech_status_researching').get('shown', false)
	var t: float = light.get(shown, 0.0)
	var held: bool = _st(shown).get('held', false)
	var lift := 1.2 * t - (0.8 if held else 0.0)
	var r := Rect2(CARD.position.x, CARD.position.y - lift, CARD.size.x, CARD.size.y)
	var base := Color(0.11, 0.112, 0.124, 0.98)
	var edge := MID
	var name_c := WHITE
	if state == 'done':
		base = Color(0.06, 0.082, 0.066, 0.97)
		edge = Color(GOOD, 0.85)
		name_c = Color(0.78, 0.84, 0.78)
	elif state == 'cant':
		base = Color(0.032, 0.032, 0.038, 0.95)
		edge = Color(0.3, 0.3, 0.34)
		name_c = Color(0.5, 0.5, 0.54)
	if queued:
		edge = LIT
	# Its shadow, its plate, a hairline of light on its top, its edge at the left.
	draw_colored_polygon(_cut(Rect2(r.position + Vector2(0, 2.0 + lift), r.size), 7.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut(r, 7.0), base.lerp(Color(0.17, 0.1, 0.09, 0.98), 0.7 * t))
	var rim := _cut(r, 7.0)
	rim.append(r.position)
	draw_polyline(rim, Color(1, 1, 1, 0.05 + 0.12 * t) if state != 'open' and not queued else Color(edge, 0.22 + 0.4 * t), 1.0)
	draw_rect(Rect2(r.position.x, r.position.y, r.size.x - 7.0, 1.0), Color(1, 1, 1, 0.07 + 0.08 * t))
	draw_rect(Rect2(r.position.x, r.position.y, 3.0, r.size.y), edge)
	if state == 'open' or queued:
		for j in range(6):
			draw_rect(Rect2(r.position.x + 3.0 + j * 5.0, r.position.y + 1.0, 5.0, r.size.y - 2.0), Color(edge, 0.05 * (1.0 - j / 6.0)))
	# Its name, and the level worked towards of how many at the right.
	var raw_name: String = _txt('name')
	var name := raw_name
	var level := ''
	var cut := raw_name.rfind(': ')
	if cut > 0:
		var tail := raw_name.substr(cut + 2)
		if tail.find('/') >= 0 or tail.begins_with('('):
			name = raw_name.substr(0, cut)
			level = tail.replace(' ', '')
	var room := r.size.x - 14.0
	if level != '':
		var lw := _width(mono_msdf, level, 10, 0.5)
		room -= lw + 10.0
		_text(mono_msdf, level, Vector2(r.end.x - 7.0, r.position.y + 13.0), 10, MID if state == 'open' else DIM, 0.5, 2)
	var px := _fit(text_msdf, name, room, 14, 11)
	_text(text_msdf, _clip(text_msdf, name, room, px), Vector2(r.position.x + 9.0, r.position.y + 14.0), px, name_c)
	# Its difficulty and the year its level is due, at the right of the second line; a tick once researched, a padlock
	# while it may not be.
	var by := r.position.y + 30.0
	var year: String = _txt('year')
	var diff_raw: String = _st('difficulty').get('text', '')
	var diff := _plain(diff_raw)
	var x := r.end.x - 7.0
	if state == 'done' and year == '':
		var k := Vector2(r.end.x - 16.0, by - 5.0)
		draw_polyline(PackedVector2Array([k + Vector2(-5, 0), k + Vector2(-1.5, 3.5), k + Vector2(5, -4)]), GOOD, 2.0)
		x -= 22.0
	if year != '':
		_text(mono_msdf, year, Vector2(x, by), 12, WHITE if state == 'open' else DIM, 0.5, 2)
		x -= _width(mono_msdf, year, 12, 0.5) + 8.0
	if diff != '':
		_text(mono_msdf, diff, Vector2(x, by), 12, _tone(diff_raw, REST) if state != 'cant' else DIM, 0.5, 2)
		x -= _width(mono_msdf, diff, 12, 0.5) + 7.0
	if state == 'cant':
		var p := Vector2(x - 5.0, by - 8.0)
		draw_rect(Rect2(p + Vector2(-4.5, 0), Vector2(9, 7)), Color(0.55, 0.55, 0.6))
		draw_arc(p, 3.2, PI, TAU, 8, Color(0.55, 0.55, 0.6), 1.5)
	# How many of its levels it has: a fine line along its foot, never a colour that reads as progress made today.
	var v: float = _st('progress').get('value', 0.0)
	if v > 0.0:
		var bar := Rect2(r.position.x + 3.0, r.end.y - 3.0, r.size.x - 12.0, 2.0)
		draw_rect(bar, Color(0, 0, 0, 0.55))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * v, bar.size.y)), Color(REST, 0.6))
	if queued:
		var pulse := 0.55 + 0.45 * sin(Time.get_ticks_msec() / 260.0)
		draw_rect(Rect2(r.position.x - 1.0, r.position.y, 5.0, r.size.y), Color(LIT, 0.35 * pulse))

# ---------------------------------------------------------------------------------------------------------------------
# A theory or practical: its sign, how much the country has, a bar of twenty steps.

func _draw_skill():
	var w: float = Engine.get_meta('bi_tech_cell_w', 84.0)
	var raw: String = _st('skill').get('text', '')
	var fig := _plain(raw)
	var none := fig == '' or fig == '-'
	_text(mono, fig, Vector2(31, 15), 13, DIM if none else _tone(raw, WHITE), 0.5)
	var f: int = int(_st('tech_skill_indicator').get('frame', 1)) - 1
	var room: float = max(w - 31.0 - 10.0, 20.0)
	var steps := 10
	var seg: float = room / steps
	for i in range(steps):
		var on: bool = f >= (i + 1) * 2 or (f == i * 2 + 1)
		var a := 0.9 if f >= (i + 1) * 2 else (0.45 if on else 0.0)
		draw_rect(Rect2(31.0 + i * seg, 21.0, seg - 2.0, 4.0), Color(0, 0, 0, 0.55))
		if a > 0.0:
			draw_rect(Rect2(31.0 + i * seg, 21.0, seg - 2.0, 4.0), Color(REST, a))

# ---------------------------------------------------------------------------------------------------------------------
# The chosen technology, in the skills' place.

func _draw_detail():
	var w := _detail_size().x
	var h := _detail_size().y
	var y0 := 46.0
	var y1 := h - 10.0
	# Its head: the level's own name, the technology's under it at the right, the close key.
	var title: String = _txt('name').to_upper()
	var expl: String = _txt('name_expl')
	var ew := _width(mono, expl, 10, 1.0)
	var room: float = w - 36.0 - 60.0 - ew - 20.0
	_text(stencil, _clip(stencil, title, room, 22), Vector2(36, 26), _fit(stencil, title, room, 22, 14, 1.5), WHITE, 1.5)
	_text(mono, expl, Vector2(w - 60.0, 22), 10, DIM, 1.0, 2)
	var cr := _r('close')
	if cr.size.x > 0.0:
		var t: float = light.get('close', 0.0)
		_key(cr, '', t, false, _st('close').get('held', false))
		var cc := cr.get_center() - Vector2(0, 1.5 * t)
		var xc := REST.lerp(WHITE, t)
		draw_line(cc + Vector2(-5, -5), cc + Vector2(5, 5), xc, 2.0)
		draw_line(cc + Vector2(-5, 5), cc + Vector2(5, -5), xc, 2.0)
	var line_y := 34.0
	draw_line(Vector2(10, line_y), Vector2(w - 10.0, line_y), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(10, line_y), Vector2(66, line_y), RED, 1.0)
	# Its picture in a frame.
	var pf := Rect2(12, y0, 184, y1 - y0)
	_recess(pf, 7.0, 0.95)
	draw_rect(pf.grow(-3.0), Color(1, 1, 1, 0.05), false, 1.0)
	# Its description, in a dark well that scrolls with the wheel.
	var m := _detail_middle()
	var dx: float = m[0]
	var dw: float = m[3]
	desc_rect = Rect2(dx, y0, dw, y1 - y0)
	_recess(desc_rect, 7.0, 0.95)
	_text(mono, words['OPENHOI_TECH_DESCRIPTION'].to_upper(), Vector2(dx + 10.0, y0 + 16.0), 9, DIM, 2.0)
	var raw: String = _plain(_st('desc').get('text', ''))
	if raw != desc_raw:
		desc_raw = raw
		desc_lines = _wrap(text_font, raw, dw - 30.0, 14)
		desc_top = 0
	var lh := 19.0
	var fits: int = int((desc_rect.size.y - 30.0) / lh)
	desc_top = clamp(desc_top, 0, max(0, desc_lines.size() - fits))
	for i in range(fits):
		var j := desc_top + i
		if j >= desc_lines.size():
			break
		_text(text_font, desc_lines[j], Vector2(dx + 10.0, y0 + 38.0 + i * lh), 14, REST)
	if desc_lines.size() > fits:
		var rail := Rect2(desc_rect.end.x - 8.0, y0 + 24.0, 3.0, desc_rect.size.y - 32.0)
		draw_rect(rail, Color(0, 0, 0, 0.5))
		var share := float(fits) / desc_lines.size()
		var top_share: float = float(desc_top) / max(1, desc_lines.size() - fits)
		var hh: float = max(rail.size.y * share, 14.0)
		draw_rect(Rect2(rail.position.x, rail.position.y + (rail.size.y - hh) * top_share, 3.0, hh), Color(0.5, 0.5, 0.54, 0.8))
	# What its level does.
	var fx: float = m[1]
	var fw: float = m[2]
	var fr := Rect2(fx, y0, fw, y1 - y0)
	_recess(fr, 7.0, 0.95)
	_text(mono, words['OPENHOI_TECH_EFFECTS'].to_upper(), Vector2(fx + 10.0, y0 + 16.0), 9, DIM, 2.0)
	_rail('effects')
	# The figures, Start research, and where it stands.
	var rx := w - 12.0 - 250.0
	var stats := Rect2(rx, y0, 250, 44)
	_tile(stats)
	var diff_raw: String = _st('difficulty').get('text', '')
	var diff := _plain(diff_raw)
	var year: String = _txt('year')
	_text(mono, words['OPENHOI_TECH_DIFFICULTY'].to_upper(), Vector2(rx + 46.0, y0 + 15.0), 8, DIM, 1.5)
	_text(mono, diff if diff != '' else '-', Vector2(rx + 46.0, y0 + 37.0), 18, _tone(diff_raw, WHITE), 0.5)
	_text(mono, words['OPENHOI_TECH_YEAR'].to_upper(), Vector2(rx + 150.0, y0 + 15.0), 8, DIM, 1.5)
	_text(mono, year if year != '' else '-', Vector2(rx + 150.0, y0 + 37.0), 18, WHITE, 0.5)
	_text(mono, words['OPENHOI_TECH_HELPED'].to_upper(), Vector2(rx + 4.0, y0 + 68.0), 8, DIM, 1.5)
	var sr := _r('start')
	var ss := _st('start')
	if sr.size.x > 0.0 and ss.get('shown', false):
		var t: float = light.get('start', 0.0)
		var off: bool = ss.get('disabled', false)
		var held: bool = ss.get('held', false)
		var lift := 1.5 * t - (1.0 if held else 0.0)
		var k := Rect2(sr.position.x, sr.position.y - lift, sr.size.x, sr.size.y)
		draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 3.0 + lift), k.size), 8.0), Color(0, 0, 0, 0.4))
		var plate := Color(0.06, 0.06, 0.066, 0.9) if off else RED.darkened(0.25).lerp(LIT, 0.35 * t)
		draw_colored_polygon(_cut(k, 8.0), plate)
		draw_rect(Rect2(k.position, Vector2(k.size.x - 8.0, 1.0)), Color(1, 1, 1, 0.18 if not off else 0.05))
		var word: String = _plain(ss.get('text', '')).to_upper()
		var wpx := _fit(stencil, word, k.size.x - 24.0, 19, 12, 1.5)
		_text(stencil, word, Vector2(k.get_center().x, k.get_center().y + wpx * 0.36), wpx, OFF if off else WHITE, 1.5, 1)
	var status: String = words['OPENHOI_TECH_NOT_QUEUED']
	var sc := DIM
	if _st('tech_status_finnished').get('shown', false):
		status = words['OPENHOI_TECH_DONE']
		sc = GOOD
	elif _st('tech_status_researching').get('shown', false):
		status = words['OPENHOI_TECH_QUEUED']
		sc = LIT
	var sy := y0 + 150.0
	_text(mono, status.to_upper(), Vector2(rx + 125.0, sy), 11, sc, 2.5, 1)
	var sw := _width(mono, status.to_upper(), 11, 2.5)
	draw_rect(Rect2(rx + 125.0 - sw / 2.0 - 14.0, sy - 9.0, 6.0, 6.0), sc)

func _detail_input(event):
	if not is_visible_in_tree() or not (event is InputEventMouseButton) or not event.pressed:
		return
	if event.button_index != MOUSE_BUTTON_WHEEL_UP and event.button_index != MOUSE_BUTTON_WHEEL_DOWN:
		return
	var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * event.position
	if not desc_rect.has_point(at):
		return
	desc_top += -1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1
	get_viewport().set_input_as_handled()

# ---------------------------------------------------------------------------------------------------------------------
# A line of the research queue.

func _draw_queue():
	var w := row_w
	var row := Rect2(0, 0, w, 58)
	var shown := ''
	for n in QUEUE_BGS:
		if _st(n).get('shown', false):
			shown = n
	var t: float = light.get(shown, 0.0) if shown != '' else 0.0
	var any := t
	for n in QPRIO + ['cancel']:
		any = max(any, light.get(n, 0.0))
	_strip(row, any * 0.6)
	# How the research reaches it, as the row's coloured edge: in full, in part, not at all.
	var state := DIM
	if shown == 'bg_current_green':
		state = GOOD
	elif shown == 'bg_current_orange':
		state = MID
	elif shown == 'bg_current_red':
		state = BAD
	draw_rect(Rect2(0, 4, 3, 50), state)
	for j in range(5):
		draw_rect(Rect2(3.0 + j * 5.0, 4, 5, 50), Color(state, 0.03 * (1.0 - j / 5.0)))
	# The name, the level being worked on at the right.
	var level: String = _txt('level')
	var lr := Rect2(w - 8.0 - 46.0, 6, 46, 20)
	_recess(lr, 5.0, 0.7)
	_text(mono, level, Vector2(lr.get_center().x, lr.position.y + 15.0), _fit(mono, level, 40.0, 12, 8, 0.5), MID, 0.5, 1)
	var name: String = _txt('name')
	var nw: float = w - 12.0 - 60.0
	_text(text_font, _clip(text_font, name, nw, 16), Vector2(12, 22), 16, WHITE.lerp(Color(1, 0.9, 0.85), t))
	# When it will be done, and how far it has got.
	var date: String = _txt('data')
	_text(mono, _clip(mono, date, w - 140.0, 11), Vector2(12, 43), 11, DIM, 0.5)
	var v: float = _st('progress').get('value', 0.0)
	var bar := Rect2(12, 50, w - 12.0 - 134.0, 3)
	draw_rect(bar, Color(0, 0, 0, 0.6))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * v, bar.size.y)), state.darkened(0.1))
	# To the top, up, down, to the bottom; take it off in red.
	for i in range(QPRIO.size()):
		var n: String = QPRIO[i]
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var tk: float = light.get(n, 0.0)
		var off: bool = _st(n).get('disabled', false)
		_key(r, '', tk, off, _st(n).get('held', false))
		var col := OFF if off else DIM.lerp(WHITE, tk)
		var c := r.get_center() - Vector2(0, 1.5 * tk)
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

# ---------------------------------------------------------------------------------------------------------------------
# The home of the folders: a tile a folder, under its group's name, each with the sign of BlackICE's own folder button.

func _draw_home():
	var tiles := _home_tiles()
	var cols := GROUPS.size()
	for i in range(cols):
		var fs: Array = GROUPS[i][1]
		var first: Rect2 = tiles[fs[0] + '_folder']
		var word: String = words.get(GROUPS[i][0], GROUPS[i][0]).to_upper()
		_text(mono, word, Vector2(first.position.x + 2.0, 60.0), _fit(mono, word, first.size.x, 11, 8, 2.5), REST, 2.5)
		draw_line(Vector2(first.position.x + 2.0, 65.0), Vector2(first.position.x + 30.0, 65.0), RED, 1.0)
	for f in tiles:
		var n: String = 'openhoi_techhome_' + f
		var r: Rect2 = tiles[f]
		var t: float = light.get(n, 0.0)
		var held: bool = _st(n).get('held', false)
		var lift := 2.0 * t - (1.0 if held else 0.0)
		var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
		draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 2.5 + lift), k.size), 8.0), Color(0, 0, 0, 0.42))
		draw_colored_polygon(_cut(k, 8.0), Color(0.092, 0.094, 0.104, 0.97).lerp(Color(0.17, 0.095, 0.085, 0.98), t))
		draw_rect(Rect2(k.position, Vector2(k.size.x - 8.0, 1.0)), Color(1, 1, 1, 0.07 + 0.07 * t))
		draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 8.0, k.end.y), Color(LIT, 0.2 + 0.8 * t), 1.0)
		draw_rect(Rect2(k.position.x, k.position.y, 2.0, k.size.y), Color(LIT, 0.25 + 0.75 * t))
		var label: String = String(words.get('openhoi_techfolder_' + f, f)).to_upper()
		var lx: float = k.position.x + _sign_w(k) + 14.0
		var room: float = k.end.x - 10.0 - lx
		var lines := [label]
		var lpx := _fit(stencil, label, room, 17, 13, 1.0)
		if label.find(' ') < 0:
			lpx = _fit(stencil, label, room, 17, 9, 0.5)
		if _width(stencil, label, lpx, 1.0) > room and label.find(' ') > 0:
			lines = _wrap(stencil, label, room, 15)
			lpx = 15
			for ln in lines:
				lpx = min(lpx, _fit(stencil, ln, room, 15, 10, 1.0))
		var lh := lpx + 3.0
		var ly: float = k.get_center().y - lh * (lines.size() - 1) / 2.0 + lpx * 0.36
		for i in range(lines.size()):
			_text(stencil, lines[i], Vector2(lx, ly + i * lh), lpx, REST.lerp(WHITE, t), 1.0 if lines.size() > 1 or label.find(' ') >= 0 else 0.5)

# The room a tile's sign takes at its left.
func _sign_w(k: Rect2) -> float:
	return clamp(k.size.y * 0.95, 40.0, 60.0)

# The folders' signs: the dark figure of each folder button's picture, lit in the iron's colour by Glyphs' shader.
func glyph_items() -> Array:
	var out := []
	if KIND != 'home':
		return out
	var tiles := _home_tiles()
	for f in tiles:
		var n: String = 'openhoi_techhome_' + f
		var s := _st(n)
		var pic = s.get('picture')
		if pic == null:
			continue
		var frames: int = max(int(s.get('frames', 1)), 1)
		var fw: float = pic.get_width() / float(frames)
		var fh: float = pic.get_height()
		var src := Rect2(fw * 0.12, fh * 0.03, fw * 0.76, fh * 0.6)
		var r: Rect2 = tiles[f]
		var t: float = light.get(n, 0.0)
		var lift := 2.0 * t - (1.0 if s.get('held', false) else 0.0)
		var room := Rect2(r.position.x + 10.0, r.position.y - lift + 8.0, _sign_w(r), r.size.y - 16.0)
		var k: float = min(room.size.x / src.size.x, room.size.y / src.size.y)
		var sz := src.size * k
		var at := room.get_center() - sz / 2.0
		out.append([pic, Rect2(at, sz), src, REST.lerp(WHITE, t).lerp(Color(1, 0.55, 0.45), 0.35 * t)])
	return out

# ---------------------------------------------------------------------------------------------------------------------
# The bar over an open folder: back to the home, and the folder's name as the section's title.

func _draw_bar():
	var b := _r('openhoi_tech_back')
	if b.size.x > 0.0:
		var t: float = light.get('openhoi_tech_back', 0.0)
		var s := _st('openhoi_tech_back')
		_key(b, '', t, false, s.get('held', false))
		var lift := 1.5 * t - (1.0 if s.get('held', false) else 0.0)
		_chevron(Vector2(b.position.x + 14.0, b.get_center().y - lift), -1.0, REST.lerp(LIT, t))
		var word: String = words['OPENHOI_TECH_BACK'].to_upper()
		_text(mono, word, Vector2(b.position.x + 28.0, b.get_center().y + 4.0 - lift), _fit(mono, word, b.size.x - 36.0, 11, 8, 1.5), REST.lerp(WHITE, t), 1.5)
	var title: String = _txt('openhoi_tech_folder').to_upper()
	var px := _fit(stencil, title, size.x - 204.0 - 560.0, 22, 14, 1.5)
	_text(stencil, title, Vector2(204, 25), px, WHITE, 1.5)
	# How the tree moves, said once beside its name.
	var hint: String = words['OPENHOI_TECH_DRAG'].to_upper()
	_text(mono, hint, Vector2(204.0 + _width(stencil, title, px, 1.5) + 22.0, 21), 9, DIM, 2.0)

# ---------------------------------------------------------------------------------------------------------------------
# BlackICE's LS Sliders AI key, put where the page keeps room for it under the sliders.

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
	var c := Vector2(r.position.x + 16.0, r.get_center().y - lift)
	var col := MID.lerp(WHITE, t)
	for i in range(6):
		var a := TAU * i / 6.0
		draw_line(c + Vector2(cos(a), sin(a)) * 4.0, c + Vector2(cos(a), sin(a)) * 7.5, col, 2.5)
	draw_arc(c, 4.5, 0.0, TAU, 12, col, 2.0)
	var word: String = _plain(s.get('text', '')).to_upper()
	_text(mono, word, Vector2(r.get_center().x + 8.0, r.get_center().y + 4.0 - lift), _fit(mono, word, r.size.x - 48.0, 12, 8, 1.5), REST.lerp(WHITE, t), 1.5, 1)
'''

SCRIPT = HEAD + KIT + PART

GLYPHS = r'''extends Control
# The home's folder signs, drawn through this node's shader: each the dark figure of a folder button's picture, lit.
func _draw():
	var owner_scene = get_parent()
	if owner_scene == null or not owner_scene.has_method('glyph_items'):
		return
	for item in owner_scene.glyph_items():
		draw_texture_rect_region(item[0], item[1], item[2], item[3])
'''

PRINT_SHADER = r'''shader_type canvas_item;
// A technology's photo in the tones of an old print: its colour drawn out, warmed a little, its contrast kept
// (interface/openhoi/scenes/tech_detail.tscn; written by tools/openhoi/ui/make_tech_scenes.py).
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 print = mix(vec3(0.05, 0.05, 0.06), vec3(0.93, 0.89, 0.8), smoothstep(0.04, 0.92, lum));
	COLOR = vec4(mix(print, c.rgb, 0.12), c.a * COLOR.a);
}
'''

HEADS_SHADER = r'''shader_type canvas_item;
// A technology folder's picture, enlarged on the tree's canvas: its headings' thin light letters made bolder and
// brighter so that they read, its frames and arrows left as they are
// (interface/openhoi/scenes/tech_page.tscn; written by tools/openhoi/ui/make_tech_scenes.py).
varying vec4 tint;
void vertex() {
	tint = COLOR;
}
float light_of(vec4 c) {
	return smoothstep(0.5, 0.78, dot(c.rgb, vec3(0.299, 0.587, 0.114))) * c.a;
}
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float head = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 at = UV + vec2(float(x), float(y)) * TEXTURE_PIXEL_SIZE * 0.6;
			head = max(head, light_of(texture(TEXTURE, at)));
		}
	}
	vec3 col = mix(c.rgb, vec3(0.97, 0.95, 0.9), head);
	COLOR = vec4(col, max(c.a, head)) * tint;
}
'''

GLYPH_SHADER = r'''shader_type canvas_item;
// A folder button's picture: its dark figure on the light button, kept as the figure alone in the colour given.
varying vec4 tint;
void vertex() {
	tint = COLOR;
}
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	float figure = (1.0 - smoothstep(0.12, 0.3, lum)) * c.a;
	COLOR = vec4(tint.rgb, figure * tint.a);
}
'''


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


def view():
    out = '\n'.join(['[node name="View" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                     'clip_contents = true']) + '\n\n'
    out += '\n'.join(['[node name="Canvas" type="Control" parent="View"]', 'layout_mode = 0', 'mouse_filter = 2']) + '\n\n'
    for f in FOLDERS:
        out += gd_shown('bg_tech_' + f, parent='View/Canvas')
    out += gd_shown('tech_tree', parent='View/Canvas')
    return out


ROW_SIZES = {'queue': 'Vector2(360, 58)'}


def write(out, fname, kind, what, body, glyphs=False):
    groups = '[' + ', '.join("['%s', [%s]]" % (k, ', '.join("'%s'" % f for f in fs)) for k, fs in GROUPS) + ']'
    folders = '[' + ', '.join("'%s'" % f for f in FOLDERS) + ']'
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what).replace('@GROUPS@', groups)
              .replace('@FOLDERS@', folders))
    assert '\\' not in src, 'no backslashes in built-in sources'
    extra = ''
    if glyphs:
        extra = f'''
[sub_resource type="GDScript" id="GDScript_glyphs"]
script/source = "{esc(GLYPHS)}"

[sub_resource type="Shader" id="Shader_glyphs"]
code = "{esc(GLYPH_SHADER)}"

[sub_resource type="ShaderMaterial" id="Material_glyphs"]
shader = SubResource("Shader_glyphs")
'''
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_tech"]
script/source = "{src}"
{extra}
[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_tech")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    if glyphs:
        text += '\n'.join(['[node name="Glyphs" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                           'material = SubResource("Material_glyphs")', 'script = SubResource("GDScript_glyphs")']) + '\n'
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    # window, file, kind, what
    ('country_technology', 'tech_page.tscn', 'page', 'The technology screen, a page hung from the screens\' tabs'),
    ('tech_entry', 'tech_entry.tscn', 'entry', 'A technology\'s card in the tree'),
    ('tech_category_skill_entry', 'tech_skill.tscn', 'skill', 'A theory or practical'),
    ('tech_details', 'tech_detail.tscn', 'detail', 'The chosen technology'),
    ('current_research_entry', 'tech_queue.tscn', 'queue', 'A line of the research queue'),
    ('openhoi_tech_home', 'tech_home.tscn', 'home', 'The home of the technology folders'),
    ('openhoi_tech_bar', 'tech_bar.tscn', 'bar', 'The bar over an open technology folder'),
    ('openhoi_blackice_lssliders_opener', 'tech_opener.tscn', 'opener',
     'BlackICE\'s LS Sliders AI key on the technology screen'),
]


def bodies():
    page = plate('Page')
    for n in ['headline_tech', 'automation_setting', 'mode_arrow_left', 'mode_arrow_right', 'close_button',
              'leader_ship_label', 'current_research_label']:
        page += gd_bare(n)
    for n in ['icon_research', 'icon_espionage', 'icon_diplomacy', 'icon_leadership', 'tech_categories', 'tech_details']:
        page += gd_shown(n)
    page += gd_list('current_research')
    page += '[node name="BiceResearch" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    # Where the engine lays the four sliders it makes beside the window.
    page += gd_shown('leadership_slider_start')
    page += view()
    entry = ''.join(gd_bare(n) for n in ['bg_oneshot', 'bg_endless', 'bg_cant', 'bg_finnished', 'progress', 'name',
                                         'difficulty', 'year', 'tech_status_researching'])
    entry += gd_shown('icon_finish_type') + gd_shown('input_box', {'openhoi_size': 'Vector2(96, 18)'})
    skill = gd_shown('tech_cat_icon') + gd_bare('tech_skill_indicator') + gd_bare('skill')
    detail = ''.join(gd_bare(n) for n in ['name', 'name_expl', 'desc', 'difficulty', 'year', 'start', 'close',
                                          'tech_status_researching', 'tech_status_finnished'])
    detail += '\n'.join(['[node name="PhotoClip" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                         'clip_contents = true']) + '\n\n'
    detail += gd_shown('photo', parent='PhotoClip') + gd_shown('icon_finish_type') + gd_shown('input_box', {'openhoi_size': 'Vector2(160, 22)'})
    detail += gd_list('effects')
    queue = ''.join(gd_bare(n) for n in ['bg_current_green', 'bg_current_orange', 'bg_current_red', 'progress', 'name',
                                         'level', 'data', 'cancel'] + ['tech_prio_maxup', 'tech_prio_up',
                                                                       'tech_prio_down', 'tech_prio_maxdown'])
    home = ''.join(gd_bare('openhoi_techhome_' + f) for f in FOLDERS)
    bar = gd_bare('openhoi_tech_back') + gd_bare('openhoi_tech_folder')
    return {'page': page, 'entry': entry, 'skill': skill, 'detail': detail, 'queue': queue, 'home': home, 'bar': bar,
            'opener': gd_bare('open')}


WORDS = [
    ('OPENHOI_TECH_CATEGORIES', 'Categories'), ('OPENHOI_TECH_FOLDERS', 'folders'), ('OPENHOI_TECH_CHOOSE', 'Choose one'),
    ('OPENHOI_TECH_DRAG', 'Drag to move  -  wheel to scroll'), ('OPENHOI_TECH_LEADERSHIP', 'Leadership'),
    ('OPENHOI_TECH_RESEARCH', 'Research'), ('OPENHOI_TECH_SKILLS', 'Skills'),
    ('OPENHOI_TECH_PICK', 'Choose a technology for its detail'), ('OPENHOI_TECH_QUEUED', 'In the queue'),
    ('OPENHOI_TECH_DONE', 'Researched'), ('OPENHOI_TECH_LOCKED', 'Locked'), ('OPENHOI_TECH_OPEN', 'Can research'),
    ('OPENHOI_TECH_NOT_QUEUED', 'Not researching'), ('OPENHOI_TECH_DESCRIPTION', 'Description'),
    ('OPENHOI_TECH_EFFECTS', 'What this level does'), ('OPENHOI_TECH_DIFFICULTY', 'Difficulty'),
    ('OPENHOI_TECH_YEAR', 'Year'), ('OPENHOI_TECH_GIVES', 'Gives'), ('OPENHOI_TECH_HELPED', 'Made cheaper by'),
    ('OPENHOI_TECH_BACK', 'Categories'), ('OPENHOI_TECH_PROJECTS', 'Projects'),
    ('OPENHOI_TECH_G_NATION', 'Nation'), ('OPENHOI_TECH_G_LAND', 'Land forces'), ('OPENHOI_TECH_G_AIR', 'Air forces'),
    ('OPENHOI_TECH_G_NAVAL', 'Naval forces'), ('OPENHOI_TECH_G_DOCTRINES', 'Doctrines'),
    ('OPENHOI_TECH_G_COMMAND', 'Chain of command'), ('OPENHOI_TECH_S_LAND', 'Land'), ('OPENHOI_TECH_S_NAVAL', 'Naval'),
    ('OPENHOI_TECH_S_AIR', 'Air'), ('OPENHOI_TECH_S_DOCTRINES', 'Doctrines'), ('OPENHOI_TECH_S_INDUSTRY', 'Industry'),
    ('OPENHOI_TECH_S_SECRET', 'Secret'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/technology.csv')
    lines = ["#The technology screen's own words for OpenHOI3 (interface/openhoi/scenes/tech_*.tscn, "
             "make_tech_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))


def folder_sprites(root):
    """Each folder's own button picture, as BlackICE's file gives it (its master branch: the look PR restyled them)."""
    gui = subprocess.run(['git', '-C', root, 'show', 'origin/master:interface/country_technology.gui'],
                         capture_output=True, check=True).stdout.decode('cp1252').replace('\r', '')
    out = {}
    for m in re.finditer(r'name\s*=\s*"techtree_(\w+)"', gui):
        t = re.search(r'(?:quadTextureSprite|spriteType)\s*=\s*"(\w+)"', gui[m.end():m.end() + 400])
        if t:
            out[m.group(1)] = t.group(1)
    return out


def write_home(root):
    """The home of the folders and the bar over an open one (interface/openhoi/techhome.gui): elements only, the scenes
    draw them. A tile carries its folder button's picture, whose sign the home draws."""
    sprites = folder_sprites(root)
    gfx = ''.join(open(os.path.join(root, 'interface', f), encoding='cp1252', errors='replace').read()
                  for f in os.listdir(os.path.join(root, 'interface')) if f.endswith('.gfx'))
    nl = '\r\n'
    lines = ['# The technology screen\'s home of the folders and the bar over an open one, drawn by the scenes',
             '# interface/openhoi/scenes/tech_home.tscn and tech_bar.tscn (make_tech_scenes.py). Read by OpenHOI3 alone:',
             '# the original does not open this folder, and keeps BlackICE\'s own folder buttons along the foot of the tree.',
             'guiTypes = {', '\twindowType = {', '\t\tname = "openhoi_tech_home"', '\t\tbackGround = ""',
             '\t\tposition = { x = 18 y = 80 }', '\t\tsize = { x = 1000 y = 600 }', '\t\tmoveable = 0',
             '\t\tdontRender = ""', '\t\thorizontalBorder = ""', '\t\tverticalBorder = ""', '\t\tfullScreen = no',
             '\t\tOrientation = "UPPER_LEFT"']
    for f in FOLDERS:
        sprite = sprites.get(f)
        assert sprite and ('"%s"' % sprite) in gfx, (f, sprite)
        lines.append('\t\tguiButtonType = { name = "openhoi_techhome_%s" position = { x = 0 y = 0 } '
                     'quadTextureSprite = "%s" }' % (f, sprite))
    lines += ['\t}', '\twindowType = {', '\t\tname = "openhoi_tech_bar"', '\t\tbackGround = ""',
              '\t\tposition = { x = 18 y = 80 }', '\t\tsize = { x = 1000 y = 40 }', '\t\tmoveable = 0',
              '\t\tdontRender = ""', '\t\thorizontalBorder = ""', '\t\tverticalBorder = ""', '\t\tfullScreen = no',
              '\t\tOrientation = "UPPER_LEFT"',
              '\t\tguiButtonType = { name = "openhoi_tech_back" position = { x = 0 y = 0 } quadTextureSprite = "GFX_bi_techbar_back" }',
              '\t\tinstantTextBoxType = { name = "openhoi_tech_folder" position = { x = 0 y = 0 } font = "bi_rail" text = "" maxWidth = 360 maxHeight = 27 }',
              '\t}', '}']
    open(os.path.join(root, 'interface/openhoi/techhome.gui'), 'wb').write((nl.join(lines) + nl).encode('cp1252'))


# The engine's motions and scrolled view of the DDS page, which the scenes now do themselves (no more tricks).
OLD_WINDOWS = ['country_technology', 'tech_tree', 'openhoi_blackice_lssliders_opener', 'openhoi_tech_home',
               'tech_details', 'openhoi_tech_bar']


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
    text = nl.join(out)
    # The home's own begin and end lines, left with nothing between.
    text = re.sub(r"# BlackICE's own: the technology screen's home of the folders \(make_tech_screen\.py\) - begin" + re.escape(nl)
                  + r"# BlackICE's own: the technology screen's home of the folders - end" + re.escape(nl), '', text)
    open(path, 'wb').write(text.encode('cp1252'))
    return removed


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, what in SCENES:
        write(out, fname, kind, what, b[kind], glyphs=(kind == 'home'))
    # The leadership sliders: production's slider scene, the same window kind.
    make_prod_scenes.write(out, 'tech_slider.tscn', 'slider', 'A leadership slider of the technology screen',
                           make_prod_scenes.bodies()['slider'])
    write_words(root)
    write_home(root)
    open(os.path.join(out, 'common/hud_print.gdshader'), 'w', encoding='utf-8', newline='\n').write(PRINT_SHADER)
    open(os.path.join(out, 'common/tech_heads.gdshader'), 'w', encoding='utf-8', newline='\n').write(HEADS_SHADER)
    print('window blocks taken out of windows.txt:', strip_windows(root))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN technology (make_tech_scenes.py)'
    end = '# END technology'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f)
                       for w, f, _, _ in SCENES]
    lines += ['window_scene = { window = "tech_slider" scene = "interface/openhoi/scenes/tech_slider.tscn" }', end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(SCENES) + 1, 'scenes')


if __name__ == '__main__':
    main()
