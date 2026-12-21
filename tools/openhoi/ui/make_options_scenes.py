"""Writes the options window and the multiplayer menu as scenes, in the look of the main menu and the lobby.

    python make_options_scenes.py <BlackICE>/interface/openhoi/scenes

The options (settings.gui's menu_settings, and menu_settings_ingame, which the game menu opens: one scene for both) are a
slab of iron at the left over what is behind, blurred and darkened; a heading, the four tabs, the tab's rows on recessed
strips, Apply and Back. Each tab, and each window of rows the engine lays into one (openhoi_game_options,
openhoi_video_options), is a scene of its own, hosting the engine's elements by their names, bare, their faces drawn from
how they stand (scene_faces.FACES): steppers, sliders, switches, fields. The multiplayer menu (temp_frontend.gui's
multiplayer_menu, multiplayer_connect_menu, naming_window and the rows of found games) takes the same slab, its elements
moved there by their hosts.
"""
import sys
from scene_faces import FACES, esc, scene as write_scene

OUT = sys.argv[1]

COMMON = r'''
# ---------------------------------------------------------------- shared by the options and the multiplayer windows
var knob := {}           # each switch's knob, nought off to one on, sliding
var words_cache := {}

func _word(key: String) -> String:
	if not words_cache.has(key):
		words_cache[key] = window.Localise(key)
	return words_cache[key]

# A rectangle with its upper left and lower right corners cut, as the iron's plates are.
func _cut2(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(r.position.x + cut, r.position.y), Vector2(r.end.x, r.position.y),
		Vector2(r.end.x, r.end.y - cut), Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y),
		Vector2(r.position.x, r.position.y + cut)])

# A plate of iron standing out of the slab: its shadow, its face, light on its upper edge, a line along its foot.
func _plate(r: Rect2, fill: Color, edge: Color, t: float):
	draw_colored_polygon(_cut2(Rect2(r.position + Vector2(0, 3.0), r.size), 8.0), Color(0, 0, 0, 0.45))
	draw_colored_polygon(_cut2(r, 8.0), fill)
	draw_rect(Rect2(r.position + Vector2(8.0, 0), Vector2(r.size.x - 8.0, 1.0)), Color(1, 1, 1, 0.07 + 0.07 * t))
	draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 8.0, r.end.y), edge, 1.0)

func _fit(font: Font, s: String, px: int, least: int, room: float, spacing := 0.0) -> int:
	while px > least and _width(font, s, px, spacing) > room:
		px -= 1
	return px

# A heading in the mono face, a red mark before it: the lobby's section heads.
func _head(at: Vector2, number: int, words: String):
	draw_rect(Rect2(at.x, at.y - 11.0, 3.0, 14.0), LIT)
	_text(mono, '%02d' % number, Vector2(at.x + 10.0, at.y), 12, LIT, 2.0)
	_text(mono, words.to_upper(), Vector2(at.x + 44.0, at.y), 12, REST, 3.0)

# The faces these windows add to the lobby's, drawn over the strips.
func _draw_new():
	for h in hosts:
		var node: Node = h[0]
		var face: String = h[1]
		var s: Dictionary = _state_of(node)
		if not s.get('shown', false):
			continue
		var r := _rect(node)
		var t: float = light[node.name]
		var off: bool = s.get('disabled', false)
		var held: bool = s.get('held', false)
		var words := _plain(s.get('text', ''))
		match face:
			'rowlabel':
				_text(sans, words, Vector2(r.position.x, r.position.y + 20.0), 18, REST.lerp(WHITE, _row_light(r)), 0.0)
			'slider':
				var v: float = s.get('value', 0.0)
				var cy := r.get_center().y
				var x0 := r.position.x + 6.0
				var x1 := r.end.x - 6.0
				var xv := lerpf(x0, x1, v)
				draw_rect(Rect2(x0, cy - 2.0, x1 - x0, 4.0), Color(0.008, 0.008, 0.012, 0.95))
				draw_line(Vector2(x0, cy + 2.5), Vector2(x1, cy + 2.5), Color(1, 1, 1, 0.07), 1.0)
				draw_rect(Rect2(x0, cy - 1.0, xv - x0, 2.0), OFF if off else RED.lerp(LIT, t))
				for i in 11:
					var x := lerpf(x0, x1, i / 10.0)
					draw_line(Vector2(x, cy + 7.0), Vector2(x, cy + (11.0 if i % 5 == 0 else 9.0)), Color(1, 1, 1, 0.12 if x > xv else 0.3), 1.0)
				var lift := 2.0 * t + (1.0 if held else 0.0)
				var k := Rect2(xv - 6.0, cy - 12.0 - lift, 12.0, 24.0)
				draw_rect(Rect2(k.position + Vector2(1, 3 + lift), k.size), Color(0, 0, 0, 0.5))
				draw_rect(k, Color(0.16, 0.16, 0.17).lerp(Color(0.26, 0.21, 0.2), t))
				draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.2 + 0.2 * t))
				draw_rect(Rect2(k.position.x, k.end.y - 2.0, k.size.x, 2.0), OFF if off else LIT)
			'onoff':
				# A row of two values, on and off, shown as a checkbox where its next key is: a press turns it over.
				var vn = get_node_or_null(String(node.get_meta('value', '')))
				var on2 := false
				if vn != null:
					on2 = _plain(_state_of(vn).get('text', '')) == window.Localise('OPENHOI_OPT_ON')
				var box2 := Rect2(r.get_center() - Vector2(10, 10), Vector2(20, 20))
				draw_rect(Rect2(box2.position + Vector2(0, 2), box2.size), Color(0, 0, 0, 0.4))
				draw_rect(box2, Color(0.01, 0.01, 0.014, 0.95).lerp(Color(0.6, 0.075, 0.055, 0.98), 1.0 if on2 else 0.0))
				draw_rect(box2, OFF if off else DIM.lerp(LIT, max(t, 0.7 if on2 else 0.0)), false, 1.0)
				if on2:
					draw_polyline(PackedVector2Array([box2.position + Vector2(4.5, 10.5), box2.position + Vector2(8.5, 14.5), box2.position + Vector2(15.5, 5.5)]), WHITE, 2.5)
			'switch':
				# A checkbox: a square of iron, red with a tick drawn in when it is on.
				var on: bool = s.get('checked', false)
				var at: float = knob.get(node.name, 1.0 if on else 0.0)
				at = move_toward(at, 1.0 if on else 0.0, get_process_delta_time() * 8.0)
				knob[node.name] = at
				var box := Rect2(r.position.x + 2.0, r.position.y + 1.0, 20.0, 20.0)
				draw_rect(Rect2(box.position + Vector2(0, 2), box.size), Color(0, 0, 0, 0.4))
				var fill := Color(0.01, 0.01, 0.014, 0.95).lerp(Color(0.6, 0.075, 0.055, 0.98), 0.0 if off else at)
				draw_rect(box, fill)
				draw_rect(box, OFF if off else DIM.lerp(LIT, max(t, at * 0.7)), false, 1.0)
				if at > 0.01:
					var p0 := box.position + Vector2(4.5, 10.5)
					var p1 := box.position + Vector2(8.5, 14.5)
					var p2 := box.position + Vector2(15.5, 5.5)
					var first := clampf(at * 2.0, 0.0, 1.0)
					var second := clampf(at * 2.0 - 1.0, 0.0, 1.0)
					var ink := OFF if off else WHITE
					draw_line(p0, p0.lerp(p1, first), ink, 2.5)
					if second > 0.0:
						draw_line(p1, p1.lerp(p2, second), ink, 2.5)
			'field':
				_slot(r.grow_individual(6.0, 2.0, 6.0, 2.0), t)
				draw_rect(Rect2(r.position.x - 6.0, r.position.y - 2.0, 3.0, r.size.y + 4.0), RED.lerp(LIT, t))
			'well':
				var w := r.grow(8.0)
				draw_rect(w, Color(0.008, 0.008, 0.012, 0.82))
				draw_rect(Rect2(w.position, Vector2(w.size.x, 3.0)), Color(0, 0, 0, 0.6))
				draw_line(Vector2(w.position.x, w.end.y), Vector2(w.end.x, w.end.y), Color(1, 1, 1, 0.06), 1.0)
			'tab':
				var chosen: bool = s.get('chosen', false)
				var word := words.to_upper()
				var colour := WHITE if chosen else DIM.lerp(WHITE, t)
				_text(stencil, word, Vector2(r.position.x, r.position.y + 29.0), 24, colour, 2.0)
				var under: float = 1.0 if chosen else 0.4 * t
				if under > 0.01:
					draw_rect(Rect2(r.position.x, r.position.y + 37.0, _width(stencil, word, 24, 2.0) * (0.35 + 0.65 * under), 3.0), Color(LIT, under))
			'apply':
				var lift := 2.0 * t - (1.5 if held else 0.0)
				var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
				draw_rect(Rect2(k.position.x + 12.0, k.end.y + 3.0 + lift, k.size.x - 24.0, 8.0), Color(LIT, 0.14 * t))
				_plate(k, Color(0.44, 0.052, 0.038, 0.98).lerp(Color(0.66, 0.085, 0.06, 1.0), t), Color(1.0, 0.5, 0.4, 0.3 + 0.4 * t), t)
				var word := words.to_upper()
				var px := _fit(stencil, word, 26, 14, k.size.x - 30.0, 3.0)
				_text(stencil, word, Vector2(k.get_center().x, k.get_center().y + px * 0.37), px, WHITE, 3.0, true)
			'back':
				var tag := Rect2(r.position.x, r.get_center().y - 10.0, 36.0, 20.0)
				draw_rect(tag, Color(0.01, 0.01, 0.014, 0.9))
				draw_rect(tag, DIM.lerp(LIT, t), false, 1.0)
				_text(mono, 'ESC', Vector2(tag.get_center().x, tag.get_center().y + 4.0), 10, DIM.lerp(WHITE, t), 1.0, true)
				_text(stencil, words.to_upper(), Vector2(tag.end.x + 14.0, r.get_center().y + 9.0), 24, REST.lerp(WHITE, t), 2.0)
			'key2':
				var lift := 1.5 * t - (1.0 if held else 0.0)
				var k := Rect2(r.position + Vector2(0, -lift), r.size)
				_plate(k, Color(0.075, 0.077, 0.086, 0.97).lerp(Color(0.13, 0.095, 0.09, 0.98), t), Color(1, 1, 1, 0.04) if off else Color(LIT, 0.15 + 0.6 * t), t)
				if not off:
					draw_rect(Rect2(k.position.x, k.position.y + 8.0, 3.0, k.size.y - 8.0), RED.lerp(LIT, t))
				var word := words.to_upper()
				var px := _fit(stencil, word, 22, 13, k.size.x - 34.0, 2.0)
				_text(stencil, word, Vector2(k.position.x + 20.0, k.get_center().y + px * 0.37), px, OFF if off else REST.lerp(WHITE, t), 2.0)
			'gamerow':
				var on: bool = s.get('checked', false) or s.get('chosen', false)
				draw_rect(r, Color(0.03, 0.032, 0.038, 0.85).lerp(Color(0.14, 0.05, 0.045, 0.92), max(0.5 * t, 1.0 if on else 0.0)))
				if on:
					draw_rect(Rect2(r.position, Vector2(3.0, r.size.y)), LIT)
				_text(sans, words, Vector2(r.position.x + 12.0, r.position.y + 15.0), 15, WHITE if on else REST.lerp(WHITE, t))
			'dtitle':
				var word := words.to_upper()
				var px := _fit(stencil, word, 30, 16, r.size.x - 40.0, 2.0)
				_text(stencil, word, Vector2(r.get_center().x, r.position.y + 34.0), px, WHITE, 2.0, true)
			'head':
				_head(Vector2(r.position.x, r.position.y + 14.0), int(node.get_meta('number', 1)), words.trim_suffix(':'))

# How lit the strip a rectangle stands on is: the most any element on it is.
var row_lit := {}

func _row_light(r: Rect2) -> float:
	return row_lit.get(int(floor(r.get_center().y / 48.0)), 0.0)

# The rows' strips, under the faces: one across the panel for each row that shows anything, recessed, lit with a red mark at
# its left while the pointer is anywhere on it.
var row_t := {}

func _strips(left: float, right: float):
	var keys := {}
	for h in hosts:
		var s: Dictionary = _state_of(h[0])
		if not s.get('shown', false):
			continue
		var r := _rect(h[0])
		if r.size.y <= 0.0:
			continue
		var key := int(floor(r.get_center().y / 48.0))
		keys[key] = max(keys.get(key, 0.0), light[h[0].name])
	var mouse := get_local_mouse_position()
	var dt := get_process_delta_time()
	row_lit.clear()
	for key in keys:
		var band := Rect2(left, key * 48.0 + 3.0, right - left, 42.0)
		var want: float = max(keys[key], 1.0 if band.has_point(mouse) else 0.0)
		var t: float = row_t.get(key, 0.0)
		t += (want - t) * min(1.0, dt * 11.0)
		row_t[key] = t
		row_lit[key] = t
		draw_rect(band, Color(0.02, 0.021, 0.025, 0.5).lerp(Color(0.075, 0.042, 0.04, 0.62), t))
		draw_line(band.position, Vector2(band.end.x, band.position.y), Color(0, 0, 0, 0.5), 1.0)
		draw_line(Vector2(band.position.x, band.end.y), band.end, Color(1, 1, 1, 0.035 + 0.05 * t), 1.0)
		if t > 0.01:
			draw_rect(Rect2(band.position.x, band.position.y, 3.0, band.size.y), Color(LIT, t))
'''

