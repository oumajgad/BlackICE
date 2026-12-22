# The interface's scenes and the scripts that write them

BlackICE's look on OpenHOI3 is drawn by Godot scenes, `interface/openhoi/scenes/*.tscn`, each standing in for one of the
original's windows (`interface/openhoi/scenes.txt` says which). Most of them are **written by the scripts in this
folder**: a scene's header says so ("written by tools/openhoi/ui/make_X.py - change that, not this"). Edit the script and
run it again; an edit made in the `.tscn` itself is lost the next time its script runs. Only OpenHOI3 reads these
scenes: the original never opens `interface/openhoi/`, nor this folder.

**A window declared in `interface/openhoi/ui/*.ui` has no scene and no script**: the confirmation dialogs, the leader
window, the diplomacy, the politics, the intelligence, the theatres, the technology and the production screens, the options and the multiplayer menu, the event windows and message popups, the unit panel, the order of battle and the cards, the province view, the battle window, the orders windows, the statistics, the strategic warfare, BlackICE's automatons and its own pages, the end screen, the battles' markers on the map, the in-game interface and the options' look rows are drawn by OpenHOI3 from those files, edited as they are
(OpenHOI3's `docs/mechanics/uilanguage.md`); the other windows follow.

The scenes not written here are their own source and are edited as they are: `mainmenu.tscn` and
`lobby.tscn`.

## Running a script

Python 3, nothing else. From the mod's root:

    python3 tools/openhoi/ui/make_lobby_scenes.py .

Every `make_*_scenes.py` and `make_loading_scene.py` takes the mod's root. `make_lobby_rows.py`
takes the scenes' folder instead (`interface/openhoi/scenes`).

A script writes its scenes, its block of `interface/openhoi/scenes.txt` (between its `# BEGIN` and `# END` lines - a
block may move to the end of the file; the order does not matter) and, for some, its `.gui` file in `interface/openhoi/`
and its words in `localisation/openhoi/`. Run it again after any change to `scene_kit.py`, which every scene carries a
copy of.

## Checking a script before a game

    GODOT=/path/to/Godot_v4.7 bash tools/openhoi/ui/check.sh make_lobby_scenes

writes the script's GDScript out and has Godot check it, headless; it prints nothing when it parses. Godot is taken from
`$GODOT`, else `godot` on the PATH.

## What is here

| file | what |
| --- | --- |
| `scene_kit.py` | the look's colours and the helpers every scene draws with: fonts, keys, plates, cards, rails, text that fits |
| `scene_faces.py` | writing a scene: its header, the nodes the engine fills, the words |
| `make_*_scenes.py` | one per screen or family of windows: the lobby's panels |
| `make_signs.py` | the small tinted signs of the windows declared in `interface/openhoi/ui/` (needs Pillow) |
| `make_hud_signs.py` | the signs of the in-game interface, declared there too: the bar's keys, the alerts, the map modes, the tools, the log's and the outliner's switches, BlackICE's readouts and its emblem (needs Pillow) |
| `make_desk_signs.py` | the battle plans' signs: its acts, its tools, a plan seen or shared (needs Pillow) |
| `make_loading_scene.py`, `make_lobby_rows.py` | the loading screen's plate, the lobby's rows |
| `hud_top_layout.py` | the top bar's layout in the files both engines read (whose art is made outside the mod) |
| `tutorial_texts.py` | the tutorial's texts, laid out for reading (`OPENHOI_BICE_TUT_TEXT_<id>` in `localisation/openhoi/bice.csv`) |
| `check.sh` | the parse check above |

The pictures some windows still use - the loading screens' photographs and the original look's `.dds` art - are made
outside the mod, from public-domain photographs and code, and only their results are here.

The yes-or-no dialogs, the leader window, the diplomacy, the politics and the intelligence screens, the event and message cards and the in-game interface - the top bar, the alerts, the offers, the map modes, the log, the outliner, the tooltip - have no script: they are declared in `interface/openhoi/ui/`, in OpenHOI3's
interface language, which takes the place of the scenes window by window (OpenHOI3's `docs/mechanics/uilanguage.md`).
