function BiceLibLuaLog(toLog)
    local f = io.open("lua_output.txt", "a")
    if f ~= nil then
        f:write("BiceLib: '" .. toLog .. "' \n")
        f:close()
    end
end
function ResetBiceLibLuaLog()
    local f = io.open("lua_output.txt", "w")
    if f ~= nil then
        f:write("")
        f:close()
    end
end

-- OpenHOI3, the new engine (the global OpenHOI3), cannot load BiceLib.dll and gives none of it: BlackICE plays there
-- without the DLL, and BiceLib's patches are for its later enhanced engine.
local ok, mod = false, nil
if OpenHOI3 == nil then
    ok, mod = pcall(require, "BiceLib")
end
if not ok and OpenHOI3 == nil then
    Utils.LUA_DEBUGOUT("Failed to load BiceLib.dll. BlackICE will not work correctly - check your Anti-Virus program")
    Utils.LUA_DEBUGOUT(mod)
    mod = nil
end
if mod then
    BiceLib = mod
    -- BiceLib.startConsole() -- Creates a console for debug information
    BiceLib.setModuleBase()

    -- Commands
    -- Puts BiceLib's own CCommand in the game's registry, so a mod action can be made
    -- multiplayer safe. Registered here rather than in a session: the registry is
    -- process-wide, and a command arriving from a peer before we have registered is
    -- silently dropped. Runs once per Lua state and is a no-op after the first.
    BiceLib.Commands.registerBiceCommands()

    -- Leaders
    BiceLib.Leaders.activateLeaderListShowMaxSkill()
    BiceLib.Leaders.activateLeaderListShowMaxSkillSelected()

    -- Holding Ctrl while confirming the "unassign all leaders" dialog unassigns
    -- only the leaders of the units that are currently selected. Ctrl up is the
    -- old behaviour exactly.
    BiceLib.Leaders.activateCtrlUnassignSelected()

    -- A leader an order of battle puts on a land unit gets the rank the game wants for
    -- that unit - division 1, corps 2, army 3, army group and theatre 4 - raised or
    -- lowered, and is put in service if he is not yet. Only while an order of battle file
    -- is read (load_oob and a new game's history), never a save; another country's
    -- leader is left as he is.
    BiceLib.Leaders.activateOobLeaderRanks()

    -- A leader whose history dates his first rank after the start comes into service on
    -- that day at the rank the line names, where the game would make him rank 1 whatever
    -- it says. The validator's BV313 looks for this call.
    BiceLib.Leaders.activateHistoryLeaderRanks()

    -- Rank Specific traits
    -- BiceLib.Leaders.activateRankSpecificTraits()
    -- BiceLib.Leaders.addRankSpecificTrait("rankSpecificTrait_test_active", "rankSpecificTrait_test_inactive", 2, 4)
    -- BiceLib.Leaders.checkRankSpecificTraitsConsistency()

    -- Units
    BiceLib.Units.setCorpsUnitLimit(G_BASE_COC_LIMIT, "---")
    BiceLib.Units.setArmyUnitLimit(G_BASE_COC_LIMIT, "---")
    BiceLib.Units.setArmyGroupUnitLimit(G_BASE_COC_LIMIT, "---")
    -- BiceLib.Units.setArmyGroupUnitLimit(10, "GER")
    -- BiceLib.Units.addCommandLimitTrait("pskill_1", -1)
    -- BiceLib.Units.addCommandLimitTrait("pskill_4", 1)

    -- Navy
    -- BiceLib.Navy.setScreenPenalty(500)
    -- BiceLib.Navy.setScreensPerCapitalRatio(2)

    -- Byte Patches
    BiceLib.BytePatches.fixMinisterTechDecay()
    BiceLib.BytePatches.disableWarExhaustionNeutralityReset()
    BiceLib.BytePatches.disableInterAiExpeditionaries()
    BiceLib.BytePatches.historicalModelLogicFix()
    BiceLib.BytePatches.seaTerrainColourInSimplifiedMapMode()
    -- The cold in a land battle counts from LANDLOWTEMPERATURETHRESHOLD: (threshold -
    -- temperature) / 20 x LANDLOWTEMPERATUREIMPACT, nought at the threshold. The game adds
    -- the threshold instead, so a negative one starts with a step and a positive one is a
    -- bonus. With it -5 and 0.6 give nothing at -5 and 15% at -10, where the game gives 30%
    -- the moment it is under -5.
    BiceLib.BytePatches.fixLandColdFromThreshold()

    -- Complex Patches
    BiceLib.ComplexPatches.fixOffMapIC()
    BiceLib.ComplexPatches.enablePlacingNonResearchedBuildings()
    -- A brigade queued with historical_model gets a level for every technology of its
    -- type, 0 where the model names none, so none of the levels shifts onto the wrong
    -- technology. The validator's BV218 and BV219 look for this call.
    BiceLib.ComplexPatches.fixQueuedHistoricalModel()
    -- A province's MaxInfrastructure stays its infra building's figure. The game writes
    -- that of whichever infrastructure building it handles last, so extra_infra left
    -- ~1,600 provinces in no area after a load and crashed the AI's sealift pass. Has to be
    -- on before a save is loaded.
    BiceLib.ComplexPatches.fixMaxInfrastructure()
    -- A played country that sets zzDsafe_usesCustomOilConversion or
    -- zzDsafe_usesCustomFuelConversion converts energy into crude oil, or crude oil into
    -- fuel, by its own zzDsafe_CustomConversion_ variables instead of the game's IC rule
    -- and thresholds - never above the game's own capacity, and never into the energy
    -- industry needs that day. The AI converts as the game does.
    BiceLib.ComplexPatches.customResourceConversion()
    -- The heat in a land battle grows by degrees as the fixed cold does: (temperature -
    -- LANDHIGHTEMPERATURETHRESHOLD) / 20 x LANDHIGHTEMPERATUREIMPACT, where the game takes the
    -- define whole at any heat. With it 0.05 is a quarter of a percent a degree above 35.
    BiceLib.ComplexPatches.fixLandHeatByDegrees()

    -- Effect texts
    -- Fills $UNIT$, $LOCATION$ and $WHERE$ in KILL_LEADER_EFFECT. Switching this off
    -- leaves any of those the localisation asks for showing as they are written.
    BiceLib.EffectTexts.activateKillLeaderVariables()
    -- Replaces the bare file path load_oob shows with what the file would do: the
    -- units and where they appear, and which leaders it takes from where.
    BiceLib.EffectTexts.activateLoadOobDetails()

    -- Requirement tooltips
    -- The game indents a requirement tree three spaces per level, but `and` and
    -- `or` pass a constant for their children instead of their own depth plus one,
    -- so a condition inside either is drawn flush left. This fixes both.
    BiceLib.EffectTexts.activateTriggerIndent()
    -- A long `allow` block makes a tooltip taller than the screen, and the game
    -- neither shrinks it nor scrolls it. Hold Alt and press Up or Down over one to
    -- move through it.
    BiceLib.EffectTexts.activateTriggerScroll()

    -- Tooltips
    -- The manpower tooltip gives one figure for everything waiting to be
    -- reinforced. This fills $LAND$, $AIR$ and $NAVY$ in MANPOWER_DETAILS_IRO
    -- with what each of the three is short of.
    BiceLib.Tooltips.activateManpowerBreakdown()

    -- The tooltip on a unit in a battle lists the modifiers acting on it and never
    -- what they act on. This adds the division's own stats - technology included - on
    -- the end of it, below the armor line.
    BiceLib.Tooltips.activateCombatUnitStats()

    -- The division designer never says whether a design can be paradropped. This
    -- starts its terrain tooltip with whether it can, and if not, which brigades
    -- stop it - every brigade needs can_paradrop = yes.
    BiceLib.Tooltips.activateParadropLine()

    -- The division designer's combined arms icons give only the group's name. This
    -- adds the bonus the group gives, research included, and whether it is a base
    -- group - without a brigade of one, no group counts.
    BiceLib.Tooltips.activateCombinedArmsLine()

    -- Reverse engineering. Both are workbench tools and both are off here. Each reads a
    -- file beside the DLL that the mod does not ship; the templates are in the BiceLib
    -- source under reversing/probes, and using one means copying it into this folder and
    -- uncommenting the line below it.

    -- Counts how often the game reaches each address named in BiceLibCounters.txt, to
    -- BiceLibCounters.csv, one row a game day. It hooks whatever that file names, so
    -- treat its first run as a test. Answers "does the game ever go here", which the
    -- disassembly cannot.
    -- BiceLib.Reversing.activateCounters()

    -- Records what the game state fields named in BiceLibWatch.txt hold, to
    -- BiceLibWatch.csv, whenever one changes. Hooks nothing - one pointer read a frame.
    -- It confirmed in_game at +0xDA4 and read the supply path option at +0xC9C.
    -- BiceLib.Reversing.activateWatch()
end

function HasLoadedBiceLibSuccessfully()
    if ok then
        return true
    end
    return false
end

function RunBiceLibPeriodicsManually()
    if BiceLib ~= nil then
		CheckOobUnitLimitTechnologyStatus(true)
    end
end

-- Called by BiceLib.dll itself once a game day, in every game of a session - in
-- multiplayer the clients too, which run none of the scheduled scripts. The checks keep
-- their own days, so a client changes its values on the same days the host does.
-- firstDay is 1 on the first day after a load, which sets everything up at once.
-- Answers what it did, which the Setup > Country page shows.
function BiceLibDailyPeriodics(firstDay)
    local loaded = BiceLib ~= nil
    local first = firstDay == 1
    local dayOfMonth = CCurrentGameState.GetCurrentDate():GetDayOfMonth()

    if loaded then
        CheckOobUnitLimitTechnologyStatus(first)
    end
    return {
        bicelib_loaded = loaded,
        -- The same day rule CheckOobUnitLimitTechnologyStatus applies to itself
        oob_limits_checked = loaded and (first or dayOfMonth % 5 == 0),
    }
end
