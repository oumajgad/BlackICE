# BlackICE on OpenHOI3

**BlackICE no longer supports the original game. It is made for OpenHOI3, in that engine's enhanced mode.** Its events
and decisions use effects of that engine's own (*Effects of OpenHOI3's own* and *Units an event brings*, below), and the
original misreads a file with one of them: it loses part of the file without a word. A file need no longer stay valid for
the original.

The releases of version 16 play on two engines out of one set of files, and much of the mod is still written that way:

| | the original | OpenHOI3 |
| --- | --- | --- |
| what runs | `hoi3_tfh.exe`, with `script/BiceLib.dll` injected | the engine in the mod's own `engine/` folder |
| who fixes the game's faults | BiceLib, switched on in `script/bicelib_lua.lua` | the engine's **enhanced mode** |
| saves | `save games/` | `save games/openhoi/` |

This page says where the things for OpenHOI3 go, what they can do, and - for the files written for both - what the
original made of them.

The danger there was the one the [script guide](../script/README.md) opens with: the original swallows what it does not
understand. It does not report a file made for the other engine - it quietly does something else with it.

## What turns the enhanced mode on

`common/openhoi_enhanced.txt`. Its being there makes every game OpenHOI3 plays from this mod an enhanced one; the
original never opens it. Every fix the engine has is then on, unless the file names it:

```
without = { minister_tech_decay }
```

The file's own comments list the fixes by name. A fix named here that the engine does not know is reported in
OpenHOI3's log.

**A choice is the other way round**: a rule that is the mod's choice and a yes or no is off, the original's rule,
unless the file names it (*Rules that are the mod's choice*, below):

```
with = { ai_lends_no_units lone_brigade_takes_no_place no_exhaustion_to_neutrality }
```

A name under `with` that is no choice is reported too, and a fix named there, or a choice under `without`, in its
own words.

**A submod may have a file of its own.** `without` is taken from the frontmost mod's file that has the key, so a
submod's file without it leaves this mod's list standing, and one with it replaces the list for both. `with` is
taken the same way, each of the two keys for itself.

**A mod's own Lua under `script/openhoi/`** - its window pages and Wiki articles - **is saved as UTF-8**, as an editor
saves it. OpenHOI3 makes each of those files the game's character set as it reads it: GBK in a game whose interface
files declare `charset = "GB2312"` (a Chinese translation), Windows-1252 in any other. A character the game's set
cannot hold is a question mark, reported with its file and line. A mod that writes that Lua in the game's character set
instead, like its localisation, says so in its own file - each mod's for itself:

```
lua_encoding = "game"
```

BlackICE's own pages are plain ASCII, the same either way.

The `.mod` file of a release also carries `engine = "openhoi3-<x>"`, which names the engine release the mod ships
(`releaseCommon.ENGINE_VERSION`; see [the installer](../../installer/README.md)). A test build - the version
`GitHub` - ships the engine's newest build instead, the release `latest` of the engine's repository, and its `.mod`
names that build's own version, `openhoi3-<date>-<commit>`. The working copy's `.mod` has no
such line, so a developer plays it on whatever engine they have built.

## How a game nobody plays is set up

`common/openhoi_headless.txt` sets up the games nobody plays, as a person would by hand: the observer games started in
OpenHOI3's lobby, and the headless ones of its savegame tool. Without it `Black_ICE`, which has `ai = no`, is never taken
there: no difficulty, no AI modifiers, no great-power unlocks. With it Bolivia is played by the AI in a person's place,
takes `Black_ICE` before the first hour and answers the difficulty events "Normal" - or, in an observer game, as the
player chose for the events listed under `choices`, in the window of `interface/openhoi/lobbyobserver.gui`. A game
somebody plays is never touched by it, and it does not turn the enhanced mode on. Its comments give the keys; the tool's
`player=`, `decision=`, `answer=` and `setup=` override it for one run.

## Where things for OpenHOI3 go

Anything that exists for OpenHOI3 is either **in a subfolder of its own** or **carries the prefix `openhoi_`**, so it
is always plain which engine a file is for, and nothing of it is mistaken for the original's:

| what | where |
| --- | --- |
| the file that turns the mode on | `common/openhoi_enhanced.txt` |
| how observer games and the tool's headless games are set up | `common/openhoi_headless.txt` |
| events for a province that is cut off | `common/openhoi_on_actions.txt` |
| fronts the AI leaves quiet for a time, such as the Maginot Line | `common/openhoi_quiet_fronts.txt`, explained in the file |
| fronts the AI lines up along before a war | `common/openhoi_prepared_fronts.txt`, explained in the file |
| the army a country starts with when it is released | `common/openhoi_released_armies.txt`, explained in the file |
| other data files for the engine | `common/openhoi_*.txt` |
| Lua for the engine | `script/openhoi/`, required with a slash: `require('openhoi/x')` |
| interface elements for the engine | `interface/openhoi/*.gui` |
| the decision list's groups, in order | `interface/openhoi/decision_categories.txt` |
| the front end's look: the loading slideshow, the title music, the main menu's scene | `interface/openhoi/frontend.txt` |
| how windows come in and go out: a drawer's slide, a pull into focus | `interface/openhoi/windows.txt` |
| their pictures and music | `gfx/loadingscreens/openhoi/`, `gfx/openhoi/frontend/`, `music/openhoi/` |
| their texts | `localisation/openhoi/*.csv` |
| an enhanced game's saves | `save games/openhoi/` (the player's folder) |
| the player's settings for it | `openhoi_settings.txt` (the player's folder, beside `settings.txt`) |
| the engine and its launcher | `engine/` and `launcher/` in the mod's folder (installed, never committed) |

The one thing with neither is a key added to a file the original already reads - see the next section.

## The interface's declarations

On OpenHOI3 the mod's windows are declared in `interface/openhoi/ui/*.ui`, in OpenHOI3's interface language (its
`docs/mechanics/uilanguage.md`), with their shaders in `interface/openhoi/ui/shaders/`: text, edited as it is.
`tools/openhoi/ui/README.md` says what the scripts beside them make. A file's `requires` names what it uses of the
language beyond its first words, each by the language's own name for it: an OpenHOI3 too old for one of them leaves the file out and
draws its windows by their `.gui` declarations. A file that comes to use one more names it there.

## The front end's look

`interface/openhoi/frontend.txt` gives OpenHOI3's front end the mod's own look (OpenHOI3's
`docs/mechanics/frontendlook.md`): the loading screen shows every picture of `gfx/loadingscreens/openhoi/`, a new one every
five beats of the title music, each fading in over the last; the title music, Karl Casey's "The Evil Has Returned", plays its intro while the
game loads and comes in on its drop with the main menu; and the main menu is London on 7 September 1940 at night - the
photograph's own smoke column rising over the docks, the fires along the river, and cold lightning now and then that lights
it all, the name a dark silhouette that stands out against the lit sky. Over it, `interface/openhoi/ui/mainmenu.ui` lays the searchlights, the guns, snow from the first of December to
Epiphany, and the iron bar with the entries, which comes up on the drop; Tutorial, the store and Quick Start are left out there. In the original none of this is read: its own loading pictures, title theme and main menu stay, with the
four buttons in one column.

Under the theme "Classic" (`interface/openhoi/ui/restored*.ui`; the options, Interface Theme) every window stands as BlackICE had it before this look: its places, sizes and pictures are those of
the original's `.gui` files, and it lights up, comes and goes. It declares its windows whole for itself (`window = { ... theme = restored }`, OpenHOI3's `docs/mechanics/uilanguage.md`, 8.4), so a change to a
common window is not seen there and has to be made in its own file too: `restored.ui` holds its colours, letters and measures, `restored_parts.ui` what its windows share, `restored_hud.ui`,
`restored_production.ui` and `restored_events.ui` the bar, Production and the events, `restored_front_*.ui` and `restored_popups.ui` the main menu, the lobby, the options, the dialogs and the reports, `restored_state_*.ui`
Diplomacy, Politics and Intelligence, `restored_works_*.ui` Technology, the builders and BlackICE's page, `restored_army_*.ui` the army. A length is the old one times `@size.u`: 1.2, and 1 in compact, the old size exactly.
Its map is the old one too (`map_look` with `theme = restored`, `OpenhoiOriginal` in `terrain_2_0.fx`): the provinces' borders are the game's own dark lines out of `borders.tga` and
`borders2.tga`, heavier between regions, drawn under a height of 500 as the old `map/default.map` has it and not on the grey chart above; the red dashes between two countries are out of
the same pictures (`OpenhoiOriginalDashes = 0` in the look draws one smooth dark red line instead), and the rivers have the pale colour of their picture and fade out as the whole world comes into view. On the map of the factions, which the old game had not, the land of no faction is the pale
paper of its legend (`OpenhoiOriginalPaper`): the old formula would have made it the grey of the Axis.
Its old pictures are read by their names from the mod's and the game's own files; none was copied. The main menu is St Paul's with the plates under it, the loading pictures are the old ones.

