"""The game's yes-or-no dialog as a scene (2026-12-20): eu3dialog.gui's DefaultDialog - changing a law, making a puppet,
liberating a country, the game menu's Resign and Quit, a country's offer to the player - drawn as a card in the middle
of the dimmed screen: the two countries' flags, the title in stencil, the question in its colours, Cancel and a red OK.
It rises into place and sinks as it goes, by itself: the engine's motion for it (a blur, a copy of the screen) is taken
out of windows.txt.

Scene written: interface/openhoi/scenes/dlg_yesno.tscn (windows DefaultDialog and DefaultConfirm, the same without flags).

Usage: python make_confirm_scene.py <BlackICE checkout>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# The game's yes-or-no dialog, drawn by OpenHOI3 from this scene instead of its window in interface/eu3dialog.gui
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_confirm_scene.py - change that, not this).

const KIND := 'yesno'
const CARD_W := 680.0
var appear := 1.0
var motion: Tween
var going := false
var veil: ColorRect
var last_sig := ''
var lines := []
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, [])

func _ready():
	_collect(self)
	veil = get_node_or_null('Veil')
	appear = 0.0

func _notification(what):
	if what != NOTIFICATION_VISIBILITY_CHANGED:
		return
	# While it goes the engine holds it outside its hidden window, which tells it it is shown: its window says.
	if not is_visible_in_tree() or window == null or not window.visible:
		return
	going = false
	_come()

func _come():
	if motion != null:
		motion.kill()
	appear = 0.0
	motion = create_tween()
	motion.tween_property(self, 'appear', 1.0, 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

func openhoi_going() -> float:
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'appear', 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	return 0.17

# The screen in this scene's terms: the dialog stands in its middle whatever its window's place.
func _screen() -> Rect2:
	var inv := get_global_transform_with_canvas().affine_inverse()
	var view := get_viewport_rect().size
	return Rect2(inv * Vector2.ZERO, inv.basis_xform(view))

func _card() -> Rect2:
	var sc := _screen()
	var h := 236.0 + lines.size() * 25.0
	var c := sc.get_center()
	return Rect2(c.x - CARD_W / 2.0, c.y - h / 2.0 - 30.0 + (1.0 - appear) * 30.0, CARD_W, h)

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if appear == 0.0 and not going and (motion == null or not motion.is_running()):
		_come()
	var raw: String = _st('Description').get('text', '')
	lines = _rich_wrap(raw, CARD_W - 96.0, 18)
	modulate.a = appear
	var sc := _screen()
	if veil != null:
		veil.position = sc.position
		veil.size = sc.size
	var card := _card()
	var kw := 190.0
	var ky := card.end.y - 32.0 - 44.0
	_put(el.get('DeclineButton'), Vector2(card.get_center().x - 12.0 - kw, ky), Vector2(kw, 44))
	_put(el.get('AgreeButton'), Vector2(card.get_center().x + 12.0, ky), Vector2(kw, 44))
	_ease_lights(delta)
	var sig := '%s|%s|%s|%s|%s|%s' % [appear, _txt('Title'), raw, light.get('AgreeButton', 0.0), light.get('DeclineButton', 0.0), sc]
	if sig != last_sig:
		last_sig = sig
		queue_redraw()

# A text with its colour escapes broken into lines at a width, each line beginning with the colour it continues in.
func _rich_wrap(raw: String, room: float, px: int) -> Array:
	var out := []
	var code := ''
	for para in raw.split(char(10)):
		var line := ''
		var plain_line := ''
		for word in para.split(' '):
			var plain_word := _plain(word)
			var tried: String = plain_word if plain_line == '' else plain_line + ' ' + plain_word
			if plain_line != '' and text_font.get_string_size(tried, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
				out.append(line)
				line = code + word
				plain_line = plain_word
			else:
				line = (code + word) if line == '' else line + ' ' + word
				plain_line = tried
			var parts := word.split(char(167))
			for i in range(1, parts.size()):
				code = char(167) + parts[i].substr(0, 1)
		out.append(line)
	return out

func _rich_width(raw: String, px: int) -> float:
	return text_font.get_string_size(_plain(raw), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x

func _rich(raw: String, at: Vector2, px: int, base: Color):
	var x := at.x
	var col := base
	var parts := raw.split(char(167))
	for i in range(parts.size()):
		var part: String = parts[i]
		if i > 0:
			var c := part.substr(0, 1)
			part = part.substr(1)
			if c == 'R':
				col = BAD
			elif c == 'G':
				col = GOOD
			elif c == 'Y' or c == 'O':
				col = MID
			else:
				col = base
		if part == '':
			continue
		draw_string(text_font, Vector2(x, at.y), part, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
		x += text_font.get_string_size(part, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x

func _flag(n: String, r: Rect2):
	var s := _st(n)
	var flag = s.get('flag')
	if not s.get('shown', false) or flag == null:
		return
	draw_rect(r.grow(2.0), Color(0, 0, 0, 0.8))
	draw_texture_rect(flag, r, false)
	draw_rect(r.grow(2.0), Color(1, 1, 1, 0.12), false, 1.0)

func _draw():
	if window == null:
		return
	if veil != null:
		veil.color = Color(0.008, 0.008, 0.012, 0.62)
	var card := _card()
	draw_colored_polygon(_cut(Rect2(card.position + Vector2(10, 12), card.size), 18.0), Color(0, 0, 0, 0.5))
	draw_colored_polygon(_cut(card, 18.0), Color(0.052, 0.053, 0.06, 0.985))
	draw_rect(Rect2(card.position, Vector2(card.size.x, 3.0)), RED)
	draw_rect(Rect2(card.position + Vector2(0, 3), Vector2(card.size.x, 1.0)), Color(1, 1, 1, 0.08))
	var cx := card.get_center().x
	# The two countries' flags at either side of the title.
	_flag('LeftShield', Rect2(card.position.x + 34.0, card.position.y + 34.0, 66, 44))
	_flag('RightShield', Rect2(card.end.x - 34.0 - 66.0, card.position.y + 34.0, 66, 44))
	var title: String = _txt('Title').to_upper()
	_text(stencil, title, Vector2(cx, card.position.y + 72.0), _fit(stencil, title, card.size.x - 260.0, 36, 18, 1.5), WHITE, 1.5, 1)
	draw_line(Vector2(cx - 28.0, card.position.y + 92.0), Vector2(cx + 28.0, card.position.y + 92.0), RED, 2.0)
	var y := card.position.y + 138.0
	for line in lines:
		_rich(line, Vector2(cx - _rich_width(line, 18) / 2.0, y), 18, REST)
		y += 25.0
	draw_line(Vector2(card.position.x + 34.0, card.end.y - 96.0), Vector2(card.end.x - 34.0, card.end.y - 96.0), Color(1, 1, 1, 0.05), 1.0)
	_key_for('DeclineButton', '', false, 14)
	_key_for('AgreeButton', '', true, 14)
'''

SCRIPT = HEAD + KIT + PART


def write(root):
    src = esc(SCRIPT)
    assert '\\' not in src, 'no backslashes in built-in sources'
    body = '\n'.join(['[node name="Veil" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 0',
                      'show_behind_parent = true', 'color = Color(0, 0, 0, 0.62)']) + '\n\n'
    for n in ['Title', 'Description', 'LeftShield', 'RightShield', 'AgreeButton', 'DeclineButton']:
        body += node(n, meta={'openhoi_element': '"bare"'})
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_yesno"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_yesno")

{body}'''
    out = os.path.join(root, 'interface/openhoi/scenes/dlg_yesno.tscn')
    open(out, 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def strip_motion(root):
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    raw, n = re.subn(r'window_motion = \{ window = "Default(Dialog|Confirm)"[^\r\n]*' + re.escape(nl), '', raw)
    open(path, 'wb').write(raw.encode('cp1252'))
    return n


def main():
    root = sys.argv[1]
    write(root)
    print('motions taken out:', strip_motion(root))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN yes-or-no dialog (make_confirm_scene.py)'
    end = '# END yes-or-no dialog'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    # DefaultConfirm is the same dialog without the two flags - unassigning all leaders, disbanding a unit: the same scene.
    lines = [begin, 'window_scene = { window = "DefaultDialog" scene = "interface/openhoi/scenes/dlg_yesno.tscn" }',
             'window_scene = { window = "DefaultConfirm" scene = "interface/openhoi/scenes/dlg_yesno.tscn" }', end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))


if __name__ == '__main__':
    main()