TAB_MORE = COMMON + r'''
func _ready_more():
	# The options are quiet under the pointer: only the clicks are heard.
	lift_sound.stream = null

func _process_more(_delta):
	pass

func _draw_under():
	_strips(136.0, 892.0)

func _draw_more():
	_draw_new()
'''

# The slab at the left, over what is behind - the main menu, or the game - blurred and darkened.
SLAB = r'''
var slab_shader
var slab_width := 1010.0
var slide := 0.0          # the panel coming in from the left as the window is shown, in pixels

# The panel slides in by itself as the window comes up: the window's own motion only fades it, since a motion that slides
# clips the window, and what is clipped cannot read the screen behind it - the veil and the tab came out white.
func _slide_in():
	visibility_changed.connect(func():
		if is_visible_in_tree():
			slide = -60.0
			create_tween().tween_property(self, 'slide', 0.0, 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT))

func _dress_slab(width: float):
	slab_width = width
	var slab: ColorRect = $slab
	var shader = load(window.ModFile('interface/openhoi/scenes/common/iron_slab.gdshader'))
	if shader != null:
		var made := ShaderMaterial.new()
		made.shader = shader
		made.set_shader_parameter('inner', 1.0)
		made.set_shader_parameter('plate', Color(0.062, 0.064, 0.072, 0.93))
		slab.material = made
	else:
		slab.color = Color(0.062, 0.064, 0.072, 0.93)

# The veil and the slab laid over the screen, wherever the window stands: origin is the screen's top left in this node.
func _lay_slab(origin: Vector2):
	var screen := get_viewport_rect().size
	var veil: ColorRect = $veil
	veil.position = origin - Vector2(80.0 + slide, 0.0)
	veil.size = screen + Vector2(160.0, 0.0)
	var slab: ColorRect = $slab
	slab.position = origin - Vector2(80.0, 0.0)
	slab.size = Vector2(slab_width + 80.0, screen.y)
	if slab.material is ShaderMaterial:
		(slab.material as ShaderMaterial).set_shader_parameter('size', slab.size)

# The panel's heading: the mod's name spaced out, the screen's in stencil, a red bar under it and what is shown beside it.
func _heading(origin: Vector2, title: String, number: int, under: String):
	var x := origin.x + 150.0
	_text(mono, 'BLACK ICE', Vector2(x, origin.y + 118.0), 13, DIM, 6.0)
	_text(stencil, title.to_upper(), Vector2(x, origin.y + 196.0), 72, WHITE, 3.0)
	draw_rect(Rect2(x, origin.y + 213.0, 64.0, 4.0), LIT)
	draw_rect(Rect2(x + 64.0, origin.y + 215.0, 300.0, 1.0), Color(LIT, 0.25))
	_text(mono, '%02d  //  %s' % [number, under.to_upper()], Vector2(x + 80.0, origin.y + 236.0), 12, DIM, 3.0)
'''

