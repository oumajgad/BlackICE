# Overview

`BiceLib.dll` is a C++ module loaded into `hoi3_tfh.exe` to do what the game's own Lua API
cannot:

* read the running game's state straight out of memory
* patch bugs at runtime, either by rewriting a few bytes or by standing in front of a
  function and doing the work in C++
* add to or change existing game mechanics
* add variables to what the game's own tooltips and effect texts say
* draw an in-game utility overlay

**It runs inside the game's own process.** Addresses are resolved against the module base
at load, so nothing here is tied to where Windows happens to put the image, and patches are
applied to live code. An earlier version read the game from outside; that is no longer how
any of this works.

Two other files cover the parts this one does not:

| | |
| --- | --- |
| `README-imgui.md` | the utility overlay - what it draws, how it is switched on, how it gets on screen |
| `reversing/README.md` | how the addresses in here were found, and the tooling that finds more. `reversing/` is the fact base, a repository of its own since 2026-10-07, normally checked out as `hoi3-reversing` beside the mod |

Everything below is the Lua API, grouped as it is grouped in Lua. Almost all of it is
switched on from `script/bicelib_lua.lua`, which runs once per session.

**Every switch hands back a boolean** - the `activate...`, `fix...`, `enable...` and
`disable...` functions and the patches: whether it went in, with the reason in the console
where it did not. That holds whether or not an entry below lists a return value.

`docs/bicelib/features.md` at the mod's root describes the same features as behaviour, with
no address in it, for a reader who cannot open this source.

## Loading it

* **BiceLib.setModuleBase()**
    * Prints the base of `hoi3_tfh.exe` to the console, and nothing else.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * It used to store the base, and every hook needed it to have been called first. The
          base is now found as the DLL loads, so the order no longer matters; the function
          is kept so scripts that call it keep working.
* **BiceLib.startConsole()**
    * Opens a console window for the module's own logging - every `INFO`, `WARNING` and
      `ERROR` line in this document's functions goes there.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * Quick-edit mode is turned off deliberately: clicking in a Windows console selects
          text and **freezes the process that owns it** until the selection is cleared.
        * Does nothing if called twice.
* **BiceLib.stopConsole()**
    * Detaches the console so its window can be closed.
    * **Params**: /
    * **Return values**: /

## BiceLib.GameInfo
* **getCountryFlags(string countryTag)**:
    * Get a list of all current countryflags
    * **Params**:
        * *countryTag*: The TAG for which to retrieve the flags
    * **Return values**:
        1. *flags*: List of strings
    * **Notes**:
        * The first call can take up to a second to complete since it needs to find the country in memory. Subsequent calls are near instant due to caching. The cache is shared between *GameInfo* functions.
* **getCountryVariables(string countryTag)**:
    * Get a map of all current countryVariables
    * **Params**:
        1. *countryTag*: The TAG for which to retrieve the variables
    * **Return values**:
        1. *vars*: Mapping of *name (string)* -> *value (number)*
    * **Notes**:
        * The values are in the fixed point number format. E.g. if the returned value is 12050, then the ingame representation is 12.05
        * The first call can take up to a second to complete since it needs to find the country in memory. Subsequent calls are near instant due to caching. The cache is shared between *GameInfo* functions.
* **getCountryActiveEventModifiers(string countryTag)**:
    * Get a map of all current event modifiers and their expiry date
    * **Params**:
        1. *countryTag*: The TAG for which to retrieve the variables
    * **Return values**:
        1. *modifiers*: Mapping of *name (string)* -> *expiry date (string)*
    * **Notes**:
        * The first call can take up to a second to complete since it needs to find the country in memory. Subsequent calls are near instant due to caching. The cache is shared between *GameInfo* functions.
* **getCountryGeneralModifiers(string countryTag)**:
    * Get a map of the country's general modifiers and their current values
    * **Params**:
        1. *countryTag*: The TAG for which to retrieve the modifiers
    * **Return values**:
        1. *modifiers*: Mapping of *name (string)* -> *value (number)*, or *nil* if the tag wasn't found
* **getCountryOffmapIc(string countryTag)**:
    * Gets the offmap ic value of a country
    * **Params**:
        1. *countryTag*: The TAG for which to retrieve the variables
    * **Return values**:
        1. *offmapIC*: integer / nil if the countryTag wasn't found
    * **Notes**:
        * requires the offmap IC patch to be active
