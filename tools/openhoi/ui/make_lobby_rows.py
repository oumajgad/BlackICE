# Writes the lobby's two row scenes: a start of the campaign tab and a saved game. Same face, different sizes and words.
import sys
OUT = sys.argv[1]

SCRIPT = '''extends Control
# %(what)s, drawn by OpenHOI3 from this scene instead of %(gui)s (interface/openhoi/scenes.txt). The engine builds
# the row's %(key)s, %(words)s bare, and fills them; this draws the row: a plate of iron in the campaign's well
# that lifts a little and warms under the pointer, and when it is the one chosen a red lamp lit at its left that bleeds
# across it.%(extra)s

const KEY := '%(key)s'
const TITLE_PX := %(title_px)d
const TITLE_Y := %(title_y)d.0
const DATE_Y := %(date_y)d.0
const TEXT_X := %(text_x)d.0
const DATE_PX := %(date_px)d
const LIT := Color(0.93, 0.16, 0.12)
const REST := Color(0.745, 0.76, 0.79)
const WHITE := Color(0.95, 0.93, 0.89)
const DIM := Color(0.48, 0.49, 0.53)

var window
var stencil: FontFile
var mono: FontFile
var lift_sound: AudioStreamPlayer
var light := 0.0
var was_over := false
var strip := RegEx.new()

func openhoi_ready(w):
	window = w
	stencil = _font('gfx/fonts/bi_menu_foot.ttf')
	mono = _font('gfx/fonts/bi_mono.ttf')
	lift_sound = AudioStreamPlayer.new()
	lift_sound.stream = AudioStreamWAV.load_from_file(window.ModFile('sound/openhoi/menu_lift.wav'))
	add_child(lift_sound)
	strip.compile('§.')

func _font(path: String) -> FontFile:
	var font := FontFile.new()
	font.load_dynamic_font(window.ModFile(path))
	return font

func _ready():
	$face.draw.connect(_draw_face)

func _process(delta):
	# Nothing to do while the row is not shown.
	if window == null or not is_visible_in_tree():
		return
	var s: Dictionary = _state_of(KEY)
	var over: bool = s.get('hovered', false)
	if over and not was_over and is_visible_in_tree() and lift_sound.stream != null:
		lift_sound.volume_db = window.EffectsVolumeDb() - 14.0
		lift_sound.play()
	was_over = over
	var before := light
	light += ((1.0 if over else 0.0) - light) * min(1.0, delta * 11.0)
	if absf(light - before) > 0.001 or Engine.get_process_frames() %% 15 == 0:
		$face.queue_redraw()

# An element asked by itself, not by its name: a name crosses into the engine as a new string each time.
func _state_of(name: String) -> Dictionary:
	var host := get_node_or_null(name)
	if host == null or host.get_child_count() == 0:
		return {}
	return window.StateOf(host.get_child(0))

func _words(name: String) -> String:
	return strip.sub(_state_of(name).get('text', ''), '', true).strip_edges()

func _draw_face():
	var f: Control = $face
	var s: Dictionary = _state_of(KEY)
	var chosen: bool = %(chosen)s
	var t := light
	var lift := 1.5 * t
	var r := Rect2(2.0, 2.0 - lift, f.size.x - 4.0, f.size.y - 6.0)
	var cut := 8.0
	var plate := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), Vector2(r.end.x, r.end.y - cut),
		Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])
	var base := Color(0.068, 0.07, 0.078, 0.96).lerp(Color(0.11, 0.095, 0.09, 0.98), t)
	if chosen:
		base = Color(0.1, 0.07, 0.066, 0.98).lerp(Color(0.13, 0.085, 0.078, 0.98), t)
	f.draw_colored_polygon(plate, base)
	if chosen:
		# The lamp at its left, its red bleeding across the plate.
		var w := r.size.x * 0.75
		f.draw_polygon(PackedVector2Array([r.position, Vector2(r.position.x + w, r.position.y), Vector2(r.position.x + w, r.end.y), Vector2(r.position.x, r.end.y)]),
			PackedColorArray([Color(LIT, 0.24), Color(LIT, 0.0), Color(LIT, 0.0), Color(LIT, 0.24)]))
		f.draw_rect(Rect2(r.position.x, r.position.y, 3.0, r.size.y), LIT)
	f.draw_rect(Rect2(r.position.x, r.position.y, r.size.x, 1.0), Color(1, 1, 1, 0.05 + 0.05 * t))
	f.draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - cut, r.end.y), Color(LIT, (0.85 if chosen else 0.12 + 0.6 * t)), 1.0)
	f.draw_line(Vector2(r.end.x - cut, r.end.y), Vector2(r.end.x, r.end.y - cut), Color(LIT, (0.85 if chosen else 0.12 + 0.6 * t)), 1.0)
	var title_colour := WHITE if chosen else REST.lerp(WHITE, t)
	# The name as large as the row has room for.
	var title := _words('title').to_upper()
	var room := r.size.x - TEXT_X - 10.0
	var px := TITLE_PX
	while px > 14 and stencil.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
		px -= 1
	f.draw_string(stencil, Vector2(TEXT_X, TITLE_Y - lift), title, HORIZONTAL_ALIGNMENT_LEFT, room, px, title_colour)
	f.draw_string(mono, Vector2(TEXT_X, DATE_Y - lift), _words('date'), HORIZONTAL_ALIGNMENT_LEFT, room, DATE_PX, DIM.lerp(REST, 0.6 if chosen else t))
'''

def host(name, kind, parent='.'):
    meta = '"bare"' if kind == 'bare' else 'true'
    return f'''[node name="{name}" type="Control" parent="{parent}"]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
mouse_filter = 2
metadata/openhoi_element = {meta}

'''

def scene(fname, params, hosts):
    src = SCRIPT % params
    assert '"' not in src, 'no double quotes in the built-in script'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_row"]
script/source = "{src}"

[node name="Row" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_row")

[node name="face" type="Control" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
mouse_filter = 2

'''
    for name, kind in hosts:
        text += host(name, kind)
    open(f'{OUT}/{fname}', 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')

scene('lobby_start.tscn', dict(what='A start of the lobby\'s campaign tab', gui='temp_frontend.gui\'s bookmark_entry',
      key='bookmark', words='title and date', extra='', title_px=25, title_y=31, date_y=47, text_x=18, date_px=12,
      chosen="s.get('frame', 1) >= 2"),
      [('bookmark', 'bare'), ('title', 'bare'), ('date', 'bare')])
scene('lobby_save.tscn', dict(what='A saved game of the lobby\'s saves tab', gui='temp_frontend.gui\'s savegameentry',
      key='save_game', words='title and date', extra=' Its shield the engine draws as declared.',
      title_px=17, title_y=18, date_y=33, text_x=44, date_px=11, chosen="s.get('checked', false)"),
      [('save_game', 'bare'), ('title', 'bare'), ('date', 'bare'), ('shield', 'true')])
print('written')
