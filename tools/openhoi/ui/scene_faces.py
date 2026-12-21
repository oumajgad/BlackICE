"""The face script every BlackICE scene window shares (FACES), and the helpers that write such scenes: hosts of the engine's
elements by name, bare with a meta 'face' the script draws, or as declared. Imported by make_lobby_scenes.py and
make_options_scenes.py, so that the windows stay alike.
"""

FACES = r'''extends Control
# %(what)s, drawn by OpenHOI3 from this scene instead of %(gui)s (interface/openhoi/scenes.txt). The engine builds the
# window's elements in the nodes of their names here: those with a meta 'face' bare, their faces drawn by this script from
# how each stands (window.State) - a title in stencil, a label in mono, a value in its slot between two arrows, a value
# cycled by a press, a box to tick, a help mark, a key of iron - each lighting and lifting a little under the pointer,
# with the menu's quiet lift sound; the rest drawn as declared.%(extra)s

const STENCIL := 'gfx/fonts/bi_menu_foot.ttf'
const MONO := 'gfx/fonts/bi_mono.ttf'
const SANS := 'gfx/fonts/bi_side_name.ttf'
const RED := Color(0.72, 0.09, 0.07)
const LIT := Color(0.93, 0.16, 0.12)
const REST := Color(0.745, 0.76, 0.79)
const WHITE := Color(0.95, 0.93, 0.89)
const DIM := Color(0.42, 0.43, 0.47)
const OFF := Color(0.28, 0.28, 0.31)

var window
var stencil: FontFile
var mono: FontFile
var sans: FontFile
var lift_sound: AudioStreamPlayer
var hosts := []          # [node, face] for every element drawn here
var light := {}
var was_over := {}
var strip := RegEx.new()

func openhoi_ready(w):
	window = w
	stencil = _font(STENCIL)
	mono = _font(MONO)
	sans = _font(SANS)
	lift_sound = AudioStreamPlayer.new()
	lift_sound.stream = AudioStreamWAV.load_from_file(window.ModFile('sound/openhoi/menu_lift.wav'))
	add_child(lift_sound)
	strip.compile('§.')

func _font(path: String) -> FontFile:
	var font := FontFile.new()
	font.load_dynamic_font(window.ModFile(path))
	return font

func _ready():
	_collect(self)
	for h in hosts:
		light[h[0].name] = 0.0
		was_over[h[0].name] = false
	if lift_sound.stream != null:
		lift_sound.volume_db = -80.0
		lift_sound.play()
	_ready_more()

func _collect(node: Node):
	for child in node.get_children():
		if child.has_meta('face'):
			hosts.append([child, String(child.get_meta('face'))])
		_collect(child)

func _process(delta):
	# Nothing to do while the window is not shown: the lobby stands behind the main menu all the while the menu does.
	if window == null or not is_visible_in_tree():
		return
	for h in hosts:
		var name: String = h[0].name
		var s: Dictionary = _state_of(h[0])
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		if over and not was_over[name] and is_visible_in_tree() and lift_sound.stream != null:
			lift_sound.volume_db = window.EffectsVolumeDb() - 14.0
			lift_sound.play()
		was_over[name] = over
		light[name] += ((1.0 if over else 0.0) - light[name]) * min(1.0, delta * 11.0)
	_process_more(delta)
	queue_redraw()

# An element asked by itself, not by its name: a name crosses into the engine as a new string each time, and asked every
# frame for every element the collector stopped the frames every two seconds.
func _state_of(host: Node) -> Dictionary:
	if host.get_child_count() == 0:
		return {}
	return window.StateOf(host.get_child(0))

func _plain(text: String) -> String:
	return strip.sub(text, '', true).strip_edges()

# Where the element the engine built in a host stands, in this scene's coordinates.
func _rect(host: Node) -> Rect2:
	if host.get_child_count() == 0:
		return Rect2()
	var key: Control = host.get_child(0)
	var r := key.get_global_rect()
	return Rect2(r.position - global_position, r.size)

func _width(font: Font, s: String, px: int, spacing: float) -> float:
	if spacing == 0.0:
		return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var w := 0.0
	for ch in s:
		w += font.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + spacing
	return w - spacing

func _text(font: Font, s: String, at: Vector2, px: int, colour: Color, spacing := 0.0, centre := false):
	var x := at.x - (_width(font, s, px, spacing) / 2.0 if centre else 0.0)
	if spacing == 0.0:
		draw_string(font, Vector2(x, at.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, colour)
		return
	for ch in s:
		draw_string(font, Vector2(x, at.y), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, px, colour)
		x += font.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + spacing

func _cut(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), Vector2(r.end.x, r.end.y - cut),
		Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])

# A slot of iron sunk into the well, for a value.
func _slot(r: Rect2, t: float):
	draw_colored_polygon(_cut(r, 6.0), Color(0.012, 0.012, 0.016, 0.9).lerp(Color(0.05, 0.035, 0.035, 0.95), t))
	draw_rect(Rect2(r.position, Vector2(r.size.x, 2.0)), Color(0, 0, 0, 0.6))
	draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 6.0, r.end.y), Color(1, 1, 1, 0.06 + 0.1 * t), 1.0)

func _chevron(c: Vector2, pointing: float, colour: Color, lift: float):
	var a := Vector2(-4.0 * pointing, -7.0 - lift)
	draw_polyline(PackedVector2Array([c + a + Vector2(0, lift), c + Vector2(4.0 * pointing, -lift), c + Vector2(-4.0 * pointing, 7.0 - lift)]), colour, 2.5)

func _draw():
	if window == null:
		return
	_draw_under()
	for h in hosts:
		var node: Node = h[0]
		var s: Dictionary = _state_of(node)
		if not s.get('shown', false):
			continue
		var r := _rect(node)
		if r.size.x <= 0.0 and h[1] != 'value' and h[1] != 'label' and h[1] != 'title':
			continue
		var t: float = light[node.name]
		var off: bool = s.get('disabled', false)
		var words := _plain(s.get('text', ''))
		match h[1]:
			'title':
				_text(stencil, words.to_upper(), Vector2(r.position.x, r.position.y + 33.0), 28, REST, 1.5)
			'label':
				_text(mono, words.to_upper(), Vector2(r.position.x + 8.0, r.position.y + 15.0), 12, REST, 2.0)
			'value':
				var cx: float = node.get_meta('centre', r.get_center().x)
				var room: float = node.get_meta('room', 110.0)
				var px := 19
				while px > 12 and sans.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
					px -= 1
				_text(sans, words, Vector2(cx, r.position.y + 19.0), px, WHITE, 0.0, true)
			'prev', 'next':
				var pointing := -1.0 if h[1] == 'prev' else 1.0
				if h[1] == 'prev' and node.has_meta('pair'):
					var other = get_node_or_null(String(node.get_meta('pair')))
					if other != null:
						var o := _rect(other)
						var tt: float = max(t, light.get(other.name, 0.0))
						_slot(Rect2(r.position.x - 4.0, r.position.y + 1.0, o.end.x - r.position.x + 8.0, r.size.y), tt)
				var colour := OFF if off else REST.lerp(LIT, t)
				_chevron(r.get_center() + Vector2(0, 1.0), pointing, colour, 0.0)
			'cycle':
				var plate := Rect2(r.position.x, r.position.y + 2.0 - 1.5 * t, r.size.x, r.size.y - 4.0)
				_slot(plate, t)
				draw_rect(Rect2(plate.position, Vector2(3.0, plate.size.y)), OFF if off else LIT)
				var px2 := 19
				while px2 > 12 and sans.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, px2).x > plate.size.x - 16.0:
					px2 -= 1
				_text(sans, words, Vector2(plate.get_center().x + 2.0, plate.position.y + plate.size.y / 2.0 + 7.0), px2, OFF if off else REST.lerp(WHITE, 0.6 + 0.4 * t), 0.0, true)
			'help':
				var c := r.get_center()
				draw_arc(c, 8.0, 0.0, TAU, 20, DIM.lerp(LIT, t), 1.5)
				_text(mono, '?', c + Vector2(0, 4.5), 12, DIM.lerp(WHITE, t), 0.0, true)
			'check':
				var box := Rect2(r.position.x + 2.0, r.position.y + 2.0, 16.0, 16.0)
				draw_rect(box, Color(0.012, 0.012, 0.016, 0.95))
				draw_rect(box, (OFF if off else DIM.lerp(LIT, t)), false, 1.0)
				if s.get('checked', false):
					draw_polyline(PackedVector2Array([box.position + Vector2(3.5, 8.5), box.position + Vector2(7.0, 12.0), box.position + Vector2(13.0, 4.0)]), OFF if off else LIT, 2.5)
			'key':
				var lift := 1.5 * t - (1.0 if s.get('held', false) else 0.0)
				var k := Rect2(r.position.x, r.position.y - lift, r.size.x - 4.0, r.size.y)
				draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 2.0 + lift), k.size), 6.0), Color(0, 0, 0, 0.35))
				draw_colored_polygon(_cut(k, 6.0), Color(0.1, 0.102, 0.112, 0.97).lerp(Color(0.14, 0.1, 0.095, 0.98), t))
				draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.05 * t))
				draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 6.0, k.end.y), Color(LIT, 0.2 + 0.7 * t), 1.0)
				var kp := 12
				while kp > 9 and _width(mono, words.to_upper(), kp, 0.5) > k.size.x - 12.0:
					kp -= 1
				_text(mono, words.to_upper(), Vector2(k.get_center().x, k.get_center().y + 4.5), kp, Color(0.42, 0.42, 0.46) if off else REST.lerp(WHITE, t), 0.5, true)
	_draw_more()

%(more)s'''

