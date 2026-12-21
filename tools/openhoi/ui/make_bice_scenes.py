"""BlackICE's own systems drawn as scenes in the game's screens (the Insert key's Country Info, made native).

Writes, for the pages of script/openhoi/windows/bice/*.lua (OpenHOI3's docs/mechanics/nativepages.md, section 7):

  bice_hud.tscn        openhoi_bice_hud        the top bar's well: the national focus and its tier, the war exhaustion,
                                               the debt of IC days, the BICE key that opens the BlackICE window
  bice_focus.tscn      openhoi_bice_focus      politics, 07: the seven focuses as tiles, the active one lit, its tier's
                                               progress, a tile's tiers and effects in its tooltip; a press sets it
  bice_industry.tscn   openhoi_bice_industry   production, 08: the IC days' debt with its payback slider, the industry figures
  bice_research.tscn   openhoi_bice_research   technology: the research efficiency beside the Research heading
  bice_readiness.tscn  openhoi_bice_readiness  theatres, 07: the supply throughput and the military figures
  bice_window.tscn     openhoi_bice_window     the BlackICE window: strategic resources and conversion, trade and the
                                               market, the puppets' focus
  bice_tutorial.tscn   openhoi_bice_tutorial   the tutorial: the mod's Introduction/Help events' topics, a card over the
                                               blurred game, opened by the tutorial key at the rail's right

and interface/openhoi/bice.gui (the windows), their lines in scenes.txt, localisation/openhoi/bice.csv.
Each scene is handed what its page gathered (openhoi_page) and asks the page to act (window.PageAct); it never reads
the game. Usage: python3 make_bice_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc  # noqa: E402
from scene_kit import KIT  # noqa: E402

HEAD = r'''extends Control
# @WHAT@: drawn by OpenHOI3 from this scene for the window @WINDOW@ (interface/openhoi/bice.gui), filled by the page
# script/openhoi/windows/bice/@PAGE@.lua (written by tools/openhoi/ui/make_bice_scenes.py - change that, not this). The
# page hands what it gathered to openhoi_page and is asked to act through window.PageAct; nothing here reads the game.

const KIND := '@KIND@'
const FOCUS_ORDER := ['ground_forces', 'air_force', 'navy', 'economy', 'science', 'health_and_education', 'natural_resources']
const TABS := ['OPENHOI_BICE_TAB_RESOURCES', 'OPENHOI_BICE_TAB_TRADE', 'OPENHOI_BICE_TAB_PUPPETS', 'OPENHOI_BICE_TAB_HELP']
const HELP_PARTS := ['OPENHOI_BICE_HELP_FOCUS', 'OPENHOI_BICE_HELP_MINISTERS', 'OPENHOI_BICE_HELP_NOTES']

var data := {}
var hits := []          # [Rect2, action, value, tip] laid by the last drawing
var over := -1          # the hit under the pointer
var lit := {}           # a hit's light by its action and value, eased
var tab := 0
var drag := -1.0        # the payback slider's share while held, else below nought
var slider_box := Rect2()
var edits := {}         # the conversion's numbers as typed by the steps, until applied
var drop := 1.0         # the page dropping in from under the tabs: one up out of sight, nought in place
var motion: Tween
var tab_open := false   # the tab's: whether the BlackICE page is up
const TOP0 := 97.0      # where the country screens' pages begin, under the tabs
const EDGE := 16.0
const M := 18.0
const RIGHT_ROOM := 404.0
var icons := {}
var resource_page := 0
var market_choice := ''
var help_part := 0
var help_scroll := 0.0   # the help view's: how far down it is scrolled, eased to help_aim
var help_aim := 0.0
var help_height := 0.0
var help_drag := -1.0
var chosen_tag := ''   # the puppet chip's: the country the diplomacy screen is about
var topic := 0         # the tutorial's: the topic shown
var tut := -1          # the help view's: the tutorial topic it shows, below nought for the BICE screen's help
var pics := {}         # the help view's: the tutorial's pictures by their paths, read once
var tut_open := false  # the rail's: whether the tutorial is up
const TUT_KEY := 44.0  # the rail's: the room the tutorial key takes at its right
'''

PART = r'''
func openhoi_ready(w):
	_kit_ready(w, ['OPENHOI_BICE_FOCUS', 'OPENHOI_BICE_NO_FOCUS', 'OPENHOI_BICE_TIER', 'OPENHOI_BICE_DAYS',
		'OPENHOI_BICE_WAR', 'OPENHOI_BICE_ICDAYS', 'OPENHOI_BICE_KEY', 'OPENHOI_BICE_INDUSTRY', 'OPENHOI_BICE_PAYBACK',
		'OPENHOI_BICE_PER_DAY', 'OPENHOI_BICE_NO_DEBT', 'OPENHOI_BICE_EFFICIENCY', 'OPENHOI_BICE_READINESS',
		'OPENHOI_BICE_TITLE', 'OPENHOI_BICE_TAB_RESOURCES', 'OPENHOI_BICE_TAB_TRADE', 'OPENHOI_BICE_TAB_PUPPETS',
		'OPENHOI_BICE_STRATEGIC', 'OPENHOI_BICE_CONVERSION', 'OPENHOI_BICE_SELLING', 'OPENHOI_BICE_STOPPED',
		'OPENHOI_BICE_BALANCE', 'OPENHOI_BICE_SALES', 'OPENHOI_BICE_BUYS', 'OPENHOI_BICE_OWN', 'OPENHOI_BICE_APPLY',
		'OPENHOI_BICE_KEEP', 'OPENHOI_BICE_TARGET', 'OPENHOI_BICE_ENERGY', 'OPENHOI_BICE_CRUDE', 'OPENHOI_BICE_OUR_TRADES',
		'OPENHOI_BICE_MARKET', 'OPENHOI_BICE_NO_TRADES', 'OPENHOI_BICE_EXPIRES', 'OPENHOI_BICE_SPARE', 'OPENHOI_BICE_NO_SPARE',
		'OPENHOI_BICE_PUPPETS', 'OPENHOI_BICE_NO_PUPPETS', 'OPENHOI_BICE_DECISION', 'OPENHOI_BICE_LOADING',
		'OPENHOI_BICE_FOCUS_TIP', 'OPENHOI_BICE_NEXT_TIER', 'OPENHOI_BICE_TOP_TIER', 'OPENHOI_BICE_SET_FOCUS',
		'OPENHOI_BICE_WAR_TIP', 'OPENHOI_BICE_ICDAYS_TIP', 'OPENHOI_BICE_KEY_TIP', 'OPENHOI_BICE_CLOSE',
		'OPENHOI_BICE_PAYBACK_TIP', 'OPENHOI_BICE_SELL_TIP', 'OPENHOI_BICE_PER_DAY_LABEL', 'OPENHOI_LOBBY_BLACK_ICE',
		'OPENHOI_BICE_TAB_HELP', 'OPENHOI_BICE_HELP_FOCUS', 'OPENHOI_BICE_HELP_MINISTERS', 'OPENHOI_BICE_HELP_NOTES',
		'OPENHOI_BICE_BUILDINGS', 'OPENHOI_BICE_DOUBLED', 'OPENHOI_BICE_FED_BY', 'OPENHOI_BICE_SHORT', 'OPENHOI_BICE_ENDING',
		'OPENHOI_BICE_SWITCH_FROM', 'OPENHOI_BICE_FALLS_TO', 'OPENHOI_BICE_LOSES_ALL', 'OPENHOI_BICE_STARTS_FROM',
		'OPENHOI_BICE_PUPPET_FOCUS', 'OPENHOI_BICE_PUPPET_TIP', 'OPENHOI_BICE_NO_PUPPET_FOCUS', 'OPENHOI_BICE_FROM',
		'OPENHOI_BICE_TUTORIAL', 'OPENHOI_BICE_TUTORIAL_TIP', 'OPENHOI_BICE_TOPIC'])
	for k in words:
		words[k] = String(words[k]).replace('$BR$', char(10))
	if KIND == 'window' or KIND == 'tutorial':
		# The screen's close key is the engine's, as the country screens' are - Escape its shortcut - its face drawn here.
		_collect(self)
		var hv = get_node_or_null('HelpView')
		if hv != null:
			hv.window = window
			hv.stencil = stencil
			hv.mono = mono
			hv.text_font = text_font
			hv.words = words
			hv.strip = strip
		window.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if is_visible_in_tree():
			_shown()
		else:
			position.y = -size.y - 40.0

func _ready():
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_process(true)

func openhoi_page(d):
	data = d if d is Dictionary else {}
	if market_choice == '' and data.has('market_key'):
		market_choice = String(data.get('market_key', ''))
	# Drawn again at once with what was handed: a readout changes as the game does, not as the pointer passes.
	queue_redraw()
	var hv = get_node_or_null('HelpView') if KIND == 'window' or KIND == 'tutorial' else null
	if hv != null:
		hv.data = data
		hv.queue_redraw()

func _notification(what):
	if what == NOTIFICATION_VISIBILITY_CHANGED and (KIND == 'window' or KIND == 'tutorial') and is_visible_in_tree():
		_shown()

# The page shown: it drops from under the tabs, as the country screens' pages do.
func _shown():
	if motion != null:
		motion.kill()
	drop = 1.0
	motion = create_tween()
	motion.tween_property(self, 'drop', 0.0, 0.34 if KIND == 'window' else 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)

# Shut: back up under the tabs; the engine keeps the window on the screen as long as this says.
func openhoi_going() -> float:
	if KIND != 'window' and KIND != 'tutorial':
		return 0.0
	if motion != null:
		motion.kill()
	motion = create_tween()
	motion.tween_property(self, 'drop', 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	return 0.25

func _process(delta):
	# Nothing is asked or drawn while the scene is not on the screen: showing it again draws it afresh.
	if window == null or not is_visible_in_tree():
		return
	if KIND == 'helpview':
		if abs(help_aim - help_scroll) > 0.5:
			help_scroll += (help_aim - help_scroll) * minf(1.0, delta * 14.0)
			queue_redraw()
		elif help_scroll != help_aim:
			help_scroll = help_aim
			queue_redraw()
		if laid < 3:
			laid += 1
			queue_redraw()
		return
	if KIND == 'window':
		position.y = -drop * (size.y + 40.0)
	if KIND == 'tutorial':
		# The card comes up a little and out of nothing, and goes back so.
		position.y = drop * 36.0
		modulate.a = 1.0 - drop
		# The veil over the whole screen stays where it is as the card comes up; it fades in with it.
		var veil = get_node_or_null('veil')
		if veil != null:
			veil.global_position = Vector2(-80.0, -80.0)
			veil.size = get_viewport_rect().size + Vector2(160.0, 160.0)
	if KIND == 'hud':
		var o: bool = window.PageOpen('bice/tutorial')
		if o != tut_open:
			tut_open = o
			queue_redraw()
	if KIND == 'puppet':
		var c: String = window.ChosenCountry()
		if c != chosen_tag:
			chosen_tag = c
			queue_redraw()
	if KIND == 'tab':
		var o: bool = window.ScreenOpen('bice')
		if o != tab_open:
			tab_open = o
			queue_redraw()
	var mouse := get_local_mouse_position()
	var now := -1
	if get_global_rect().has_point(get_global_mouse_position()) or KIND == 'window' or KIND == 'tutorial':
		for i in range(hits.size()):
			if hits[i][0].has_point(mouse):
				now = i
	if now != over:
		over = now
		window.SetTip(str(hits[over][3]) if over >= 0 else '')
	var moving := false
	for i in range(hits.size()):
		var id: String = str(hits[i][1]) + '|' + str(hits[i][2])
		var to := 1.0 if i == over else 0.0
		var v: float = lit.get(id, 0.0)
		var n := to if abs(to - v) < 0.01 else v + (to - v) * minf(1.0, delta * 14.0)
		if n != v:
			moving = true
		lit[id] = n
	if drag >= 0.0:
		var share: float = clamp((mouse.x - slider_box.position.x) / max(slider_box.size.x, 1.0), 0.0, 1.0)
		drag = share
		moving = true
	if moving or KIND == 'window' or KIND == 'tutorial' or laid < 3:
		laid += 1
		queue_redraw()

# Only what is drawn to be pressed takes the mouse: a docked readout leaves the rest of its node to what lies under it;
# the page takes it over its plate, the map at its right left to the map.
func _has_point(point: Vector2) -> bool:
	if KIND == 'helpview':
		return Rect2(Vector2.ZERO, size).has_point(point)
	if KIND == 'window':
		return Rect2(-EDGE, TOP0 - 4.0, _right() + EDGE, size.y).has_point(point)
	if KIND == 'tutorial':
		# Up, the tutorial takes the whole screen: the map and the windows under its veil are not to be touched.
		return true
	for h in hits:
		if h[0].has_point(point):
			return true
	return false

# A list as the page gave it: an empty Lua table comes as an empty object, which is no list.
func _arr(v) -> Array:
	return v if v is Array else []

func _lit(action: String, value) -> float:
	return lit.get(action + '|' + str(value), 0.0)

func _hit(r: Rect2, action: String, value = '', tip := ''):
	hits.append([r, action, value, tip])

func _gui_input(ev):
	if KIND == 'helpview':
		_help_input(ev)
		return
	if not (ev is InputEventMouseButton) or ev.button_index != MOUSE_BUTTON_LEFT:
		return
	var at: Vector2 = ev.position
	if ev.pressed:
		# The topmost first: what was drawn last over what was drawn before it.
		for i in range(hits.size() - 1, -1, -1):
			var h: Array = hits[i]
			if h[0].has_point(at):
				if String(h[1]) == 'payback':
					slider_box = h[0]
					drag = clamp((at.x - h[0].position.x) / max(h[0].size.x, 1.0), 0.0, 1.0)
				else:
					_press(String(h[1]), h[2])
				accept_event()
				return
	elif drag >= 0.0:
		var d: Dictionary = data.get('icdays', {})
		var least: float = d.get('least', 20.0)
		var most: float = d.get('most', 90.0)
		var want := roundi(least + drag * (most - least))
		drag = -1.0
		window.PageAct('investment', want)
		window.PlaySound('click')
		accept_event()

func _press(action: String, value):
	if action == 'none':
		return
	# The tab sounds as the screens' tabs do.
	window.PlaySound('message' if action == 'bice' or action == 'puppet_open' else 'click')
	match action:
		'screen': window.OpenScreen(String(value).split('_')[0])
		'bice': window.ToggleScreen('bice')
		'focus': window.PageAct('focus', value)
		'tab': tab = int(value)
		'tutorial': window.TogglePage('bice/tutorial')
		'topic':
			topic = int(value)
			var tv = get_node_or_null('HelpView')
			if tv != null:
				tv.tut = topic
				tv.help_scroll = 0.0
				tv.help_aim = 0.0
				tv.queue_redraw()
		'help':
			help_part = int(value)
			var hv = get_node_or_null('HelpView')
			if hv != null:
				hv.help_part = help_part
				hv.help_scroll = 0.0
				hv.help_aim = 0.0
				hv.queue_redraw()
		'puppet_open': window.ToggleScreen('bice')
		'close': window.ToggleScreen('bice')
		'sell': window.PageAct('sell', value)
		'market':
			market_choice = String(value)
			window.PageAct('market', value)
		'puppet': window.PageAct('puppet', value)
		'decision': window.PageAct('puppet_decision', value)
		'own', 'step', 'apply': _conversion(action, String(value))
	queue_redraw()

# ---------------------------------------------------------------------------------------------------------------------
# Drawing.

func _draw():
	hits.clear()
	if window == null or stencil == null:
		return
	match KIND:
		'hud': _draw_hud()
		'focus': _draw_focus()
		'industry': _draw_industry()
		'research': _draw_research()
		'readiness': _draw_readiness()
		'window': _draw_window()
		'tab': _draw_tab()
		'buildings': _draw_buildings()
		'puppet': _draw_puppet()
		'helpview': _draw_helpview()
		'tutorial': _draw_tutorial()

func _fig(v: float, decimals := 1) -> String:
	var s := ('%.' + str(decimals) + 'f') % v
	return s

func _signed(v: float, decimals := 1) -> String:
	return ('+' if v >= 0.0 else '') + _fig(v, decimals)

# The focuses' signs, drawn in code: a helmet, a plane, an anchor, a gear, a flask, a cross, a pick.
func _focus_sign(key: String, c: Vector2, r: float, col: Color):
	var w: float = maxf(1.5, r * 0.16)
	match key:
		'ground_forces':
			draw_arc(c + Vector2(0, r * 0.25), r * 0.8, PI, TAU, 16, col, w)
			draw_line(c + Vector2(-r, r * 0.25), c + Vector2(r, r * 0.25), col, w)
			draw_line(c + Vector2(-r * 0.4, r * 0.25), c + Vector2(-r * 0.25, r * 0.75), col, w)
		'air_force':
			draw_line(c + Vector2(0, -r), c + Vector2(0, r), col, w)
			draw_line(c + Vector2(-r, -r * 0.05), c + Vector2(r, -r * 0.05), col, w)
			draw_line(c + Vector2(-r * 0.45, r * 0.75), c + Vector2(r * 0.45, r * 0.75), col, w)
		'navy':
			draw_line(c + Vector2(0, -r * 0.6), c + Vector2(0, r), col, w)
			draw_arc(c + Vector2(0, -r * 0.78), r * 0.2, 0.0, TAU, 10, col, w)
			draw_line(c + Vector2(-r * 0.45, -r * 0.25), c + Vector2(r * 0.45, -r * 0.25), col, w)
			draw_arc(c + Vector2(0, r * 0.2), r * 0.8, 0.2, PI - 0.2, 12, col, w)
		'economy':
			draw_arc(c, r * 0.55, 0.0, TAU, 18, col, w)
			for i in range(8):
				var a := i * TAU / 8.0
				draw_line(c + Vector2(cos(a), sin(a)) * r * 0.62, c + Vector2(cos(a), sin(a)) * r, col, w + 0.5)
		'science':
			var pts := PackedVector2Array([c + Vector2(-r * 0.22, -r), c + Vector2(-r * 0.22, -r * 0.2), c + Vector2(-r * 0.8, r * 0.85),
				c + Vector2(r * 0.8, r * 0.85), c + Vector2(r * 0.22, -r * 0.2), c + Vector2(r * 0.22, -r)])
			draw_polyline(pts, col, w)
			draw_line(c + Vector2(-r * 0.5, r * 0.3), c + Vector2(r * 0.5, r * 0.3), Color(col, 0.6), w)
		'health_and_education':
			draw_rect(Rect2(c + Vector2(-r * 0.22, -r * 0.85), Vector2(r * 0.44, r * 1.7)), col)
			draw_rect(Rect2(c + Vector2(-r * 0.85, -r * 0.22), Vector2(r * 1.7, r * 0.44)), col)
		_:
			draw_line(c + Vector2(-r * 0.7, r * 0.9), c + Vector2(r * 0.4, -r * 0.3), col, w)
			draw_arc(c + Vector2(r * 0.2, -r * 0.1), r * 0.75, -PI * 0.95, -PI * 0.1, 12, col, w + 0.5)

# BlackICE's sign: an ice crystal, six arms with a barb on each.
func _crystal(c: Vector2, r: float, col: Color):
	for i in range(3):
		var a := i * PI / 3.0 + PI / 2.0
		var d := Vector2(cos(a), sin(a))
		draw_line(c - d * r, c + d * r, col, 1.6)
		for s in [-1.0, 1.0]:
			var sg: float = s
			var tip: Vector2 = c + d * r * 0.62 * sg
			var side: Vector2 = d.orthogonal() * r * 0.24
			draw_line(tip, tip + d * r * 0.22 * sg + side, col, 1.3)
			draw_line(tip, tip + d * r * 0.22 * sg - side, col, 1.3)

func _pips(at: Vector2, tier: int, of: int, col: Color):
	for i in range(of):
		var p := at + Vector2(i * 9.0, 0)
		var on := i < tier
		var d := PackedVector2Array([p + Vector2(0, -3.5), p + Vector2(3.5, 0), p + Vector2(0, 3.5), p + Vector2(-3.5, 0)])
		if on:
			draw_colored_polygon(d, col)
		else:
			d.append(d[0])
			draw_polyline(d, Color(col, 0.45), 1.0)

func _roman(n: int) -> String:
	return ['0', 'I', 'II', 'III', 'IV', 'V'][clamp(n, 0, 5)]

func _focus_tip(row: Dictionary) -> String:
	var lines := []
	lines.append(String(row.get('name', '')))
	var tier: int = row.get('tier', 0)
	var days: int = row.get('days', 0)
	lines.append(words['OPENHOI_BICE_TIER'] + ' ' + _roman(tier) + '  -  ' + str(days) + ' ' + words['OPENHOI_BICE_DAYS'])
	var next: int = row.get('next', 0)
	if next > 0:
		lines.append(words['OPENHOI_BICE_NEXT_TIER'].replace('$DAYS$', str(next - days)))
	else:
		lines.append(words['OPENHOI_BICE_TOP_TIER'])
	var tiers: Array = _arr(row.get('effects'))
	for t in range(tiers.size()):
		var fx: Array = _arr(tiers[t])
		if fx.is_empty():
			continue
		lines.append('')
		lines.append(('§G' if t < tier else '§Y') + words['OPENHOI_BICE_TIER'] + ' ' + _roman(t + 1) + '§W')
		for e in fx:
			lines.append('  ' + String(e.get('label', '')) + ' ' + String(e.get('value', '')))
	if not row.get('active', false):
		lines.append('')
		var cur := {}
		for other in _arr(data.get('rows')):
			if other.get('active', false):
				cur = other
		if not cur.is_empty():
			var cd: int = int(cur.get('days', 0))
			var ct: int = int(cur.get('tier', 0))
			lines.append(words['OPENHOI_BICE_SWITCH_FROM'].replace('$NAME$', String(cur.get('name', ''))).replace('$TIER$', _roman(ct)).replace('$DAYS$', str(cd)))
			var steps: Array = _arr(data.get('tiers'))
			if ct > 0 and ct <= steps.size():
				var fall: int = cd - int(steps[ct - 1]) + 1
				if ct > 1:
					lines.append(words['OPENHOI_BICE_FALLS_TO'].replace('$TIER$', _roman(ct - 1)).replace('$N$', str(fall)))
				else:
					lines.append(words['OPENHOI_BICE_LOSES_ALL'].replace('$N$', str(fall)))
		lines.append(words['OPENHOI_BICE_STARTS_FROM'].replace('$DAYS$', str(days)).replace('$TIER$', _roman(tier)))
		lines.append(words['OPENHOI_BICE_SET_FOCUS'])
	return char(10).join(lines)

# ----------------------------------------------------------------------------------------------------------- the top bar
func _draw_hud():
	var w := size.x
	if data.is_empty():
		return
	# On the rail left of the keys, laid from the right: a well of two rows as the stocks' are - the focus's sign, tier
	# and days over the war exhaustion - and the IC days owed beside it where any are. Signs and figures only; what each
	# means is in its tooltip. The BICE tab opens the page.
	var ic: Dictionary = data.get('icdays', {})
	var left: float = ic.get('left', 0.0)
	var wide := 100.0 + (70.0 if left > 0.0 else 0.0)
	_tut_key(Rect2(w - TUT_KEY + 4.0, 9.0, TUT_KEY - 4.0, TUT_KEY - 4.0))
	var well := Rect2(w - TUT_KEY - 6.0 - wide, 4.0, wide, 50.0)
	draw_colored_polygon(_cut(well, 6.0), Color(0.016, 0.016, 0.02, 0.78))
	draw_rect(Rect2(well.position, Vector2(well.size.x, 2.0)), Color(0, 0, 0, 0.55))
	draw_line(Vector2(well.position.x, well.end.y), Vector2(well.end.x - 6.0, well.end.y), Color(1, 1, 1, 0.05), 1.0)
	var x := well.position.x
	# The focus: its sign, its tier as pips, its days.
	var fr := Rect2(x, well.position.y, 100.0, 25.0)
	var f: Dictionary = data.get('focus', {})
	var t := _lit('screen', 'politics_f')
	if t > 0.01:
		draw_rect(fr.grow(-2.0), Color(0.16, 0.07, 0.06, 0.4 * t))
	if f.is_empty():
		draw_arc(Vector2(x + 14.0, fr.get_center().y), 6.0, 0.0, TAU, 14, OFF.lerp(REST, t), 1.5)
		draw_line(Vector2(x + 10.0, fr.get_center().y + 4.0), Vector2(x + 18.0, fr.get_center().y - 4.0), OFF.lerp(REST, t), 1.5)
		_text(mono, '-', Vector2(fr.end.x - 8.0, fr.position.y + 18.0), 12, OFF.lerp(REST, t), 0.5, 2)
	else:
		var tier: int = f.get('tier', 0)
		var hue := MID if tier > 0 else REST
		_focus_sign(String(f.get('key', '')), Vector2(x + 14.0, fr.get_center().y), 7.0, hue.lerp(WHITE, t))
		_pips(Vector2(x + 30.0, fr.get_center().y), tier, 3, hue)
		_text(mono, str(int(f.get('days', 0))) + 'D', Vector2(fr.end.x - 8.0, fr.position.y + 18.0), 12, REST.lerp(WHITE, t), 0.5, 2)
	_hit(fr, 'screen', 'politics_f', _focus_tip(_active_row(f)) if not f.is_empty() else words['OPENHOI_BICE_NO_FOCUS'])
	# The war exhaustion: crossed swords and its figure.
	var wr := Rect2(x, fr.end.y, 100.0, well.end.y - fr.end.y)
	var war: Dictionary = data.get('war', {})
	var now: float = war.get('now', 0.0)
	var monthly: float = war.get('monthly', 0.0)
	var tw := _lit('screen', 'politics_w')
	if tw > 0.01:
		draw_rect(wr.grow(-2.0), Color(0.16, 0.07, 0.06, 0.4 * tw))
	var sc := Vector2(x + 14.0, wr.get_center().y)
	var swc := (BAD if monthly > 0.0 else DIM).lerp(WHITE, tw * 0.5)
	draw_line(sc + Vector2(-6, 6), sc + Vector2(6, -6), swc, 1.6)
	draw_line(sc + Vector2(-6, -6), sc + Vector2(6, 6), swc, 1.6)
	draw_line(sc + Vector2(-6, 1), sc + Vector2(-1, 6), swc, 1.6)
	draw_line(sc + Vector2(6, 1), sc + Vector2(1, 6), swc, 1.6)
	_text(mono, _short(now), Vector2(wr.end.x - 8.0, wr.position.y + 18.0), 12, (MID if now > 0.0 else REST).lerp(WHITE, tw * 0.5), 0.5, 2)
	_hit(wr, 'screen', 'politics_w', words['OPENHOI_BICE_WAR_TIP'].replace('$NOW$', _fig(now)).replace('$MONTH$', _signed(monthly)))
	# The IC days owed, where any are: a gear and the figure.
	if left > 0.0:
		var ir := Rect2(x + 100.0, well.position.y, 70.0, well.size.y)
		draw_line(Vector2(ir.position.x, ir.position.y + 8.0), Vector2(ir.position.x, ir.end.y - 8.0), Color(1, 1, 1, 0.05), 1.0)
		var ti := _lit('screen', 'production')
		if ti > 0.01:
			draw_rect(ir.grow(-2.0), Color(0.16, 0.07, 0.06, 0.4 * ti))
		_focus_sign('economy', Vector2(ir.get_center().x, ir.position.y + 13.0), 7.0, MID.lerp(WHITE, ti))
		_text(mono, _short(left), Vector2(ir.get_center().x, ir.end.y - 8.0), 12, MID.lerp(WHITE, ti * 0.5), 0.5, 1)
		_hit(ir, 'screen', 'production', words['OPENHOI_BICE_ICDAYS_TIP'].replace('$LEFT$', _fig(left, 0)).replace('$DAILY$', _fig(ic.get('daily', 0.0), 0)).replace('$SHARE$', str(int(ic.get('investment', 0)))))

# BlackICE's emblem, after the mod's own logo: two thick red square brackets framing it, their inner ends turned down
# at the top and up at the foot; an eagle's head at the top's middle, its wings spread as bands of feathers running out
# past the frame on both sides; Black across the wings and ICE large under them. Drawn, so it stays sharp at every
# size; in the dark UI the mod's black lines are light. s is its size, 1 for a key of 40.
func _emblem(c: Vector2, s: float, t: float):
	var red := RED.lerp(LIT, t)
	var ink := Color(0.88, 0.88, 0.9).lerp(WHITE, t)
	var u := s
	# The brackets: outer upright, a bar along the top and the foot, the bar's inner end turned in.
	for side in [-1.0, 1.0]:
		var sd: float = side
		var outer := c.x + sd * 19.0 * u
		var inner := c.x + sd * 8.5 * u
		var lo: float = min(outer, inner)
		var hi: float = max(outer, inner)
		draw_rect(Rect2(Vector2(min(outer, outer - sd * 5.0 * u), c.y - 19.0 * u), Vector2(5.0 * u, 38.0 * u)), red)
		draw_rect(Rect2(Vector2(lo, c.y - 19.0 * u), Vector2(hi - lo, 5.0 * u)), red)
		draw_rect(Rect2(Vector2(lo, c.y + 14.0 * u), Vector2(hi - lo, 5.0 * u)), red)
		var tip: float = inner - (0.0 if sd < 0.0 else 3.0 * u)
		draw_rect(Rect2(Vector2(tip, c.y - 19.0 * u), Vector2(3.0 * u, 8.0 * u)), red)
		draw_rect(Rect2(Vector2(tip, c.y + 11.0 * u), Vector2(3.0 * u, 8.0 * u)), red)
	# The wings: bands of feathers from the body out past the frame, the upper ones longest, each a little lower outward.
	for side in [-1.0, 1.0]:
		var sd2: float = side
		for i in range(4):
			var y: float = c.y + (-9.5 + i * 3.0) * u
			var reach: float = (23.0 - i * 2.2) * u
			var from := Vector2(c.x + sd2 * 3.5 * u, y)
			var to := Vector2(c.x + sd2 * reach, y + 1.2 * u)
			draw_line(from, to, Color(0, 0, 0, 0.5), 2.2 * u)
			draw_line(from, to, ink, 1.1 * u)
	# The head, turned to the left, its beak hooked: over the wings' root at the top.
	var head := PackedVector2Array([c + Vector2(2.6, -17.0) * u, c + Vector2(3.4, -12.0) * u, c + Vector2(2.4, -8.5) * u,
		c + Vector2(-1.8, -8.0) * u, c + Vector2(-2.6, -11.2) * u, c + Vector2(-5.6, -11.4) * u, c + Vector2(-4.4, -13.0) * u,
		c + Vector2(-2.2, -13.4) * u, c + Vector2(-1.0, -16.6) * u])
	draw_colored_polygon(head, ink)
	draw_circle(c + Vector2(-0.6, -14.2) * u, 0.8 * u, Color(0.05, 0.05, 0.06))
	# ICE large under the wings.
	var px := int(12.5 * u)
	_text(stencil, 'ICE', Vector2(c.x + 0.6 * u, c.y + 12.0 * u), px, Color(0.05, 0.05, 0.06), 0.5 * u, 1)
	_text(stencil, 'ICE', Vector2(c.x, c.y + 11.0 * u), px, WHITE, 0.5 * u, 1)

# A large figure shortened: 16827.5 as 16.8K.
func _short(v: float) -> String:
	if absf(v) >= 10000.0:
		return _fig(v / 1000.0, 1) + 'K'
	if absf(v) >= 1000.0:
		return _fig(v, 0)
	return _fig(v, 1)

func _active_row(f: Dictionary) -> Dictionary:
	var row := f.duplicate()
	row['active'] = true
	row['effects'] = []
	return row

# ----------------------------------------------------------------------------------------------- the politics' focus card
func _draw_focus():
	var r := Rect2(Vector2.ZERO, size)
	var rows: Array = _arr(data.get('rows'))
	var active: Dictionary = {}
	for row in rows:
		if row.get('active', false):
			active = row
	var note := ''
	if not active.is_empty():
		note = words['OPENHOI_BICE_TIER'] + ' ' + _roman(active.get('tier', 0)) + '  ' + str(int(active.get('days', 0))) + ' ' + words['OPENHOI_BICE_DAYS']
	_section(r, '07', words['OPENHOI_BICE_FOCUS'], note)
	if rows.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], Vector2(14.0, 70.0), 15, DIM)
		return
	var gap := 6.0
	var tw := (r.size.x - 24.0 - gap * 6.0) / 7.0
	var th := 62.0
	var y := 46.0
	var shown_row: Dictionary = active
	for key in FOCUS_ORDER:
		for row in rows:
			if String(row.get('key', '')) != key:
				continue
			var i := FOCUS_ORDER.find(key)
			var tr := Rect2(12.0 + i * (tw + gap), y, tw, th)
			var t := _lit('focus', int(row.get('index', 0)))
			if t > 0.5:
				shown_row = row
			var on: bool = row.get('active', false)
			var lift := 2.0 * t
			var k := Rect2(tr.position.x, tr.position.y - lift, tr.size.x, tr.size.y)
			draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 2.0 + lift), k.size), 6.0), Color(0, 0, 0, 0.35))
			var base := Color(0.17, 0.075, 0.065, 0.98) if on else Color(0.075, 0.077, 0.087, 0.95)
			draw_colored_polygon(_cut(k, 6.0), base.lerp(Color(0.15, 0.1, 0.092, 0.98), t * 0.7))
			draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.05 * t))
			draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 6.0, k.end.y), Color(LIT, (0.95 if on else 0.15) + 0.6 * t), 1.0)
			var tier: int = row.get('tier', 0)
			var col := WHITE if on else (MID if tier > 0 else REST).lerp(WHITE, t)
			_focus_sign(key, Vector2(k.get_center().x, k.position.y + 24.0), 12.0, col)
			_pips(Vector2(k.get_center().x - 9.0, k.end.y - 13.0), tier, 3, MID if tier > 0 else DIM)
			_hit(tr, 'focus', int(row.get('index', 0)), _focus_tip(row))
	# The focus shown: the one under the pointer, else the active one - its name, and its way to the next tier.
	var ny := y + th + 22.0
	if shown_row.is_empty():
		_text(mono, words['OPENHOI_BICE_NO_FOCUS'].to_upper(), Vector2(14.0, ny), 12, DIM, 1.5)
		return
	var name: String = String(shown_row.get('name', '')).to_upper()
	_text(stencil, name, Vector2(14.0, ny + 4.0), _fit(stencil, name, r.size.x - 160.0, 18, 12, 1.0), WHITE if shown_row.get('active', false) else REST, 1.0)
	var days: int = shown_row.get('days', 0)
	var next: int = shown_row.get('next', 0)
	var tiers: Array = _arr(data.get('tiers'))
	var label: String = (str(days) + ' / ' + str(next) + ' ' + words['OPENHOI_BICE_DAYS']) if next > 0 else String(words['OPENHOI_BICE_TOP_TIER'])
	_text(mono, label.to_upper(), Vector2(r.size.x - 14.0, ny + 2.0), 10, DIM, 1.0, 2)
	var bar := Rect2(14.0, ny + 14.0, r.size.x - 28.0, 6.0)
	_recess(bar.grow(2.0), 3.0, 0.8)
	var most: float = float(tiers[tiers.size() - 1]) if tiers.size() > 0 else 720.0
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * clamp(days / most, 0.0, 1.0), bar.size.y)), Color(MID if shown_row.get('active', false) else REST, 0.85))
	for d in tiers:
		var x: float = bar.position.x + bar.size.x * clamp(float(d) / most, 0.0, 1.0)
		draw_line(Vector2(x, bar.position.y - 3.0), Vector2(x, bar.end.y + 3.0), Color(WHITE, 0.5), 1.0)

# --------------------------------------------------------------------------------------------- the production's industry
func _draw_industry():
	var r := Rect2(Vector2.ZERO, size)
	_section(r, '08', words['OPENHOI_BICE_INDUSTRY'])
	var ic: Dictionary = data.get('icdays', {})
	# The debt, and the payback's slider.
	var left: float = ic.get('left', 0.0)
	var box := Rect2(16.0, 42.0, 124.0, 48.0)
	_recess(box, 6.0, 0.85)
	_text(mono, words['OPENHOI_BICE_ICDAYS'].to_upper(), Vector2(box.position.x + 10.0, box.position.y + 15.0), 8, DIM, 1.5)
	if left > 0.0:
		_text(mono, _fig(left, 0), Vector2(box.position.x + 10.0, box.position.y + 39.0), 20, MID, 0.5)
	else:
		_text(mono, words['OPENHOI_BICE_NO_DEBT'].to_upper(), Vector2(box.position.x + 10.0, box.position.y + 37.0), 11, GOOD, 1.0)
	var least: float = ic.get('least', 20.0)
	var most: float = ic.get('most', 90.0)
	var share: float = clamp((float(ic.get('investment', least)) - least) / max(most - least, 1.0), 0.0, 1.0)
	if drag >= 0.0:
		share = drag
	var want := roundi(least + share * (most - least))
	var sx := box.end.x + 16.0
	var sw := r.size.x - sx - 18.0
	var t := 1.0 if drag >= 0.0 else _lit('payback', '')
	_text(mono, words['OPENHOI_BICE_PAYBACK'].to_upper(), Vector2(sx, 58.0), 9, DIM.lerp(REST, t), 1.5)
	_text(mono, str(want) + '%', Vector2(r.size.x - 18.0, 58.0), 13, WHITE, 0.5, 2)
	var groove := Rect2(sx, 70.0, sw, 6.0)
	_recess(groove.grow(2.0), 3.0, 0.85)
	draw_rect(Rect2(groove.position, Vector2(groove.size.x * share, groove.size.y)), Color(RED, 0.9))
	var kx := groove.position.x + groove.size.x * share
	draw_colored_polygon(_cut(Rect2(kx - 6.0, 63.0 - 1.5 * t, 12.0, 20.0), 3.0), Color(0.16, 0.16, 0.18).lerp(Color(0.26, 0.2, 0.18), t))
	draw_line(Vector2(kx, 66.0 - 1.5 * t), Vector2(kx, 80.0 - 1.5 * t), Color(LIT, 0.6 + 0.4 * t), 1.0)
	var daily: float = float(ic.get('base', 0.0)) * want / 100.0
	_text(mono, (words['OPENHOI_BICE_PER_DAY'].replace('$N$', _fig(daily, 0))).to_upper(), Vector2(sx, 90.0), 9, DIM, 1.0)
	_hit(Rect2(sx - 6.0, 60.0, sw + 12.0, 26.0), 'payback', '', words['OPENHOI_BICE_PAYBACK_TIP'])
	# The figures.
	var figs: Array = _arr(data.get('figures'))
	var n: int = maxi(figs.size(), 1)
	var gap := 6.0
	var fw := (r.size.x - 32.0 - gap * (n - 1)) / n
	for i in range(figs.size()):
		var row: Dictionary = figs[i]
		var tr := Rect2(16.0 + i * (fw + gap), 100.0, fw, r.size.y - 100.0 - 12.0)
		_tile(tr, 5.0)
		var label: String = String(row.get('label', '')).to_upper()
		_text(mono, label, Vector2(tr.position.x + 6.0, tr.position.y + 12.0), _fit(mono, label, fw - 12.0, 8, 5, 0.3), DIM, 0.3)
		var v: String = String(row.get('value', ''))
		_text(mono, v, Vector2(tr.position.x + 7.0, tr.end.y - 6.0), _fit(mono, v, fw - 12.0, 14, 9, 0.5), WHITE, 0.5)

# -------------------------------------------------------------------------------------------- the technology's efficiency
func _draw_research():
	var r := Rect2(Vector2.ZERO, size)
	_recess(r, 5.0, 0.7)
	_text(mono, words['OPENHOI_BICE_EFFICIENCY'].to_upper(), Vector2(10.0, r.size.y * 0.5 + 4.0), 9, DIM, 1.5)
	if data.has('text'):
		var v := String(data.get('text', ''))
		var e: float = data.get('efficiency', 1.0)
		_text(mono, v, Vector2(r.size.x - 10.0, r.size.y * 0.5 + 6.0), 15, GOOD if e > 1.0 else (MID if e < 1.0 else WHITE), 0.5, 2)

# --------------------------------------------------------------------------------------------- the theatres' readiness
func _draw_readiness():
	var r := Rect2(Vector2.ZERO, size)
	_section(r, '07', words['OPENHOI_BICE_READINESS'])
	var rows: Array = _arr(data.get('rows'))
	if rows.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], Vector2(14.0, 70.0), 15, DIM)
		return
	var rh: float = min(32.0, (r.size.y - 52.0) / rows.size())
	for i in range(rows.size()):
		var row: Dictionary = rows[i]
		var y := 46.0 + i * rh
		var sr := Rect2(10.0, y, r.size.x - 20.0, rh)
		draw_rect(Rect2(sr.position.x, sr.end.y - 1.0, sr.size.x, 1.0), Color(1, 1, 1, 0.035))
		_text(text_font, String(row.get('label', '')), Vector2(sr.position.x + 6.0, sr.position.y + rh * 0.5 + 6.0), 15, REST)
		_text(mono, String(row.get('value', '')), Vector2(sr.end.x - 6.0, sr.position.y + rh * 0.5 + 6.0), 15, WHITE, 0.5, 2)

# ------------------------------------------------------------------------------------------------- the BlackICE page
func _right() -> float:
	return size.x - RIGHT_ROOM

# As the country screens' pages: the iron from the screen's left to the minimap, under the tabs; its head - BLACK ICE
# over the name of the part shown, the emblem before it, the parts and the close key at its right - and the part.
func _draw_window():
	# The engine puts its elements in after the scene is ready: looked for until found, the close key with them.
	if el.is_empty():
		_collect(self)
	var hv = get_node_or_null('HelpView')
	if hv != null and tab != 3:
		hv.visible = false
	var right := _right()
	_lay_plate('Page', Rect2(-EDGE, TOP0 - 4.0, right + EDGE, size.y - TOP0 + 4.0 + EDGE))
	# Tooltips to the page's right, over the blurred map, level with what is hovered.
	set_meta('openhoi_tips_at', right + 34.0)
	var top := TOP0
	_hit(Rect2(-EDGE, top - 4.0, right + EDGE, size.y - top), 'none', '', '')
	# As the other screens' heads: BLACK ICE over the page's own name - here the tab's, BICE.
	var title: String = words['OPENHOI_BICE_KEY'].to_upper()
	_text(mono, String(words.get('OPENHOI_LOBBY_BLACK_ICE', 'Black Ice')).to_upper(), Vector2(M + 10.0, top + 22.0), 9, DIM, 3.0)
	_text(stencil, title, Vector2(M + 8.0, top + 62.0), 40, WHITE, 2.0)
	# The parts, as keys after the title.
	var tx: float = M + 8.0 + _width(stencil, title, 40, 2.0) + 48.0
	for i in range(TABS.size()):
		var label: String = words[TABS[i]].to_upper()
		var lw := _width(stencil, label, 18, 1.5) + 28.0
		var tr := Rect2(tx, top + 30.0, lw, 36.0)
		var t := _lit('tab', i)
		var on := i == tab
		_text(stencil, label, Vector2(tr.position.x + 14.0, tr.position.y + 25.0), 18, WHITE if on else REST.lerp(WHITE, t), 1.5)
		if on or t > 0.01:
			draw_rect(Rect2(tr.position.x + 14.0, tr.end.y - 3.0, lw - 28.0, 2.0), Color(LIT, 1.0 if on else 0.6 * t))
		_hit(tr, 'tab', i)
		tx += lw + 6.0
	var cr := Rect2(right - M - 34.0, top + 20.0, 34.0, 34.0)
	_put(el.get('close_button'), cr.position, cr.size)
	var cs := _st('close_button')
	var tc := 1.0 if cs.get('hovered', false) else 0.0
	_key(cr, '', tc, false, cs.get('held', false))
	draw_line(cr.get_center() + Vector2(-7, -7), cr.get_center() + Vector2(7, 7), REST.lerp(WHITE, tc), 2.0)
	draw_line(cr.get_center() + Vector2(7, -7), cr.get_center() + Vector2(-7, 7), REST.lerp(WHITE, tc), 2.0)
	var page := Rect2(M, top + 80.0, right - 2.0 * M, size.y - (top + 80.0) - 17.0)
	if not data.has('market_key'):
		_text(text_font, words['OPENHOI_BICE_LOADING'], page.position + Vector2(4.0, 30.0), 16, DIM)
		return
	match tab:
		0: _page_resources(page)
		1: _page_trade(page)
		2: _page_puppets(page)
		3: _page_help(page)

# ------------------------------------------------------------------------------------------------- the BICE tab
# Its tab on the tab row, after the country screens': as theirs - BlackICE's ice blue for its hue, the emblem in the key's
# place, lit and lifted while its page is up.
func _draw_tab():
	var r := Rect2(Vector2.ZERO, size)
	var t := _lit('bice', '')
	var chosen := tab_open
	var lift := 2.0 * t
	var tb := Rect2(r.position.x, r.position.y + 1.0 - lift, r.size.x, r.size.y - 2.0)
	var hue := Color(0.62, 0.8, 0.95)
	draw_line(Vector2(-8.0, 7.0), Vector2(-8.0, r.size.y - 7.0), Color(1, 1, 1, 0.06), 1.0)
	var wa := 0.13 + 0.07 * t + (0.06 if chosen else 0.0)
	var mid := tb.position.x + tb.size.x * 0.62
	draw_polygon(PackedVector2Array([tb.position, Vector2(mid, tb.position.y), Vector2(mid, tb.end.y), Vector2(tb.position.x, tb.end.y)]),
		PackedColorArray([Color(hue, wa), Color(hue, 0.0), Color(hue, 0.0), Color(hue, wa)]))
	draw_rect(Rect2(tb.position.x, tb.position.y + 5.0, 2.0, tb.size.y - 10.0), Color(hue, 0.55 + 0.35 * t))
	if chosen or t > 0.01:
		var warm := 1.0 if chosen else t
		draw_colored_polygon(_cut(tb, 8.0), Color(0.15, 0.08, 0.07, 0.55 * warm))
		for g in range(6):
			var a := (0.16 if chosen else 0.08 * t) * (1.0 - g / 6.0)
			draw_rect(Rect2(tb.position.x + 6.0, tb.end.y - 3.0 - g * 3.0, tb.size.x - 20.0, 3.0), Color(LIT, a))
		draw_rect(Rect2(tb.position.x + 6.0, tb.end.y - 2.0, tb.size.x - 20.0, 2.0), Color(LIT, 1.0 if chosen else 0.6 * t))
	_emblem(Vector2(tb.position.x + 18.0, tb.get_center().y), 0.62, 1.0 if chosen else t)
	var label: String = words['OPENHOI_BICE_KEY'].to_upper()
	var px := _fit(stencil, label, tb.size.x - 48.0, 22, 14)
	_text(stencil, label, Vector2(tb.position.x + 38.0, tb.position.y + tb.size.y / 2.0 + 8.0), px, WHITE if chosen else REST.lerp(WHITE, t))
	# A red pip at its upper right while a strategic resource is short or a purchase ends within a month.
	var short: Array = _arr(data.get('short'))
	var ending: Array = _arr(data.get('ending'))
	var tip: String = words['OPENHOI_BICE_KEY_TIP']
	if short.size() + ending.size() > 0:
		var pc := Vector2(tb.end.x - 9.0, tb.position.y + 8.0)
		draw_circle(pc, 6.0, Color(0, 0, 0, 0.7))
		draw_circle(pc, 4.0, BAD)
		draw_circle(pc + Vector2(-1.2, -1.2), 1.4, Color(1, 0.8, 0.7, 0.8))
		var lines := [tip]
		if not short.is_empty():
			lines.append('')
			lines.append('§R' + words['OPENHOI_BICE_SHORT'] + '§W')
			for s in short:
				lines.append('  ' + String(s.get('name', '')) + '  ' + _fig(float(s.get('balance', 0.0)), 1))
		if not ending.is_empty():
			lines.append('')
			lines.append('§Y' + words['OPENHOI_BICE_ENDING'] + '§W')
			for e in ending:
				lines.append('  ' + String(e.get('name', '')) + ' ' + words['OPENHOI_BICE_FROM'] + ' ' + window.Localise(String(e.get('seller', ''))) + '  ' + str(int(e.get('days', 0))) + ' ' + words['OPENHOI_BICE_DAYS'])
		tip = char(10).join(lines)
	_hit(r, 'bice', '', tip)

# ------------------------------------------------------------------------------------------- the politics' buildings card
# The buildings the ministers place: a bar each towards the next, the furthest first; doubled where the focus matches.
func _draw_buildings():
	var r := Rect2(Vector2.ZERO, size)
	_section(r, '08', words['OPENHOI_BICE_BUILDINGS'])
	var rows: Array = _arr(data.get('rows')).duplicate()
	if rows.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], Vector2(14.0, 70.0), 15, DIM)
		return
	rows.sort_custom(func(a, b): return float(a.get('count', 0)) / maxf(1.0, float(a.get('trigger', 1))) > float(b.get('count', 0)) / maxf(1.0, float(b.get('trigger', 1))))
	var cols := 3
	var gap := 14.0
	var cw := (r.size.x - 24.0 - gap * (cols - 1)) / cols
	var per := int(ceil(rows.size() / float(cols)))
	var rh := minf(26.0, (r.size.y - 50.0) / maxf(1.0, per))
	for i in range(rows.size()):
		var row: Dictionary = rows[i]
		var x := 12.0 + (i / per) * (cw + gap)
		var y := 44.0 + (i % per) * rh
		var cell := Rect2(x, y, cw, rh)
		var t := _lit('building', String(row.get('key', '')))
		_strip(cell, t)
		var count: int = int(row.get('count', 0))
		var trig: int = maxi(1, int(row.get('trigger', 1)))
		var share := clampf(count / float(trig), 0.0, 1.0)
		var doubled: bool = row.get('doubled', false)
		var figure := str(count) + '/' + str(trig)
		_text(mono, figure, Vector2(cell.end.x - 4.0, y + 13.0), 11, (WHITE if share >= 0.9 else REST).lerp(WHITE, t), 0.5, 2)
		var fw := _width(mono, figure, 11, 0.5) + 10.0
		if doubled:
			_text(mono, 'x2', Vector2(cell.end.x - 4.0 - fw, y + 13.0), 10, LIT, 0.5, 2)
			fw += 22.0
		var name: String = String(row.get('name', ''))
		_text(text_font, _clip(text_font, name, cw - fw - 8.0, 14), Vector2(x + 6.0, y + 13.0), 14, REST.lerp(WHITE, t))
		var bar := Rect2(x + 6.0, y + rh - 6.0, cw - 10.0, 3.0)
		draw_rect(bar, Color(0, 0, 0, 0.55))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * share, bar.size.y)), (GOOD if share >= 0.9 else MID) if not doubled else LIT)
		var lines := [name, str(count) + ' / ' + str(trig) + '  (' + str(int(round(share * 100.0))) + '%)']
		var fed: Array = _arr(row.get('ministers'))
		if not fed.is_empty():
			lines.append('')
			lines.append('§Y' + words['OPENHOI_BICE_FED_BY'] + '§W')
			for m in fed:
				lines.append('  ' + String(m))
		if doubled:
			lines.append('')
			lines.append('§G' + words['OPENHOI_BICE_DOUBLED'] + '§W')
		_hit(cell, 'building', String(row.get('key', '')), char(10).join(lines))

# -------------------------------------------------------------------------------------- the diplomacy's puppet chip
# In the chosen nation's head, where it is a puppet of ours: the production focus BlackICE has it run; the BICE screen
# sets it.
func _draw_puppet():
	var pp = data.get('puppets', {})
	if not (pp is Dictionary) or not pp.has(chosen_tag):
		return
	var row: Dictionary = pp[chosen_tag]
	var r := Rect2(Vector2.ZERO, size)
	var t := _lit('puppet_open', '')
	var lift := 1.5 * t
	var k := Rect2(r.position.x, r.position.y - lift, r.size.x, r.size.y)
	draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 2.0 + lift), k.size), 5.0), Color(0, 0, 0, 0.35))
	draw_colored_polygon(_cut(k, 5.0), Color(0.07, 0.078, 0.09, 0.97).lerp(Color(0.15, 0.1, 0.092, 0.98), t))
	var ice := Color(0.62, 0.8, 0.95)
	draw_rect(Rect2(k.position.x, k.position.y + 4.0, 2.0, k.size.y - 8.0), Color(ice, 0.7 + 0.3 * t))
	draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.05 * t))
	_text(mono, words['OPENHOI_BICE_PUPPET_FOCUS'].to_upper(), Vector2(k.position.x + 10.0, k.get_center().y + 3.5), 9, DIM.lerp(REST, t), 1.5)
	var lw := _width(mono, words['OPENHOI_BICE_PUPPET_FOCUS'].to_upper(), 9, 1.5) + 18.0
	var name: String = String(row.get('name', ''))
	if int(row.get('focus', 0)) <= 0 or name == '':
		name = words['OPENHOI_BICE_NO_PUPPET_FOCUS']
	name = name.to_upper()
	_text(stencil, name, Vector2(k.position.x + lw, k.get_center().y + 6.0), _fit(stencil, name, k.size.x - lw - 10.0, 16, 10, 1.0), WHITE if int(row.get('focus', 0)) > 0 else REST, 1.0)
	_hit(r, 'puppet_open', '', words['OPENHOI_BICE_PUPPET_TIP'])

# ------------------------------------------------------------------------------------------------- the tutorial
# The tutorial key at the rail's right, beside the bar's own keys: a mortarboard, lit while the tutorial is up.
func _tut_key(r: Rect2):
	var t := _lit('tutorial', '')
	_key(r, '', t, false, false, tut_open)
	var c := r.get_center() + Vector2(0.0, -1.0)
	var col := REST.lerp(WHITE, maxf(t, 1.0 if tut_open else 0.0))
	draw_colored_polygon(PackedVector2Array([c + Vector2(-11, -2), c + Vector2(0, -8), c + Vector2(11, -2), c + Vector2(0, 4)]), col)
	draw_colored_polygon(PackedVector2Array([c + Vector2(-6, 1), c + Vector2(6, 1), c + Vector2(6, 7), c + Vector2(0, 10), c + Vector2(-6, 7)]), col)
	draw_line(c + Vector2(9, -1), c + Vector2(9, 8), LIT if tut_open else col, 1.5)
	draw_circle(c + Vector2(9, 9), 1.8, LIT if tut_open else col)
	_hit(r, 'tutorial', '', words['OPENHOI_BICE_TUTORIAL_TIP'])

# The card: in the middle of the screen under the top bar, as wide and tall as the screen leaves room for.
func _tut_card() -> Rect2:
	var cw := minf(1360.0, size.x - 240.0)
	var ch := minf(820.0, size.y - 190.0)
	return Rect2((size.x - cw) / 2.0, 96.0 + (size.y - 96.0 - ch) / 2.0, cw, ch)

# BLACK ICE over TUTORIAL, the close key; the topics down the left, numbered, the chosen one lit; the topic at the right,
# scrolled in the help view.
func _draw_tutorial():
	if el.is_empty():
		_collect(self)
	var card := _tut_card()
	_lay_card('Page', card)
	set_meta('openhoi_tips_at', card.end.x + 24.0)
	_hit(card, 'none', '', '')
	var x0 := card.position.x + M + 8.0
	_text(mono, String(words.get('OPENHOI_LOBBY_BLACK_ICE', 'Black Ice')).to_upper(), Vector2(x0 + 2.0, card.position.y + 30.0), 9, DIM, 3.0)
	_text(stencil, words['OPENHOI_BICE_TUTORIAL'].to_upper(), Vector2(x0, card.position.y + 70.0), 40, WHITE, 2.0)
	var cr := Rect2(card.end.x - M - 34.0, card.position.y + 24.0, 34.0, 34.0)
	_put(el.get('close'), cr.position, cr.size)
	var cs := _st('close')
	var tc := 1.0 if cs.get('hovered', false) else 0.0
	_key(cr, '', tc, false, cs.get('held', false))
	draw_line(cr.get_center() + Vector2(-7, -7), cr.get_center() + Vector2(7, 7), REST.lerp(WHITE, tc), 2.0)
	draw_line(cr.get_center() + Vector2(7, -7), cr.get_center() + Vector2(-7, 7), REST.lerp(WHITE, tc), 2.0)
	draw_rect(Rect2(x0, card.position.y + 86.0, card.size.x - 2.0 * (M + 8.0), 1.0), Color(1, 1, 1, 0.06))
	var hv = get_node_or_null('HelpView')
	var topics: Array = _arr(data.get('topics'))
	if topics.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], Vector2(x0, card.position.y + 130.0), 17, DIM)
		if hv != null:
			hv.visible = false
		return
	topic = clampi(topic, 0, topics.size() - 1)
	var lr := Rect2(x0 - 8.0, card.position.y + 104.0, 340.0, card.size.y - 104.0 - M)
	var rh := minf(50.0, lr.size.y / topics.size())
	for i in range(topics.size()):
		var row := Rect2(lr.position.x, lr.position.y + i * rh, lr.size.x, rh - 4.0)
		var t := _lit('topic', i)
		var on := i == topic
		_strip(row, t)
		if on:
			draw_rect(row, Color(0.17, 0.075, 0.065, 0.55))
			draw_rect(Rect2(row.position.x, row.position.y + 4.0, 3.0, row.size.y - 8.0), LIT)
		var num := '%02d' % (i + 1)
		_text(mono, num, Vector2(row.position.x + 14.0, row.get_center().y + 5.0), 12, LIT if on else DIM.lerp(REST, t), 0.5)
		var title := String(topics[i].get('title', ''))
		_text(text_font, _clip(text_font, title, row.size.x - 60.0, 17), Vector2(row.position.x + 46.0, row.get_center().y + 6.0), 17, WHITE if on else REST.lerp(WHITE, t))
		_hit(row, 'topic', i, title)
	if hv != null:
		hv.position = Vector2(lr.end.x + 28.0, lr.position.y)
		hv.size = Vector2(card.end.x - M - 8.0 - hv.position.x, lr.size.y)
		if hv.tut != topic:
			hv.tut = topic
			hv.queue_redraw()
		if not hv.visible:
			hv.visible = true
			hv.queue_redraw()

# A topic: its event's picture at its own size with the topic's number and title beside it, its text under them.
func _tut_body(b: Rect2) -> float:
	var topics: Array = _arr(data.get('topics'))
	if tut < 0 or tut >= topics.size():
		return 0.0
	var tp: Dictionary = topics[tut]
	var y := b.position.y
	var path := String(tp.get('picture', ''))
	if path != '' and not pics.has(path):
		pics[path] = window.GamePicture(path)
	var tex = pics.get(path)
	var tx := b.position.x
	if tex != null:
		var pr := Rect2(b.position.x, y, 442.0, 236.0)
		draw_rect(Rect2(pr.position + Vector2(0, 4), pr.size), Color(0, 0, 0, 0.45))
		draw_texture_rect(tex, pr, false, Color(0.92, 0.92, 0.94))
		draw_rect(pr, Color(1, 1, 1, 0.08), false, 1.0)
		tx = pr.end.x + 28.0
	var kicker: String = words['OPENHOI_BICE_TOPIC'].replace('$N$', str(tut + 1)).replace('$OF$', str(topics.size())).to_upper()
	_text(mono, kicker, Vector2(tx, y + 22.0), 11, MID, 2.0)
	var title := String(tp.get('title', '')).to_upper()
	var room := b.end.x - tx
	var ly := y + 62.0
	for line in _wrap(stencil, title, room, 30):
		_text(stencil, line, Vector2(tx, ly), 30, WHITE, 1.0)
		ly += 38.0
	draw_rect(Rect2(tx, ly - 18.0, minf(room, 220.0), 2.0), RED)
	y = maxf(y + (236.0 if tex != null else 0.0), ly) + 30.0
	# A blank line parts paragraphs; a line starting '- ' is a list item, marked and hung; a short line ending ':' heads
	# what follows, in the mono capitals of the screens' section heads.
	for para in String(tp.get('text', '')).split(char(10)):
		var plain := _plain(para).strip_edges()
		if plain == '':
			y += 14.0
			continue
		if plain.ends_with(':') and plain.length() <= 48 and not plain.begins_with('- '):
			y += 6.0
			draw_rect(Rect2(b.position.x, y + 6.0, 3.0, 16.0), RED)
			_text(mono, plain.trim_suffix(':').to_upper(), Vector2(b.position.x + 12.0, y + 19.0), 12, MID, 2.0)
			y += 30.0
			continue
		var item := plain.begins_with('- ')
		var ind := 22.0 if item else 0.0
		if item:
			plain = plain.substr(2).strip_edges()
			draw_rect(Rect2(b.position.x + 4.0, y + 11.0, 6.0, 6.0), Color(LIT, 0.85))
		for line in _wrap(text_font, plain, b.size.x - 8.0 - ind, 19):
			_text(text_font, line, Vector2(b.position.x + ind, y + 18.0), 19, REST)
			y += 28.0
		if item:
			y += 4.0
	return y - b.position.y + 24.0

# ------------------------------------------------------------------------------------------- the BICE screen's help
# The mod's help as the Insert key's Help pages hold it: the national focus table, the ministers' buildings, the notes.
func _page_help(p: Rect2):
	var h: Dictionary = data.get('help', {}) if data.get('help') is Dictionary else {}
	var kx := p.position.x
	for i in range(HELP_PARTS.size()):
		var label: String = words[HELP_PARTS[i]].to_upper()
		var kr := Rect2(kx, p.position.y, _width(mono, label, 11, 1.0) + 44.0, 32.0)
		_key(kr, label, _lit('help', i), false, false, i == help_part)
		_hit(kr, 'help', i)
		kx += kr.size.x + 6.0
	var hv = get_node_or_null('HelpView')
	if hv != null:
		hv.position = Vector2(p.position.x, p.position.y + 46.0)
		hv.size = Vector2(p.size.x, p.size.y - 46.0)
		hv.help_part = help_part
		if not hv.visible:
			hv.visible = true
			hv.queue_redraw()

# The help view: the part's body drawn scrolled, a rail at its right; the wheel and a drag with the left button scroll it.
func _draw_helpview():
	var h: Dictionary = data.get('help', {}) if data.get('help') is Dictionary else {}
	var b := Rect2(0.0, -help_scroll, size.x - 16.0, maxf(size.y, help_height))
	var used := 0.0
	if tut >= 0:
		used = _tut_body(b)
	else:
		match help_part:
			0: used = _help_focus(b, h)
			1: used = _help_ministers(b, h)
			2: used = _help_notes(b, h)
	if absf(used - help_height) > 1.0:
		help_height = used
		help_aim = clampf(help_aim, 0.0, maxf(0.0, help_height - size.y))
		# A redraw asked inside _draw is dropped: asked after it, the rail and the well take the new height at once.
		call_deferred('queue_redraw')
	if help_height > size.y:
		var rail := Rect2(size.x - 6.0, 4.0, 3.0, size.y - 8.0)
		draw_rect(rail, Color(1, 1, 1, 0.05))
		var th := maxf(36.0, rail.size.y * size.y / help_height)
		var ty := rail.position.y + (rail.size.y - th) * clampf(help_scroll / maxf(1.0, help_height - size.y), 0.0, 1.0)
		draw_rect(Rect2(rail.position.x - 1.0, ty, 5.0, th), Color(LIT, 0.85))

func _help_input(ev):
	var most := maxf(0.0, help_height - size.y)
	if ev is InputEventMouseButton and ev.pressed and (ev.button_index == MOUSE_BUTTON_WHEEL_UP or ev.button_index == MOUSE_BUTTON_WHEEL_DOWN):
		help_aim = clampf(help_aim + (-110.0 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 110.0), 0.0, most)
		accept_event()
	elif ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		help_drag = ev.position.y + help_aim if ev.pressed else -1.0
		accept_event()
	elif ev is InputEventMouseMotion and help_drag >= 0.0:
		help_aim = clampf(help_drag - ev.position.y, 0.0, most)
		help_scroll = help_aim
		queue_redraw()
		accept_event()

func _help_focus(b: Rect2, h: Dictionary) -> float:
	_section(b, '01', words['OPENHOI_BICE_HELP_FOCUS'])
	var focus: Array = _arr(h.get('focus'))
	if focus.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], b.position + Vector2(14.0, 70.0), 17, DIM)
		return 120.0
	var tiers: Array = _arr(h.get('tiers'))
	var nx := b.position.x + 12.0
	var nw := 260.0
	var cw := (b.size.x - 24.0 - nw) / 3.0
	var y := b.position.y + 50.0
	for t in range(3):
		var head: String = (words['OPENHOI_BICE_TIER'] + ' ' + _roman(t + 1) + ('  -  ' + String(tiers[t]) if t < tiers.size() else '')).to_upper()
		_text(mono, head, Vector2(nx + nw + t * cw + 14.0, y + 14.0), 13, MID, 1.5)
	y += 30.0
	var lh := 27.0
	var px := 18
	for key in FOCUS_ORDER:
		for f in focus:
			if String(f.get('key', '')) != key:
				continue
			var ts: Array = _arr(f.get('tiers'))
			var n := 1
			for t in ts:
				n = maxi(n, _arr(t).size())
			var rh := maxf(56.0, n * lh + 20.0)
			_strip(Rect2(nx - 2.0, y, b.size.x - 20.0, rh), 0.0)
			for t in range(3):
				if t % 2 == 0:
					draw_rect(Rect2(nx + nw + t * cw, y + 2.0, cw, rh - 4.0), Color(1, 1, 1, 0.02))
			_focus_sign(key, Vector2(nx + 22.0, y + 30.0), 15.0, REST)
			var name: String = String(f.get('name', '')).to_upper()
			_text(stencil, name, Vector2(nx + 50.0, y + 38.0), _fit(stencil, name, nw - 58.0, 21, 13, 1.0), WHITE, 1.0)
			for t in range(mini(3, ts.size())):
				var lines: Array = _arr(ts[t])
				var lx: float = nx + nw + t * cw + 14.0
				if lines.is_empty():
					_text(text_font, '-', Vector2(lx, y + 10.0 + lh - 6.0), px, OFF)
				for k in range(lines.size()):
					var ly: float = y + 10.0 + lh * (k + 1) - 6.0
					var s := String(lines[k])
					var cut := s.rfind(' ')
					var label := s.substr(0, cut) if cut > 0 else s
					var value := s.substr(cut + 1) if cut > 0 else ''
					var vw := _width(mono, value, px - 2, 0.0)
					_text(text_font, _clip(text_font, label, cw - 40.0 - vw, px), Vector2(lx, ly), px, REST)
					_text(mono, value, Vector2(lx + cw - 28.0, ly), px - 2, WHITE, 0.0, 2)
			y += rh
	return y - b.position.y + 16.0

func _help_ministers(b: Rect2, h: Dictionary) -> float:
	_section(b, '02', words['OPENHOI_BICE_HELP_MINISTERS'])
	var entries: Array = _arr(h.get('ministers'))
	if entries.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], b.position + Vector2(14.0, 70.0), 17, DIM)
		return 120.0
	var y := b.position.y + 54.0
	var w := b.size.x - 28.0
	var cards := []
	for e in entries:
		match String(e.get('kind', '')):
			'heading':
				for line in _wrap(stencil, String(e.get('text', '')).strip_edges(), w - 80.0, 20):
					_text(stencil, line, Vector2(b.position.x + 14.0, y + 16.0), 20, WHITE, 0.5)
					y += 27.0
				y += 4.0
			'text':
				for line in _wrap(text_font, String(e.get('text', '')).strip_edges(), w, 19):
					_text(text_font, line, Vector2(b.position.x + 14.0, y + 15.0), 19, REST)
					y += 26.0
				y += 6.0
			'card':
				cards.append(e)
	y += 6.0
	var cols := 4 if b.size.x >= 1300.0 else 3
	var gap := 10.0
	var cwid := (b.size.x - 24.0 - gap * (cols - 1)) / cols
	var i := 0
	while i < cards.size():
		var n := 1
		for j in range(i, mini(i + cols, cards.size())):
			n = maxi(n, _arr(cards[j].get('lines')).size())
		var ch := n * 26.0 + 64.0
		for j in range(i, mini(i + cols, cards.size())):
			var c: Dictionary = cards[j]
			var cr := Rect2(b.position.x + 12.0 + (j - i) * (cwid + gap), y, cwid, ch)
			_tile(cr)
			draw_rect(Rect2(cr.position.x, cr.position.y + 6.0, 2.0, 18.0), RED)
			var title: String = String(c.get('title', '')).to_upper()
			_text(stencil, title, Vector2(cr.position.x + 12.0, cr.position.y + 26.0), _fit(stencil, title, cwid - 22.0, 21, 12, 0.5), WHITE, 0.5)
			_text(mono, String(c.get('subtitle', '')).to_upper(), Vector2(cr.position.x + 12.0, cr.position.y + 46.0), 12, MID, 1.5)
			var ly := cr.position.y + 72.0
			for line in _arr(c.get('lines')):
				var s := String(line)
				var at := s.find('x ')
				if at > 0 and at <= 2:
					_text(mono, s.substr(0, at + 1), Vector2(cr.position.x + 12.0, ly), 16, LIT, 0.5)
					_text(text_font, _clip(text_font, s.substr(at + 2), cwid - 56.0, 19), Vector2(cr.position.x + 44.0, ly), 19, REST)
				else:
					_text(text_font, _clip(text_font, s, cwid - 24.0, 19), Vector2(cr.position.x + 12.0, ly), 19, REST)
				ly += 26.0
		y += ch + gap
		i += cols
	return y - b.position.y + 10.0

# The notes as blocks under their headings, in two columns, the list of units as chips.
func _note_blocks(entries: Array) -> Array:
	var blocks := []
	var cur := {}
	for e in entries:
		var kind := String(e.get('kind', ''))
		if kind == 'heading':
			cur = {'title': String(e.get('text', '')).strip_edges(), 'texts': [], 'items': []}
			blocks.append(cur)
		elif cur.is_empty():
			continue
		elif kind == 'item':
			cur['items'].append(String(e.get('text', '')).strip_edges())
		else:
			cur['texts'].append(String(e.get('text', '')).strip_edges())
	return blocks

func _note_block(blk: Dictionary, x: float, y: float, w: float, drawn: bool) -> float:
	var y0 := y
	var texts: Array = blk['texts']
	var items: Array = blk['items']
	if texts.is_empty() and items.is_empty():
		# A heading alone is a remark of its own.
		for line in _wrap(text_font, String(blk['title']), w, 20):
			if drawn:
				_text(text_font, line, Vector2(x, y + 18.0), 20, MID)
			y += 28.0
		return y - y0 + 10.0
	if drawn:
		draw_rect(Rect2(x - 12.0, y + 2.0, 3.0, 20.0), RED)
		_text(stencil, String(blk['title']).to_upper(), Vector2(x, y + 20.0), 23, WHITE, 1.0)
	y += 36.0
	for t in texts:
		for line in _wrap(text_font, t, w, 20):
			if drawn:
				_text(text_font, line, Vector2(x, y + 18.0), 20, REST)
			y += 28.0
		y += 4.0
	var cx := x
	for it in items:
		var iw := _width(text_font, it, 19, 0.0) + 28.0
		if cx + iw > x + w:
			cx = x
			y += 42.0
		if drawn:
			_tile(Rect2(cx, y, iw, 34.0), 5.0)
			_text(text_font, it, Vector2(cx + 14.0, y + 24.0), 19, REST)
		cx += iw + 6.0
	if not items.is_empty():
		y += 42.0
	return y - y0 + 14.0

func _help_notes(b: Rect2, h: Dictionary) -> float:
	_section(b, '03', words['OPENHOI_BICE_HELP_NOTES'])
	var blocks := _note_blocks(_arr(h.get('misc')))
	if blocks.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], b.position + Vector2(14.0, 70.0), 17, DIM)
		return 120.0
	# One column, no wider than reads well.
	var w := minf(b.size.x - 60.0, 1040.0)
	var y := b.position.y + 58.0
	for blk in blocks:
		y += _note_block(blk, b.position.x + 28.0, y, w, true)
	return y - b.position.y + 10.0

func _icon(key: String) -> Texture2D:
	if not icons.has(key):
		icons[key] = window.GamePicture('gfx/mapitems/strategic_resources/strategic_resource_' + key + '.dds')
	return icons[key]

func _flag(tag: String) -> Texture2D:
	var k := 'flag_' + tag
	if not icons.has(k):
		icons[k] = window.GamePicture('gfx/flags/' + tag + '.tga')
	return icons[k]

func _picture(tex: Texture2D, box: Rect2):
	if tex == null:
		return
	var s: float = min(box.size.x / tex.get_width(), box.size.y / tex.get_height())
	var sz := Vector2(tex.get_width(), tex.get_height()) * s
	draw_texture_rect(tex, Rect2(box.get_center() - sz * 0.5, sz), false)

func _switch_at(r: Rect2, on: bool, t: float):
	draw_colored_polygon(_cut(r, 4.0), Color(0.012, 0.012, 0.016, 0.9))
	var knob := Rect2(r.position.x + (r.size.x * 0.5 if on else 2.0), r.position.y + 2.0, r.size.x * 0.5 - 2.0, r.size.y - 4.0)
	draw_colored_polygon(_cut(knob, 3.0), (Color(RED, 1.0) if on else Color(0.2, 0.2, 0.22)).lerp(Color(LIT, 1.0) if on else Color(0.3, 0.3, 0.32), t))

func _page_resources(p: Rect2):
	var lw := p.size.x * 0.56
	var lr := Rect2(p.position, Vector2(lw, p.size.y))
	_section(lr, '01', words['OPENHOI_BICE_STRATEGIC'])
	var rows: Array = _arr(data.get('resources'))
	var hy := lr.position.y + 52.0
	var cb: float = lr.position.x + lr.size.x * 0.46
	var cs: float = lr.position.x + lr.size.x * 0.60
	var cu: float = lr.position.x + lr.size.x * 0.72
	_text(mono, words['OPENHOI_BICE_BALANCE'].to_upper(), Vector2(cb, hy), 9, DIM, 1.5, 2)
	_text(mono, words['OPENHOI_BICE_SALES'].to_upper(), Vector2(cs, hy), 9, DIM, 1.5, 2)
	_text(mono, words['OPENHOI_BICE_BUYS'].to_upper(), Vector2(cu, hy), 9, DIM, 1.5, 2)
	var rh: float = min(52.0, (lr.size.y - 70.0) / max(rows.size(), 1))
	for i in range(rows.size()):
		var row: Dictionary = rows[i]
		var y := hy + 10.0 + i * rh
		var sr := Rect2(lr.position.x + 10.0, y, lr.size.x - 20.0, rh)
		var key := String(row.get('key', ''))
		var selling: bool = row.get('selling', true)
		var t := _lit('sell', key + ':' + ('0' if selling else '1'))
		_strip(sr, t * 0.5)
		_picture(_icon(key), Rect2(sr.position.x + 4.0, sr.position.y + 4.0, rh - 8.0, rh - 8.0))
		_text(text_font, String(row.get('name', '')), Vector2(sr.position.x + rh + 8.0, sr.position.y + rh * 0.5 + 6.0), 16, WHITE)
		var bal: float = row.get('balance', 0.0)
		# The mod's balance stands 1000 under nought until its monthly reckoning has run: nothing to show yet.
		var bal_text := '-' if bal <= -1000.0 else _signed(bal, 0)
		_text(mono, bal_text, Vector2(cb, sr.position.y + rh * 0.5 + 6.0), 16, DIM if bal <= -1000.0 else (GOOD if bal > 0.0 else (BAD if bal < 0.0 else REST)), 0.5, 2)
		_text(mono, str(int(row.get('sell', 0))), Vector2(cs, sr.position.y + rh * 0.5 + 6.0), 15, REST, 0.5, 2)
		_text(mono, str(int(row.get('buy', 0))), Vector2(cu, sr.position.y + rh * 0.5 + 6.0), 15, REST, 0.5, 2)
		var swr := Rect2(sr.end.x - 132.0, sr.position.y + rh * 0.5 - 10.0, 40.0, 20.0)
		_switch_at(swr, selling, t)
		_text(mono, (words['OPENHOI_BICE_SELLING'] if selling else words['OPENHOI_BICE_STOPPED']).to_upper(), Vector2(swr.end.x + 8.0, swr.position.y + 14.0), 10, (WHITE if selling else DIM).lerp(WHITE, t), 1.0)
		_hit(Rect2(swr.position.x - 4.0, sr.position.y, sr.end.x - swr.position.x + 4.0, rh), 'sell', key + ':' + ('0' if selling else '1'), words['OPENHOI_BICE_SELL_TIP'])
	# The conversion.
	var cr := Rect2(lr.end.x + 16.0, p.position.y, p.size.x - lw - 16.0, p.size.y)
	_section(cr, '02', words['OPENHOI_BICE_CONVERSION'])
	var conv: Dictionary = data.get('conversion', {}) if data.get('conversion') is Dictionary else {}
	if conv.is_empty():
		_text(text_font, words['OPENHOI_BICE_LOADING'], Vector2(cr.position.x + 14.0, cr.position.y + 70.0), 15, DIM)
		return
	var halves := [['energy', 'energy_conversion', 'OPENHOI_BICE_ENERGY'], ['crude_oil', 'crude_oil_conversion', 'OPENHOI_BICE_CRUDE']]
	var hh := (cr.size.y - 56.0) / 2.0
	for i in range(2):
		var which: String = halves[i][0]
		var setting: Dictionary = conv.get(halves[i][1], {})
		var e: Dictionary = edits.get(which, {})
		if e.is_empty():
			e = {'own': setting.get('own', false), 'per_day': float(setting.get('per_day', 0.0)), 'keep': float(setting.get('keep', 0.0)), 'target': float(setting.get('target', 0.0)), 'dirty': false}
			edits[which] = e
		var y := cr.position.y + 48.0 + i * hh
		var hr := Rect2(cr.position.x + 12.0, y, cr.size.x - 24.0, hh - 10.0)
		_tile(hr, 8.0)
		_text(stencil, words[halves[i][2]].to_upper(), Vector2(hr.position.x + 12.0, hr.position.y + 26.0), 17, WHITE, 1.0)
		var own_word: String = words['OPENHOI_BICE_OWN'].to_upper()
		var own_w := _width(mono, own_word, 10, 1.0)
		var so := Rect2(hr.end.x - 16.0 - own_w - 8.0 - 40.0, hr.position.y + 12.0, 40.0, 20.0)
		var to := _lit('own', which)
		_switch_at(so, e['own'], to)
		_text(mono, own_word, Vector2(so.end.x + 8.0, so.position.y + 14.0), 10, (WHITE if e['own'] else DIM).lerp(WHITE, to), 1.0)
		_hit(Rect2(so.position.x - 4.0, so.position.y - 4.0, own_w + 60.0, 28.0), 'own', which)
		var fields := [['per_day', 'OPENHOI_BICE_PER_DAY_LABEL', 1.0], ['keep', 'OPENHOI_BICE_KEEP', 100.0], ['target', 'OPENHOI_BICE_TARGET', 100.0]]
		for j in range(3):
			var fy := hr.position.y + 46.0 + j * 40.0
			var field: String = fields[j][0]
			var label: String = words[fields[j][1]]
			_text(text_font, label, Vector2(hr.position.x + 14.0, fy + 20.0), 15, REST if e['own'] else OFF)
			var vr := Rect2(hr.end.x - 16.0 - 34.0 - 110.0, fy + 2.0, 110.0, 28.0)
			_recess(vr, 5.0, 0.85)
			_text(mono, _fig(e[field], 0), Vector2(vr.end.x - 8.0, vr.position.y + 20.0), 15, WHITE if e['own'] else OFF, 0.5, 2)
			for s in [-1, 1]:
				var br := Rect2((vr.position.x - 34.0) if s < 0 else (vr.end.x + 6.0), vr.position.y, 28.0, 28.0)
				var v := which + ':' + field + ':' + str(s * fields[j][2])
				var tb := _lit('step', v)
				_key(br, '-' if s < 0 else '+', tb, not e['own'])
				if e['own']:
					_hit(br, 'step', v)
		var ar := Rect2(hr.end.x - 16.0 - 120.0, hr.end.y - 46.0, 120.0, 32.0)
		var ta := _lit('apply', which)
		_key(ar, words['OPENHOI_BICE_APPLY'].to_upper(), ta, not e.get('dirty', false), false, e.get('dirty', false), 12)
		if e.get('dirty', false):
			_hit(ar, 'apply', which)

func _conversion(action: String, value: String):
	var parts := value.split(':')
	var which := parts[0]
	var e: Dictionary = edits.get(which, {})
	if e.is_empty():
		return
	match action:
		'own':
			e['own'] = not e['own']
			e['dirty'] = true
		'step':
			var field := parts[1]
			e[field] = max(0.0, float(e[field]) + float(parts[2]))
			e['dirty'] = true
		'apply':
			window.PageAct('conversion', '%s:%d:%d:%d:%d' % [which, 1 if e['own'] else 0, int(e['per_day']), int(e['keep']), int(e['target'])])
			edits.erase(which)

func _page_trade(p: Rect2):
	var lw := p.size.x * 0.48
	var lr := Rect2(p.position, Vector2(lw, p.size.y))
	_section(lr, '01', words['OPENHOI_BICE_OUR_TRADES'])
	var rows := []
	for t in _arr(data.get('buys')):
		rows.append([t, true])
	for t in _arr(data.get('sales')):
		rows.append([t, false])
	rows.sort_custom(func(a, b): return float(a[0].get('expires_in', 0)) < float(b[0].get('expires_in', 0)))
	if rows.is_empty():
		_text(text_font, words['OPENHOI_BICE_NO_TRADES'], Vector2(lr.position.x + 14.0, lr.position.y + 70.0), 15, DIM)
	var rh := 44.0
	var most: int = int((lr.size.y - 56.0) / rh)
	for i in range(min(rows.size(), most)):
		var tr: Dictionary = rows[i][0]
		var buying: bool = rows[i][1]
		var y := lr.position.y + 48.0 + i * rh
		var sr := Rect2(lr.position.x + 10.0, y, lr.size.x - 20.0, rh)
		_strip(sr, 0.0)
		_picture(_icon(String(tr.get('resource', ''))), Rect2(sr.position.x + 4.0, y + 6.0, 32.0, 32.0))
		var other := String(tr.get('seller', '')) if buying else String(tr.get('buyer', ''))
		_picture(_flag(other), Rect2(sr.position.x + 44.0, y + 12.0, 30.0, 20.0))
		var who: String = window.Localise(other)
		_text(text_font, who, Vector2(sr.position.x + 82.0, y + 28.0), 15, WHITE)
		_text(mono, (words['OPENHOI_BICE_BUYS'] if buying else words['OPENHOI_BICE_SALES']).to_upper(), Vector2(sr.end.x - 120.0, y + 27.0), 10, GOOD if buying else MID, 1.0, 2)
		var days: int = int(tr.get('expires_in', 0))
		_text(mono, str(days) + ' ' + words['OPENHOI_BICE_DAYS'].to_upper(), Vector2(sr.end.x - 8.0, y + 27.0), 13, BAD if days < 30 else REST, 0.5, 2)
	# The market for one resource.
	var mr := Rect2(lr.end.x + 16.0, p.position.y, p.size.x - lw - 16.0, p.size.y)
	_section(mr, '02', words['OPENHOI_BICE_MARKET'])
	var res: Array = _arr(data.get('resources'))
	var kw: float = (mr.size.x - 24.0) / maxi(res.size(), 1)
	for i in range(res.size()):
		var key := String(res[i].get('key', ''))
		var kr := Rect2(mr.position.x + 12.0 + i * kw, mr.position.y + 46.0, kw - 4.0, 44.0)
		var t := _lit('market', key)
		_key(kr, '', t, false, false, key == market_choice)
		_picture(_icon(key), kr.grow(-6.0))
		_hit(kr, 'market', key, String(res[i].get('name', '')))
	var rows2: Array = _arr(data.get('market'))
	var hy := mr.position.y + 112.0
	_text(mono, words['OPENHOI_BICE_SPARE'].to_upper(), Vector2(mr.end.x - 14.0, hy), 9, DIM, 1.5, 2)
	if rows2.is_empty():
		_text(text_font, words['OPENHOI_BICE_NO_SPARE'], Vector2(mr.position.x + 14.0, hy + 30.0), 15, DIM)
	var most2: int = int((mr.end.y - hy - 16.0) / 40.0)
	for i in range(min(rows2.size(), most2)):
		var row: Dictionary = rows2[i]
		var y := hy + 10.0 + i * 40.0
		var sr := Rect2(mr.position.x + 10.0, y, mr.size.x - 20.0, 40.0)
		_strip(sr, 0.0)
		var tag := String(row.get('tag', ''))
		_picture(_flag(tag), Rect2(sr.position.x + 4.0, y + 10.0, 30.0, 20.0))
		_text(text_font, window.Localise(tag), Vector2(sr.position.x + 44.0, y + 26.0), 15, WHITE)
		_text(mono, _fig(float(row.get('available', 0)), 0), Vector2(sr.end.x - 8.0, y + 26.0), 15, GOOD, 0.5, 2)

func _page_puppets(p: Rect2):
	var pp: Dictionary = data.get('puppets', {}) if data.get('puppets') is Dictionary else {}
	_section(p, '01', words['OPENHOI_BICE_PUPPETS'])
	var dr := Rect2(p.end.x - 330.0, p.position.y + 8.0, 40.0, 20.0)
	var td := _lit('decision', '')
	var on: bool = pp.get('decision', false)
	_switch_at(dr, on, td)
	_text(mono, words['OPENHOI_BICE_DECISION'].to_upper(), Vector2(dr.end.x + 8.0, dr.position.y + 14.0), 9, (WHITE if on else DIM).lerp(WHITE, td), 1.0)
	_hit(Rect2(dr.position.x - 4.0, dr.position.y - 4.0, 320.0, 28.0), 'decision', 0 if on else 1)
	var rows: Array = _arr(pp.get('rows'))
	var names: Array = _arr(pp.get('names'))
	if rows.is_empty():
		_text(text_font, words['OPENHOI_BICE_NO_PUPPETS'], Vector2(p.position.x + 14.0, p.position.y + 70.0), 15, DIM)
		return
	var rh := 56.0
	for i in range(rows.size()):
		var row: Dictionary = rows[i]
		var y := p.position.y + 48.0 + i * rh
		if y + rh > p.end.y:
			break
		var sr := Rect2(p.position.x + 10.0, y, p.size.x - 20.0, rh)
		_strip(sr, 0.0)
		var tag := String(row.get('tag', ''))
		_picture(_flag(tag), Rect2(sr.position.x + 6.0, y + 12.0, 46.0, 32.0))
		_text(text_font, window.Localise(tag), Vector2(sr.position.x + 64.0, y + 34.0), 17, WHITE)
		var cur: int = int(row.get('focus', 0))
		var kx := sr.position.x + 330.0
		var kw: float = (sr.end.x - 8.0 - kx) / maxi(names.size(), 1)
		for j in range(names.size()):
			var kr := Rect2(kx + j * kw, y + 10.0, kw - 4.0, 36.0)
			var v := tag + ':' + str(j + 1)
			var t := _lit('puppet', v)
			_key(kr, String(names[j]).to_upper(), t, false, false, cur == j + 1, 9)
			if cur != j + 1:
				_hit(kr, 'puppet', v, String(names[j]))
'''

SCRIPT = HEAD + KIT + PART

SCENES = [
    # kind, window, page, file, what, size (x, y), placed
    ('hud', 'openhoi_bice_hud', 'hud', 'bice_hud.tscn', "BlackICE's readouts in the top bar", (196, 58)),
    ('focus', 'openhoi_bice_focus', 'focus', 'bice_focus.tscn', "The politics screen's National Focus", (400, 210)),
    ('industry', 'openhoi_bice_industry', 'industry', 'bice_industry.tscn', "The production screen's Industry", (400, 146)),
    ('research', 'openhoi_bice_research', 'research', 'bice_research.tscn', "The technology screen's research efficiency", (190, 28)),
    ('readiness', 'openhoi_bice_readiness', 'readiness', 'bice_readiness.tscn', "The theatres screen's Readiness", (330, 250)),
    ('window', 'openhoi_bice_window', 'window', 'bice_window.tscn', 'The BlackICE page', (1920, 1080)),
    ('tutorial', 'openhoi_bice_tutorial', 'tutorial', 'bice_tutorial.tscn', 'The BlackICE tutorial', (1920, 1080)),
    ('tab', 'openhoi_bice_tab', 'tab', 'bice_tab.tscn', 'The BICE tab on the tab row', (128, 40)),
    ('buildings', 'openhoi_bice_buildings', 'buildings', 'bice_buildings.tscn', "The politics screen's Minister Buildings", (620, 226)),
    ('puppet', 'openhoi_bice_puppet', 'puppet', 'bice_puppet.tscn', "The diplomacy screen's word on a puppet's focus", (250, 26)),
]

WORDS = [
    ('OPENHOI_BICE_HUD', 'BlackICE readouts'), ('OPENHOI_BICE_WINDOW', 'BlackICE'),
    ('OPENHOI_BICE_FOCUS', 'National Focus'), ('OPENHOI_BICE_NO_FOCUS', 'No focus'), ('OPENHOI_BICE_TIER', 'Tier'),
    ('OPENHOI_BICE_DAYS', 'days'), ('OPENHOI_BICE_WAR', 'War exh.'), ('OPENHOI_BICE_ICDAYS', 'IC days'),
    ('OPENHOI_BICE_KEY', 'BICE'), ('OPENHOI_BICE_TAB', 'The BICE tab'), ('OPENHOI_BICE_INDUSTRY', 'Industry'), ('OPENHOI_BICE_PAYBACK', 'Payback of base IC'),
    ('OPENHOI_BICE_PER_DAY', '$N$ IC days a day'), ('OPENHOI_BICE_NO_DEBT', 'No debt'),
    ('OPENHOI_BICE_EFFICIENCY', 'Efficiency'), ('OPENHOI_BICE_READINESS', 'Readiness'), ('OPENHOI_BICE_TITLE', 'Black Ice'),
    ('OPENHOI_BICE_TAB_RESOURCES', 'Resources'), ('OPENHOI_BICE_TAB_TRADE', 'Trade'), ('OPENHOI_BICE_TAB_PUPPETS', 'Puppets'),
    ('OPENHOI_BICE_STRATEGIC', 'Strategic resources'), ('OPENHOI_BICE_CONVERSION', 'Conversion'),
    ('OPENHOI_BICE_SELLING', 'Selling'), ('OPENHOI_BICE_STOPPED', 'Stopped'), ('OPENHOI_BICE_BALANCE', 'Balance'),
    ('OPENHOI_BICE_SALES', 'Sells'), ('OPENHOI_BICE_BUYS', 'Buys'), ('OPENHOI_BICE_OWN', 'Run it myself'),
    ('OPENHOI_BICE_APPLY', 'Apply'), ('OPENHOI_BICE_KEEP', 'Keep in stock'), ('OPENHOI_BICE_TARGET', 'Target'),
    ('OPENHOI_BICE_PER_DAY_LABEL', 'A day'), ('OPENHOI_BICE_ENERGY', 'Energy into crude oil'),
    ('OPENHOI_BICE_CRUDE', 'Crude oil into fuel'), ('OPENHOI_BICE_OUR_TRADES', 'Our trades'),
    ('OPENHOI_BICE_MARKET', 'Global market'), ('OPENHOI_BICE_NO_TRADES', 'No strategic trades running.'),
    ('OPENHOI_BICE_EXPIRES', 'Ends in'), ('OPENHOI_BICE_SPARE', 'To spare'),
    ('OPENHOI_BICE_NO_SPARE', 'Nobody has any to spare.'), ('OPENHOI_BICE_PUPPETS', 'Puppets'),
    ('OPENHOI_BICE_NO_PUPPETS', 'We have no puppets.'), ('OPENHOI_BICE_DECISION', 'Offer the focus decision'),
    ('OPENHOI_BICE_LOADING', 'Gathering...'),
    ('OPENHOI_BICE_NEXT_TIER', 'Next tier in $DAYS$ days'), ('OPENHOI_BICE_TOP_TIER', 'Highest tier'),
    ('OPENHOI_BICE_SET_FOCUS', '§YClick to make this the national focus.§W A focus gives nothing until it has 90 days.'),
    ('OPENHOI_BICE_FOCUS_TIP', 'National focus'),
    ('OPENHOI_BICE_WAR_TIP', 'War exhaustion: $NOW$ ($MONTH$ a month)\nClick for the politics screen.'),
    ('OPENHOI_BICE_ICDAYS_TIP', 'IC days owed: $LEFT$\nPaid off at $DAILY$ a day ($SHARE$% of base IC).\nClick for the production screen.'),
    ('OPENHOI_BICE_KEY_TIP', 'BlackICE: strategic resources, trade, puppets and the mod\'s help (F9)'), ('OPENHOI_BICE_CLOSE', 'Close'),
    ('OPENHOI_BICE_TAB_HELP', 'Help'), ('OPENHOI_BICE_HELP_FOCUS', 'National focus'),
    ('OPENHOI_BICE_HELP_MINISTERS', 'Ministers and buildings'), ('OPENHOI_BICE_HELP_NOTES', 'Notes'),
    ('OPENHOI_BICE_BUILDINGS', 'Minister buildings'), ('OPENHOI_BICE_DOUBLED', 'The national focus doubles its speed.'),
    ('OPENHOI_BICE_FED_BY', 'Built faster by these ministers:'), ('OPENHOI_BICE_SHORT', 'Strategic resources short:'),
    ('OPENHOI_BICE_ENDING', 'Purchases ending within 30 days:'), ('OPENHOI_BICE_FROM', 'from'),
    ('OPENHOI_BICE_SWITCH_FROM', '§YSwitching leaves $NAME$§W (tier $TIER$, $DAYS$ days): it loses a day for every day it is not the focus.'),
    ('OPENHOI_BICE_FALLS_TO', 'It falls to tier $TIER$ in $N$ days.'),
    ('OPENHOI_BICE_LOSES_ALL', 'It loses its bonuses in $N$ days.'),
    ('OPENHOI_BICE_STARTS_FROM', 'This focus starts from its $DAYS$ days (tier $TIER$).'),
    ('OPENHOI_BICE_PUPPET', "A puppet's focus"), ('OPENHOI_BICE_PUPPET_FOCUS', 'Puppet focus'), ('OPENHOI_BICE_NO_PUPPET_FOCUS', 'None set'),
    ('OPENHOI_BICE_PUPPET_TIP', 'The production focus BlackICE has this puppet run.\nClick for the BICE screen, where its Puppets part sets it (F9).'),
    ('OPENHOI_BICE_PAYBACK_TIP', 'The share of base IC turned into IC days each day, 20% to 90%. Drag and let go to set it.'),
    ('OPENHOI_BICE_SELL_TIP', 'Whether this resource is offered for sale to other countries.'),
    ('OPENHOI_BICE_TUTORIAL', 'Tutorial'), ('OPENHOI_BICE_TOPIC', 'Topic $N$ of $OF$'),
    ('OPENHOI_BICE_TUTORIAL_TIP', "Tutorial: what BlackICE changes - ministers, buildings, resources, divisions and more"),
    # The tutorial's topics (script/openhoi/windows/bice/tutorial.lua), by their help event's id: each event's own title,
    # which its file writes in English rather than by a key.
    ('OPENHOI_BICE_TUT_61001', 'Ministers and Economy'), ('OPENHOI_BICE_TUT_61006', 'Buildings each Minister type gives'),
    ('OPENHOI_BICE_TUT_61008', 'Science Minister'), ('OPENHOI_BICE_TUT_61004', 'Buildings'),
    ('OPENHOI_BICE_TUT_50922', 'Strategic Resources Trade'), ('OPENHOI_BICE_TUT_61007', 'Energy to Oil Conversion'),
    ('OPENHOI_BICE_TUT_61000', 'Unit Training and Combat Experience'), ('OPENHOI_BICE_TUT_61005', 'Division Composition'),
    ('OPENHOI_BICE_TUT_61012', 'Variable OOB Unit limit'), ('OPENHOI_BICE_TUT_61003', 'Naval Invasions'),
    ('OPENHOI_BICE_TUT_61011', 'Port Strike Mission'), ('OPENHOI_BICE_TUT_61009', 'Air Droppable Units'),
    ('OPENHOI_BICE_TUT_61010', 'Change controller of provinces'),
    # The welcome event's (events/openhoi_welcome.txt): read by the event window, whose line breaks are a written \n.
    ('OPENHOI_WELCOME_TITLE', 'Welcome to Black ICE'),
    ('OPENHOI_WELCOME_DESC', 'Welcome to Black ICE, a reworking of Hearts of Iron III.\\n\\nNew to the mod?\\n'
     'You can find the tutorial button on the right of the top bar.\\nDon\'t expect much hand-holding.\\n\\nGood Luck.'),
    ('OPENHOI_WELCOME_OK', 'To war'),
]


TUT_VEIL = r'''shader_type canvas_item;
// What lies behind the tutorial - the map and every window on it - blurred and darkened.
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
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
	COLOR = vec4(c * 0.42, tint.a);
}
'''


def write_scene(out, kind, window, page, fname, what):
    src = esc(SCRIPT.replace('@KIND@', kind).replace('@WHAT@', what).replace('@WINDOW@', window).replace('@PAGE@', page))
    assert '\\' not in src, 'no backslashes in built-in sources'
    helpsrc = esc(SCRIPT.replace('@KIND@', 'helpview').replace('@WHAT@', "The BlackICE page's help, scrolled").replace('@WINDOW@', window).replace('@PAGE@', page))
    veil_subs = ('\n[sub_resource type="Shader" id="Shader_veil"]\ncode = "' + esc(TUT_VEIL) + '"\n\n'
                 '[sub_resource type="ShaderMaterial" id="Material_veil"]\nshader = SubResource("Shader_veil")\n') if kind == 'tutorial' else ''
    veil_nodes = ('\n[node name="veil_copy" type="BackBufferCopy" parent="."]\nshow_behind_parent = true\ncopy_mode = 2\n'
                  '\n[node name="veil" type="ColorRect" parent="."]\nlayout_mode = 0\nmouse_filter = 2\nshow_behind_parent = true\n'
                  'material = SubResource("Material_veil")\n') if kind == 'tutorial' else ''
    text = f'''[gd_scene format=3]
{veil_subs}
[sub_resource type="GDScript" id="GDScript_bice"]
script/source = "{src}"
{'' if kind not in ('window', 'tutorial') else chr(10) + '[sub_resource type=' + chr(34) + 'GDScript' + chr(34) + ' id=' + chr(34) + 'GDScript_help' + chr(34) + ']' + chr(10) + 'script/source = ' + chr(34) + helpsrc + chr(34) + chr(10)}
[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
script = SubResource("GDScript_bice")
''' + veil_nodes + ('''
[node name="Page" type="ColorRect" parent="."]
layout_mode = 0
mouse_filter = 2
show_behind_parent = true
color = Color(1, 1, 1, 1)
metadata/plate = true

[node name="''' + ('close_button' if kind == 'window' else 'close') + '''" type="Control" parent="."]
layout_mode = 0
mouse_filter = 2
metadata/openhoi_element = "bare"

[node name="HelpView" type="Control" parent="."]
visible = false
clip_contents = true
layout_mode = 0
script = SubResource("GDScript_help")
''' if kind in ('window', 'tutorial') else '')
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text)


def write_gui(root):
    lines = ['# The windows of BlackICE\'s own systems drawn as scenes (tools/openhoi/ui/make_bice_scenes.py writes this file).',
             '#',
             '# Read by OpenHOI3 alone, in its enhanced mode: the original never opens interface/openhoi/. Each window is a',
             '# native page\'s (script/openhoi/windows/bice/*.lua), drawn by its scene in interface/openhoi/scenes/bice_*.tscn.',
             '# A docked one fills the node of its screen\'s scene its page names, whatever its size here; the BlackICE',
             '# window covers the screen. OpenHOI3\'s docs/mechanics/nativepages.md, section 7.',
             '', 'guiTypes = {']
    for kind, window, _, _, _, (w, h) in SCENES:
        full = kind in ('window', 'tutorial')
        lines += ['\twindowType = {', f'\t\tname = "{window}"', '\t\tbackGround=""', '\t\tposition = { x = 0 y = 0 }',
                  f'\t\tsize = {{ x = {w} y = {h} }}', '\t\tmoveable = 0', '\t\tdontRender = ""',
                  '\t\thorizontalBorder= ""', '\t\tverticalBorder= ""', f'\t\tfullScreen = {"yes" if full else "no"}']
        if full:
            # The screen's close key, the engine's as the country screens' are: Escape shuts the screen by it.
            lines += ['\t\tguiButtonType = {', '\t\t\tname = "%s"' % ('close_button' if kind == 'window' else 'close'), '\t\t\tposition = { x = 1500 y = 117 }',
                      '\t\t\tquadTextureSprite = "GFX_bi_pol_close"', '\t\t\ttooltip = ""', '\t\t\ttooltipText =""',
                      '\t\t\tdelayedTooltipText = ""', '\t\t\tbuttonText = ""', '\t\t\tbuttonFont = "Arial12_bold_black"',
                      '\t\t\torientation = "UPPER_LEFT"', '\t\t\tshortcut = "ESCAPE"', '\t\t}']
        lines += ['\t}']
    lines += ['}', '']
    open(os.path.join(root, 'interface/openhoi/bice.gui'), 'w', encoding='cp1252', newline='\n').write('\n'.join(lines))


def write_words(root):
    path = os.path.join(root, 'localisation/openhoi/bice.csv')
    lines = ["#The words of BlackICE's own systems drawn as scenes (make_bice_scenes.py). Read by OpenHOI3 alone;;;;;;;;;;;;;x"]
    lines += ['%s;%s;;;;;;;;;;;;;x' % (k, v.replace('\n', '$BR$')) for k, v in WORDS]
    open(path, 'wb').write(('\r\n'.join(lines) + '\r\n').encode('cp1252'))
    # The tutorial's texts, laid out for reading, after the words (tutorial_texts.py).
    from tutorial_texts import write_tutorial_texts
    write_tutorial_texts(root)


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    for kind, window, page, fname, what, _ in SCENES:
        write_scene(out, kind, window, page, fname, what)
    write_gui(root)
    write_words(root)
    path = os.path.join(root, 'interface/openhoi/scenes.txt')
    raw = open(path, 'rb').read().decode('cp1252')
    nl = '\r\n' if '\r\n' in raw else '\n'
    begin = '# BEGIN bice (make_bice_scenes.py)'
    end = '# END bice'
    while begin in raw:
        start = raw.index(begin)
        stop = raw.index(end + nl, start) + len(end + nl)
        raw = raw[:start] + raw[stop:]
    lines = [begin] + ['window_scene = { window = "%s" scene = "interface/openhoi/scenes/%s" }' % (w, f)
                       for _, w, _, f, _, _ in SCENES] + [end]
    raw = raw.rstrip('\r\n') + nl + nl.join(lines) + nl
    open(path, 'wb').write(raw.encode('cp1252'))
    print('wrote', len(SCENES), 'scenes')


if __name__ == '__main__':
    main()