* **getCountryResourceConversion(string countryTag)**:
    * What a country may convert today under `customResourceConversion` - the caps a
      player's own amounts are held to, worked out by the same code the patch uses
    * **Params**:
        1. *countryTag*: The TAG to ask about
    * **Return values**:
        1. a table, all in stockpile units, or *nil* if the tag wasn't found or the patch is not on:
            * *oil_rate*: the crude oil one energy makes
            * *energy_cap*: the most energy it may spend a day
            * *energy_floor*: the energy industry needs today, which is never converted
            * *crude_cap*: the most crude oil it may refine a day
            * *played*: whether a person plays it, so that its own settings apply
* **getProvinceDetails(number provinceId)**:
    * Gets details of a province
    * **Params**:
        1. *provinceId*: The ID of the province
    * **Return values**:
        1. *details*: A table with the following entries: 
            - id            -> number
            - supply_pool   -> number
            - fuel_pool     -> number
            - oil           -> number
            - metal         -> number
            - energy        -> number
            - rares         -> number
            - manpower      -> number
            - leadership    -> number
            - modifiers     -> table with the following entries
                - local_ic          -> number
                - local_oil         -> number
                - local_energy      -> number
                - local_metal       -> number
                - local_rares       -> number
                - local_leadership  -> number

## BiceLib.Leaders
* **activateRankSpecificTraits()**
    * Ranks specific traits are traits which exists in 2 states. "Active" and "InActive". The 2 states are 2 different traits, which get exchanged when a rank change to the specific rank occurs.
    * This can be used to represent a leaders ability (or inability) at certain command levels.
    * Use the *addRankSpecificTrait* function to register traits.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * The traits display will only be updated after reopening the leader list.
* **addRankSpecificTrait(string activeName, string inActiveName, number lowerRank, number upperRank)**
    * Register a trait pair to a rank.
    * Traits **MUST** be prefixed with **rankSpecificTrait_**
    * **Params**:
        1. *activeName*: The full name of the rank in its active state
        2. *inActiveName*: The full name of the rank in its inactive state
        3. *lowerRank*: The first rank at which the trait should be in the *active* state
        4. *upperRank*: The last rank at which the trait should be in the *active* state
    * **Return values**:
        1. *success* (boolean): If the specified trait can't be found this will be *false*
    * **Notes**:
        * The traits display will only be updated after reopening the leader list.
* **checkRankSpecificTraitsConsistency()**
    * Goes through all leaders and checks if their rank specific traits match their current rank.
    * **Params**: /
    * **Return values**: /
* **addTraitToLeader(int leaderId, string traitName)**
    * Adds a trait to a leader.
    * **Params**:
        1. *leaderId*: The ID of the leader
        2. *traitName*: The full case-correct in-code name of the trait
    * **Return values**:
        1. *success* (boolean): If the specified trait or leader can't be found this will be *false*
    * **Notes**:
        * The traits display will only be updated after reopening the leader list.
        * This can add the same trait multiple times. During a save load the excess traits are removed.
* **getLeaderDetails(int leaderId)**
    * Gets everything known about one leader - name, rank, skill, experience, traits, what
      he commands.
    * **Params**:
        1. *leaderId*: The ID of the leader
    * **Return values**:
        1. *details*: A table, or *nil* if no leader has that id
* **activateLeaderListShowMaxSkill()**
    * This will make the ingame leader list also display a leaders max skill.
    * Max skill will be displayed inside parentheses following the current skill e.g.: "3 (7)"
    * **Params**: /
    * **Return values**: /
* **activateLeaderListShowMaxSkillSelected()**
    * The same for the currently active leader in the leader list.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * Either name installs both - the list and the selected leader - so calling one is
          enough; the second is kept so scripts that call it keep working.
* **activateCtrlUnassignSelected()**
    * Holding **Ctrl** while confirming the "unassign all leaders" dialog unassigns only the
      leaders of the units that are selected. With Ctrl up the dialog does what it always
      did.
    * **Params**: /
    * **Return values**:
        1. *ok*: whether the hook went in
    * **Notes**:
        * Multiplayer safe: the key is read on the machine of the player who clicked, which
          then posts one command for each selected unit, each naming its own unit.
          `Hooks/UnassignSelected.hpp` has the details.
