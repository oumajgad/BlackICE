# BlackICE for Hearts of Iron III
### This is the official repo for the mod.

### Documentation
Everything is in **[docs/](docs/README.md)**. The main ones:

| | |
| --- | --- |
| [The Paradox script language](docs/script/README.md) | How the game's text files work, with a worked event. Start here before writing any. |
| [Triggers](docs/script/triggers.md) · [Effects](docs/script/effects.md) · [Scopes](docs/script/scopes.md) · [Modifiers](docs/script/modifiers.md) | Every keyword the engine accepts - 152 conditions and 91 effects, read out of the game itself |
| [Orders of battle](docs/script/oob.md) | The unit files in `history/units/` - the land, naval and air hierarchies, and the production queue |
| [The Lua API](docs/lua/README.md) | The country AI is code, not data: how the files load, where the engine calls in, and what it hands a script |
| [BlackICE on OpenHOI3](docs/openhoi/README.md) | The mod is made for [OpenHOI3](https://github.com/Dsafe1/OpenHOI3) and no longer supports the original game; the releases of version 16 play on both. Where the things for OpenHOI3 go and what they can do |
| [Changelog](docs/changelog/README.md) | What changed in each version, one file for each |
| [Keyboard shortcuts](Shortcuts.txt) | |
| [The installer](installer/README.md) | How the setup exe is built |

If you are about to write an event or a decision, the one thing worth knowing up front is
that **a key the engine does not recognise is silently dropped** - the condition never
fires, nothing is logged, and nothing looks broken. Five keys that read perfectly
reasonably do exactly that; they are listed
[here](docs/script/triggers.md#keys-that-do-not-work).

### Checking your changes
Run **`tools/BiceValidator/dist/BiceValidator.exe`** - it needs no Python and finds the
mod by itself. It catches what the game swallows without a word: a bracket in the wrong
place (and says where it really went wrong), a key the engine does not know, an effect
written where only conditions are read, an event fired that does not exist. Tick
**Changed files only** to see just what you touched. See
[tools/BiceValidator](tools/BiceValidator/README.md).

If you edit in VS Code, also install the BlackICE Script extension once, from VS Code's
terminal:

    .\tools\BiceValidator\dist\install-vscode-extension.ps1

It underlines the same problems while you type, colours the script, and makes VS Code
open and save these files in the encoding the game reads. If Windows refuses to run the
script, use `powershell -ExecutionPolicy Bypass -File` followed by the same path.

### How to build a test version
There is a GitHub action which builds the installer: a single
`BlackICE <version> Setup.exe`. Run it and point it at the base game folder (the
one with `hoi3_tfh.exe` in it) - there is nothing to extract and no zip inside a
zip.

Start it from the **Actions** tab, pick **Build installer**, and press **Run
workflow**. Three options:

| Option | What it does |
| --- | --- |
| **version** | Stamped into the build. Leave it as `GitHub` for a test version, or give a release number like `15.2`. |
| **engine** | Which OpenHOI3 engine the installer ships. Leave it as `auto`: a test version takes the engine's newest build, any other version the engine release the mod names. `named` and `latest` force one or the other. |
| **bundle_runtimes** | Includes the Microsoft runtimes (C++, DirectX) so the installer can fix a machine that is missing them. Adds about 56 MB and a few minutes. Untick it for a quicker test build. |

When it finishes, download the artifact from the run's summary page. It is kept
for 30 days. The screenshots below show where to start an action and where the
download is.

Running it costs nothing: Actions minutes and artifact storage are both free for
public repositories on GitHub's standard runners.

![First](https://github.com/oumajgad/BlackICE/blob/master/DaveStuff/action1.png?raw=true "How to start an action")
![Second](https://github.com/oumajgad/BlackICE/blob/master/DaveStuff/action2.png?raw=true "Where to download the file")

The installer also patches `hoi3_tfh.exe` for 4 GB of memory, moves the unused
3D sprites aside and installs any missing runtimes - all the steps that used to
be done by hand after extracting the zip. From version 16 it installs the
OpenHOI3 engine and its launcher inside the mod's folder as well, and makes two
shortcuts: one that starts the mod on OpenHOI3, one on the original game. The mod
no longer supports the original, so use the first; the second is still made for
now.

To build one locally instead, see [installer/README.md](installer/README.md).

### How a release is made
Pushing a tag `v<version>` runs the same action for that version and publishes
the installer as the tag's release on GitHub: the tag `v16.1` gives the release
*BlackICE 16.1* with `BlackICE 16.1 Setup.exe`. The version's changelog has to
be written first. [installer/README.md](installer/README.md), *Publishing a
release*, has the steps.

### Where to get older versions?
Versions from 10.33 onwards can be downloaded from my ([@Dsafe1](https://github.com/Dsafe1)) [GoogleDrive](https://drive.google.com/drive/folders/17b5sYNkG1sfR8vqJHtatweoxQaWM4icy?usp=drive_link)
