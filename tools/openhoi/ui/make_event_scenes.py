"""The event windows and the message popups as scenes (2026-12-20).

The windows written: eventwindow.gui's EventWindow and event_province_window.gui's Event_Province_Window (an event: its
photograph, title, the province's subtitle, the text in a well that scrolls, its options as wide keys under it, the card
growing with them and kept on the screen), eu3dialog.gui's DefaultPopup (a message: the two countries' flags, the line
that says who reports, the title, the text, OK - or OK and Goto) and CombatStartPopup (the same with the battle's two
columns). Each is an iron card that rises in, and shrinks as it goes. Cards stacked over each other show the stack: the
ones under the top one stand up and to the left of it, darker, under its shadow, and the top one counts them.

The DDS-era generator make_event_screens.py drew these from pictures: do not run it again for the windows (its font
overrides in core.gfx are still what other screens use).

Scenes written: interface/openhoi/scenes/ev_event.tscn, ev_pevent.tscn, ev_popup.tscn, ev_combat.tscn.

Usage: python make_event_scenes.py <BlackICE checkout>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# An event's window or a message's popup, drawn by OpenHOI3 from this scene instead of its window in the interface files
# (interface/openhoi/scenes.txt; written by tools/openhoi/ui/make_event_scenes.py - change that, not this).

const KIND := '@KIND@'
const W := 600.0
const PAD := 20.0
const LH := 25.0
const PX := 18
const OPX := 17
const OLH := 22.0
const PIC_H := 250.0
const HEAD_H := 40.0
# Where a card under the top one stands, for each card over it, and how much darker it is.
const STEP := 28.0
const INSET := 9.0
const LEVELS := 3
# The top bar and its tabs: no card stands under them.
const BAR := 108.0
const SHADE := 0.18

var appear := 0.0
var shrink := 0.0
var motion: Tween
var going := false
var shown_at := 0
var base := Vector2.ZERO        # the card's top left, laid out
var origin := Vector2.ZERO      # where it is drawn this frame: laid out, moved for the stack and the entrance
var card_size := Vector2.ZERO
var pic := Rect2()
var title_lines := []
var title_px := 30
var title_y := 0.0
var sub_y := 0.0
var body := Rect2()
var body_lines := []
var body_tall := 0.0
var scroll := 0.0
var scroll_to := 0.0
var cols := []
var cols_rect := Rect2()
var keys_y := 0.0
var opts := []                  # each: [button, rect in the card, lines]
var opt_light := {}
var opt_host: Node
var body_node: Control
var catch: Control
var depth := 0.0
var depth_to := 0
var band: Node
var deck := Rect2()             # the top card's place, in this scene's terms, for a card under it
var stack := 1
var tick := 0.0
var laid_key := ''
var was_under := false
var was_top := false
var last_under := Rect2()       # where it was last drawn as a card under others
var from_rect := Rect2()        # where it rises from, brought to the top
var reveal := 1.0               # nought to one as a card brought to the top opens out
var send := 0.0                 # nought to one as the top card is put to the back
var sending := false
var bump_seen := -1
var joined := false
var shade_box: StyleBoxFlat
var shade_under: StyleBoxFlat
var shuffle: Button
var shuffle_light := 0.0
var punch := 0.0                # nought to one to nought: the card answered thrown at the player for a moment
var seal := 0.0                 # nought to one: the card answered shut into a red-hot line through the option taken
var seal_y := 0.0
var taken := -1
var last_sig := ''
var last_body := ''
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['BI_EV_EVENT', 'BI_EV_REPORT', 'BI_EV_BATTLE', 'BI_EV_SHUFFLE'])
	# The window's own box, the original's, takes no click: only what the card draws does (its Catch, keys, text). Left
	# taking them, a card under the deck caught clicks where its box had stood after the deck was dragged away.
	w.mouse_filter = Control.MOUSE_FILTER_IGNORE

func _ready():
	_collect(self)
	if KIND == 'event':
		opt_host = get_node_or_null('event_option_offset')
	elif KIND == 'pevent':
		opt_host = get_node_or_null('event_province_option_offset')
	body_node = get_node('Body')
	body_node.draw.connect(_draw_body)
	body_node.gui_input.connect(_wheel)
	catch = get_node('Catch')
	catch.gui_input.connect(_raise)
	# What the card only reads - its texts, its picture, the flags - takes no mouse: their boxes, where the original's
	# window put them, lie under the card's own keys (the picture's under the shuffle key's left half).
	for n in ['Title', 'Subtitle', 'Description', 'event_images', 'Header', 'Line1', 'Line2', 'Line3', 'Line4', 'Line5',
			'Line6', 'LeftShield', 'RightShield']:
		_quiet(el.get(n))
	shuffle = get_node('Shuffle')
	shuffle.pressed.connect(_shuffle)
	shuffle.set_meta('openhoi_tooltip', words.get('BI_EV_SHUFFLE', ''))
	add_to_group(_deck_name())
	# A soft shadow, worked out by the engine's own box: the card's cast on the map and the cards under it.
	shade_box = StyleBoxFlat.new()
	shade_box.draw_center = false
	shade_box.shadow_color = Color(0, 0, 0, 0.6)
	shade_box.shadow_size = 30
	shade_under = StyleBoxFlat.new()
	shade_under.draw_center = false
	shade_under.shadow_color = Color(0, 0, 0, 0.45)
	shade_under.shadow_size = 12
	appear = 0.0
	var keeper: Node = (Engine.get_main_loop() as SceneTree).root
	if not keeper.has_meta('bi_snd_warm'):
		keeper.set_meta('bi_snd_warm', true)
		_play.call_deferred('sound/openhoi/ev_seal.wav', -80.0)
		_play.call_deferred('sound/openhoi/ev_shuffle.wav', -80.0)

func _quiet(n):
	if n == null or not (n is Control):
		return
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for child in n.get_children():
		_quiet(child)

# A sound of the mod's played over the game, on a player of its own kept by the tree's root, so that it outlives the
# card that played it.
func _play(path: String, db: float):
	if not is_inside_tree():
		return
	var keeper: Node = get_tree().root
	var key := 'bi_snd_' + path.get_file().get_basename()
	var stream: AudioStream = keeper.get_meta(key) if keeper.has_meta(key) else null
	if stream == null:
		stream = AudioStreamWAV.load_from_file(window.ModFile(path))
		keeper.set_meta(key, stream)
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = window.EffectsVolumeDb() + db
	keeper.add_child(player)
	player.finished.connect(player.queue_free)
	player.play()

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
	shrink = 0.0
	shown_at = Time.get_ticks_msec()
	motion = create_tween()
	motion.tween_property(self, 'appear', 1.0, 0.26).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

# Going, answered: sealed. The card is thrown at the player for an instant, a red-white flash over it, then shut hard
# into a red-hot line through the option taken, which dies away - with a stamp on iron. The deck closes up behind it
# at once. (Put to the back is another motion and another sound: it sinks and slides away.)
func openhoi_going() -> float:
	going = true
	_bump()
	# The last card of its deck gone: the deck's place is forgotten, so the next deck opens where the game puts it.
	if _cards().is_empty():
		var keeper: Node = get_tree().root
		for k in ['bi_deckwin_', 'bi_deck_']:
			if keeper.has_meta(k + _deck_name()):
				keeper.remove_meta(k + _deck_name())
	if motion != null:
		motion.kill()
	seal_y = card_size.y / 2.0
	var best := 0.05
	taken = -1
	for i in range(opts.size()):
		var v: float = opt_light.get(i, 0.0)
		if v > best:
			best = v
			taken = i
			seal_y = opts[i][1].get_center().y
	if opts.size() == 0 and card_size.y > 0.0:
		seal_y = keys_y + 23.0
	_play('sound/openhoi/ev_seal.wav', -3.0)
	motion = create_tween()
	motion.tween_property(self, 'punch', 1.0, 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	motion.tween_property(self, 'seal', 1.0, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_property(self, 'shrink', 1.0, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	return 0.45

func _deck_name() -> String:
	return 'bi_cards_event' if KIND == 'event' or KIND == 'pevent' else 'bi_cards_popup'

# Told to every card of the deck: it has changed (a card came, went, was raised or put back), look again now.
func _bump():
	var keeper: Node = get_tree().root
	var key := 'bi_bump_' + _deck_name()
	keeper.set_meta(key, int(keeper.get_meta(key, 0)) + 1)

# The deck's cards shown, the one drawn first first: events of both kinds in every place of the HUD they stand in are
# one deck, as the popups are another.
func _cards() -> Array:
	var out := []
	for c in get_tree().get_nodes_in_group(_deck_name()):
		if not is_instance_valid(c) or c.going or c.window == null:
			continue
		var v = c.window.get_parent()
		if v == null or not v.visible or not c.window.visible:
			continue
		out.append(c)
	out.sort_custom(func(a, b): return b.is_greater_than(a))
	return out

func _screen() -> Rect2:
	var inv := get_global_transform_with_canvas().affine_inverse()
	return Rect2(inv * Vector2.ZERO, inv.basis_xform(get_viewport_rect().size))

# How many cards of the deck stand over this one, and how many there are.
func _stack():
	var own: Node = window.get_parent()
	band = own.get_parent() if own != null else null
	var cards := _cards()
	stack = max(cards.size(), 1)
	var i := cards.find(self)
	depth_to = 0 if i < 0 else min(cards.size() - 1 - i, LEVELS + 1)

# The card moved in the deck: to its front (a click on what shows of it) or to its back (the shuffle key). The windows
# are the engine's; only the order they are drawn in changes, across the places of the HUD where it must.
func _move_card(front: bool):
	var cards := _cards()
	var own: Node = window.get_parent()
	if cards.size() < 2 or own == null:
		return
	var ref: Node = (cards[cards.size() - 1] if front else cards[0]).window.get_parent()
	var place: Node = ref.get_parent()
	if own.get_parent() != place:
		own.reparent(place, false)
	if front:
		place.move_child(own, place.get_child_count() - 1)
	else:
		place.move_child(own, ref.get_index())
	_bump()

func _options() -> Array:
	var found := []
	if opt_host == null:
		return found
	for b in opt_host.get_children():
		if b is Control and String(b.name).begins_with('event_option'):
			found.append(b)
	found.sort_custom(func(a, b): return String(a.name).naturalnocasecmp_to(String(b.name)) < 0)
	return found

func _lay():
	var sc := _screen()
	var inner := W - 2.0 * PAD
	var y := HEAD_H
	if KIND == 'event' or KIND == 'pevent':
		pic = Rect2(PAD, y, inner, PIC_H)
		y += PIC_H + 22.0
	else:
		y += 8.0
	var title := _txt('Line1' if KIND == 'popup' or KIND == 'combat' else 'Title').to_upper()
	var room := inner if KIND == 'event' or KIND == 'pevent' else inner - 180.0
	title_px = 30
	title_lines = _wrap(stencil, title, room, title_px)
	while title_lines.size() > 2 and title_px > 20:
		title_px -= 2
		title_lines = _wrap(stencil, title, room, title_px)
	if KIND == 'popup' or KIND == 'combat':
		y += 24.0 + max(0.0, 30.0 - title_lines.size() * 10.0)
	title_y = y + title_px * 0.9
	y += title_lines.size() * (title_px + 6.0)
	sub_y = 0.0
	if KIND == 'pevent' and _txt('Subtitle') != '':
		sub_y = y + 14.0
		y += 26.0
	y += 26.0
	# The text: an event's description, or a message's lines one under the other.
	var raw := ''
	if KIND == 'event' or KIND == 'pevent':
		raw = _st('Description').get('text', '')
	else:
		var parts := []
		for i in range(2, 7):
			var line: String = _st('Line%d' % i).get('text', '') if _st('Line%d' % i).get('shown', false) else ''
			if _plain(line) != '':
				parts.append(line)
		raw = char(10).join(parts)
	body_lines = _rich_wrap(raw, inner - 36.0, PX) if _plain(raw) != '' else []
	body_tall = body_lines.size() * LH + 26.0
	# The battle's two columns under the text.
	cols = []
	var cols_h := 0.0
	if KIND == 'combat':
		# The battle's columns are the engine's own text, shown: they hold the sides' flags and their units' signs.
		var tall := 0.0
		for side in [['Line_left_1', 'Line_left_2'], ['Line_right_1', 'Line_right_2']]:
			var h := 0.0
			for n in side:
				var e = el.get(n)
				if e != null and e.is_visible_in_tree():
					h += e.size.y + 6.0
			tall = max(tall, h)
		cols = [1, 1]
		cols_h = tall + 24.0
	# The options, each as many lines as its words take (three at most), or the popup's keys.
	opts = []
	var opts_h := 0.0
	for b in _options():
		var words_raw: String = window.StateOf(b).get('text', '')
		var lines := _rich_wrap(words_raw, inner - 76.0, OPX)
		if lines.size() > 3:
			lines = lines.slice(0, 3)
		var h: float = max(46.0, 22.0 + lines.size() * OLH)
		opts.append([b, Rect2(PAD, 0.0, inner, h), lines])
		opts_h += h + 8.0
	var keys_h := 0.0 if opts.size() > 0 else 86.0
	var fixed := y + cols_h + (18.0 if cols_h > 0.0 else 0.0) + opts_h + keys_h + 22.0
	# Room above the card for the strips of the cards under it.
	var reserve: float = STEP * min(stack - 1, LEVELS)
	var most: float = sc.size.y - 24.0 - fixed - max(BAR + reserve - 0.0, 0.0)
	var shown_h := 0.0
	if body_lines.size() > 0:
		shown_h = clamp(body_tall, 90.0, max(most, 90.0))
	body = Rect2(PAD, y, inner, shown_h)
	y += shown_h + (18.0 if shown_h > 0.0 else 0.0)
	if cols_h > 0.0:
		cols_rect = Rect2(PAD, y, inner, cols_h)
		y += cols_h + 18.0
	for o in opts:
		o[1].position.y = y
		y += o[1].size.y + 8.0
	keys_y = y + 10.0
	y += keys_h + 14.0
	card_size = Vector2(W, y)
	scroll_to = clamp(scroll_to, 0.0, max(body_tall - body.size.y, 0.0))
	# The card about its window's middle, at its window's top, moved up as far as it would cross the screen's foot.
	var x := (size.x - W) / 2.0
	var top: float = max(0.0, sc.position.y + BAR + reserve)
	var foot: float = sc.end.y - 12.0
	if top + card_size.y > foot:
		top = max(foot - card_size.y, sc.position.y + BAR)
	base = Vector2(x, top)

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	if appear == 0.0 and not going and (motion == null or not motion.is_running()):
		_come()
	tick -= delta
	var bumps: int = get_tree().root.get_meta('bi_bump_' + _deck_name(), 0)
	if bumps != bump_seen:
		bump_seen = bumps
		tick = 0.0
	if tick <= 0.0:
		tick = 0.15
		_stack()
		# Brought to the top of the deck: it opens out from the strip it was, its words coming up as it does.
		if depth_to == 0 and not was_top and last_under.size.x > 0.0 and not going:
			from_rect = last_under
			depth = 0.0
			laid_key = ''
			reveal = 0.0
			var rise := create_tween()
			rise.tween_property(self, 'reveal', 1.0, 0.34).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		was_top = depth_to == 0
		# Laid out again only when what it shows has changed, and only as the top card: a card under others shows a strip.
		if depth_to == 0:
			var key := _lay_key()
			if key != laid_key:
				laid_key = key
				_lay()
				for n in ['event_images', 'Title', 'Description']:
					_quiet(el.get(n))
	depth += (float(depth_to) - depth) * min(1.0, delta * 9.0)
	if abs(depth - float(depth_to)) < 0.002:
		depth = float(depth_to)
	scroll += (scroll_to - scroll) * min(1.0, delta * 14.0)
	if abs(scroll - scroll_to) < 0.3:
		scroll = scroll_to
	var sc := _screen()
	# The top card tells the cards under it where it stands; they stand behind it, a strip of each showing above it.
	var at := base
	var keeper: Node = get_tree().root
	# The deck moves as one: the top card's window, dragged where the player puts it, is followed by every card's under
	# it - so the next card brought up opens where the deck stands, and nothing of a card is left where it was.
	var win_key := 'bi_deckwin_' + _deck_name()
	# A card coming to a deck that stands somewhere joins it there.
	if not joined:
		joined = true
		if stack > 1 and keeper.has_meta(win_key):
			# Kept on the screen, should it have changed size since the deck was put there.
			var kept: Vector2 = keeper.get_meta(win_key)
			var view := get_viewport_rect().size
			kept.x = clampf(kept.x, 0.0, maxf(0.0, view.x - window.size.x))
			kept.y = clampf(kept.y, 0.0, maxf(0.0, view.y - window.size.y))
			window.global_position = kept
			laid_key = ''
			tick = 0.0
	if depth_to == 0 and not going and not sending:
		keeper.set_meta(win_key, window.global_position)
	elif depth_to > 0 and keeper.has_meta(win_key):
		var at_win: Vector2 = keeper.get_meta(win_key)
		if window.global_position != at_win:
			window.global_position = at_win
	var deck_key := 'bi_deck_' + _deck_name()
	if depth_to == 0 and not going and not sending:
		keeper.set_meta(deck_key, Rect2(get_global_transform() * base, card_size))
	elif keeper.has_meta(deck_key):
		var top: Rect2 = keeper.get_meta(deck_key)
		deck = Rect2(get_global_transform().affine_inverse() * top.position, top.size)
		if depth_to > 0:
			at = deck.position
	origin = at + Vector2(INSET * depth, -STEP * depth + (1.0 - appear) * 22.0)
	# Put to the back: it sinks a little first.
	origin.y += send * 34.0
	var under := depth_to > 0 and deck.size.y > 0.0
	var shown_size := deck.size - Vector2(2.0 * INSET * depth, 0.0) if under else card_size
	# Deeper than the strips shown, a card stands hidden behind those that show.
	if depth_to > LEVELS:
		origin = at + Vector2(INSET * LEVELS, -STEP * LEVELS)
		shown_size = deck.size - Vector2(2.0 * INSET * LEVELS, 0.0)
	# The entrance and the going: the card grows into place and is drawn in as it goes, faded with both.
	pivot_offset = origin + shown_size / 2.0
	var k := (0.97 + 0.03 * appear) * (1.0 + 0.035 * punch * (1.0 - seal))
	scale = Vector2(k, k)
	if going:
		# Shut about the option taken: down to a line, a little narrower as it closes.
		pivot_offset = Vector2(origin.x + W / 2.0, origin.y + seal_y)
		scale = Vector2(k * (1.0 - 0.05 * seal), k * max(1.0 - seal, 0.012))
	var dark: float = max(1.0 - SHADE * depth - 0.4 * send, 0.45)
	modulate = Color(dark, dark, dark, appear * (1.0 - shrink) * (0.0 if depth_to > LEVELS else 1.0))
	if under:
		last_under = Rect2(origin, shown_size)
	catch.position = origin
	catch.size = shown_size
	body_node.position = origin + body.position
	body_node.size = body.size
	body_node.visible = body.size.y > 0.0 and not under
	body_node.modulate.a = clamp((reveal - 0.55) / 0.45, 0.0, 1.0)
	# The shuffle key over the deck's count, on the top card of a deck of more than one.
	var sign_at := Rect2(origin + Vector2(W - PAD - 56.0, 10.0), Vector2(56, 26))
	shuffle.visible = not under and stack > 1 and not going and not sending
	shuffle.position = sign_at.position
	shuffle.size = sign_at.size
	var sl := 1.0 if shuffle.visible and shuffle.is_hovered() else 0.0
	shuffle_light = sl if abs(sl - shuffle_light) < 0.003 else shuffle_light + (sl - shuffle_light) * min(1.0, delta * 12.0)
	if under != was_under:
		was_under = under
		for n in ['CenterOK', 'AgreeButton', 'DeclineButton']:
			var e = el.get(n)
			if e != null:
				e.get_parent().visible = not under
		for o in opts:
			if is_instance_valid(o[0]):
				o[0].visible = not under
	if under:
		var usig := '%s|%s' % [origin, shown_size]
		if usig != last_sig:
			last_sig = usig
			queue_redraw()
		return
	_ease_lights(delta)
	var since := (Time.get_ticks_msec() - shown_at) / 1000.0
	var sig := '%s|%s|%s|%s|%s|%s|%s|%s|%s|%s' % [origin, card_size, depth_to, stack, since < 1.1, deck, reveal, shuffle_light, punch, seal]
	for i in range(opts.size()):
		var o: Array = opts[i]
		var b: Control = o[0]
		if not is_instance_valid(b):
			continue
		var r: Rect2 = o[1]
		b.position = origin + r.position - (b.get_parent() as Control).position
		if b.size.x > 0.0 and b.size.y > 0.0:
			b.scale = r.size / b.size
		var s: Dictionary = window.StateOf(b)
		var to := 1.0 if s.get('hovered', false) and not s.get('disabled', false) else 0.0
		var v: float = opt_light.get(i, 0.0)
		v = to if abs(to - v) < 0.003 else v + (to - v) * min(1.0, delta * 12.0)
		opt_light[i] = v
		sig += '|%s%s%s%s' % [v, s.get('disabled', false), s.get('chosen', false), s.get('held', false)]
	if KIND == 'popup' or KIND == 'combat':
		_lay_keys()
		_lay_cols()
		for n in ['CenterOK', 'AgreeButton', 'DeclineButton']:
			sig += '|%s' % light.get(n, 0.0)
	if sig != last_sig:
		last_sig = sig
		queue_redraw()
	var bsig := '%s|%s|%s' % [scroll, body_lines.size(), body.size]
	if bsig != last_body:
		last_body = bsig
		body_node.queue_redraw()

# The popup's keys at its foot: OK alone in the middle, or OK and Goto side by side.
# What the layout hangs on, cheaply: how long the texts are, the stack, the screen, the options.
func _lay_key() -> String:
	var n := 0
	for k in ['Title', 'Subtitle', 'Description', 'Header', 'Line1', 'Line2', 'Line3', 'Line4', 'Line5', 'Line6']:
		var e = el.get(k)
		if e != null:
			n += String(window.StateOf(e).get('text', '')).length()
	var count: int = opt_host.get_child_count() if opt_host != null else 0
	return '%d|%d|%s|%d' % [n, stack, get_viewport_rect().size, count]

func _lay_keys():
	var kw := 210.0
	var cx := origin.x + W / 2.0
	var ky := origin.y + keys_y
	if _st('CenterOK').get('shown', false):
		_put(el.get('CenterOK'), Vector2(cx - kw / 2.0, ky), Vector2(kw, 46))
	_put(el.get('AgreeButton'), Vector2(cx - 12.0 - kw, ky), Vector2(kw, 46))
	_put(el.get('DeclineButton'), Vector2(cx + 12.0, ky), Vector2(kw, 46))

func _lay_cols():
	if cols.size() != 2:
		return
	var half := (cols_rect.size.x - 14.0) / 2.0
	var names := [['Line_left_1', 'Line_left_2'], ['Line_right_1', 'Line_right_2']]
	for side in range(2):
		var y := origin.y + cols_rect.position.y + 12.0
		var x := origin.x + cols_rect.position.x + side * (half + 14.0) + 14.0
		for n in names[side]:
			var e = el.get(n)
			if e == null or not e.is_visible_in_tree():
				continue
			_put(e, Vector2(x, y))
			y += e.size.y + 6.0

# A card under others brought to the top by a click on what shows of it.
func _raise(e):
	if not (e is InputEventMouseButton) or not e.pressed or e.button_index != MOUSE_BUTTON_LEFT:
		return
	if depth_to == 0:
		if stack > 1 and Rect2(W - PAD - 62.0, 6.0, 68.0, 34.0).has_point(e.position):
			_shuffle()
			catch.accept_event()
		return
	_move_card(true)
	window.PlaySound('click')
	tick = 0.0
	catch.accept_event()

# The top card put to the back of the deck: it sinks and darkens, then goes behind the others and rises to the back as
# the next opens out over it.
func _shuffle():
	if sending or going or depth_to != 0:
		return
	sending = true
	_play('sound/openhoi/ev_shuffle.wav', -5.0)
	var t := create_tween()
	t.tween_property(self, 'send', 1.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	t.tween_callback(_sent)

func _sent():
	_move_card(false)
	send = 0.0
	sending = false
	depth = 0.0
	tick = 0.0

func _wheel(e):
	if not (e is InputEventMouseButton) or not e.pressed or depth_to != 0:
		return
	var most: float = max(body_tall - body.size.y, 0.0)
	if most <= 0.0:
		return
	if e.button_index == MOUSE_BUTTON_WHEEL_UP:
		scroll_to = max(scroll_to - LH * 2.0, 0.0)
		body_node.accept_event()
	elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		scroll_to = min(scroll_to + LH * 2.0, most)
		body_node.accept_event()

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

func _rich_on(ci: CanvasItem, raw: String, at: Vector2, px: int, base_col: Color, align := 0):
	var x := at.x
	if align == 1:
		x -= text_font.get_string_size(_plain(raw), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x / 2.0
	var col := base_col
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
				col = base_col
		if part == '':
			continue
		ci.draw_string(text_font, Vector2(x, at.y), part, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
		x += text_font.get_string_size(part, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x

# The text in its well, scrolled, cut at the well's edges.
func _draw_body():
	var y := 13.0 + PX - scroll
	var h := body_node.size.y
	for line in body_lines:
		if y > -LH and y < h + LH:
			_rich_on(body_node, line, Vector2(18.0, y), PX, REST)
		y += LH
	# A fade at the edges where there is more to scroll to.
	var most: float = max(body_tall - h, 0.0)
	if most > 0.0:
		var w := body_node.size.x
		if scroll > 1.0:
			body_node.draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(w, 0), Vector2(w, 22), Vector2(0, 22)]),
				PackedColorArray([Color(0.01, 0.01, 0.013, 0.95), Color(0.01, 0.01, 0.013, 0.95), Color(0.01, 0.01, 0.013, 0), Color(0.01, 0.01, 0.013, 0)]))
		if scroll < most - 1.0:
			body_node.draw_polygon(PackedVector2Array([Vector2(0, h - 26), Vector2(w, h - 26), Vector2(w, h), Vector2(0, h)]),
				PackedColorArray([Color(0.01, 0.01, 0.013, 0), Color(0.01, 0.01, 0.013, 0), Color(0.01, 0.01, 0.013, 0.95), Color(0.01, 0.01, 0.013, 0.95)]))
		# The rail at the well's right.
		var rail_h: float = max(h * h / body_tall, 24.0)
		var ry: float = (h - rail_h) * (scroll / most)
		body_node.draw_rect(Rect2(w - 7.0, 4.0, 3.0, h - 8.0), Color(0, 0, 0, 0.6))
		body_node.draw_rect(Rect2(w - 7.0, 4.0 + ry * (h - 8.0) / h, 3.0, rail_h * (h - 8.0) / h), Color(0.5, 0.5, 0.54, 0.85))
		body_node.draw_rect(Rect2(w - 7.0, 4.0 + ry * (h - 8.0) / h, 3.0, 2.0), LIT)

# A picture filling a box, cut to the box's shape about its middle.
func _cover(tex: Texture2D, r: Rect2):
	var ts := tex.get_size()
	if ts.x <= 0.0 or ts.y <= 0.0:
		return
	var k: float = max(r.size.x / ts.x, r.size.y / ts.y)
	var src := r.size / k
	draw_texture_rect_region(tex, r, Rect2((ts - src) / 2.0, src))

func _flag(n: String, r: Rect2):
	var s := _st(n)
	var flag = s.get('flag')
	if not s.get('shown', false) or flag == null:
		return
	draw_rect(r.grow(3.0), Color(0, 0, 0, 0.85))
	draw_texture_rect(flag, r, false)
	draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y * 0.45)), Color(1, 1, 1, 0.06))
	draw_rect(r.grow(3.0), Color(1, 1, 1, 0.14), false, 1.0)

# An option: a wide key of iron, its letter in a slot at its left and its words beside it; a thin line under it filling
# while it may not yet be pressed.
func _option(r: Rect2, lines: Array, i: int, t: float, off: bool, mark: bool, faint: bool, held: bool, ready: float):
	var lift := 1.5 * t - (1.0 if held else 0.0)
	var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
	draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 3.0 + lift), k.size), 8.0), Color(0, 0, 0, 0.4))
	var face := Color(0.085, 0.087, 0.097, 0.98)
	if mark:
		face = Color(0.17, 0.075, 0.065, 0.98)
	draw_colored_polygon(_cut(k, 8.0), face.lerp(Color(0.16, 0.095, 0.085, 0.98), t))
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.07 + 0.06 * t))
	var slot := Rect2(k.position.x + 8.0, k.position.y + 8.0, 34.0, k.size.y - 16.0)
	draw_rect(slot, Color(0.012, 0.012, 0.016, 0.9))
	draw_rect(Rect2(slot.position.x, slot.position.y, 2.0, slot.size.y), Color(LIT, 0.35 + 0.65 * t) if not faint else Color(OFF, 0.6))
	_text(mono, char(65 + i), Vector2(slot.get_center().x, slot.get_center().y + 6.0), 15, (WHITE if t > 0.5 or mark else REST) if not faint else OFF, 0.0, 1)
	var col := REST.lerp(WHITE, t)
	if faint:
		col = OFF
	elif mark:
		col = WHITE
	var y := k.position.y + (k.size.y - lines.size() * OLH) / 2.0 + OPX * 0.92
	for line in lines:
		_rich_on(self, line, Vector2(k.position.x + 56.0, y), OPX, col)
		y += OLH
	var foot := Vector2(k.position.x, k.end.y)
	if ready < 1.0:
		draw_line(foot, foot + Vector2((k.size.x - 8.0) * ready, 0.0), Color(LIT, 0.6), 2.0)
	elif not off:
		draw_line(foot, Vector2(k.end.x - 8.0, k.end.y), Color(LIT, (0.9 if mark else 0.2) + 0.7 * t), 1.0)

# A sign of cards stacked, and how many.
func _stack_sign(at: Vector2):
	var t := shuffle_light
	var key := Rect2(at + Vector2(-10.0, -19.0), Vector2(56, 26))
	if t > 0.01:
		draw_colored_polygon(_cut(key, 5.0), Color(0.16, 0.095, 0.085, 0.95 * t))
		draw_line(Vector2(key.position.x, key.end.y), Vector2(key.end.x - 5.0, key.end.y), Color(LIT, t), 1.0)
	# Three cards, the front one lifting off the others under the pointer.
	for i in range(3):
		var lift := Vector2(2.0 * t, -2.0 * t) if i == 2 else Vector2.ZERO
		var r := Rect2(at + Vector2(2.0 - i * 3.0, -12.0 + i * 3.0) + lift, Vector2(16, 11))
		draw_rect(r, Color(0.06, 0.06, 0.07, 1.0))
		draw_rect(r, Color(REST.lerp(WHITE, t), 0.5 + 0.25 * i), false, 1.0)
	_text(mono, str(stack), at + Vector2(24.0, 0.0), 14, WHITE if t < 0.5 else Color(1, 0.85, 0.8))

# A card under the top one: its plate behind the top card's, and the strip of it that shows: what it is and its title.
# A soft shadow: a solid shape where the card stands off the ground, and the box's blur around it - the box draws
# only the blur, leaving its middle empty.
func _shadow(c: Rect2, box: StyleBoxFlat, off: Vector2, a: float):
	var r := Rect2(c.position + off, c.size).grow(-6.0)
	draw_style_box(box, r)
	draw_rect(r, Color(0, 0, 0, a))

func _draw_under(c: Rect2):
	_shadow(c, shade_under, Vector2(0, 6), 0.45)
	draw_colored_polygon(_cut(c, 22.0), Color(0.06, 0.061, 0.068, 0.99))
	draw_rect(Rect2(c.position, Vector2(c.size.x, 2.0)), Color(RED, 0.8))
	draw_rect(Rect2(c.position + Vector2(0, 2), Vector2(c.size.x, 1.0)), Color(1, 1, 1, 0.07))
	var what: String = words.get('BI_EV_EVENT', 'Event')
	var title := _txt('Title')
	if KIND == 'popup' or KIND == 'combat':
		what = words.get('BI_EV_BATTLE', 'Battle') if KIND == 'combat' else words.get('BI_EV_REPORT', 'Report')
		title = _txt('Line1')
	draw_rect(Rect2(c.position.x + PAD, c.position.y + 9.0, 3.0, 14.0), Color(RED, 0.8))
	_text(mono, what.to_upper(), Vector2(c.position.x + PAD + 12.0, c.position.y + 21.0), 11, Color(LIT, 0.8), 2.0)
	var x := c.position.x + PAD + 22.0 + _width(mono, what.to_upper(), 11, 2.0)
	var t := _clip(mono, title.to_upper(), c.end.x - PAD - x, 13)
	_text(mono, t, Vector2(x, c.position.y + 21.0), 13, REST, 0.0)

func _draw():
	if window == null:
		return
	if depth_to > 0 and deck.size.y > 0.0:
		_draw_under(Rect2(origin, catch.size))
		return
	if card_size.y < 120.0:
		return
	var c := Rect2(origin, card_size)
	# Brought to the top: the plate grows from the strip it was to its own place, its words following.
	if reveal < 1.0:
		var r := Rect2(from_rect.position.lerp(c.position, reveal), from_rect.size.lerp(c.size, reveal))
		_shadow(r, shade_box, Vector2(8, 16), 0.6)
		if reveal < 0.55:
			_draw_under(r)
			return
	# A shadow cast down and to the right, deep: on the map and on the cards under it.
	_shadow(c, shade_box, Vector2(8, 16), 0.6)
	draw_colored_polygon(_cut(c, 22.0), Color(0.052, 0.053, 0.06, 0.99))
	# The iron's light: brighter at its top, darker to its foot.
	draw_polygon(PackedVector2Array([c.position, Vector2(c.end.x, c.position.y), Vector2(c.end.x, c.position.y + 140.0), Vector2(c.position.x, c.position.y + 140.0)]),
		PackedColorArray([Color(1, 1, 1, 0.035), Color(1, 1, 1, 0.035), Color(1, 1, 1, 0), Color(1, 1, 1, 0)]))
	draw_rect(Rect2(c.position, Vector2(c.size.x, 3.0)), RED)
	draw_rect(Rect2(c.position + Vector2(0, 3), Vector2(c.size.x, 1.0)), Color(1, 1, 1, 0.08))
	# The head: what it is, and the stack it tops.
	var what: String = words.get('BI_EV_EVENT', 'Event')
	if KIND == 'popup':
		what = words.get('BI_EV_REPORT', 'Report')
	elif KIND == 'combat':
		what = words.get('BI_EV_BATTLE', 'Battle')
	draw_rect(Rect2(c.position.x + PAD, c.position.y + 15.0, 3.0, 16.0), RED)
	_text(mono, what.to_upper(), Vector2(c.position.x + PAD + 12.0, c.position.y + 28.0), 12, Color(LIT, 0.95), 2.0)
	if KIND == 'popup' or KIND == 'combat':
		var head: String = _txt('Header').to_upper()
		_text(mono, head, Vector2(c.get_center().x, c.position.y + HEAD_H + 22.0), _fit(mono, head, W - 2.0 * PAD - 180.0, 13, 10, 1.5), REST, 1.5, 1)
	if stack > 1 and depth_to == 0:
		_stack_sign(Vector2(c.end.x - PAD - 44.0, c.position.y + 29.0))
	var cx := c.get_center().x
	if KIND == 'event' or KIND == 'pevent':
		var p := Rect2(c.position + pic.position, pic.size)
		draw_rect(p.grow(1.0), Color(0, 0, 0, 0.9))
		var tex = _st('event_images').get('picture')
		if tex != null:
			_cover(tex, p)
		# The photograph darkened to its foot, and a hairline frame.
		draw_polygon(PackedVector2Array([Vector2(p.position.x, p.end.y - 90.0), Vector2(p.end.x, p.end.y - 90.0), p.end, Vector2(p.position.x, p.end.y)]),
			PackedColorArray([Color(0.05, 0.05, 0.06, 0), Color(0.05, 0.05, 0.06, 0), Color(0.05, 0.05, 0.06, 0.75), Color(0.05, 0.05, 0.06, 0.75)]))
		draw_rect(p, Color(1, 1, 1, 0.1), false, 1.0)
		var y := c.position.y + title_y
		for line in title_lines:
			_text(stencil, line, Vector2(c.position.x + PAD, y), title_px, WHITE, 1.5)
			y += title_px + 6.0
		if sub_y > 0.0:
			var sub: String = _txt('Subtitle').to_upper()
			_text(mono, sub, Vector2(c.position.x + PAD, c.position.y + sub_y), 13, MID, 1.5)
		draw_line(Vector2(c.position.x + PAD, c.position.y + body.position.y - 13.0), Vector2(c.position.x + PAD + 56.0, c.position.y + body.position.y - 13.0), RED, 2.0)
	else:
		var fy := c.position.y + title_y - title_px * 0.9 + (title_lines.size() * (title_px + 6.0) - 46.0) / 2.0 - 3.0
		_flag('LeftShield', Rect2(c.position.x + PAD + 6.0, fy, 69, 46))
		_flag('RightShield', Rect2(c.end.x - PAD - 6.0 - 69.0, fy, 69, 46))
		var y := c.position.y + title_y
		for line in title_lines:
			_text(stencil, line, Vector2(cx, y), title_px, WHITE, 1.5, 1)
			y += title_px + 6.0
		draw_line(Vector2(cx - 28.0, c.position.y + body.position.y - 13.0), Vector2(cx + 28.0, c.position.y + body.position.y - 13.0), RED, 2.0)
	if body.size.y > 0.0:
		_recess(Rect2(c.position + body.position, body.size), 10.0, 0.75)
	if cols.size() == 2:
		var half := (cols_rect.size.x - 14.0) / 2.0
		for side in range(2):
			var r := Rect2(c.position + cols_rect.position + Vector2(side * (half + 14.0), 0.0), Vector2(half, cols_rect.size.y))
			_recess(r, 8.0, 0.75)
			draw_rect(Rect2(r.position.x, r.position.y + 8.0, 2.0, r.size.y - 16.0), RED if side == 0 else Color(REST, 0.5))
	var since := (Time.get_ticks_msec() - shown_at) / 1000.0
	var any_mark := false
	for o in opts:
		if is_instance_valid(o[0]) and window.StateOf(o[0]).get('chosen', false):
			any_mark = true
	for i in range(opts.size()):
		var o: Array = opts[i]
		if not is_instance_valid(o[0]):
			continue
		var s: Dictionary = window.StateOf(o[0])
		var mark: bool = s.get('chosen', false)
		var r: Rect2 = o[1]
		if going and i == taken:
			mark = true
		_option(Rect2(c.position + r.position, r.size), o[2], i, 1.0 if going and i == taken else opt_light.get(i, 0.0),
			s.get('disabled', false) and not (going and i == taken), mark, (any_mark or going) and not mark,
			s.get('held', false), clamp(since / 1.0, 0.0, 1.0))
	if KIND == 'popup' or KIND == 'combat':
		draw_line(Vector2(c.position.x + PAD, c.position.y + keys_y - 14.0), Vector2(c.end.x - PAD, c.position.y + keys_y - 14.0), Color(1, 1, 1, 0.05), 1.0)
		_key_for('CenterOK', '', true, 14)
		_key_for('AgreeButton', '', true, 14)
		_key_for('DeclineButton', '', false, 14)
	if going:
		var flash: float = punch * (1.0 - seal)
		if flash > 0.01:
			draw_colored_polygon(_cut(c, 22.0), Color(1.0, 0.62, 0.52, 0.32 * flash))
		if seal > 0.01:
			# Drawn against the card's squeeze, so that it stays a few pixels high on the screen as the card shuts.
			var sy: float = max(1.0 - seal, 0.012)
			var y := c.position.y + seal_y
			var glow := 16.0 / sy
			draw_rect(Rect2(c.position.x - 6.0, y - glow / 2.0, c.size.x + 12.0, glow), Color(LIT, 0.22 * seal))
			var line := 3.0 / sy
			draw_rect(Rect2(c.position.x - 10.0, y - line / 2.0, c.size.x + 20.0, line), Color(1.0, 0.55, 0.42, seal))
	# Its words come up as it opens out: a veil of the plate over them, thinning.
	if reveal < 1.0:
		var fog: float = 1.0 - clamp((reveal - 0.55) / 0.45, 0.0, 1.0)
		draw_colored_polygon(_cut(c.grow(-1.0), 22.0), Color(0.058, 0.059, 0.066, fog))
'''

SCRIPT = HEAD + KIT + PART

KINDS = {
    'event': ('EventWindow', 'ev_event.tscn', ['Title', 'Description', 'event_images'], 'event_option_offset'),
    'pevent': ('Event_Province_Window', 'ev_pevent.tscn', ['Title', 'Subtitle', 'Description', 'event_images'],
               'event_province_option_offset'),
    'popup': ('DefaultPopup', 'ev_popup.tscn', ['Header'] + ['Line%d' % i for i in range(1, 7)]
              + ['LeftShield', 'RightShield', 'CenterOK', 'AgreeButton', 'DeclineButton'], None),
    'combat': ('CombatStartPopup', 'ev_combat.tscn', ['Header'] + ['Line%d' % i for i in range(1, 7)]
               + ['Line_left_1', 'Line_left_2', 'Line_right_1', 'Line_right_2']
               + ['LeftShield', 'RightShield', 'CenterOK', 'AgreeButton', 'DeclineButton'], None),
}


def write(root, kind):
    window, fname, hosts, options = KINDS[kind]
    src = esc(SCRIPT.replace('@KIND@', kind))
    assert '\\' not in src, 'no backslashes in built-in sources'
    # The catch first, so that everything after it takes the mouse before it: it only keeps clicks on the card off the map.
    body = '\n'.join(['[node name="Catch" type="Control" parent="."]', 'layout_mode = 0', 'mouse_filter = 0']) + '\n\n'
    for n in hosts:
        body += node(n, meta={'openhoi_element': 'true' if n.startswith('Line_') else '"bare"'})
    if options:
        body += node(options, meta={'openhoi_element': '"bare"'})
    body += '\n'.join(['[node name="Shuffle" type="Button" parent="."]', 'layout_mode = 0', 'flat = true',
                       'focus_mode = 0', 'mouse_filter = 0', 'mouse_default_cursor_shape = 2',
                       'self_modulate = Color(1, 1, 1, 0)', 'visible = false']) + '\n\n'
    body += '\n'.join(['[node name="Body" type="Control" parent="."]', 'layout_mode = 0', 'clip_contents = true',
                       'mouse_filter = 0']) + '\n\n'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_{kind}"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_{kind}")

{body}'''
    out = os.path.join(root, 'interface/openhoi/scenes', fname)
    open(out, 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')
    return window, fname


def strip_windows(root):
    """The DDS-era motions and the description's view taken out of windows.txt: the scenes move and scroll themselves.
    They stood between make_event_screens.py's markers, which are kept, empty."""
    path = os.path.join(root, 'interface/openhoi/windows.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = "# BlackICE's own: events and message popups (make_event_screens.py) - begin"
    end = "# BlackICE's own: events and message popups - end"
    start = raw.index(begin) + len(begin + nl)
    stop = raw.index(end, start)
    taken = raw[start:stop].count('window = ')
    raw = raw[:start] + raw[stop:]
    open(path, 'wb').write(raw.encode('cp1252'))
    return taken


WORDS = [('BI_EV_EVENT', 'Event'), ('BI_EV_REPORT', 'Report'), ('BI_EV_BATTLE', 'Battle'),
         ('BI_EV_SHUFFLE', 'Put this one at the back of the pile')]


def main():
    root = sys.argv[1]
    lines = []
    for kind in KINDS:
        window, fname = write(root, kind)
        lines.append(f'window_scene = {{ window = "{window}" scene = "interface/openhoi/scenes/{fname}" }}')
    print('taken out of windows.txt:', strip_windows(root))
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN events and popups (make_event_scenes.py)'
    end = '# END events and popups'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    raw = raw.rstrip('\r\n') + nl + nl.join([begin] + lines + [end]) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    csv = os.path.join(root, 'localisation/openhoi/events.csv')
    with open(csv, 'wb') as f:
        for key, text in WORDS:
            f.write(f'{key};{text};;;;;;;;;;;;;x\r\n'.encode('cp1252'))


if __name__ == '__main__':
    main()