* **activateOobLeaderRanks()**
    * Gives a leader an order of battle puts on a land unit the rank the game itself wants
      for that unit: division 1, corps 2, army 3, army group and theatre 4. He is raised or
      lowered to it, and put in service if he is not yet - a leader whose history dates his
      first rank after today would otherwise be set back to rank 1 on that date.
    * **Params**: /
    * **Return values**:
        1. *ok*: whether the hook went in
    * **Notes**:
        * Only while an order of battle file is read - `load_oob`, a new game's history, the
          custom game setup's reset of its units - and never while a save is loaded.
        * Fleets, air units, a leader of the wrong arm and **another country's leader** are
          left as they are.
        * Safe in multiplayer as long as every player switches it on the same way: it reads
          only game state, where the order of battle's own units are made.
* **activateHistoryLeaderRanks()**
    * A leader whose history dates his first `rank` after the game's start comes into
      service on that day at the rank the line names. The game makes him rank 1 whatever
      it says.
    * **Params**: /
    * **Return values**:
        1. *ok*: whether the hook went in
    * **Notes**:
        * A later `rank` line, for a leader already in service, is still never applied.
        * A leader an order of battle has already put in service keeps the rank his unit
          gave him.

## BiceLib.Units
* **setCorpsUnitLimit(int newLimit, string countryTag)**
    * set the limit of unit attachements for corps
    * **Params**:
        1. *newLimit*: The new limit
        2. *countryTag*: The country for which this limit should apply. To set a default use the "---" tag.
    * **Return values**: /
* **setArmyUnitLimit(int newLimit, string countryTag)**
    * set the limit of unit attachements for armies
    * **Params**:
        1. *newLimit*: The new limit
        2. *countryTag*: The country for which this limit should apply. To set a default use the "---" tag.
    * **Return values**: /
* **setArmyGroupUnitLimit(int newLimit, string countryTag)**
    * set the limit of unit attachements for army groups
    * **Params**:
        1. *newLimit*: The new limit
        2. *countryTag*: The country for which this limit should apply. To set a default use the "---" tag.
    * **Return values**: /
* **addCommandLimitTrait(string traitName, int effect)**
    * register a trait which should have an effect on the unit limit
    * **Params**:
        1. *traitName*: The name of the trait
        2. *effect*: How many more (or less) units should be able to be attached
    * **Return values**: /
    * **Notes**:
        * This is more of a soft effect since you can assign a leader with this trait, attach a unit, unassign the leader.

## BiceLib.Navy
* **setScreenPenalty(int newPenalty)**
    * set the defence penalty capital ships will receive if they don't have enough screens in their fleet (vanilla is 33%)
    * **Params**:
        1. *newPenalty*: The new penalty
    * **Return values**: /
* **setScreensPerCapitalRatio(int newRatio)**
    * set the ration of screens needed per capital ship (vanilla is 1)
    * **Params**:
        1. *newRatio*: The new ratio
    * **Return values**: /

## BiceLib.BytePatches
Patches which only need a few bytes to be changed.
* **fixMinisterTechDecay()**
    * The "Minister tech ability decay" modifier simply does not work. This fixes that.
    * **Params**: /
    * **Return values**: /
* **disableWarExhaustionNeutralityReset()**
    * Normally the game adds a countries "War Exhaustion" to its neutrality after a war (when it switches from war to peace)
    * For Black ICE we don't want that.
    * **Params**: /
    * **Return values**: /
* **disableInterAiExpeditionaries()**
    * This patch makes the AI never send/retrieve expeditionary units from other AI countries.
    * AI countries will send expeditionary to each other when the unit is on the territory of its ally. However the AI is likely to send the majority of their units to countries which don't need them, and then won't recall them. 
    * This happens especially in cases when the AI just conquered a country and immediately after creates a puppet.
    * **Params**: /
    * **Return values**: /
* **historicalModelLogicFix()**
    * A country can be handed a model it cannot field. When the game picks which model a
      unit is built with, it scores each one by the **absolute** difference between the
      technology levels the model asks for and the levels the country has - so a model
      asking for *more* than the country has scores exactly as well as one asking for the
      same amount *less*.
    * This makes asking for more than is researched cost a flat, enormous penalty instead,
      so such a model loses to any model that fits.
    * **Params**: /
    * **Return values**: /
