-- The Sound Volumes page: how loud each sound effect of the game is, one by one or a group at a time, and a button
-- to hear it. Nothing here changes the game being played, and no other player hears of it.
--
-- A page of the mod's own windows for OpenHOI3's enhanced mode (docs/openhoi/README.md). OpenHOI3 plays the sounds
-- and keeps the volumes in openhoi_settings.txt; a page reads and sets them through OpenHOI3.Sounds while it draws:
--   List()                    every sound's name, as interface/sound.sfx has them
--   Volume(name)              0 to 100; 100 is as loud as the sound is without this page
--   SetVolume(name, percent)  heard at once, also by a sound that is playing
--   Play(name)                whether it plays: not at a volume of 0, here or in the game's own options
--   Stop(name), Playing(name)
--
-- A sound's name on the page is the text OPENHOI_WIN_SOUND_ and its name in capitals. A sound no group below names,
-- as one a submod adds, stands under "Other", by the name the file gives it where it has no text.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise
-- Nil on an engine older than the page.
local Sounds = OpenHOI3.Sounds

-- The groups, in the page's order.
local GROUPS = {
	{ key = "LAND", "land_combat_1", "land_combat_2", "land_combat_3", "land_combat_4", "land_combat_5", "land_combat_6" },
	{ key = "NAVAL", "naval_combat_1", "naval_combat_2", "naval_combat_3" },
	{ key = "AIR", "air_combat_1", "air_combat_2", "bomb_1", "bomb_2", "bomb_3" },
	{ key = "UNITS", "army_selected", "army_move", "navy_selected", "navy_move", "air_selected", "air_move", "error" },
	{ key = "CONVOYS", "convoys_1", "convoys_2" },
	{ key = "DIPLOMACY", "declarewar", "declarewar_onus", "diplomaticoffer", "diplomaticsuccess", "diplomaticfailure" },
	{ key = "INTERFACE", "click", "message", "tech_discovered" },
}

-- In sound.sfx, and never played by the game: a slider for one would do nothing.
local UNUSED = { buzzbeep = true, ding = true, nuke = true }

-- The columns' widths, which together fit the window as it first opens.
local NAME_WIDTH = 210
local SLIDER_WIDTH = 210

local groups = nil      -- the groups with the sounds that are there, made once
local silent = false    -- whether the last sound tried could not be heard

local function MakeGroups()
	local left = {}
	for _, name in ipairs(Sounds.List()) do
		left[name] = true
	end
	local made = {}
	for _, group in ipairs(GROUPS) do
		local sounds = {}
		for _, name in ipairs(group) do
			if left[name] then
				sounds[#sounds + 1] = name
				left[name] = nil
			end
		end
		if #sounds > 0 then
			made[#made + 1] = { key = group.key, sounds = sounds }
		end
	end
	local other = {}
	for _, name in ipairs(Sounds.List()) do
		if left[name] and not UNUSED[name] then
			other[#other + 1] = name
		end
	end
	if #other > 0 then
		made[#made + 1] = { key = "OTHER", sounds = other }
	end
	return made
end

local function SoundName(name)
	local key = "OPENHOI_WIN_SOUND_" .. string.upper(name)
	local text = L(key)
	return text ~= key and text or name
end

-- The group's volume: its sounds' average, which is what they all have once the slider has been moved.
local function GroupVolume(sounds)
	local sum = 0
	for _, name in ipairs(sounds) do
		sum = sum + Sounds.Volume(name)
	end
	return math.floor(sum / #sounds + 0.5)
end

local function SetAll(sounds, percent)
	for _, name in ipairs(sounds) do
		Sounds.SetVolume(name, percent)
	end
end

-- One row: a name, a slider, and the buttons. sounds holds one name or a group's.
local function Row(id, label, sounds, percent, single)
	ImGui.TableNextRow()
	ImGui.TableNextColumn()
	ImGui.Text(label)
	ImGui.TableNextColumn()
	ImGui.SetNextItemWidth(SLIDER_WIDTH)
	local changed, value = ImGui.SliderInt("##volume" .. id, percent, 0, 100)
	if changed then
		SetAll(sounds, value)
	end
	ImGui.TableNextColumn()
	if single then
		if Sounds.Playing(single) then
			if ImGui.SmallButton(L("OPENHOI_WIN_SOUNDS_STOP") .. "##play" .. id) then
				Sounds.Stop(single)
			end
		elseif ImGui.SmallButton(L("OPENHOI_WIN_SOUNDS_PLAY") .. "##play" .. id) then
			silent = not Sounds.Play(single)
		end
	end
	ImGui.TableNextColumn()
	ImGui.BeginDisabled(percent == 100)
	if ImGui.SmallButton(L("OPENHOI_WIN_RESET") .. "##reset" .. id) then
		SetAll(sounds, 100)
	end
	ImGui.EndDisabled()
end

return {
	title = "OPENHOI_WIN_SOUNDS",
	order = 40,
	group = "OPENHOI_WIN_GROUP_OPTIONS",
	group_order = 60,

	Draw = function(data, player)
		if Sounds == nil then
			ImGui.TextWrapped(L("OPENHOI_WIN_SOUNDS_OLD_ENGINE"))
			return
		end
		if groups == nil then
			groups = MakeGroups()
		end

		ImGui.TextWrapped(L("OPENHOI_WIN_SOUNDS_HELP"))
		if ImGui.Button(L("OPENHOI_WIN_SOUNDS_RESET_ALL")) then
			SetAll(Sounds.List(), 100)
		end
		if silent then
			ImGui.TextWrapped(L("OPENHOI_WIN_SOUNDS_SILENT"))
		end

		if ImGui.BeginChild("sounds", 0, 0) then
			for _, group in ipairs(groups) do
				ImGui.SeparatorText(L("OPENHOI_WIN_SOUNDS_" .. group.key))
				if ImGui.BeginTable("sounds_" .. group.key, 4) then
					ImGui.TableSetupColumn("name", NAME_WIDTH)
					ImGui.TableSetupColumn("volume", SLIDER_WIDTH + 10)
					ImGui.TableSetupColumn("play", 60)
					ImGui.TableSetupColumn("reset", 60)
					if #group.sounds > 1 then
						Row(group.key, L("OPENHOI_WIN_SOUNDS_ALL"), group.sounds, GroupVolume(group.sounds), nil)
					end
					for _, name in ipairs(group.sounds) do
						Row(name, SoundName(name), { name }, Sounds.Volume(name), name)
					end
					ImGui.EndTable()
				end
			end
		end
		ImGui.EndChild()
	end,
}
