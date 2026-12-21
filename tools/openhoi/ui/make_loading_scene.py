"""BlackICE's loading screen as a Godot scene: interface/openhoi/scenes/loading.tscn.

OpenHOI3 lays it over the slideshow's pictures and under the black the screen fades to (frontend.txt's
loading_slideshow scene = ...). The engine tells the root openhoi_ready(screen) once and openhoi_line(number, text,
share, finished) for each line; the screen answers ModFile, SlideShare and SlideIndex.

The look is the main menu's and the lobby's: a plate of brushed iron flush to the lower left corner, its upper right
corner cut, a red hairline along its top and its cut; on it the step's number, a kicker, the line typed in, the share in
figures, and a well of segments lit red as the load goes, the newest flashing; embers rising along the foot; the
pictures graded and grained as the menu's sky is. Built-in scripts may hold no double quotes and no backslashes.

    python3 make_loading_scene.py ~/projects/BlackICE-frontend
"""
import os
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
OUT = root + "/interface/openhoi/scenes/loading.tscn"

PLATE_W, PLATE_H = 700.0, 138.0

SCRIPT = r'''extends Control
# BlackICE's loading screen, laid by OpenHOI3 over the slideshow's pictures (interface/openhoi/frontend.txt). Made by
# tools/openhoi/ui/make_loading_scene.py: change it there.

const STENCIL := 'gfx/fonts/bi_menu_foot.ttf'
const MONO := 'gfx/fonts/bi_mono.ttf'
const RED := Color(0.72, 0.09, 0.07)
const LIT := Color(0.93, 0.16, 0.12)
const WHITE := Color(0.95, 0.93, 0.89)
const DIM := Color(0.46, 0.47, 0.51)
const OFF := Color(0.16, 0.165, 0.18)
const PLATE_W := %(PLATE_W)s
const PLATE_H := %(PLATE_H)s
const SH := 22.0            # the plate's shadow, falling on the picture above it and to its right
const SEGMENTS := 32
const TYPE_RATE := 80.0     # letters a second as a line is typed in

var screen
var stencil: FontFile
var mono: FontFile
var since := 0.0            # seconds since the scene came up
var number := 0
var last_number := 0
var number_at := -9.0       # when the number last changed
var text := ''
var typed := 0.0
var share := 0.0
var shown_share := 0.0
var finished := false
var lit := 0                # segments lit
var lit_at := []            # when each segment was lit
var slide := 0
var slide_at := -9.0

@onready var plate: ColorRect = $plate
@onready var face: Control = $plate/face
@onready var embers: CPUParticles2D = $embers

func openhoi_ready(s):
	screen = s
	stencil = _font(STENCIL)
	mono = _font(MONO)
	for i in SEGMENTS:
		lit_at.append(-9.0)
	face.draw.connect(_draw_face)
	if screen != null:
		slide = screen.SlideIndex()

func openhoi_line(n: int, words: String, part: float, done: bool):
	if n != number and n > 0:
		last_number = number
		number = n
		number_at = since
	var t := words.strip_edges().to_upper()
	while t.ends_with('.') or t.ends_with(' '):
		t = t.left(t.length() - 1)
	if t != text:
		text = t
		typed = 0.0
	share = clampf(part, 0.0, 1.0)
	finished = done
	if done:
		share = 1.0

# A typeface read from the mod once and kept for every scene after, on the tree's root.
func _font(path: String) -> FontFile:
	var keeper: Node = (Engine.get_main_loop() as SceneTree).root
	var key := 'bi_font_' + path.get_file().get_basename()
	if keeper.has_meta(key):
		return keeper.get_meta(key)
	var font := FontFile.new()
	if screen != null:
		font.load_dynamic_font(screen.ModFile(path))
	keeper.set_meta(key, font)
	return font

func _process(delta: float):
	# A long frame of the load's own work is not run through at once: the plate moves on as the pictures do.
	var step := minf(delta, 0.05)
	since += step
	typed = minf(typed + step * TYPE_RATE, float(text.length()))
	shown_share = move_toward(shown_share, share, step * maxf(0.35, absf(share - shown_share) * 3.0))
	var want := int(round(shown_share * SEGMENTS))
	while lit < want:
		lit_at[lit] = since
		lit += 1
	if screen != null:
		var s: int = screen.SlideIndex()
		if s != slide:
			slide = s
			slide_at = since
	_lay_out()
	var m := plate.material as ShaderMaterial
	if m != null:
		m.set_shader_parameter('size', Vector2(PLATE_W, PLATE_H))
		m.set_shader_parameter('shadow', SH)
		m.set_shader_parameter('flash', _flash())
	face.queue_redraw()

func _flash() -> float:
	var a := since - slide_at
	return 0.0 if a < 0.0 or a > 0.9 else (1.0 - a / 0.9) * (1.0 - a / 0.9)

func _lay_out():
	var view := size
	embers.position = Vector2(view.x * 0.5, view.y + 4.0)
	embers.emission_rect_extents = Vector2(view.x * 0.5, 3.0)
	# The plate comes in from the left as the screen comes up, slowing to its place.
	var k := clampf((since - 0.15) / 0.75, 0.0, 1.0)
	var e := 1.0 - pow(1.0 - k, 3.0)
	plate.size = Vector2(PLATE_W + SH, PLATE_H + SH)
	plate.position = Vector2(-(PLATE_W + SH) * 1.05 * (1.0 - e), view.y - PLATE_H - SH)
	face.position = Vector2(0.0, SH)
	face.size = Vector2(PLATE_W, PLATE_H)
	face.modulate.a = clampf((since - 0.45) / 0.4, 0.0, 1.0)

func _spaced(font: Font, s: String, at: Vector2, px: int, col: Color, spacing: float):
	var x := at.x
	for i in s.length():
		var c := s.substr(i, 1)
		face.draw_string(font, Vector2(x, at.y), c, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
		x += font.get_string_size(c, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + spacing

func _spaced_width(font: Font, s: String, px: int, spacing: float) -> float:
	return font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + spacing * maxf(s.length() - 1, 0)

func _draw_face():
	if mono == null or stencil == null:
		return
	var top := 30.0
	# The red mark at the number's side, as the lobby's heads have.
	face.draw_rect(Rect2(22, top - 6, 3, 52), RED)
	# The step's number, the last one sliding up and away as the new one comes in from below.
	var a := clampf((since - number_at) / 0.28, 0.0, 1.0)
	var e := 1.0 - pow(1.0 - a, 3.0)
	var shown := '%%02d' %% number if number > 0 else '--'
	if a < 1.0 and last_number > 0:
		face.draw_string(stencil, Vector2(36, top + 40 - 22.0 * e), '%%02d' %% last_number, HORIZONTAL_ALIGNMENT_LEFT, -1, 48, Color(WHITE, 1.0 - e))
	face.draw_string(stencil, Vector2(36, top + 40 + 22.0 * (1.0 - e)), shown, HORIZONTAL_ALIGNMENT_LEFT, -1, 48, Color(WHITE, e))
	face.draw_rect(Rect2(116, top - 4, 1, 50), Color(DIM, 0.55))
	# The kicker, then the line typed in with its cursor, dots ticking after it once it is in.
	_spaced(mono, 'BLACK ICE  //  LOADING', Vector2(134, top + 8), 11, DIM, 2.2)
	var n := int(typed)
	var line := text.left(n)
	var px := 18
	var w := 0.0
	if n < text.length():
		_spaced(mono, line, Vector2(134, top + 36), px, WHITE, 1.4)
		w = _spaced_width(mono, line, px, 1.4)
		face.draw_rect(Rect2(134 + w + 3, top + 22, 9, 17), Color(LIT, 0.9))
	else:
		var dots: String = '' if finished else ['', '.', '..', '...'][int(since * 2.6) %% 4]
		_spaced(mono, line + dots, Vector2(134, top + 36), px, WHITE, 1.4)
	# The share in figures at the right.
	var pc := '%%d%%%%' %% int(round(shown_share * 100.0))
	var pw := mono.get_string_size(pc, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	face.draw_string(mono, Vector2(PLATE_W - 52 - pw, top + 8), pc, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, LIT)
	# The well of segments, let into the plate.
	var well := Rect2(22, top + 58, PLATE_W - 74, 26)
	face.draw_rect(well, Color(0.012, 0.012, 0.016, 0.92))
	face.draw_rect(Rect2(well.position, Vector2(well.size.x, 1)), Color(0, 0, 0, 1))
	face.draw_rect(Rect2(well.position + Vector2(0, well.size.y - 1), Vector2(well.size.x, 1)), Color(0.2, 0.19, 0.19, 0.8))
	var gap := 4.0
	var sw := (well.size.x - 12.0 - gap * (SEGMENTS - 1)) / SEGMENTS
	for i in SEGMENTS:
		var r := Rect2(well.position.x + 6.0 + i * (sw + gap), well.position.y + 8.0, sw, 10.0)
		if i < lit:
			var age := since - float(lit_at[i])
			var hot := clampf(1.0 - age / 0.5, 0.0, 1.0)
			var col := RED.lerp(LIT, 0.35).lerp(Color(1.0, 0.86, 0.75), hot * 0.85)
			face.draw_rect(r.grow(2.0), Color(LIT, 0.12 + 0.3 * hot))
			face.draw_rect(r, col)
		elif i == lit and not finished:
			var pulse := 0.5 + 0.5 * sin(since * 6.0)
			face.draw_rect(r, OFF.lerp(RED, 0.25 + 0.35 * pulse))
		else:
			face.draw_rect(r, OFF)
	# A light running along the well, so the load is seen alive.
	var run := fmod(since * 0.45, 1.6) - 0.3
	if run > 0.0 and run < 1.0:
		var x := well.position.x + run * well.size.x
		for j in 6:
			face.draw_rect(Rect2(x - j * 6.0, well.position.y + 2, 6, well.size.y - 4), Color(1, 0.5, 0.3, 0.05 * (6 - j) / 6.0))
'''

