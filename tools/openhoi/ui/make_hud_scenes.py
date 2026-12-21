"""The in-game interface's scenes (2026-12-19, the scene rework of the HUD): the top bar and the Wiki's key beside it.

  hud_topbar.tscn       the window 'topbar' (interface/topbar.gui): an iron rail along the top of the screen, its shadow on
                        the map; the player's flag waving slowly in a recess, the country's name in stencil and the date in
                        mono; the clock - a lamp saying PAUSED or SPEED, five bars for the speed, its two keys; the stocks
                        in sunk wells, two to a well, each with a sign drawn here in its own muted colour and its figure in
                        mono, coloured as the engine colours it; the keys at the right; and the screens' plate hung under
                        the rail, a tab for each screen with its shortcut, the open one lit from below.
  hud_topbar_wiki.tscn  the window 'openhoi_topbar' (interface/openhoi/topbar.gui): the Wiki's key, drawn as the bar's keys.

Every element the engine binds by name is hosted bare - its press, tooltip and state still the engine's - and its face
drawn by the scene from window.StateOf; the outliner's handle stays as declared, as the outliner is still its pictures.
Shaders shared with later scenes: scenes/common/hud_iron.gdshader, hud_flag.gdshader.

Usage: python make_hud_scenes.py <BlackICE checkout>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_faces import esc, node  # noqa: E402
import hud_top_layout as L  # noqa: E402

TABS = [('topbarbutton_diplo', 'F1'), ('topbarbutton_prod', 'F2'), ('topbarbutton_tech', 'F3'),
        ('topbarbutton_politics', 'F4'), ('topbarbutton_intelligence', 'F5'), ('topbarbutton_theatre', 'F6')]
KEYS = [('swm_open', 'swm'), ('topbarbutton_statistics', 'ledger'), ('topbar_menubutton', 'menu'),
        ('topbarbutton_openhoiwiki', 'wiki')]
# The stocks, two to a well: (icon, figure, sign).
WELLS = [
    [('icon_energy_small', 'energy_number', 'energy'), ('icon_metal_small', 'metal_number', 'metal')],
    [('icon_raremat_small', 'raremat_number', 'rare'), ('icon_oil_small', 'oil_number', 'oil')],
    [('icon_ic_small', 'ic_number', 'ic'), ('icon_money_small', 'money_number', 'money')],
    [('icon_supplies_small', 'supplies_number', 'supplies'), ('icon_fuel_small', 'fuel_number', 'fuel')],
    [('icon_manpower', 'manpower_number', 'manpower'), ('icon_leadership', 'leadership_number', 'leadership')],
    [('icon_diplomacy', 'diplomacy_number', 'diplomacy'), ('icon_espionage', 'espionage_number', 'espionage')],
    [('icon_dissent', 'dissent_number', 'dissent'), ('icon_national_unity', 'national_unity_number', 'unity')],
]

SCRIPT = r'''extends Control
# %(what)s, drawn by OpenHOI3 from this scene instead of %(gui)s (interface/openhoi/scenes.txt; written by
# tools/openhoi/ui/make_hud_scenes.py - change that, not this). The engine builds the elements it binds by name in the nodes
# of their names here, bare: their presses, tooltips and states stay the engine's, their faces are drawn by this script
# from how each stands (window.StateOf).

const STENCIL := 'gfx/fonts/bi_menu_foot.ttf'
const MONO := 'gfx/fonts/bi_mono.ttf'
const RED := Color(0.72, 0.09, 0.07)
const LIT := Color(0.93, 0.16, 0.12)
const REST := Color(0.745, 0.76, 0.79)
const WHITE := Color(0.95, 0.93, 0.89)
const DIM := Color(0.46, 0.47, 0.51)
const OFF := Color(0.28, 0.28, 0.31)
# The width of BlackICE's readouts on the rail, left of the keys, and of its tab after the screens' (make_bice_scenes.py).
const BICE_W := 216.0
const BICE_TAB_W := 128.0
# Each screen's tab its own hue, as BlackICE's own tabs are (olive, copper, rose, steel, violet, sand), kept faint.
const TAB_TINTS := [Color(0.56, 0.62, 0.34), Color(0.78, 0.5, 0.3), Color(0.7, 0.42, 0.46),
	Color(0.42, 0.56, 0.78), Color(0.6, 0.5, 0.8), Color(0.78, 0.72, 0.44)]
# The engine's colours in a figure, toned to the iron: good, bad, between.
const GOOD := Color(0.52, 0.78, 0.46)
const BAD := Color(0.96, 0.36, 0.28)
const MID := Color(0.93, 0.74, 0.38)
# Each stock's sign in a muted colour of its own: coal, steel, rare stones, oil, industry, gold, supplies, fuel, men,
# officers, diplomats, spies, unrest, unity.
const SIGN := {
	'energy': Color(0.86, 0.66, 0.36), 'metal': Color(0.62, 0.68, 0.76), 'rare': Color(0.58, 0.72, 0.74),
	'oil': Color(0.6, 0.56, 0.52), 'ic': Color(0.9, 0.55, 0.3), 'money': Color(0.88, 0.76, 0.42),
	'supplies': Color(0.66, 0.68, 0.46), 'fuel': Color(0.86, 0.46, 0.34), 'manpower': Color(0.7, 0.66, 0.52),
	'leadership': Color(0.86, 0.8, 0.6), 'diplomacy': Color(0.54, 0.66, 0.84), 'espionage': Color(0.5, 0.74, 0.62),
	'dissent': Color(0.9, 0.4, 0.34), 'unity': Color(0.7, 0.74, 0.86),
}

# An alert's sign by its frame, the alert's number plus one (OpenHOI3's EAlert): a pact running out, units to deploy, troops
# abroad, a revolt, a faction to invite into, a stock running out, a law to pass, research to start, industry wasted,
# research far ahead of its year, too few troops, supply short, a decision to take, mobilised in peace, the victory
# conditions, the allies' objectives.
const ALERT_SIGNS := ['hourglass', 'deploy', 'abroad', 'flame', 'invite', 'panic', 'law', 'flask', 'wasted', 'ahead',
	'lack', 'short', 'decision', 'mobilise', 'victory', 'objective']
const AMBER := Color(0.95, 0.68, 0.3)

# The map modes' keys over the minimap, the tools beside it, and the log's filters: each by name, with its sign.
const MODES := [['mapmode_1', 'terrain'], ['mapmode_14', 'terrain2'], ['mapmode_2', 'political'], ['mapmode_3', 'weather'],
	['mapmode_4', 'espionage'], ['mapmode_5', 'flame'], ['mapmode_6', 'diplomatic'], ['mapmode_7', 'region'],
	['mapmode_8', 'supplies'], ['mapmode_9', 'infra'], ['mapmode_10', 'leadership'], ['mapmode_11', 'theatre'],
	['mapmode_15', 'air'], ['mapmode_16', 'naval'], ['mapmode_12', 'ledger'], ['mapmode_13', 'rare']]
const TOOLS := [['menubar_plans_toggle', 'plans'], ['menubar_plans_open', 'planlist'], ['menubar_goals_button', 'victory'],
	['menubar_modifiers_button', 'effects'], ['button_goto', 'goto'], ['map_zoom_in', 'zoomin'], ['map_zoom_out', 'zoomout']]
const FILTERS := [['messagecat_combat', 'combat'], ['messagecat_diplomacy', 'diplomacy'], ['messagecat_units', 'unit'],
	['messagecat_provinces', 'objective'], ['messagecat_events', 'event'], ['messagecat_others', 'others']]

# The outliner's switches, each showing a section of it: land, air and naval units, their battles, the bombing of us and
# by us, the allies' objectives.
const SWITCHES := [['outliner_view_landunits', 'unit'], ['outliner_view_airunits', 'air'], ['outliner_view_navalunits', 'naval'],
	['outliner_view_landcombat', 'combat'], ['outliner_view_aircombat', 'aircombat'], ['outliner_view_navalcombat', 'navalcombat'],
	['outliner_view_bombonus', 'bombus'], ['outliner_view_bombonthem', 'bombthem'], ['outliner_view_ao', 'objective']]

const TABS := %(tabs)s
const KEYS := %(keys)s

# The top bar's two layouts (tools/openhoi/ui/hud_top_layout.py): the files lay it out to fit a screen 1280 wide, the clock
# on the screens' plate and the alerts and offers in a row under it - what the original shows at every width; at
# WIDE_MIN and more in the interface's units (every 16:9 screen at the interface's own scale) the scene moves what the
# engine laid out to the wide bar: the clock and the alerts on the rail, the stocks after the clock, the tabs wider, the
# offers beside the plate. Each name: how far its element moves from the files' place (its host moved; an alert's and
# an offer's whole scene, which draws round it).
const WIDE_MIN := %(wide_min)s
const WIDE_SHIFTS := %(wide_shifts)s
const STOCK_SHIFT := %(stock_shift)s
const ROOT_SHIFTED := ['alerticon', 'diplomessageicon_button']
const TAB_X := %(tab_x)s
const TAB_W := %(tab_w)s
const WIDE_TAB_X := %(wide_tab_x)s
const WIDE_TAB_W := %(wide_tab_w)s
const WIKI_X := %(wiki_x)s
const WIDE_WIKI_X := %(wide_wiki_x)s
var root_shift := Vector2.ZERO
var widened := -1
const WELLS := %(wells)s

var window
var stencil: FontFile
var mono: FontFile
var lift_sound: AudioStreamPlayer
var el := {}            # an element's name: the element the engine built in its host
var light := {}         # a key's or a well's light, nought to one, eased
var was_over := {}
var words := {}         # a figure's text as last drawn, and its runs of colour
var rolls := {}         # a figure's characters as they were and are, and how far it has rolled from one to the other
const URGENT_PERIOD := 0.9
const ROLL_TIME := 0.28
const ROLL_STAGGER := 0.045
const ROLL_DONE := 9.0
var runs := {}
var flag: TextureRect
var picture: TextureRect     # a button's own picture, its frame, toned into the iron
var picture_frame := -1
var flag_country := ''
var plates := {}        # a plate's name: its ColorRect, drawn as iron by hud_iron.gdshader
var pulse := 0.0
# A drawer's own coming and going: where it slides from and back to, as the window is shown and hidden.
var slide := Vector2.ZERO
var going := false
var motion: Tween
var drawer := Vector2.ZERO   # where a drawer stands in its slide, nought when fully out
# The map's camera felt as a little sway that settles, as the lobby's slabs feel it; only by the outermost scenes, the
# ones held in them (the log, the outliner's rows) going with them.
var sways := false
var sway := Vector2.ZERO
var cam_last := Vector3.ZERO
const SWAY_PX := 7.0
# And the zoom felt as depth: diving in, the plates draw apart towards the screen's edges, pulling out they close in, and
# settle again - each by how far out from the screen's middle it stands.
var depth := 0.0
# The panels tilting with it, as one plane through the screen's middle (common/hud_tilt.gdshader): the zoom pitches it -
# diving in, the top comes nearer and the foot goes away - and the camera's sway pitches and turns it after its motion.
var face: Control = self     # what the scene draws on: itself, or in its group the face under its panels
var group: CanvasGroup
var content: Control
var tilt: ShaderMaterial
const PITCH := 0.085
const PITCH_SWAY := 0.045
const YAW_SWAY := 0.06
const PUSH := 0.012
var arrival := 1.0      # an alert's light as it comes up, dying away
var urgent := false     # a diplomatic offer running out (the engine's openhoi_urgent)
var urgency := 0.0      # eased towards urgent
var throb := 0.0        # the pulse's phase

# A diplomatic offer running out, or no longer: it throbs, smoothly, a red light swelling and ebbing about it.
func openhoi_urgent(now: bool):
	urgent = now
var last_size := Vector2.ZERO
var laid := false
var last_list := Rect2()
var mode_home := {}     # a map mode's key: where the file lays it, before it is moved into its row
const MODE_W := 39.0
# The corner plate's cut is 18 along each edge from (x0, y0); the well's corner lies 6 + 5 inside it, so its cut of 12 runs
# parallel 5 inside the plate's; the first key's corner lies 10 + 8 inside, its cut of 7 clear of the well's.
const WELL_CUT := 12.0
const KEY_CUT := 7.0
# How far a plate reaches past the screen's edge, so that its sway never shows its end.
const EDGE := 16.0

func openhoi_ready(w):
	window = w
	stencil = _font(STENCIL)
	mono = _font(MONO)
	lift_sound = AudioStreamPlayer.new()
	lift_sound.stream = AudioStreamWAV.load_from_file(window.ModFile('sound/openhoi/menu_lift.wav'))
	add_child(lift_sound)
	var iron = load(window.ModFile('interface/openhoi/scenes/common/hud_iron.gdshader'))
	for child in get_children():
		if child is ColorRect and child.has_meta('plate'):
			var m := ShaderMaterial.new()
			m.shader = iron
			child.material = m
			plates[String(child.name)] = child
	picture = get_node_or_null('Picture')
	if picture != null:
		var tm := ShaderMaterial.new()
		tm.shader = load(window.ModFile('interface/openhoi/scenes/common/hud_tone.gdshader'))
		picture.material = tm
	flag = get_node_or_null('Flag')
	if flag != null:
		var fm := ShaderMaterial.new()
		fm.shader = load(window.ModFile('interface/openhoi/scenes/common/hud_flag.gdshader'))
		flag.material = fm

func _font(path: String) -> FontFile:
	var font := FontFile.new()
	font.load_dynamic_font(window.ModFile(path))
	return font

func _ready():
	for child in get_children():
		if child.has_meta('openhoi_element') and child.get_child_count() > 0:
			el[String(child.name)] = child.get_child(0)
			light[String(child.name)] = 0.0
			was_over[String(child.name)] = false
	for i in range(WELLS.size()):
		light['well%%d' %% i] = 0.0
	sways = plates.has('Rail') or plates.has('Corner') or plates.has('Outliner') or el.has('alerticon') or el.has('diplomessageicon_button') or el.has('topbarbutton_openhoiwiki')
	if el.has('outliner_list'):
		slide = Vector2(380.0, 0.0)
	elif el.has('messagelog'):
		slide = Vector2(0.0, 190.0)
	light['clock'] = 0.0
	light['alert'] = 0.0
	if lift_sound.stream != null:
		lift_sound.volume_db = -80.0
		lift_sound.play()
	if sways:
		_make_tilt()

# The outermost scenes' panels gathered in a canvas group drawn tilted: the scene's own drawing on a face under them.
func _make_tilt():
	var kids := get_children()
	group = CanvasGroup.new()
	group.name = 'Tilt'
	group.fit_margin = 64.0
	group.clear_margin = 64.0
	tilt = ShaderMaterial.new()
	tilt.shader = load(window.ModFile('interface/openhoi/scenes/common/hud_tilt.gdshader'))
	group.material = tilt
	content = Control.new()
	content.name = 'Content'
	content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	content.size = size
	face = Control.new()
	face.name = 'Face'
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.size = size
	face.draw.connect(_paint)
	add_child(group)
	group.add_child(content)
	content.add_child(face)
	for kid in kids:
		kid.reparent(content, false)

# Where the scene stands: its drawer's slide, the camera's sway against it, and the zoom's depth out from the middle.
func _swayed() -> Vector2:
	return drawer - sway * SWAY_PX + root_shift

# The interface's width in its own units: the screen's, over the interface's scale.
func _hud_width() -> float:
	var k: float = get_global_transform_with_canvas().get_scale().x
	return get_viewport_rect().size.x / maxf(k, 0.01)

# The keys' left edge, the Wiki's key with them: it is in a scene of its own (hud_topbar_wiki), at the left of the three
# in the files' layout and among them in the wide one.
func _keys_left(kr: Rect2) -> float:
	return minf(kr.position.x, last_size.x + (WIDE_WIKI_X if widened == 1 else WIKI_X))

# The wide bar or the files' (see WIDE_SHIFTS): the elements' hosts moved, the tabs moved and widened - or, narrower
# than the files' tabs fit beside BlackICE's tab, narrowed to fit - an alert's or an offer's scene moved whole.
func _widen():
	var w := _hud_width()
	var wide := w >= WIDE_MIN
	widened = 1 if wide else 0
	for n in ROOT_SHIFTED:
		if el.has(n):
			root_shift = WIDE_SHIFTS[n] if wide else Vector2.ZERO
	for n in WIDE_SHIFTS:
		if el.has(n) and not ROOT_SHIFTED.has(n):
			el[n].get_parent().position = WIDE_SHIFTS[n] if wide else Vector2.ZERO
	for well in WELLS:
		for pair in well:
			for n in [pair[0], pair[1]]:
				if el.has(n):
					el[n].get_parent().position = STOCK_SHIFT if wide else Vector2.ZERO
	if not el.has(TABS[0][0]):
		return
	var x0: float = WIDE_TAB_X if wide else TAB_X
	var tw: float = WIDE_TAB_W if wide else TAB_W
	if not wide:
		# Room up to the outliner's handle, BlackICE's tab after the six where it is docked.
		var more := BICE_TAB_W + 16.0 if find_child('BiceTab', true, false) != null else 0.0
		tw = clampf((w - 44.0 - more - 24.0 - TAB_X) / TABS.size(), 120.0, TAB_W)
	for i in range(TABS.size()):
		var n: String = TABS[i][0]
		if el.has(n):
			el[n].get_parent().position = Vector2(x0 + i * tw - (TAB_X + i * TAB_W), 0.0)
			el[n].scale = Vector2(tw / TAB_W, 1.0)

# How much nearer the plane must come, turned so, for every point of the screen to show a point of the screen: the panels
# are drawn from a copy of the screen, which holds nothing past its edges - turned without this, the edges showed the copy's
# last pixels drawn out, or nothing. The same sum the tilt shader undoes, at the screen's corners and its edges' middles.
func _cover(p: float, y: float) -> float:
	if p == 0.0 and y == 0.0:
		return 0.0
	var res := get_viewport_rect().size
	var f := res.y * 1.6
	var sy := sin(y)
	var cy := cos(y)
	var sp := sin(p)
	var cp := cos(p)
	var need := 1.0
	for c in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		var q: Vector2 = c * res * 0.5
		var x := q.x * f / (f * cy - q.x * sy)
		var yy := q.y * (f + x * sy) / f
		var y2 := yy * f / (f * cp - yy * sp)
		var x2 := x * (f + y2 * sp) / f
		need = maxf(need, maxf(absf(x2) / (res.x * 0.5), absf(y2) / (res.y * 0.5)))
	return need - 1.0 + 0.002

# A drawer shown: it slides out of the edge it lives in, by itself, the engine taking no picture of it.
func _notification(what):
	if what == NOTIFICATION_VISIBILITY_CHANGED and slide != Vector2.ZERO and not going and is_visible_in_tree():
		_come(true)

# Out of its edge: from the edge itself when it was away, or from wherever its going had got to when called back.
func _come(fresh: bool):
	if motion != null:
		motion.kill()
	going = false
	if fresh:
		drawer = slide
		modulate.a = 0.0
	position = _swayed()
	motion = create_tween().set_parallel()
	motion.tween_property(self, 'drawer', Vector2.ZERO, 0.26).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	motion.tween_property(self, 'modulate:a', 1.0, 0.12)

# A drawer hidden: the engine holds it on the screen as long as this says, and it slides back into its edge.
func openhoi_going() -> float:
	if slide == Vector2.ZERO:
		return 0.0
	going = true
	if motion != null:
		motion.kill()
	motion = create_tween().set_parallel()
	motion.tween_property(self, 'drawer', slide, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	motion.tween_property(self, 'modulate:a', 0.0, 0.12).set_delay(0.08)
	motion.chain().tween_callback(func(): going = false)
	return 0.22

func _state(nm: String) -> Dictionary:
	var e = el.get(nm)
	if e == null:
		return {}
	return window.StateOf(e)

# Where an element stands, in this scene's coordinates.
func _rect(nm: String) -> Rect2:
	var e = el.get(nm)
	if e == null or not e.is_visible_in_tree():
		return Rect2()
	var r: Rect2 = e.get_global_rect()
	var inv := get_global_transform().affine_inverse()
	return Rect2(inv * r.position, inv.basis_xform(r.size))

func _process(delta):
	if window == null or not is_visible_in_tree():
		return
	# Opened again while it slid away: the engine has brought the scene back into its shown window, so it comes out again
	# from where it had got to, rather than finishing its going inside a window that is up.
	if going and slide != Vector2.ZERO and get_parent() == window and window.visible:
		_come(false)
	var moving := false
	var size_now := get_rect().size
	var list := _rect('outliner_list')
	if list != last_list:
		last_list = list
		laid = false
	# The interface narrowed past the wide bar or widened to it (an alert's scene does not change its size with it).
	if widened != (1 if _hud_width() >= WIDE_MIN else 0):
		laid = false
	if size_now != last_size or not laid:
		last_size = size_now
		if content != null:
			content.size = size_now
			face.size = size_now
		_lay_out()
	# Keys and tabs: lit and lifted under the pointer, with the menu's quiet lift sound.
	for k in TABS + KEYS + TOOLS + [['button_speeddown', ''], ['button_speedup', ''], ['pause_bg', ''], ['closebutton', ''], ['OPENbutton', ''], ['topbar_outlinerbutton', ''], ['outliner_standard', ''], ['expand_button', ''], ['diplomessageicon_button', '']] + MODES + FILTERS + SWITCHES:
		var n: String = k[0]
		if not el.has(n):
			continue
		var s := _state(n)
		var over: bool = s.get('hovered', false) and not s.get('disabled', false) and s.get('shown', false)
		var quiet: bool = n == 'pause_bg' or n.begins_with('mapmode_') or n.begins_with('messagecat_') or n.begins_with('outliner_') or n == 'expand_button'
		if over and not was_over[n] and lift_sound.stream != null and not quiet:
			lift_sound.volume_db = window.EffectsVolumeDb() - 16.0
			lift_sound.play()
		was_over[n] = over
		moving = _ease(n, 1.0 if over else 0.0, delta) or moving
	# The wells: lit while the pointer is over one of their stocks.
	var mouse := get_local_mouse_position()
	for i in range(WELLS.size()):
		moving = _ease('well%%d' %% i, 1.0 if _well_rect(i).has_point(mouse) else 0.0, delta) or moving
	# The flag: the player's, as the engine gives it to the icon.
	if flag != null:
		var fs := _state('player_flag')
		var tag: String = fs.get('country', '')
		if tag != flag_country:
			flag_country = tag
			flag.texture = fs.get('flag')
		var fr := _rect('player_flag')
		if fr.size.x > 0.0:
			flag.position = fr.position + Vector2(3, 3)
			flag.size = fr.size - Vector2(6, 6)
		flag.visible = flag.texture != null and fr.size.x > 0.0
	if el.has('alerticon'):
		var ar := _rect('alerticon')
		_ease('alert', 1.0 if ar.grow(2.0).has_point(mouse) else 0.0, delta)
		arrival = max(0.0, arrival - delta / 1.6)
	if el.has('diplomessageicon_button'):
		_ease_at('urgency', 1.0 if urgent else 0.0, delta, 6.0)
		urgency = light['urgency']
		throb = fmod(throb + delta / URGENT_PERIOD, 1.0)
	if picture != null:
		var ps := _state('diplomessageicon_button')
		var pr := _rect('diplomessageicon_button')
		var tex = ps.get('picture')
		var frame: int = ps.get('frame', 1)
		if tex != null and frame != picture_frame:
			picture_frame = frame
			var frames: int = ps.get('frames', 1)
			var fw: float = tex.get_width() / float(max(frames, 1))
			var atlas := AtlasTexture.new()
			atlas.atlas = tex
			atlas.region = Rect2((frame - 1) * fw, 0.0, fw, tex.get_height())
			picture.texture = atlas
		if pr.size.x > 0.0:
			var t: float = light.get('diplomessageicon_button', 0.0)
			picture.position = pr.position + Vector2(4.0, 4.0 - 2.0 * t)
			picture.size = pr.size - Vector2(8.0, 8.0)
			picture.material.set_shader_parameter('lit', max(t, urgency * _pulse()))
		picture.visible = tex != null and ps.get('shown', false)
	if el.has('speed_indicator'):
		var f: int = _state('speed_indicator').get('frame', 1)
		_ease_at('running', 0.0 if (f == 1 or f > 6) else 1.0, delta, 9.0)
	if sways:
		# How fast the map's camera moves across the screen, felt as a sway against it that settles.
		var cam: Vector3 = window.MapCamera()
		var felt := Vector2.ZERO
		if cam_last != Vector3.ZERO and cam != Vector3.ZERO and delta > 0.0:
			felt = Vector2(cam.x - cam_last.x, cam.y - cam_last.y) * max(cam.z, 0.0001) / delta
		var dive := 0.0
		if cam_last.z > 0.0 and cam.z > 0.0 and delta > 0.0:
			dive = log(cam.z / cam_last.z) / delta
		cam_last = cam
		# As much as the player lets the interface sway (the options' Controls tab): nought holds it still.
		var let: float = window.InterfaceSway()
		var to := Vector2(clampf(felt.x / 2400.0, -1.0, 1.0), clampf(felt.y / 2400.0, -1.0, 1.0)) * let
		sway += (to - sway) * min(1.0, delta * 3.0)
		depth += (clampf(dive / 3.0, -1.0, 1.0) * let - depth) * min(1.0, delta * (4.0 if absf(dive) > 0.05 else 2.5))
		if tilt != null:
			var p := depth * PITCH + sway.y * PITCH_SWAY
			var y := sway.x * YAW_SWAY
			var push := maxf(depth * PUSH, _cover(p, y))
			tilt.set_shader_parameter('pitch', p)
			tilt.set_shader_parameter('yaw', y)
			tilt.set_shader_parameter('push', push)
			# For the engine, which carries what it lays beside the scene - the minimap - by the same sum.
			set_meta('openhoi_tilt', Vector3(p, y, push))
	if sways or slide != Vector2.ZERO:
		position = _swayed()
	for k in rolls:
		var roll: Dictionary = rolls[k]
		if roll['age'] < ROLL_DONE:
			roll['age'] = min(ROLL_DONE, roll['age'] + delta)
	pulse = fmod(pulse + delta, 2.4)
	face.queue_redraw()

func _ease_at(key: String, to: float, delta: float, rate: float):
	var v: float = light.get(key, to)
	light[key] = to if abs(to - v) < 0.002 else v + (to - v) * min(1.0, delta * rate)

# A block turning into an arrow pointing right as m goes from nought to one: w by h, its upper left corner at o.
func _morph(o: Vector2, w: float, h: float, m: float) -> PackedVector2Array:
	var block := [Vector2(0, 0), Vector2(w, 0), Vector2(w, h / 2.0), Vector2(w, h), Vector2(0, h), Vector2(0, h / 2.0)]
	var arrow := [Vector2(0, 0), Vector2(w * 0.5, 0), Vector2(w, h / 2.0), Vector2(w * 0.5, h), Vector2(0, h), Vector2(w * 0.5, h / 2.0)]
	var pts := PackedVector2Array()
	for i in range(6):
		pts.append(o + block[i].lerp(arrow[i], m))
	return pts

func _ease(key: String, to: float, delta: float) -> bool:
	var v: float = light[key]
	var n: float = v + (to - v) * min(1.0, delta * 11.0)
	if abs(n - to) < 0.002:
		n = to
	light[key] = n
	return n != v

func _lay_out():
	laid = true
	var w: float = last_size.x
	_widen()
	if plates.has('Rail'):
		_plate('Rail', Rect2(-EDGE, -EDGE, w + 2.0 * EDGE, 60.0 + EDGE), Vector4(0, 0, 0, 1), 24.0, 0.0, 2)
	if plates.has('TabPlate'):
		var first := _rect(TABS[0][0])
		var last := _rect(TABS[TABS.size() - 1][0])
		laid = first.size.x > 0.0
		if laid:
			# BlackICE's tab after the country screens', docked by the engine in BiceTab: the plate reaches on under it.
			var bt = find_child('BiceTab', true, false)
			var more := 0.0
			if bt != null:
				bt.position = Vector2(last.end.x + 16.0, last.position.y)
				bt.size = Vector2(BICE_TAB_W, last.size.y)
				more = BICE_TAB_W + 16.0
			# The files' layout has the clock on the plate, left of the tabs: the plate reaches under it too.
			var x0 := first.position.x - 16.0
			var foot := first.end.y
			var pr := _rect('pause_bg')
			if pr.size.x > 0.0 and pr.position.y > 40.0:
				x0 = minf(x0, pr.position.x - 8.0)
				foot = maxf(foot, pr.end.y + 2.0)
			_plate('TabPlate', Rect2(x0, 59.0, last.end.x - x0 + 24.0 + more, foot - 55.0), Vector4(1, 0, 1, 1), 16.0, 20.0, 2)
	# BlackICE's readouts and key, docked by the engine in BiceHud: on the rail just left of the keys, as small as the
	# stocks' wells.
	var bice = find_child('BiceHud', true, false)
	if bice != null:
		var keys := Rect2()
		for k in KEYS:
			var kr := _rect(k[0])
			if kr.size.x > 0.0:
				keys = kr if keys.size.x == 0.0 else keys.merge(kr)
		if keys.size.x > 0.0:
			var x := _keys_left(keys) - 6.0 - 14.0 - BICE_W
			var stocks_end := 0.0
			for i in range(WELLS.size()):
				stocks_end = maxf(stocks_end, _well_rect(i).end.x)
			if x >= stocks_end + 8.0:
				bice.position = Vector2(x, 0.0)
			else:
				# No room on the rail between the stocks and the keys: in the row under the plate, clear of the outliner's
				# drawer (346 wide and its handle 30, make_hud_outliner.py) and of eight offers from their place.
				bice.position = Vector2(maxf(w - 30.0 - 346.0 - 16.0 - BICE_W, 360.0 + 8.0 * 40.0), 106.0)
			bice.size = Vector2(BICE_W, 58.0)
	if plates.has('Corner'):
		# The map modes in two rows of eight wider keys over the minimap, where the file lays one row of narrow ones; the
		# plate flush to the screen's lower right corner, from above them to the screen's edges.
		# Where the file lays each key, found again at every laying out - the screen may have changed shape, and the keys
		# with their anchors - from where it stands less what this scene moved and widened it by.
		mode_home.clear()
		for md in MODES:
			var r := _rect(md[0])
			if r.size.x > 0.0:
				var mk: Control = el[md[0]]
				r.position -= mk.get_parent().position
				r.size.x /= maxf(mk.scale.x, 0.001)
				mode_home[md[0]] = r
		var first: Rect2 = mode_home.get('mapmode_1', Rect2())
		laid = first.size.x > 0.0
		if laid:
			for i in range(MODES.size()):
				var n: String = MODES[i][0]
				if not mode_home.has(n):
					continue
				var home: Rect2 = mode_home[n]
				var target := Vector2(first.position.x + (i %% 8) * (MODE_W + 2.0), first.position.y - 22.0 + (i / 8) * 22.0)
				var key: Control = el[n]
				key.get_parent().position = target - home.position
				key.scale = Vector2(MODE_W / home.size.x, 1.0)
			# Close about the modes' well, which is cut to follow the plate's corner (WELL_CUT, KEY_CUT); past the
			# screen's edges far enough that the plate's sway never shows them.
			var x0 := first.position.x - 10.0
			var y0 := first.position.y - 30.0
			_plate('Corner', Rect2(x0, y0, 381.0 + 10.0 + EDGE, 172.0 + 30.0 + EDGE), Vector4(1, 1, 0, 0), 16.0, 18.0, 0)
	if plates.has('Outliner'):
		# As tall as the list, which the engine sizes to its rows, and a foot under it.
		var list := _rect('outliner_list')
		var top := _rect('outliner_view_landunits')
		laid = list.size.x > 0.0 and top.size.x > 0.0
		if laid:
			_plate('Outliner', Rect2(0.0, 0.0, 346.0 + EDGE, list.end.y + 14.0), Vector4(1, 1, 0, 1), 16.0, 16.0, 3)
	if plates.has('Drawer'):
		_plate('Drawer', Rect2(0.0, 0.0, last_size.x, last_size.y + EDGE), Vector4(1, 1, 0, 0), 16.0, 16.0, 0)

# A plate of iron over that rectangle, the edges open facing the map, its shadow falling beyond them.
func _plate(n: String, iron: Rect2, open: Vector4, shadow: float, cut: float, corner: int):
	var r: ColorRect = plates[n]
	var lo := Vector2(open.x, open.y) * shadow
	var hi := Vector2(open.z, open.w) * shadow
	r.position = iron.position - lo
	r.size = iron.size + lo + hi
	r.material.set_shader_parameter('size', r.size)
	r.material.set_shader_parameter('open', open)
	r.material.set_shader_parameter('shadow', shadow)
	r.material.set_shader_parameter('cut', cut)
	r.material.set_shader_parameter('corner', float(corner))

func _well_rect(i: int) -> Rect2:
	var a := _rect(WELLS[i][0][0])
	var b := _rect(WELLS[i][1][0])
	var fa := _rect(WELLS[i][0][1])
	var fb := _rect(WELLS[i][1][1])
	if a.size.x <= 0.0 and b.size.x <= 0.0:
		return Rect2()
	var x0: float = min(a.position.x, b.position.x) - 7.0
	var x1: float = max(fa.end.x, fb.end.x) + 3.0
	return Rect2(x0, 4.0, x1 - x0, 50.0)

# A soft shadow round a rectangle, as much spread out as given, deepest at its edge.
func _soft_shadow(r: Rect2, spread: float, alpha: float):
	for i in range(5):
		var g := spread * (i + 1) / 5.0
		face.draw_rect(r.grow(g), Color(0, 0, 0, alpha / 5.0))

# A rectangle cut at 45 degrees at its upper left.
func _cut_ul(r: Rect2, cut: float) -> PackedVector2Array:
	if cut <= 0.0:
		return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	return PackedVector2Array([r.position + Vector2(0, cut), r.position + Vector2(cut, 0), Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])

func _cut(r: Rect2, cut: float) -> PackedVector2Array:
	return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), Vector2(r.end.x, r.end.y - cut),
		Vector2(r.end.x - cut, r.end.y), Vector2(r.position.x, r.end.y)])

# A well sunk into the iron: dark, its upper lip in shadow, its lower lip catching the light.
func _well(r: Rect2, t: float):
	face.draw_colored_polygon(_cut(r, 6.0), Color(0.016, 0.016, 0.02, 0.78).lerp(Color(0.06, 0.035, 0.03, 0.85), t))
	face.draw_rect(Rect2(r.position, Vector2(r.size.x, 2.0)), Color(0, 0, 0, 0.55))
	face.draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 6.0, r.end.y), Color(1, 1, 1, 0.05 + 0.05 * t), 1.0)
	if t > 0.01:
		face.draw_rect(Rect2(r.position.x, r.end.y - 2.0, 3.0 + 22.0 * t, 2.0), Color(LIT, t))

func _fit(font: Font, s: String, room: float, px: int, least: int) -> int:
	while px > least and font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > room:
		px -= 1
	return px

# A figure as the engine writes it - runs of colour each opened by a section sign and a letter - in mono, its colours
# toned to the iron.
func _runs(nm: String, text: String) -> Array:
	if words.get(nm, null) == text:
		return runs[nm]
	var out := []
	var colour := WHITE
	var parts := text.split(char(167))
	for i in range(parts.size()):
		var p: String = parts[i]
		if i > 0:
			if p.length() == 0:
				continue
			var code := p.substr(0, 1)
			p = p.substr(1)
			match code:
				'G': colour = GOOD
				'R': colour = BAD
				'Y', 'O': colour = MID
				_: colour = WHITE
		if p.length() > 0:
			out.append([p, colour])
	words[nm] = text
	runs[nm] = out
	return out

# A figure as the engine writes it, in mono, its colours toned to the iron - and when it changes, each character that
# changed rolls over like a counter's wheel: the old one out and the new one in, upwards as the figure grows and
# downwards as it falls, the rightmost first, the new ones a little lit as they land.
func _figure(nm: String, r: Rect2, px: int, t: float):
	var s := _state(nm)
	if not s.get('shown', false) or r.size.x <= 0.0:
		return
	var text: String = s.get('text', '')
	var before = words.get(nm, null)
	var parts := _runs(nm, text)
	var now := _chars(parts)
	if before != null and before != text:
		var was: Array = rolls[nm]['now'] if rolls.has(nm) else []
		rolls[nm] = {'was': was, 'now': now, 'age': 0.0, 'dir': 1.0 if _value(text) >= _value(String(before)) else -1.0}
	elif not rolls.has(nm):
		rolls[nm] = {'was': now, 'now': now, 'age': ROLL_DONE, 'dir': 1.0}
	var roll: Dictionary = rolls[nm]
	var whole := ''
	for p in parts:
		whole += p[0]
	var fsz := _fit(mono, whole, r.size.x + 6.0, px, 10)
	var x0 := r.position.x
	var y := r.position.y + 15.0
	var was: Array = roll['was']
	var count: int = max(was.size(), now.size())
	var step: float = mono.get_string_size('0', HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
	var age: float = roll['age']
	var dir: float = roll['dir']
	var drop := fsz * 0.6
	var order := 0
	for i in range(count - 1, -1, -1):
		var x := x0 + i * step
		var a: Array = was[i] if i < was.size() else ['', WHITE]
		var b: Array = now[i] if i < now.size() else ['', WHITE]
		var nc: Color = b[1]
		nc = nc.lerp(Color(1, 1, 1), 0.15 * t)
		if age >= ROLL_DONE or (a[0] == b[0] and a[1] == b[1]):
			if b[0] != '':
				face.draw_string(mono, Vector2(x, y), b[0], HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, nc)
			continue
		var k: float = clamp((age - order * ROLL_STAGGER) / ROLL_TIME, 0.0, 1.0)
		order += 1
		var e: float = 1.0 - pow(1.0 - k, 3.0)
		if a[0] != '':
			var oc: Color = a[1]
			face.draw_string(mono, Vector2(x, y - dir * e * drop), a[0], HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, Color(oc, (1.0 - e) * oc.a))
		if b[0] != '':
			var spark := nc.lerp(Color(1, 0.97, 0.9), 0.55 * (1.0 - k) * min(1.0, k * 4.0))
			face.draw_string(mono, Vector2(x, y + dir * (1.0 - e) * drop), b[0], HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, Color(spark, e))

# A figure's characters, each with its colour.
func _chars(parts: Array) -> Array:
	var out := []
	for p in parts:
		var txt: String = p[0]
		for ch in txt:
			out.append([ch, p[1]])
	return out

# What a figure says, as a number, to tell which way it moved: its first number, times a thousand or a million where it
# says k or M.
func _value(text: String) -> float:
	var digits := ''
	var started := false
	var scale := 1.0
	var plain := text
	for i in range(plain.length()):
		var ch := plain.substr(i, 1)
		if ch == char(167):
			continue
		if i > 0 and plain.substr(i - 1, 1) == char(167):
			continue
		if ch.is_valid_int() or ch == '.' or (ch == '-' and not started):
			digits += ch
			started = true
		elif started:
			if ch == 'k' or ch == 'K':
				scale = 1000.0
			elif ch == 'M':
				scale = 1000000.0
			break
	return digits.to_float() * scale

func _draw():
	if face == self:
		_paint()

# What the scene draws: on itself, or where its panels tilt, on the face in their group.
func _paint():
	if window == null:
		return
	if el.has('alerticon'):
		_alert()
		return
	if el.has('diplomessageicon_button'):
		_offer()
		return
	if el.has('mapmode_1') or el.has('OPENbutton'):
		_draw_corner()
		return
	if el.has('messagelog'):
		_draw_log()
		return
	if el.has('outliner_list'):
		_draw_outliner()
		return
	if el.has('outliner_standard') or el.has('outliner_header') or el.has('expand_button'):
		_draw_row()
		return
	# The nation: its flag in a recess (the flag drawn over it), its name and the date.
	var fr := _rect('player_flag')
	if fr.size.x > 0.0:
		face.draw_colored_polygon(_cut(fr, 8.0), Color(0.01, 0.01, 0.012, 0.9))
		face.draw_polyline(_cut(fr, 8.0) + PackedVector2Array([fr.position]), Color(1, 1, 1, 0.07), 1.0)
		face.draw_line(Vector2(fr.position.x, fr.end.y + 1.0), Vector2(fr.end.x - 8.0, fr.end.y + 1.0), Color(RED, 0.8), 1.0)
	var nr := _rect('CountryName')
	var ns := _state('CountryName')
	if nr.size.x > 0.0 and ns.get('shown', false):
		var title: String = String(ns.get('text', '')).to_upper()
		var px := _fit(stencil, title, max(nr.size.x, 200.0), 34, 18)
		face.draw_string(stencil, Vector2(nr.position.x, nr.position.y + 34.0), title, HORIZONTAL_ALIGNMENT_LEFT, -1, px, WHITE)
	var dr := _rect('DateText')
	var ds := _state('DateText')
	if dr.size.x > 0.0 and ds.get('shown', false):
		var date: String = String(ds.get('text', '')).to_upper()
		var dp := _fit(mono, date, dr.size.x, 13, 9)
		face.draw_string(mono, Vector2(dr.position.x, dr.position.y + 13.0), date, HORIZONTAL_ALIGNMENT_LEFT, -1, dp, REST)
	_draw_clock()
	# The stocks.
	var mouse := get_local_mouse_position()
	for i in range(WELLS.size()):
		var wr := _well_rect(i)
		if wr.size.x <= 0.0:
			continue
		var t: float = light['well%%d' %% i]
		_well(wr, t)
		for pair in WELLS[i]:
			_figure(pair[1], _rect(pair[1]), 15, t)
		if i > 0:
			face.draw_line(Vector2(wr.position.x - 4.0, 12.0), Vector2(wr.position.x - 4.0, 48.0), Color(1, 1, 1, 0.04), 1.0)
	# The keys at the right, in a well of their own.
	var kr := Rect2()
	for k in KEYS:
		var r := _rect(k[0])
		if r.size.x > 0.0:
			kr = r if kr.size.x == 0.0 else kr.merge(r)
	if kr.size.x > 0.0 and el.has('topbar_menubutton'):
		var kl := _keys_left(kr)
		_well(Rect2(kl - 6.0, 4.0, kr.end.x - kl + 12.0, 50.0), 0.0)
	for k in KEYS:
		_key(k[0], k[1])
	_draw_tabs()
	_draw_handle()

# A key of iron with its sign: lifting a little and lit from below under the pointer.
func _key(n: String, sign: String):
	var s := _state(n)
	var r := _rect(n)
	if not s.get('shown', false) or r.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	var lift := 2.0 * t - (1.0 if s.get('held', false) else 0.0)
	var k := Rect2(r.position.x + 2.0, r.position.y + 2.0 - lift, r.size.x - 4.0, r.size.y - 4.0)
	_soft_shadow(Rect2(k.position + Vector2(0, 1.0 + lift), k.size), 3.0 + 2.0 * t, 0.35)
	face.draw_colored_polygon(_cut(k, 7.0), Color(0.1, 0.102, 0.112, 0.97).lerp(Color(0.15, 0.105, 0.095, 0.98), t))
	face.draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.07 + 0.05 * t))
	face.draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 7.0, k.end.y), Color(LIT, 0.25 + 0.7 * t), 1.0)
	var c := (OFF if s.get('disabled', false) else REST.lerp(WHITE, t))
	_sign(sign, k.get_center(), 9.0, c)

func _draw_clock():
	var pr := _rect('pause_bg')
	var ps := _state('pause_bg')
	if pr.size.x <= 0.0 or not ps.get('shown', false):
		return
	var t: float = light.get('pause_bg', 0.0)
	_well(Rect2(pr.position.x - 6.0, pr.position.y - 6.0, pr.size.x + 12.0, 50.0), t * 0.6)
	var frame: int = _state('speed_indicator').get('frame', 1)
	var paused := frame == 1 or frame > 6
	var speed := 0 if frame == 1 else (frame - 6 if frame > 6 else frame - 1)
	var at := Vector2(pr.position.x + 4.0, pr.position.y + 14.0)
	if paused:
		var glow := 0.72 + 0.28 * cos(pulse / 2.4 * TAU)
		face.draw_string(mono, at, 'PAUSED', HORIZONTAL_ALIGNMENT_LEFT, -1, 12, LIT * Color(glow, glow, glow, 1.0))
	else:
		face.draw_string(mono, at, 'SPEED', HORIZONTAL_ALIGNMENT_LEFT, -1, 12, DIM.lerp(REST, t))
	# The speed: five blocks while paused, those up to the speed set dimly lit; as the clock runs they turn into arrows,
	# those up to the speed lit red.
	var sr := _rect('speed_indicator')
	if sr.size.x > 0.0:
		var m: float = light.get('running', 0.0)
		for i in range(5):
			var o := Vector2(sr.position.x + 3.0 + i * 12.0, sr.end.y - 9.0)
			var on := i < speed
			var colour := Color(0.17, 0.17, 0.19)
			if on:
				colour = Color(0.48, 0.16, 0.13).lerp(LIT, m)
			face.draw_colored_polygon(_morph(o, 9.0, 10.0, m), colour)
	for k in [['button_speeddown', -1.0], ['button_speedup', 1.0]]:
		var r := _rect(k[0])
		if r.size.x <= 0.0:
			continue
		var kt: float = light.get(k[0], 0.0)
		var held: bool = _state(k[0]).get('held', false)
		var box := Rect2(r.position.x - 1.0, r.position.y - 1.0 - kt + (1.0 if held else 0.0), r.size.x + 2.0, r.size.y + 2.0)
		face.draw_rect(box, Color(0.1, 0.102, 0.112).lerp(Color(0.16, 0.1, 0.09), kt))
		face.draw_rect(Rect2(box.position.x, box.end.y - 1.0, box.size.x, 1.0), Color(LIT, 0.3 + 0.6 * kt))
		var c := box.get_center()
		var col := REST.lerp(WHITE, kt)
		face.draw_line(c + Vector2(-4.5, 0), c + Vector2(4.5, 0), col, 2.0)
		if k[1] > 0.0:
			face.draw_line(c + Vector2(0, -4.5), c + Vector2(0, 4.5), col, 2.0)

# The screens' tabs on their plate: the shortcut in mono, the screen's name in stencil; the open screen's tab lit from
# below by a red lamp, the tab under the pointer lifting a little.
func _draw_tabs():
	for i in range(TABS.size()):
		var n: String = TABS[i][0]
		var s := _state(n)
		var r := _rect(n)
		if not s.get('shown', false) or r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		var chosen: bool = s.get('chosen', false)
		var lift := 2.0 * t
		var tab := Rect2(r.position.x, r.position.y + 1.0 - lift, r.size.x, r.size.y - 2.0)
		var hue: Color = TAB_TINTS[i]
		# The tab's hue: a wash from its left edge fading out by its middle, and a thin bar at that edge.
		var wa := 0.13 + 0.07 * t + (0.06 if chosen else 0.0)
		var mid := tab.position.x + tab.size.x * 0.62
		face.draw_polygon(PackedVector2Array([tab.position, Vector2(mid, tab.position.y), Vector2(mid, tab.end.y),
			Vector2(tab.position.x, tab.end.y)]), PackedColorArray([Color(hue, wa), Color(hue, 0.0), Color(hue, 0.0), Color(hue, wa)]))
		face.draw_rect(Rect2(tab.position.x, tab.position.y + 5.0, 2.0, tab.size.y - 10.0), Color(hue, 0.55 + 0.35 * t))
		if chosen or t > 0.01:
			var warm := 1.0 if chosen else t
			face.draw_colored_polygon(_cut(tab, 8.0), Color(0.15, 0.08, 0.07, 0.55 * warm))
			# The lamp under it: a glow rising from its foot.
			for g in range(6):
				var a := (0.16 if chosen else 0.08 * t) * (1.0 - g / 6.0)
				face.draw_rect(Rect2(tab.position.x + 6.0, tab.end.y - 3.0 - g * 3.0, tab.size.x - 20.0, 3.0), Color(LIT, a))
			face.draw_rect(Rect2(tab.position.x + 6.0, tab.end.y - 2.0, tab.size.x - 20.0, 2.0), Color(LIT, 1.0 if chosen else 0.6 * t))
		if i > 0:
			face.draw_line(Vector2(r.position.x - 10.0, r.position.y + 7.0), Vector2(r.position.x - 10.0, r.end.y - 7.0), Color(1, 1, 1, 0.06), 1.0)
		var label: String = String(s.get('text', '')).to_upper()
		var key: String = TABS[i][1]
		var off: bool = s.get('disabled', false)
		var kc := (Color(LIT, 0.9) if chosen else hue.darkened(0.15).lerp(hue.lightened(0.3), t))
		face.draw_string(mono, Vector2(tab.position.x + 8.0, tab.position.y + tab.size.y / 2.0 + 4.0), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, kc)
		var room := tab.size.x - 44.0
		var px := _fit(stencil, label, room, 22, 14)
		var wc := OFF if off else (WHITE if chosen else REST.lerp(WHITE, t))
		face.draw_string(stencil, Vector2(tab.position.x + 34.0, tab.position.y + tab.size.y / 2.0 + 8.0), label, HORIZONTAL_ALIGNMENT_LEFT, -1, px, wc)

# The lower right: the map modes in a row of small cells over the minimap, the chosen one lit red; the tools in a column
# beside it as keys; the log's tab at the foot while the log is shut.
func _draw_corner():
	var row := Rect2()
	for m in MODES:
		var r := _rect(m[0])
		if r.size.x > 0.0:
			row = r if row.size.x == 0.0 else row.merge(r)
	# The well and its first key cut at their upper left as the plate's corner is, parallel to it and clear of it.
	if row.size.x > 0.0:
		var well := Rect2(row.position.x - 4.0, row.position.y - 3.0, row.size.x + 8.0, row.size.y + 6.0)
		face.draw_colored_polygon(_cut_ul(well, WELL_CUT), Color(0.016, 0.016, 0.02, 0.78))
		face.draw_line(well.position + Vector2(WELL_CUT, 0), Vector2(well.end.x, well.position.y), Color(0, 0, 0, 0.55), 2.0)
		face.draw_line(Vector2(well.position.x, well.end.y), Vector2(well.end.x - 6.0, well.end.y), Color(1, 1, 1, 0.05), 1.0)
	for m in MODES:
		var n: String = m[0]
		var s := _state(n)
		var r := _rect(n)
		if not s.get('shown', false) or r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		var on: bool = s.get('frame', 1) == 2 or s.get('chosen', false)
		var cell := Rect2(r.position.x + 1.0, r.position.y, r.size.x - 2.0, r.size.y)
		var cc := KEY_CUT if n == MODES[0][0] else 0.0
		if on:
			face.draw_colored_polygon(_cut_ul(cell, cc), Color(0.2, 0.06, 0.05, 0.8))
			face.draw_rect(Rect2(r.position.x + 2.0, r.end.y - 2.0, r.size.x - 4.0, 2.0), LIT)
		elif t > 0.01:
			face.draw_colored_polygon(_cut_ul(cell, cc), Color(1, 1, 1, 0.06 * t))
		var c := (LIT.lerp(WHITE, 0.25) if on else DIM.lerp(WHITE, t))
		_sign(m[1], r.get_center() + Vector2(0, -1.0 if on else 0.0), 7.0, c)
	for k in TOOLS:
		_tool(k[0], k[1])
	var o := _rect('OPENbutton')
	var os := _state('OPENbutton')
	if os.get('shown', false) and o.size.x > 0.0:
		var t: float = light.get('OPENbutton', 0.0)
		var tab := Rect2(o.position.x, o.position.y - 2.0 * t, o.size.x, o.size.y + 2.0 * t + 4.0)
		face.draw_colored_polygon(PackedVector2Array([tab.position + Vector2(0, 8.0), tab.position + Vector2(8.0, 0), Vector2(tab.end.x, tab.position.y), tab.end, Vector2(tab.position.x, tab.end.y)]), Color(0.07, 0.072, 0.08, 0.97).lerp(Color(0.13, 0.09, 0.08, 0.98), t))
		face.draw_line(tab.position + Vector2(8.0, 0), Vector2(tab.end.x, tab.position.y), Color(RED, 0.9), 1.0)
		face.draw_line(tab.position + Vector2(0, 8.0), tab.position + Vector2(8.0, 0), Color(RED, 0.9), 1.0)
		face.draw_string(mono, Vector2(tab.position.x + 16.0, tab.position.y + 17.0), 'LOG', HORIZONTAL_ALIGNMENT_LEFT, -1, 12, REST.lerp(WHITE, t))
		_chevron(Vector2(tab.end.x - 18.0, tab.position.y + 12.0), -1.0, LIT)

func _tool(n: String, sign: String):
	var s := _state(n)
	var r := _rect(n)
	if not s.get('shown', false) or r.size.x <= 0.0:
		return
	var t: float = light.get(n, 0.0)
	var off: bool = s.get('disabled', false)
	var k := Rect2(r.position.x + 1.0, r.position.y + 1.0 - 1.5 * t, r.size.x - 2.0, r.size.y - 2.0)
	face.draw_colored_polygon(_cut(k, 5.0), Color(0.1, 0.102, 0.112, 0.97).lerp(Color(0.15, 0.105, 0.095, 0.98), t))
	face.draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.05 * t))
	face.draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 5.0, k.end.y), Color(LIT, 0.15 + 0.7 * t), 1.0)
	var c := (OFF if off else REST.lerp(WHITE, t))
	var shut: bool = n == 'menubar_plans_toggle' and s.get('frame', 1) == 2
	_sign(sign, k.get_center(), min(k.size.x, k.size.y) * 0.32, DIM if shut else c)
	if shut:
		face.draw_line(k.get_center() + Vector2(-7, 6), k.get_center() + Vector2(7, -6), LIT, 1.6)

# The log: its drawer of iron, LOG and the filters along its head - each sign lit while its messages are shown, dimmed and
# struck while they are hidden - a line under them, and the key that pushes the drawer shut.
func _draw_log():
	face.draw_string(mono, Vector2(14.0, 24.0), 'LOG', HORIZONTAL_ALIGNMENT_LEFT, -1, 12, REST)
	face.draw_rect(Rect2(14.0, 34.0, last_size.x - 28.0, 1.0), Color(1, 1, 1, 0.06))
	face.draw_rect(Rect2(14.0, 34.0, 26.0, 1.0), Color(RED, 0.9))
	for f in FILTERS:
		var n: String = f[0]
		var s := _state(n)
		var r := _rect(n)
		if not s.get('shown', false) or r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		var hidden: bool = s.get('checked', false)
		if t > 0.01:
			face.draw_rect(Rect2(r.position.x, r.position.y, r.size.x, r.size.y), Color(1, 1, 1, 0.06 * t))
		var c := (OFF if hidden else REST.lerp(WHITE, t))
		_sign(f[1], r.get_center(), min(r.size.x, r.size.y) * 0.34, c)
		if hidden:
			face.draw_line(r.get_center() + Vector2(-7, 6), r.get_center() + Vector2(7, -6), Color(LIT, 0.8), 1.4)
	var cr := _rect('closebutton')
	if cr.size.x > 0.0 and _state('closebutton').get('shown', false):
		var t: float = light.get('closebutton', 0.0)
		if t > 0.01:
			face.draw_rect(cr, Color(1, 1, 1, 0.06 * t))
		_chevron(cr.get_center() + Vector2(0, -2.0), 1.0, LIT.lerp(WHITE, t))

# The outliner: its switches along the head, each lit while its section is shown, a line under them.
func _draw_outliner():
	var first := _rect(SWITCHES[0][0])
	if first.size.x <= 0.0:
		return
	face.draw_rect(Rect2(first.position.x - 10.0, first.end.y + 6.0, 300.0, 1.0), Color(1, 1, 1, 0.06))
	face.draw_rect(Rect2(first.position.x - 10.0, first.end.y + 6.0, 26.0, 1.0), Color(RED, 0.9))
	for sw in SWITCHES:
		var n: String = sw[0]
		var s := _state(n)
		var r := _rect(n)
		if not s.get('shown', false) or r.size.x <= 0.0:
			continue
		var t: float = light.get(n, 0.0)
		var on: bool = s.get('checked', false)
		if on:
			face.draw_rect(Rect2(r.position.x + 2.0, r.end.y + 2.0, r.size.x - 4.0, 2.0), Color(LIT, 0.85))
		if t > 0.01:
			face.draw_rect(r, Color(1, 1, 1, 0.06 * t))
		var c := (REST.lerp(WHITE, t) if on else OFF.lerp(DIM, t))
		_sign(sw[1], r.get_center(), min(r.size.x, r.size.y) * 0.34, c)

# A row of the outliner: its section's title on a darker band with a red tick, or a row lighting under the pointer with
# a red mark at its open edge; the expand key of a unit with subordinates.
func _draw_row():
	var w: float = last_size.x
	var h: float = last_size.y
	if el.has('outliner_header'):
		face.draw_rect(Rect2(0, 1.0, w, h - 1.0), Color(0, 0, 0, 0.45))
		face.draw_rect(Rect2(4.0, h / 2.0 - 1.0, 12.0, 2.0), LIT)
		return
	var n := 'outliner_standard' if el.has('outliner_standard') else 'expand_button'
	var t: float = light.get(n, 0.0)
	face.draw_rect(Rect2(0, h - 1.0, w, 1.0), Color(1, 1, 1, 0.025))
	if t > 0.01:
		face.draw_rect(Rect2(0, 0, w, h), Color(0.95, 0.4, 0.25, 0.08 * t))
		face.draw_rect(Rect2(0, 0, 2.0, h), Color(LIT, t))
	if el.has('expand_button'):
		var r := _rect('expand_button')
		var s := _state('expand_button')
		# Only a unit with units under it has the key: the engine leaves it greyed on the others, which have nothing to open.
		if s.get('shown', false) and not s.get('disabled', false) and r.size.x > 0.0:
			var c := r.get_center()
			var col := REST.lerp(WHITE, t)
			face.draw_rect(Rect2(c - Vector2(5.5, 5.5), Vector2(11, 11)), Color(1, 1, 1, 0.08 + 0.08 * t), false, 1.0)
			face.draw_line(c + Vector2(-3, 0), c + Vector2(3, 0), col, 1.6)
			if s.get('frame', 1) == 1 and not s.get('checked', false):
				face.draw_line(c + Vector2(0, -3), c + Vector2(0, 3), col, 1.6)

# The outliner's handle, in the top bar: shut, a tab at the screen's edge saying OUTLINER; open, a key in the drawer's
# corner with a chevron pointing back.
func _draw_handle():
	var s := _state('topbar_outlinerbutton')
	var r := _rect('topbar_outlinerbutton')
	if not s.get('shown', false) or r.size.x <= 0.0:
		return
	var t: float = light.get('topbar_outlinerbutton', 0.0)
	if s.get('frame', 1) == 2:
		var k := Rect2(r.position.x + 2.0, r.position.y + 2.0, 26.0, 28.0)
		face.draw_colored_polygon(_cut(k, 5.0), Color(0.1, 0.102, 0.112, 0.97).lerp(Color(0.15, 0.105, 0.095, 0.98), t))
		face.draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 5.0, k.end.y), Color(LIT, 0.3 + 0.6 * t), 1.0)
		face.draw_polyline(PackedVector2Array([k.get_center() + Vector2(-2.5, -5), k.get_center() + Vector2(2.5, 0), k.get_center() + Vector2(-2.5, 5)]), LIT.lerp(WHITE, t), 2.0)
		return
	# A plate run in from past the screen's right edge, so that leant with the interface its end never shows; the words and
	# the chevron in the middle of what shows of it.
	var inv := face.get_global_transform_with_canvas().affine_inverse()
	var edge_x: float = (inv * Vector2(get_viewport_rect().size.x, r.get_center().y)).x
	var w := 32.0 + 3.0 * t
	var x0: float = minf(r.end.x, edge_x) - w
	var tab := Rect2(x0, r.position.y, maxf(edge_x + 60.0 - x0, w), r.size.y)
	# Its shadow on the map, the plate's own shape grown a pixel at a time, fainter outwards: soft, with no square end.
	for i in range(12, 0, -1):
		var g := float(i)
		var a := 0.045 * pow(1.0 - g / 13.0, 1.5)
		var sh := Rect2(tab.position + Vector2(-g - 1.0, -g + 3.0), tab.size + Vector2(g, g * 2.0))
		face.draw_colored_polygon(PackedVector2Array([sh.position + Vector2(0, 7.0 + g * 0.4), sh.position + Vector2(7.0 + g * 0.4, 0),
			Vector2(sh.end.x, sh.position.y), sh.end, Vector2(sh.position.x + 7.0 + g * 0.4, sh.end.y),
			Vector2(sh.position.x, sh.end.y - 7.0 - g * 0.4)]), Color(0, 0, 0, a))
	face.draw_colored_polygon(PackedVector2Array([tab.position + Vector2(0, 7), tab.position + Vector2(7, 0), Vector2(tab.end.x, tab.position.y), tab.end, Vector2(tab.position.x + 7.0, tab.end.y), Vector2(tab.position.x, tab.end.y - 7.0)]), Color(0.07, 0.072, 0.08, 0.97).lerp(Color(0.13, 0.09, 0.08, 0.98), t))
	face.draw_polyline(PackedVector2Array([Vector2(tab.end.x, tab.position.y), tab.position + Vector2(7, 0), tab.position + Vector2(0, 7), Vector2(tab.position.x, tab.end.y - 7.0), Vector2(tab.position.x + 7.0, tab.end.y), tab.end]), Color(1, 1, 1, 0.09 + 0.08 * t), 1.0)
	face.draw_line(Vector2(tab.position.x + 3.0, tab.position.y + 10.0), Vector2(tab.position.x + 3.0, tab.end.y - 10.0), Color(RED, 0.9), 2.0)
	var cx := x0 + w * 0.5 + 1.5
	face.draw_polyline(PackedVector2Array([Vector2(cx + 2.5, tab.position.y + 11.0), Vector2(cx - 2.5, tab.position.y + 16.0), Vector2(cx + 2.5, tab.position.y + 21.0)]), LIT.lerp(WHITE, t), 2.0)
	# Turned a quarter, the words run down with their tops to the right: their baseline half their height left of the middle.
	face.draw_set_transform(Vector2(cx - 4.5, tab.position.y + 31.0), PI / 2.0, Vector2.ONE)
	face.draw_string(mono, Vector2.ZERO, 'OUTLINER', HORIZONTAL_ALIGNMENT_LEFT, -1, 12, REST.lerp(WHITE, t))
	face.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

# A chevron, pointing down (1) or up (-1).
func _chevron(c: Vector2, pointing: float, col: Color):
	face.draw_polyline(PackedVector2Array([c + Vector2(-5.0, -2.5 * pointing), c + Vector2(0, 2.5 * pointing), c + Vector2(5.0, -2.5 * pointing)]), col, 2.0)

# An alert: a small key of iron with the alert's sign in amber over a warm lamp, lit as it comes up and lifting under the
# pointer.
func _alert():
	var s := _state('alerticon')
	var r := _rect('alerticon')
	if not s.get('shown', false) or r.size.x <= 0.0:
		return
	var t: float = light.get('alert', 0.0)
	var glow: float = max(t, arrival * arrival)
	var k := Rect2(r.position.x + 1.0, r.position.y + 1.0 - 2.0 * t, r.size.x - 2.0, r.size.y - 2.0)
	face.draw_colored_polygon(_cut(Rect2(k.position + Vector2(0, 2.0 + 2.0 * t), k.size), 6.0), Color(0, 0, 0, 0.45))
	face.draw_colored_polygon(_cut(k, 6.0), Color(0.085, 0.086, 0.095, 0.97).lerp(Color(0.17, 0.11, 0.07, 0.98), glow))
	face.draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.06 * glow))
	for g in range(5):
		face.draw_rect(Rect2(k.position.x + 3.0, k.end.y - 2.0 - g * 2.0, k.size.x - 9.0, 2.0), Color(AMBER, (0.05 + 0.12 * glow) * (1.0 - g / 5.0)))
	face.draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 6.0, k.end.y), Color(AMBER, 0.45 + 0.5 * glow), 1.0)
	var frame: int = s.get('frame', 1)
	var kind: String = ALERT_SIGNS[clamp(frame - 1, 0, ALERT_SIGNS.size() - 1)]
	_sign(kind, k.get_center(), min(k.size.x, k.size.y) * 0.3, AMBER.lerp(WHITE, 0.35 * glow))

# A diplomatic offer: a key of iron under the offer's own sign, toned into the iron, over a red lamp - an offer waits on
# the player - lifting under the pointer; the offering country's flag hangs under it, as the engine writes it.
func _offer():
	var s := _state('diplomessageicon_button')
	var r := _rect('diplomessageicon_button')
	if not s.get('shown', false) or r.size.x <= 0.0:
		return
	var t: float = light.get('diplomessageicon_button', 0.0)
	var p := urgency * _pulse()
	var glow: float = max(max(t, arrival * arrival), p)
	var k := Rect2(r.position.x + 1.0, r.position.y + 1.0 - 2.0 * t, r.size.x - 2.0, r.size.y - 2.0)
	# Running out: a red light swelling about the key and ebbing, smoothly.
	if p > 0.01:
		for g in range(7):
			face.draw_rect(k.grow(1.0 + g * 1.5), Color(LIT, 0.2 * p * (1.0 - g / 7.0)), false, 1.6)
		face.draw_rect(k.grow(0.5), Color(LIT, 0.75 * p), false, 1.0)
	_soft_shadow(Rect2(k.position + Vector2(0, 1.0 + 2.0 * t), k.size), 3.0 + 2.0 * t, 0.4)
	face.draw_colored_polygon(_cut(k, 7.0), Color(0.085, 0.086, 0.095, 0.97).lerp(Color(0.16, 0.08, 0.07, 0.98), glow))
	face.draw_rect(Rect2(k.position, Vector2(k.size.x, 1.0)), Color(1, 1, 1, 0.06 + 0.06 * glow))
	for g in range(5):
		face.draw_rect(Rect2(k.position.x + 3.0, k.end.y - 2.0 - g * 2.0, k.size.x - 10.0, 2.0), Color(LIT, (0.05 + 0.12 * glow) * (1.0 - g / 5.0)))
	face.draw_line(Vector2(k.position.x, k.end.y), Vector2(k.end.x - 7.0, k.end.y), Color(LIT, 0.45 + 0.5 * glow), 1.0)

# The urgent pulse, nought to one: a smooth swell and ebb, quick to rise and slower to fall.
func _pulse() -> float:
	var x := sin(throb * TAU) * 0.5 + 0.5
	return x * x * (3.0 - 2.0 * x)

# A small mark on a sign's upper right corner: a minus, a plus, an arrow up, a cross or a bang, in a red disc.
func _badge(c: Vector2, r: float, mark: String):
	var b := c + Vector2(0.75 * r, -0.7 * r)
	var br := 0.48 * r
	face.draw_circle(b, br + 1.0, Color(0.03, 0.03, 0.035))
	face.draw_circle(b, br, Color(0.82, 0.18, 0.13))
	var w := Color(0.97, 0.94, 0.9)
	match mark:
		'-':
			face.draw_line(b + Vector2(-0.5 * br, 0), b + Vector2(0.5 * br, 0), w, 1.6)
		'+':
			face.draw_line(b + Vector2(-0.5 * br, 0), b + Vector2(0.5 * br, 0), w, 1.6)
			face.draw_line(b + Vector2(0, -0.5 * br), b + Vector2(0, 0.5 * br), w, 1.6)
		'up':
			face.draw_polyline(PackedVector2Array([b + Vector2(-0.5 * br, 0.2 * br), b + Vector2(0, -0.45 * br), b + Vector2(0.5 * br, 0.2 * br)]), w, 1.6)
		'x':
			face.draw_line(b + Vector2(-0.42 * br, -0.42 * br), b + Vector2(0.42 * br, 0.42 * br), w, 1.6)
			face.draw_line(b + Vector2(0.42 * br, -0.42 * br), b + Vector2(-0.42 * br, 0.42 * br), w, 1.6)
		'!':
			face.draw_line(b + Vector2(0, -0.55 * br), b + Vector2(0, 0.15 * br), w, 1.6)
			face.draw_rect(Rect2(b + Vector2(-0.8, 0.35 * br), Vector2(1.6, 1.6)), w)

# The signs, drawn here: solid, about 2 r across, at c.
func _sign(kind: String, c: Vector2, r: float, col: Color):
	match kind:
		'energy':   # coal: a lump, faceted
			var pts := PackedVector2Array([c + Vector2(-r, 0.2 * r), c + Vector2(-0.5 * r, -0.7 * r), c + Vector2(0.3 * r, -0.85 * r), c + Vector2(r, -0.1 * r), c + Vector2(0.7 * r, 0.75 * r), c + Vector2(-0.4 * r, 0.85 * r)])
			face.draw_colored_polygon(pts, col)
			face.draw_line(c + Vector2(-0.5 * r, -0.7 * r), c + Vector2(0.1 * r, 0.1 * r), Color(0, 0, 0, 0.45), 1.5)
			face.draw_line(c + Vector2(0.1 * r, 0.1 * r), c + Vector2(r, -0.1 * r), Color(0, 0, 0, 0.45), 1.5)
		'metal':    # an ingot
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0.6 * r), c + Vector2(-0.6 * r, -0.3 * r), c + Vector2(0.6 * r, -0.3 * r), c + Vector2(r, 0.6 * r)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.6 * r, -0.3 * r), c + Vector2(-0.35 * r, -0.75 * r), c + Vector2(0.35 * r, -0.75 * r), c + Vector2(0.6 * r, -0.3 * r)]), col.lightened(0.25))
		'rare':     # a cut stone
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, -0.25 * r), c + Vector2(-0.5 * r, -0.8 * r), c + Vector2(0.5 * r, -0.8 * r), c + Vector2(r, -0.25 * r), c + Vector2(0, 0.95 * r)]), col)
			face.draw_line(c + Vector2(-r, -0.25 * r), c + Vector2(r, -0.25 * r), Color(0, 0, 0, 0.45), 1.2)
			face.draw_line(c + Vector2(-0.3 * r, -0.25 * r), c + Vector2(0, 0.95 * r), Color(0, 0, 0, 0.3), 1.0)
			face.draw_line(c + Vector2(0.3 * r, -0.25 * r), c + Vector2(0, 0.95 * r), Color(0, 0, 0, 0.3), 1.0)
		'oil':      # a drop
			face.draw_circle(c + Vector2(0, 0.3 * r), 0.62 * r, col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(0.6 * r, 0.15 * r), c + Vector2(-0.6 * r, 0.15 * r)]), col)
			face.draw_circle(c + Vector2(-0.22 * r, 0.25 * r), 0.16 * r, Color(1, 1, 1, 0.35))
		'ic':       # a works: saw-tooth roofs and a chimney
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0.85 * r), c + Vector2(-r, -0.1 * r), c + Vector2(-0.35 * r, -0.55 * r), c + Vector2(-0.35 * r, -0.1 * r), c + Vector2(0.25 * r, -0.55 * r), c + Vector2(0.25 * r, -0.1 * r), c + Vector2(0.55 * r, -0.1 * r), c + Vector2(0.55 * r, -r), c + Vector2(0.9 * r, -r), c + Vector2(0.9 * r, 0.85 * r)]), col)
		'money':    # a coin
			face.draw_circle(c, 0.88 * r, col)
			face.draw_arc(c, 0.6 * r, 0.0, TAU, 20, Color(0, 0, 0, 0.4), 1.2)
			face.draw_line(c + Vector2(0, -0.35 * r), c + Vector2(0, 0.35 * r), Color(0, 0, 0, 0.5), 1.6)
		'supplies': # a crate, braced
			var b := Rect2(c - Vector2(0.85 * r, 0.75 * r), Vector2(1.7 * r, 1.5 * r))
			face.draw_rect(b, col)
			face.draw_rect(b.grow(-1.5), Color(0, 0, 0, 0.35), false, 1.2)
			face.draw_line(b.position + Vector2(1.5, 1.5), b.end - Vector2(1.5, 1.5), Color(0, 0, 0, 0.4), 1.4)
		'fuel':     # a jerrycan
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.7 * r, -0.55 * r), c + Vector2(-0.35 * r, -r), c + Vector2(0.75 * r, -r), c + Vector2(0.75 * r, r), c + Vector2(-0.7 * r, r)]), col)
			face.draw_line(c + Vector2(-0.35 * r, -0.2 * r), c + Vector2(0.45 * r, 0.7 * r), Color(0, 0, 0, 0.4), 1.4)
			face.draw_line(c + Vector2(0.45 * r, -0.2 * r), c + Vector2(-0.35 * r, 0.7 * r), Color(0, 0, 0, 0.4), 1.4)
		'manpower': # a helmet
			face.draw_colored_polygon(_arc_poly(c + Vector2(0, 0.25 * r), 0.8 * r, PI, TAU), col)
			face.draw_rect(Rect2(c + Vector2(-r, 0.2 * r), Vector2(2.0 * r, 0.28 * r)), col)
			face.draw_rect(Rect2(c + Vector2(-0.3 * r, 0.55 * r), Vector2(0.6 * r, 0.35 * r)), col.darkened(0.2))
		'leadership': # an officer's star
			face.draw_colored_polygon(_star(c, r, 0.42 * r), col)
		'diplomacy': # a sealed letter
			var d := Rect2(c - Vector2(0.75 * r, 0.9 * r), Vector2(1.5 * r, 1.6 * r))
			face.draw_rect(d, col)
			face.draw_line(d.position + Vector2(3.0, 4.0), Vector2(d.end.x - 3.0, d.position.y + 4.0), Color(0, 0, 0, 0.35), 1.0)
			face.draw_line(d.position + Vector2(3.0, 7.0), Vector2(d.end.x - 5.0, d.position.y + 7.0), Color(0, 0, 0, 0.35), 1.0)
			face.draw_circle(Vector2(d.end.x - 1.5, d.end.y - 1.5), 0.36 * r, Color(0.72, 0.16, 0.12))
		'espionage': # an eye
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0), c + Vector2(-0.5 * r, -0.55 * r), c + Vector2(0.5 * r, -0.55 * r), c + Vector2(r, 0), c + Vector2(0.5 * r, 0.55 * r), c + Vector2(-0.5 * r, 0.55 * r)]), col)
			face.draw_circle(c, 0.38 * r, Color(0.02, 0.02, 0.025))
			face.draw_circle(c + Vector2(-0.1 * r, -0.1 * r), 0.1 * r, col)
		'dissent':  # a warning: a triangle with its mark
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r, 0.85 * r), c + Vector2(-r, 0.85 * r)]), col)
			face.draw_line(c + Vector2(0, -0.35 * r), c + Vector2(0, 0.3 * r), Color(0.02, 0.02, 0.025), 2.0)
			face.draw_rect(Rect2(c + Vector2(-1.0, 0.48 * r), Vector2(2.0, 2.0)), Color(0.02, 0.02, 0.025))
		'unity':    # a shield
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.8 * r, -0.85 * r), c + Vector2(0.8 * r, -0.85 * r), c + Vector2(0.8 * r, 0.1 * r), c + Vector2(0, r), c + Vector2(-0.8 * r, 0.1 * r)]), col)
			face.draw_line(c + Vector2(0, -0.6 * r), c + Vector2(0, 0.65 * r), Color(0, 0, 0, 0.4), 1.4)
		'swm':      # a target: the strategic warfare map
			face.draw_arc(c, 0.85 * r, 0.0, TAU, 24, col, 2.0)
			face.draw_arc(c, 0.38 * r, 0.0, TAU, 16, col, 2.0)
			for v in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
				face.draw_line(c + v * 0.55 * r, c + v * 1.2 * r, col, 2.0)
		'ledger':   # bars: the ledger
			for i in range(3):
				var h := (0.8 + 0.45 * i) * r
				face.draw_rect(Rect2(c.x - 0.95 * r + i * 0.7 * r, c.y + r - h, 0.5 * r, h), col)
			face.draw_line(c + Vector2(-1.1 * r, r + 1.0), c + Vector2(1.1 * r, r + 1.0), col, 1.5)
		'menu':     # three bars: the menu
			for i in range(3):
				face.draw_rect(Rect2(c.x - r, c.y - 0.75 * r + i * 0.65 * r, 2.0 * r, 0.32 * r), col)
		'hourglass':
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.7 * r, -r), c + Vector2(0.7 * r, -r), c + Vector2(0.08 * r, 0), c + Vector2(0.7 * r, r), c + Vector2(-0.7 * r, r), c + Vector2(-0.08 * r, 0)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.4 * r, -0.72 * r), c + Vector2(0.4 * r, -0.72 * r), c + Vector2(0, -0.2 * r)]), Color(0.03, 0.03, 0.035))
		'deploy':   # a unit's counter, with an arrow up
			_counter(c + Vector2(-0.1 * r, 0.1 * r), r * 0.85, col)
			_badge(c, r, 'up')
		'abroad':   # a counter over a frontier
			face.draw_line(c + Vector2(-r, 0.85 * r), c + Vector2(r, -0.15 * r), col, 2.0)
			_counter(c + Vector2(-0.15 * r, -0.1 * r), r * 0.75, col)
		'flame':    # a revolt: a torch's flame
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(0.55 * r, -0.1 * r), c + Vector2(0.62 * r, 0.45 * r), c + Vector2(0.3 * r, 0.9 * r), c + Vector2(-0.3 * r, 0.9 * r), c + Vector2(-0.62 * r, 0.45 * r), c + Vector2(-0.4 * r, -0.2 * r), c + Vector2(-0.1 * r, 0.05 * r)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, 0.05 * r), c + Vector2(0.28 * r, 0.5 * r), c + Vector2(0, 0.85 * r), c + Vector2(-0.28 * r, 0.5 * r)]), Color(0.03, 0.03, 0.035, 0.7))
		'invite':   # a faction's shield, with a plus
			_sign('unity', c + Vector2(-0.12 * r, 0.05 * r), r * 0.85, col)
			_badge(c, r, '+')
		'panic':    # a stock running out: a drop, with a bang
			_sign('oil', c + Vector2(-0.12 * r, 0.08 * r), r * 0.85, col)
			_badge(c, r, '!')
		'law':      # a law: a page with its section sign's lines and a seal
			_sign('diplomacy', c, r * 0.9, col)
		'flask':    # research: a flask
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.22 * r, -r), c + Vector2(0.22 * r, -r), c + Vector2(0.22 * r, -0.3 * r), c + Vector2(0.85 * r, 0.85 * r), c + Vector2(-0.85 * r, 0.85 * r), c + Vector2(-0.22 * r, -0.3 * r)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.55 * r, 0.3 * r), c + Vector2(0.55 * r, 0.3 * r), c + Vector2(0.72 * r, 0.72 * r), c + Vector2(-0.72 * r, 0.72 * r)]), Color(0.03, 0.03, 0.035, 0.55))
		'wasted':   # industry wasted
			_sign('ic', c + Vector2(-0.12 * r, 0.08 * r), r * 0.85, col)
			_badge(c, r, 'x')
		'ahead':    # research far ahead of its year
			_sign('flask', c + Vector2(-0.12 * r, 0.08 * r), r * 0.85, col)
			_badge(c, r, '!')
		'lack':     # too few troops
			_sign('manpower', c + Vector2(-0.12 * r, 0.12 * r), r * 0.85, col)
			_badge(c, r, '-')
		'short':    # supply short
			_sign('supplies', c + Vector2(-0.12 * r, 0.08 * r), r * 0.85, col)
			_badge(c, r, 'x')
		'decision': # a decision: a seal's tick
			face.draw_arc(c, 0.9 * r, 0.0, TAU, 24, col, 2.0)
			face.draw_polyline(PackedVector2Array([c + Vector2(-0.45 * r, 0.02 * r), c + Vector2(-0.1 * r, 0.4 * r), c + Vector2(0.5 * r, -0.38 * r)]), col, 2.4)
		'mobilise': # mobilised in peace
			_sign('manpower', c + Vector2(-0.12 * r, 0.12 * r), r * 0.85, col)
			_badge(c, r, 'up')
		'victory':  # the victory conditions: a laurel's star
			face.draw_arc(c, 0.92 * r, PI * 0.15, PI * 0.85, 12, col, 2.0)
			face.draw_arc(c, 0.92 * r, PI * 1.15, PI * 1.85, 12, col, 2.0)
			face.draw_colored_polygon(_star(c, 0.62 * r, 0.26 * r), col)
		'objective': # the allies' objectives: a pennant on a staff
			face.draw_line(c + Vector2(-0.55 * r, -r), c + Vector2(-0.55 * r, r), col, 2.0)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.5 * r, -r), c + Vector2(0.85 * r, -0.62 * r), c + Vector2(-0.5 * r, -0.2 * r)]), col)
		'terrain':  # mountains
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0.8 * r), c + Vector2(-0.3 * r, -0.6 * r), c + Vector2(0.05 * r, 0.05 * r), c + Vector2(0.4 * r, -0.3 * r), c + Vector2(r, 0.8 * r)]), col)
		'terrain2': # mountains and a fir
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0.8 * r), c + Vector2(-0.35 * r, -0.5 * r), c + Vector2(0.3 * r, 0.8 * r)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0.55 * r, -0.9 * r), c + Vector2(r, 0.5 * r), c + Vector2(0.1 * r, 0.5 * r)]), col)
			face.draw_line(c + Vector2(0.55 * r, 0.4 * r), c + Vector2(0.55 * r, 0.85 * r), col, 1.5)
		'political': # a flag on its staff
			face.draw_line(c + Vector2(-0.7 * r, -r), c + Vector2(-0.7 * r, r), col, 1.5)
			face.draw_rect(Rect2(c + Vector2(-0.6 * r, -r), Vector2(1.6 * r, 1.1 * r)), col)
		'weather':  # a cloud
			face.draw_circle(c + Vector2(-0.35 * r, 0.15 * r), 0.48 * r, col)
			face.draw_circle(c + Vector2(0.2 * r, -0.12 * r), 0.6 * r, col)
			face.draw_rect(Rect2(c + Vector2(-0.8 * r, 0.15 * r), Vector2(1.6 * r, 0.48 * r)), col)
		'diplomatic': # two rings, joined
			face.draw_arc(c + Vector2(-0.35 * r, 0), 0.55 * r, 0.0, TAU, 16, col, 1.6)
			face.draw_arc(c + Vector2(0.35 * r, 0), 0.55 * r, 0.0, TAU, 16, col, 1.6)
		'region':   # regions: a grid of four
			for i in range(4):
				face.draw_rect(Rect2(c + Vector2(-0.9 * r + (i %% 2) * 0.95 * r, -0.9 * r + (i / 2) * 0.95 * r), Vector2(0.82 * r, 0.82 * r)), col)
		'infra':    # a railway: two rails and their sleepers
			face.draw_line(c + Vector2(-0.45 * r, -r), c + Vector2(-0.45 * r, r), col, 1.4)
			face.draw_line(c + Vector2(0.45 * r, -r), c + Vector2(0.45 * r, r), col, 1.4)
			for i in range(4):
				face.draw_line(c + Vector2(-0.8 * r, -0.75 * r + i * 0.5 * r), c + Vector2(0.8 * r, -0.75 * r + i * 0.5 * r), col, 1.2)
		'theatre':  # a compass rose
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(0.25 * r, 0), c + Vector2(0, r), c + Vector2(-0.25 * r, 0)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0), c + Vector2(0, -0.25 * r), c + Vector2(r, 0), c + Vector2(0, 0.25 * r)]), col)
		'air':      # an aeroplane, seen from above
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(0.15 * r, -0.15 * r), c + Vector2(r, 0.05 * r), c + Vector2(r, 0.3 * r), c + Vector2(0.15 * r, 0.2 * r), c + Vector2(0.12 * r, 0.65 * r), c + Vector2(0.4 * r, 0.9 * r), c + Vector2(-0.4 * r, 0.9 * r), c + Vector2(-0.12 * r, 0.65 * r), c + Vector2(-0.15 * r, 0.2 * r), c + Vector2(-r, 0.3 * r), c + Vector2(-r, 0.05 * r), c + Vector2(-0.15 * r, -0.15 * r)]), col)
		'naval':    # a warship, side on
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0.15 * r), c + Vector2(r, 0.15 * r), c + Vector2(0.75 * r, 0.65 * r), c + Vector2(-0.8 * r, 0.65 * r)]), col)
			face.draw_rect(Rect2(c + Vector2(-0.35 * r, -0.3 * r), Vector2(0.7 * r, 0.45 * r)), col)
			face.draw_rect(Rect2(c + Vector2(-0.05 * r, -0.85 * r), Vector2(0.18 * r, 0.6 * r)), col)
		'plans':    # a battle plan's arrow
			face.draw_polyline(PackedVector2Array([c + Vector2(-r, 0.7 * r), c + Vector2(-0.2 * r, 0.1 * r), c + Vector2(0.5 * r, -0.35 * r)]), col, 2.2)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(r, -0.75 * r), c + Vector2(0.15 * r, -0.65 * r), c + Vector2(0.7 * r, 0.05 * r)]), col)
		'planlist': # the plans' list
			for i in range(3):
				face.draw_rect(Rect2(c + Vector2(-r, -0.75 * r + i * 0.65 * r), Vector2(0.3 * r, 0.3 * r)), col)
				face.draw_rect(Rect2(c + Vector2(-0.5 * r, -0.72 * r + i * 0.65 * r), Vector2(1.5 * r, 0.24 * r)), col)
		'effects':  # strategic effects: three sliders
			for i in range(3):
				var y := c.y - 0.7 * r + i * 0.7 * r
				face.draw_line(Vector2(c.x - r, y), Vector2(c.x + r, y), col, 1.4)
				face.draw_rect(Rect2(c.x - 0.7 * r + [0.9, 0.2, 1.2][i] * r - 0.18 * r, y - 0.3 * r, 0.36 * r, 0.6 * r), col)
		'goto':     # a lens: go to a province
			face.draw_arc(c + Vector2(-0.2 * r, -0.2 * r), 0.58 * r, 0.0, TAU, 18, col, 2.0)
			face.draw_line(c + Vector2(0.22 * r, 0.22 * r), c + Vector2(0.9 * r, 0.9 * r), col, 2.6)
		'zoomin':
			face.draw_line(c + Vector2(-0.7 * r, 0), c + Vector2(0.7 * r, 0), col, 2.0)
			face.draw_line(c + Vector2(0, -0.7 * r), c + Vector2(0, 0.7 * r), col, 2.0)
		'zoomout':
			face.draw_line(c + Vector2(-0.7 * r, 0), c + Vector2(0.7 * r, 0), col, 2.0)
		'combat':   # crossed swords
			face.draw_line(c + Vector2(-0.85 * r, -0.85 * r), c + Vector2(0.85 * r, 0.85 * r), col, 2.0)
			face.draw_line(c + Vector2(0.85 * r, -0.85 * r), c + Vector2(-0.85 * r, 0.85 * r), col, 2.0)
			face.draw_line(c + Vector2(-0.75 * r, 0.25 * r), c + Vector2(-0.25 * r, 0.75 * r), col, 2.0)
			face.draw_line(c + Vector2(0.75 * r, 0.25 * r), c + Vector2(0.25 * r, 0.75 * r), col, 2.0)
		'unit':     # a unit's counter
			_counter(c, 0.9 * r, col)
		'event':    # an event: a page with a bang
			face.draw_rect(Rect2(c - Vector2(0.7 * r, 0.9 * r), Vector2(1.4 * r, 1.8 * r)), col)
			face.draw_line(c + Vector2(0, -0.55 * r), c + Vector2(0, 0.25 * r), Color(0.03, 0.03, 0.035), 1.8)
			face.draw_rect(Rect2(c + Vector2(-1.0, 0.45 * r), Vector2(2.0, 2.0)), Color(0.03, 0.03, 0.035))
		'others':   # the rest: three dots
			for i in range(3):
				face.draw_circle(c + Vector2((i - 1) * 0.7 * r, 0), 0.22 * r, col)
		'aircombat': # air battles
			_sign('air', c + Vector2(-0.15 * r, 0.12 * r), 0.8 * r, col)
			_badge(c, r, 'x')
		'navalcombat': # sea battles
			_sign('naval', c + Vector2(-0.15 * r, 0.15 * r), 0.85 * r, col)
			_badge(c, r, 'x')
		'bombus', 'bombthem': # bombs falling: on us, a bomb over a roof; by us, a bomb under a wing
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -0.95 * r), c + Vector2(0.35 * r, -0.55 * r), c + Vector2(0.35 * r, 0.2 * r), c + Vector2(0, 0.55 * r), c + Vector2(-0.35 * r, 0.2 * r), c + Vector2(-0.35 * r, -0.55 * r)]), col)
			if kind == 'bombus':
				face.draw_polyline(PackedVector2Array([c + Vector2(-r, r), c + Vector2(-0.6 * r, 0.7 * r), c + Vector2(0.6 * r, 0.7 * r), c + Vector2(r, r)]), col, 1.5)
			else:
				face.draw_line(c + Vector2(-r, -0.95 * r), c + Vector2(r, -0.95 * r), col, 1.8)
		'wiki':     # an open book: the Wiki
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(-1.05 * r, -0.65 * r), c + Vector2(-0.1 * r, -0.4 * r), c + Vector2(-0.1 * r, 0.85 * r), c + Vector2(-1.05 * r, 0.6 * r)]), col)
			face.draw_colored_polygon(PackedVector2Array([c + Vector2(1.05 * r, -0.65 * r), c + Vector2(0.1 * r, -0.4 * r), c + Vector2(0.1 * r, 0.85 * r), c + Vector2(1.05 * r, 0.6 * r)]), col)

# A unit's counter: a box with the infantry's cross.
func _counter(c: Vector2, r: float, col: Color):
	var b := Rect2(c - Vector2(r, 0.68 * r), Vector2(2.0 * r, 1.36 * r))
	face.draw_rect(b, col, false, 2.0)
	face.draw_line(b.position, b.end, col, 1.6)
	face.draw_line(Vector2(b.position.x, b.end.y), Vector2(b.end.x, b.position.y), col, 1.6)

func _arc_poly(c: Vector2, r: float, a0: float, a1: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in range(13):
		var a := a0 + (a1 - a0) * i / 12.0
		pts.append(c + Vector2(cos(a), sin(a)) * r)
	return pts

func _star(c: Vector2, r: float, inner: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in range(10):
		var a := -PI / 2.0 + i * PI / 5.0
		var d := r if i %% 2 == 0 else inner
		pts.append(c + Vector2(cos(a), sin(a)) * d)
	return pts
'''


TIP_SCRIPT = r'''extends Control
# The tooltip's back, drawn by OpenHOI3 from this scene behind the text instead of the box's picture (interface/openhoi/
# scenes.txt, under the box's name ToolTip; written by tools/openhoi/ui/make_hud_scenes.py - change that, not this): a plate
# of iron, its edge dark, a short red tick at its top, its shadow on what lies under it; the box fading in as it appears.

const SHADOW := 10.0
const LIT := Color(0.93, 0.16, 0.12)

var box
var plate: ColorRect
var last := Vector2.ZERO
var fade: Tween

func openhoi_ready(b):
	box = b
	plate = get_node('Plate')
	var m := ShaderMaterial.new()
	m.shader = load(box.ModFile('interface/openhoi/scenes/common/hud_iron.gdshader'))
	m.set_shader_parameter('open', Vector4(1, 1, 1, 1))
	m.set_shader_parameter('shadow', SHADOW)
	m.set_shader_parameter('cut', 9.0)
	m.set_shader_parameter('corner', 2.0)
	m.set_shader_parameter('line', Color(0.25, 0.25, 0.28, 1.0))
	m.set_shader_parameter('plate', Color(0.05, 0.051, 0.058, 0.96))
	plate.material = m

# Shown: the box fades in, quickly.
func _notification(what):
	if what == NOTIFICATION_VISIBILITY_CHANGED and box != null and is_visible_in_tree():
		if fade != null:
			fade.kill()
		box.modulate.a = 0.0
		fade = create_tween()
		fade.tween_property(box, 'modulate:a', 1.0, 0.12)

func _process(_delta):
	if plate == null or not is_visible_in_tree():
		return
	if size != last:
		last = size
		plate.position = Vector2(-SHADOW, -SHADOW)
		plate.size = size + Vector2(2.0 * SHADOW, 2.0 * SHADOW)
		plate.material.set_shader_parameter('size', plate.size)
		queue_redraw()

func _draw():
	draw_rect(Rect2(0.0, 0.0, 26.0, 2.0), LIT)
'''


def gd(v):
    """A Python value as GDScript, with single quotes."""
    if isinstance(v, (list, tuple)):
        return '[' + ', '.join(gd(x) for x in v) + ']'
    if isinstance(v, str):
        return "'" + v + "'"
    return repr(v)


def colour_rect(name, extra=''):
    return '\n'.join([f'[node name="{name}" type="ColorRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                      'show_behind_parent = true', 'color = Color(1, 1, 1, 1)', 'metadata/plate = true']
                     + ([extra] if extra else [])) + '\n\n'


def bare(name):
    return node(name, meta={'openhoi_element': '"bare"'})


def vec(p):
    return 'Vector2(%.1f, %.1f)' % (p[0], p[1])


def layout_consts():
    """The two layouts' figures for the script (hud_top_layout.py)."""
    shifts, stock = L.wide_shifts()
    return dict(wide_min='%.1f' % L.WIDE_MIN, stock_shift=vec(stock), tab_x='%.1f' % L.TAB_X, tab_w='%.1f' % L.TAB_W,
                wide_tab_x='%.1f' % L.WIDE_TAB_X, wide_tab_w='%.1f' % L.WIDE_TAB_W, wiki_x='%.1f' % L.WIKI_X,
                wide_wiki_x='%.1f' % L.WIDE_WIKI_X,
                wide_shifts='{' + ', '.join("'%s': %s" % (n, vec(p)) for n, p in shifts.items()) + '}')


