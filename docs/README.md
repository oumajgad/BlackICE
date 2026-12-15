# BlackICE documentation

## Modding

- **[The Paradox script language](script/README.md)** - how the game's text files work,
  with a worked event, and the one trap worth knowing before anything else: a key the
  engine does not recognise is dropped in silence.
  - [Scopes](script/scopes.md) - who a block is about
  - [Triggers](script/triggers.md) - all 152 conditions
  - [Effects](script/effects.md) - all 91 effects
  - [Modifiers](script/modifiers.md) - the named values a modifier can change
  - [Orders of battle](script/oob.md) - the unit files in `history/units/`

- **[The Lua API](lua/README.md)** - the country AI is code, not data. How the files load,
  where the engine calls in, and why nothing that comes out of the game is a plain Lua
  value.
  - [Values and containers](lua/types.md) - `CFixedPoint`, `CString`, tags, lists
  - [The world](lua/world.md) - game state, countries, provinces, diplomacy, war
  - [Units, production and technology](lua/military.md)
  - [Government, laws and ministers](lua/politics.md)
  - [The AI objects](lua/ai.md) - what a tick function is handed
  - [Commands and diplomatic actions](lua/commands.md) - the only way to change anything

- **[One mod, two engines](openhoi/README.md)** - from version 16 the mod plays on the original and on OpenHOI3.
  What a file read by both may hold, where the things for OpenHOI3 go, and the two Lua globals that say which engine
  is running.

## Work in progress

- **[Late game rework (v17)](late-game-rework-v17.md)** - how the Second World War ends in games of the AI's and of
  players, theatre by theatre, the countries restored for it, what the test games showed, and what is planned to 1968.

## Playing

- [Keyboard shortcuts](../Shortcuts.txt)

## Releasing

- [The installer](../installer/README.md) - how the setup exe is built, and why it does
  what it does
- [Install instructions for players](../installer/installInstructions.txt) - the text that
  goes on the forum post

## Digging into the engine

The mod ships a DLL, BiceLib, built from work that reverse engineered parts of the game.
Those notes are extensive and live in their own repository beside this one, in
[`hoi3-reversing/`](../../hoi3-reversing/).
The one most relevant to modding is
[`findings/FINDINGS-script.md`](../../hoi3-reversing/findings/FINDINGS-script.md),
which is where the trigger and effect lists above came from. The Lua pages come from the
same place: `luabindExtract.py` recovers every exported function's signature out of the exe.

- **[What BiceLib does](bicelib/features.md)** - every feature of the DLL as behaviour,
  with no address or offset in it: the fixes and rules, the tooltip and effect texts, the
  command framework, the in-game utility page by page, and the tooling. Written for a
  reader who cannot open the DLL's source.
