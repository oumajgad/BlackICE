# BlackICE: the mod

*These rules are for `BlackICE/`. Opened from the `workspaces/hoi3` root, all four of these
files arrive at once - apply each to its own folder.*

**BlackICE**, the mod for Hearts of Iron 3: Their Finest Hour. This is the content repository -
events, decisions, history, units, technologies, interface, localisation and gfx - plus the
injected DLL and the tooling that builds a release.

`README.md` points at `docs/`, which is the documentation for writing mod content and is far
better than anything this file would repeat. **Read `docs/script/README.md` before writing an
event or a decision**, for the reason its own front page gives: a key the engine does not
recognise is **silently dropped** - the condition never fires, nothing is logged, and nothing
looks broken.

## The three repositories

The mod is one of three that work together, normally checked out beside each other:

| | |
| --- | --- |
| this one | the mod's content, and `DaveStuff/luabinaries/bice/BiceLib`, the injected DLL |
| `GitHub/hoi3-reversing` | the reverse engineering of `hoi3_tfh.exe` - the fact base the DLL's offsets come from |
| `GitHub/OpenHOI3` | the engine the mod is played on, in its enhanced mode. The mod no longer supports the original game; `docs/openhoi/README.md` says what the engine adds |

**The fact base used to live inside this repository**, at
`DaveStuff/luabinaries/bice/BiceLib/reversing`. It moved out on 2026-10-07, so a reference to
that path is stale. Several of this repository's own documents carried such references and were
repointed; `python scripts/checkrefs.py`, run from the fact base, checks this repository's
`docs/` as well as its own prose and exits 1 on a reference that no longer resolves.

Each of the other two has its own `CLAUDE.md`, and the DLL subproject has one too. They are not
interchangeable: the DLL's rules are about a running process, the fact base's are about reading
bytes out of an executable, and applying one set to the other has been the most reliable source
of mistakes across all three.

## The maintainer's own files

Do not pick work off these or edit them unless told to:

`bugs.md`, `REPO-TODO.md` and `DaveStuff/luabinaries/bice/BiceLib/TODO.md`.

**`script/bicelib_lua.lua` may be edited** - the maintainer's word, 2026-10-14 - to switch a
BiceLib function on or off, with a comment saying what it does, as the file's other calls
have. It was on this list until then. Like the DLL beside it, it is edited in this repository
and **never copied into the game**: moving it there is the maintainer's step.

## The changelog

**`docs/changelog/` holds one file for each version of the mod, in the Keep a Changelog form.**
Its `README.md` says how a file is laid out. **The version in development is written in
`docs/changelog/dev.md`, and that is the file to add to.** It carries no number while it is
worked on (the maintainer's word): the file is named for its version only when that version is
released.

**The files of 10.42 to 15.1 are the changelogs as they were written for those releases**,
converted from the team's documents: their own sections, no day of release. Leave them as they
are - they are not to be regrouped into the four kinds of change or reworded.

**A change a player would notice gets its line there in the session it is made, without being
asked** (the maintainer's word) - under *Added*, *Changed*, *Removed* or *Fixed*, and
for the first three under the heading of its area.

- **What counts**: the mod's content; a change to the DLL that shows in play, the Utility's pages
  among them; a change to the installer a player meets; and what the mod's own files give a
  player on OpenHOI3 - a window, a text, a rule switched on in `common/openhoi_enhanced.txt`.
- **What does not**: tooling, the validator, documentation, and a fix to something this same
  version added - the player never saw that broken.
- **Write it for a player**: what is different in the game, one line, not which file was edited.
- **The file is the team's.** Add lines at the end of a list; do not reword, reorder or tidy
  what somebody else wrote.
- **It is markdown in UTF-8.** The Windows-1252 rule below is for the game's files, not for this.
- **On a release, and on the maintainer's word alone, `dev.md` becomes that version's file** -
  renamed to its number, the number and the day in its heading, its row in the table of
  `docs/changelog/README.md` - and a new `dev.md` is begun. `docs/changelog/README.md`,
  *Releasing a version*, has the steps.

## Things that have cost a session

- **Game and mod text is Windows-1252**, not UTF-8. Writing UTF-8 into a mod file turns umlauts
  into mojibake in-game, and anything read out of the running game has to be converted or they
  become `?`.
- **The engine swallows its own parse errors.** Every channel reaches a file, so a bad name is
  not an error to the engine - it is simply not the name of anything. "It loaded" means nothing.
- **A country with no flag `.tga` kills startup** at "Processing Flags". Check
  case-insensitively when adding a tag.
- **`zDsafeMoveFiles.py` clears the destination before copying**, which is why it keeps a
  `PreserveInScript` list. Any new file shipped alongside the DLL has to be added to it.
- **Numbers in the game's data are thousandths** - `237964731` is `237964.731`.

## The DLL

`DaveStuff/luabinaries/bice/BiceLib` builds `BiceLib.dll` and has its own `CLAUDE.md` with the
rules that matter for it. The one thing worth knowing from out here: **deploying copies the DLL
into this repository's `script/` folder and stops.** Moving it into the game install is the
maintainer's step and is never done automatically.

## Always

- **Never commit unless asked.**
- Scripts go in the scratchpad, written with the `Write` tool. Bash heredocs here mangle
  apostrophes and collapse escape sequences into real bytes; both have corrupted a file.
- The game install is **reference data**. Read it; never write to it.
- **No date in what you write, unless the point does not make sense without one** (the
  maintainer's word): not in a document, a comment or this file. A rule or a decision stands
  without the day it was made, and "the maintainer's word" needs no day after it. A date stays
  where the form asks for one - a released version's heading in `docs/changelog/` - and where
  the reader has to know when: since which day a path is stale, which of two stances is the later.