Under the theme "Military" (`interface/openhoi/ui/military.ui`; the options, Interface Theme) the same file gives it another scene and other loading pictures, its blocks with
`theme = military`: an M3 tank coming down a dusty hillside by day, the clouds going by behind it, its dust drifting off, the sun's shafts and now and then a formation of bombers
far off (`shaders/mil_day.shade`), the sun breaking through where the city has its lightning; and photographs of 1939 to 1944 from every side while the game loads
(`gfx/loadingscreens/openhoi_military/`): 22, the Soviet Union, the United States, Germany, Britain and Japan three each, Italy and Finland two, China, France and Poland
one, shuffled, two of one side never after each other (`groups` in `frontend.txt`, where a new picture's name is added too), a game's loading going on where the start's stopped (`carry_on`); eight in the colours of their own film, the others black and white, toned like a print, no colour put into them. By the US
Office of War Information (Library of Congress), the US Army Signal Corps (US National Archives), the official photographers of the War Office, the Royal Navy and the Royal Air Force (Imperial
War Museums), TASS, the Finnish army (SA-kuva), the Imperial Japanese Navy, the Italian state archives and the Polish National Digital Archives, all in the public domain in their own country and in the United States. `SOURCES.txt` beside the pictures names each one's
author, archive and page.

Pressing Play, or loading a save, sounds a hit made in code (`sound/openhoi/game_start.wav`) and starts Karl Casey's "Wretched" under the loading screen at a third of the
music's loudness; it comes up to the whole of it over three seconds as the game appears, and is the game's first song.
`music/openhoi_songs.txt` puts it in the rotation after that - in the original too, which reads every `music/*.txt`.

The main menu's four entries stand on an iron bar along the screen's foot, in the lobby's "iron rails" look (the
user's choice of mock-ups, 2026-12-17): `bi_menu_bar`, BlackICE's own element in `temp_frontend.gui`'s
`mainmenu_panel` (`GFX_bi_menu_bar`, 3000 wide, a red seam along its top, the numbers 01-04 over its cells), and the
four buttons as its cells, 360 apart about the middle, in the stencil capitals `bi_menu_foot` on a picture of nothing
(`GFX_bi_menu_button`). The loading line is set in JetBrains Mono (`Loading_Font`, now the bitmap font `bi_mono_w`),
and the original's strip behind it is a plain dark band (`gfx/load_textbg.dds`). Both engines draw those. Under
OpenHOI3 the bar is declared in `interface/openhoi/ui/mainmenu.ui`; `frontend.txt` lifts the menu's scene a tenth of the screen (`rise`) so that the skyline stands clear of
the bar, brings the bar and its entries up from the foot on the drop, and writes the loading line on a small iron
plate flush to the lower left corner (`gfx/openhoi/loading/plate.png`), its step's number before it and a red segment
lit under it for each step so far, so that the whole picture is seen. Each font is three files in `gfx/fonts/`: the
`.fnt` and `.tga` the original reads, made from the typeface, and the `.ttf` OpenHOI3 draws.

The game options window, both the front end's and the in-game one, is laid out anew in the same look
(`interface/settings.gui`, and `interface/openhoi/gameoptions.gui`, `videooptions.gui`, `interfaceoptions.gui`,
`soundoptions.gui` and `accessibility.gui` for OpenHOI3's own rows):
560 by 700, centred, the title and tabs in the stencil capitals, each row a name on the left and its control on the
right, with pictures of its own (`GFX_bi_*` in `interface/settings.gfx`) so the sliders, boxes and arrows the other
screens share keep theirs, and four fonts of its own (`bi_title`, `bi_tab`, `bi_label`, `bi_value`). Under OpenHOI3
the options are declared in `interface/openhoi/ui/options.ui`.

The lobby (Single Player) is laid out anew in both engines in an "iron rails" look (the user's choice of three
mock-ups, 2026-12-17; `interface/lobby.gui`, `options.gui`, the rows of `temp_frontend.gui`, and OpenHOI3's own
`interface/openhoi/lobbyrules.gui`, `lobbyreplay.gui`, `lobbysavefolder.gui` and `lobbysavecompat.gui`): two solid columns of black iron at
the screen's edges, BlackICE's own elements `bi_lobby_rail_left` and `bi_lobby_rail_right` (which no screen looks up),
first in the window so that all else stands on them, each with a red seam glowing where it meets the map, and
numbered section headers. Left: 01 Campaign (the tabs as words, the open one underlined in red; the starts or the
saves), 02 Players, and from the foot 03 Communications (the chat). Right: 04 Nation (the flag, the name in large
stencil capitals kept to one line, the government, war and head of state), 05 Options and 06 Game Rules under the
windows' own titles, the replays, then Victory Conditions, Play on a red slab with hazard hatching, and Back. The
start's name stands on an iron plate hung from the top edge between the rails (`GFX_bi_lobby_top`, chamfered below, a
red seam about it), kept to one line (`interface/openhoi/oneline.gui`). The data is set in JetBrains Mono (SIL Open Font License,
`gfx/fonts/OFL_JetBrainsMono.txt`), the headings in the stencil (fonts `bi_mono`, `bi_mono_w`, `bi_mono_s`,
`bi_head`, `bi_nation`, `bi_rail`, `bi_word`, `bi_play_dark`). The rails are drawn 1440 tall, so that they reach the
foot at any interface scale. Under OpenHOI3 the lobby is declared in `interface/openhoi/ui/lobby.ui`,
and the rails slide in whole from the edges as the lobby arrives (`frontend.txt`). The start's row is
`GFX_bi_lobby_entry`, named as its icon in `common/bookmarks.txt`.

The lobby's victory conditions (`interface/victory_conditions.gui`) are a drawer of the same iron pulled out of the right
rail, its seam on the open side (`GFX_bi_vc_drawer`): the faction's title on a numbered bar, the count of conditions
chosen, the conditions as iron rows with red ticks (`GFX_bi_vc_row`, `GFX_bi_vc_check`), an iron scrollbar of its own
(`bi_list_slider`), Cancel as a word and Accept as an iron key framed in red - unlike Play's slab. Under OpenHOI3
`windows.txt` slides it out of the rail, pulled from a blur into focus, and pushes it back as it is closed.

In game, the top bar (`interface/topbar.gui`, every element's name kept) is an iron rail along the screen's top
(`GFX_bi_top_rail`, its seam at the foot): the flag framed in red, the country's name in stencil, the date in mono, the
speed as a small readout (PAUSED, red pips, - and +), and the stocks in their groups - raw materials, industry, stores,
manpower, politics - their own icons in their colours beside mono figures, two to a column with no labels; after them
a divider, then the game's alerts in the rail; the diplomatic messages' icons stand under it, beside the screens' plate. The screens are words
on a plate hung under the rail (`GFX_bi_top_tabs`), their shortcut keys before them; the strategic warfare map, Ledger
and Menu are iron keys at the top right, and under OpenHOI3 `interface/openhoi/hud.txt` writes manpower short (2.58M). Under OpenHOI3 the bar is declared in `interface/openhoi/ui/hud.ui`, and
`interface/openhoi/topbar.gui` adds the Wiki's key beside Menu and Ledger.

The bar's files are laid out to fit a screen 1280 wide (2026-12-21), because the original reads nothing but them and
lays them out the same at every width: the one long rail of 2026-12-17 ran under its own keys at 1366 by 768, its
alerts under the keys and its offers off the screen. So the bar is stacked: the rail holds the nation, the stocks and
the keys at its right end; the speed readout stands on the screens' plate, left of the tabs, which are 172 wide in
place of 196; and the alerts (`alerts.gui`, `alerticon_startposition` 16, 108) and the diplomatic messages' icons
(`menubar.gui`, `diplomessageicon_start` 352, 130) have a row of their own under the plate, from its left - room for
eight alerts before the offers. The pictures the original draws (`bi_top_rail`, `bi_top_tabs`, `bi_top_keys_well`)
are drawn for that layout. OpenHOI3 lays out a bar of its own, declared in `interface/openhoi/ui/hud.ui`
(and BlackICE's readouts and tab in `bice.ui`) with the look of `black_ice.ui`: one long rail with the clock, the
alerts and the readouts on it wherever there is room, and on a narrower canvas - a larger interface scale, a small
screen - a patch puts them where the files have them.

The outliner (`interface/outliner.gui`) is an iron drawer out of the right edge, as tall as what it lists: its head with
the filters, a row of iron for each line - each row's picture carries the drawer's red seam - section titles on the
bar's grey with a red tick, and a foot under the last row. The top bar's outliner button is its handle, a red chevron in
the drawer's upper right corner, and a tab at the screen's edge saying OUTLINER while it is shut. Under OpenHOI3
`windows.txt` slides it out of the edge and back.

The lower right is a corner plate of the same iron (`GFX_bi_mm_plate`, the bar's `menubar_panel_bg`): the minimap in it,
the map modes in a row over it, the tools and the zoom in a column beside it. Left of it the message log is an iron
drawer out of the foot (`GFX_bi_log_bg`), its filters along its top and a red chevron to put it away; put away, a tab at
the foot says LOG. Under OpenHOI3 `windows.txt` makes it rise out of the foot and sink back.

Its buttons are iron too, each sign lifted from BlackICE's own picture of it: the map modes as iron
cells, the sign grey and the chosen one red over a red line (`GFX_bi_mm_*`); the tools and the zoom as iron keys
(`GFX_bi_tool_*`, `GFX_bi_zoom_*`). The minimap (`GFX_bi_minimap`) is the world at night - a dark sea with the old
paper's grid faint on it, the land iron grey with its coasts lit - its land taken from `map/terrain.bmp`, so it lies
exactly where the engine maps the minimap onto the world.

Single Player, under OpenHOI3 (`lobby` in `frontend.txt`): the menu fades off the map while the camera comes up from
low over the Mediterranean, leant back towards the north, and straightens over Europe; the lobby's panels then come in
from the edges - on the song's beat, the fade one beat, the camera three and a half, the panels in on the second. The original opens its lobby as it always has.

The map's colours, under OpenHOI3: `gfx/FX/terrain_2_0.fx` draws the countries rich, the ground's relief laid over
them as light and shade, in a part under `#ifdef OPENHOI3_MAP_COLOURS` - a name only OpenHOI3 defines, and only while
the player's *Original map colours* (Accessibility tab, `openhoi_legacy_*` in `accessibility.gui`) is off. On, or in the
original, the lines after `#else` draw the colours as they always were. With it, the ground is the terrain's own picture,
muted, and each country's colour a tint over it - light within the country, strongest along its border - and every
border drawn as a smooth line: a country's a darker shade of each side's own colour, a province's a faint one that
fades as the camera rises, at about the same width on the screen at every height. OpenHOI3 hands the shader the map's
distance fields, `OpenhoiBorderField` (how far each pixel is from a border between two countries, between two
provinces and from the coast), so these are drawn smoothly rather than from the border pictures, which close up are
blocks; the border pictures and the surf are not drawn. The land gives up its pixel steps along the smoothed coast, so
the coast runs as curves, islands kept. A province the player knows little of is a muted, darker ghost of its colour
(OpenHOI3 hands the shader what is known in the colour's alpha instead of halving the colour), and the sea has depth:
dark over the deep, lighter steel over the shelves, a lighter shelf along every coast and a faint light line at the
shore (`water_include.h`). And `interface/openhoi/maplook.txt` has OpenHOI3 draw the near
view's ground, sea and borders at every height, so the map keeps one look from the closest zoom to the farthest, and
leans the camera back as it comes down (`tilt_close`, `tilt_from`, `tilt_to`), and gives the map a palette of its own (`country_colours`): every country's colour of `common/countries/` with its hue
kept and its lightness and saturation held to one band, so that none shouts and none sinks. It is the map's alone and only while the Legacy map is off: the
countries' own colours stay what the game, its ledger and the original show.

The diplomacy screen (F1, `interface/country_diplomacy.gui`) is declared for OpenHOI3 in `interface/openhoi/ui/diplomacy.ui`,
its colours, sizes and styles in `black_ice.ui` beside it: 01 Nations (the filters, the continents, the list under its sort
heads), 02 Alignment (the triangle, `shaders/triangle.shade`, with the factions' badges round it), 03 Decisions (OpenHOI3's
alert bell before each), 04 Nation (the chosen country's dossier, Info / Relations / Wargoals over one well, its influences),
05 Actions. Under the density `compact` - chosen in the Video options, or by itself on a canvas narrower than 1600 - its rows
are thinner and the dossier keeps three figures of six. Without OpenHOI3 the file's own layout stands.

The technology screen (F3, `interface/country_technology.gui`) is the same folder: 01 Categories down the whole left
side (the 36 folders as iron cells two to a row, BlackICE's own signs lifted off their tiles and drawn light beside
their names, the open one lit), 02 the tree - under OpenHOI3 drawn 1.3 times larger and scrolled within its panel (a
`window_view` in `interface/openhoi/windows.txt`: the wheel, Shift for across, a drag with the right or middle button);
a card one can research is bright with a red edge, a locked one dark, hatched and padlocked, a finished one green and
ticked - (each folder's own
picture regraded by script - its boxes dark wells, its borders iron, its headings light - in `gfx/interface/technologies/
bi/`, every picture and the tree's window moved together so the cards still stand in their boxes; the cards iron with
the difficulty in its disc), 05 Research under the tree; on the right 03 Leadership (the four sliders as rows) and
04 Skills (a column of groups, five to a row; the chosen technology's detail comes up in their place). Under OpenHOI3 the tree cross-fades from one folder to
the next (`tech_tree`'s `change` in `interface/openhoi/windows.txt`).

The politics screen (F4, `interface/country_politics.gui`) is the same folder: 01 Government (the government's name, its elections line, the ruling party with its colour, the faction's sign on the strip), 02 Parties (the popularity pie drawn as a ring - one icon of BlackICE's own, `bi_pol_ring_hole`, over its middle - with the legend beside it, and the organisation bars as a column chart, each ideology's colour under its bar), 03 Laws (a row a group: the law in force as a key that opens the choice); 04 Cabinet in the middle, every post a card - portrait, post, name, Replace, personality and every line of what the minister does - five shown in each of its two lists, which scroll (BlackICE has eleven posts); 05 Mobilisation, 06 Strategic warfare and 07 Occupied countries (with Liberate Country and Create Puppet) on the right. The choice of a minister, a law, an occupation policy, a puppet or a country to liberate is a card over the dimmed page (`bi_pol_modal`), the same for all five. Under OpenHOI3 the page drops out of the tab plate and each choice comes forward into focus (`interface/openhoi/windows.txt`). What a minister or a law does is set in Saira (SIL Open Font License, `gfx/fonts/OFL_Saira.txt`; the modified version is named `BI Text`: fonts `bi_fx`, `bi_fx_m`), the posts in red capitals of the mono (`bi_post`).

The intelligence screen (F5, `interface/country_espionage.gui`) is the same folder: 01 Home (our flag and name, the five figures, our own spies' priority, the three home missions, the free spies large), 02 Nations (the list with its five sorts; the faction keys - each sign lifted off BlackICE's `sort_<faction>` picture and drawn on the page, the pictures themselves made clear, as the diplomacy screen's faction rows already show the sign - the continents and the filters under it), 03 Target (the chosen country, its spies large with a ten-step bar and Send Spy Priority, the eight missions, covert ops and Attempt Coup, its parties as a ring - `bi_int_ring_hole` over the small pie), 04 Estimates (fourteen tiles, each named), 05 Research and 06 Their state (Production / Ministers). A priority is three pips, none to three lit, the original's four frames (`GFX_bi_int_prio`). Under OpenHOI3 the page drops out of the tab plate. Under OpenHOI3 the target's two lists of ministers lie one under the other and scroll as one column (a `window_view` of `country_info` in `interface/openhoi/windows.txt`).

The theatres screen (F6, `interface/country_theatres.gui`) is the same folder: 01 Theatres and 02 Allied theatres (rows: shield, headquarters, the plan's power as a green, amber or red chip - `GFX_bi_th_chip`, the original's three frames), 03 the chosen theatre (shield, name, the three stances, Go To), 04 Front planning (a card a front: BlackICE's own pinned map regraded dark into `gfx/interface/theatres/` - the originals in `gfx/interface/FTM/` stay - the stance key, the odds as a chip and the sentence, the needs and Build, Go To), 05 Orders (immediate needs and Build, objectives, operation) and 06 Theatre forces. Under OpenHOI3 the forces are a list, a row a type with its counter, count and name (`interface/openhoi/theatres.gui`, the window `openhoi_theatre_forces`); the original keeps the one line of them, laid in the same panel. Under OpenHOI3 the page drops out of the tab plate.

The game menu (`interface/menubar.gui`), what it opens and both options windows (`interface/settings.gui`, the main menu's and the game menu's) are words on a dark band from the left edge over a veil across the screen (frosted glass under OpenHOI3): the menu's five entries in stencil capitals with their numbers, ESC CLOSE; Save Game's rows and its file name on a red line, SAVE on the red slab; Messages' categories as words and a switch for each of a type's four settings; the options' tabs as words, rows of a name and its control over ruled lines, APPLY and ESC BACK. The shared Ok/Cancel dialog is BlackICE's own copy of the base game's `interface/eu3dialog.gui` with `DefaultDialog` alone changed: a strip of glass across the screen with a red top edge, CANCEL and OK. Under OpenHOI3 each comes in and goes out, the menu's words one after another.

The statistics screen (F7, `interface/hoi3ledger.gui`) is an iron sheet in the middle of the screen over a veil (frosted glass under OpenHOI3; the game is paused while it is up): STATISTICS, the four sections as cells, a pager (< PREV, the page's number, NEXT >) and close; the page's title; on a table page a dark well with a header strip and striped rows where the engine writes the table; on a pie page four framed panels, each pie's heading in its strip and its legend under it (the `pie_*` positions). The strategic warfare window (F8) is BlackICE's own copy of the base game's `interface/stratwarfaremanager.gui` and its own `stratwarfaremanager.gfx`: an iron window with Naval, Air and Land as cells, the three durations, 03 Enemies (a row each: the line's colour, flag, name, dates, AT WAR or ENDED) and All, Present and None; each tab's charts in dark wells with a grid under Our losses and Their losses, two bands of the original's scenarios, the comparators as >, < and = chips. Every chart is the one `GFX_swm_linechart`, made 210 x 110. Under OpenHOI3 both fade in and out.

An event's window (`interface/eventwindow.gui`, and `event_province_window.gui` the same way) is an iron card: the event's picture framed at its top with a red line under it, the title in stencil capitals, the description in a dark well (under OpenHOI3 it scrolls where it is long), the options full-width iron rows from the foot up. A message's popup and a battle's (`DefaultPopup` and `CombatStartPopup` of BlackICE's own `interface/eu3dialog.gui`) are iron cards that grow with their text (`GFX_bi_popup_bg`, a cornered tile), a red top edge, the header in small mono capitals between the flags, the title on a dark banner, the lines in the readable face, OK on a red slab and Go To an iron key; a battle's two sides in dark wells. The pictures are in `interface/bi_events.gfx`. Under OpenHOI3 all four are declared in the interface language, `interface/openhoi/ui/events.ui` (OpenHOI3's `docs/mechanics/uilanguage.md`, section 11.8), as cards of two decks, the events' and the messages': the top one is read, up to three under it show a strip each and come up when it is pressed, the key with the deck's count puts the top one at the back, the key beside it takes that card out to stand by itself beside the pile (and there puts it on again), and the deck is dragged as one by its card. An answered card is stamped shut on the option taken (`sound/openhoi/ev_seal.wav`), a card put back slides under (`ev_shuffle.wav`); a long text scrolls in its well, and the photograph gives way where the options are many. An election's result (`interface/election.gui`, the original's look in the original) is a card of the messages' deck too: the parties' shares as a ring, who won, and the new cabinet, five posts a side.

The battle window and the province view are declared for OpenHOI3 in `interface/openhoi/ui/battle.ui` and `province.ui`. For the original, the battle window (`interface/combat.gui`, land, sea and air) and the province view (`interface/province_interface.gui`) keep their layout in the iron look of the country screens: each background is drawn anew with every slot where the original's had it - a dark title strip with a red tick, framed panels for the two sides with chips in their colours (the attacker's brown, the defender's green) under their labels and dark wells for their lists, the red front line between them, the province's buildings as zebra rows of ten-cell wells, their keys (`GFX_provinceview_*`, also the statistics' icons) dark red with a red edge and their signs light, so that one that cannot be built, which the game draws grey, stands apart as the original's khaki did, the retreat key iron - and a red seam along the edge that meets the map; a battle's photo band is kept, cold and dark. Their texts are in the light faces made for them (`bi_btl`, `bi_btl_b`, `bi_btl_n`, `bi_btl_t`), the close keys iron. The pictures are in `interface/bi_battle.gfx`. Under OpenHOI3 both rise from the foot as they come and sink back as they go. The battle sounds, which play one after another while a battle's window is up, are 20 dB quieter (`volume = 80` in `interface/sound.sfx`, the original's own key, so the original plays them quieter too).

The battles' sounds are quieter, in the original too (2026-12-18, the user's word; evened 2026-12-20): every land,
naval and air combat sound and the bombing sounds of `interface/sound.sfx` carry `volume = 80`, the loudest bombing
sound (`bomb_1`) `volume = 75`, where the base game's file gives none and so plays them at 100. `volume` is a key of
the original's own reader of the file, so the original plays them quieter by the same amounts - a deliberate change
heard in both engines, not one of OpenHOI3 alone; taking the lines out restores the base game's loudness.

The main menu's foot bar has two sections of its own under OpenHOI3 (`interface/openhoi/mainmenu.gui`): on the left, a section that continues the newest save - the player's flag, CONTINUE LAST SAVE small above the country's name and the save's date, the whole section one key that plays the save at once - shown only where there is one; on the right, Credits, which rolls the credits over the menu itself and becomes Hide credits while they roll (their lines in the readable face, their headings in red mono capitals). Both are recesses cut deeper into the bar - darker, soft-edged, no border - their words in quieter greys of their own fonts (`bi_side_*`), so they stay behind the four entries; under the pointer a recess lifts a shade. Both rise with the bar after the four entries.

The mouse cursors are drawn anew in `gfx/openhoi/cursors` (OpenHOI3 reads an enhanced mod's own there; the original reads only the install's, so `gfx/cursors` is left as it was) in the iron look: a sharp arrow of dark steel with a light edge, a red stripe and a soft shadow, each state a small mark beside it - a red cross where a unit cannot go, green chevrons for a move, a red reticle for an attack, brackets for a drag, a red ring for an objective, blue for embarking and exploring - busy a red arc running round a ring, deploying a reticle closing in, green where it may and red where it may not. Every cursor keeps its size, frames and timing; the hotspots follow the arrow's tip. The themes "Military", "Cold War" and "Propaganda Poster" have a set of their own in a folder of their name there - a commando dagger and a compass; a console's lit pointer and a radar; an arrow cut from two papers and a gear -, drawn by `tools/openhoi/ui/make_theme_cursors.py`, and "Classic" has the game's own hand: each theme names its set (`cursors`).

The remaining windows keep their layout in the same iron look (pictures in `interface/bi_misc.gfx`): the battle plan editor (`battleplansinterface.gui`) with iron tabs, rows and glyph keys; the strategic effects window (`modifier_interface.gui`, and its tabs in `openhoi/modifiertabs.gui`) with iron rows, brought down 30 so that it clears the top bar; the victory conditions (`vc_interface.gui`) with the factions' pictures cold and dark under iron rows, red for a condition not met and green for one met; the game's end (`backend.gui`), three framed columns with the winner's edged red, the original's picture faint behind, Exit a red slab; the multiplayer menu (`temp_frontend.gui`) as one framed panel - its title, the player's name, the games found, Scan, then Host on a red slab and the other ways in as dark red keys, so that one that cannot be pressed, which the game draws grey, stands apart - its connection log and the window a game's name is typed in the same way; and the province finder (`goto.gui`), Go To on a red slab. Under OpenHOI3 each comes in and goes out with a fade, the plan editor and the multiplayer menu with a small rise, the others with a slight zoom.

Every tooltip is shown in BlackICE's `ToolTip` box of `interface/core.gui`: dark iron with a steel edge and the red line along its top (`gfx/interface/bi_tooltip.dds`, a cornered tile), in Saira (`bi_tip`). The rings' holes on the politics and intelligence screens are `allwaystransparent`, so the pie under them still gives each party's name and share.

The lobby and the top bar have the production screen's legibility (2026-12-17): the lobby's rails are framed panels on dark
wells with header strips - the campaign's two tabs a segmented control (`GFX_bi_lobby_tab`, `GFX_bi_lobby_tab2`) over a
dark list, the players and the chat in wells, the nation's two lines as chips and its head of state in a well, the options
and rules as rows with boxed pickers, the replay buttons, Victory Conditions and Back as iron keys, a well in the header
plate. The top bar's every group - the nation, the clock, the four
groups of stocks, the alerts' tray, the keys on the right (`bi_top_keys_well`) - sits in a recessed, bordered well, and
the screens' tabs are cells, the open one lit with a red edge.

The production screen (F2, `interface/country_production.gui`) is a page hung from the top bar's tab plate, flush with
the screen's left edge and as wide as the plate, down to the foot: framed panels on dark wells - 01 Industry (the IC, the
sliders set by hand or by the game, the six sliders with their need and amount), 02 Resources (eight tiles, the strategic
resources), 03 Theatre needs, 04 New orders (BlackICE's own photographs as the three big keys, its signs on the four
small ones), 05 Production queue (rows with a coloured edge for on schedule, short of IC and not started), 06 Convoys,
07 Trade. Every element keeps its name; the page and its keys are BlackICE's own pictures (`bi_prod_*`), so the original shows the same page. Under OpenHOI3 the page drops
out of the tab plate and is drawn back up into it (`interface/openhoi/windows.txt`), the Trade AI
button fading in once it has landed. It, the windows a unit is
ordered from and its small dialogs are declared for OpenHOI3 in `interface/openhoi/ui/production.ui`, `builders.ui` and
`production_dialogs.ui`; IC Spending's switch and its settings, and the LS Sliders AI and Trade AI windows in `automatons.ui`. The country's own skin, which
the engine lays behind the screen, lies under the page and does not show.

Where the pictures, sounds and typefaces come from stands beside them, each with its author, its archive and its licence:

| file | what it covers |
| --- | --- |
| `gfx/openhoi/SOURCES.txt` | everything drawn or made over by script: the interface's pictures (`gfx/interface/bi_*` and the like), the signs, the cursors, the battle window's two photographs, the welcome's picture |
| `gfx/loadingscreens/openhoi/SOURCES.txt`, and the same in `openhoi_military/`, `openhoi_cold_war/` and `openhoi_sheets/` (Propaganda Poster) beside it | the loading screens' pictures, by theme |
| `gfx/openhoi/frontend/SOURCES.txt` | the main menu's two scenes and the names over them |
| `gfx/openhoi/lamp/SOURCES.txt` | the photographs in the windows of the theme "Military" |
| `gfx/openhoi/cold_war/SOURCES.txt`, `gfx/openhoi/cold_war/places/SOURCES.txt` | the pictures of the theme "Cold War", and the photographs beside its pages |
| `gfx/openhoi/sheets/SOURCES.txt` | the posters of the theme "Propaganda Poster" |
| `tools/openhoi/ui/make_restored_signs.py`, `make_works_signs.py`, `make_restored_map.py` | the paper clip and the small arrows of the theme "Classic", drawn by the scripts, and its map colours, the game's own by `common/countries/`. Its other pictures are the game's and the mod's own files, read by name |
| `tools/openhoi/ui/make_restored_trees.py`, `restored_trees.txt` | the technology trees of the theme "Classic": the lines, frames and headings of the old pictures in numbers, and `restored_works_trees.ui` written of them |
| `tools/openhoi/ui/gui_to_ui.py` | writes a window of the original's interface files as a `.ui`, for a window the theme "Classic" has not yet; never over a file that is there, which has been mended by hand since |
| `gfx/fonts/SOURCES.txt` | the typefaces, all under the SIL Open Font License, whose texts are the `OFL_*.txt` beside them |
| `sound/openhoi/SOURCES.txt` | the sounds |
| `music/openhoi/LICENSE-music.txt` | Karl Casey's two tracks and his terms |

**A picture, a sound or a typeface that is added gets its line there.** No picture is made by a model. The photographs are in the
public domain, by way of Wikimedia Commons, and graded to one look; the glow, the embers, the dust and the masks are made by
script. The lettering is set in Big Shoulders Display and Big Shoulders Stencil (the stencil's small letters drawn as capitals and its
spacing widened, as `BI Stencil Caps`), what is read in Saira (`BI Text`), figures in JetBrains Mono (`BI Mono`), and the headings of
the theme "Military" in League Gothic (`Mil Gothic`), of "Cold War" in Routed Gothic (`CW Engraved`) and of "Propaganda Poster" in League Spartan (`Poster Spartan`). The scripts that made the pictures are not part of the mod, but for the
signs' in `tools/openhoi/ui/`. All of it is credited in `interface/credits.txt`.

## Rules that are the mod's choice

A fix is how the enhanced mode behaves. A **rule** is a choice of the mod's. One that is a figure is written as
data in the file that already holds its subject - a define, a kind of modifier - so that it is in the save and the
checksum and no script has to set figures day by day. One that is a yes or no is a **choice**: a name under `with`
in `common/openhoi_enhanced.txt`, off unless named, and in the save and the checksum with the game's other rules.
Until 2026-12-14 the first four choices were defines given as 0 or 1; the engine reads none of those any more and
says so in its log where `defines.lua` still gives one.

**Eighteen more were fixes until 2026-12-15**, made choices that day because nothing of the original's is wrong
where each differs - a figure the original reads nowhere given a meaning, a balance the mod was built without, the
AI doing more than the original's, a control or a look of the engine's own: `radar_efficiency`,
`trait_surprise_chance`, `place_unresearched_building`, `minister_intel`, `weighted_songs`,
`ctrl_unassign_selected`, `sealift_line_need`, `sea_terrain_combat`, `sea_defence_counts`, `garrisons_by_sea`,
`land_cold_from_threshold`, `land_heat_by_degrees`, `air_defence_counts`, `amphibious_defence`,
`southern_seasons`, `no_rebel_independence`, `air_reserve_rebase` and `simplified_terrain_sea`. BlackICE names the
fourteen it played as fixes and leaves out the four it went without - `air_defence_counts`, `southern_seasons`,
`amphibious_defence` and `sea_defence_counts` - so it plays as it did; `common/openhoi_enhanced.txt` describes each.
A game saved before the move plays on as it did, each of them it did not go without chosen.

**`strength_lists_all`, since 2026-12-18**: a fleet's or an air unit's strength tooltip - the strength figure in the
unit panel and in a list of selected units - lists every ship or wing with its strength, those at full strength too,
where the original lists only the damaged ones. Its heading is `OPENHOI_UW_FOLLOWING_UNITS` in
`localisation/openhoi/texts.csv`. BlackICE names it.

**`outliner_hierarchy`**: the outliner's fleets and air units stand under their theatres and headquarters, as its land
units do; a top-level unit with none is left out, and each shows its number of ships or wings. The original lists every
fleet and air unit by itself. BlackICE names it.

**`front_sectors`**: the AI gives each army group, army and corps its own stretch of the front and keeps the divisions of
a corps together there, its headquarters behind them. How many divisions a province gets stays as it was. The original
never asks which corps a division is of when it places it. BlackICE names it, and leaves the defines that go with it
(`OPENHOI_CORPS_STICKY_...`, `OPENHOI_SECTOR_...`) at the engine's own figures. A game saved before keeps the rules it was
made with, so it takes a new game, or the utility window's Rule Choices page.

**`battle_sound_stops`**: the sound of a battle stops as its window is closed. The original plays the one it has begun
to its end, which with BlackICE's sounds is up to 48 seconds. BlackICE names it.

**`quick_mission_dates`**: in the orders windows an arrow of a date moves it by 5 with Alt held, 10 with Ctrl and 100 with
Shift, the mouse wheel over a date turns the figure under the pointer, and setting a date of an air mission clears
"continuous". The original's arrows move by one and are off until "continuous" is cleared by hand. BlackICE names it.

**`refinery_capacity`**: how much crude oil a country can refine in a day is its `refinery_capacity`, a modifier only
OpenHOI3 knows: 20 for each level of `oil_refinery` (`common/buildings.txt`) and 5 for every country (`base_values` in
`common/static_modifiers.txt`). The original's is half the country's IC. How much fuel a crude oil makes is still the
technologies' `refinery_efficiency`; a refinery adds nothing to it any more. The AI's target in
`script/ai_production_minister.lua` has the 20 written in it, so change both together. A game saved before keeps the rules
it was made with: until the choice is switched on, on the utility window's Rule Choices page, it refines by its IC and its
refineries do nothing, while `oil_refining` gives its 60% a level at once. So a country with many refineries makes less
fuel than before and one with few makes more. BlackICE names it.

**`coloured_plan_texts`**: a text sign on a battle plan takes the colour chosen in the battle plans window, red until another
is picked, and the colours tool recolours a selected one. Labels on arrows stay as they are. In the original every text is
black. BlackICE names it.

**`own_convoys`**: a supply or resource convoy can be made the player's own, drawn from harbour to harbour and removed again in
the convoy map mode, or ticked in its window. The automatic upkeep never ends, moves or empties it, it comes first for ships, and the
player sets how many it keeps. A convoy that does not sail says why. It changes every automatic supply and resource convoy too:
none loads more than lies in its harbour, where the original's with ships to spare does. The windows are in
`interface/openhoi/convoys.gui` and the words in `localisation/openhoi/convoys.csv`; without the windows there are no buttons.
A right click on the Naval map mode button opens the mode, under the name `OPENHOI_MAPMODE_CONVOYS`.
A convoy's arrow on the map is `convoyArrow1` in `interface/arrows.gfx`. BlackICE names it.

**`convoy_sea_marks`**: a country can mark seas its convoys avoid - they go there only where there is no other way - or never
enter, and ways are looked for again as a mark changes and as a war begins or ends. The original looks again only for a way
that is broken or after a ship is lost. How dangerous a country knows a sea to be goes by the defines
`OPENHOI_CONVOY_DANGER_...` of the section `military`, which BlackICE leaves at the engine's own figures. BlackICE names it.

**`convoy_ai`**: the AI's countries use the two above, whichever is on, by what they may know: their own losses, the enemy
fleets they see and the enemy's harbours. Its defines are `OPENHOI_CONVOY_AI_...`, section `military`, left at the engine's own
figures too. BlackICE names it.

A game saved before keeps the rules it was made with, so the three take a new game, or the utility window's Rule Choices page.

**How many units a command may hold.** On the original this is BiceLib's `setCorpsUnitLimit` and its two
siblings, fed by `CheckOobUnitLimitTechnologyStatus`. On OpenHOI3:

| what | where |
| --- | --- |
| the base of each level | `common/defines.lua`, section `military`: `OPENHOI_CORPS_UNIT_LIMIT`, `OPENHOI_ARMY_UNIT_LIMIT`, `OPENHOI_ARMY_GROUP_UNIT_LIMIT`. Five where one is not given, which is the original's |
| what raises or lowers it | three kinds of modifier: `corps_unit_limit`, `army_unit_limit`, `army_group_unit_limit`. From anything a modifier comes from - a triggered modifier, a law, a minister, a strategic resource - and from a technology, which gives its figure a level |
| a division of one brigade takes no place | the choice `lone_brigade_takes_no_place`, named under `with` in `common/openhoi_enhanced.txt` |

A country's limit is the base and the **whole part** of what it has of the kind, and never less than one. The
country asked is the commander's. A theatre has no limit. Nothing is detached when a limit falls. **The AI's own
sorting of its units into commands counts five to a command as the original does, on both engines** - BiceLib does
not change it either.

BlackICE's steps are at set levels of seven doctrine technologies, which a figure a level cannot say, so they are
twelve triggered modifiers, `unit_limit_...`, at the end of `common/triggered_modifiers.txt` with the mod's others -
there is no file of the engine's own for them. The original reads them too: it logs the three kinds as unknown
modifiers and drops them, so there each is a row of the Strategic Effects window with its name and its condition
and no effect, while BiceLib sets the same figures from Lua. Their names are in `localisation/zDD-Flags.csv`, where
the original finds them. **While a release plays on both engines the table is kept twice** - there and in
`script/ai_variable.lua` - and the base twice, in `defines.lua` and as `G_BASE_COC_LIMIT`.

**Three more, each one choice** under `with` in `common/openhoi_enhanced.txt` - not named, the original's rule:

| choice | was the define | named | on the original |
| --- | --- | --- | --- |
| `ai_lends_no_units` | `OPENHOI_AI_LENDS_UNITS = 0` | an AI country lends no unit to whoever holds the ground it stands on. A unit on loan is still given back | `BytePatches.disableInterAiExpeditionaries`, which stops the giving back too |
| `no_exhaustion_to_neutrality` | `OPENHOI_WAR_EXHAUSTION_TO_NEUTRALITY = 0` | a month of peace hands no war exhaustion to neutrality; the figure goes back to nought all the same. At war it gathers under `max_war_exhaustion` as always | `BytePatches.disableWarExhaustionNeutralityReset`, which sets the figure to nought every month |
| `sub_surprise_per_ship` | `OPENHOI_NAVAL_COMBAT_SUB_SURPRISE_PER_SHIP = 1` | each attacking submarine rolls `NAVAL_COMBAT_SUB_SURPRISE_CHANCE` for itself in a sea battle's first round, and only those that win have the bonus. **The mod does not name it** | one roll a fleet, and the bonus for every submarine of the attacking side; nothing of BiceLib's changes it |

### What a unit type is to the AI

The original's AI knows 33 unit types by the keys written into the executable - `infantry_brigade`, `marine_brigade`,
`interceptor`, `submarine`, `transport_ship` and so on - and treats every other type as "something else": never a
marine division, never an interceptor wing, a garrison worth 1. BlackICE has 1,650 types and 32 of those keys.
On OpenHOI3's enhanced mode a unit's own file says what it is, with keys in its block under `units/`. **Each is one
line, `key = value`** - rule 1 of *What a file read by both engines may hold*, below - so the original reads the file
as before and passes the line over. Needs an engine with the keys: on an older one each is reported as a key that is
not understood, and does nothing.

| key | what it says | if left out |
| --- | --- | --- |
| `openhoi_counts_as = marine_brigade` | which of the 33 the AI takes the type for. One of the 33 keys, and of the unit's own arm: a wing cannot count as a ship | the type is what its own key says, or "something else" |
| `openhoi_garrison_rating = 75` | what a brigade of it adds to a division's score as a garrison, a whole number | the figure of what it counts as: police and garrison 100, militia 90, paratroopers and marines 75, infantry 20, mountain troops 10, anything else 1 |
| `openhoi_invasion_rating = 100` | what a brigade of it adds to a division's score as a lander | the figure of what it counts as: marines 100, infantry 50, police, garrison, militia and headquarters 1; anything else a figure from its transport weight and amphibious attack |
| `openhoi_standard = yes` | that this is *the* type of the kind it counts as, where the engine needs exactly one - the brigade of a new headquarters, the ships a raided convoy is fought as, the infantry a released country gets, the transport a lift is measured by | the type whose own key is the kind's |
| `openhoi_attachment = yes` | that a brigade of the type rides along in a unit and is no part of what the unit is - a division's staff, a commander. The AI passes it over where it rates the unit as a garrison or for an invasion, and where it reads the unit's role from its brigades' softness, speed and width | every brigade counts, as on the original |
| `openhoi_ai_<want> = 100` | that a theatre's want of that kind may be written on this type, and how preferred it is: the highest figure a country may build is taken; `0` takes the type out | the original's fixed lists, by the type's own key |

**These are the AI's alone.** Script, the builders and the player go by a type's own key on both engines: a trigger's
count of brigades and divisions, where `add_sub_unit` puts a brigade, a type's ration, whether a unit may be split.
A corps brigade that counts as `hq_brigade` is a headquarters to the AI and still a brigade to a trigger, as on the
original.

The wants are `armour`, `fast`, `mechanised`, `mountain`, `garrison`, `infantry`, `paratroops`, `marines`,
`transport_plane`, `strategic_bomber`, `tactical_bomber`, `interceptor`, `multi_role`, `naval_bomber`, `submarine`,
`transport_ship`, `destroyer`, `light_cruiser`, `cruiser`, `capital_ship` and `carrier`. They decide what the theatres
screen asks for and where the AI sends its aircraft; no country builds by them until the production script reads
`CAI:GetTheatreSubUnitNeedCounts()`, and for a country the AI runs that holds aircraft only.

**`openhoi_counts_as` does not put a type in a want's list**: a type that should also be asked for names the want.
And **a brigade that rides along in a division - the division and corps HQ unit types - must not count as
`hq_brigade`**: the AI takes a division with an `hq_brigade` in it for a headquarters and stops fighting with it.

What is declared so far (2026-12-01), 1,523 files - 72 of the air, 108 ships and 1,343 of the land:

| types | counts as | changes what the AI does today |
| --- | --- | --- |
| the ace wings and their `_jet` versions, `rocket_interceptor`, `rocket_interceptor_van` | `interceptor` | yes: they are given missions, and stay in a group with interceptors |
| `david_mccampbell`, `gregory_boyington` | `cag` | yes |
| `light_bomber`, `jet_bomber` | `tactical_bomber` | yes |
| `Flying_boat` | `naval_bomber` | yes |
| `glider`, `quad_engine_transport` | `transport_plane` | yes |
| `twin_engine_fighter` | `multi_role` | yes - and a group of these alone is sent to intercept by the fix `multi_role_intercepts` |
| `coastal_submarine`, `electro_submarine`, `long_range_submarine`, `midget_submarine`, `fra_surcouf`, `convoy_raider` | `submarine` | yes: no escort for a sealift, and a new one joins a submarine fleet |
| `Aux_vessel`, `Aux_vessel_LR`, `landing_craft` | `transport_ship` | yes, the same two ways |
| `pocket_battleship`, `PBB_Adm_Scheer`, `PBB_Deutschland`, `PBB_Graf_Spee` | `heavy_cruiser` | yes: counted on their own in a plan, and weighed as a heavy cruiser when sighted |
| every `BB_` and `SBB_` ship, `command_battleship`, `super_heavy_battleship`, `coastal_battleship` | `battleship` | a little: a fleet with one is likelier to be sent as a sealift's escort |
| every `BC_` ship | `battlecruiser` | the same |
| every `CV_` ship, `command_carrier`, `light_carrier` | `carrier` | the same |
| `destroyer_actual`, `frigate`, `torpedo_boat`, `motor_torpedo_boat` | `destroyer` | no: nothing asks whether a ship is a destroyer. Said for whatever comes to ask |
| `anti_air_cruiser` | `light_cruiser` | no, likewise |

And `destroyer_actual` has `openhoi_ai_destroyer = 150` and `destroyer` `= 0`: `destroyer` cannot be built and stays the
type a raided convoy's escorts are fought as, so a theatre's want of destroyers is written on the real one.

The land types:

| types | line | what the AI does with it |
| --- | --- | --- |
| the brigade of a named corps, army, army group, theatre, district or department - the types with no `unit_group` and the `Infantry` sprite, the Japanese and Soviet ones with the `Tank` sprite - and every type of `corps_HQ_unit_type` (432) | `openhoi_counts_as = hq_brigade` | the unit is a headquarters: no new brigade is put in it, it counts a third on a beach and 1 for an invasion |
| every type of `division_HQ_unit_type`, `veteran_division_HQ_unit_type` and `elite_division_HQ_unit_type` - the division staffs, battle commanders and player leaders - the leaders with no `unit_group` and the `Motor` sprite, and the sixteen trucks, half-tracks, horses and camels of `motorized_transport_unit_type` and `transport_unit_type` (822) | `openhoi_attachment = yes` | passed over where a division is rated and its role read - so neither a staff nor its trucks make a fast division of marching infantry |
| `anzac`, `colonial_infantry`, `colonial_light_infantry`, `conscript`, `guard_infantry`, `guards`, `infantry_bat`, `light_infantry`, `luftwaffe`, `semi_motorized`, `ss_infantry_bat`, `ss_infantry_brigade`, `ss_polizei` | `infantry_brigade` | garrison score 20 and not 1, invasion rating 50 |
| `Communist_militia`, `colonial_militia`, `fascist_militia`, `ger_sa_militia_brigade`, `ger_sa_militia_detachment`, `rebel_militia` | `militia_brigade` | a garrison, score 90; slower to be sent into an attack |
| `colonial_garrison`, `garrison_detachment`, `ss_garrison`, `tropical_island_garrison` | `garrison_brigade` | the division is a garrison, score 100 |
| `ss_police_brigade`, `NKVD_brigade` | `police_brigade` | a garrison, score 100 |
| `colonial_bergsjaeger`, `ss_bergsjaeger`, `ss_prinz_eugen`, `ski_brigade`, `ss_ski_brigade` | `bergsjaeger_brigade` | mountain troops: kept where the mountains are, sooner sent into an attack |
| `naval_infantry_brigade` | `marine_brigade` | marines: invasion rating 100 |
| `guard_paratrooper`, `ss_paratrooper`, `airlanding_infantry`, `airborne_combined_arms_brigade`, the four `ger_kampfgruppe_`, the three `jap_..._detachment` | `paratrooper_brigade` | airborne: held for a drop, sent to the capital's theatre |
| the fifteen of `mobile_unit_type` with the `Motor` sprite | `motorized_brigade` | mobile, where divisions are moved between theatres |
| `afrika`, `goering`, `lehr`, `guard_mechanized_brigade`, the four `..._mechanized_...`, `combined_arms_brigade` | `mechanized_brigade` | mobile; not taken for a garrison at war |
| the armour of `armor_unit_type` and the `..._armor_bat`, `amph_armour_brigade` | `armor_brigade` | the same |
| `ss_light_armor_brigade`, `light_armor_bat`, `ss_light_armor_bat` | `light_armor_brigade` | the same |
| `guard_heavy_armor`, `ss_heavy_armor`, `super_heavy_armor`, `infantry_tank_brigade` | `heavy_armor_brigade` | the same |
| `colonial_cavalry`, `ger_sa_cavalry_brigade`, `guard_cavalry`, `ss_cavalry`, `ss_florian_geyer` | `cavalry_brigade` | nothing today |

The ski troops count as mountain troops with a view to what is not in the game yet - a unit's figures against weather.

**Unit files are written by hand.** Until 2026-12-01, 1,254 of the 1,650 - the named ships and the HQ unit types
among them - began with `# AUTO-GENERATED FILE: DO NOT MODIFY! #`. Nothing generates them any more, and the line
was taken out that day so that it stops saying otherwise.

**The original reads the files as before**: tried on 2026-12-01 with the first 87 of these in the running game, every
one of whose types held what its file says (`reversing/findings/FINDINGS-unknownkeys.md`, section 4.3, in the reverse
engineering repository). BiceValidator knows the keys where its `validator.json` has `"openhoi": true`.

**Left alone on purpose**: `kamikaze_brigade`, `flying_bomb`, `flying_rocket` and `air_commando_brigade`; the six USAAF
groups and wings, `flying_dutchman` and `santa_clausewitz`; `escort_carrier` and
`seaplane_tender`, which carry no aircraft and would be taken for fleet carriers. Of the land: the support brigades -
artillery, anti-tank, anti-air, engineers, recon, tank destroyers, assault guns, railway artillery - which Their
Finest Hour's AI takes for "something else" in its own files too; `commando_brigade`, `ss_commando_brigade` and
`elite_light_infantry_battalion`, small enough that calling them marines would make a marine division of whatever
they join; `Gurkha_brigade`, `Fuhrer_hq`, `HQDEF_brigade`, `partisan_brigade`, `armored_hq_train` and the training
targets; and the thirteen Italian alpine and mountain divisions of `veteran_division_HQ_unit_type` with a full
brigade's `combat_width` (`ita_first_alpine` and the like) - probably leftovers, and kept as they are.

## Effects of OpenHOI3's own

[Conditions](#conditions), [decisions against a country](#a-decision-against-a-country),
[modifiers that go with a variable](#modifiers-that-go-with-a-variable) and [on_actions](#more-on_actions) of its own are
further down.

For events and decisions, beside the [91 of the original](../script/effects.md). **An event or decision file that uses one
is for OpenHOI3 alone**, which is fine now that the mod is: the original does not know them, and reads the rest of the
file wrongly after a block it does not know there. BiceValidator knows them all.

**A figure marked `v` may be the name of a variable** of the country in scope, read as the effect runs. `FROM.name` is that
variable of FROM's country and `THIS.name` of the country the script started in:
`set_variable = { which = pending_trade_wants_to_buy_from value = FROM.country_number }`. Conditions take them too.

### The flow of a script

```
if = {
	limit = { controls = 1409 }
	dissent = -2
	else = { dissent = 2 }
}
country_event = { id = 12345 days = 30 }
```

- `if` does its effects where its `limit` holds, and those of its `else` where not. The limit is asked as the script gets
  there, so it sees what the effects above it did. For a third case put an `if` in the `else`.
- `country_event` and `province_event` with `days`: the event comes that many days later, also after a save and a load. Its
  trigger is asked on that day. FROM is the country that fired it, as without `days`.

### Variables

| Effect | What it does |
| --- | --- |
| `set_variable = { which = X value = v }`, `change_variable` | the original's; the value may be another variable here |
| `multiply_variable = { which = X value = v }` | multiplies X, to three decimals |
| `cap_variable = { which = X min = v max = v }` | X no lower than `min` and no higher than `max`; either may be left out |
| `count_buildings = { which = X building = industry limit = { ... } }` | sets X to the levels of the building in the provinces the country controls, damaged ones too. The `limit` is asked of each province, and may be left out |

### Damage

| Effect | Scope | What it does |
| --- | --- | --- |
| `damage_building = { building = industry damage = 2 }` | a province | takes working levels, which are **repaired day by day** - where `industry = -2` takes the levels for good. `share = 0.5` in place of `damage` is a share of what is built; `building = all` is every building that is repaired |
| `damage_units = { strength = 0.3 organisation = 0.5 }` | a province | every unit there, whoever's, loses that share of its full strength and organisation. Air units only at their own base |
| `damage_stockpile = { resource = fuel share = 0.25 }` | a country | takes that share of the stockpile: `supplies`, `fuel`, `money`, `crude_oil`, `metal`, `energy`, `rare_materials` or `all` |

In an event of `on_nuke_dropped`, FROM is the country that was hit: `from = { damage_stockpile = { ... } }`.

How fast the damage is repaired is moddable too: `repair_rate` in any modifier of a country, not only in a technology,
and `local_repair_speed_modifier` in a province's ([modifiers](../script/modifiers.md#provinces)).

### Units, by their names

```
remove_unit = "6. Armee"
convert_brigade = { name = "1. Kavallerie-Regiment" type = armor_brigade new_name = "1. Panzer-Regiment" }
upgrade_brigade = { name = "2. Kavallerie-Regiment" type = armor_brigade progress = 0.5 }
```

- `remove_unit` takes a whole unit with all its brigades, as `remove_brigade` takes one brigade.
- `convert_brigade` makes a brigade another type at once and for nothing. It keeps its experience, its share of strength
  and organisation, and its level of every technology both types have; the rest it gets at the country's level.
  `strength = 0.5` gives it that share of its full strength instead, without touching the manpower pool, and
  `organisation = 0.5` that share of the most organisation it can have at the moment.
- `upgrade_brigade` does it through the production queue, at the usual price and in the usual time. `progress` is the share
  already done. **None of the usual checks is made**: not whether the one type may become the other, nor whether the unit is in
  battle. The brigade is out of its unit until it is done, and comes back **at full strength and with no organisation**.
- Both stay within land, sea and air. `new_name` may be left out.
- **A unit or brigade the player has renamed is not found, and one moved to another unit goes with that unit.**

### Leaders, technologies, laws, bombs and convoys

| Effect | What it does |
| --- | --- |
| `add_leader_trait = { leader = 1001 trait = panzer_leader }`, `remove_leader_trait` | the leader by his number. He has to be in the country's service on that day, unless the block says `include_inactive = yes`: then any leader of the country is found, and one still to come has the change when he does. `leader = all` is every leader in service, or with `include_inactive = yes` every one the country has; a trait then goes only to the kinds of leader its `allowed_leader` in `common/traits.txt` names |
| `change_leader_skill = { leader = 1001 value = 1 }` | up or down, between 0 and 12. `all` and `include_inactive` as above |
| `set_technology = { name = infantry_activation level = v }` | puts the level there, up or down, whatever the year and the requirements |
| `change_law = war_economy` | puts the law in force, free and without asking its `allow`. One the country may not have can be taken back by the game |
| `add_nukes = 2` | nuclear bombs; below nought takes some away |
| `add_convoys = { transports = 10 escorts = 5 }` | the same for convoys. Either may be left out |

The lines these write in an option's tooltip are `OPENHOI_EFFECT_...` in `localisation/openhoi/texts.csv`; one that would
change nothing writes none. The arithmetic of variables is never shown. OpenHOI3's `docs/mechanics/effects.md`, section 10,
has every rule.

### Conditions

| Condition | What it asks |
| --- | --- |
| `check_variable = { which = X value = v }` | the original's, at least that much; the value may be another variable here |
| `check_variable = { which = X min = v max = v }` | from `min` to `max`, **both included**; either may be left out. In place of a check for the one and a `NOT` around a check for the other |
| `minister_of_security = prince_of_terror` | whether the minister in that post is of this type, a name of `common/minister_types.txt`; for any post of `common/government_positions.txt`. A number is a minister's id, as in the original |
| `lost_unit = "Bismarck"` | in an event of `on_unit_lost` alone: whether the brigade, ship or wing lost has this name, upper and lower case and all |

### A decision against a country

One decision in place of a copy for each country. It is listed once for every country it may be taken against:

```
buy_metal = {
	potential = { NOT = { has_country_flag = no_trade } }
	target = { limit = { metal = 2000 NOT = { war_with = THIS } } }
	allow = { money = 50 }
	effect = {
		metal = 500
		money = -50
		FROM = { metal = -500 money = 50 }
	}
}
```

    buy_metal_title;Buy metal from $FROMCOUNTRY$;;;;;;;;;;;;;x

- **`potential`** is asked once, of the country that takes the decision, before any target is looked for. There is no `FROM` in it.
- **`target`'s `limit`** is asked of every other country that owns a province, in that country's scope. `THIS` in it is the
  country that takes the decision.
- **In `allow`, in the effects and in the texts the target is `FROM`**: `$FROMCOUNTRY$` in `_title` and `_desc`.
- **The AI** is asked about each target separately: in `ForeignMinister_EvaluateDecision(minister, decision, scope)`,
  `scope:GetTarget()` is the target's tag. A country's AI script that scores by the decision's name gives every target the same.
- Taking the decision out of the alert does so for all its targets.
- A country's history and `common/openhoi_headless.txt` cannot take such a decision.
- **Keep most countries out with a cheap `potential`**: the `limit` is asked of about a hundred countries, for each country,
  every day.

### Modifiers that go with a variable

In `common/triggered_modifiers.txt`, one modifier in place of a ladder of them:

```
research_labs = {
	potential = { check_variable = { which = research_lab_count value = 1 } }
	trigger = { always = yes }
	scale_by = research_lab_count
	research_efficiency = { 1 = 0.02 10 = 0.20 50 = 0.65 }
	icon = 3
}
```

- Each pair is a figure of the variable and the value there. **Between two the value lies on the straight line**: 0.10 at
  5 labs here. Above the last figure it stays at the last value.
- **At 0 it is worth nothing**, unless a pair gives 0 a value.
- A modifier with one number, `ic = 0.05`, may stand beside and does not change with the variable.
- `scale_by` goes in this file alone, and not in event modifiers.
- The Strategic Effects window shows what the country has at the moment.

### More on_actions

In `common/on_actions.txt`, written as the others are. **Each fires every event of its list whose trigger holds**, where the
original's fire only the first:

| on_action | When | Scope |
| --- | --- | --- |
| `on_unit_lost` | a brigade, a ship or an air wing is destroyed - not disbanded, merged or removed by an event | its owner, in the province where it was |
| `on_province_captured` | a province is taken by force | who took it, in the province; `FROM` is who held it |
| `on_monthly` | at the start of each month, for every country that owns a province | the country |

- Give an `on_province_captured` event a trigger that narrows it down, `province_id = 1409` say: **without one it fires
  thousands of times in a war**.
- The events are `is_triggered_only = yes`, as those of every on_action.
- Two more, for a province that is surrounded, are in a file of their own:
  [Events for a province that is cut off](#events-for-a-province-that-is-cut-off).

A condition's line in a tooltip is `OPENHOI_CONDITION_...` in `localisation/openhoi/texts.csv`, with `_NOT` after it inside
a `NOT`. OpenHOI3's `docs/mechanics` has every rule: `triggers.md`, section 9; `events.md`, sections 8.1 and 9.1;
`modifiers.md`, section 5.1.

### A fixed price in an order of battle

`fixed_build_cost` and `fixed_build_time` in a `military_construction` or a `building_construction`:
[Units in the production queue](../script/oob.md#a-fixed-price).

## Events for a province that is cut off

`common/openhoi_on_actions.txt` fires a `province_event` for such a province on its first day and every seven days
after, in two kinds, each with a condition that says for how many days at least it has lasted:

| on_action | condition | the province |
| --- | --- | --- |
| `openhoi_on_province_encircled` | `openhoi_days_encircled = 14` | it is connected to no supply depot and its pocket has no working port, whatever its troops still carry: `on_encirclement`'s test, repeated |
| `openhoi_on_province_sieged` | `openhoi_days_sieged = 14` | enemies hold the land around it and nothing beside it is its own side's; a port or a capital too |

THIS is the country that holds the province, FROM the enemy that holds most of the land around it. The conditions can be
used in any trigger. The file itself says the rest, and OpenHOI3's `docs/mechanics/events.md`, section 8.2, all of it.

## Units an event brings

`load_oob` puts every unit where its file says, in a surrounded city too. `load_oob_openhoi` does the same and can put
them elsewhere:

```
load_oob_openhoi = {
	file = SOV/Artillery_Divisions_2-13_1942_Dec.txt
	relocate = {
		from = any
		trigger = {
			or = {
				openhoi_days_sieged = 1
				openhoi_days_encircled = 1
				controller = { not = { tag = this } }
			}
		}
		to = 6708 # Kuybyshev
		to = 8211 # Sverdlovsk
	}
}
```

- `from`: the provinces of the file it is about, `any` for all of them or a number such as `1409`. Several may be given.
- `trigger`: asked of each such province; the country that holds it is asked with `controller = { ... }`. The line
  `controller = { not = { tag = this } }` is a province the country does not hold: leave it out where the units are meant to
  appear in an enemy's province. Without a trigger the units are always moved.
- `to`: where the units go instead, the first that can be used. It has to be held by the country and neither sieged nor
  encircled; an air unit also needs an air base there. `to = { province = 6708 trigger = { ... } }` asks a trigger of its
  own in place of that. If none can be used, the units stand where the file says.
- `relocate` may be given several times, and the first that fits a province counts. Without any, it is a `load_oob`.

Fleets, units aboard ships or planes, units landing on a coast and what the file adds to the build queue are never moved.
The option's tooltip names the provinces the units would really stand in. The events that form Soviet units in
Moscow from November 1942 to January 1943 use it, in `events/Soviet_Events.txt`. OpenHOI3's `docs/mechanics/units.md`,
*load_oob_openhoi*, has the rest, and BiceValidator checks the file, the provinces and the keys.

## Lines the engine writes, in the mod's words

What BiceLib adds to the original's tooltips in hard-coded English, OpenHOI3's enhanced mode writes from
`localisation/openhoi/texts.csv`. **A line is switched on by its text being there**: take a key out and the
original's text shows. So these are no fixes and are not named in `common/openhoi_enhanced.txt`.

| what | keys | on the original |
| --- | --- | --- |
| a leader's skill with his highest, in the leader window | `OPENHOI_LEADER_SKILL` (`$SKILL$`, `$MAX$`) | `Leaders.activateLeaderListShowMaxSkill` |
| what a `load_oob` file would do, in an option's tooltip | `OPENHOI_LOAD_OOB_...`, about twenty-five; `OPENHOI_LOAD_OOB_UNITS` switches it on. A kind of unit with its article is a key each, `OPENHOI_LOAD_OOB_KIND_CORPS` | `EffectTexts.activateLoadOobDetails` |
| a land unit's summed figures and its damage, in a battle's tooltip | `OPENHOI_BATTLE_STATS_...` and `OPENHOI_BATTLE_DAMAGE_...`, thirteen; `OPENHOI_BATTLE_STATS_BASE` switches it on | `Tooltips.activateCombatUnitStats` |
| whether a design may be dropped by parachute, in the division designer | `OPENHOI_DESIGNER_PARADROP_YES`, `_NO` (`$WEIGHT$`), `_BLOCKER` (`$NAME$`) | `Tooltips.activateParadropLine` |
| what a combined arms group gives, on its icon | `OPENHOI_DESIGNER_CA_BONUS` (`$VALUE$`), `_BONUS_TECH` (`$TECH$`), `_BASE`, `_NOT_BASE` | `Tooltips.activateCombinedArmsLine` |
| the two lines of a scrolled tooltip | `OPENHOI_TOOLTIP_MORE_ABOVE`, `OPENHOI_TOOLTIP_MORE_BELOW` (`$COUNT$`); a yellow `...` without them | `EffectTexts.activateTriggerScroll` |

Two more need no key of their own, because BlackICE's texts already ask: `KILL_LEADER_EFFECT` is filled with
`$UNIT$`, `$LOCATION$` and `$WHERE$`, and `MANPOWER_DETAILS_IRO` with `$LAND$`, `$AIR$`, `$NAVY$`, `$ROTATION$`,
`$ROTATIONCOST$`, `$ATTRITION$` and `$TRICKLEBACK$`, as BiceLib fills them on the original.

Where they differ from BiceLib's: the `load_oob` text counts off the engine's own reading of the file; a battle's
damage is what was really taken off a unit, for strength as for organisation, and is kept in the save with the
manpower figures; a tooltip of any kind scrolls and says what is left below as well.

## Interface elements and their texts

What OpenHOI3 draws for its enhanced mode, the mod declares - elements in `.gui` files, words in localisation. The
engine supplies neither: an element that is not declared is not there, and a text with no entry shows as its key.

- **`.gui` files for the engine go in `interface/openhoi/`.** OpenHOI3 reads that folder after `interface/*.gui`, and
  only in the enhanced mode. They do **not** go in the files the original reads: a new sub-window added to
  `settings.gui`, say, the original would draw, and never hide.
- **The original never opens a subfolder of `interface/`, `localisation/` or `script/`.** Read off the executable
  (`reversing/findings/FINDINGS-guifolders.md`): it lists one folder and drops the directories in it, and `script/` it
  does not list at all - a Lua file there is opened only by a `require` that names it. That is what makes the three
  `openhoi` subfolders safe, whatever is in them. A `require` of a file in one is written with a slash,
  `require('openhoi/x')`; with a dot the original would not find it.
- **Never a new element kind in a `.gfx` file the original reads.** An element kind it does not know inside
  `spriteTypes`, `objectTypes` or `lightTypes` makes it write through a null pointer while it loads. In a `.gui` file
  an unknown kind at the top of `guiTypes` is stepped over, but one inside a window breaks that window. New kinds
  belong in `interface/openhoi/` only.
- **Element names are the contract**, as in the original's own files: OpenHOI3 finds an element by its name. Where it
  stands, its font and its sprite are the mod's to change; its name is not.
- **Texts go in `localisation/openhoi/*.csv`**, in the form of every other table. OpenHOI3 reads that folder after
  `localisation/*.csv`, and only in the enhanced mode; the original does not read it. Keys carry the prefix
  `OPENHOI_`.

**The decision list's alert tick** (`interface/openhoi/decisionalert.gui`, window `openhoi_decision_alert`, a
`checkboxType` named `alert` on the original's `GFX_checkbox_square`): OpenHOI3 puts one into every row of the
diplomacy screen's decision list, left of the "?". Ticked, the decision counts for the "decisions available" alert;
unticked, the alert passes it over, and the decision is offered and taken as before. A click switches one decision, Ctrl+click every decision the list shows. All count until
unticked; what is unticked is the country's, shared by everyone who plays it, and is kept in the save. **It is not in
`diplomatic_decision_entry` itself** (`interface/country_diplomacy.gui`), where the original would draw it as a dead
box; that entry carries a comment saying so, and the row's x = 305 to 326 is the tick's - move the window's position
with the row if the row is laid out anew. Its texts are `OPENHOI_DECISION_ALERT_ON`, `_OFF` and `_ALL` in
`localisation/openhoi/windows.csv`.

**A design's own division names** (`interface/openhoi/divisionnames.gui`): a box over the design's brigades in the
division designer shows what the next division ordered will be called, by the country's own names or the player's. Its Edit
button opens the window the player's are set up in: a text such as `#. Sturm-Division`, which gives `1. Sturm-Division`, `2.
Sturm-Division` and so on, and the number to start with. The window says what else can be written. The names are kept with the
template chosen. The words are `OPENHOI_DIVISION_NAMES_...` in `localisation/openhoi/texts.csv`; without the windows divisions
are named as ever. Both are drawn by `interface/openhoi/ui/builders.ui`: the box a card under the division's picture, in compact a line in
that part's head, the window in the middle of the veiled screen as the yes-or-no dialogs are.

**The restructuring window** (`interface/openhoi/restructure.gui`, since 2026-12-13): with three or more of the
player's units selected in one province - divisions and headquarters, or fleets, or air units - OpenHOI3 makes the
multi-unit panel's reorganise button live, which the original greys for more than two, and brings up
`openhoi_restructure_window`. On the left what the units hold, a line a brigade type; a click puts it into the
template in the middle; on the right how many units of that template to form, what that would do, and the button.
The units that already hold most of the template become it and keep their names and leaders; what is left over stays
where it is or goes to another selected unit with room. Three things are the mod's:

- **The window and its two kinds of line** (`openhoi_restructure_entry`, `openhoi_restructure_template_entry`): the
  file's own comments list the element names. Without all three there is no restructuring.
- **The lines' colours** are not kept here at all: a line's button says `color_of = "GFX_brigade_listbutton"`, and
  a line of the Nth group of `common/combined_arms.txt` is painted in the colour of the brigade builder's own
  picture for it, `GFX_brigade_listbutton<N>` (`interface/country_production.gfx`). **A group added there needs only
  that sprite**, which the builder wants anyway; a picture changed changes both windows.
- **The words**: `OPENHOI_RESTRUCTURE_...` in `localisation/openhoi/texts.csv`; `OPENHOI_RESTRUCTURE_SUMMARY` takes
  `$FORMED$`, `$KEPT$`, `$NEW$`, `$MOVED$`, `$LEFT$`, `$SPARE$` and `$EMPTIED$`.

The tick "Group the division headquarters" takes every brigade of a combined arms group that says `base = yes` as one
line - the four headquarters groups here, some 825 unit types - and a place of the template for such a group is filled
by any brigade of it. A brigade whose type says `is_buildable = no`, and the first brigade of a corps or anything
higher, are never moved and are in no list. The rules are in OpenHOI3's `docs/mechanics/restructure.md`.

Above the button, `destination` with `destination_previous` and `destination_next` chooses a neighbouring province:
the units of the template are ordered there as soon as they are formed, as a click on the map would order them, and
what is left outside the template stays. The buttons step through "Stay here" (`OPENHOI_RESTRUCTURE_STAY`) and each
neighbour the units may step into, round the compass. Hidden for air units.

**The decision list's groups** - OpenHOI3 has them since 2026-12-08; **BlackICE declares none yet**, so its list is
the flat one. A mod turns them on by declaring a header, the window `openhoi_decision_group`, in a file of
`interface/openhoi/`: a `toggle` button that folds the group, a `name` text and optionally a `count` text and an
`alert` button, the whole group's tick. OpenHOI3 puts one above each group of the list. Three things go with it:

- **A decision names its group in its own block: `openhoi_category = <id>`.** One word, in the decisions' own files -
  a `key = value` the original steps over (*What a file read by both engines may hold*, rule 1), so never a block. A
  decision that names none is listed under its file's name.
- **`interface/openhoi/decision_categories.txt`**, optional, orders the groups: a `category = { id = <id> }` for
  each in the order wanted, `collapsed = yes` in one that starts folded, `fallback_category = <id>` for the decisions
  that name none, and `group_quiet_at_bottom = yes` to gather the unticked decisions in one group at the bottom.
  It is no part of a game or its checksum.
- **The texts**: a group's title is `OPENHOI_DECISION_CAT_<ID>`, the id in capitals; the bottom group's
  `OPENHOI_DECISION_GROUP_QUIET`; the group tick's tooltip `OPENHOI_DECISION_GROUP_ALERT_ON`, `_MIXED`, `_OFF` (with
  `$COUNT$`) and `_HINT`; the fold button's `OPENHOI_DECISION_GROUP_TOGGLE_HINT`.

The element names, a sample of the window and the rest are in OpenHOI3's `docs/mechanics/events.md`, section 12. The
validator knows the key and the file where `"openhoi": true` (`tools/BiceValidator/README.md`, *OpenHOI3*).

The first of them is the game options: `interface/openhoi/gameoptions.gui` declares the window `openhoi_game_options`,
which OpenHOI3 makes as a part of the Game tab of the options window - rows below the autosave interval, for a save
before the month ends, a save on a timer, scrolling at the screen's edge and where event windows and message popups
come up - and `localisation/openhoi/options.csv` holds their words. The file's own comments list the element names.
What the player chooses is kept in `openhoi_settings.txt`, not in `settings.txt`, which the original reads and
rewrites. Below them is the multiplayer port, an edit box that takes digits; it is kept as `openhoi3_port` in
`settings.txt`, a key of OpenHOI3's that the original passes over.

The Video tab has a row of the same kind: `interface/openhoi/videooptions.gui` declares the window
`openhoi_video_options`. Under the refresh rate is "Display", the display the game is on, stepped round the displays
by its arrows - "1: 2560x1440" and so on, from `OPENHOI_OPT_ADAPTER_PRIMARY` and `_OTHER` - and kept as `adapter` in
`settings.txt`, the original's own key, which it reads as it starts and no window of its sets. The interface's theme is
under it (`interfaceoptions.gui`).

**The Accessibility tab** is OpenHOI3's own, a fifth beside the original's four: `interface/openhoi/accessibility.gui` declares
its key and its window, and every row that helps somebody who sees badly or cannot bear motion stands there and nowhere else.
How large the interface is drawn, 50% to 150% (`ui_scale` in `openhoi_settings.txt`; with that slider declared the
Video tab's "Use Counters" box is put away, a setting OpenHOI3 does not take, since it always shows counters), how close its rows stand, the map
in the original's colours, the game's mouse cursors or the system's arrow (`game_cursors`). Then what moves:
**"Interface animation speed"** (`interface_animation_speed`), from 25% to 200% of what our files say, 100% until the player moves
it, and off at its left end, which stands the whole interface still - nothing in our `.ui` and
`.shade` files has to say or do anything for it: OpenHOI3 ends every declared motion as it begins, stands the shaders' `time`, and
leaves a `pulse` lit at its brightest (its `docs/mechanics/uilanguage.md`, section 14.2) - and the sway, the camera's
own sway (`camera_sway`, 10% until the player moves it: `maplook.txt`'s `turn_sway` is what it gives at 100%), the map dragged by the right
button held (`right_drag`, on until unticked; a right click orders as ever), the units' travel, the battles on the map and the allies'.

**The Audio tab** has under its three volumes each sound of the game by itself (`soundoptions.gui`), in the groups
`interface/openhoi/sounds.txt` gives, each opened to its sounds - the same volumes the utility's Sound Volumes page sets.

To make room for these rows, `interface/settings.gui` stands the options box 24 pixels higher than it was, in both its
windows - the in-game menu's and the main menu's - puts the Video tab's rows from the window mode on 40 further down,
and Apply and Back 40 further down. The two frames, `gfx/interface/settings_bg.dds` and `frontend_settings_bg2.dds`,
are 64 pixels taller than they were, a band of their middle stretched, so that each reaches Apply and Back as before.
The in-game menu's picture behind them, `gfx/interface/menu.dds`, is 40 pixels taller the same way - the dark under the
wave stretched - so that it still reaches below the buttons; it is stored uncompressed now, as the frames are. The
original draws the same box, frames and picture, with gaps where OpenHOI3's rows stand.

Everything of the interface is drawn smaller or larger with that scale but what `interface/openhoi/unscaled.gui`
lists under `openhoi_unscaled`: the main menu's backdrop, the picture behind the country screens and the haze over
it. Those are made to fill a screen and keep the size and place they have at 100%. A new full-screen backdrop is
added to that list by its element's name; a name nothing has is reported in OpenHOI3's validation log.

## Windows of the mod's own (the utility)

On OpenHOI3 the utility is windows drawn with **Dear ImGui**, as BiceLib's overlay is - but by the mod's own Lua,
with nothing compiled. The **Insert** key shows one window: a tab along its top for each group of pages, the
tab's pages listed down its left side, and the page chosen there on the rest of it. Nothing lists the pages or the
tabs in one place: **a page is there because its file is**, and a tab is there because a page names it - so a submod
adds a page, or a whole tab, by adding its own file.

| | where |
| --- | --- |
| the page | a `.lua` file in `script/openhoi/windows/` or a folder below it - OpenHOI3 takes every file there |
| its texts | a `.csv` in `localisation/openhoi/` |

**The pages are kept in a folder for each tab**: `script/openhoi/windows/country_info/`, `.../inspector/`, and so
on as tabs gain pages. The folders are for our own order only - OpenHOI3 walks them all and reads nothing from a
folder's name; the tab a page stands under is the `group` its table gives. A submod replaces a page by shipping a
file at the same path, and two folders may each hold a file of the same name.

The page's file returns a table:

```lua
local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise

return {
	title = "OPENHOI_WIN_FLAGS",             -- localisation key of its name, in its tab's list
	order = 20,                              -- its place in that list, lower first
	group = "OPENHOI_WIN_GROUP_INSPECTOR",   -- localisation key of the tab it stands under
	group_order = 40,                        -- where that tab stands among the tabs, lower first

	Collect = function(player)      -- reads the game; answers whatever the page will show
		return { flags = OpenHOI3.CountryFlags(player) }
	end,

	Draw = function(data, player)   -- draws it, every frame
		if data == nil then return end
		for _, name in ipairs(data.flags) do
			ImGui.Text(name)
		end
	end,
}
```

Pages naming the same `group` key share a tab. The tabs stand in the order of the lowest `group_order` any of
their pages gives, as the overlay's do: Setup 10, Country Info 20, Game Info 30, Inspector 40, Stats 50, Options 60,
Help 70, Debug 80. Only the page being looked at runs.

**`Collect` reads the game; `Draw` only draws.** That split is the one rule to keep in mind:

- `Collect(player)` is called when the page is chosen and every two seconds while it is shown, and never while the game
  is working through its hours. Whatever it returns is kept and handed to `Draw`.
- `Draw(data, player)` is called every frame. It is given **no game to ask** - calling one of the game's classes
  there is a Lua error, which the page's window then shows in place of the page until the next `Collect`. Anything
  of the game a page shows has to be in `data`.

What is declared `local` at the top of the file is the page's own state and is kept between frames: the text of a
filter box, a ticked checkbox.

**The widgets** are under `OpenHOI3.ImGui`, by the names Dear ImGui gives them: `Text`, `TextDisabled`,
`TextWrapped`, `TextColored`, `Separator`, `SeparatorText`, `SameLine`, `Spacing`, `NewLine`, `SetNextItemWidth`,
`Button`, `SmallButton`, `Selectable`, `CollapsingHeader`, `Checkbox`, `InputText`, `InputInt`, `SliderInt`,
`SliderFloat`, `Combo`, `InputTextMultiline` (a box of text that can be copied), `GetContentRegionAvail`,
`BeginPanes` (columns with a divider to drag, ended by `EndTable`), `ImageSize` / `Image`, `IsItemActive`,
`IsWindowFocused`, `IsKeyPressed`, `SetScrollHereY`, `SetClipboardText`,
`BeginDisabled` / `EndDisabled`,
`IsItemHovered`, `SetTooltip`, `BeginTable` / `TableSetupColumn` / `TableHeadersRow` / `TableNextRow` /
`TableNextColumn` / `EndTable`, `BeginTabBar` / `BeginTabItem` / `EndTabItem` / `EndTabBar`, `BeginChild` /
`EndChild`, `TreeNode` / `TreePop`, `PushID` / `PopID`. A widget that holds a value answers `changed, value`:

```lua
local changed, typed = ImGui.InputText(L("OPENHOI_WIN_FILTER"), filter)
if changed then filter = typed end
```

More are added as pages need them. The window itself - title bar, close box, where it stands, its size - is the
engine's; a page draws what is inside. If a page forgets an `EndTable`, or fails half way through one, OpenHOI3
closes what was left open, so a mistake shows as an error in the page's window and not as a crash.

**Every text comes from the localisation**, through `OpenHOI3.Localise(key)`; the window's own title is the key
`OPENHOI_WINDOWS_MENU`.

What OpenHOI3 gives a page to read the game with, beyond the game's own Lua classes: `OpenHOI3.CountryFlags(tag)`,
`OpenHOI3.GlobalFlags()`, `OpenHOI3.CountryVariables(tag)`, `OpenHOI3.CountryModifiers(tag)` and
`OpenHOI3.Conversion(tag)`. More will come page by page.

**A page that lists things and shows the chosen one** notes the choice in a `local` while drawing and calls
`OpenHOI3.Refresh()`: OpenHOI3 then runs its `Collect` again at once, where the chosen thing's figures are read.
Until the answer is for the choice now made, the page draws a "Loading..." line. `game_info/traits.lua` is the
commented example.

**The pages share `script/openhoi/pagekit.lua`** - the filter box, a filtered table, a filtered list with a chosen
row, a box of text - taken with `local Kit = require('openhoi/pagekit')`. It stands beside the `windows` folder and
not in it, because every file below `windows` is taken for a page.

**The data behind the pages is the same on both engines.** `BiceLibGui.<Page>.<Function>` in
`script/utility_imgui/` and `BiceData` in `script/utility_data/` parse the mod's files and ask the game's Lua
classes; on the original BiceLib's overlay draws what they answer, on OpenHOI3 a page under `script/openhoi/windows`
does. So a change to what a page shows is made once, there, and a page file holds only its drawing. Where such a
function needs what BiceLib reads out of the running game, it asks OpenHOI3 for the same thing in the same shape
when `OpenHOI3` is there: `BiceLibGui.Generals.Details` asks `OpenHOI3.LeaderDetails(id)` for a leader's unit and
province, and `BiceLib.Leaders.getLeaderDetails` on the original.

| tab | pages on OpenHOI3 so far |
| --- | --- |
| Country Info | Country Modifiers, IC Days, Puppets, Strategic Res., Resource Conversion, Strategic Trades, Global Market, National Focus, Minister Buildings, Trade AI, Prod. Sliders AI, LS Sliders AI |
| Game Info | Traits, Generals, Modifiers, Techs, Units, Unit Models |
| Inspector | OOB Browser, OOB Report, Combat Reports, Active Flags, Global Flags, Active Variables, Active Event Modifiers, Province Buildings |
| Setup | Country, Misc |
| Stats | Setup, Statistics |
| Options | Utility Options, Sound Volumes |
| Help | Misc, Ministers + Buildings, National Focus |
| Debug | Engine Profiler, Memory, Engine Fixes, Rule Choices, Random Seed, Logs, UI Fonts |

**Engine Profiler** (`script/openhoi/windows/engine/profiler.lua`) is a page for OpenHOI3 alone, with nothing like
it on the original: how long the game's hours take, step by step - an ordinary hour, an hour that turns a day, the
last 240 hours as a line, every step of the engine's hour by the engine's own name with its parts under it - a
table sorted by the heading clicked (`BeginSortedTable`), the steps among themselves and each step's parts - the
orders the hours run by kind - and what the program says of itself: frames a second, memory, what is drawn. A
second tab, **The decisions taken**, splits the orders' one line `CExecuteDecisionCommand` by the decision: how
many orders to take it ran and how many were then taken, their time and its share of the hours', how much of it
went on asking whether the decision may be taken - its `potential` and `allow` - against running its effects, the
time an order and the longest single one; a decision stands by its name in the script, its title in the tooltip,
and the filter finds it by either. On an engine older than that list the tab says no order has run. It
reads `OpenHOI3.Profile.Read()`; the timing starts when the page is first opened and runs until its Stop. Its
folder is `engine` and not `debug` because the repository's `.gitignore` leaves every folder called `Debug` out.

**Memory** (`script/openhoi/windows/engine/memory.lua`) is for a game whose memory climbs: what the program holds
right now - its own memory and what of it is in physical memory, the collector's heap, the video memory, the
engine's objects - read again twice a second, also while the game is paused, and a button, **Write memory report**,
that writes `memory-<time>.log` into the logs folder and shows where it went. The report says what the memory is
made of: the address space summed up, the engine's objects and nodes by class, the textures by size, the Lua
states. Under the button the page names **the ten kinds of engine object there are most of and the ten largest
single objects** whose size can be told - images, textures, meshes, Lua states - counted when the page is first
shown and again on **Count again**; a report holds the same two lists. It reads `OpenHOI3.Memory.Read()` as it
draws and calls `OpenHOI3.Memory.Objects()` and `OpenHOI3.Memory.Report()` on a press, none of which asks the game.
The engine writes the same figures into `openhoi3.log` every five minutes by itself, and a report by itself where
its memory reaches twelve gigabytes, so a player who never opens the page still has both to send.

**Engine Fixes** (`script/openhoi/windows/engine/fixes.lua`) lists every fix of the enhanced mode with a tick box
that switches it on or off **in the game being played** - for trying a fix against the game without it. It reads
`OpenHOI3.Rules()` and gives the engine's order `OpenHOI3.SetFix(name, on)`. A change holds at once, also while the
game is paused, and is saved with the game; `common/openhoi_enhanced.txt` is not touched and stays what a new game
starts with. Between several machines **only the host** may switch a fix, and the page says so on the others. Two
fixes act only as the files are read (`unit_figure_decimals`, `tech_repair_cost`) and are shown greyed: those are
set in the file and need a restart. What each fix does is a text of `localisation/openhoi/windows.csv`,
`OPENHOI_FIX_` and the fix's name in capitals - **a new fix of the engine's needs its line there**, or its row has
a name and no description.

**Rule Choices** (`script/openhoi/windows/engine/choices.lua`) does the same for the rules that are the mod's choice
and no fix (*Rules that are the mod's choice*, above): every choice with a tick box that switches it on or off in
the game being played. It reads `choices` of `OpenHOI3.Rules()` and gives the engine's order
`OpenHOI3.SetChoice(name, on)`. **A choice is off, the original's rule, unless it is ticked** - the other way round
from a fix - and every one can be switched; none needs a restart. As on Engine Fixes a change holds at once and is
saved with the game, only the host may make it, and `common/openhoi_enhanced.txt` is not touched: what it names
under `with` is what a new game starts with. What each choice does is a text of `localisation/openhoi/windows.csv`,
`OPENHOI_CHOICE_` and the choice's name in capitals - **a new choice of the engine's needs its line there**.

**Random Seed** (`script/openhoi/windows/engine/seed.lua`) shows the seed the game being played rolls from and seeds
it again, for testing by hand: a game's rolls follow from its seed and the order they are made in, and a save keeps
both, so a battle played again from one save goes the same way every time. **Reseed** draws a seed at random;
a seed typed into the box - a whole number from 0 to 4294967295 - can be given again to see the same rolls twice.
It reads `OpenHOI3.Seed()` and gives the engine's order `OpenHOI3.Reseed(seed)`, which carries the seed to every
machine playing and into a recording, so a replay plays it back; only the host may give it.

**Logs** (`script/openhoi/windows/engine/logs.lua`) shows every line the engine logs, from its start - what
`openhoi3.log` and `openhoi3_validation.log` in the logs folder are given - in one list that follows the newest line
while it is scrolled to the bottom. Each line has its time and is coloured by its kind: info, warnings, errors,
problems (faults in the game's or the mod's files, each with its file and line) and script - **what the mod's own
scripts send with `Utils.LUA_DEBUGOUT`**, which on OpenHOI3 hands each line to the engine's `OpenHOI3.Log(text)`
beside writing it to `lua_output.txt`. Those lines are kept in memory with the rest and are in neither log file.
A tick box for each kind, with its
count, shows or hides it; Filter keeps the lines holding a text and Exclude hides those holding another, both
without case; Clear hides what was logged so far, Show all brings it back, and Copy puts the lines shown on the
clipboard. A line of several - an engine error with where it was raised - shows its first, the rest in its tooltip.
It reads `OpenHOI3.Logs.Read()` as it draws, which asks no game. The engine keeps the last 100,000 lines; a start of
BlackICE gives some 32,000, nearly all of them problems. Its texts are `localisation/openhoi/logs.csv`.

**UI Fonts** (`script/openhoi/windows/engine/uifonts.lua`) shows which element of the game's interface is under the
mouse, and draws an element's text in another of the fonts the interface files declare - to see how a window reads
in a font before its `.gui` file is changed. While the page is open it lists every element under the mouse, the
furthest back first, with its kind, its font, whether it is the one a click goes to, and the file and line that
declare it; the one a pick would take - the frontmost that draws text - is marked and named at the mouse. Over the
utility's window the list holds what was under the mouse last. **Pick on the interface** makes the next click on
the interface pick the element under it, pressing nothing (a right click or Escape gives it up); a row of the list
picks one too. For the element picked it shows its text, its font and its file's font, the fonts with a filter, and
**Use this font** - for it alone, or with **Every element of this name** for each element of its name on screen.
**Restore all** gives every changed element its file's font back. A change is the screen's alone: not saved, not
sent to the other players, and gone when the element is made again - its window closed and opened. A text box keeps
its file's size and cuts a font too large for it. It reads `OpenHOI3.Interface`, which asks no game. Its texts are
`localisation/openhoi/uifonts.csv`.

**The Inspector's larger pages.** On the original BiceLib reads these out of the game's memory; on OpenHOI3 the
engine gives the same things to the mod's Lua:

- `OpenHOI3.ProvinceDetails(id)` answers what `BiceLib.GameInfo.getProvinceDetails` answers, in the same shape and
  scale, and `BiceData.ProvinceBuildings.Details` asks whichever is there. Province Buildings is otherwise the
  mod's own data, as on the original.
- `OpenHOI3.OrderOfBattle(tag)` answers every unit of a country with the unit over it, its leader, what it gets
  and uses of supplies and fuel, and its regiments. `script/openhoi/pageoob.lua` makes the tree and the counts
  from it, for the OOB Browser and the OOB Report. It is read on Refresh and when the selected country is
  another, not on a timer.

As on the overlay, the browser's tree draws a unit missing a commander in red and every formation above one in a
dimmer red (`ImGui.PushStyleColor`), a division of exactly one regiment taking none and so missing none - the rule
both pages count by. Its "Move to" centres the map on the unit chosen (`OpenHOI3.Map.CentreOn`), greyed for a unit
in no province. Not carried over: the Auto boxes.

**The Inspector's last three pages, as decided on 2026-11-22** (OpenHOI3's `docs/enhanced.md`, *Interface*):

- **Combat Reports** stays a page of the utility, and is built. On the original BiceLib catches every battle as
  it ends and keeps them in files under `script/combat_reports`, a campaign and its sessions told apart by the
  variables `bice_combat_campaign` and `bice_combat_session` of OMG. **OpenHOI3 keeps the record itself, in the
  game and in its save**, so the page needs none of that: it reads `OpenHOI3.CombatTally(tag, from_day, to_day)`
  and `OpenHOI3.LastCombats(tag, count)`, and a savegame loaded has its own record with it. Both sides of a battle
  are always named there, so the overlay's note on battles that "name only their winner" has nothing to say. The
  record begins with the first battle that ends in a game played on an OpenHOI3 that keeps it; the DLL's files
  are not read. The two OMG variables and `BiceLibGui.Combat` serve the original engine alone.
- **Unit Inspector** is not a page. On OpenHOI3 a click on the ribbon over a selected unit's brigades ("5
  Brigades") opens the brigade card's window with the figures of the entire unit. Its texts are the
  `OPENHOI_UNITCARD_*` keys of `localisation/openhoi/windows.csv`.
- **Statistics.** OpenHOI3 keeps the statistics itself, in the game and its save: every country's figures a value
  a day, where the lobby's rule "Collect statistics" is on (`interface/openhoi/lobbyrules.gui`). The Statistics
  page reads that record through `OpenHOI3.Statistics` and can write it out as the files the plotting tool reads;
  the Setup page is gone, and `script/utility/stats/stats.lua` collects nothing on OpenHOI3. The rules are
  OpenHOI3's `docs/mechanics/statisticsrecord.md`.
- **Native pages.** A page that names a `window` fills a window of the game's own interface with `OpenHOI3.Gui` in
  place of drawing itself: `script/openhoi/windows/country_info/prodsliders.lua` and `lssliders.lua` over
  `interface/openhoi/sliders.gui`, opened by the "Sliders AI" buttons on the production and technology screens,
  and `tradeai.lua` over `interface/openhoi/tradeai.gui`, opened by "Trade AI" under it on the production
  screen, with `script/openhoi/nativeform.lua` the form they share. They are no longer in the utility's menu on OpenHOI3.
  The rules are OpenHOI3's `docs/mechanics/nativepages.md`.
- **IC Spending.** Where the interface language is drawn, the production screen has Manual and Auto in place of the two arrows and the
  "Sliders AI" button, and Auto a window of settings: Custom - the Sliders AI's rules, a row a category in the order it is served -,
  Prioritize reinforcements or Prioritize production. `script/openhoi/icspending.lua` gathers and sets for both pages
  (`windows/country_info/icspending.lua`, `prodsliders.lua`); the variables are the Sliders AI's as they were, and what each category
  gets today is asked of `ProductionSliderShares` in `script/ai_production_minister.lua`, which sets the sliders each day. An older
  OpenHOI3 keeps the form (`script/openhoi/prodslidersform.lua`).
- **The tutorial, and the welcome.** In an enhanced game the help that the original shows as a chain of events - the
  Introduction/Help events of `events/IntroduceFeatures.txt`, 59999 and 59998 and the topics they open - is a window
  of its own: `script/openhoi/windows/bice/tutorial.lua` reads each topic's text (its event's `EVTDESC`) and picture,
  its title by `OPENHOI_BICE_TUT_<id>` of `localisation/openhoi/bice.csv`, and `interface/openhoi/ui/bice_pages.ui`
  draws them - the topics down the left, the chosen one at the right with its picture; Escape or the close key shuts
  it. It is opened by the tutorial key (a mortarboard) at the right end of BlackICE's readouts on the top bar's rail.
  A new game greets the player with `events/openhoi_welcome.txt` (59990, triggered only; its picture
  `gfx/pictures/events/openhoi_welcome.tga`, the old main menu's photograph, read by OpenHOI3 alone), which OpenHOI3
  fires once the camera has come down on the map: `opening_event = 59990` in `interface/openhoi/frontend.txt`'s
  `game_start`. Its text points a newcomer at the tutorial key. With them the help events are left out of an enhanced
  game: `Introduction_event_game_start` and `Introduction_event` of `decisions/OMG_Decisions.txt` and the covert
  operation `show_intro_help_event` of `common/covert_ops.txt` are gated with `NOT = { has_global_flag =
  openhoi_enhanced }`, and so is `new_utility_event_game_start`, whose event 1312 tells the player to press Insert for
  the utility, which is the BICE screen (F9) here. The original sees none of this: the welcome is never fired there,
  the global flag never set, and the help events come as before.
- **Built-in elements.** A `.gui` file of `interface/openhoi/` may give an icon or a button
  `built_in = { style = panel size = { x = 300 y = 120 } color = { r = 0 g = 255 b = 0 } }` in place of a
  `spriteType`: OpenHOI3 paints it, with no texture and no `.gfx` entry. The styles are `flat`, `panel`, `button`,
  `row`, `header`, `divider`, `frame` and `field`; `interface/openhoi/builtin_styles.txt` may change them or add
  more. In place of `color`, `color_of = "GFX_some_sprite"` takes the colour of that sprite's picture, so a colour
  that already lives in a texture is not written down a second time. `interface/openhoi/builtin_sample.gui` shows every one (`--window=openhoi_builtin_sample`). The rules are in
  OpenHOI3's `docs/mechanics/builtin.md`.
- **Tables in tooltips** - the battle unit tooltip's figures and damage, the production queue's cost block - are drawn
  by OpenHOI3 in seven more built-in styles, which the same `builtin_styles.txt` may change: `table_header`,
  `table_row`, `table_row_alt`, `table_group`, `table_total`, `table_rule` (its fill is the lines' colour) and
  `table_frame` (its border is the frame). They are translucent by default, to lie on the tooltip's dark background;
  colours take `a = ..` for that. OpenHOI3's `docs/mechanics/builtin.md`, section 8.
- **Custom Mapmode** is not a page. On OpenHOI3 a right click on the Infrastructure, Resources, Supply or Weather map mode
  button opens a list of what that mode can shade by instead - the weather's eight figures in colours of their own,
  shaded over the terrain or in full by the legend's `display` button; the windows are `interface/openhoi/mapmodes.gui`, the
  texts the `OPENHOI_MAPMODE_*` keys of `localisation/openhoi/windows.csv`, the rules OpenHOI3's
  `docs/mechanics/custommapmodes.md`. What stood here before:
- **Custom Mapmode** will not be a page either. It goes into the engine: a right click on a map mode's button
  opens a small list to choose from, as the unit upgrade selection does.

**Sound Volumes** (`script/openhoi/windows/options/sounds.lua`), under the Options tab, sets how loud each sound effect
is, one by one or a group at a time, with a button to hear it. It is a page for OpenHOI3 alone and reads and sets the
volumes through `OpenHOI3.Sounds` as it draws; the engine keeps them in `openhoi_settings.txt`. They come on top of the
effects volume of the game's own options and of the `volume` a sound has in `interface/sound.sfx`, which is where the mod
itself makes a sound quieter for everybody. Its texts are `localisation/openhoi/sounds.csv`: a sound's name is
`OPENHOI_WIN_SOUND_` and its name in capitals. **A sound added to `sound.sfx` shows up by itself**, under Other until the
page's list of groups names it. `buzzbeep`, `ding` and `nuke` are left out: the game never plays them.

**Utility Options** sets the window itself, through `OpenHOI3.Window`
while the page draws: `Key()` / `CaptureKey()` / `CancelCapture()` / `Capturing()` for the key that opens it,
`Theme()` / `Themes()` / `SetTheme(name)` for its look, `Scale()` / `SetScale(factor)` for its text size and
`ResetLayout()`. OpenHOI3 keeps the key and the look in `openhoi_settings.txt`; the text size is not kept. The
looks are the drawing library's three - dark, light, classic - and Army green, which OpenHOI3 draws in colours of
its own after the overlay's (olive panels, amber headings); the overlay's Grey is not there. The rest of the overlay's Options tab is elsewhere or not there:

- **Game Settings** (edge scrolling, where event popups appear) and **Custom Auto-Saves** are rows of the game's
  own Options window on OpenHOI3, declared in `interface/openhoi/gameoptions.gui`.
- **Crash reports** and the **debug console** are BiceLib's.

**The Help tab** draws the mod's own text (`BiceData.Help`) with `Kit.HelpPage`, and the national focuses' effects
by tier from `BiceLibGui.NatFocus.Effects`.

**The Stats tab.** Setup switches the mod's collection of statistics and edits its list of countries, through
`BiceLibGui.Stats` as the overlay does. Statistics reads the run's files itself - `<path>/<run>/<TAG>/<statistic>`
below the game's folder - and draws a line for each series ticked, with `ImGui.PlotLines`. Not carried over from
the overlay: every series in one plot, the dates under the mouse, and the button that starts
`visualizeStatisticCLI.exe`. A line goes from reading to reading at even steps, so days with nothing collected
take no room on it. **The collection itself (`script/utility/stats/stats.lua`, run from the ministers'
ticks) does not work on OpenHOI3**, so the Statistics page has nothing to read there. It is set aside, not mended:
see below.

**After the port, some pages move closer into the engine** (decided 2026-11-22; OpenHOI3's `docs/enhanced.md`,
*Interface*). The pages above bring the utility to OpenHOI3 as it stands on the original. Once that is done:

- **The custom sliders and the trade AI** - Prod. Sliders AI, LS Sliders AI, Trade AI - are to be part of the
  game's own production, technology and trade screens, not pages of a utility window.
- **Statistics** are to come from a record OpenHOI3 keeps itself, not from text files the mod's Lua writes a
  statistic a country a day.

Neither is designed yet. Until then those pages stay as ported.

**The country the pages report on is the one chosen on Setup > Country** - the Lua global `G_PlayerCountry`, as on
the original: this machine's alone, not saved, and following the country played until another is chosen. A page
takes it in its `Collect` with `player = Kit.Selected(player)`; the mod's data functions resolve it themselves.

Left out of the Setup tab on OpenHOI3:

- **Special**, the page that moves the 3D unit sprites of `gfx\anims` aside. It exists for the original's 32-bit
  address space, which loads them though the mod draws none; OpenHOI3 never loads them, and a page of a mod does
  not write into the game's folder.
- **Country's "BiceLib setup" section**, which reports BiceLib's own daily job and the HQ unit limits it sets in the
  original's memory. There is no such job on OpenHOI3.

As in the overlay: the divider between a list and its details is dragged (`Kit.BeginPanes`), and in a list that
was the last thing clicked Up, Down, Home and End choose a row. A picture is drawn with `ImGui.Image(path, width,
height)`, its size asked with `ImGui.ImageSize(path)`, the path below the game's folder as the mod's Lua has it.
Not carried over: the scrollbar across a sprite wider than its pane - "Fit" scales it down instead.

**A page that sets something through the mod's data functions** - a national focus, a puppet's focus, the three AI
forms - leaves the setting to them, as the overlay does: they post the game's own `CSetVariableCommand` through
`CCurrentGameState.Post`. That needs the game, which a page has only in its `Collect`. So the press is noted while
drawing and done at the next `Collect`, which is asked for at once:

```lua
if ImGui.SmallButton(L("OPENHOI_WIN_NATFOCUS_SET")) then
    Kit.Pend("natfocus", index)                       -- show what was asked for until the game answers the same
    Kit.Ask(function() source.Set(index) end)         -- done in Collect; Kit.Gather runs it
end
```

What is posted there OpenHOI3 sends as an order of the player's - it does not go straight into the game - so it
reaches the host in multiplayer. `Kit.Shown(name, actual)` answers the value to show and whether it is still on
its way. The three AI forms share `script/openhoi/pageform.lua`: values edited on the page, sent by Apply alone.

Not carried over on Country Info: the Refresh and Auto row (every page re-reads every two seconds while it is
shown, Global Market only when asked), a button's or a box's own colour (the focus a puppet has is greyed, a
priority used twice is marked with a red `!`). The two figures of Country Modifiers that BiceLib reads on the
original come from the engine here: Offmap IC from `OpenHOI3.OffmapIc` - what the country's own `ic` modifier adds
under the fix `offmap_ic` - and Trickleback from `OpenHOI3.Trickleback`, the share a battle applies.

**A page changes the game by giving an order**, as the player does - never by setting something itself. An order is
a function under `OpenHOI3` that OpenHOI3 names; the first is
`OpenHOI3.SetConversion(tag, which, own, per_day, keep, target)`. It asks the game nothing, so it is given from
`Draw`, on a button's press; OpenHOI3 posts it once the page is drawn and the game runs it with its other orders -
on every machine in multiplayer, and in a replay. The page gathers again a moment later and shows what came of it.
Keep what is typed in the page's own `local`s until a button sends it, so that half a number is never an order.

`script/openhoi/windows/inspector/flags.lua`, the Active Flags page, is the worked example, and is commented;
`globalflags.lua` beside it is a second page under the same tab, and `country_info/conversion.lua`, Resource
Conversion under Country Info, is the example of a page that gives orders.

**Resource conversion on OpenHOI3 is a setting of the country's own**, kept by the engine and in its save - not the
`zzDsafe_...` country variables BiceLib reads on the original (`docs/bicelib/features.md`). The rule is the same:
for each of the two conversions, whether the player sets it, how much a day, how much of the source to keep and the
level of the product to stop at, within what IC and technology allow. A country nobody plays converts as the game
always has.

## What a file read by both engines may hold

**These rules no longer bind**, since the mod is not played on the original any more. They explain why the older files are
written as they are.

Read off the original's own parser (`reversing/findings/FINDINGS-unknownkeys.md`, in the reverse engineering repository). The rules are not style:
each one is a way the original breaks.

1. **A new key in a file the original reads is `key = value`, never a block.** The original steps over an unknown
   `key = value` cleanly. It does **not** step over an unknown `key = { ... }`: the block's contents are read as if
   they belonged to the enclosing object, and its closing brace ends that object early. Everything after it in the
   object is lost, with no message.

   ```
   # safe in an event, a technology, a unit, a minister, a law, a .mod file
   new_engine_key = 3

   # breaks the object it sits in, on the original
   new_engine_key = { a = 1 }
   ```

2. **A new file under `common/` is safe.** The original opens the files there that it asks for by name and no
   others. That is why whole new tables for OpenHOI3 go in `common/openhoi_*.txt`, where they may use blocks freely.

3. **`common/defines.lua` takes new entries and new sections.** It is fetched by name through Lua, so an entry the
   original never asks for is never seen.

4. **Nothing new in a country's or a province's history.** There an unknown key is not dropped: it is taken for the
   name of something - a building, a technology - and acted on.

5. **A new key must not be the name of anything the mod declares.** Before the original gives up on a key it tries it
   as a building, a technology, a unit type, a terrain and more. A new key called like one of those is that thing.

6. **A new condition needs a gate.** A condition the original does not know is dropped, and a dropped condition is
   an *absent* one: an `AND` holding only it is true. So script that leans on a new condition would fire on the
   original where it must not. It has to stand beside a condition the original answers false and the enhanced mode
   answers true - a gate. **The gate is `has_global_flag = openhoi_enhanced`** (since 2026-11-30): OpenHOI3's
   enhanced mode answers it true without the flag being set, and the original false, nothing there setting it.

   ```
   trigger = {
       AND = { has_global_flag = openhoi_enhanced  new_condition = yes }
   }
   ```

   Put the new condition only inside such an `AND`, never alone and never under `OR` or `NOT` without its gate.
   **Never set or clear the flag** in the mod: set, it would make the gate hold on the original. Lua asks
   `G_OPENHOI_ENHANCED` instead (below).

   The same goes for a new effect inside an option the original also runs: it is dropped there, so the option must
   make sense without it.

When in doubt, put it in a file of its own under `common/`.

## Lua

`script/autoexec.lua` sets two globals at its top, and they are the only thing to ask:

```lua
G_OPENHOI           -- true on OpenHOI3, false on the original
G_OPENHOI_ENHANCED  -- true on OpenHOI3 in its enhanced mode
```

- **Something done through BiceLib** is for the original: it is already inside `if OpenHOI3 == nil` in
  `script/bicelib_lua.lua`, because OpenHOI3 cannot load the DLL at all. What BiceLib adds, the enhanced mode has
  natively.
- **Something only the enhanced mode can do** goes behind `if G_OPENHOI_ENHANCED then`, in a module under
  `script/openhoi/`, required from inside that `if`. A `require` that is never reached on the original cannot hurt
  it.
- **Something a fix already does** - a workaround in script for a fault the enhanced mode mends - is skipped by
  asking for that fix: `OpenHOI3.Fixes.minister_tech_decay` is `true` when it is on. Ask it only behind
  `G_OPENHOI_ENHANCED`; `OpenHOI3` is nil on the original. It is the game's: a loaded save's rules, whatever
  `common/openhoi_enhanced.txt` says now, and a fix switched on the Engine Fixes page from the next call on. So ask it
  where the script decides, not once as the scripts load - a value kept from then is the file's.
- A parameter both engines need may be **declared twice** for as long as both are served: once for BiceLib in Lua,
  once for the enhanced mode in data. That is no longer needed: a new one is declared for the enhanced mode alone.
- **Debug output goes through `Utils.LUA_DEBUGOUT`**, on both engines: it appends to `lua_output.txt` as it always
  has, and on OpenHOI3 it also hands the line to `OpenHOI3.Log(text)`, which the Logs page shows under Script (the
  Debug tab, above). That holds for every script - the AI's, a country's, a page's - and in a faithful game too.
  Call `OpenHOI3.Log` directly only behind `OpenHOI3 ~= nil`.

OpenHOI3 runs the mod's Lua on LuaJIT; `pairs` walks a table in another order than the original's Lua 5.1.4. Code
whose result depends on that order was already fragile, and differs between the engines.

## Checking a change

Start OpenHOI3's launcher, tick the mod, Play. Its log, in the mod's folder under Documents, reports every key it did not
recognise, which the original dropped without a word.

**BiceValidator knows what this page describes**: OpenHOI3's effects, conditions and on_actions, its keys in decisions,
modifiers, orders of battle and interface files, and its files under `common/`. It reports a wrong or missing key, a
name nothing declares and a variable nothing sets. `"openhoi": true` in its `validator.json`, on in this checkout,
switches that on; off, each is reported as the original sees it, with a hint that it is OpenHOI3's. **What it does not
check** are the names under `with` and `without`: OpenHOI3's log reports a wrong one
(`tools/BiceValidator/README.md`, *OpenHOI3*).

## Removal candidates

What serves the original engine alone and has a replacement on OpenHOI3. Each can go now that the mod is no longer made
for the original; none has been taken out yet. Each is also marked where it stands.

| what | where | replaced on OpenHOI3 by |
| --- | --- | --- |
| the resource conversion's events and covert operation | events 1553 to 1555 in `events/covert_ops_events.txt`; `set_resource_conversion` in `common/covert_ops.txt`; their texts in `localisation/BiceLib_conversion.csv` | the Resource Conversion page, `script/openhoi/windows/country_info/conversion.lua` |
| the unit limits' Lua | `CheckOobUnitLimitTechnologyStatus` in `script/ai_variable.lua` and its calls; `G_BASE_COC_LIMIT` in `script/ai_globals.lua`; the three `set...UnitLimit` calls in `script/bicelib_lua.lua` | `OPENHOI_..._UNIT_LIMIT` in `common/defines.lua` and the `unit_limit_...` entries of `common/triggered_modifiers.txt` |
| eight of BiceLib's switches | in `script/bicelib_lua.lua`: `historicalModelLogicFix`, `fixQueuedHistoricalModel`, `enablePlacingNonResearchedBuildings`, `activateOobLeaderRanks`, `activateHistoryLeaderRanks`, `disableWarExhaustionNeutralityReset`, `disableInterAiExpeditionaries`; `Events.rebuildCandidates` in `script/ai_omg_handlers.lua` | the fixes `historical_model_choice`, `queued_historical_model`, `oob_leader_ranks`, `history_leader_ranks` and `saved_event_candidates`, and the choices `place_unresearched_building`, `no_exhaustion_to_neutrality` and `ai_lends_no_units` |
| ten of BiceLib's display switches | in `script/bicelib_lua.lua`: `activateLeaderListShowMaxSkill`, `activateCtrlUnassignSelected`, `activateKillLeaderVariables`, `activateLoadOobDetails`, `activateTriggerScroll`, `activateManpowerBreakdown`, `activateCombatUnitStats`, `activateParadropLine`, `activateCombinedArmsLine` | `localisation/openhoi/texts.csv`, the choice `ctrl_unassign_selected` and the fix `tooltip_scroll` |
| the two start-up warnings | "Failed to load BiceLib.dll." and "You should delete sprites.": events 1108 and 1109 in `events/omg_events.txt`, the decisions `bicelib_load_status` and `sprite_deletion_status` in `decisions/OMG_Decisions.txt`, `DetermineBiceLibLoadStatus` and `DetermineSpriteDeletionStatus` in `script/utility-extras.lua` with their two calls in `script/ai_omg_handlers.lua`, and the texts `EVTDESC1108` and `EVTDESC1109` | nothing: OpenHOI3 needs no DLL and loads no sprite models. Both functions return at once where `G_OPENHOI` is set, so neither event comes up there |

Until the first row is taken out, its events still come up on OpenHOI3 and their options change nothing: the
`zzDsafe_...` conversion variables they set are not read there.

The unit panel and the order of battle are iron panels under the top bar, every
element of the original's kept: the panel slides in from the left as a unit is selected, the browser opens from its edge
tab like a drawer and its second view slides out beside it. A unit's rows - the commands above it, its header, the units
under it and the browser's rows - are tinted by what it is: a division, a corps, an army, an army group, a theatre, a fleet
or an air unit, with the kind's colour down the left and its name at the right. The original game shows the same pictures
at their first frame, untinted. Under OpenHOI3 the panel, the panel of several units, the reorganise window, the order of battle and
the brigade's, the ship's and the unit's cards are declared in the interface language, `interface/openhoi/ui/units.ui`, `oob.ui` and `cards.ui`.

The battle plan editor has a pen under OpenHOI3 (`interface/openhoi/battleplanpen.gui`, its key under the eraser):
a press, the mouse and a release draw a line freehand, kept among the plan's borders.
Its style, `bb_pen` in `interface/battlearrow.gfx`, is a thin plain line in the plan's colour, offered as the last border
style of `battleplans/bp_settings.txt` - so the original draws such lines too, and offers the style among the borders.
