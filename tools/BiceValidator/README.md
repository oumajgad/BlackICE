# BICE Validator

Checks BlackICE's script files for the mistakes the game swallows without a word: a
bracket in the wrong place, a key the engine does not know, an effect written where only
conditions are read, an event fired that does not exist. It replaces the old Audax
Validator, whose source is lost and which reports a bracket error without saying where.

What it knows about the language comes from [`docs/script`](../../docs/script/README.md),
whose trigger and effect lists were read out of the game itself. The validator reads those
pages directly, so it can't drift from them.

## Running it

| | |
| --- | --- |
| **Without Python** | double-click `dist/BiceValidator.exe`, see [below](#the-exe) |
| **In VS Code** | run `dist/install-vscode-extension.ps1` once, see [below](#the-vs-code-extension) |
| **The window** | double-click `BiceValidator.pyw`, or `python -m bicevalidator_gui` from this folder |
| **The command line** | `python -m bicevalidator` from this folder |
| **A release build** | runs by itself, see [below](#in-the-release-build) |

The window needs PySide6 (`pip install PySide6`). The library and the command line need
nothing beyond Python 3.9.

A full run reads all 18,000 script files in about 8 seconds. The province histories are
checked in parallel processes, which is why both launchers sit behind an
`if __name__ == "__main__"` guard. A script of your own that calls `runner.run` needs one
too.

## The exe

`dist/BiceValidator.exe` is the window as one 25 MB file, with Python, Qt and the keyword
lists inside, so it runs on a machine with nothing installed. **It is committed, and it is
what everyone without Python runs.** It can be copied anywhere. It checks any mod
folder - one with `events`, `decisions` and `common` in it, such as this checkout or an
installed copy under the game's `tfh/mod`:

- **Finding the mod.** The exe always opens on the checkout it sits in. *Browse...*
  switches to another folder for the session. A copy kept outside any checkout opens on
  the folder it was last pointed at.
- **Keyword lists.** If the mod has `docs/script`, the exe reads the lists from there, so
  an edit to the docs counts straight away. If not, it uses the copy built into it. The
  status bar and *Help > About* say which one a run used, and when the built-in copy was
  taken.
- **Hidden rules and known noise.** For this checkout they are the committed
  `validator.json` and `baseline.json`. For any other mod folder they are kept in
  `%APPDATA%\BICE Validator\mods\`, so the exe never writes into the game folder.

"Changed files only" asks git, so it works only on a checkout and only where git is
installed.

**After changing the tool or the keyword pages in `docs/script`, rebuild the exe and
commit it with the change.** Otherwise everyone else keeps running the old one, and an
installed copy is checked against the old keyword lists. Rebuilding needs Python:

    pip install -r requirements-build.txt
    python build.py

Each rebuild adds about 25 MB to the repository's history, so rebuild when a change is
worth handing out, not after every edit. The **Build BICE Validator** action
(`.github/workflows/build-validator.yml`) builds and tries the exe whenever this folder
or `docs/script` changes on master, and keeps the result as the run's artifact. That is a
check that the build still works, and it does not replace the committed exe.

`build.py` runs PyInstaller on `BiceValidator.spec` and writes `dist/BiceValidator.exe`.
It then tries the exe twice and fails if either run goes wrong:

- it validates this checkout through the exe's own worker processes;
- it validates a small mod with no `docs/`, which must fall back to the built-in keyword
  lists. That is what a bundle most often gets wrong: a worker started
from a frozen exe needs the `freeze_support()` call in `BiceValidator.pyw`, or it starts
another copy of the program instead of doing its share. `build/` holds PyInstaller's
scratch files and is git-ignored.

The spec drops the parts of Qt the window never uses (software OpenGL, translations,
image and SVG plugins), which halves the exe. If a later window needs one of them, take
it out of `DROP` there.

## The VS Code extension

**BlackICE Script** puts the validator into VS Code:

- **Findings while you type.** The code checks run on the open file about a third of a
  second after you stop typing, from the unsaved text.
- **References after every save.** The reference checks run over the whole mod in the
  background after each save, in about ten seconds.
- **Windows-1252 by default.** Script files open and save in Windows-1252, so the UTF-8
  problem behind BV007 can no longer happen in VS Code.
- **Colouring.** Keys, conditions, effects, scopes, tags, numbers, dates and comments
  are coloured.
- **Hover.** On a keyword, its description and syntax from `docs/script`. On a fired
  event, its title, description and options. On a localisation key, its English text.
  On a country, a province, a technology, a unit, a building or a modifier, its name and
  where it is declared. On a flag, how often it is set, tested and cleared; on a variable
  (`which = ...`), how often it is set, changed and tested, and where Lua may set it.
- **Event pictures.** Hovering `picture = "Supply-GER"` shows the picture, and completion
  after `picture =` lists every picture with a preview. Pictures are looked for in the
  mod's `gfx/pictures/events` and then in the game's (`tfh/` first). The game is found by
  itself when it sits beside the checkout or a few levels above it, as
  `Hearts of Iron 3`; otherwise set `gameFolder`. The TGA and DDS files are turned into
  PNGs in `%TEMP%\bicevalidator-pictures`, because VS Code can show neither.
- **Go to definition** (F12). Jumps from a fired event to the event, from `load_oob` to
  the file, from a name to its declaration, from a localisation key to its line in the
  table, from a keyword to its row in `docs/script`, and from a flag to where it is set.
- **The chain of events.** Hovering an event says what fires it, what it fires, and
  whether it can happen at all; where only a chain leads to it, the shortest one, from the
  decision or the self-firing event that starts it. *Show Call Hierarchy* (Shift+Alt+H) on
  an event's id, or anywhere inside an event, a decision or an entry of on_actions, opens
  the chain as a tree: *incoming* is what fires it, back as far as it goes, *outgoing* what
  it fires. An event that never happens says so there too.
- **Find all references** (Shift+F12). For an event, everything that fires it, including
  `common/on_actions.txt`. For a flag, everywhere it is set, tested or cleared, in the
  Lua scripts as well; for a variable, everywhere it is set, changed or tested, the same
  way. For a modifier, everywhere it is added, tested or removed.
- **Outline and Go to Symbol.** The outline lists a file's events by id and title, with
  their options, or its decisions by category. Ctrl+T finds any event or decision in the
  mod by id, name or title.
- **Event titles.** `country_event = 14883` shows the event's title faintly at the end of
  the line. The `eventTitles` setting turns this off.
- **Province and leader names.** A number that is a province or a leader shows its name
  faintly after it: `location = 739`, `controls = 739`, `739 = { ... }`, `leader = 9721`,
  `kill_leader = 9721`. In an order of battle a leader's rank comes with it - the rank the
  game gives him, below. Hovering a leader shows his country, arm, skill, rank, history and
  traits, F12 goes to him, and completion after `leader =` offers the file's country's
  leaders by number or name, those who fit the unit first. The `idNames` setting turns
  the names off.
- **Quick fixes** (Ctrl+.). A misspelt key becomes the name it was meant to be,
  `brigade_exists` becomes `brigade_exist`, and `factor 100` gets its `=`.
- **Completion that knows its block.** Conditions inside `trigger` and `limit`, effects
  inside `option` and `effect`, an event's own keys inside an event. After the `=` it
  offers event ids with their titles, countries, flags, modifiers, order of battle files
  and yes or no, as the key takes.
- **Folding** by brackets rather than by indentation, and by runs of comment lines.
- **The next free event id.** *BlackICE: Insert the next free event id* puts in the first
  id no event uses, after the id of the event above the cursor.

**Installing.** From VS Code's terminal, at the repository root, run
`.\tools\BiceValidator\dist\install-vscode-extension.ps1`, then reload VS Code
(*Developer: Reload Window*). If Windows refuses to run scripts, use
`powershell -ExecutionPolicy Bypass -File` followed by the same path. Run it again after
`dist/blackice-script.vsix` changes. Without the script, *Extensions > ... > Install from
VSIX* does the same. The language server is inside the `.vsix`, so nothing else
needs installing.

**Settings.** The extension has its own settings, under `blackice.validator` in VS
Code's settings:

- `disabledRules` and `minimumSeverity`;
- `references` (`onSave` or `off`);
- `scope`: `workspace` puts every file's findings in the Problems panel, after a
  background run of about half a minute;
- `hideKnownNoise`, which hides what `baseline.json` lists;
- `eventTitles`, which shows the titles of fired events;
- `modelTechnologies`, which names the technology after each level of a model list;
- `idNames`, which names the province or leader after its number;
- `gameFolder`, the game install, where event pictures the mod does not ship are found.

Of `validator.json` it reads only `openhoi` (below, *OpenHOI3*), as it starts: restart the
language server after changing it.

**What it keeps up to date.** The server reads the mod once when the first script file
opens, in about three seconds. After that, an open file counts as its unsaved text. A file
changed outside the editor, by a git pull for example, is read again within a second.

**How it is built.** The server is `bicevalidator_lsp/`, which uses pygls for the
protocol and this library for everything else. Hover, definitions, references,
completion and the outline are answered by `bicevalidator/navigate.py`, from an index of
the events, decisions, flags and modifiers (`index.py`) and the localisation
(`localisation.py`). It is bundled with PyInstaller into
`bicevalidator-lsp.exe`, a 10 MB console program with no Qt. The extension in `vscode/`
only starts that exe and connects it to VS Code. The colouring grammar is generated from
`docs/script`, and the rule list of the `disabledRules` setting from `rules.py`.

**Rebuilding.** This needs Python and Node.js
(`winget install OpenJS.NodeJS.LTS`):

    pip install -r requirements-build.txt
    cd vscode
    python build.py

`build.py` builds the server, makes the grammar, brings `package.json`'s rule list in step,
bundles the extension and then tries it: it starts the extension in a fresh copy of VS
Code against a small mod and checks the colouring language, the Windows-1252 reading and
saving, a finding appearing while typing and going when fixed, and a setting hiding a
rule. The first run downloads that copy of VS Code, about 350 MB, into
`vscode/.vscode-test` (git-ignored). Then it writes `dist/blackice-script.vsix`. Commit
that with the change, like the exe. `python -m unittest discover -s tests -t .` also
drives the server over the protocol (`tests/test_lsp.py`). Set `BICEVALIDATOR_LSP` to
the built exe to drive that instead.

To try a change to the server without rebuilding, set `blackice.validator.serverCommand`
to `["python", "<this folder>/BiceValidatorLsp.py"]` and run *BlackICE: Restart the BICE
Validator server*.

## Two modes

- **Code**: whether each file is valid script on its own. It checks brackets, quotes, `=`
  signs and encoding, whether every key is a keyword or a name the mod declares, and
  whether each keyword sits in a block that reads it. It also checks that no quoted text
  or word is longer than 255 characters (BV011): the game reads each into a buffer of
  256 bytes, and three event descriptions of 262 to 312 characters left it loading
  forever at "Loading Events". Long text goes in `localisation/`, which has no such
  limit. Files only OpenHOI3 reads are not checked for it.
- **References**: whether what a file names exists elsewhere in the mod. That covers
  events fired and event ids used twice, country tags, provinces, `load_oob` files,
  modifiers, localisation keys, flags and variables that are tested but never set,
  countries with no flag image, and event pictures.

  **Where `load_oob` puts units** (BV217). A loaded unit goes to the province its file
  names, whoever holds it, so in enemy land it starts in battle or cut off. Each province
  a file puts a unit in or bases one at should have its controller tested on every way to
  the load - `controls = <id>`, or `<id> = { controller = ... }` or `controlled_by` - in
  the event's trigger, the decision's potential or allow, a `limit` around the load, or
  the same on whatever fires the event, back through the chain of events
  (`guards.py`, `chains.py`). A test under `not` does not count; under `or`, only a
  province every branch tests. Each load is checked on its own, so a fallback file needs
  its own tests. Units in a file's `unit_deployment` go to the pool and are not placed.
  Hovering the file name after `load_oob =` lists its provinces, each marked tested or not.
  OpenHOI3's `load_oob_openhoi` is checked the same way: a `relocate` with `from = <id>` counts
  as a test of that province, and `from = any` as one of them all, unless its `trigger` does not
  ask for the `controller`.

  **Variables** (BV215, BV216) are matched without case, as the game matches them
  ([`FINDINGS-negatives.md`](../../../hoi3-reversing/findings/FINDINGS-negatives.md),
  section 7). A `check_variable` on one nothing sets does not fail: the game makes it at 0
  and compares, so the finding says whether that test is then always true or always false.
  The Lua scripts set and read variables too, and build many of the names out of pieces -
  `buildingtype .. "_count_TECH"` - so a name Lua writes in quotes, or one that starts,
  ends or has in its middle a piece Lua joins with `..`, counts as set and tested there.

  It also follows **the chain of events**. An event happens when the game fires it on its
  own - it has a `trigger` and is not `is_triggered_only` - or when something that happens
  fires it: an event, a decision, `common/on_actions.txt`, or another file of `common/`
  such as a casus belli's `on_completion`. BV213 is a triggered-only event nothing fires;
  BV214 one fired only by events that never happen, a loop of them included
  (`chains.py`). Whether a trigger can ever be true is not asked, so an event that passes
  may still never happen in play; one reported cannot.

  Event pictures (BV212) are looked for in the mod and in the game's own folders, since
  the mod uses some of the game's. So that check needs the game install. It is found by
  itself when the game sits beside the checkout or a few levels above it as
  `Hearts of Iron 3`. Otherwise name it with `--game`, with *File > Choose game folder*
  in the window, or with `gameFolder` in VS Code. Without it the check is skipped and the
  run says so.

### Data files

Every file outside `events/` and `decisions/` is read by a loader of its own: an order of
battle by the country's and the unit's, a technology by `CTechnology`'s, and so on. In code
mode each kind of file is checked against a **schema**, one JSON file per kind in
`bicevalidator/schemas/`. A schema lists, block by block, which keys the loader takes and
what each one's value is:

| Rule | |
| --- | --- |
| BV301 | a block the loader does not take. The worst case: the game takes the key and its `{` and nothing more, so the block's contents are read as keys of the block around it, and its `}` ends that block early |
| BV308 | a key with a plain value the loader does not take. It is skipped with its value and nothing else is lost, but the line does nothing |
| BV302 | a key no file of this kind uses, where the loader has not been read |
| BV303 | a value of the wrong kind |
| BV304 | a key the block needs, missing: a top-level formation with no `location` is thrown away |
| BV305 | a key given twice where one is kept |
| BV306 | a name that does not exist: a province, a country, a unit type, a technology |
| BV307 | a `model` list whose length does not fit its unit type |
| BV314 | a unit figure of more than three decimals - in `units/`, a technology's block for a unit type, or a terrain block. The game reads every digit after the point as thousandths, so `0.3375` is 3.375 ([`FINDINGS-bicereadings.md`](../../../hoi3-reversing/findings/FINDINGS-bicereadings.md), section 2). Modifiers are cut to three places by another reader and are not reported |

**Where a schema's facts come from.** Most loaders were read out of the game. Each is a
switch over the keys it knows, and that list of keys is the grammar
([`FINDINGS-definitions.md`](../../../hoi3-reversing/findings/FINDINGS-definitions.md) lists
271 of them). Those blocks are
marked `confirmed`, and their unknown keys are BV301 or BV308. A block whose loader has
not been read is built from how the mod and the game write it and marked `inferred`, and
its unknown keys are the softer BV302. Hover a key in VS Code to see which it is. The
format is in the docstring of `bicevalidator/schemas/__init__.py`. To try a schema before
putting it in that folder, set `BICEVALIDATOR_SCHEMAS` to the folder it is in. The 52
schemas, by how much of each rests on a loader read out of the game (each file's
`source` says which):

| Files | Keys |
| --- | --- |
| `history/units/**/*.txt`, `history/provinces/**/*.txt`, `units/models/*.txt`, `common/combat_tactics.txt` | read out of the game |
| `technologies/*.txt`, `units/*.txt`, `history/countries/*.txt`, `history/leaders/*.txt`, `history/diplomacy/*.txt`, `common/countries/*.txt`, `common/traits.txt`, `common/gainable_traits.txt`, `common/laws.txt`, `common/ideologies.txt`, `common/cb_types.txt`, `common/rebel_types.txt`, `common/covert_ops.txt`, `common/faction_aims.txt`, `common/bookmarks.txt`, the three modifier files of `common/`, `map/terrain.txt`, `map/positions.txt`, `interface/**/*.gfx`, `interface/**/*.gui` | partly read out of the game |
| `history/wars/*.txt`, the other files of `common/`, `map/region.txt`, `map/continent.txt`, `map/trees.txt`, `map/coastlines.txt` | from usage |

Modifier blocks - laws, ministers, ideologies, event modifiers and the rest - are checked
against the 142 modifier keys the game has (`modifier_names.json`, from `CModifierValues`
in the fact base).

**`model` lists.** A brigade in the production queue may give its model as one level
per technology: `model = { 0 0 3 2 ... }`. The levels go to the technologies that affect
the unit type, in the order the game reads the technology files: by file name compared
in lower case, then in each file's order. That order was measured against a BlackICE
save, which writes every brigade's technologies in its type's order, and all 479 unit
types in it agree. In VS Code:
- each level shows its technology after it;
- hovering a level shows what the technology does for that unit type;
- hovering `model` shows the whole list;
- *Write the model one level a line* (Ctrl+.) puts each level on its own line with the
  technology's name as a comment.

BV307 reports a list whose length does not fit the unit type, which is a list made for
an older tech tree.

**`historical_model` in the production queue** (BV218). On the map, `historical_model = N`
applies the country's model N technology by technology. On a brigade of a
`military_construction` it does not: the game walks the type's technologies in order,
takes the level of each one the model names and skips the rest, and the line is built with
that list by position
([`FINDINGS-buildqueue.md`](../../../hoi3-reversing/findings/FINDINGS-buildqueue.md),
section 10, checked against a savegame). So a model that leaves out one of its type's
technologies puts every level after the gap on the technology before the one it is meant
for. BlackICE's files in `units/models` name only a few technologies each, which is right on
the map and wrong in the queue - a queued Bismarck (`historical_model = 4`) is built with
fifteen of its levels on other technologies. The rule reports every such brigade; hovering
the number in VS Code shows the model's level and the level built for each technology, and
F12 opens the model. The model file says the same: hovering `BB_Bismarck.4` shows that table
and the brigades that queue the model, hovering one of its lines says which technology that
level is built on in a production line, and each line that lands elsewhere ends in a faint
`queued → <technology>` (the `modelTechnologies` setting). A model some queued brigade
uses and builds wrong is marked there as an error, BV219, once, with the brigades that queue
it; a sparse model nothing queues is right on the map and is not marked. A default model names every technology and is never reported. The
country is the line's `country`, or the one whose history loads the file, or the tag the
file's folder or name begins with; a line none of those settles is not checked.

**BiceLib mends this in the game**, and the two rules know it: where `script/bicelib_lua.lua`
calls `BiceLib.ComplexPatches.fixQueuedHistoricalModel()` (outside a comment), a queued
brigade gets a 0 for each technology its model leaves out, so every level lands on its own
technology. BV218 and BV219 then report nothing, the hovers say so and name the call's line,
and the `queued →` hints are gone. Padding the models with `= 0` lines instead is not the
same thing: the game scores a model only over the technologies it names when it picks one
for a unit, so padding changes which model a unit gets.

**Leaders.** An order of battle's `leader = N` is given leader N whoever he is - of any
country, rank or arm, in service or not - so the game says nothing about a leader who
does not fit
([`FINDINGS-leaderassign.md`](../../../hoi3-reversing/findings/FINDINGS-leaderassign.md),
section 1). These rules do:

| Rule | |
| --- | --- |
| BV306 | a leader who does not exist |
| BV309 | a leader not of the rank his command takes: a division rank 1, a corps rank 2, an army rank 3, an army group or theatre rank 4 - the game's own rule for what may be put on a land unit. Silent for the file's own country's land leaders where `script/bicelib_lua.lua` calls `BiceLib.Leaders.activateOobLeaderRanks()`, which gives them that rank as the file is loaded; the hint says where the game's looser test fails too, which costs the unit his skill in battle |
| BV310 | a leader of the wrong arm: a sea or air leader on a land unit, and so on |
| BV311 | another country's leader, in an order of battle a country's history loads as a game starts |
| BV312 | one leader given to two units of a file: the first is left without him |
| BV313 | in `history/leaders`, a dated `rank` the game does not apply as written: a first rank after the start, which brings him into service at rank 1, or any later one, which is never applied. Only the later ones where `script/bicelib_lua.lua` calls `BiceLib.Leaders.activateHistoryLeaderRanks()`, which brings him into service at the first rank's own |

**A leader's rank is the one the game gives him**, which is not always what his history
says. As a game is made his history is folded to the start date. After that the game
reads only the date of his first `rank`: on that day a leader not yet in service comes
into it **at rank 1, whatever rank is written**, and no later `rank` is ever applied
([`FINDINGS-leaders.md`](../../../hoi3-reversing/findings/FINDINGS-leaders.md), section 3).
So an order of battle a country's history loads is checked at the start date, and one
only `load_oob` loads at the rank the leader holds once in service. Only a promotion in
play moves him after that, which no file can show.

Tick either or both in the window, or pass `--mode code|references|all`. "Changed files
only" (`--changed`) reports on the files git sees as modified or new. Declarations and
references are still read from the whole mod, since a reference means nothing against a
part of it.

`python -m bicevalidator --rules` lists every rule. Each one has an id that never changes,
a severity and a confidence:

- **confirmed** means the rule rests on the engine's own keyword switches.
- **inferred** means it rests on how the mod writes things, for example which keys sit
  directly inside an event.

The details pane shows both for every finding.

## Filtering

Both kinds of filtering are stored in this folder and committed, so the window, the
command line and the release build all agree on them.

- **Hiding a rule**: untick it in the window's rule list, or edit `hidden_rules` in
  `validator.json`.
- **Known noise**: mark a finding, or a whole selection with Ctrl+K, and it goes into
  `baseline.json`. Known findings are greyed out and hidden by default, and only new
  findings count.

  A finding is recognised by its rule, file, place in the file's structure and message.
  The place looks like `country_event 14883 > option "Give Permission"`, and there is no
  line number in it, so a finding stays known after lines are added above it.

After a full run with both modes, *Known noise > Drop entries that no longer match*
removes the entries for findings that have since been fixed.

## OpenHOI3

BlackICE is played on OpenHOI3, in that engine's enhanced mode, which reads keys and files
the original does not. The mod no longer supports the original game.
**`"openhoi": true` in `validator.json`** - *File >
Check for OpenHOI3 too* in the window - makes them known; BlackICE's checkout has it on.

- **Off**, each is reported as the original sees it - dropped, BV308, or BV301 for a block -
  and the hint says it is OpenHOI3's, so it is told apart from a typo, which gets no such
  hint and is not offered one of OpenHOI3's keys as what was meant.
  The `common/openhoi_*.txt` files are not read at all.
- **On**, they are checked like the original's. A block key of OpenHOI3's counts only where
  that engine reads it - `built_in` and `openhoi_unscaled` in `interface/openhoi/`, a folder
  the original never opens - because in a file the original reads it would break the element
  it stands in (`docs/openhoi/README.md`, *What a file read by both engines may hold*).
  Anywhere else it is still reported, with a hint naming where it belongs. A key of
  OpenHOI3's in a decision is one word for the same reason: as a block it is reported
  (BV105) with the switch on too - but for `target`, which is a block and makes the file one
  for OpenHOI3 alone, as its effects do.

What is OpenHOI3's is marked `"engine": "openhoi"` in the schemas: the modifier kinds
`corps_unit_limit`, `army_unit_limit`, `army_group_unit_limit`, `repair_rate`,
`local_repair_speed_modifier` and `refinery_capacity` (`modifier_names.json`),
`built_in` on an icon or a button, with `color_of` (or `colour_of`) and `raised_border` in
it, and `openhoi_unscaled` at a file's top level (`gui.json`), and the whole of
`openhoi_enhanced.json`, whose `without` names the fixes the mod goes
without - the names are not checked here; OpenHOI3's log reports one it does not have - and
the whole of `openhoi_headless.json`, the set-up of the savegame tool's games with nobody
playing: `player` a country's tag, `decisions` a list of names, `answers` event ids given an
option's name or place. `watch` is a tag and `choices` a list of event ids. The decisions' and events' names are not checked either; that tool
reports one it cannot find. So are `openhoi_on_actions.json`, `openhoi_quiet_fronts.json`,
`openhoi_prepared_fronts.json`
and `openhoi_released_armies.json`, the files of those names under `common/`: a front's
regions, provinces and countries have to exist, and it needs its `no_attack_into` or
`facing`. The defines OpenHOI3 adds need nothing: the validator does not check
`common/defines.lua`'s
entries.

**What its events and decisions have beyond the original's** is in `schema.py` as well: the
effects (`OPENHOI_EFFECT_...`), a decision's `target` (`OPENHOI_DECISION_BLOCKS`), `min`, `max`
and a variable's name in `check_variable`, and the condition `lost_unit`. The three on_actions
and `scale_by` are in their schemas, and `"points": true` on a block lets its numbers be
written as points, `{ 1 = 0.02 10 = 0.2 }`.

Two things of the decision list's groups are known too (0.3.18). **`openhoi_category` in a
decision**, the group it is listed under: decisions are checked by the script check and not
by a schema, so the key is in `schema.py`'s `OPENHOI_DECISION_KEYS` and not in a schema
file; off, it is the original's finding (BV104) with the hint that it is OpenHOI3's. And
**`interface/openhoi/decision_categories.txt`**, the whole of
`openhoi_decision_categories.json`: `group_quiet_at_bottom`, `fallback_category` and a
`category` block for each group with its `id` and `collapsed`. That an id there is one a
decision names is not checked. For it the validator reads `interface/openhoi/**/*.txt` as
well as the `.gui` and `.gfx` files; another `.txt` there has no schema and is read for its
brackets and encoding alone.

**The effects OpenHOI3 adds** (`docs/openhoi/README.md`, *Effects of OpenHOI3's own*) are in
`schema.py`: `OPENHOI_EFFECT_KEYS` with the keys of each block and what it does nothing without.
They are not in `docs/script/effects.md`'s table, which is the original's 91. Off, each is an
unknown effect (BV101) with the hint that it is OpenHOI3's; so are a variable's name as the
`value` of `set_variable` (BV105) and `days` in a `country_event` (BV111). On:

- a wrong or a missing key is reported (BV111), and an `else` outside an `if` (BV104). An event
  that comes later needs its `id` and whole `days`, and `set_variable`, `change_variable` and
  `check_variable` need their variable;
- the building, unit type, technology, law or leader's trait named has to be declared (BV211).
  A unit's name is not checked;
- a variable used as a figure or altered has to be set somewhere (BV215), one a modifier's
  `scale_by` names too, and one used as a figure counts as tested;
- a `scale_by` without any points is reported (BV308);
- the `limit` of an `if` guards a `load_oob` in it (BV217) and not one in its `else`.

The repair modifiers `repair_rate` - outside a technology - and `local_repair_speed_modifier`, and
an order of battle's `fixed_build_cost` and `fixed_build_time`, are marked in the schemas.

**`load_oob_openhoi`**, that engine's effect (`docs/openhoi/README.md`), is in `schema.py`'s
`OPENHOI_EFFECT_KEYS` with the keys of its blocks. Off, it is an unknown effect (BV101) with
the hint that it is OpenHOI3's and that the original misreads the file from there on. On, its
`file` has to be in `history/units/` (BV203), its provinces have to exist (BV205), a missing
`file`, `from` or `to` is reported (BV111), and its triggers are read as any other condition.

In VS Code all of these are coloured, explained on hover and suggested like the original's.

## In the release build

`installer/buildInstaller.py` runs the code mode before it builds. A **new** finding of a
rule listed in `release_blocking` in `validator.json` stops the build. The list starts as
the faults that leave a file unreadable from that point on: the bracket, quote, missing
value and stray `=` rules, a byte order mark, a bare word among `key = value` pairs, and
text too long for the game's reader, which stops the load itself.
Every other finding is counted in the build log but does not stop the build. To make 
another rule stop it, add its id to the list. Use `--skip-validation` to build anyway.

## Layout

| | |
| --- | --- |
| `bicevalidator/lexer.py`, `parser.py` | text to tokens to a tree that keeps going past a broken file |
| `bicevalidator/schema.py` | the keyword lists, read from `docs/script` |
| `bicevalidator/declarations.py` | every name the mod declares: tags, technologies, buildings, units, provinces, ... |
| `bicevalidator/checks/` | `syntax.py`, `script.py` (events and decisions), `data.py` (every other file, against its schema), `references.py` |
| `bicevalidator/schemas/` | one JSON schema per kind of data file, and the code that reads them |
| `bicevalidator/rules.py` | every rule, with the text the details pane shows |
| `bicevalidator/baseline.py`, `config.py`, `review.py` | known noise, hidden rules, and sorting findings into new, known and hidden |
| `bicevalidator/runner.py` | one run: which files, which checks, the process pool |
| `bicevalidator/release.py` | the release build's check |
| `bicevalidator_gui/` | the window |
| `bicevalidator/session.py`, `bicevalidator_lsp/`, `BiceValidatorLsp.py`, `bicevalidator-lsp.spec` | the language server: a mod kept loaded, the protocol, its launcher and its exe |
| `bicevalidator/index.py`, `localisation.py`, `navigate.py` | what the editor asks about: where events, flags and modifiers are, what keys read as, what is at a place in a file |
| `bicevalidator/pictures.py` | event pictures: which file a name shows, the game install, TGA and DDS to PNG |
| `vscode/` | the VS Code extension, its tests in VS Code, and `build.py` |
| `BiceValidator.pyw`, `BiceValidator.spec`, `build.py` | the launcher, and building it into an exe |
| `tests/` | `python -m unittest discover -s tests -t .` |

## Adding a rule

Give it the next free id in `rules.py`, and never reuse a retired one, because the
baseline and `validator.json` store ids. Write its explanation for someone who has never
seen the rule. If the rule rests on how the mod writes things rather than on the engine,
mark it `inferred` and make it a warning.

BV109 is retired. It warned about `not` holding several conditions without an `and`,
following the docs' advice. But the engine's `not` is a NOR
([`FINDINGS-triggereval.md`](../../../hoi3-reversing/findings/FINDINGS-triggereval.md)), so
`not = { a b }` already means "neither", and adding the `and` changes it to "not both".