SETTINGS_MORE = COMMON + SLAB + r'''
var tabs := []

func _ready_more():
	lift_sound.stream = null
	for i in 4:
		tabs.append(get_node('settings_tab_%d' % (i + 1)))
	_dress_slab(1010.0)
	_slide_in()

func _process_more(_delta):
	position.x = slide
	_lay_slab(Vector2.ZERO)

func _draw_under():
	var number := 2
	var under := ''
	for i in tabs.size():
		var s: Dictionary = _state_of(tabs[i])
		if s.get('chosen', false):
			number = i + 1
			under = _plain(s.get('text', ''))
	_heading(Vector2.ZERO, _word('OPENHOI_SETTINGS_TITLE'), number, under)
	# A hairline under the tabs, across the panel.
	draw_line(Vector2(150.0, 342.0), Vector2(892.0, 342.0), Color(1, 1, 1, 0.06), 1.0)

func _draw_more():
	_draw_new()
'''

# A window of the menu's that the file lays about the screen's middle: the scene laid over the whole screen from where the
# window rests, each element moved by its host to where the slab has it (meta 'at': where it goes; 'gui': where the file
# puts it in the window), and the window's own motion still carrying it.
MOVED = r'''
var rest_offset := Vector2.ZERO

func _move_hosts():
	for child in get_children():
		if child.has_meta('at') and child.has_meta('gui'):
			(child as Control).position = child.get_meta('at') - child.get_meta('gui')

func _origin() -> Vector2:
	return -(get_viewport_rect().size * 0.5 + rest_offset)
'''

