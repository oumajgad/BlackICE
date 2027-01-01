# What the interface is made of, and the scripts beside it

BlackICE's look on OpenHOI3 is declared in `interface/openhoi/ui/*.ui`, in OpenHOI3's interface language (its
`docs/mechanics/uilanguage.md`): every window's layout, looks and motion as text, its colours and sizes in `black_ice.ui`, its
materials' shaders in `interface/openhoi/ui/shaders/`. They are edited as they are; no script writes them but
`technology_trees.ui`, the technology screen's trees, which `make_tech_trees.py` makes of `tech_trees.txt`. The original never opens
`interface/openhoi/`, nor this folder.

## What is here

Python 3; the scripts that draw need Pillow.

| file | what |
| --- | --- |
| `make_signs.py` | the small tinted signs of the windows |
| `make_hud_signs.py` | the signs of the in-game interface: the bar's keys, the alerts, the map modes, the tools, the log's and the outliner's switches, BlackICE's readouts and its emblem |
| `make_convoy_signs.py` | the signs of the seas convoys avoid and never enter, as they stand on the map, for the keys that mark them |
| `make_theme_cursors.py` | the mouse cursors of the themes "Military", "Cold War" and "Propaganda Poster"; each theme names its folder of `gfx/openhoi/cursors/`. Military's dagger comes out of the cut-out photograph `dagger.png` |
| `make_desk_signs.py` | the battle plans' signs: its acts, its tools, a plan seen or shared |
| `make_tech_signs.py` | the Technology screen's signs: BlackICE's own figures off its folder buttons, smoothed and enlarged, and those too small for it drawn; the trees' arrow heads |
| `make_tech_trees.py`, `tech_trees.txt` | the technology screen's trees: which technology stands where, in which group, what leads to what. **A technology added to a folder gets its line in the text, and the script run again** (`--check` lists what has none; until then it stands at its folder's foot) |
| `tutorial_texts.py` | the tutorial's texts, laid out for reading (`OPENHOI_BICE_TUT_TEXT_<id>` in `localisation/openhoi/bice.csv`) |

The other pictures are not made here: only their results are in the mod, and `gfx/openhoi/SOURCES.txt` and the `SOURCES.txt` of
the other folders of pictures say what each is made of.
