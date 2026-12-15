-- The Rule Choices page: every rule of OpenHOI3's enhanced mode that is the mod's choice and no fix, with a tick box
-- that switches it on or off in the game being played.
--
-- A page of the mod's own windows for OpenHOI3's enhanced mode (docs/openhoi/README.md); the original never opens
-- it, and there is nothing like it there. It stands beside Engine Fixes (fixes.lua) and works as that page does: a
-- tick changes the running game's rules through an order of the engine's, OpenHOI3.SetChoice(name, on), and the
-- change is saved with the game. common/openhoi_enhanced.txt is untouched - what it names under "with" is what a
-- NEW game starts with.
--
-- A choice is the other way round from a fix: off, the original's rule, unless it is named. So an unticked row is
-- the game as the original plays it.
--
-- OpenHOI3.Rules() answers, where a game is on:
--   enhanced      whether the game is an enhanced one; a faithful game has no choices
--   may_change    whether this machine may switch one: between several machines only the host's may
--   choices       every choice in the order of the names: { name, on }
--
-- It stands under the Debug tab by its group, below.
--
-- Every text comes from the localisation (localisation/openhoi/windows.csv), through OpenHOI3.Localise. A choice is
-- named as the engine and common/openhoi_enhanced.txt name it, and described by the text OPENHOI_CHOICE_<NAME> where
-- the localisation has one.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise
local Kit = require('openhoi/pagekit')

-- A choice just ticked and not yet seen changed: its name -> what was asked for.
local asked = {}

-- What a choice does, in a line: the localisation's text for it, or nothing where there is none.
local function Description(name)
	local key = "OPENHOI_CHOICE_" .. string.upper(name)
	local text = L(key)
	if text == nil or text == key then
		return ""
	end
	return text
end

local function Row(choice, may_change)
	-- What was asked for stands until the game is seen to have it.
	local on = choice.on
	if asked[choice.name] ~= nil then
		if asked[choice.name] == choice.on then
			asked[choice.name] = nil
		else
			on = asked[choice.name]
		end
	end

	ImGui.TableNextRow()
	ImGui.TableNextColumn()
	ImGui.BeginDisabled(not may_change)
	local changed, ticked = ImGui.Checkbox("##" .. choice.name, on)
	ImGui.EndDisabled()
	if changed and OpenHOI3.SetChoice(choice.name, ticked) then
		asked[choice.name] = ticked
	end
	ImGui.TableNextColumn()
	ImGui.Text(choice.name)
	ImGui.TableNextColumn()
	local description = Description(choice.name)
	if description ~= "" then
		ImGui.TextWrapped(description)
	end
end

return {
	title = "OPENHOI_WIN_CHOICES",
	order = 25,
	group = "OPENHOI_WIN_GROUP_DEBUG",
	group_order = 80,

	Collect = function(player)
		Kit.RunAsked()
		return OpenHOI3.Rules()
	end,

	Draw = function(data, player)
		if data == nil then
			ImGui.TextDisabled(L("OPENHOI_WIN_CHOICES_NO_GAME"))
			return
		end
		if not data.enhanced then
			ImGui.TextWrapped(L("OPENHOI_WIN_CHOICES_FAITHFUL"))
			return
		end
		-- An engine from before the choices answers with none.
		local choices = data.choices or {}
		ImGui.TextWrapped(L("OPENHOI_WIN_CHOICES_HELP"))
		if not data.may_change then
			ImGui.TextColored(1.0, 0.6, 0.2, 1.0, L("OPENHOI_WIN_CHOICES_HOST_ONLY"))
		end

		local on = 0
		for _, choice in ipairs(choices) do
			if choice.on then
				on = on + 1
			end
		end
		ImGui.Text(Kit.Filled("OPENHOI_WIN_CHOICES_COUNT", { ON = on, ALL = #choices }))

		ImGui.BeginChild("choices_list")
		if ImGui.BeginTable("choices", 3) then
			ImGui.TableSetupColumn(L("OPENHOI_WIN_CHOICES_COL_ON"), 40)
			ImGui.TableSetupColumn(L("OPENHOI_WIN_CHOICES_COL_NAME"), 230)
			ImGui.TableSetupColumn(L("OPENHOI_WIN_CHOICES_COL_WHAT"))
			ImGui.TableHeadersRow()
			for _, choice in ipairs(choices) do
				Row(choice, data.may_change)
			end
			ImGui.EndTable()
		end
		ImGui.EndChild()
	end,
}