MP_MORE = COMMON + SLAB + MOVED + r'''
func _ready_more():
	rest_offset = get_meta('rest_offset', Vector2.ZERO)
	_dress_slab(760.0)
	_slide_in()

func _process_more(_delta):
	position = _origin() + Vector2(slide, 0.0)
	size = get_viewport_rect().size
	_move_hosts()
	_lay_slab(Vector2.ZERO)

func _draw_under():
	_heading(Vector2.ZERO, _word('FE_MULTI_PLAYER'), int(get_meta('number', 1)), _word(String(get_meta('under', 'OPENHOI_MP_UNDER'))))
	if has_meta('heads'):
		for head in get_meta('heads'):
			_head(Vector2(150.0, head[1]), head[0], _word(head[2]))

func _draw_more():
	_draw_new()
'''

NAMING_MORE = COMMON + r'''
func _ready_more():
	pass

func _process_more(_delta):
	var veil: ColorRect = $veil
	veil.global_position = Vector2(-80.0, -80.0)
	veil.size = get_viewport_rect().size + Vector2(160.0, 160.0)

# The dialog: a plate of iron hung over the dimmed menu, its corners cut, a red line along its foot.
func _draw_under():
	var r := Rect2(Vector2.ZERO, size)
	draw_colored_polygon(_cut2(Rect2(r.position + Vector2(0, 6.0), r.size), 16.0), Color(0, 0, 0, 0.5))
	draw_colored_polygon(_cut2(r, 16.0), Color(0.062, 0.064, 0.072, 0.98))
	draw_rect(Rect2(16.0, 0.0, r.size.x - 16.0, 1.0), Color(1, 1, 1, 0.08))
	draw_line(Vector2(0.0, r.end.y - 1.0), Vector2(r.end.x - 16.0, r.end.y - 1.0), LIT, 2.0)
	draw_rect(Rect2(24.0, 58.0, 3.0, 14.0), LIT)
	draw_line(Vector2(34.0, 66.0), Vector2(r.end.x - 24.0, 66.0), Color(1, 1, 1, 0.06), 1.0)

func _draw_more():
	_draw_new()
'''

