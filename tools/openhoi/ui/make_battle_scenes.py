"""The battle window as scenes (2026-12-20): the panel at the screen's lower left where the game has it, in our iron,
for a battle on land, at sea or in the air:

  the head     Retreat, the battle's name, the close key; under it the battle's course as one bar, the attacker's share
               from the left
  the picture  the game's own picture of the province (land), the two sides' flags beside it; the modifiers under it
  the sides    two columns: the tactic and the leader with his picture; the units committed and those in reserve (land),
               the ships (sea), the wings (air); the frontage in a ring between the columns

Scenes written (interface/openhoi/scenes/):
  bt_window.tscn   combat                  bt_land_l.tscn  combat_side_l       bt_land_r.tscn  combat_side_r
  bt_sea_l.tscn    naval_l_combat_side     bt_sea_r.tscn   naval_r_combat_side bt_air.tscn     air_combat_side
  bt_div.tscn      division_option         bt_ship_l.tscn  ship_l_option       bt_ship_r.tscn  ship_r_option
  bt_wing.tscn     wing_option

The engine hangs each side's window on the battle's at the file's places (left_pos, right_pos); the sides' scenes draw
in the battle window's terms, less their window's place. The window rises from the screen's foot as it comes and sinks
as it goes (no engine motion).

Usage: python make_battle_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/combat.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_battle_scenes.py - change that, not this). The engine
# builds the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script
# from how each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const W := 460.0          # the panel's width, from the screen's left edge
const TOPY := 30.0        # the panel's top, in the battle window's terms (the window stands 787 over the screen's foot)
const FOOT := 787.0
const COL := 206.0
const COLY := TOPY + 232.0  # the columns' top        # a side's column
const ROW_H := 50.0
const SHIP_H := 40.0
const ATT := Color(0.93, 0.42, 0.16)
const DEF := Color(0.44, 0.7, 0.38)

var rise := 0.0
var motion: Tween
var going := false
var lit_names := []
var last_sig := ''
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_BT_RETREAT', 'OPENHOI_BT_COMMITTED', 'OPENHOI_BT_RESERVE', 'OPENHOI_BT_WIDTH',
		'OPENHOI_BT_ATTACKER', 'OPENHOI_BT_DEFENDER', 'OPENHOI_BT_NAVAL', 'OPENHOI_BT_AIR', 'OPENHOI_BT_LEADER',
		'OPENHOI_BT_NO_LEADER'])
	if KIND == 'window' and is_visible_in_tree():
		_shown()

func _ready():
	_collect(self)
	match KIND:
		'window': lit_names = ['closebutton', 'retreat_button']

func _is_left() -> bool:
	if KIND in ['land_l', 'sea_l']:
		return true
	if KIND in ['land_r', 'sea_r']:
		return false
	return window.position.x < 100.0

func _is_side() -> bool:
	return KIND in ['land_l', 'land_r', 'sea_l', 'sea_r', 'air']

# A point of the battle window's own, in this scene's terms: a side's window stands off its origin.
func _c(v: Vector2) -> Vector2:
	if _is_side():
		return v - window.position
	return v

func _rc(r: Rect2) -> Rect2:
	return Rect2(_c(r.position), r.size)

# The side's column, in the battle window's terms.
func _col() -> Rect2:
	var x: float = 8.0 if _is_left() else W - 8.0 - COL
	return Rect2(x, COLY, COL, FOOT - 10.0 - (COLY))

func _tone_of_side() -> Color:
	return ATT if _is_left() else DEF

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: the window rises from the screen's foot, and sinks back.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	last_sig = ''
	laid = 0
	if KIND != 'window':
		set_process(is_visible_in_tree())
		return
	if window != null and is_visible_in_tree():
		_shown()

func _shown():
	if motion != null:
		motion.kill()
	if going:
		going = false
	else:
		rise = 1.0
	_apply_rise()
	motion = create_tween()
	motion.tween_property(self, 'rise', 0.0, 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func openhoi_going() -> float:
	if KIND != 'window':
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'rise', 1.0, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_callback(func(): going = false)
	return 0.21

func _apply_rise():
	position.y = rise * 90.0
	modulate.a = 1.0 - rise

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
	if KIND == 'window':
		_apply_rise()
	var moved := _lights(delta)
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
			held += 1 << i
	return held

func _sig() -> String:
	match KIND:
		'window':
			return '%s|%s|%s|%s|%s|%s|%s|%s|%d' % [_txt('label_battlename'), _st('combat_width').get('text', ''),
				_st('combat_progress').get('value', 0.0), _st('combat_bg').get('shown', false),
				_st('combat_naval_bg').get('shown', false), _st('retreat_button').get('disabled', false),
				_st('combat_attack_indicator').get('frame', 0), _st('combat_terrain').get('shown', false), _held()]
		'land_l', 'land_r':
			return '%s|%s|%s|%s|%s|%s|%s|%s' % [_txt('tactic_name'), _txt('leader_name'), _txt('committed_label'),
				_txt('reserves_label'), _st('shield').get('country', ''), _st('initiative_indicator').get('shown', false),
				_st('committed').get('value', 0.0), _st('reserves').get('value', 0.0)]
		'sea_l', 'sea_r':
			return '%s|%s|%s|%s|%s' % [_txt('ships_label'), _txt('leader_name'), _txt('positioning'),
				_st('shield').get('country', ''), _st('ships').get('value', 0.0)]
		'air':
			return '%s|%s|%s|%s' % [_txt('planes_label'), _txt('leader_name'), _st('shield').get('country', ''),
				_st('planes').get('value', 0.0)]
		'div':
			return '%s|%s|%s|%s|%s' % [_txt('name'), _txt('location'), _st('str_bar').get('value', 0.0),
				_st('org_bar').get('value', 0.0), _row_w()]
		'ship_l', 'ship_r':
			return '%s|%s|%s|%s' % [_txt('name'), _st('str_bar').get('value', 0.0), _st('org_bar').get('value', 0.0), _row_w()]
		'wing':
			return '%s|%s|%s|%s|%s' % [_txt('name'), _st('str_bar').get('value', 0.0), _st('org_bar').get('value', 0.0),
				_st('org_bar').get('shown', false), _row_w()]
	return ''

func _row_w() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return 170.0

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _pic_rect() -> Rect2:
	return Rect2(W / 2.0 - 102.0, TOPY + 64.0, 204, 124)

func _lay_out():
	match KIND:
		'window': _lay_window()
		'land_l', 'land_r': _lay_land()
		'sea_l', 'sea_r', 'air': _lay_sea()
		'div':
			_counter(el.get('counter_type'), Rect2(8, 9, 50, 28))
			_fit_in(el.get('unit_cw_strip'), Rect2(_row_w() - 52.0, 30, 26, 11))
		'ship_l', 'ship_r':
			_fit_in(el.get('ship_icon'), Rect2(8, 22, 80, 15))
		'wing':
			_counter(el.get('counter_type'), Rect2(8, 9, 50, 28))
			_fit_in(el.get('produce'), Rect2(8, 9, 50, 28))
			_fit_in(el.get('pool'), Rect2(8, 9, 50, 28))

# A unit's counter: the game's 64-pixel picture holds its sign in a patch 31 wide and 17 high, 17 in and 15 down; the
# picture is scaled so that the sign fills the box.
func _counter(e, box: Rect2):
	if e == null or e.size.x <= 0.0:
		return
	var k: float = min(box.size.x / 31.0, box.size.y / 17.0)
	var drawn: Vector2 = Vector2(64.0, 64.0) * k
	_put(e, box.get_center() - Vector2(32.5, 23.5) / 64.0 * drawn, drawn)

func _lay_window():
	# Well past the screen's left edge and its foot, so that leant with the bar its ends never show.
	_lay_plate('Panel', Rect2(-120.0, TOPY, W + 120.0, FOOT - TOPY + 140.0))
	_put(el.get('retreat_button'), Vector2(12, TOPY + 8.0), Vector2(46, 32))
	# Clear of the plate's cut corner.
	_put(el.get('closebutton'), Vector2(W - 30.0 - 36.0, TOPY + 8.0), Vector2(36, 32))
	var t = el.get('combat_terrain')
	var p := _pic_rect()
	if t != null and t.size.x > 0.0:
		t.get_parent().show_behind_parent = true
		var k: float = max(p.size.x / t.size.x, p.size.y / t.size.y)
		_put(t, p.get_center() - t.size * k / 2.0, t.size * k)
	_put(el.get('combat_modifiers'), Vector2(14, TOPY + 196.0))
	_fit_in(el.get('combat_attack_indicator'), Rect2(W / 2.0 - 20.0, COLY + 112.0, 40, 24))

func _lay_land():
	var c := _col()
	var x: float = c.position.x
	_fit_in(el.get('leader_photo'), _rc(Rect2(x + (8.0 if _is_left() else COL - 8.0 - 58.0), c.position.y + 38.0, 58, 72)))
	_fit_in(el.get('tactic_picture'), _rc(Rect2(x + (74.0 if _is_left() else COL - 74.0 - 82.0), c.position.y + 46.0, 82, 58)))
	_fit_in(el.get('initiative_indicator'), _rc(Rect2(x + (COL - 22.0 if _is_left() else 4.0), c.position.y + 4.0, 18, 18)))
	var cl = el.get('committed')
	var top: float = c.position.y + 166.0
	var split: float = top + (c.end.y - top) * 0.56
	if cl != null:
		_put(cl, _c(Vector2(x, top + 26.0)))
		cl.Resize(Vector2(COL - 6.0, split - top - 30.0))
	var rl = el.get('reserves')
	if rl != null:
		_put(rl, _c(Vector2(x, split + 26.0)))
		rl.Resize(Vector2(COL - 6.0, c.end.y - split - 28.0))

func _lay_sea():
	var c := _col()
	var x: float = c.position.x
	_fit_in(el.get('leader_photo'), _rc(Rect2(x + (8.0 if _is_left() else COL - 8.0 - 58.0), c.position.y + 38.0, 58, 72)))
	var l = el.get('ships') if el.get('ships') != null else el.get('planes')
	var top: float = c.position.y + 166.0
	if l != null:
		_put(l, _c(Vector2(x, top + 26.0)))
		l.Resize(Vector2(COL - 6.0, c.end.y - top - 28.0))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'window': _draw_window()
		'land_l', 'land_r': _draw_land()
		'sea_l', 'sea_r', 'air': _draw_sea()
		'div': _draw_div()
		'ship_l', 'ship_r': _draw_ship()
		'wing': _draw_div()

func _draw_window():
	var naval: bool = _st('combat_naval_bg').get('shown', false)
	var air: bool = _st('combat_air_bg').get('shown', false)
	# The head.
	var title: String = _txt('label_battlename').to_upper()
	var room: float = W - 2.0 * 76.0
	_text(stencil, title, Vector2(W / 2.0, TOPY + 33.0), _fit(stencil, title, room, 26, 14, 1.4), WHITE, 1.4, 1)
	var rr := _r('retreat_button')
	if rr.size.x > 0.0:
		var s := _st('retreat_button')
		var t: float = light.get('retreat_button', 0.0)
		_key(rr, '', t, s.get('disabled', false), s.get('held', false))
		var cc := rr.get_center() - Vector2(0, 1.5 * t)
		var col := OFF if s.get('disabled', false) else REST.lerp(LIT, t)
		draw_line(cc + Vector2(8, 0), cc + Vector2(-8, 0), col, 2.0)
		draw_polyline(PackedVector2Array([cc + Vector2(-3, -5), cc + Vector2(-8, 0), cc + Vector2(-3, 5)]), col, 2.0)
	var cr := _r('closebutton')
	if cr.size.x > 0.0:
		var t2: float = light.get('closebutton', 0.0)
		_key(cr, '', t2, false, _st('closebutton').get('held', false))
		var c2 := cr.get_center() - Vector2(0, 1.5 * t2)
		var xc := REST.lerp(WHITE, t2)
		draw_line(c2 + Vector2(-6, -6), c2 + Vector2(6, 6), xc, 2.0)
		draw_line(c2 + Vector2(-6, 6), c2 + Vector2(6, -6), xc, 2.0)
	# The course: the attacker's share from the left.
	var bar := Rect2(14, TOPY + 48.0, W - 28.0, 9)
	var share: float = clamp(float(_st('combat_progress').get('value', 0.5)), 0.0, 1.0)
	draw_rect(bar, Color(0, 0, 0, 0.7))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * share, bar.size.y)), ATT.darkened(0.15))
	draw_rect(Rect2(bar.position.x + bar.size.x * share, bar.position.y, bar.size.x * (1.0 - share), bar.size.y), DEF.darkened(0.35))
	draw_rect(Rect2(bar.position.x + bar.size.x * share - 1.0, bar.position.y - 3.0, 2.0, bar.size.y + 6.0), WHITE)
	# The picture, framed; at sea and in the air a dark field with its word.
	var p := _pic_rect()
	if not _st('combat_terrain').get('shown', false) or naval or air:
		_recess(p, 8.0, 0.9)
		var word: String = words['OPENHOI_BT_NAVAL' if naval else 'OPENHOI_BT_AIR'].to_upper()
		_text(mono, word, Vector2(p.get_center().x, p.get_center().y + 5.0), 12, DIM, 3.0, 1)
	draw_rect(p.grow(2.0), Color(1, 1, 1, 0.12), false, 1.0)
	# The columns' divide, and the frontage in a ring on it (land).
	var y0 := COLY
	draw_line(Vector2(W / 2.0, y0), Vector2(W / 2.0, FOOT - 10.0), Color(LIT, 0.55), 2.0)
	var wtext: String = _plain(_st('combat_width').get('text', ''))
	if wtext != '' and not naval and not air:
		var c := Vector2(W / 2.0, COLY + 72.0)
		draw_circle(c, 31.0, Color(0.03, 0.03, 0.035, 0.97))
		draw_arc(c, 31.0, 0, TAU, 48, LIT, 2.0)
		_text(mono, wtext, c + Vector2(0, 3.0), _fit(mono, wtext, 50.0, 17, 10), WHITE, 0.0, 1)
		_text(mono, words['OPENHOI_BT_WIDTH'].to_upper(), c + Vector2(0, 17.0), 8, DIM, 1.0, 1)

# A side's shield beside the picture, and its head: the side's colour, its tactic or its word.
func _side_head(head: String):
	var c := _col()
	var left := _is_left()
	var tone := _tone_of_side()
	var flag = _st('shield').get('flag')
	var pic := Rect2(14, TOPY + 82.0, 108, 72) if left else Rect2(W - 14.0 - 108.0, TOPY + 82.0, 108, 72)
	draw_rect(_rc(pic).grow(2.0), Color(0, 0, 0, 0.8))
	if flag != null:
		draw_texture_rect(flag, _rc(pic), false)
	draw_rect(_rc(Rect2(pic.position.x, pic.end.y + 3.0, pic.size.x, 3.0)), tone)
	var hr := _rc(Rect2(c.position.x, c.position.y, c.size.x, 30.0))
	draw_colored_polygon(_cut(hr, 5.0), Color(tone.r * 0.2, tone.g * 0.2, tone.b * 0.2, 0.95))
	draw_rect(Rect2(hr.position.x, hr.end.y - 2.0, hr.size.x, 2.0), tone)
	var room: float = c.size.x - 32.0
	_text(text_font, _clip(text_font, head, room, 17), Vector2(hr.position.x + (9.0 if left else 28.0), hr.position.y + 21.0), 17, WHITE)

func _leader(top: float):
	var c := _col()
	var left := _is_left()
	var name: String = _txt('leader_name')
	if name == '':
		name = words['OPENHOI_BT_NO_LEADER']
	var photo := _rc(Rect2(c.position.x + (8.0 if left else COL - 8.0 - 58.0), c.position.y + 38.0, 58, 72))
	draw_rect(photo.grow(2.0), Color(0, 0, 0, 0.8))
	draw_rect(photo.grow(2.0), Color(1, 1, 1, 0.12), false, 1.0)
	var ny: float = c.position.y + top
	var nx: float = c.position.x + (8.0 if left else COL - 8.0)
	_text(mono, words['OPENHOI_BT_LEADER'].to_upper(), _c(Vector2(nx, ny - 15.0)), 9, DIM, 2.0, 0 if left else 2)
	_text(text_font, _clip(text_font, name, COL - 16.0, 16), _c(Vector2(nx, ny + 3.0)), 16, REST, 0.0, 0 if left else 2)

func _list_head(n: String, y: float):
	var c := _col()
	var tone := _tone_of_side()
	var r := _rc(Rect2(c.position.x, y, c.size.x - 6.0, 22.0))
	draw_rect(Rect2(r.position.x, r.position.y + 3.0, 3.0, 16.0), tone)
	var raw: String = _st(n).get('text', '')
	_text(text_font, _clip(text_font, _plain(raw), r.size.x - 12.0, 16), Vector2(r.position.x + 9.0, r.position.y + 17.0), 16, WHITE)

func _draw_land():
	_side_head(_txt('tactic_name'))
	var c := _col()
	var tp := _r('tactic_picture')
	if tp.size.x > 0.0:
		draw_rect(tp.grow(2.0), Color(1, 1, 1, 0.1), false, 1.0)
	_leader(134.0)
	var top: float = c.position.y + 166.0
	var split: float = top + (c.end.y - top) * 0.56
	_list_head('committed_label', top)
	_list_head('reserves_label', split)
	_rail('committed')
	_rail('reserves')

func _draw_sea():
	var head: String = _txt('positioning')
	if head == '':
		head = words['OPENHOI_BT_ATTACKER' if _is_left() else 'OPENHOI_BT_DEFENDER']
	_side_head(head)
	_leader(134.0)
	var c := _col()
	var label := 'ships_label' if el.get('ships_label') != null else 'planes_label'
	_list_head(label, c.position.y + 166.0)
	_rail('ships' if el.get('ships') != null else 'planes')

# Strength and organisation as two upright bars at a row's right.
func _bars(x: float, h: float, shown_org := true):
	var s: float = clamp(float(_st('str_bar').get('value', 0.0)), 0.0, 1.0)
	var o: float = clamp(float(_st('org_bar').get('value', 0.0)), 0.0, 1.0)
	var r1 := Rect2(x, 4.0, 5.0, h - 8.0)
	draw_rect(r1, Color(0, 0, 0, 0.7))
	draw_rect(Rect2(r1.position.x, r1.end.y - r1.size.y * s, r1.size.x, r1.size.y * s), GOOD)
	if shown_org:
		var r2 := Rect2(x + 8.0, 4.0, 5.0, h - 8.0)
		draw_rect(r2, Color(0, 0, 0, 0.7))
		draw_rect(Rect2(r2.position.x, r2.end.y - r2.size.y * o, r2.size.x, r2.size.y * o), MID)

func _draw_div():
	var w := _row_w()
	var r := Rect2(0, 0, w, ROW_H - 3.0)
	_tile(r, 6.0)
	draw_rect(Rect2(0, 0, w, 1), Color(1, 1, 1, 0.05))
	var bx: float = w - 20.0
	_text(text_font, _clip(text_font, _txt('name'), bx - 66.0 - 4.0, 16), Vector2(66, 21), 16, WHITE)
	var loc: String = _txt('location')
	if loc != '':
		_text(text_font, _clip(text_font, loc, bx - 66.0 - 40.0, 13), Vector2(66, 39), 13, DIM)
	_bars(bx - 2.0 if KIND == 'div' else bx - 2.0, ROW_H - 3.0, _st('org_bar').get('shown', true))

func _draw_ship():
	var w := _row_w()
	var r := Rect2(0, 0, w, SHIP_H - 3.0)
	_tile(r, 6.0)
	_text(text_font, _clip(text_font, _txt('name'), w - 26.0 - 8.0, 16), Vector2(8, 17), 16, WHITE)
	_bars(w - 18.0, SHIP_H - 3.0)
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name):
    return node(name, meta={'openhoi_element': '"bare"'})


def gd_shown(name):
    return node(name, meta={'openhoi_element': 'true'})


def gd_list(name):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"'})


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


ROW_SIZES = {'div': 'Vector2(200, 50)', 'ship_l': 'Vector2(200, 40)', 'ship_r': 'Vector2(200, 40)',
             'wing': 'Vector2(200, 50)'}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_bt"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_bt")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    ('combat', 'bt_window.tscn', 'window', 'The battle window, at the screen\'s lower left'),
    ('combat_side_l', 'bt_land_l.tscn', 'land_l', 'The attacker\'s side of a battle on land'),
    ('combat_side_r', 'bt_land_r.tscn', 'land_r', 'The defender\'s side of a battle on land'),
    ('naval_l_combat_side', 'bt_sea_l.tscn', 'sea_l', 'The attacker\'s side of a battle at sea'),
    ('naval_r_combat_side', 'bt_sea_r.tscn', 'sea_r', 'The defender\'s side of a battle at sea'),
    ('air_combat_side', 'bt_air.tscn', 'air', 'A side of a battle in the air'),
    ('division_option', 'bt_div.tscn', 'div', 'A division in a battle'),
    ('ship_l_option', 'bt_ship_l.tscn', 'ship_l', 'An attacking ship'),
    ('ship_r_option', 'bt_ship_r.tscn', 'ship_r', 'A defending ship'),
    ('wing_option', 'bt_wing.tscn', 'wing', 'A wing in a battle in the air'),
]


def bodies():
    win = plate('Panel') + gd_shown('combat_terrain')
    win += ''.join(gd_bare(n) for n in ['left_pos', 'right_pos', 'combat_bg', 'combat_naval_bg', 'combat_air_bg',
                                        'combat_width', 'combat_progress', 'label_battlename'])
    win += gd_shown('combat_modifiers') + gd_shown('combat_attack_indicator')
    win += gd_bare('retreat_button') + gd_bare('closebutton')
    out = {'window': win}
    land = ''.join(gd_bare(n) for n in ['committed_label', 'reserves_label', 'shield', 'leader_name', 'tactic_name'])
    land += gd_shown('initiative_indicator') + gd_shown('leader_photo') + gd_shown('tactic_picture')
    land += gd_list('committed') + gd_list('reserves')
    out['land_l'] = out['land_r'] = land
    sea = ''.join(gd_bare(n) for n in ['ships_label', 'shield', 'leader_name', 'positioning']) + gd_shown(
        'leader_photo') + gd_list('ships')
    out['sea_l'] = out['sea_r'] = sea
    out['air'] = ''.join(gd_bare(n) for n in ['planes_label', 'shield', 'leader_name']) + gd_shown(
        'leader_photo') + gd_list('planes')
    out['div'] = gd_bare('combat_unit_bg') + gd_shown('counter_type') + ''.join(
        gd_bare(n) for n in ['name', 'location', 'org_bar', 'str_bar']) + gd_shown('unit_cw_strip')
    ship = gd_shown('ship_icon') + ''.join(gd_bare(n) for n in ['name', 'org_bar', 'str_bar'])
    out['ship_l'] = out['ship_r'] = ship
    out['wing'] = gd_shown('counter_type') + gd_shown('produce') + gd_shown('pool') + ''.join(
        gd_bare(n) for n in ['name', 'org_bar', 'str_bar'])
    return out


WORDS = [
    ('OPENHOI_BT_RETREAT', 'Retreat'), ('OPENHOI_BT_COMMITTED', 'Committed'), ('OPENHOI_BT_RESERVE', 'Reserve'),
    ('OPENHOI_BT_WIDTH', 'Width'), ('OPENHOI_BT_ATTACKER', 'Attacker'), ('OPENHOI_BT_DEFENDER', 'Defender'),
    ('OPENHOI_BT_NAVAL', 'At sea'), ('OPENHOI_BT_AIR', 'In the air'), ('OPENHOI_BT_LEADER', 'Commander'),
    ('OPENHOI_BT_NO_LEADER', 'No commander'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/battle.csv')
    lines = ["#The battle window's own words for OpenHOI3 (interface/openhoi/scenes/bt_*.tscn, "
             "make_battle_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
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
    begin = '# BEGIN battle (make_battle_scenes.py)'
    end = '# END battle'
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