PLATE_SHADER = r'''shader_type canvas_item;
// The loading screen's plate: brushed iron flush to the lower left corner, its upper right corner cut at 45 degrees, a
// red hairline along its top and its cut, its lip catching the light, a soft shadow falling on the picture above and to
// the right; the hairline flaring as each new picture comes in.
uniform vec2 size = vec2(700.0, 138.0);
uniform float cut = 34.0;
uniform float shadow = 22.0;
uniform float flash = 0.0;
varying vec4 tint;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec2 px = UV * (size + vec2(shadow, shadow)) - vec2(0.0, shadow);
	// inside: distance in from the top, the right and the cut
	float dt = px.y;
	float dr = size.x - px.x;
	float dc = ((size.x - px.x) + px.y - cut) * 0.7071;
	float inside = min(min(dt, dr), dc);
	if (inside < 0.0) {
		float s = 1.0 - smoothstep(0.0, shadow, -inside);
		COLOR = vec4(0.0, 0.0, 0.0, 0.55 * pow(s, 1.7)) * tint;
	} else {
		float fine = hash(floor(px.x));
		float wide = hash(floor(px.x / 3.0) + 17.0);
		float broken = hash(floor(px.x) * 0.37 + floor(px.y / 41.0) * 91.0);
		float streak = 0.8 + 0.2 * fine + 0.18 * wide + 0.07 * (broken - 0.5);
		float away = 1.0 - 0.3 * smoothstep(0.0, 90.0, inside);
		vec3 c = vec3(0.062, 0.064, 0.072) * streak * away;
		c += vec3(1.0, 0.36, 0.12) * 0.03 * (1.0 - smoothstep(0.0, 18.0, inside));
		float lip = 1.0 - smoothstep(0.0, 1.2, abs(inside - 3.6));
		c += vec3(0.075, 0.068, 0.062) * lip;
		vec3 red = vec3(0.72, 0.09, 0.07) * (1.0 + 1.4 * flash) + vec3(0.25 * flash);
		c = mix(c, red, 1.0 - smoothstep(0.0, 1.3 + flash, inside));
		COLOR = vec4(c, 0.96) * tint;
	}
}
'''