ROW_MORE = COMMON + r'''
func _ready_more():
	pass

func _process_more(_delta):
	pass

func _draw_under():
	pass

func _draw_more():
	_draw_new()
'''

VEIL_SHADER = r'''shader_type canvas_item;
// What lies behind the window - the main menu, or the game - blurred and darkened, darker towards the panel at the left.
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
uniform float dark_left = 0.86;
uniform float dark_right = 0.55;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE * 7.0;
	vec3 c = textureLod(screen, SCREEN_UV, 2.5).rgb * 0.4;
	c += textureLod(screen, SCREEN_UV + vec2(px.x, px.y), 2.5).rgb * 0.15;
	c += textureLod(screen, SCREEN_UV + vec2(-px.x, px.y), 2.5).rgb * 0.15;
	c += textureLod(screen, SCREEN_UV + vec2(px.x, -px.y), 2.5).rgb * 0.15;
	c += textureLod(screen, SCREEN_UV + vec2(-px.x, -px.y), 2.5).rgb * 0.15;
	float d = mix(dark_left, dark_right, smoothstep(0.1, 0.8, SCREEN_UV.x));
	COLOR = vec4(c * (1.0 - d), tint.a);
}
'''

VEIL_SUBS = f'''
[sub_resource type="Shader" id="Shader_veil"]
code = "{esc(VEIL_SHADER)}"

[sub_resource type="ShaderMaterial" id="Material_veil"]
shader = SubResource("Shader_veil")
'''