* **seaTerrainColourInSimplifiedMapMode()**
    * Makes the Simplified Terrain map mode colour the sea as well as the land.
    * That mode already works out a colour for all 3,547 sea provinces; the water ignored
      them, because the shader that samples province colours is only used for two of the
      map styles. This puts Simplified into the set that uses it.
    * **Params**: /
    * **Return values**: /
* **fixLandColdFromThreshold()**
    * The cold penalty in a land battle adds `LANDLOWTEMPERATURETHRESHOLD` to the
      temperature where it should take the temperature from it: `-(threshold + temperature)
      / 20 x LANDLOWTEMPERATUREIMPACT`. A threshold below 0 starts the penalty with a step
      (BlackICE's -5 and 0.6: 30% the moment it is under -5), and a threshold above 0 is a
      **bonus** from minus the threshold up to the threshold.
    * This makes it `(threshold - temperature) / 20 x LANDLOWTEMPERATUREIMPACT`: 0 at the
      threshold and a twentieth of the define for each degree below it, whichever side of 0
      the threshold is. `winter_effects` still takes its share off. Movement is not changed.
    * **Params**: /
    * **Return values**: /

## BiceLib.ComplexPatches
Patches which require some extra logic and hooking.
* **fixOffMapIC()**
    * makes the "IC" modifier usable in event/triggered modifiers, essentially being offmap IC
    * **Params**: /
    * **Return values**: /
* **enablePlacingNonResearchedBuildings()**
    * This enables the placement of buildings by the player for which he has not researched the technology yet.
    * This is needed for when an event gives the player buildings which he should place manually.
    * Only research is waived, and only when placing a finished building: the province still has to
      be under the country's control, below `max_level` counting queued levels, and have a port and
      the prerequisites where the building wants them.
    * **Params**: /
    * **Return values**: /
* **fixQueuedHistoricalModel()**
    * A brigade queued with `historical_model = N` (a `military_construction` in an order of
      battle) is built with its technology levels shifted. The game lists the levels of
      only the technologies the model names and hands them out by position, so each level
      after a technology the model leaves out lands on the one before the technology
      meant. Most models in `units/models` leave some out.
    * This lists a 0 for each technology the model leaves out, which is what the same
      model gives a unit placed on the map, so every level is built where it belongs.
    * BICE Validator's BV218 and BV219 report the shift, and stay quiet while this is called.
    * **Params**: /
    * **Return values**: /
* **fixMaxInfrastructure()**
    * A province's MaxInfrastructure - the figure areas are made from, a province being in
      one only above one level - is written by the game from whichever building with the
      `infrastructure` effect it handles last. `extra_infra` is saved after `infra`, so a
      loaded province read `extra_infra`'s level x 50, ~1,600 provinces ended up in no area
      (no supply grouping, no AI front), and a unit bound for one crashed the AI's sealift
      pass as the save loaded.
    * This writes `infra`'s own figure after each of the game's three stores, so the areas
      come out as they would without `extra_infra`. Its bonus to effective infrastructure
      is untouched. Must be called before a save is loaded.
    * reversing/findings/FINDINGS-extrainfra.md has the reading.
    * **Params**: /
    * **Return values**: true if the three stores were patched
* **customResourceConversion()**
    * The game converts energy into crude oil and crude oil into fuel by the country's IC,
      and only past thresholds no file can move. This lets a **played** country set both
      itself through country variables, which an event, a decision or the overlay can set.
      A country nobody plays, or one that has not switched a conversion on, converts as the
      game does.
    * Amounts are in stockpile units (`value = 50` is 50 a day), and **0 means off or no
      limit**, because a save drops a variable that is exactly 0:

          zzDsafe_usesCustomOilConversion          1: energy into crude oil is the player's
          zzDsafe_CustomConversion_energyPerDay    energy to spend a day
          zzDsafe_CustomConversion_energyKeep      never take energy below this
          zzDsafe_CustomConversion_oilTarget       convert only while crude oil is below this

          zzDsafe_usesCustomFuelConversion         1: crude oil into fuel is the player's
          zzDsafe_CustomConversion_crudePerDay     crude oil to spend a day
          zzDsafe_CustomConversion_crudeKeep       never take crude oil below this
          zzDsafe_CustomConversion_fuelTarget      convert only while fuel is below this

    * Capped at the game's own capacity - `0.05 x IC` crude oil made, `IC / 2` crude oil
      refined - and energy is never taken below the `2 x IC` industry needs that day, which
      would cut that day's IC. The yields stay the game's: technology, and the
      `FUEL_CONVERSION` modifier for fuel.
    * **Energy into crude oil stays shut until a synthetic industry**, as in the game:
      `hidden_coal_to_oil_base_counter` starts every country at a rate of -0.9, and only
      `hidden_coal_to_oil_activate` (events 48998 and 93673) opens it. Settings made before
      then wait for it.
    * Set in game by the covert operation `set_resource_conversion` in the capital, which
      fires events 1553 (which conversion) and 1554 / 1555 (presets), and to any value on
      the overlay's **Resource Conversion** page.
    * Hooks/ResourceConversion.hpp has the details; reversing/findings/FINDINGS-distribute.md,
      sections 4, 6 and 7, has the reading.
    * **Params**: /
    * **Return values**: true if both conversions were patched
* **fixLandHeatByDegrees()**
    * The heat penalty in a land battle is `LANDHIGHTEMPERATUREIMPACT` whole at any
      temperature above `LANDHIGHTEMPERATURETHRESHOLD`, one degree over as twenty.
    * This makes it `(temperature - threshold) / 20 x LANDHIGHTEMPERATUREIMPACT`: 0 at the
      threshold and a twentieth of the define for each degree above it - the same rule as
      the cold with `BytePatches.fixLandColdFromThreshold()`. `jungle_effects` still takes
      its share off on humid ground. So a define tuned as a flat penalty has to be set again:
      0.05 becomes a quarter of a percent a degree.
    * Hooks/LandHeatByDegrees.hpp has the details; reversing/findings/FINDINGS-weather.md,
      *The land effect, term by term*, has the reading.
    * **Params**: /
    * **Return values**: true if it was installed

## BiceLib.Events
* **rebuildCandidates()**
    * Rebuilds every country's list of candidate events now. A loaded game has those lists
      empty - they are not in the save, and the game builds them only in its monthly pass -
      so without this no event but an `is_triggered_only` one fires until the month turns,
      and then a month's worth arrive at once.
    * **Params**: /
    * **Return values**:
        1. *ok*: *false* if it did not run - no game on screen, a save or a load under way,
           or not the build this was written against
    * **Notes**:
        * Nothing is patched: the game's own rebuild is called earlier, the same call its
          monthly pass makes. Calling it when the lists are already good costs one wasted
          pass.
        * `script/ai_omg_handlers.lua` calls it once after each save is loaded.
        * reversing/findings/FINDINGS-events.md has the reading.

## BiceLib.EffectTexts
Extra variables for what the game shows when an effect fires. **Each of these only adds
variables - nothing appears until the localisation asks for them.**
* **activateKillLeaderVariables()**
    * Adds `$UNIT$`, `$LOCATION$` and `$WHERE$` to what the `kill_leader` effect shows, so
      `KILL_LEADER_EFFECT` can say which unit the leader commands and where it is.
    * **Params**: /
    * **Return values**: /
* **activateLoadOobDetails()**
    * Replaces what `load_oob` shows - a file path and nothing else - with what the file
      would actually do: how many units appear and where, what they are made of, and which
      leaders it takes, with what each of those commands now.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * The file is read off disk, because nothing about it is in memory until the effect
          fires.
* **activateTriggerIndent()**
    * Indents what is inside an `and` or an `or` in a requirement tooltip.
    * The game renders a requirement tree one line per trigger, three spaces per level, and
      both container triggers pass a constant for their children instead of their own depth
      plus one - so a condition inside an `and` or an `or` is drawn flush left whatever it
      is nested in.
    * **Params**: /
    * **Return values**: /
* **activateTriggerScroll()**
    * Lets a requirement tooltip too tall for the screen be scrolled with **Alt and the
      arrow keys**.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * Nothing about the tooltip window is touched: the text itself is shortened from
          the front, which works because the game rebuilds it continuously while hovered.

## BiceLib.Tooltips
Extra variables for the game's own tooltips. **As with the effect texts, nothing appears
until the localisation asks.**
* **activateManpowerBreakdown()**
    * Splits the manpower tooltip's "needs X manpower to reinforce" into land, air and
      naval, and offers each as a variable `MANPOWER_DETAILS_IRO` can place: `$LAND$`,
      `$AIR$` and `$NAVY$`.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * The three are taken from the one instruction that builds the total, so they add
          up to it rather than merely ought to.
* **activateCombatUnitStats()**
    * The modifier list a unit shows in a battle says `Attack Modifier: 44.70%` and never
      what of. This adds `$SOFTATTACK$`, `$HARDATTACK$`, `$PIERCING$`, `$DEFENSIVENESS$`,
      `$TOUGHNESS$`, `$ARMOR$` and `$AIRATTACK$` to `BATTLE_ATTACKMOD`, totalled over the
      division's brigades from each one's own definition - which already has its technology
      in it.
    * **Params**: /
    * **Return values**: /
* **activateParadropLine()**
    * Starts the division designer's terrain tooltip with whether the design can be
      paradropped: "This unit can be paradropped", or that it can not, with the brigades that
      stop it listed under it. Every brigade needs `can_paradrop`, as the game's own test for
      boarding a plane does.
    * **Params**: /
    * **Return values**: /
* **activateCombinedArmsLine()**
    * Says on each combined arms indicator of the division designer what its group gives:
      under the group's name its bonus, research included, and whether it is a base group -
      without a brigade of one, no group counts.
    * **Params**: /
    * **Return values**: /

## BiceLib.Messages
* **show(string text, string header, number provinceId, string line2, string line3)**
    * Puts one of the game's own message popups in front of the player, with text of your
      own.
    * **Params**:
        1. *text*: the message's first line. **The only argument that is needed.**
        2. *header*: who is reporting it. Defaults to "BlackICE reports that".
        3. *provinceId*: what the message points at, and what its *Goto* button goes to.
           Defaults to the player's capital.
        4. *line2*, *line3*: two more lines, empty by default.
    * **Return values**:
        1. *success* (boolean): *false* with no game running, or if the queue is full
    * **Notes**:
        * Shown through the `BICE_MESSAGE` type, declared in
          `interface/messagetypes.txt` and written in `localisation/BiceLib_messages.csv`.
          A message's lines come from the localisation for its **type**, so the only way to
          show arbitrary text is for that type's lines to be variables - which is what they
          are.
        * The popup appears **on the next frame**, not during the call. A message raised
          straight away from inside the overlay's rendering comes up as an empty window;
          this is queued and raised where the game raises its own.

## BiceLib.Commands
A `CCommand` subclass of our own carrying **our own payload format**, so any number of mod
actions can be made **multiplayer correct**.

Multiplayer is synchronised by broadcasting the game's `CCommand`s and draining them in one
ordered loop, which is why a feature that decides what to do from local state - a pressed
key, the current selection, who the player is - *inside* a command's `Execute` desyncs. The
honest fix for an action the game has no command for is to add the command.

**One game-level command class carries everything.** A type id has to be a save token the
game's table really covers, and only three such ids are free, so one class per action does not
scale. Instead there is a single class and a **kind** inside its payload: kinds are ours,
cost nothing, and adding one is `registerKind` plus a handler - no reversing, no token, no
serialisation.

The handler for a kind **runs on every machine in the game**, so everything it needs has to
arrive in its arguments. A local input may choose which command to post; it may never change
what a command does when it runs.

See `BiceLib/Commands/CBiceCommands.hpp` for the design,
`BiceLib/Commands/BiceCommandExample.hpp` for what adding one looks like, and
`reversing/findings/FINDINGS-commands.md` for what had to be read.

* **registerBiceCommands()**
    * Puts the one command prototype in the game's persistent registry, and declares the
      kinds that ride on it.
    * **Params**: /
    * **Return values**:
        1. *success* (boolean): *false*, with the reason in the log, if the registry is not
           initialised, a token id is already claimed, or this is not the build the
           implementation expects. Nothing is written to the game on any failure path.
    * **Notes**:
        * **This has to be called before posting, in single player too.** The single player
          post serialises the command and rebuilds it through the registry, so an unregistered
          type id is not a harmless no-op - the factory answers nothing and the post carries on
          anyway.
        * **No game need be running - call it as early as you like, and preferably not in a
          session.** It is once per *process*, not once per game: the registry is built before
          any game code runs and cleared only when the process exits. Registering early also
          closes a window - a command arriving from a peer before we have registered is
          silently dropped.
        * Idempotent, and there is deliberately no unregister: the registry outlives any one
          game and holds a pointer into this DLL.
        * `script/bicelib_lua.lua` already calls this in its top-level block.
* **postExampleCommand(table args)**
    * Posts one of the **example** "ping" commands, carrying whatever numbers it is given.
    * **Params**:
        1. *args* (table, optional): a list of numbers, up to 32. Omitted or `{}` posts none.
    * **Return values**:
        1. *success* (boolean): *false* if the prototype or the kind is not registered, no
           game is on screen, or the table holds something that is not a number
    * **Notes**:
        * A **table** rather than fixed arguments, so a caller is not boxed into one arity.
        * What comes back out of the channel is executed on **every** machine in the game,
          through the same ordered pump every other command goes through.
        * In single player the object that runs is the factory's clone of the registered
          prototype, rebuilt from the serialised bytes, **not** the object that was posted. So
          an `Execute` line at all means the round trip is sound, and the arguments coming back
          unchanged means the payload survived it.
        * A non-number in the table is refused rather than coerced: a silent 0 would be a
          different command from the one asked for, on every machine at once.
        * The channel takes ownership - it deletes the object once it has serialised it.
        * Adding a real command is `registerKind` plus a handler in C++, not a new export here.
          This one exists to exercise the framework; see
          `BiceLib/Commands/BiceCommandExample.hpp`.

## BiceLib.Inspector
* **getSelectedEntity()**
    * Returns objects of what the player has selected ingame.
    * **Params**: /
    * **Return values**: A list of tables.

## BiceLib.Overlay
The in-game utility. See `README-imgui.md` for what it draws and for the settings that
switch it on; these two are just the Lua handles.
* **enable()**
    * Installs the Direct3D hooks the overlay draws through. Called from
      `script/gui-imgui.lua` rather than at startup, so turning the overlay off means the
      hooks are never installed at all.
    * **Params**: /
    * **Return values**: /
* **toggle()**
    * Shows and hides it, the same as pressing **INSERT**.
    * **Params**: /
    * **Return values**: /

## BiceLib.Reversing
Workbench tools for reverse engineering, not for a normal session. Each is armed by hand
and most write a csv next to the game. See `reversing/README.md`.
* **activateCounters()**
    * Counts how often the game reaches each address named in `BiceLibCounters.txt`, and
      writes the totals to `BiceLibCounters.csv` once a game day.
    * The disassembly says what code *would* do, not whether the game ever goes there.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * Without the file this does nothing and says so.
* **activateWatch()**
    * Records what the game state fields named in `BiceLibWatch.txt` hold, writing a row to
      `BiceLibWatch.csv` whenever one of them changes.
    * **Params**: /
    * **Return values**: /
    * **Notes**:
        * Hooks nothing: it reads once a frame and refuses an offset outside the object, so
          a wrong line in the file costs a wrong number in a csv rather than the game.
* **watchWrite(number address, number size)**
    * Traps writes to an address and reports which instruction made them.
    * **Params**:
        1. *address*: what to watch
        2. *size*: 1, 2 or 4
    * **Return values**:
        1. *success* (boolean)
* **watchCombatModifiers(number offset)**
    * The same trap, on the combat modifier list of the unit the last battle tooltip was
      about. For a field nothing in the image appears to store to.
    * **Params**:
        1. *offset*: which field, defaulting to `0xDC`
    * **Return values**:
        1. *success* (boolean)
    * **Notes**:
        * Have a combat running and hover a unit in it, then call this and let the combat
          tick.
* **watchSubunit(number offset)**
    * The same trap, on a field of the first subunit of that unit.
    * **Params**:
        1. *offset*: which field, defaulting to `0xAC`
    * **Return values**:
        1. *success* (boolean)
* **stopWatching()**
    * Clears whichever watch is armed and writes what it saw to `BiceLibWrites.csv`.
    * **Params**: /
    * **Return values**: /
* **probeMessages(boolean on)**
    * Prints the arguments of the next few messages the game posts, and of the popups it
      builds their text into.
    * For telling a message BiceLib raised apart from one the game raised itself, which is
      the only way to see which field of an object passed by value on the stack is wrong.
    * **Params**:
        1. *on*: *false* puts the patched bytes back. Defaults to *true*.
    * **Return values**:
        1. *success* (boolean)