GRADE_SHADER = r'''shader_type canvas_item;
// Over the pictures, as the menu's sky is: the corners darkened towards a cold black, a moving grain and faint lines.
uniform float vignette = 0.55;
uniform float grain = 0.07;

float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void fragment() {
	vec2 d = SCREEN_UV - vec2(0.5);
	d.x *= 1.25;
	float v = smoothstep(0.35, 0.95, length(d)) * vignette;
	float g = hash2(floor(FRAGCOORD.xy * 0.5) + floor(TIME * 18.0) * 13.0) * grain;
	float line = 0.03 * step(0.5, fract(FRAGCOORD.y * 0.5));
	COLOR = vec4(0.01, 0.015, 0.03, clamp(v + line + g, 0.0, 1.0));
}
'''


def tscn_string(s):
    assert '"' not in s and "\\" not in s, "built-in sources may hold no double quotes or backslashes"
    return '"' + s + '"'


script = SCRIPT % {"PLATE_W": PLATE_W, "PLATE_H": PLATE_H}
out = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_loading"]
script/source = {tscn_string(script)}

[sub_resource type="Shader" id="Shader_plate"]
code = {tscn_string(PLATE_SHADER)}

[sub_resource type="ShaderMaterial" id="Material_plate"]
shader = SubResource("Shader_plate")

[sub_resource type="Shader" id="Shader_grade"]
code = {tscn_string(GRADE_SHADER)}

[sub_resource type="ShaderMaterial" id="Material_grade"]
shader = SubResource("Shader_grade")

[sub_resource type="Gradient" id="Gradient_ember"]
offsets = PackedFloat32Array(0, 0.15, 0.7, 1)
colors = PackedColorArray(1, 0.55, 0.2, 0, 1, 0.5, 0.18, 0.75, 0.9, 0.25, 0.1, 0.35, 0.6, 0.1, 0.05, 0)

[node name="LoadingScene" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_loading")

[node name="grade" type="ColorRect" parent="."]
material = SubResource("Material_grade")
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2

[node name="embers" type="CPUParticles2D" parent="."]
amount = 60
lifetime = 6.0
preprocess = 6.0
emission_shape = 3
emission_rect_extents = Vector2(960, 3)
direction = Vector2(0, -1)
spread = 30.0
gravity = Vector2(0, -4)
initial_velocity_min = 8.0
initial_velocity_max = 26.0
angular_velocity_min = -40.0
angular_velocity_max = 40.0
scale_amount_min = 1.0
scale_amount_max = 2.4
color_ramp = SubResource("Gradient_ember")

[node name="plate" type="ColorRect" parent="."]
material = SubResource("Material_plate")
layout_mode = 0
offset_right = {PLATE_W}
offset_bottom = {PLATE_H}
mouse_filter = 2

[node name="face" type="Control" parent="plate"]
layout_mode = 0
offset_right = {PLATE_W}
offset_bottom = {PLATE_H}
mouse_filter = 2
'''
open(OUT, "w").write(out)
print("wrote", OUT)