def plain_node(name, kind, extra=''):
    lines = [f'[node name="{name}" type="{kind}" parent="."]']
    if extra:
        lines.append(extra)
    return '\n'.join(lines) + '\n\n'


BEHIND = (plain_node('veil_copy', 'BackBufferCopy', 'show_behind_parent = true\ncopy_mode = 2')
          + plain_node('veil', 'ColorRect', 'show_behind_parent = true\nmaterial = SubResource("Material_veil")\nmouse_filter = 2')
          + plain_node('slab', 'ColorRect', 'show_behind_parent = true\nmouse_filter = 2'))


def host(name, face=None, shown=False, at=None, gui=None, picture=True, **meta):
    lines = [f'[node name="{name}" type="Control" parent="."]', 'layout_mode = 1', 'anchors_preset = 15',
             'anchor_right = 1.0', 'anchor_bottom = 1.0', 'mouse_filter = 2',
             'metadata/openhoi_element = ' + ('true' if shown else '"bare"')]
    if face:
        lines.append(f'metadata/face = "{face}"')
    if not picture:
        lines.append('metadata/openhoi_picture = false')
    if at is not None:
        lines.append(f'metadata/at = Vector2({at[0]}, {at[1]})')
        lines.append(f'metadata/gui = Vector2({gui[0]}, {gui[1]})')
    for k, v in meta.items():
        lines.append(f'metadata/{k} = ' + (f'"{v}"' if isinstance(v, str) else repr(v)))
    return '\n'.join(lines) + '\n\n'


def scene(fname, what, gui, body, more, subs='', root_meta=''):
    write_scene(OUT, fname, what, gui, body, more=more, subs=subs)
    if root_meta:
        path = f'{OUT}/{fname}'
        text = open(path, encoding='utf-8').read()
        anchor = 'script = SubResource("GDScript_faces")\n'
        assert text.count(anchor) == 1
        text = text.replace(anchor, anchor + root_meta.rstrip() + '\n')
        open(path, 'w', encoding='utf-8', newline='\n').write(text)


def stepper(row, value_room=180.0):
    return (host(f'{row}_label', 'rowlabel') + host(f'decrease_{row}_button', 'prev', pair=f'increase_{row}_button')
            + host(f'increase_{row}_button', 'next') + host(f'{row}_value', 'value', room=value_room))


def slider(row, label=None):
    return host(label or f'{row}_label', 'rowlabel') + host(f'{row}_slider', 'slider')


def onoff(row):
    # A stepper of two values, on and off, as a checkbox: its value and its previous key not drawn.
    return (host(f'{row}_label', 'rowlabel') + host(f'decrease_{row}_button', 'none')
            + host(f'increase_{row}_button', 'onoff', value=f'{row}_value') + host(f'{row}_value', 'none'))


def switch(row, label=None):
    return host(f'{row}_checkbox', 'switch') + host(label or f'{row}_label', 'rowlabel')


# ---------------------------------------------------------------- the options' tabs
TAB = "settings.gui's {0} (and menu_settings_ingame's)"
scene('options_game.tscn', 'The options\' Game tab', TAB.format('menu_settings_GAME'), stepper('autosave'), TAB_MORE)
scene('options_video.tscn', 'The options\' Video tab', TAB.format('menu_settings_VIDEO'),
      stepper('resolution') + stepper('refreshrate') + stepper('multisample') + slider('gamma')
      + slider('counter', 'slider_label') + slider('counter_scale') + switch('counters') + switch('hierarchy')
      + switch('unit_name') + switch('trees') + switch('water'), TAB_MORE)
scene('options_audio.tscn', 'The options\' Audio tab', TAB.format('menu_settings_AUDIO'),
      slider('mastervolume') + slider('effectvolume') + slider('musicvolume'), TAB_MORE)
scene('options_controls.tscn', 'The options\' Controls tab', TAB.format('menu_settings_CONTROLS'),
      slider('scrollspeed') + slider('zoomspeed') + switch('legacy_camera'), TAB_MORE)