def write(out, fname, what, gui, body):
    src = esc(SCRIPT % dict(what=what, gui=gui, tabs=gd(TABS), keys=gd(KEYS), wells=gd(WELLS), **layout_consts()))
    assert '\\' not in src, 'no backslashes in built-in sources'
    text = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_hud"]
script/source = "{src}"

[node name="Window" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_hud")

{body}'''
    open(os.path.join(out, fname), 'w', encoding='utf-8', newline='\n').write(text.rstrip() + '\n')


def main():
    root = sys.argv[1]
    out = os.path.join(root, 'interface/openhoi/scenes')
    body = colour_rect('Rail') + colour_rect('TabPlate')
    names = ['player_flag', 'CountryName', 'DateText', 'pause_bg', 'speed_indicator', 'button_speeddown',
             'button_speedup']
    for well in WELLS:
        for icon, figure, _ in well:
            names += [figure]
    names += [t for t, _ in TABS] + [k for k, _ in KEYS]
    for n in names:
        body += bare(n)
    for well in WELLS:
        for icon, _, _ in well:
            body += node(icon, meta={'openhoi_element': 'true'})
    body += '\n'.join(['[node name="Flag" type="TextureRect" parent="."]', 'layout_mode = 0', 'mouse_filter = 2',
                       'expand_mode = 1', 'stretch_mode = 0']) + '\n\n'
    body += bare('topbar_outlinerbutton')
    # Where BlackICE's readouts are put (script/openhoi/windows/bice/hud.lua, make_bice_scenes.py), left of the keys.
    body += '[node name="BiceHud" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    body += '[node name="BiceTab" type="Control" parent="."]\nlayout_mode = 0\nmouse_filter = 2\n\n'
    write(out, 'hud_topbar.tscn', 'The top bar of the game', 'its window in interface/topbar.gui', body)
    corner = colour_rect('Corner')
    for n, _ in [('mapmode_%d' % i, '') for i in range(1, 17)] + [(t, '') for t in ['menubar_plans_toggle', 'menubar_plans_open', 'menubar_goals_button', 'menubar_modifiers_button', 'button_goto', 'map_zoom_in', 'map_zoom_out', 'OPENbutton']]:
        corner += bare(n)
    corner += node('minimap_bg_shadow', meta={'openhoi_element': 'true'})
    corner += node('messagelog_window', meta={'openhoi_element': 'true'})
    write(out, 'hud_menubar.tscn', 'The lower right of the game: the minimap\'s plate, the map modes, the tools and the log',
          'its window in interface/menubar.gui', corner)
    log = colour_rect('Drawer')
    for n in ['messagecat_combat', 'messagecat_diplomacy', 'messagecat_units', 'messagecat_provinces', 'messagecat_events',
              'messagecat_others', 'closebutton']:
        log += bare(n)
    log += node('messagelog', meta={'openhoi_element': 'true'})
    write(out, 'hud_log.tscn', 'The message log, a drawer at the foot of the screen', 'its window in interface/menubar.gui',
          log)
    out_body = colour_rect('Outliner')
    for n in ['outliner_view_landunits', 'outliner_view_airunits', 'outliner_view_navalunits', 'outliner_view_landcombat',
              'outliner_view_aircombat', 'outliner_view_navalcombat', 'outliner_view_bombonus', 'outliner_view_bombonthem',
              'outliner_view_ao']:
        out_body += bare(n)
    out_body += node('outliner_list', meta={'openhoi_element': 'true'})
    write(out, 'hud_outliner.tscn', 'The outliner, a drawer out of the right edge', 'its window in interface/outliner.gui',
          out_body)
    shown_ = lambda n: node(n, meta={'openhoi_element': 'true'})
    rows = {
        'outliner_header_entry': bare('outliner_header') + shown_('entry_text'),
        'outliner_province_entry': bare('outliner_standard') + shown_('entry_text') + shown_('occupied') + shown_('siege'),
        'outliner_combat_entry': bare('outliner_standard') + shown_('info_text') + shown_('entry_text'),
        'outliner_standard_entry': bare('outliner_standard') + shown_('entry_text') + shown_('info_text'),
        'outliner_top_unit_entry': bare('expand_button') + shown_('entry_text') + shown_('info_text') + shown_('movment'),
        'outliner_unit_entry_bg': bare('outliner_standard'),
        'outliner_allied_objective_entry': bare('outliner_standard') + shown_('entry_text'),
    }
    for w, b in rows.items():
        write(out, 'hud_' + w + '.tscn', "A row of the outliner (%s)" % w, 'its window in interface/outliner.gui', b)
    offer = bare('diplomessageicon_button') + '\n'.join(['[node name="Picture" type="TextureRect" parent="."]',
        'layout_mode = 0', 'mouse_filter = 2', 'expand_mode = 1', 'stretch_mode = 0']) + '\n\n' + node('flag', meta={'openhoi_element': 'true'})
    write(out, 'hud_diplo_offer.tscn', 'A diplomatic offer waiting under the top bar', 'its window in interface/menubar.gui',
          offer)
    tip = f'''[gd_scene format=3]

[sub_resource type="GDScript" id="GDScript_tip"]
script/source = "{esc(TIP_SCRIPT)}"

[node name="Tooltip" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
mouse_filter = 2
script = SubResource("GDScript_tip")

{colour_rect('Plate')}'''
    open(os.path.join(out, 'hud_tooltip.tscn'), 'w', encoding='utf-8', newline='\n').write(tip.rstrip() + '\n')
    write(out, 'hud_alert.tscn', 'An alert under the top bar', 'its window in interface/alerts.gui', bare('alerticon'))
    write(out, 'hud_topbar_wiki.tscn', "The Wiki's key beside the top bar's keys",
          'its window in interface/openhoi/topbar.gui', bare('topbarbutton_openhoiwiki'))


if __name__ == '__main__':
    main()
