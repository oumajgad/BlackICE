-----------------------------------------------------------
-- NOTES: This file is run on app start after exports are done inside
-- 		  the engine (once per context created)
-----------------------------------------------------------

-- Keep this at line #7 !!!!
G_MOD_VERSION = "GitHub"

-- Which engine runs this script. The mod plays on two: the original game, with BiceLib.dll, and OpenHOI3
-- (docs/openhoi/README.md). Ask these two, and nothing else, wherever the engines need different Lua:
--   G_OPENHOI           true on OpenHOI3, false on the original. OpenHOI3 sets the global OpenHOI3; the original has none.
--   G_OPENHOI_ENHANCED  true on OpenHOI3 in its enhanced mode, which common/openhoi_enhanced.txt turns on. What
--                       BiceLib adds to the original, the enhanced mode has natively - so a thing done here through
--                       BiceLib is skipped when this is true, and a thing only the enhanced mode can do is gated on it.
G_OPENHOI = OpenHOI3 ~= nil
G_OPENHOI_ENHANCED = OpenHOI3 ~= nil and OpenHOI3.Enhanced == true

-- set up path
package.path = package.path .. ";script\\?.lua"
package.path = package.path .. ";script\\country\\?.lua"
package.path = package.path .. ";common\\?.lua"
package.cpath = package.cpath..";./tfh/mod/?.dll;"

-- BICE packages paths
package.cpath = package.cpath..";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\?.dll"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility\\main\\?.lua"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility\\help\\?.lua"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility\\options\\?.lua"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility\\gameinfos\\?.lua"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility\\stats\\?.lua"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility_imgui\\?.lua"
package.path = package.path .. ";.\\tfh\\mod\\BlackICE ".. G_MOD_VERSION .. "\\script\\utility_data\\?.lua"

local imgui_docks = {
    "Setup", "CountryInfo", "GameInfo", "Inspector",
    "Stats", "Options", "Help", "Debug"
}
for _, dock in ipairs(imgui_docks) do
    package.path = package.path .. ";.\\tfh\\mod\\BlackICE " .. G_MOD_VERSION .. "\\script\\utility_imgui\\" .. dock .. "\\?.lua"
end

--require('hoi') -- already imported by game, contains all exported classes
require('ai_globals')
require('file-io')
require('utils')
require('stats')
require('defines')
require('ai_country')
require('ai_foreign_minister')
require('ai_intelligence_minister')
require('ai_politics_minister')
require('ai_production_minister')
require('ai_support_functions')
require('ai_tech_minister')
require('ai_trade')
require('ai_license')
require('ai_variable')
require('csvParser')
require('pdxParser')

-- BICE custom Module
require('bicelib_lua')

-- Make sure these exist, if something is require() but doesnt exist LUA dies and doesn't load the rest!
-- Defaults are at the bottom so it's easier to spot if something is wrong (some nations won't do anything since defaults wont be loaded)

-- load country specific AI modules.
-- Majors
require('GER')
require('ENG')
require('SOV')
require('USA')
require('ITA')
require('JAP')
require('FRA')

-- Minors (Alphabetized)
require('AST')
require('BBU')
require('BEL')
require('BHU')
require('BRA')
require('BUL')
require('CAN')
require('CGX')
require('CHC')
require('CHI')
require('CSX')
require('CXB')
require('CYN')
require('DEN')
require('FIN')
require('GRE')
require('HOL')
require('HUN')
require('LUX')
require('MAN')
require('MEN')
require('MEX')
require('NJG')
require('NOR')
require('NZL')
require('PER')
require('POL')
require('POR')
require('PHI')
require('ROM')
require('SAF')
require('SCH')
require('SIA')
require('SIK')
require('SPA')
require('SPR')
require('SWE')
require('TIB')
require('TUR')
require('VIC')
require('YUG')

require('OMG')

-- Default Files
require('DEFAULT_LAND')
require('DEFAULT_MIXED')


-- Both utilities' switches, in one file a player can find without reading this one.
-- Must come before anything that reads them.
require('utility_settings')

-- Data provider shared by both utilities. UI free and lazily parsed, so requiring it
-- costs nothing until something asks for data. Must come before either utility.
require('bicedata')

-- The wxWidgets utility is deprecated, and OpenHOI3, the new engine (the global OpenHOI3), does not load wxLua at all.
if G_UtilityEnabled and OpenHOI3 == nil then
    -- Hoi 3 Utility
    require('gui-utility')
    require('gui-utility-help')
    require('gui-utility-options')
    require('gui-utility-gameinfo')
    require('gui-utility-stats')
    require('gui-auxilliary')
end
require('utility-extras')

-- In-game ImGui utility, the replacement for the wxWidgets one above. Switched in
-- utility_settings.lua; turning it off skips installing the D3D9 hooks entirely.
if G_ImguiUtilityEnabled then
    -- pcall'd so a problem here cannot abort the requires below it.
    local guiImguiOk, guiImguiErr = pcall(require, 'gui-imgui')
    if not guiImguiOk and BiceLibLuaLog ~= nil then
        BiceLibLuaLog("gui-imgui failed to load: " .. tostring(guiImguiErr))
    end
end
-- Statistics
require('stats')

require('ai_omg_handlers')

-- Commented to prevent security patch bugs
--Utils.resetLog()

-- Activate LUA performance benchmarking
benchmarkLUA = false