def esc(s):
    assert '"' not in s, 'no double quotes in built-in sources'
    return s


def node(name, parent='.', kind='Control', meta=None, extra=''):
    lines = [f'[node name="{name}" type="{kind}" parent="{parent}"]', 'layout_mode = 1', 'anchors_preset = 15',
             'anchor_right = 1.0', 'anchor_bottom = 1.0', 'mouse_filter = 2']
    if extra:
        lines.append(extra)
    for k, v in (meta or {}).items():
        lines.append(f'metadata/{k} = {v}')
    return '\n'.join(lines) + '\n\n'


def bare(name, face, **more):
    meta = {'openhoi_element': '"bare"', 'face': f'"{face}"'}
    for k, v in more.items():
        meta[k] = f'"{v}"' if isinstance(v, str) else repr(float(v))
    return node(name, meta=meta)


def shown(name):
    return node(name, meta={'openhoi_element': 'true'})


STUBS = '''
func _ready_more():
	pass

func _process_more(_delta):
	pass

func _draw_more():
	pass

func _draw_under():
	pass
'''


def scene(out, fname, what, gui, body, extra='', more=STUBS, subs='', faces=None):
    src = esc((faces or FACES) % dict(what=what, gui=gui, extra=extra, more=more))
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_faces"]
script/source = "{src}"
{subs}
[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_faces")

{body}'''
    open(f'{out}/{fname}', 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


