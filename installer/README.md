# BlackICE installer

Builds a single `BlackICE <version> Setup.exe` that puts the mod and the
[OpenHOI3](https://github.com/Dsafe1/OpenHOI3) engine it is played on into the
game's folder. **It changes nothing of the original game**: OpenHOI3 only reads
the install, and the mod no longer supports the original.

## Building a release

```
python installer/fetchEngine.py           # once, and again when ENGINE_VERSION changes
python installer/buildInstaller.py 15.2
```

A test build takes the engine's newest build instead of the release the mod names:

```
python installer/fetchEngine.py --latest  # again whenever the engine has moved on
python installer/buildInstaller.py GitHub
```

The result lands in `installer/output/`. Nothing else is needed — no zip, no
converting it to a self extracting archive.

Or run it on a runner: the **Build installer** action
(`.github/workflows/build-installer.yml`) does the same thing from the Actions
tab and uploads the exe as the run's artifact. It takes a version, which engine
to ship (`auto`, `named` or `latest`; see *The OpenHOI3 engine* below). See the [root README](../README.md).

### The release "latest"

**The release `latest` is always the newest state of `master` on the newest
build of the engine**, the *Latest installer* action
(`.github/workflows/build-latest.yml`) sees to it. It is a pre-release, its
installer is always at
`https://github.com/oumajgad/BlackICE/releases/download/latest/BlackICE.latest.Setup.exe`,
and its notes name the commit and the engine built and carry what `dev.md` has so
far.

- **It is checked at every push to `master` and once an hour**
  (`latestBuild.py`): the push for a change of the mod, the hour for a change of
  the engine, whose repository cannot start an action of this one. Built only
  where something the installer ships has changed, or the engine has.
- **It waits for the engine**: while OpenHOI3 is building its own `latest` the
  check waits, up to 40 minutes, so a change pushed to both is not shipped on the
  engine from before it. If the engine's build fails, its last good one is taken.
- **A build that failed is not tried again by the hour**, only by the next push,
  by a new engine or by hand - *Run workflow*, with `force` to build in any case.
- **It installs as `BlackICE latest`**, beside the numbered versions and with
  saves of its own, and not as `BlackICE GitHub`: that folder is where a
  developer's working copy is, and this installer empties the mod's folders
  before it fills them, so that a file the mod no longer has does not stay. The
  player's `stats` are kept.
- **The tag is not moved** with each build; the notes say which commit it is.

### Publishing a release

**Push a tag `v<version>` and the same action builds that version and publishes
it**: the tag `v16.1` builds `BlackICE 16.1 Setup.exe` - the `v` is the tag's
alone, the version is `16.1` - on the engine the mod names, and makes the release *BlackICE 16.1* of the tag on GitHub with the installer
attached. GitHub writes the file's name with dots for its spaces,
`BlackICE.16.1.Setup.exe`.

```
git tag v16.1
git push origin v16.1
```

- **The release's notes are written by `installer/releaseNotes.py`**: how to
  install, the *Highlights* of `docs/changelog/16.1.md` with a link to the whole
  file, the OpenHOI3 engine shipped with the link to its source - which the GPL
  asks of whoever ships it - and the installer's SHA-256. `python
  installer/releaseNotes.py 16.1` prints them.
- **A release wants its changelog.** Before anything is built the action runs
  `releaseNotes.py 16.1 --check` and stops where `docs/changelog/16.1.md` is not
  there or its heading has no day ([docs/changelog/README.md](../docs/changelog/README.md),
  *Releasing a version*). The engine the mod names has to be released too:
  `fetchEngine.py` stops where it is not.
- **A tag with anything after the number is a test build**: `v16.1rc1` builds
  `BlackICE 16.1rc1 Setup.exe` and publishes it as a pre-release, asked nothing of
  the changelog. It ships the engine the mod names, like a release; a candidate
  on an engine not yet released is built by hand, with `engine` set to `latest`.
- **A run of the tag again replaces the installer** of the release that is
  there and leaves its notes as they are, so notes edited on GitHub stay.
- **Started by hand the action publishes nothing**, whatever version it is given.

### Requirements

| Tool | Why | Where |
| --- | --- | --- |
| Inno Setup 6 | compiles the installer | `winget install JRSoftware.InnoSetup` |
| Python 3 | the build scripts | already installed |

`buildInstaller.py` finds `ISCC.exe` through Inno's own registry entry, so it
works whether Inno was installed per user (winget) or into Program Files. Set
the `ISCC` environment variable to override.

### Flags

- `--any-engine` — ship whatever engine is unpacked in `installer/openhoi`, not
  only the release the mod names. A test build (the version `GitHub` or `latest`) does so
  anyway; this is for a build under another version, a release candidate on an
  engine not yet released. Such an installer is no release.
- `--skip-validation` — build even when BICE Validator finds a file the game cannot
  read past. Before building, the build runs the validator's code mode
  ([`tools/BiceValidator`](../tools/BiceValidator/README.md)), stops on a new unmatched
  bracket, unclosed quote or key with no value, and counts everything else in the log.
- `--fast` — no compression, so a build takes ~30 s instead of a long LZMA2 run.
  For trying out wizard changes only. Such a build is ~2.5 GB, runs unelevated,
  and prints `do not publish`.

  A `--fast` build installs **per user** (HKCU) under its own `AppId` and calls
  itself `(TEST BUILD - not a release)` in the apps list, so it can never be
  mistaken for, or silently sit beside, a real all-users install. **Always
  remove a test install by running its uninstaller** — deleting the folder
  leaves a dead entry in the apps list with no way to remove it from the UI.

## What the installer does

| Step | |
| --- | --- |
| The game's folder | guessed where possible, and checked: OpenHOI3 reads the game's own files from it |
| The mod | into `tfh\mod\BlackICE <version>`, without the DLLs of `script/`, which only the original loaded |
| The engine and its launcher | into the same folder, see *The OpenHOI3 engine* |
| Shortcuts | on the desktop and in the Start menu, each a box the player can untick |
| Other versions | listed, and removed if ticked |

**It needs a 64 bit Windows 10 (version 1607) or later**, which is what the
engine's .NET 8 runs on, and refuses to start on anything older
(`ArchitecturesAllowed`, `MinVersion`). Nothing has to be installed beside it: the
engine brings its own .NET, the statistics tool
(`stats/visualizeStatisticCLI.exe`) its own Python, and neither uses a library that
is not part of such a Windows.

Up to version 16 the installer also set up the original game: it patched
`hoi3_tfh.exe` for 4 GB of memory, moved the sprites in `gfx\anims` aside,
replaced `lua5.1.dll`, turned on Windows' crash dumps, installed Microsoft's
runtimes and offered DXVK and a borderless window. All of that is gone, but the
uninstaller still undoes it - see *What is reversible*.

### The uninstaller's name

Inno hardcodes it as `unins000.exe` and has no directive to change it. Renaming
it afterwards would stop Setup finding the previous install's log, which is how
reinstalling merges versions, so instead it lives in `{app}\BlackICE uninstall\`
rather than loose in the game folder where it reads like it might be the game's
own. The Start menu also gets a plainly named `Uninstall BlackICE` icon, and the
apps list entry is `BlackICE <version>`.

### The OpenHOI3 engine

The engine is a core part of every installer, not a component the player can
untick, and the build stops without it.

The mod is made for **one release** of the engine, named in
`releaseCommon.ENGINE_VERSION` (`openhoi3-1.0.0` is the tag `v1.0.0`). Moving to
a newer engine is changing that line. The binary is never committed:
`fetchEngine.py` downloads that release's engine and launcher archives from the
engine's GitHub releases, checks them against the release's `SHA256SUMS.txt`,
refuses an engine whose `engine.txt` says another version than the mod names,
and unpacks them into `installer/openhoi/`. `--from <folder>` takes the archives
from OpenHOI3's own `export/release` folder instead, for an engine that is not
published yet.

**A test build ships the engine's newest build instead.** OpenHOI3's pipeline
publishes two kinds of release: a numbered one for each tag `v<x>`, which stays
as it is, and one under the tag `latest` (`releaseCommon.ENGINE_LATEST_TAG`),
which it makes again at every change to its main branch. `fetchEngine.py
--latest` takes that one - its archives are named `...-latest.zip` whatever
version they hold, and it is fetched again only when the release's
`SHA256SUMS.txt` has changed - and `buildInstaller.py` ships it where the
version is `GitHub` or `latest`, writing into the `.mod` the version that engine's own
`engine.txt` says, `openhoi3-<date>-<commit>`. So nobody names an engine for a
test build, and a release cannot ship one by accident: under any other version
the build stops at an engine that is not `ENGINE_VERSION`, unless it is told
`--any-engine`. `--from <folder>` with a folder that holds one engine other than
the named release - a build between two releases - takes it the same way.

On GitHub, *Build installer* has an `engine` input: `auto` (the default) is
`latest` for the versions `GitHub` and `latest`, and `named` for any other; `latest` and
`named` say it outright.

Both go **inside the mod's own folder**, with every version of the mod:

```
tfh\mod\BlackICE 16.0.mod             engine = "openhoi3-1.0.0"
tfh\mod\BlackICE 16.0\engine\         OpenHOI3.exe, engine.txt
tfh\mod\BlackICE 16.0\launcher\       OpenHOI3.Launcher.exe
```

- The `.mod` gets the line `engine = "..."` when a release is built
  (`releaseCommon.writeModFile`). The template in `Mod File/` has no
  such line on purpose: a working copy is played on whatever engine its
  developer has built.
- The launcher takes the `engine` folder beside its own as its own engine, so
  the one copy also plays the base game and any mod that names no engine.
- Per version, so a new version of the mod brings its own launcher and nothing
  has to stay compatible with an older one. Removing a version removes its
  engine with it; nothing of OpenHOI3 is installed anywhere else.

The engine is under the GPL-3.0. Its source is the tag the release was built
from, `ENGINE_REPOSITORY/tree/<tag>`; a release of the mod has to carry that
link, and the engine's own licences travel inside the two folders.

### The shortcuts

One, on the desktop and in the Start menu:

```
BlackICE 16.0 (OpenHOI3)        tfh\mod\BlackICE 16.0\launcher\OpenHOI3.Launcher.exe
                                --install="<game folder>" --mod="mod/BlackICE 16.0.mod"
```

It opens the OpenHOI3 launcher with this install and this version already
ticked; Play starts it. The name still says OpenHOI3, because a version 16 kept
beside it has a shortcut `BlackICE 16.0 (original game)` as well.

### Where saves live

Not in the game folder:

```
Documents\Paradox Interactive\Hearts of Iron III\BlackICE <version>\
```

One folder per version, holding that version's saves - in `save games\openhoi` -
and its settings.

This is why removing a version is safe, and why the installer, the uninstaller
and the forum instructions all name the path rather than just promising saves
are untouched.

### Versions

Every version shares one `AppId`, so there is a single entry in Windows'
installed apps list and installing 15.1 over 15.0 relabels it rather than adding
a second. Uninstalling removes the files from every version installed into that
folder — Inno merges the uninstall logs.

The mod folders themselves are versioned (`tfh\mod\BlackICE 15.0`), so without
help an old release would sit there costing ~2.4 GB with nothing in the UI
pointing at it. `oldversions.iss` finds them, shows what each one takes, and
offers to remove them. They are **unticked by default**, because a folder is
deleted outright, and the ones ticked are listed again on the "Ready to install"
page. The page says "other versions", since a newer one is listed too, and it is
skipped when there is nothing to remove.

The scan runs on leaving the game folder page, as does the folder check, so
`DisableDirPage=no` has to stay. Inno's default is `auto`, which skips that page
once an earlier install is found, and both with it.

Removal happens **after** the new version is installed, so a failed install
never costs anyone the version they already had, and the scan excludes the
folder being installed so a reinstall cannot delete itself.

The uninstaller offers the same choice (`uninstallpick.iss`), because otherwise
there is no way to drop an old version short of reinstalling. It shows a custom
form — uninstallers have no wizard pages — from `InitializeUninstall`, which is
the last point at which the uninstall can still be called off:

- **everything ticked** → a real uninstall: Inno removes what it installed, the
  entry goes, and where an earlier installer changed the original game, the
  offer to put that back follows.
- **only some ticked** → housekeeping: those folders go, `InitializeUninstall`
  returns False so Inno removes nothing else, and the entry is relabelled to the
  newest version still present so the apps list never names a version that is
  gone. The game itself is left completely alone.
- **a silent uninstall** skips the form and removes everything, as a silent run
  should.

#### What counts as a version

Only `BlackICE ` followed by a **digit**, and the rolling build `BlackICE latest`,
which only an installer makes. `BlackICE 15.0` yes, `BlackICE GitHub`
no — that last one is a working copy someone develops against, and offering it
for deletion would be a disaster. Anything else sharing the
folder, such as `HoI3PosEd release`, is likewise untouched.

Junctions and symlinks are skipped outright: deleting through one would reach
out of the game folder and take whatever it points at with it.

#### A removed version's shortcuts

A version's Start menu entries and desktop icons are in Inno's uninstall log and
nowhere else, so a full uninstall takes them but removing one version does not.
Until 2026-11-30 both kinds of removal left them behind, pointing at a folder that
was gone. Now, after the installer's removal step and after a partial uninstall,
`RemoveStaleShortcuts` sweeps both Start menus' `BlackICE` folder and both
desktops for shortcuts that are:

- named for a version (`BlackICE 16.0rc1`, with or without `(original game)` or
  `(OpenHOI3)`) whose folder is no longer in `tfh\mod`, **and**
- aimed somewhere inside this game folder. A second copy of the game can have
  versions of its own, and their shortcuts are left alone.

The installer runs the sweep every time, not only when it has just removed
something, so it also clears what an earlier installer orphaned.

Saves are never touched: each version's `user_dir` is
`Documents\Paradox Interactive\Hearts of Iron III\BlackICE <version>`, outside
the game folder, so a removed version can be reinstalled and its campaigns
resumed.

`AppId` must never change once a version has shipped — it is the key Windows
finds the mod under, and a new one would orphan every existing install.

### What is reversible

The installer changes nothing of the original game, so on a fresh install there is
nothing to put back. The installers up to version 16 did, and the apps list has
one entry for all versions, so the uninstaller of a later one is what has to undo
it. `originalgame.iss` looks for what they left and offers to put back:

- `hoi3_tfh.exe` - from `hoi3_tfh.exe.preBlackICE`
- the sprites in `gfx\anims` - moved back out of `gfx\anims\backup`
- `lua5.1.dll` - from `lua5.1.dll.preBlackICE`. This one is put back without
  asking where it would otherwise be missing, because Inno deletes the mod's copy
- the crash dump setting, only where it holds the values the installer wrote:
  `DumpCount` 5 and `DumpType` 1 or 2 under
  `HKLM\SOFTWARE\Microsoft\Windows\Windows Error Reporting\LocalDumps\hoi3_tfh.exe`,
  in the 64 bit view of the registry

The restore runs at `usPostUninstall`, **after** Inno deletes the files it
installed. Doing it at `usUninstall` puts `lua5.1.dll` back only for Inno to
delete it a moment later.

DXVK and the borderless fix are asked about **separately**, and only when they
are there: both work just as well on plain HoI3, so removing BlackICE is no reason
to assume they are unwanted. A silent uninstall undoes everything without asking.
`Documents\Paradox Interactive\v2winfix.ini` is left alone, because the other
Paradox games v2winfix supports use it too.

None of this happens **while installing**: a version 16 kept beside the new one may
still be played on the original game, and needs it.

## Layout

```
installer/
  BlackICE.iss        the wizard: pages, files, tasks, install steps
  inc/
    gamefolder.iss    finding and validating the base game folder
    originalgame.iss  undoing what installers up to version 16 changed in the original game
    oldversions.iss   finding and removing older BlackICE versions
    uninstallpick.iss which versions to remove, asked on the way out
  fetchEngine.py      downloads the OpenHOI3 engine and launcher: the release the mod names, or the newest build
  releaseNotes.py     the notes of a release on GitHub, and the check that a version's changelog is ready for one
  latestBuild.py      whether the release "latest" has to be built again, for the Latest installer action
  buildInstaller.py   stamps the version, runs ISCC
  openhoi/            gitignored, filled by fetchEngine.py: engine/ and launcher/
  staging/            gitignored, the generated .mod
  output/             gitignored, the built installer
```

`releaseCommon.py` in the repo root holds the definition of what a release is:
the folders the mod is made of, where it goes inside the game, the two lines
that carry the version, and the release of OpenHOI3 it is made for.

`BlackICE.iss` lists those folders one by one rather than walking the tree, so
`buildInstaller.py` checks the two agree before compiling (`checkIssCoverage`)
and refuses to build if they do not. Without that, adding a new top level folder
to the mod would leave it silently out of the installer — the build would
succeed and the mod would be broken with nothing pointing at why.

## Gotchas

Things that cost time once and would again:

- **Every include must start with `[Code]`.** The files are concatenated, so
  when one starts the parser is still inside the previous one's `[Code]`
  section, and a leading `;` banner gets fed to the Pascal compiler.
- **No source line may begin with `[` or `#`.** A wrapped `Format(...)`
  argument list starting a line reads as a section header, and a wrapped
  `#13#10` reads as a preprocessor directive. Keep both on the previous line.
- **ISCC takes one script.** Directives like `Compression` cannot be overridden
  from the command line; `--fast` switches them through a `FastBuild` define.
- Calling `ISCC.exe` from Git Bash mangles `/D...` arguments into paths. Go
  through `buildInstaller.py`, which uses `subprocess` directly.
- **`/SUPPRESSMSGBOXES` does not reach a `MsgBox` called from code.** It only
  silences Inno's own prompts. A code `MsgBox` will stop a `/VERYSILENT` run
  dead and wait for a click, which is invisible in a scripted test and makes
  results depend on whatever got clicked. Guard every one with
  `UninstallSilent()` / `WizardSilent()`.
- Editing these files through a shell heredoc eats backslash escapes: `inc\b...`
  becomes a backspace byte and `gfx\a...` a bell. Use an editor, or a Python
  script reading the pattern from `argv`, for anything containing a path.
- Inno refuses to build a single file installer above ~2.1 GB. The payload is
  2.4 GB raw but around 800 MB compressed, so there is room;
  `buildInstaller.py` warns if that headroom ever drops below 150 MB, at which
  point `DiskSpanning=yes` splits it into an exe plus `.bin` files.
