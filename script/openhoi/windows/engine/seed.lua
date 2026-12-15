-- The Random Seed page: the seed the game being played rolls from, and a button that seeds it again.
--
-- A page of the mod's own windows for OpenHOI3's enhanced mode (docs/openhoi/README.md); the original never opens
-- it, and there is nothing like it there. A game's rolls - battles, events, the AI's choices - follow from its seed
-- and the order they are made in, and a save keeps both, so a battle played again from one save goes the same way
-- every time. That is what lets a game be replayed, and it gets in the way of testing by hand: seeding the game
-- again gives it other rolls from then on.
--
-- Reseed draws a seed at random; a seed typed in - a whole number from 0 to 4294967295 - can be given again to
-- see the same rolls twice. Either is an order of the engine's, OpenHOI3.Reseed(seed), carried to every machine
-- playing and into a recording with the seed in it, so a replay plays it back. Between several machines only the
-- host may give it.
--
-- OpenHOI3.Seed() answers, where a game is on:
--   seed          the seed the game rolls from now
--   may_change    whether this machine may seed it again
--
-- It stands under the Debug tab by its group, below. Every text comes from the localisation
-- (localisation/openhoi/windows.csv), through OpenHOI3.Localise.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise
local Kit = require('openhoi/pagekit')

-- The seed last ordered and not yet seen in the game, and what was typed into the box.
local asked = nil
local typed = ""
local refused = false

local function Ask(seed)
	local ordered = OpenHOI3.Reseed(seed)
	refused = ordered == nil
	if ordered ~= nil then
		asked = ordered
	end
end

return {
	title = "OPENHOI_WIN_SEED",
	order = 27,
	group = "OPENHOI_WIN_GROUP_DEBUG",
	group_order = 80,

	Collect = function(player)
		Kit.RunAsked()
		-- An engine from before the order has no Seed to ask.
		if OpenHOI3.Seed == nil then
			return nil
		end
		return OpenHOI3.Seed()
	end,

	Draw = function(data, player)
		if data == nil then
			ImGui.TextDisabled(L("OPENHOI_WIN_SEED_NO_GAME"))
			return
		end
		ImGui.TextWrapped(L("OPENHOI_WIN_SEED_HELP"))
		if not data.may_change then
			ImGui.TextColored(1.0, 0.6, 0.2, 1.0, L("OPENHOI_WIN_SEED_HOST_ONLY"))
		end
		ImGui.Separator()

		-- The order stands as asked until the game is seen to hold its seed.
		if asked ~= nil and asked == data.seed then
			asked = nil
		end
		ImGui.Text(Kit.Filled("OPENHOI_WIN_SEED_NOW", { SEED = string.format("%.0f", data.seed) }))
		if asked ~= nil then
			ImGui.TextDisabled(Kit.Filled("OPENHOI_WIN_SEED_ASKED", { SEED = string.format("%.0f", asked) }))
		end

		ImGui.BeginDisabled(not data.may_change)
		if ImGui.Button(L("OPENHOI_WIN_SEED_RESEED")) then
			Ask(nil)
		end
		local changed, text = ImGui.InputText(L("OPENHOI_WIN_SEED_TYPED"), typed)
		if changed then
			typed = text
			refused = false
		end
		ImGui.SameLine()
		if ImGui.Button(L("OPENHOI_WIN_SEED_USE")) then
			local seed = tonumber(typed)
			if seed == nil then
				refused = true
			else
				Ask(seed)
			end
		end
		ImGui.EndDisabled()
		if refused then
			Kit.Coloured(Kit.WARNING, L("OPENHOI_WIN_SEED_NOT_A_SEED"))
		end
	end,
}
