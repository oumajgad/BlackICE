"""GDScript shared by the country screens' scenes (written into each scene's built-in script by its generator).

KIT holds the look's constants and the helpers every screen draws with: fonts, looking elements up and asking how they
stand, moving the engine's elements into place, text that fits, sections, strips, keys, recesses, tiles, rails,
switches, chevrons. A generator writes its own SCRIPT as HEAD + KIT + its own part. Built-in scripts may hold no
backslashes.
"""

KIT = r'''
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

func _kit_ready(w, keys: Array):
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
	_words(keys)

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

func _collect(n: Node):
	for child in n.get_children():
		if child.has_meta('openhoi_element') and child.get_child_count() > 0:
			el[String(child.name)] = child.get_child(0)
		elif not child.has_meta('openhoi_element') and child is Control and not (child is ColorRect):
			_collect(child)

func _ease_lights(delta: float):
	for n in el:
		var s := _st(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var to := 1.0 if over else 0.0
		var v: float = light.get(n, 0.0)
		light[n] = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)

func _st(n: String) -> Dictionary:
	var e = el.get(n)
	if e == null:
		return {}
	return window.StateOf(e)

func _txt(n: String) -> String:
	return _plain(_st(n).get('text', ''))

func _plain(t: String) -> String:
	return strip.sub(t, '', true).strip_edges()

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

func _cut(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), Vector2(r.end.x, r.end.y - cut),
		Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])

func _width(font: Font, s: String, px: int, spacing: float) -> float:
	var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	return w + spacing * max(s.length() - 1, 0)

# The largest size from px down to least at which the text, its letters spaced, fits the room.
func _fit(font: Font, s: String, room: float, px: int, least: int, spacing := 0.0) -> int:
	while px > least and _width(font, s, px, spacing) > room:
		px -= 1
	return px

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

# Lines broken at a width, for a text the scene draws itself.
func _wrap(font: Font, s: String, room: float, px: int) -> Array:
	var lines := []
	for para in s.split(char(10)):
		var line := ''
		for word in para.split(' '):
			var tried: String = word if line == '' else line + ' ' + word
			if line != '' and font.get_string_size(tried, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
				lines.append(line)
				line = word
			else:
				line = tried
		lines.append(line)
	return lines

# The page's plate of iron: from past the screen's left edge to its right, open (in shadow) at its right, cut there.
func _lay_plate(name: String, r: Rect2):
	if not plates.has(name):
		return
	var p: ColorRect = plates[name]
	var shadow := 26.0
	# Its top faces the map too where nothing stands over it: edged there, the plate lifted by its shadow.
	p.position = r.position - Vector2(0, shadow)
	p.size = r.size + Vector2(shadow, shadow)
	p.material.set_shader_parameter('size', p.size)
	p.material.set_shader_parameter('open', Vector4(0, 1, 1, 0))
	p.material.set_shader_parameter('shadow', shadow)
	p.material.set_shader_parameter('cut', 26.0)
	p.material.set_shader_parameter('corner', 1.0)

# A window standing free on the map: a card of iron with its edges and its shadow on all four sides.
func _lay_card(name: String, r: Rect2, sh := 22.0):
	if not plates.has(name):
		return
	var p: ColorRect = plates[name]
	p.position = r.position - Vector2(sh, sh)
	p.size = r.size + Vector2(sh, sh) * 2.0
	p.material.set_shader_parameter('size', p.size)
	p.material.set_shader_parameter('open', Vector4(1, 1, 1, 1))
	p.material.set_shader_parameter('shadow', sh)
	p.material.set_shader_parameter('cut', 24.0)
	p.material.set_shader_parameter('corner', 1.0)
	# The shadow takes no click: where the plate would, a catcher as large as the card does instead.
	if p.mouse_filter != Control.MOUSE_FILTER_IGNORE:
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var made := Control.new()
		made.name = 'CardCatch'
		add_child(made)
		move_child(made, p.get_index() + 1)
	var c = get_node_or_null('CardCatch')
	if c != null:
		c.position = r.position
		c.size = r.size

# A section of the page: a well sunk into the iron, its head - a red index in mono and the title in stencil - and a red
# line under the head, drawn out as the page lands.
func _section(r: Rect2, index: String, title: String, note := '', sweep := 1.0):
	draw_colored_polygon(_cut(r, 12.0), WELL)
	draw_rect(Rect2(r.position, Vector2(r.size.x, 2.0)), Color(0, 0, 0, 0.5))
	draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 12.0, r.end.y), Color(1, 1, 1, 0.05), 1.0)
	draw_rect(Rect2(r.position.x, r.position.y + 6.0, 3.0, 22.0), RED)
	_text(mono, index, Vector2(r.position.x + 12.0, r.position.y + 23.0), 11, Color(LIT, 0.9), 1.0)
	_text(stencil, title.to_upper(), Vector2(r.position.x + 36.0, r.position.y + 26.0), _fit(stencil, title.to_upper(), r.size.x - 48.0 - (_width(mono, note, 9, 2.0) + 20.0 if note != '' else 0.0), 22, 14, 1.5), WHITE, 1.5)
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

# A key drawn for a bare button of that name, with its own words or those given.
func _key_for(n: String, label := '', chosen := false, px := 11):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var s := _st(n)
	if not s.get('shown', false):
		return
	var word: String = label if label != '' else _plain(s.get('text', '')).to_upper()
	_key(r, word, light.get(n, 0.0), s.get('disabled', false), s.get('held', false), chosen, px)

func _chevron(c: Vector2, pointing: float, colour: Color, w := 2.0):
	draw_polyline(PackedVector2Array([c + Vector2(-3.0 * pointing, -6.0), c + Vector2(3.0 * pointing, 0.0), c + Vector2(-3.0 * pointing, 6.0)]), colour, w)

func _vchevron(c: Vector2, up: float, colour: Color):
	draw_polyline(PackedVector2Array([c + Vector2(-5.0, 2.5 * up), c + Vector2(0.0, -2.5 * up), c + Vector2(5.0, 2.5 * up)]), colour, 2.0)

# A switch of iron: a track, red when on, its knob at the side it is set to; its words at its left.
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
	if label_name != '':
		var word: String = _txt(label_name).to_upper()
		_text(mono, word, Vector2(track.position.x - 10.0, track.position.y + 11.0), _fit(mono, word, room, 10, 6, 2.0), REST.lerp(WHITE, t), 2.0, 2)

# A small iron key with a minus or a plus, for the steppers.
func _pm(n: String, plus: bool):
	var r := _r(n)
	if r.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	var s := _st(n)
	_key(r, '', t, s.get('disabled', false), s.get('held', false))
	var c := r.get_center() - Vector2(0, 1.5 * t)
	var col := REST.lerp(WHITE, t)
	draw_line(c + Vector2(-5, 0), c + Vector2(5, 0), col, 2.0)
	if plus:
		draw_line(c + Vector2(0, -5), c + Vector2(0, 5), col, 2.0)
'''

