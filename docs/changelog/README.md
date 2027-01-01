# BlackICE changelog

What changed in each version of the mod, one file for each version. From 16.0 on the files follow
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

| Version | Released | In short |
| --- | --- | --- |
| [dev](dev.md) | in development | |
| [16.0.5](16.0.5.md) | 2027-01-01 | Event, text and battle plan fixes, OpenHOI3 1.1.4 |
| [16.0.4](16.0.4.md) | 2026-12-28 | Event and text fixes, a surrounded Moscow falls sooner, OpenHOI3 1.1.3 |
| [16.0.3](16.0.3.md) | 2026-12-25 | Event and decision fixes, infrastructure of the Soviet Union and others, OpenHOI3 1.1.2 |
| [16.0.2](16.0.2.md) | 2026-12-22 | Infrastructure of 1936 for the British Isles, the USA, Sweden and Mongolia, Soviet factories, OpenHOI3 1.1.1 |
| [16.0.1](16.0.1.md) | 2026-12-21 | OpenHOI3 engine 1.1.0, OOB Browser commander marks, a memory report |
| [16.0](16.0.md) | 2026-12-20 | The installer, the in-game Utility, the reworked map |

## Earlier versions

| | |
| --- | --- |
| **15** | [15.1](15.1.md) · [15.0](15.0.md) |
| **14** | [14.1.2](14.1.2.md) · [14.1.1](14.1.1.md) · [14.1](14.1.md) · [14.0](14.0.md) |
| **13** | [13.1.0](13.1.0.md) · [13.0.0](13.0.0.md) |
| **12** | [12.1.1](12.1.1.md) · [12.1.0](12.1.0.md) · [12.0.4](12.0.4.md) · [12.0.3](12.0.3.md) · [12.0.2](12.0.2.md) · [12.0.1](12.0.1.md) · [12.0](12.0.md) |
| **11** | [11.3.5](11.3.5.md) · [11.3.4](11.3.4.md) · [11.3.3](11.3.3.md) · [11.3.2](11.3.2.md) · [11.3.1](11.3.1.md) · [11.3](11.3.md) · [11.2](11.2.md) · [11.1](11.1.md) · [11.0](11.0.md) |
| **10** | [10.5](10.5.md) · [10.42](10.42.md) |

These are the changelogs as they were written for each release, converted to markdown and otherwise left alone: the
sections are the ones of the time (Major Changes, General, Bug Fixes and so on) and not the four kinds of change
below, a section with nothing in it is left out, and no day of release is recorded. Versions before 10.42 have no
file here.

## How a file is laid out

```markdown
# BlackICE 16.0

## [16.0] - 2027-01-31

### Highlights
### Added
#### General
#### Units and combat balance
### Changed
### Removed
### Fixed
```

- **The version's heading** carries the day of the release as `YYYY-MM-DD`, and `Unreleased` until there is one.
- **The version in development is written in [`dev.md`](dev.md)**, under the heading `## [dev] - Unreleased`. It
  has no number of its own until it is released: which number it gets is decided then, and the file is named for it
  then (*Releasing a version*, below).
- **Highlights** come first: the handful of changes a returning player should read before anything else. This is the
  one heading Keep a Changelog does not have.
- **Then the four kinds of change, in this order.** One that would be empty is left out.

  | | |
  | --- | --- |
  | **Added** | Something that was not there before: an event, a unit, a technology, a page of the Utility |
  | **Changed** | Something that was there and is different now: a tweak, a buff, a nerf, a rework, a rename |
  | **Removed** | Something that is gone |
  | **Fixed** | Something that did not work as it was meant to |

- **Under Added, Changed and Removed, the changes are grouped by area**, each area a heading of its own, in this
  order and only where it has a line: General, Events/Decisions, Units and combat balance, Technology,
  Models/Graphics/Sounds, AI/LUA, Utility, Map, QoL/UI, GUI/GFX. **Fixed is one list.**

## Adding a line

- **Add the line with the change**, to the file of the version in development, `dev.md`, at the end of its list.
  A changelog written from memory on release day leaves things out.
- **Write it for a player**: what is different in the game, not which file was edited. One line; details go in
  bullets below it.
- **A fix to something this same version added gets no line.** The player never saw it broken.
- **Tooling, the validator and the documentation are not in the changelog.** The installer and the Utility are,
  where a player notices the change.
- Leave other people's lines as they wrote them.
- The files are plain markdown in UTF-8, unlike the game's own files. A name out of the script goes in backticks,
  so that its underscores stay: `` `repair_cost_multiplier` ``.

## Releasing a version

1. Rename `dev.md` to the version's number, `16.1.md`, and put the number in its title and its heading in place
   of `dev`.
2. Put the day of the release in that heading, take out the line that says it is in development, and give the
   version its row in the table above, in place of `dev`'s.
3. Start a new `dev.md` with `## [dev] - Unreleased`, and give it the row at the top of the table.
4. Set `SAVE_COMPATIBLE` in `releaseCommon.py` to the earlier versions whose saves this one loads, newest first, or
   empty it where this version changes what a save holds: on OpenHOI3 the lobby lists their saves below this
   version's own, marked with a green arrow. The player's settings need nothing set: they are taken over from the
   version played last, of all that have a file here.
5. Commit, tag the commit `v16.1` and push the tag: the *Build installer* action builds `BlackICE 16.1 Setup.exe`
   and publishes it as the release of the tag, its notes the Highlights of the version's file
   ([installer/README.md](../../installer/README.md), *Publishing a release*). It stops in its first minute where
   steps 1 and 2 were not done.
