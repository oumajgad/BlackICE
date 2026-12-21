"""The production screen's four order windows as scenes (2026-12-19): the division designer, and the ship, air and brigade
builders. Each comes up where the production page was - the engine puts the page away while one is up - as a page of
the same width, hung from the screens' tabs, in two bands:

  the top band   what is being ordered: the division's brigades, its combined arms and the templates, or the type
                 picked with its picture, words and equipment; and the order itself - serial and parallel, the build
                 time, the IC and the manpower, the practicals gained, the reserves or the carrier's air groups, Start
                 production as a red plate
  the bottom     the table of types: the game's own stat icons as the columns' heads (each the column's sort key), the
                 picked type's line (or the division's totals) pinned under them, a row a type with its counter, name and
                 figures under the heads

Scenes written (interface/openhoi/scenes/):
  build_designer.tscn  division_designer     build_picker.tscn   brigade_picker (the designer's table, a window of its own)
  build_ship.tscn      ship_builder_window   build_air.tscn      air_builder_window   build_brigade.tscn  brigade_builder_window
  build_sel_ship.tscn, build_sel_air.tscn, build_sel_brigade.tscn  the builders' panels of the type picked
  build_models.tscn    shipbuild_model_selection (a slot's equipment to choose from)
  build_row.tscn       the tables' rows: brigade_entry_2, brigade_entry_3, build_air_entry, build_ship_entry
  build_design.tscn    brigade_entry (a brigade in the division)
  build_model.tscn     shipbuild_model_entry      build_choice.tscn  shipbuild_possible_model_entry
  build_desc.tscn      air_desc_entry

The pages stand where the production page stands (Engine meta bi_prod_origin, which its scene keeps). The table's owner
says where its columns are (bi_build_cols, global x by the stat's name) and where its pinned line is (bi_build_pin); the
rows draw their figures under the heads. The page's drop is told to the windows that ride on it (bi_build_drop).

Usage: python make_build_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

LAND = ['str', 'org', 'cw', 'sa', 'ha', 'piercing', 'armored', 'aa', 'def', 'tou', 'ad', 'sof', 'speed', 'sup', 'sc', 'fc',
        'off', 'ic', 'mp', 'time']
AIR = ['org', 'soft_a', 'hard_a', 'sea_a', 'air_a', 'strat_a', 'surf_d', 'air_d', 'sur_det', 'air_det', 'trans', 'range',
       'speed', 'sc', 'fc', 'off', 'ic', 'mp', 'time']
SHIP = ['org', 'con_a', 'sea_a', 'sub_a', 'air_a', 'shore', 'sea_d', 'air_d', 'sur_det', 'air_det', 'sub_det', 'visibi',
        'trans', 'range', 'distance', 'speed', 'hull', 'pos', 'sc', 'fc', 'off', 'ic', 'mp', 'time']
# The designer's totals: the figure's element, its column. (fc's total is written in fc_value, off has none.)
TOTALS = ['str', 'org', 'cw', 'sa', 'ha', 'piercing', 'armored', 'aa', 'def', 'tou', 'ad', 'sof', 'speed', 'sup', 'sc',
          'fc']

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in the interface's .gui file
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_build_scenes.py - change that, not this). The engine builds
# the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script from how
# each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const TYPE := '@TYPE@'
const SORTS := @SORTS@
const TOTALS := @TOTALS@
const M := 18.0
const GAP := 16.0
const TOP := 80.0
const EDGE := 16.0
const RIGHT_ROOM := 404.0
# The top band's height; the order's column; the designer's combined arms' and templates' columns.
const TB := 330.0
const OW := 380.0
const CAW := 296.0
const TW := 268.0
# The table: its name column; the least and most room a figure's column takes; a row's height.
const NAME_W := 280.0
const PITCH_LEAST := 30.0
const PITCH_MOST := 64.0
const ROW_H := 30.0
const PHOTO := Vector2(258, 176)
const LIGHTS := ['selected_brigade_green', 'selected_brigade_orange', 'selected_brigade_red']
const CA_GROUPS := [['ca_headquarters', 1, 4], ['ca_manoeuvre', 5, 8], ['ca_fire_support', 9, 13], ['ca_support', 14, 16],
	['ca_battlegroups', 17, 19]]

var drop := 0.0         # the page dropping in: one up out of sight, nought in place
var motion: Tween
var sweep := 1.0
var row_w := 600.0
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_LOBBY_BLACK_ICE', 'OPENHOI_BUILD_DIVISION', 'OPENHOI_BUILD_AIR', 'OPENHOI_BUILD_SHIP',
		'OPENHOI_BUILD_BRIGADE', 'OPENHOI_BUILD_PRODUCTION', 'OPENHOI_BUILD_DESIGN', 'OPENHOI_BUILD_COMBINED',
		'OPENHOI_BUILD_TEMPLATES', 'OPENHOI_BUILD_ORDER', 'OPENHOI_BUILD_BRIGADES', 'OPENHOI_BUILD_WINGS',
		'OPENHOI_BUILD_SHIPS', 'OPENHOI_BUILD_SELECTED', 'OPENHOI_BUILD_TOTALS', 'OPENHOI_BUILD_CHANGE',
		'OPENHOI_BUILD_MODELS', 'OPENHOI_BUILD_NONE', 'OPENHOI_BUILD_TYPE', 'OPENHOI_BUILD_BONUS',
		'OPENHOI_BUILD_PRACTICALS', 'OPENHOI_BUILD_TERRAIN'])

func _ready():
	_collect(self)
	if _owner():
		drop = 1.0

# The windows that draw the page and move it: the designer and the three builders.
func _owner() -> bool:
	return KIND == 'designer' or KIND == 'builder'

# Those that stand on the page: the owners, the designer's table and the builders' panels.
func _on_page() -> bool:
	return _owner() or KIND == 'picker' or KIND == 'selected' or KIND == 'models'

func _notification(what):
	if not _owner() or what != NOTIFICATION_VISIBILITY_CHANGED or not is_visible_in_tree():
		return
	laid = 0
	if motion != null:
		motion.kill()
	drop = 1.0
	sweep = 0.0
	motion = create_tween()
	motion.tween_property(self, 'drop', 0.0, 0.34).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	motion.tween_property(self, 'sweep', 1.0, 0.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)

# Where the production page stands - its scene keeps it - in the screen's coordinates.
func _origin() -> Vector2:
	return Engine.get_meta('bi_prod_origin', Vector2(0, 97))

func _right() -> float:
	return get_viewport_rect().size.x - RIGHT_ROOM - _origin().x

func _foot() -> float:
	return get_viewport_rect().size.y - _origin().y - 17.0

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if _on_page():
		# This scene's own coordinates are the page's, as the page drops.
		var lowered: float = drop * (_foot() + 60.0) if _owner() else Engine.get_meta('bi_build_drop', 0.0)
		if _owner():
			Engine.set_meta('bi_build_drop', lowered)
		global_position = _origin() - Vector2(0, lowered)
	var view := get_viewport_rect().size
	if view != last_view:
		last_view = view
		laid = 0
	if laid < 12:
		laid += 1
		_lay_out()
	_ease_lights(delta)
	if KIND == 'picker' or KIND == 'builder':
		_publish_table()
	if KIND == 'designer':
		Engine.set_meta('bi_build_picked', '')
	if KIND == 'row' and _pinned():
		Engine.set_meta('bi_build_picked', _txt('name'))
	queue_redraw()

# ---------------------------------------------------------------------------------------------------------------------
# The page's parts, in its coordinates.

func _table_rect() -> Rect2:
	return Rect2(M, TOP + TB + 12.0, _right() - 2.0 * M, _foot() - (TOP + TB + 12.0))

func _order_rect() -> Rect2:
	return Rect2(_right() - M - OW, TOP, OW, TB)

# The designer's top band: the division, its combined arms, the templates, the order.
func _division_rect() -> Rect2:
	var o := _order_rect()
	return Rect2(M, TOP, o.position.x - 3.0 * GAP - CAW - TW - M, TB)

func _combined_rect() -> Rect2:
	var d := _division_rect()
	return Rect2(d.end.x + GAP, TOP, CAW, TB)

func _templates_rect() -> Rect2:
	var c := _combined_rect()
	return Rect2(c.end.x + GAP, TOP, TW, TB)

# A builder's top band: the type picked, the order.
func _picked_rect() -> Rect2:
	var o := _order_rect()
	return Rect2(M, TOP, o.position.x - GAP - M, TB)

# The table's columns: the name's, then one a figure, as wide as the table lets them be.
func _pitch() -> float:
	var t := _table_rect()
	var w := t.size.x - 24.0 - 10.0
	return clampf((w - NAME_W) / max(SORTS.size(), 1), PITCH_LEAST, PITCH_MOST)

func _column_x(i: int) -> float:
	var t := _table_rect()
	return t.position.x + 12.0 + NAME_W + _pitch() * (i + 0.5)

func _publish_table():
	var cols := {}
	var g := get_global_transform()
	for i in range(SORTS.size()):
		cols[SORTS[i]] = (g * Vector2(_column_x(i), 0)).x
	Engine.set_meta('bi_build_cols', cols)
	var t := _table_rect()
	Engine.set_meta('bi_build_pin', Rect2(g * Vector2(t.position.x + 12.0, t.position.y + 72.0), Vector2(t.size.x - 34.0, ROW_H)))

# The type picked, as the builder's panel says it (the panel's scene tells it): the table lights its row.
func _picked_name() -> String:
	return Engine.get_meta('bi_build_picked', '')

# Whether this row is the builder's picked line, pinned under the table's heads (its list is stats_pos).
var pinned_known := false
var is_pinned := false
func _pinned() -> bool:
	if not pinned_known:
		pinned_known = true
		var p = window.get_parent()
		while p != null:
			if String(p.name) == 'stats_pos':
				is_pinned = true
				break
			p = p.get_parent()
	return is_pinned

# A row's width, its list's: the first parent wide enough to be the list, less its rail's room.
func _list_width() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return row_w

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	match KIND:
		'designer': _lay_designer()
		'picker': _lay_picker()
		'builder': _lay_builder()
		'selected': _lay_selected()
		'models': _lay_models()
		'row':
			row_w = _list_width()
			_put(el.get('select'), Vector2(0, 0), Vector2(row_w, ROW_H))
			var ct = el.get('counter_type')
			if ct != null:
				_put(ct, Vector2(26, 15) - ct.size / 2.0)
		'design':
			row_w = _list_width()
			var dt = el.get('counter_type')
			if dt != null:
				_put(dt, Vector2(26, 15) - dt.size / 2.0)
			_put(el.get('cancel'), Vector2(row_w - 28.0, 4), Vector2(22, 22))
		'model':
			row_w = _list_width()
			_put(el.get('select'), Vector2(row_w - 96.0, 7), Vector2(92, 26))
		'choice':
			row_w = _list_width()
			_put(el.get('change'), Vector2(0, 0), Vector2(row_w, 72))

# The header: the back key at the right.
func _lay_header():
	_put(el.get('cancel'), Vector2(_right() - M - 190.0, 20.0), Vector2(190, 34))

# The order's column: serial and parallel as steppers, three figures as tiles, the practicals, a switch, Start.
func _lay_order():
	var r := _order_rect()
	var x := r.position.x + 12.0
	var w := r.size.x - 24.0
	for row in [['serial_minus', 'serial_plus', r.position.y + 44.0], ['parallel_minus', 'parallell_plus', r.position.y + 78.0]]:
		_put(el.get(row[0]), Vector2(x + w - 124.0, row[2]), Vector2(30, 28))
		_put(el.get(row[1]), Vector2(x + w - 30.0, row[2]), Vector2(30, 28))
	var tw := (w - 16.0) / 3.0
	var y := r.position.y + 116.0
	for i in range(3):
		var n: String = ['build_time', 'ic_cost', 'mp_cost'][i]
		_put(el.get(n + '_value'), Vector2(x + i * (tw + 8.0) + 8.0, y + 20.0), Vector2(tw - 16.0, 26))
	var box = el.get('on_complete_box')
	if box != null:
		box.size = Vector2(w - 120.0, 50)
		_put(box, Vector2(x + 116.0, r.position.y + 174.0))
	_fit_in(el.get('on_complete_icon'), Rect2(x + 116.0, r.position.y + 176.0, 40, 40))
	for n in ['as_reserves', 'add_cag']:
		_put(el.get(n), Vector2(x + w - 40.0, r.position.y + 238.0), Vector2(40, 20))
	_put(el.get('accept'), Vector2(x, r.end.y - 58.0), Vector2(w, 46))

func _lay_designer():
	_lay_header()
	_lay_order()
	var d := _division_rect()
	_fit_in(el.get('selected_photo'), Rect2(d.position.x + 12.0, TOP + 44.0, 200, 136))
	_fit_in(el.get('terrainbonus'), Rect2(d.position.x + 12.0, TOP + 246.0, 28, 28))
	var dl = el.get('brigade_queue')
	if dl != null:
		_put(dl, Vector2(d.position.x + 224.0, TOP + 72.0))
		dl.Resize(Vector2(d.size.x - 236.0 - 10.0, TB - 72.0 - 12.0))
	# Combined arms: the five groups' indicators in rows, the bonus at the foot.
	var c := _combined_rect()
	for g in range(CA_GROUPS.size()):
		var y := TOP + 56.0 + g * 48.0
		for k in range(CA_GROUPS[g][1], CA_GROUPS[g][2] + 1):
			var i: int = k - int(CA_GROUPS[g][1])
			_fit_in(el.get('combined_arms_indicator_' + str(k)), Rect2(c.position.x + 116.0 + i * 34.0, y, 30, 30))
	# Templates: twelve keys in two columns, save under them.
	var t := _templates_rect()
	var kw := (t.size.x - 24.0 - 8.0) / 2.0
	for i in range(12):
		_put(el.get('divdesign_button' + str(i + 1)), Vector2(t.position.x + 12.0 + (i % 2) * (kw + 8.0), TOP + 44.0 + (i / 2) * 36.0), Vector2(kw, 30))
	_put(el.get('save_template'), Vector2(t.position.x + 12.0, TOP + TB - 46.0), Vector2(t.size.x - 24.0, 32))

func _lay_picker():
	var t := _table_rect()
	var hy := t.position.y + 42.0
	_put(el.get('sort_prio'), Vector2(t.position.x + 12.0 + 48.0, hy), Vector2(22, 22))
	for i in range(SORTS.size()):
		_fit_in(el.get('sort_' + SORTS[i]), Rect2(_column_x(i) - 11.0, hy, 22, 22))
	var q = el.get('queue')
	if q != null:
		_put(q, Vector2(t.position.x + 12.0, t.position.y + 110.0))
		q.Resize(Vector2(t.size.x - 24.0 - 10.0, _foot() - 8.0 - (t.position.y + 110.0)))

func _lay_builder():
	_lay_header()
	_lay_order()
	_lay_picker()

# A builder's panel: the picture, the name, the words or the equipment; the picked line pinned in the table.
func _lay_selected():
	var p := _picked_rect()
	for n in ['selected_ship_photo', 'selected_plane_photo', 'selected_brigade_photo']:
		_fit_in(el.get(n), Rect2(p.position.x + 12.0, TOP + 44.0, PHOTO.x, PHOTO.y))
	var x := p.position.x + 12.0 + PHOTO.x + 16.0
	var w := p.end.x - 12.0 - x
	for n in ['selected_plane_desc_list', 'selected_brigade_description_list', 'models']:
		var l = el.get(n)
		if l != null:
			_put(l, Vector2(x, TOP + 96.0))
			l.Resize(Vector2(w - 10.0, TB - 96.0 - 12.0))
	_put(el.get('selected_brigade_description'), Vector2(x, TOP + 96.0), Vector2(w, TB - 108.0))
	var s = el.get('stats_pos')
	if s != null:
		var t := _table_rect()
		_put(s, Vector2(t.position.x + 12.0, t.position.y + 72.0))
		s.Resize(Vector2(t.size.x - 34.0, ROW_H))

# A slot's equipment to choose from, over the panel's right part.
func _lay_models():
	var p := _picked_rect()
	var x := p.position.x + 12.0 + PHOTO.x + 16.0
	var r := Rect2(x - 8.0, TOP + 38.0, p.end.x - x, TB - 46.0)
	_put(el.get('back_button'), Vector2(r.end.x - 130.0, r.position.y + 8.0), Vector2(120, 28))
	var l = el.get('list')
	if l != null:
		_put(l, Vector2(r.position.x + 10.0, r.position.y + 46.0))
		l.Resize(Vector2(r.size.x - 30.0, r.size.y - 54.0))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'designer': _draw_designer()
		'picker': _draw_table_over()
		'builder': _draw_builder()
		'selected': _draw_selected()
		'models': _draw_models()
		'row': _draw_row()
		'design': _draw_design()
		'model': _draw_model()
		'choice': _draw_choice()
		'desc':
			var line: String = _txt('selected_plane_description')
			_text(text_font, _clip(text_font, line, _list_width() - 8.0, 15), Vector2(2, 16), 15, REST)

func _draw_page(title: String):
	var right := _right()
	_lay_plate('Page', Rect2(-EDGE, -4.0, right + EDGE, _foot() + 40.0))
	_text(mono, words['OPENHOI_LOBBY_BLACK_ICE'] + '  /  ' + words['OPENHOI_BUILD_PRODUCTION'].to_upper(), Vector2(28, 26), 11, DIM, 4.0)
	_text(stencil, title.to_upper(), Vector2(26, 66), 44, WHITE, 2.0)
	draw_line(Vector2(28, 74), Vector2(28 + 64.0 * sweep, 74), RED, 2.0)
	# Back to the production page.
	var cr := _r('cancel')
	if cr.size.x > 0.0:
		var t: float = light.get('cancel', 0.0)
		_key(cr, '', t, false, _st('cancel').get('held', false))
		var lift := 1.5 * t
		_chevron(Vector2(cr.position.x + 18.0, cr.get_center().y - lift), -1.0, REST.lerp(LIT, t))
		var back: String = words['OPENHOI_BUILD_PRODUCTION'].to_upper()
		_text(mono, back, Vector2(cr.position.x + 34.0, cr.get_center().y + 4.5 - lift), _fit(mono, back, cr.size.x - 44.0, 13, 8, 2.0), REST.lerp(WHITE, t), 2.0)

func _draw_order(index: String):
	var r := _order_rect()
	_section(r, index, words['OPENHOI_BUILD_ORDER'], '', sweep)
	var x := r.position.x + 12.0
	var w := r.size.x - 24.0
	for row in [['serial_label', 'serial_value', 'serial_minus', 'serial_plus', r.position.y + 44.0],
			['paralell_label', 'paralell_value', 'parallel_minus', 'parallell_plus', r.position.y + 78.0]]:
		var y: float = row[4]
		var lw: String = _txt(row[0]).to_upper()
		_text(mono, lw, Vector2(x + 2.0, y + 19.0), _fit(mono, lw, w - 140.0, 12, 8, 2.0), REST, 2.0)
		_recess(Rect2(x + w - 92.0, y, 60.0, 28.0), 4.0)
		_text(mono, _txt(row[1]), Vector2(x + w - 62.0, y + 20.0), 16, WHITE, 0.5, 1)
		_pm(row[2], false)
		_pm(row[3], true)
	# The build time, the IC and the manpower as tiles; the IC's edge lit as the order can be paid for.
	var lamp := DIM
	for i in range(LIGHTS.size()):
		if _st(LIGHTS[i]).get('shown', false):
			lamp = [GOOD, MID, BAD][i]
	var tw := (w - 16.0) / 3.0
	var y2 := r.position.y + 116.0
	for i in range(3):
		var n: String = ['build_time', 'ic_cost', 'mp_cost'][i]
		var t := Rect2(x + i * (tw + 8.0), y2, tw, 50.0)
		_tile(t)
		if i == 1:
			draw_rect(Rect2(t.position.x, t.position.y + 5.0, 3.0, t.size.y - 10.0), lamp)
		var lw2: String = _txt(n + '_label').to_upper()
		_text(mono, lw2, Vector2(t.position.x + 10.0, t.position.y + 15.0), _fit(mono, lw2, tw - 16.0, 9, 6, 1.5), DIM, 1.5)
		var raw: String = _st(n + '_value').get('text', '')
		var fig := _plain(raw)
		_text(mono, fig, Vector2(t.position.x + 10.0, t.position.y + 39.0), _fit(mono, fig, tw - 16.0, 18, 10, 0.5), _tone(raw, WHITE), 0.5)
	# What building it teaches: the practicals gained.
	var py := r.position.y + 174.0
	var pw: String = words['OPENHOI_BUILD_PRACTICALS'].to_upper()
	_text(mono, pw, Vector2(x + 2.0, py + 18.0), _fit(mono, pw, 104.0, 10, 7, 2.0), DIM, 2.0)
	_recess(Rect2(x + 110.0, py - 2.0, w - 110.0, 54.0), 6.0, 0.55)
	var imp: String = _txt('on_complete_impact')
	if imp != '' and _r('on_complete_icon').size.x > 0.0:
		_text(mono, imp, Vector2(x + 166.0, py + 30.0), 16, GOOD, 0.5)
	# The reserves or the carrier's air groups.
	for pair in [['as_reserves', 'reserves_label'], ['add_cag', 'add_cag_label']]:
		if el.has(pair[0]):
			draw_line(Vector2(x, r.position.y + 230.0), Vector2(x + w, r.position.y + 230.0), Color(1, 1, 1, 0.05), 1.0)
			_switch(pair[0], pair[1], w - 60.0)
	# Start production: a red plate.
	var ar := _r('accept')
	if ar.size.x > 0.0:
		var s := _st('accept')
		var t2: float = light.get('accept', 0.0)
		var off: bool = s.get('disabled', false)
		var lift := 2.0 * t2 - (1.0 if s.get('held', false) else 0.0)
		var k := Rect2(ar.position.x, ar.position.y - lift, ar.size.x, ar.size.y)
		draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 3.0 + lift), k.size), 10.0), Color(0, 0, 0, 0.45))
		var base := Color(0.07, 0.07, 0.075, 0.95) if off else Color(0.42, 0.06, 0.045, 0.98).lerp(Color(0.62, 0.09, 0.06, 0.99), t2)
		draw_colored_polygon(_cut(k, 10.0), base)
		draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.12 + 0.1 * t2))
		for j in range(5):
			draw_rect(Rect2(k.position.x, k.end.y - 5.0 - j * 4.0, k.size.x - 10.0, 4.0), Color(1.0, 0.36, 0.12, (0.04 + 0.06 * t2) * (1.0 - j / 5.0)))
		var word: String = _plain(s.get('text', '')).to_upper()
		_text(stencil, word, Vector2(k.get_center().x, k.get_center().y + 9.0), _fit(stencil, word, k.size.x - 40.0, 24, 14, 2.0), OFF if off else WHITE, 2.0, 1)

func _draw_designer():
	_draw_page(words['OPENHOI_BUILD_DIVISION'])
	var d := _division_rect()
	_section(d, '01', words['OPENHOI_BUILD_DESIGN'], '', sweep)
	_recess(Rect2(d.position.x + 12.0, TOP + 44.0, 200.0, 136.0), 8.0, 0.7)
	# How many brigades of how many allowed, over the division's list.
	var size: String = _txt('size_value')
	var allowed: String = _txt('allowed_value')
	var bw: String = words['OPENHOI_BUILD_BRIGADES'].to_upper()
	_text(mono, bw, Vector2(d.position.x + 226.0, TOP + 62.0), 10, DIM, 2.0)
	_text(mono, size + ' / ' + allowed, Vector2(d.end.x - 14.0, TOP + 63.0), 16, WHITE, 0.5, 2)
	_rail('brigade_queue')
	var tn: String = _txt('terrainbonusname')
	if tn != '':
		_text(mono, tn.to_upper(), Vector2(d.position.x + 48.0, TOP + 265.0), 11, REST, 2.0)
	# Combined arms.
	var c := _combined_rect()
	_section(c, '02', words['OPENHOI_BUILD_COMBINED'], '', sweep)
	for g in range(CA_GROUPS.size()):
		var y := TOP + 56.0 + g * 48.0
		var gw: String = _txt(CA_GROUPS[g][0]).to_upper()
		_text(mono, gw, Vector2(c.position.x + 12.0, y + 19.0), _fit(mono, gw, 98.0, 9, 6, 1.5), DIM, 1.5)
		draw_line(Vector2(c.position.x + 12.0, y + 38.0), Vector2(c.end.x - 12.0, y + 38.0), Color(1, 1, 1, 0.035), 1.0)
	var bonus_raw: String = _st('combined_arms_bonus_value').get('text', '')
	var bonus := _plain(bonus_raw)
	_text(mono, words['OPENHOI_BUILD_BONUS'].to_upper(), Vector2(c.position.x + 12.0, TOP + TB - 16.0), 9, DIM, 2.0)
	_text(stencil, bonus, Vector2(c.end.x - 14.0, TOP + TB - 12.0), 28, _tone(bonus_raw, WHITE), 1.0, 2)
	# Templates.
	var t := _templates_rect()
	_section(t, '03', words['OPENHOI_BUILD_TEMPLATES'], '', sweep)
	for i in range(12):
		var n := 'divdesign_button' + str(i + 1)
		var s := _st(n)
		var word: String = _plain(s.get('text', ''))
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var tt: float = light.get(n, 0.0)
		var empty := word == '' or word.begins_with('PW_TEMPLATE') or word.begins_with('Template')
		_key(r, '', tt, s.get('disabled', false), s.get('held', false))
		var lift := 1.5 * tt - (1.0 if s.get('held', false) else 0.0)
		_text(text_font, _clip(text_font, word, r.size.x - 16.0, 14), Vector2(r.position.x + 8.0, r.get_center().y + 5.0 - lift), 14, DIM if empty else REST.lerp(WHITE, tt))
	_key_for('save_template', '', true)
	_draw_order('04')
	_draw_table(words['OPENHOI_BUILD_BRIGADES'], '05')
	# The division's totals on the table's pinned line, under the columns' heads.
	if Engine.has_meta('bi_build_pin'):
		var pin: Rect2 = Engine.get_meta('bi_build_pin')
		var inv := get_global_transform().affine_inverse()
		var at: Vector2 = inv * pin.position
		var line := Rect2(at, pin.size)
		draw_rect(line, Color(0.16, 0.07, 0.06, 0.55))
		draw_rect(Rect2(line.position.x, line.position.y, 3.0, line.size.y), LIT)
		var lw: String = (_txt('Div stats') if el.has('Div stats') else words['OPENHOI_BUILD_TOTALS']).to_upper()
		_text(mono, lw, Vector2(line.position.x + 14.0, line.position.y + 20.0), _fit(mono, lw, NAME_W - 24.0, 11, 8, 2.0), WHITE, 2.0)
		var cols: Dictionary = Engine.get_meta('bi_build_cols', {})
		for n in TOTALS:
			if not cols.has(n):
				continue
			var x: float = (inv * Vector2(cols[n], 0)).x
			var raw: String = _st(n + '_value').get('text', '')
			var fig := _plain(raw)
			_text(mono, fig, Vector2(x, line.position.y + 20.0), _fit(mono, fig, _pitch() - 4.0, 12, 8), _tone(raw, WHITE), 0.0, 1)

func _draw_builder():
	var title: String = words['OPENHOI_BUILD_BRIGADE']
	var table: String = words['OPENHOI_BUILD_BRIGADES']
	if TYPE == 'air':
		title = words['OPENHOI_BUILD_AIR']
		table = words['OPENHOI_BUILD_WINGS']
	elif TYPE == 'ship':
		title = words['OPENHOI_BUILD_SHIP']
		table = words['OPENHOI_BUILD_SHIPS']
	_draw_page(title)
	var p := _picked_rect()
	_section(p, '01', words['OPENHOI_BUILD_SELECTED'], '', sweep)
	_recess(Rect2(p.position.x + 12.0, TOP + 44.0, PHOTO.x, PHOTO.y), 8.0, 0.7)
	_draw_order('02')
	_draw_table(table, '03')

# The table: its well, the columns' bands, the pinned line's recess; drawn by the page's owner, under the rows.
func _draw_table(title: String, index: String):
	var t := _table_rect()
	_section(t, index, title, '', sweep)
	var hy := t.position.y + 42.0
	_text(mono, words['OPENHOI_BUILD_TYPE'].to_upper(), Vector2(t.position.x + 12.0 + 76.0, hy + 16.0), 10, DIM, 2.0)
	if KIND == 'builder':
		_draw_heads_light()
	for i in range(SORTS.size()):
		if i % 2 == 1:
			draw_rect(Rect2(_column_x(i) - _pitch() / 2.0, hy + 30.0, _pitch(), t.end.y - hy - 40.0), Color(1, 1, 1, 0.018))
	draw_line(Vector2(t.position.x + 12.0, hy + 28.0), Vector2(t.end.x - 22.0, hy + 28.0), Color(1, 1, 1, 0.06), 1.0)
	var pin := Rect2(t.position.x + 12.0, t.position.y + 72.0, t.size.x - 34.0, ROW_H)
	draw_rect(pin.grow(2.0), Color(SLOT, 0.8))
	if KIND == 'builder' and _picked_name() == '':
		_text(mono, words['OPENHOI_BUILD_NONE'].to_upper(), Vector2(pin.position.x + 14.0, pin.position.y + 20.0), 10, DIM, 2.0)
	_rail('queue')

# The heads under the pointer lit, the column's band under them: drawn by whichever window holds the heads.
func _draw_heads_light():
	var hy := _table_rect().position.y + 42.0
	for i in range(SORTS.size()):
		var tt: float = light.get('sort_' + SORTS[i], 0.0)
		if tt > 0.01:
			var x := _column_x(i)
			draw_rect(Rect2(x - _pitch() / 2.0 + 1.0, hy - 4.0, _pitch() - 2.0, 30.0), Color(0.16, 0.07, 0.06, 0.6 * tt))
			draw_rect(Rect2(x - _pitch() / 2.0 + 1.0, hy + 25.0, _pitch() - 2.0, 1.0), Color(LIT, tt))

# The designer's table window, over the designer's page: the heads' light and the list's rail.
func _draw_table_over():
	_draw_heads_light()
	_rail('queue')

# The panel of the type picked: its name large, its picture framed.
func _draw_selected():
	var p := _picked_rect()
	var x := p.position.x + 12.0 + PHOTO.x + 16.0
	for n in ['selected_ship_label', 'selected_plane_label', 'selected_brigade_label']:
		if el.has(n):
			var name: String = _txt(n).to_upper()
			if name == '':
				name = words['OPENHOI_BUILD_NONE'].to_upper()
				_text(mono, name, Vector2(x, TOP + 66.0), _fit(mono, name, p.end.x - 12.0 - x, 12, 8, 2.0), DIM, 2.0)
			else:
				_text(stencil, name, Vector2(x, TOP + 70.0), _fit(stencil, name, p.end.x - 12.0 - x, 28, 16, 1.5), WHITE, 1.5)
	if el.has('models'):
		_text(mono, words['OPENHOI_BUILD_MODELS'].to_upper(), Vector2(x, TOP + 90.0), 9, DIM, 2.0)
		_rail('models')
	for n in ['selected_plane_desc_list', 'selected_brigade_description_list']:
		_rail(n)
	if el.has('selected_brigade_description'):
		_draw_lines(_st('selected_brigade_description').get('text', ''), Rect2(x, TOP + 96.0, p.end.x - 12.0 - x, TB - 108.0))

# Lines of 'what : how far', in as many columns as the room takes: the name dim, the level in the colour it is written in,
# none greyed.
func _draw_lines(raw: String, r: Rect2):
	var lines := []
	for l in raw.split(char(10)):
		if _plain(l) != '':
			lines.append(l)
	if lines.is_empty():
		return
	var step := 16.0
	var per := int(max(1.0, floor(r.size.y / step)))
	var cols := int(ceil(lines.size() / float(per)))
	var cw: float = r.size.x / max(cols, 1)
	for i in range(lines.size()):
		var at := Vector2(r.position.x + (i / per) * cw, r.position.y + 12.0 + (i % per) * step)
		var line: String = lines[i]
		var cut := line.find(' : ')
		var name := _plain(line.substr(0, cut)) if cut >= 0 else _plain(line)
		var value := _plain(line.substr(cut + 3)) if cut >= 0 else ''
		var vcol := _tone(line.substr(cut + 3), REST) if cut >= 0 else REST
		if value == 'No':
			vcol = OFF
		var vw := _width(mono, value, 11, 0.0)
		_text(text_font, _clip(text_font, name, cw - vw - 22.0, 13), at, 13, DIM.lerp(REST, 0.4))
		_text(mono, value, Vector2(at.x + cw - 12.0, at.y), 11, vcol, 0.0, 2)

func _draw_models():
	var p := _picked_rect()
	var x := p.position.x + 12.0 + PHOTO.x + 16.0
	var r := Rect2(x - 8.0, TOP + 38.0, p.end.x - x, TB - 46.0)
	draw_colored_polygon(_cut(Rect2(r.position + Vector2(0, 4), r.size), 10.0), Color(0, 0, 0, 0.5))
	draw_colored_polygon(_cut(r, 10.0), Color(0.06, 0.062, 0.07, 0.99))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.08))
	draw_rect(Rect2(r.position.x, r.position.y + 8.0, 3.0, 22.0), RED)
	var name: String = _txt('name').to_upper()
	_text(stencil, name, Vector2(r.position.x + 14.0, r.position.y + 29.0), _fit(stencil, name, r.size.x - 170.0, 22, 13, 1.5), WHITE, 1.5)
	_key_for('back_button')
	_rail('list')

# A table's row: its counter, its name, its figures under the columns' heads; the picked one lit.
func _draw_row():
	var w := row_w
	var row := Rect2(0, 0, w, ROW_H)
	var name: String = _txt('name')
	var picked: bool = _pinned() or (name != '' and name == Engine.get_meta('bi_build_picked', ''))
	var t: float = light.get('select', 0.0)
	if picked:
		draw_rect(row, Color(0.17, 0.065, 0.055, 0.6))
		draw_rect(Rect2(0, 0, 3, ROW_H), LIT)
	_strip(row, t if not picked else 0.0)
	_text(text_font, _clip(text_font, name, NAME_W - 64.0, 15), Vector2(52, 20), 15, WHITE if picked else REST.lerp(WHITE, t))
	var cols: Dictionary = Engine.get_meta('bi_build_cols', {})
	var inv := get_global_transform().affine_inverse()
	var pitch: float = PITCH_MOST
	if cols.size() > 1:
		var xs := cols.values()
		xs.sort()
		pitch = float(xs[1]) - float(xs[0])
	for n in el:
		if not cols.has(n):
			continue
		var raw: String = _st(n).get('text', '')
		var fig := _plain(raw)
		if fig == '':
			continue
		var x: float = (inv * Vector2(cols[n], 0)).x
		_text(mono, fig, Vector2(x, 20), _fit(mono, fig, pitch - 4.0, 12, 8), _tone(raw, REST.lerp(WHITE, max(t, 1.0 if picked else 0.0))), 0.0, 1)

func _draw_design():
	var w := row_w
	var t: float = light.get('cancel', 0.0)
	_strip(Rect2(0, 0, w, ROW_H), t * 0.6)
	_text(text_font, _clip(text_font, _txt('name'), w - 96.0, 15), Vector2(52, 20), 15, REST.lerp(WHITE, t))
	var xr := _r('cancel')
	if xr.size.x > 0.0:
		_key(xr, '', t, false, _st('cancel').get('held', false))
		var c := xr.get_center() - Vector2(0, 1.5 * t)
		var xc := Color(BAD, 0.7).lerp(LIT.lightened(0.2), t)
		draw_line(c + Vector2(-4.5, -4.5), c + Vector2(4.5, 4.5), xc, 2.0)
		draw_line(c + Vector2(-4.5, 4.5), c + Vector2(4.5, -4.5), xc, 2.0)

func _draw_model():
	var w := row_w
	var t: float = light.get('select', 0.0)
	_strip(Rect2(0, 0, w, 40), t * 0.5)
	var title: String = _txt('title').to_upper()
	_text(mono, _clip(mono, title, w - 116.0, 9), Vector2(8, 14), 9, DIM, 1.5)
	_text(text_font, _clip(text_font, _txt('name'), w - 116.0, 15), Vector2(8, 33), 15, REST.lerp(WHITE, t))
	_key_for('select', words['OPENHOI_BUILD_CHANGE'].to_upper())

func _draw_choice():
	var w := row_w
	var t: float = light.get('change', 0.0)
	var current: bool = _st('current_model').get('shown', false)
	var row := Rect2(0, 0, w, 72)
	if current:
		draw_rect(row, Color(0.17, 0.065, 0.055, 0.6))
		draw_rect(Rect2(0, 2, 3, 68), LIT)
	_strip(row, t if not current else 0.0)
	_text(text_font, _clip(text_font, _txt('name'), w - 20.0, 15), Vector2(12, 20), 15, WHITE if current else REST.lerp(WHITE, t))
	var raw: String = _st('effect').get('text', '')
	var lines := _wrap(text_font, _plain(raw), w - 24.0, 13)
	for i in range(min(lines.size(), 3)):
		_text(text_font, lines[i], Vector2(12, 38.0 + i * 15.0), 13, DIM.lerp(REST, 0.5))
'''

SCRIPT = HEAD + KIT + PART


def gd_bare(name):
    return node(name, meta={'openhoi_element': '"bare"'})


def gd_shown(name, extra=None):
    meta = {'openhoi_element': 'true'}
    meta.update(extra or {})
    return node(name, meta=meta)


def gd_list(name):
    return node(name, meta={'openhoi_element': 'true', 'openhoi_bar': '"bare"'})


def plate(name):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']) + '\n\n'


ORDER = ['build_time_label', 'build_time_value', 'ic_cost_label', 'ic_cost_value', 'mp_cost_label', 'mp_cost_value',
         'serial_label', 'serial_value', 'serial_minus', 'serial_plus', 'paralell_label', 'paralell_value',
         'parallel_minus', 'parallell_plus', 'accept', 'cancel', 'selected_brigade_green', 'selected_brigade_orange',
         'selected_brigade_red', 'practicals']


def bodies():
    designer = plate('Page') + ''.join(gd_bare(n) for n in ORDER)
    designer += ''.join(gd_bare(n) for n in ['divdesign_button%d' % i for i in range(1, 13)] + ['save_template'])
    designer += ''.join(gd_bare(n) for n in ['size_label', 'size_value', 'allowed_label', 'allowed_value', 'Div stats',
                                             'combined_arms', 'ca_headquarters', 'ca_manoeuvre', 'ca_fire_support',
                                             'ca_support', 'ca_battlegroups', 'combined_arms_bonus_value',
                                             'as_reserves', 'reserves_label', 'terrainbonusname'])
    designer += ''.join(gd_bare(n + '_value') for n in TOTALS)
    designer += ''.join(gd_shown('combined_arms_indicator_%d' % i) for i in range(1, 20))
    designer += gd_shown('selected_photo') + gd_shown('terrainbonus') + gd_list('brigade_queue')
    designer += gd_shown('on_complete_box', {'openhoi_size': 'Vector2(236, 50)'})
    picker = gd_shown('sort_prio') + ''.join(gd_shown('sort_' + n) for n in LAND) + gd_list('queue')

    def builder(kind_sorts, extra, panel):
        b = plate('Page') + ''.join(gd_bare(n) for n in ORDER + ['on_complete_impact', 'on_complete_frame'] + extra)
        b += gd_shown('on_complete_icon') + gd_shown('sort_prio') + ''.join(gd_shown('sort_' + n) for n in kind_sorts)
        b += gd_list('queue') + gd_shown(panel)
        return b

    def selected(photo, label, more):
        return gd_shown(photo) + gd_bare('model_overlay') + gd_bare(label) + gd_list('stats_pos') + more

    def row(stats):
        return gd_bare('select') + gd_shown('counter_type') + gd_bare('counter_size') + gd_bare('name') + \
            ''.join(gd_bare(n) for n in stats)

    return {
        'designer': designer, 'picker': picker,
        'ship': builder(SHIP, ['add_cag', 'add_cag_label'], 'selected_ship_window'),
        'air': builder(AIR, [], 'selected_air_window'),
        'brigade': builder(LAND, ['as_reserves', 'reserves_label'], 'selected_brigade_window'),
        'sel_ship': selected('selected_ship_photo', 'selected_ship_label', gd_list('models') +
                             gd_shown('shipbuild_model_selection')),
        'sel_air': selected('selected_plane_photo', 'selected_plane_label', gd_list('selected_plane_desc_list')),
        'sel_brigade': selected('selected_brigade_photo', 'selected_brigade_label',
                                gd_list('selected_brigade_description_list') +
                                gd_bare('selected_brigade_description')),
        'models': gd_bare('name') + gd_list('list') + gd_bare('back_button'),
        'row_land': row(LAND), 'row_air': row(AIR), 'row_ship': row(SHIP),
        'design': gd_bare('selected_brigade_frame') + gd_shown('counter_type') + gd_bare('counter_size') +
        gd_bare('name') + gd_bare('cancel'),
        'model': gd_bare('ship_column') + gd_bare('select') + gd_bare('title') + gd_bare('name'),
        'choice': gd_bare('change') + gd_bare('current_model') + gd_bare('name') + gd_bare('effect'),
        'desc': gd_bare('selected_plane_description'),
    }


def gd_array(items):
    return '[' + ', '.join("'%s'" % i for i in items) + ']'


SCENES = [
    # window, file, kind, type, sorts, body, root size, what
    ('division_designer', 'build_designer.tscn', 'designer', '', LAND, 'designer', None, 'The division designer'),
    ('brigade_picker', 'build_picker.tscn', 'picker', '', LAND, 'picker', None, 'The division designer\'s table of brigades'),
    ('ship_builder_window', 'build_ship.tscn', 'builder', 'ship', SHIP, 'ship', None, 'The ship builder'),
    ('air_builder_window', 'build_air.tscn', 'builder', 'air', AIR, 'air', None, 'The air builder'),
    ('brigade_builder_window', 'build_brigade.tscn', 'builder', 'brigade', LAND, 'brigade', None, 'The brigade builder'),
    ('selected_ship_window', 'build_sel_ship.tscn', 'selected', 'ship', SHIP, 'sel_ship', None, 'The ship builder\'s panel'),
    ('selected_air_window', 'build_sel_air.tscn', 'selected', 'air', AIR, 'sel_air', None, 'The air builder\'s panel'),
    ('selected_brigade_window', 'build_sel_brigade.tscn', 'selected', 'brigade', LAND, 'sel_brigade', None,
     'The brigade builder\'s panel'),
    ('shipbuild_model_selection', 'build_models.tscn', 'models', 'ship', SHIP, 'models', None,
     'A ship\'s slot\'s equipment to choose from'),
    ('brigade_entry_2', 'build_row_land.tscn', 'row', '', LAND, 'row_land', 'Vector2(900, 30)', 'A brigade\'s row'),
    ('brigade_entry_3', 'build_row_brigade.tscn', 'row', '', LAND, 'row_land', 'Vector2(900, 30)', 'A brigade\'s row'),
    ('build_air_entry', 'build_row_air.tscn', 'row', '', AIR, 'row_air', 'Vector2(900, 30)', 'An air wing\'s row'),
    ('build_ship_entry', 'build_row_ship.tscn', 'row', '', SHIP, 'row_ship', 'Vector2(900, 30)', 'A ship\'s row'),
    ('brigade_entry', 'build_design.tscn', 'design', '', LAND, 'design', 'Vector2(300, 30)', 'A brigade of the division'),
    ('shipbuild_model_entry', 'build_model.tscn', 'model', '', SHIP, 'model', 'Vector2(500, 40)', 'A ship\'s slot'),
    ('shipbuild_possible_model_entry', 'build_choice.tscn', 'choice', '', SHIP, 'choice', 'Vector2(500, 72)',
     'An equipment to choose for a slot'),
    ('air_desc_entry', 'build_desc.tscn', 'desc', '', AIR, 'desc', 'Vector2(500, 20)', 'A line of an air wing\'s words'),
]

WORDS = [
    ('OPENHOI_BUILD_DIVISION', 'New division'), ('OPENHOI_BUILD_AIR', 'New air wing'),
    ('OPENHOI_BUILD_SHIP', 'New flotilla'), ('OPENHOI_BUILD_BRIGADE', 'New brigade'),
    ('OPENHOI_BUILD_PRODUCTION', 'Production'), ('OPENHOI_BUILD_DESIGN', 'Division'),
    ('OPENHOI_BUILD_COMBINED', 'Combined arms'), ('OPENHOI_BUILD_TEMPLATES', 'Templates'),
    ('OPENHOI_BUILD_ORDER', 'Order'), ('OPENHOI_BUILD_BRIGADES', 'Brigades'), ('OPENHOI_BUILD_WINGS', 'Air wings'),
    ('OPENHOI_BUILD_SHIPS', 'Ships'), ('OPENHOI_BUILD_SELECTED', 'Selected'), ('OPENHOI_BUILD_TOTALS', 'Division'),
    ('OPENHOI_BUILD_CHANGE', 'Change'), ('OPENHOI_BUILD_MODELS', 'Equipment'),
    ('OPENHOI_BUILD_NONE', 'Pick a type from the table'), ('OPENHOI_BUILD_TYPE', 'Type'),
    ('OPENHOI_BUILD_BONUS', 'Bonus'), ('OPENHOI_BUILD_PRACTICALS', 'Practicals'), ('OPENHOI_BUILD_TERRAIN', 'Terrain'),
]


PROBE_ON = os.environ.get('BI_PROBE') == '1'


def probe(src):
    if not PROBE_ON:
        return src
    src = src.replace('func _draw():\n', 'func _draw():\n\tvar probe_t := Time.get_ticks_usec()\n\t_draw_probed()\n\tget_tree().root.set_meta(\'probe_draw\', get_tree().root.get_meta(\'probe_draw\', 0) + Time.get_ticks_usec() - probe_t)\n\nfunc _draw_probed():\n', 1)
    src = src.replace('func _process(delta):\n', 'func _process(delta):\n\tvar probe_t := Time.get_ticks_usec()\n\t_process_probed(delta)\n\tget_tree().root.set_meta(\'probe_proc\', get_tree().root.get_meta(\'probe_proc\', 0) + Time.get_ticks_usec() - probe_t)\n\nfunc _process_probed(delta):\n', 1)
    return src


def write(out, fname, kind, typ, sorts, body, size, what):
    src = SCRIPT.replace('@KIND@', kind).replace('@TYPE@', typ).replace('@SORTS@', gd_array(sorts))
    src = esc(probe(src.replace('@TOTALS@', gd_array(TOTALS)).replace('@WHAT@', what)))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_build"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_build")
{('metadata/openhoi_size = ' + size) if size else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    b = bodies()
    for window, fname, kind, typ, sorts, body, size, what in SCENES:
        write(out, fname, kind, typ, sorts, b[body], size, what)
    path = os.path.join(root, 'localisation/openhoi/builders.csv')
    lines = ["#The production screen's order windows' own words for OpenHOI3 (interface/openhoi/scenes/build_*.tscn, "
             "make_build_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN builders (make_build_scenes.py)'
    end = '# END builders'
    # Every copy of the block taken out, each up to its own end, before it is written again.
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (s[0], s[1])
                       for s in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(SCENES), 'scenes')


if __name__ == '__main__':
    main()
