"""Writes the lobby's side windows as scenes: the options, the game rules, the replay keys and the chosen nation.

    python make_lobby_scenes.py <BlackICE>/interface/openhoi/scenes

Each window hosts the engine's elements by their names: the ones it draws itself bare, each with a meta 'face' that says
how (FACES below), the rest as declared. One script, written into each scene, draws every face from how its element stands
(window.State): kept in one place here so the windows stay alike.
"""
import sys

OUT = sys.argv[1]

from scene_faces import FACES, esc, node, bare, shown, STUBS, scene as write_scene


def scene(fname, what, gui, body, extra='', more=STUBS, subs=''):
    write_scene(OUT, fname, what, gui, body, extra=extra, more=more, subs=subs)


NATION_MORE = r'''
# The chosen nation's flag, waving: the engine's shield is built bare, and its flag drawn here on cloth.
func _ready_more():
	$flag.material.set_shader_parameter('seed', randf() * 10.0)

func _process_more(_delta):
	var s: Dictionary = _state_of($player_shield)
	var flag = s.get('flag', null)
	var shown: bool = flag != null and s.get('shown', false)
	$flag.visible = shown
	if not shown:
		return
	if $flag.texture != flag:
		$flag.texture = flag
	# Where the shield stood, left of the nation's name: BlackICE's own place for it.
	$flag.position = Vector2(10.0, 20.0)
	$flag.size = Vector2(54.0, 38.0)

func _draw_more():
	if not $flag.visible:
		return
	# The staff it flies from.
	var at: Vector2 = $flag.position
	draw_rect(Rect2(at.x - 4.0, at.y - 5.0, 2.0, 50.0), Color(0.2, 0.19, 0.19))
	draw_rect(Rect2(at.x - 5.0, at.y - 7.0, 4.0, 3.0), Color(0.5, 0.42, 0.3))

func _draw_under():
	pass
'''

FLAG_SHADER = r'''shader_type canvas_item;
// A flag on cloth: waves running out from the staff at its left, growing towards its free end, the folds shaded light
// and dark, the edges a little ragged by the wave.
uniform float seed = 0.0;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	float x = UV.x;
	float t = TIME * 2.4 + seed;
	float wave = sin(x * 9.0 - t) * 0.5 + sin(x * 15.0 - t * 1.6 + 1.3) * 0.22;
	float amp = 0.07 * smoothstep(0.0, 0.85, x);
	vec2 uv = vec2(x, (UV.y - 0.5) * (1.0 + 0.12 * amp) + 0.5 + wave * amp);
	if (uv.y < 0.0 || uv.y > 1.0) {
		discard;
	}
	vec4 c = texture(TEXTURE, uv);
	float slope = cos(x * 9.0 - t) * 0.5 + cos(x * 15.0 - t * 1.6 + 1.3) * 0.33;
	float shade = 1.0 + slope * 0.28 * smoothstep(0.0, 0.6, x);
	c.rgb *= shade;
	// A little darker towards the staff, where the cloth gathers.
	c.rgb *= 0.82 + 0.18 * smoothstep(0.0, 0.25, x);
	COLOR = c * tint;
}
'''


# The options: seven rows, each a label, a value in its slot between two arrows.
rows = ['difficulty', 'arcade', 'diplomacy', 'production', 'technology', 'politics', 'intel']
body = bare('optiontext', 'title')
for r in rows:
    body += bare(r, 'label')
    body += bare(f'{r}_prev', 'prev', pair=f'{r}_next')
    body += bare(f'{r}_next', 'next')
    body += bare(f'{r}_box', 'value', centre=283.0, room=104.0)
scene('lobby_options.tscn', "The lobby's options", "options.gui's option_window", body)

body = bare('title', 'title')
for b in ['statistics', 'other_files', 'record_replay', 'wiki_intel']:
    body += bare(b, 'check') + bare(f'{b}_label', 'label') + bare(f'{b}_help', 'help')
body += bare('wiki_behavior', 'cycle') + bare('wiki_behavior_label', 'label') + bare('wiki_behavior_help', 'help')
scene('lobby_rules.tscn', "The lobby's game rules", "interface/openhoi/lobbyrules.gui's openhoi_lobby_rules", body)

body = ''.join(bare(b, 'key') for b in ['watch_replay', 'export_replay', 'import_replay'])
scene('lobby_replay.tscn', "The lobby's replay keys", "interface/openhoi/lobbyreplay.gui's openhoi_lobby_replay", body)

subs = f'''
[sub_resource type="Shader" id="Shader_flag"]
code = "{esc(FLAG_SHADER)}"

[sub_resource type="ShaderMaterial" id="Material_flag"]
shader = SubResource("Shader_flag")
'''
body = bare('player_shield', 'none')
for name in ['icon_factions', 'selected_nation_label', 'selected_fog', 'head_of_state_label', 'head_of_state',
             'photo_head_of_state', 'wars_label']:
    body += shown(name)
body += '''[node name="flag" type="TextureRect" parent="."]
visible = false
material = SubResource("Material_flag")
layout_mode = 0
offset_right = 62.0
offset_bottom = 44.0
mouse_filter = 2
expand_mode = 1
stretch_mode = 0

'''
scene('lobby_nation.tscn', "The lobby's chosen nation", "lobby.gui's singleplayer", body,
      extra=' Its shield is built bare, and the nation\'s flag waves in its place.', more=NATION_MORE, subs=subs)
print('written')
