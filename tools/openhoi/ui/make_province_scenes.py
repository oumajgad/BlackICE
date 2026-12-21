"""The province view as scenes (2026-12-20): the panel at the screen's lower left as the game has it, in our iron:

  the head      the province's name and the close key; above it, where the province has an underground, its strip
  the picture   the game's own picture of the province, its owner's flag over it (and the occupier's), its claims along
                its foot; beside it the ways out of it, one a line
  the buildings two columns of keys, one a building, each with its ten levels as pips - green working, orange built and
                idle, grey queued; a key that may not be pressed is dark
  the right     the weather; partisans, manpower, leadership, intelligence; the four resources and the strategic one;
                the allies asked to take it and the two keys for the allied objectives and the covert missions

Scenes written (interface/openhoi/scenes/):
  pv_view.tscn    province_view               pv_under.tscn   province_view/underground
  pv_covops.tscn  province_view/cov_ops       pv_bld.tscn     building_member
  pv_way.tscn     adj_member                  pv_op.tscn      cov_ops_mission_entry
  pv_coop.tscn    allied_coop_item

The view rises from the screen's foot as it is shown and sinks as it goes (no engine motion). The nested windows stand
where the file puts them; their scenes draw in the view's own coordinates, less their window's place.

Usage: python make_province_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@, drawn by OpenHOI3 from this scene instead of its window in interface/province_interface.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_province_scenes.py - change that, not this). The engine
# builds the elements it binds by name in the nodes of their names here: bare ones have their faces drawn by this script
# from how each stands (window.StateOf), the rest are the game's own pictures, moved into place.

const KIND := '@KIND@'
const W := 460.0          # the panel's width, from the screen's left edge
const TOPY := -262.0      # the panel's top, in the window's terms (the window stands 620 over the screen's foot)
const FOOT := 620.0
const BLD_H := 29.0
const WAY_H := 24.0
const FIG := [['partisans_icon', 'text_partisans'], ['icon_manpower', 'text_manpower'],
	['icon_leadership', 'text_leadership'], ['espionage', 'text_espionage']]
const RES := [['energy', 'text_energy'], ['metal', 'text_metal'], ['rare', 'text_raremat'], ['oil', 'text_oil']]
const PIP_COL := [Color(0, 0, 0, 0), Color(0.46, 0.8, 0.36), Color(0.95, 0.6, 0.22), Color(0.55, 0.56, 0.6)]

var rise := 0.0          # the panel rising in: one sunk out of sight, nought in place
var motion: Tween
var going := false
var lit_names := []
var last_sig := ''
var signs := {}          # a key's sign, lifted off the game's own picture of the key
var glyph: Shader
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_PV_WEATHER', 'OPENHOI_PV_PEOPLE', 'OPENHOI_PV_RESOURCES', 'OPENHOI_PV_BUILD',
		'OPENHOI_PV_WAYS', 'OPENHOI_PV_UNDERGROUND', 'OPENHOI_PV_ALLIES', 'OPENHOI_PV_COVOPS', 'OPENHOI_PV_CLAIMS',
		'OPENHOI_PV_NO_ALLIES'])
	glyph = load(w.ModFile('interface/openhoi/scenes/common/hud_glyph.gdshader'))
	if KIND == 'view' and is_visible_in_tree():
		_shown()

func _ready():
	_collect(self)
	match KIND:
		'view': lit_names = ['close_button', 'owner_flag', 'occupier_flag', 'open_cov_ops', 'set_cooperation']
		'under': lit_names = ['spawn_partisan', 'spawn_underground', 'underground_mission', 'close_button']
		'bld': lit_names = ['building_icon']
		'op': lit_names = ['selectbutton']
		'coop': lit_names = ['objective']

# A point of the view's own, in this scene's terms: the nested windows stand off the view's origin.
func _c(v: Vector2) -> Vector2:
	if KIND in ['under', 'covops']:
		return v - window.position
	return v

func _rc(r: Rect2) -> Rect2:
	return Rect2(_c(r.position), r.size)

# ---------------------------------------------------------------------------------------------------------------------
# Coming and going: the view rises from the screen's foot, and sinks back.

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	last_sig = ''
	laid = 0
	if KIND != 'view':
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
	if KIND != 'view':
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
	if KIND == 'view':
		_apply_rise()
		# The engine turns the owner's shield back on its side as it sets it: upright again, and laid out again.
		for n in ['owner_flag', 'occupier_flag']:
			if el.get(n) != null and el[n].rotation != 0.0:
				el[n].rotation = 0.0
				laid = 0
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
		'view':
			var s := ''
			for n in ['text_title', 'text_partisans', 'text_manpower', 'text_leadership', 'text_espionage', 'text_energy',
				'text_metal', 'text_raremat', 'text_oil', 'temperature_txt', 'cov_ops_points', 'strat_ressource']:
				s += String(_st(n).get('text', '')) + '|'
			return s + '%s|%s|%s|%s|%s|%s|%s|%s|%d|%s' % [_st('owner_flag').get('country', ''),
				_st('occupier_flag').get('shown', false), _st('occupier_flag').get('country', ''),
				_st('wind_status').get('value', 0.0), _st('coop_label').get('shown', false),
				_st('strategic_resource').get('shown', false), _st('adj').get('value', 0.0), _st('adj').get('shown', false),
				_held(), _st('cooperation_list').get('scrolls', false)]
		'under':
			return '%s|%s|%s|%s|%s|%s|%d' % [_txt('text_title'), _txt('text_supression'), _st('underground_status').get('value', 0.0),
				_st('spawn_partisan').get('disabled', false), _st('spawn_underground').get('disabled', false),
				_st('underground_mission').get('frame', 0), _held()]
		'covops':
			return '%s|%s' % [_txt('cov_ops_label'), _st('cov_ops_list').get('value', 0.0)]
		'bld':
			var p := ''
			for i in range(10):
				var s := _st('plupp_%d' % i)
				p += '%s%s' % [int(s.get('shown', false)), s.get('frame', 0)]
			return '%s|%s|%d' % [_st('building_icon').get('disabled', false), p, _held()]
		'way':
			return _txt('adj_text')
		'op':
			return '%s|%s|%d' % [_txt('selectbutton'), _st('selectbutton').get('disabled', false), _held()]
		'coop':
			return '%s|%s|%s|%d' % [_txt('country_name'), _st('objective').get('checked', false), _st('flag').get('country', ''), _held()]
	return ''

# ---------------------------------------------------------------------------------------------------------------------
# The panel's parts, in the view's own terms.

func _head_rect() -> Rect2:
	return Rect2(0, TOPY, W, 44)

func _pic_rect() -> Rect2:
	return Rect2(14, TOPY + 54.0, 290, 176)

func _ways_rect() -> Rect2:
	return Rect2(312, TOPY + 54.0, W - 312.0 - 12.0, 176)

func _bld_rect() -> Rect2:
	var y := TOPY + 244.0
	return Rect2(14, y, 318, FOOT - 12.0 - y)

func _side_rect() -> Rect2:
	var y := TOPY + 244.0
	return Rect2(342, y, W - 342.0 - 12.0, FOOT - 12.0 - y)

func _covops_rect() -> Rect2:
	return Rect2(W + 10.0, TOPY + 54.0, 260, 560)

func _under_rect() -> Rect2:
	return Rect2(0, TOPY - 62.0, W, 56)

# ---------------------------------------------------------------------------------------------------------------------
# Laying out.

func _lay_out():
	match KIND:
		'view': _lay_view()
		'under': _lay_under()
		'covops':
			var r := _covops_rect()
			var l = el.get('cov_ops_list')
			if l != null:
				_put(l, _c(r.position + Vector2(10.0, 44.0)))
				l.Resize(Vector2(r.size.x - 20.0 - 8.0, r.size.y - 54.0))
		'bld':
			_put(el.get('building_icon'), Vector2(0, 1), Vector2(50, BLD_H - 3.0))
			for i in range(10):
				_put(el.get('plupp_%d' % i), Vector2(56.0 + i * 10.0, 7.0), Vector2(8, 15))
		'way':
			_fit_in(el.get('adj_icon'), Rect2(0, 3, 18, 18))
		'op':
			_put(el.get('selectbutton'), Vector2(0, 1), Vector2(_row_w(), 28))
		'coop':
			_put(el.get('objective'), Vector2.ZERO, Vector2(_row_w(), 26))
			_put(el.get('flag'), Vector2(28, 4), Vector2(27, 18))

func _row_w() -> float:
	var p = window.get_parent()
	while p != null and p is Control and p.size.x < 120.0:
		p = p.get_parent()
	if p is Control:
		return p.size.x - 4.0
	return 190.0

func _lay_view():
	# Well past the screen's left edge and its foot, so that leant with the bar its ends never show.
	_lay_plate('Panel', Rect2(-120.0, TOPY, W + 120.0, FOOT - TOPY + 140.0))
	var h := _head_rect()
	# Clear of the plate's cut corner.
	_put(el.get('close_button'), Vector2(W - 30.0 - 36.0, TOPY + 9.0), Vector2(36, 32))
	var p := _pic_rect()
	var t = el.get('terrain')
	if t != null:
		# Under the scene's own drawing, so that the flags and the frame are drawn over it.
		t.get_parent().show_behind_parent = true
	if t != null and t.size.x > 0.0:
		# The picture fills its frame, cut at its edges rather than shrunk.
		var k: float = max(p.size.x / t.size.x, p.size.y / t.size.y)
		_put(t, p.get_center() - t.size * k / 2.0, t.size * k)
	# The file turns the owner's shield on its side; the scene draws the flag upright, so the button is turned back.
	for n in ['owner_flag', 'occupier_flag']:
		if el.get(n) != null:
			el[n].rotation = 0.0
	_put(el.get('owner_flag'), p.position + Vector2(10, 10), Vector2(72, 48))
	_put(el.get('occupier_flag'), p.position + Vector2(90, 18), Vector2(48, 32))
	_put(el.get('claims'), Vector2(p.position.x + 8.0, p.end.y - 30.0))
	var wr := _ways_rect()
	var ways = el.get('adj')
	if ways != null:
		_put(ways, wr.position + Vector2(6.0, 24.0))
		ways.Resize(Vector2(wr.size.x - 12.0 - 6.0, wr.size.y - 28.0))
	# The buildings: two columns under the picture.
	var b := _bld_rect()
	var cw: float = (b.size.x - 8.0) / 2.0
	for i in range(2):
		var l = el.get(['buildings_left', 'buildings_right'][i])
		if l != null:
			_put(l, b.position + Vector2(i * (cw + 8.0), 24.0))
			l.Resize(Vector2(cw, b.size.y - 24.0))
	# The right: the weather, the people, the resources, the allies and the keys.
	var s := _side_rect()
	var x: float = s.position.x
	var y: float = s.position.y + 24.0
	_fit_in(el.get('day_night'), Rect2(x, y, 28, 28))
	_fit_in(el.get('wind_icon'), Rect2(x + 34.0, y + 2.0, 24, 24))
	_put(el.get('wind_status'), Vector2(x + 62.0, y + 10.0), Vector2(s.size.x - 62.0 - 34.0, 8))
	_fit_in(el.get('ground_status_icon'), Rect2(s.end.x - 28.0, y, 28, 28))
	_fit_in(el.get('weather_icon'), Rect2(x, y + 34.0, 28, 28))
	_put(el.get('temperature_txt'), Vector2(x + 34.0, y + 36.0), Vector2(s.size.x - 34.0, 24))
	y += 92.0
	for i in range(FIG.size()):
		_fit_in(el.get(FIG[i][0]), Rect2(x, y + i * 32.0, 26, 26))
		_put(el.get(FIG[i][1]), Vector2(x + 34.0, y + i * 32.0), Vector2(s.size.x - 34.0, 26))
	y += 4.0 * 32.0 + 32.0
	for i in range(RES.size()):
		_fit_in(el.get(RES[i][0]), Rect2(x, y + i * 34.0, 28, 28))
		_put(el.get(RES[i][1]), Vector2(x + 34.0, y + i * 34.0), Vector2(s.size.x - 34.0, 28))
	y += 4.0 * 34.0 + 8.0
	_fit_in(el.get('strategic_resource'), Rect2(s.end.x - 34.0, y, 32, 32))
	var keys_y: float = s.end.y - 30.0
	_put(el.get('allied_cooperation'), Vector2(x, keys_y - 70.0))
	_put(el.get('set_cooperation'), Vector2(x, keys_y - 36.0), Vector2(s.size.x, 30))
	_put(el.get('open_cov_ops'), Vector2(x, keys_y), Vector2(s.size.x, 30))
	# The allies' list, out to the panel's right when it is open.
	var cr := _covops_rect()
	var cl = el.get('cooperation_list')
	if cl != null:
		_put(cl, cr.position + Vector2(10.0, 44.0))
		cl.Resize(Vector2(cr.size.x - 20.0 - 8.0, cr.size.y - 54.0))

func _lay_under():
	var u := _under_rect()
	var x: float = u.position.x + 12.0
	var cy: float = u.position.y + 26.0
	_put(el.get('spawn_partisan'), _c(Vector2(x, cy - 15.0)), Vector2(34, 30))
	_put(el.get('spawn_underground'), _c(Vector2(x + 40.0, cy - 15.0)), Vector2(34, 30))
	_fit_in(el.get('supression_icon'), _rc(Rect2(x + 84.0, cy - 11.0, 22, 22)))
	_put(el.get('underground_status'), _c(Vector2(x + 152.0, cy + 6.0)), Vector2(110, 6))
	_put(el.get('underground_mission'), _c(Vector2(u.end.x - 12.0 - 32.0 - 6.0 - 34.0, cy - 15.0)), Vector2(34, 30))
	_put(el.get('close_button'), _c(Vector2(u.end.x - 12.0 - 32.0, cy - 14.0)), Vector2(32, 28))

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	if window == null:
		return
	match KIND:
		'view': _draw_view()
		'under': _draw_under()
		'covops': _draw_covops()
		'bld': _draw_bld()
		'way': _draw_way()
		'op': _draw_op()
		'coop': _draw_coop()

func _close_key(n: String):
	var cr := _r(n)
	if cr.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	_key(cr, '', t, false, _st(n).get('held', false))
	var cc := cr.get_center() - Vector2(0, 1.5 * t)
	var xc := REST.lerp(WHITE, t)
	draw_line(cc + Vector2(-6, -6), cc + Vector2(6, 6), xc, 2.0)
	draw_line(cc + Vector2(-6, 6), cc + Vector2(6, -6), xc, 2.0)

func _sub(at: Vector2, word: String):
	_text(mono, word.to_upper(), at, 9, DIM, 2.0)

func _flag_at(n: String, r: Rect2, frame_col: Color):
	var s := _st(n)
	if not s.get('shown', false):
		return
	var flag = s.get('flag')
	draw_rect(r.grow(2.0), Color(0, 0, 0, 0.8))
	if flag != null:
		draw_texture_rect(flag, r, false)
	draw_rect(r.grow(2.0), frame_col.lerp(WHITE, 0.3 * light.get(n, 0.0)), false, 1.0)

func _draw_view():
	var h := _head_rect()
	draw_rect(Rect2(0, TOPY + 8.0, 3, 26), RED)
	var title: String = _txt('text_title').to_upper()
	_text(stencil, title, Vector2(16, TOPY + 35.0), _fit(stencil, title, W - 16.0 - 80.0, 28, 14, 1.6), WHITE, 1.6)
	draw_line(Vector2(14, TOPY + 46.0), Vector2(W - 14.0, TOPY + 46.0), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(14, TOPY + 46.0), Vector2(72, TOPY + 46.0), RED, 1.0)
	_close_key('close_button')
	# The picture's frame (the picture is the game's, laid under it) and the flags over it.
	var p := _pic_rect()
	draw_rect(p.grow(2.0), Color(1, 1, 1, 0.1), false, 1.0)
	var fr := _r('owner_flag')
	_flag_at('owner_flag', fr, Color(1, 1, 1, 0.3))
	_flag_at('occupier_flag', _r('occupier_flag'), LIT)
	# The ways out.
	var wr := _ways_rect()
	_recess(wr, 6.0, 0.75)
	_sub(Vector2(wr.position.x + 8.0, wr.position.y + 15.0), words['OPENHOI_PV_WAYS'])
	_rail('adj')
	# The buildings.
	var b := _bld_rect()
	_section_line(b, words['OPENHOI_PV_BUILD'])
	var s := _side_rect()
	_section_line(s, words['OPENHOI_PV_WEATHER'])
	var x: float = s.position.x
	var y: float = s.position.y + 24.0
	var wsr := _r('wind_status')
	if wsr.size.x > 0.0:
		draw_rect(wsr, Color(0, 0, 0, 0.6))
		draw_rect(Rect2(wsr.position, Vector2(wsr.size.x * float(_st('wind_status').get('value', 0.0)), wsr.size.y)), Color(0.6, 0.72, 0.85, 0.9))
	var tr := _r('temperature_txt')
	if tr.size.x > 0.0:
		var raw: String = _st('temperature_txt').get('text', '')
		_text(mono, _plain(raw), Vector2(tr.position.x, tr.position.y + 18.0), 17, _tone(raw, WHITE))
	y += 76.0
	_sub(Vector2(x, y), words['OPENHOI_PV_PEOPLE'])
	draw_line(Vector2(x, y + 5.0), Vector2(s.end.x, y + 5.0), Color(1, 1, 1, 0.06), 1.0)
	for f in FIG:
		_figure(f[1])
	y += 16.0 + 4.0 * 32.0 + 16.0
	_sub(Vector2(x, y), words['OPENHOI_PV_RESOURCES'])
	draw_line(Vector2(x, y + 5.0), Vector2(s.end.x, y + 5.0), Color(1, 1, 1, 0.06), 1.0)
	for r in RES:
		_figure(r[1])
	var st: String = _txt('strat_ressource')
	var sr := _r('strategic_resource')
	var sy: float = y + 16.0 + 4.0 * 34.0 + 8.0
	_recess(Rect2(x, sy - 2.0, s.size.x, 36.0), 5.0, 0.7)
	_text(text_font, _clip(text_font, st, s.size.x - 44.0, 15), Vector2(x + 6.0, sy + 21.0), 15, REST)
	# The allies asked, and the two keys.
	_key_for('set_cooperation', words['OPENHOI_PV_ALLIES'].to_upper(), _st('coop_label').get('shown', false), 12)
	var ck := _r('open_cov_ops')
	if ck.size.x > 0.0:
		var label: String = words['OPENHOI_PV_COVOPS'].to_upper() + '  ' + _txt('cov_ops_points')
		_key_for('open_cov_ops', label, false, 12)
	# The allies' list, when open.
	if _st('coop_label').get('shown', false):
		var cr := _covops_rect()
		_side_panel(cr, _txt('coop_label'))
		_rail('cooperation_list')
		var cl = el.get('cooperation_list')
		if cl != null and cl.Count == 0:
			_text(text_font, words['OPENHOI_PV_NO_ALLIES'], Vector2(cr.position.x + 12.0, cr.position.y + 64.0), 15, DIM)

func _side_panel(r: Rect2, title: String):
	draw_colored_polygon(_cut(Rect2(r.position + Vector2(4, 6), r.size), 12.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut(r, 12.0), Color(0.062, 0.064, 0.072, 0.97))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.08))
	draw_rect(Rect2(r.position.x, r.position.y + 8.0, 3.0, 22.0), RED)
	_text(stencil, title.to_upper(), Vector2(r.position.x + 12.0, r.position.y + 28.0), _fit(stencil, title.to_upper(), r.size.x - 24.0, 18, 11, 1.2), WHITE, 1.2)
	draw_line(Vector2(r.position.x + 10.0, r.position.y + 36.0), Vector2(r.end.x - 10.0, r.position.y + 36.0), Color(1, 1, 1, 0.06), 1.0)

# A part's head: a short red mark and its word, a hairline under it.
func _section_line(r: Rect2, word: String):
	_sub(Vector2(r.position.x, r.position.y + 12.0), word)
	draw_line(Vector2(r.position.x, r.position.y + 18.0), Vector2(r.end.x, r.position.y + 18.0), Color(1, 1, 1, 0.06), 1.0)
	draw_line(Vector2(r.position.x, r.position.y + 18.0), Vector2(r.position.x + 28.0, r.position.y + 18.0), RED, 1.0)

func _figure(n: String):
	var r := _r(n)
	if r.size.x <= 0.0 or not _st(n).get('shown', false):
		return
	var raw: String = _st(n).get('text', '')
	_text(mono, _plain(raw), Vector2(r.position.x, r.position.y + r.size.y * 0.5 + 7.0), 19, _tone(raw, WHITE))

# The underground's strip over the panel.
func _draw_under():
	var u := _rc(_under_rect())
	draw_colored_polygon(_cut(Rect2(u.position + Vector2(0, 4), u.size), 10.0), Color(0, 0, 0, 0.4))
	draw_colored_polygon(_cut(u, 10.0), Color(0.075, 0.045, 0.042, 0.97))
	draw_rect(Rect2(u.position, Vector2(u.size.x, 1.0)), Color(LIT, 0.5))
	for n in ['spawn_partisan', 'spawn_underground', 'underground_mission']:
		var r := _r(n)
		if r.size.x <= 0.0:
			continue
		var s := _st(n)
		_key(r, '', light.get(n, 0.0), s.get('disabled', false), s.get('held', false))
		_sign(n, r.grow(-3.0), s.get('disabled', false), light.get(n, 0.0))
	_close_key('close_button')
	var raw: String = _st('text_supression').get('text', '')
	var sr := _r('supression_icon')
	_text(mono, _plain(raw), Vector2(sr.end.x + 6.0, sr.position.y + 16.0), 14, _tone(raw, WHITE))
	var bar := _r('underground_status')
	if bar.size.x > 0.0:
		_sub(Vector2(bar.position.x, bar.position.y - 6.0), words['OPENHOI_PV_UNDERGROUND'])
		draw_rect(bar, Color(0, 0, 0, 0.6))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * float(_st('underground_status').get('value', 0.0)), bar.size.y)), LIT)

# A key's sign: the game's own picture of the key, its sign alone kept (hud_glyph), laid over the key the scene draws -
# white where the key may be pressed, dark where not.
func _sign(n: String, box: Rect2, off: bool, t := 0.0):
	var s := _st(n)
	var tex = s.get('picture')
	var sg: TextureRect = signs.get(n)
	if sg == null:
		sg = TextureRect.new()
		sg.mouse_filter = Control.MOUSE_FILTER_IGNORE
		sg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		sg.stretch_mode = TextureRect.STRETCH_SCALE
		var m := ShaderMaterial.new()
		m.shader = glyph
		sg.material = m
		add_child(sg)
		signs[n] = sg
	if sg.texture != tex:
		sg.texture = tex
	# The original key's sign fills its middle (its rim cut by the shader): the picture is drawn larger than the box, so
	# that the sign itself fills it.
	sg.size = box.size / Vector2(0.76, 0.66)
	sg.position = box.get_center() - sg.size * Vector2(0.5, 0.45)
	sg.self_modulate = Color(0.36, 0.36, 0.4, 0.9) if off else REST.lerp(WHITE, 0.4 + 0.6 * t)

func _draw_covops():
	var r := _rc(_covops_rect())
	draw_colored_polygon(_cut(Rect2(r.position + Vector2(4, 6), r.size), 12.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut(r, 12.0), Color(0.062, 0.064, 0.072, 0.97))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 1.0)), Color(1, 1, 1, 0.08))
	draw_rect(Rect2(r.position.x, r.position.y + 8.0, 3.0, 22.0), RED)
	var title: String = _txt('cov_ops_label').to_upper()
	_text(stencil, title, Vector2(r.position.x + 12.0, r.position.y + 28.0), _fit(stencil, title, r.size.x - 24.0, 18, 11, 1.2), WHITE, 1.2)
	draw_line(Vector2(r.position.x + 10.0, r.position.y + 36.0), Vector2(r.end.x - 10.0, r.position.y + 36.0), Color(1, 1, 1, 0.06), 1.0)
	_rail('cov_ops_list')

# A building: its key - the game's sign on iron, dark where it may not be built - and its ten levels.
func _draw_bld():
	var s := _st('building_icon')
	var r := _r('building_icon')
	if r.size.x <= 0.0:
		return
	var off: bool = s.get('disabled', false)
	var t: float = light.get('building_icon', 0.0)
	var held: bool = s.get('held', false)
	var k := Rect2(r.position.x, r.position.y - (1.0 * t - (1.0 if held else 0.0)), r.size.x, r.size.y)
	if off:
		draw_colored_polygon(_cut(k, 4.0), Color(0.03, 0.03, 0.034, 0.9))
		draw_rect(k, Color(1, 1, 1, 0.05), false, 1.0)
	else:
		draw_colored_polygon(_cut(k, 4.0), Color(0.2, 0.065, 0.055, 0.98).lerp(Color(0.34, 0.1, 0.08, 1.0), t))
		draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.12 + 0.1 * t))
		draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 4.0, k.end.y), Color(LIT, 0.6 + 0.4 * t), 1.0)
	_sign('building_icon', Rect2(k.position + Vector2(8, 4), k.size - Vector2(16, 8)), off, t)
	for i in range(10):
		var pr := Rect2(56.0 + i * 10.0, 7.0, 8.0, 15.0)
		var ps := _st('plupp_%d' % i)
		draw_rect(pr, Color(0, 0, 0, 0.55))
		if ps.get('shown', false):
			var f: int = clamp(int(ps.get('frame', 1)), 1, 3)
			draw_rect(pr.grow(-1.0), PIP_COL[f])
		else:
			draw_rect(pr, Color(1, 1, 1, 0.06), false, 1.0)

func _draw_way():
	_text(text_font, _clip(text_font, _txt('adj_text'), _row_w() - 26.0, 16), Vector2(26, 18), 16, REST)

# A covert mission: the whole row its key, its name in full where it fits.
func _draw_op():
	var r := _r('selectbutton')
	if r.size.x <= 0.0:
		return
	var s := _st('selectbutton')
	var off: bool = s.get('disabled', false)
	var t: float = light.get('selectbutton', 0.0)
	var k := Rect2(r.position.x, r.position.y, r.size.x, r.size.y - 2.0)
	draw_colored_polygon(_cut(k, 5.0), (Color(0.04, 0.04, 0.045, 0.8) if off else TILE).lerp(Color(0.16, 0.08, 0.07, 0.96), t))
	draw_rect(Rect2(k.position.x, k.position.y + 5.0, 2.0, k.size.y - 10.0), Color(LIT, 0.2 + 0.8 * t) if not off else Color(1, 1, 1, 0.06))
	var name: String = _txt('selectbutton')
	var px := _fit(text_font, name, k.size.x - 16.0, 14, 11)
	_text(text_font, _clip(text_font, name, k.size.x - 16.0, px), Vector2(k.position.x + 10.0, k.get_center().y + 5.0), px, OFF if off else REST.lerp(WHITE, t))

func _draw_coop():
	var w := _row_w()
	var on: bool = _st('objective').get('checked', false)
	var t: float = light.get('objective', 0.0)
	var r := Rect2(0, 0, w, 24)
	_strip(r, t)
	var box := Rect2(6, 5, 14, 14)
	draw_rect(box, Color(0, 0, 0, 0.7))
	draw_rect(box, Color(1, 1, 1, 0.15 + 0.3 * t), false, 1.0)
	if on:
		draw_rect(box.grow(-3.0), LIT)
	var flag = _st('flag').get('flag')
	if flag != null:
		draw_texture_rect(flag, Rect2(28, 4, 27, 18), false)
	_text(text_font, _clip(text_font, _txt('country_name'), w - 64.0, 14), Vector2(62, 18), 14, WHITE if on else REST)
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


ROW_SIZES = {'bld': 'Vector2(155, 29)', 'way': 'Vector2(120, 24)', 'op': 'Vector2(230, 32)', 'coop': 'Vector2(230, 28)'}


def write(out, fname, kind, what, body):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_pv"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_pv")
{('metadata/openhoi_size = ' + ROW_SIZES[kind]) if kind in ROW_SIZES else ''}

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


SCENES = [
    ('province_view', 'pv_view.tscn', 'view', 'The province view, at the screen\'s lower left'),
    ('province_view/underground', 'pv_under.tscn', 'under', 'The province view\'s underground'),
    ('province_view/cov_ops', 'pv_covops.tscn', 'covops', 'The province view\'s covert missions'),
    ('building_member', 'pv_bld.tscn', 'bld', 'A building of the province view'),
    ('adj_member', 'pv_way.tscn', 'way', 'A way out of the province'),
    ('cov_ops_mission_entry', 'pv_op.tscn', 'op', 'A covert mission'),
    ('allied_coop_item', 'pv_coop.tscn', 'coop', 'An ally asked to take the province'),
]


def bodies():
    view = plate('Panel')
    view += gd_shown('terrain')
    view += ''.join(gd_bare(n) for n in [
        'text_title', 'strat_ressource', 'text_energy', 'text_metal', 'text_raremat', 'text_oil', 'text_partisans',
        'text_manpower', 'text_leadership', 'text_espionage', 'cov_ops_points', 'coop_label', 'wind_status',
        'temperature_txt'])
    view += ''.join(gd_shown(n) for n in [
        'energy', 'metal', 'rare', 'oil', 'partisans_icon', 'icon_manpower', 'icon_leadership', 'espionage',
        'strategic_resource', 'day_night', 'wind_icon', 'weather_icon', 'ground_status_icon', 'claims',
        'allied_cooperation'])
    view += gd_list('buildings_left') + gd_list('buildings_right') + gd_list('adj') + gd_list('cooperation_list')
    view += gd_shown('underground') + gd_shown('cov_ops')
    view += ''.join(gd_bare(n) for n in ['owner_flag', 'occupier_flag', 'open_cov_ops', 'set_cooperation',
                                         'close_button'])
    out = {'view': view}
    out['under'] = gd_bare('text_title') + gd_bare('text_supression') + gd_bare('underground_status') + gd_shown(
        'supression_icon') + ''.join(gd_bare(n) for n in ['spawn_partisan', 'spawn_underground', 'underground_mission',
                                                          'close_button'])
    out['covops'] = gd_bare('cov_ops_label') + gd_list('cov_ops_list')
    out['bld'] = ''.join(gd_bare('plupp_%d' % i) for i in range(10)) + gd_bare('building_icon')
    out['way'] = gd_shown('adj_icon') + gd_bare('adj_text')
    out['op'] = gd_bare('selectbutton')
    out['coop'] = gd_bare('flag') + gd_bare('country_name') + gd_bare('objective')
    return out


WORDS = [
    ('OPENHOI_PV_WEATHER', 'Weather'), ('OPENHOI_PV_PEOPLE', 'People'), ('OPENHOI_PV_RESOURCES', 'Resources'),
    ('OPENHOI_PV_BUILD', 'Buildings'), ('OPENHOI_PV_WAYS', 'Ways'), ('OPENHOI_PV_UNDERGROUND', 'Underground'),
    ('OPENHOI_PV_ALLIES', 'Allied objectives'), ('OPENHOI_PV_COVOPS', 'Covert missions'),
    ('OPENHOI_PV_NO_ALLIES', 'No allies to ask'), ('OPENHOI_PV_CLAIMS', 'Claims'),
]


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/province.csv')
    lines = ["#The province view's own words for OpenHOI3 (interface/openhoi/scenes/pv_*.tscn, "
             "make_province_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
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
    begin = '# BEGIN province (make_province_scenes.py)'
    end = '# END province'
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