scene('options_game_more.tscn', 'The rows OpenHOI3 lays into the options\' Game tab',
      "interface/openhoi/gameoptions.gui's openhoi_game_options",
      stepper('openhoi_premonth') + stepper('openhoi_timed') + onoff('openhoi_edge') + stepper('openhoi_event')
      + onoff('openhoi_legacy') + host('openhoi_port_label', 'rowlabel') + host('openhoi_port_value', 'field', shown=True, picture=False)
      + switch('openhoi_compress_saves'), TAB_MORE)
scene('options_video_more.tscn', 'The rows OpenHOI3 lays into the options\' Video tab',
      "interface/openhoi/videooptions.gui's openhoi_video_options",
      stepper('openhoi_adapter') + host('openhoi_ui_scale_label', 'rowlabel') + host('openhoi_ui_scale_value', 'value', room=80.0)
      + host('openhoi_ui_scale_slider', 'slider') + switch('openhoi_cursors'), TAB_MORE)
scene('options_controls_more.tscn', 'The rows OpenHOI3 lays into the options\' Controls tab',
      "interface/openhoi/controlsoptions.gui's openhoi_controls_options",
      host('openhoi_interface_sway_label', 'rowlabel') + host('openhoi_interface_sway_value', 'value', room=80.0)
      + host('openhoi_interface_sway_slider', 'slider') + switch('openhoi_camera_lean'), TAB_MORE)

# ---------------------------------------------------------------- the options' window
body = BEHIND
for i in range(1, 5):
    body += host(f'settings_tab_{i}', 'tab')
for tab in ['menu_settings_GAME', 'menu_settings_VIDEO', 'menu_settings_AUDIO', 'menu_settings_CONTROLS']:
    body += host(tab, shown=True)
body += host('ApplyButton', 'apply') + host('BackButton', 'back')
scene('settings.tscn', 'The options', "settings.gui's menu_settings and menu_settings_ingame", body, SETTINGS_MORE,
      subs=VEIL_SUBS)

# ---------------------------------------------------------------- the multiplayer menu
body = BEHIND
body += host('name_label', 'head', at=(150, 296), gui=(133, 76), number=1)
body += host('playername', 'field', shown=True, at=(156, 318), gui=(210, 68), picture=False)
body += host('games', 'well', shown=True, at=(156, 432), gui=(130, 114))
body += host('scan', 'key2', at=(456, 432), gui=(281, 214))
body += host('host', 'apply', at=(150, 612), gui=(133, 268))
body += host('join', 'key2', at=(150, 668), gui=(133, 314))
body += host('join_direct', 'key2', at=(150, 724), gui=(133, 360))
body += host('metaserver', 'key2', at=(150, 780), gui=(133, 406))
body += host('Back', 'back', at=(150, 962), gui=(133, 456))
scene('mp_menu.tscn', 'The multiplayer menu', "temp_frontend.gui's multiplayer_menu", body, MP_MORE, subs=VEIL_SUBS,
      root_meta='z_index = 1\nmetadata/rest_offset = Vector2(-71, -202)\nmetadata/number = 2\nmetadata/under = "OPENHOI_MENU_NOTE_MP"\n'
      'metadata/heads = [[2, 410.0, "OPENHOI_MP_GAMES"], [3, 590.0, "OPENHOI_MP_PLAY"]]')

body = BEHIND
body += host('info_list', 'well', shown=True, at=(156, 330), gui=(116, 96))
body += host('back', 'back', at=(150, 962), gui=(146, 386))
scene('mp_connect.tscn', 'The multiplayer connect log', "temp_frontend.gui's multiplayer_connect_menu", body, MP_MORE,
      subs=VEIL_SUBS, root_meta='z_index = 1\nmetadata/rest_offset = Vector2(-21, -202)\nmetadata/number = 2\n'
      'metadata/under = "OPENHOI_MP_CONNECTING"\nmetadata/heads = [[1, 300.0, "OPENHOI_MP_LOG"]]')

body = plain_node('veil', 'ColorRect', 'show_behind_parent = true\nmouse_filter = 2\ncolor = Color(0, 0, 0, 0.55)')
body += host('Title', 'dtitle') + host('edit', 'field', shown=True, picture=False)
body += host('back_button', 'key2') + host('ok_host_button', 'apply')
scene('mp_naming.tscn', 'The multiplayer naming dialog', "temp_frontend.gui's naming_window", body, NAMING_MORE,
      root_meta='z_index = 2')

scene('mp_game_row.tscn', 'A found game\'s row', "temp_frontend.gui's local_game_entry", host('game', 'gamerow'), ROW_MORE)
print('written')
