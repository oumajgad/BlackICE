-- The Logs page: every line the engine logs as it runs - what openhoi3.log and openhoi3_validation.log in the logs
-- folder are given - in one list, which follows the newest line and is narrowed by kind and by text.
--
-- A page of the mod's own windows for OpenHOI3's enhanced mode (docs/openhoi/README.md); the original never opens
-- it, and there is nothing like it there. The lines are OpenHOI3's own: OpenHOI3.Logs.Read(after) answers
--   first     the number of the oldest line the engine still keeps (it keeps the last 100,000)
--   last      the number of the last line logged
--   lines     the lines after the number given, oldest first: { number, time, kind, text } - the kind one of
--             info, warning, error, problem (a fault in the game's or a mod's files) and script (a line a script
--             sent through OpenHOI3.Log, which Utils.LUA_DEBUGOUT does beside writing lua_output.txt); the text
--             may run over several lines
-- It reads no game, so it is asked as the page draws, every frame, for what is new since the last line read - at
-- most 5,000 a frame, so that the first opening, with BlackICE's 30,000 problems in the files, does not stall.
--
-- It stands under the Debug tab by its group, below. Its folder is not called "debug" because the repository's
-- .gitignore leaves every folder of that name out.
--
-- Every text comes from the localisation (localisation/openhoi/logs.csv), through OpenHOI3.Localise. A line of the
-- log is shown as the engine wrote it.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise
local Kit = require('openhoi/pagekit')

local KINDS = { "info", "warning", "error", "problem", "script" }
local COLOURS = {
	info = { 0.85, 0.85, 0.85, 1 },
	warning = { 1.0, 0.85, 0.3, 1 },
	error = { 1.0, 0.4, 0.4, 1 },
	problem = { 1.0, 0.6, 0.25, 1 },
	script = { 0.55, 0.8, 1.0, 1 },
}

-- As many lines as the engine keeps; past a quarter more, the oldest go.
local KEEP = 100000

-- How many lines are read in one frame at most.
local BATCH = 5000

-- The page's own state, kept between frames.
local lines = {}         -- every line read and kept, oldest first, each with its first line - and its text in small
                         -- letters once a filter has asked for it
local last = 0           -- the number of the last line read
local first = 1          -- the number of the oldest line the engine still keeps
local shown = {}         -- the lines that pass the filters, as places in lines
local counts = {}        -- how many lines of each kind there are since the list was cleared
local wanted = { info = true, warning = true, error = true, problem = true, script = true }
local state = { filter = "" }
local exclude = ""
local follow = true
local cleared = 0        -- lines up to this number are hidden
local made = nil         -- what the shown list was made for; another filter makes it again

-- The first line of a text, marked where more lines follow.
local function Head(text)
	local head = string.match(text, "^[^\n]*") or ""
	if #head < #text then
		return head .. "  (...)"
	end
	return head
end

local function Passes(line, filter, without)
	if line.number <= cleared or not wanted[line.kind] then
		return false
	end
	if filter == "" and without == "" then
		return true
	end
	line.low = line.low or string.lower(line.text)
	if filter ~= "" and string.find(line.low, filter, 1, true) == nil then
		return false
	end
	return without == "" or string.find(line.low, without, 1, true) == nil
end

local function Filters()
	return string.lower(state.filter or ""), string.lower(exclude)
end

-- The list made again, and the kinds counted again: when a filter changes, the list is cleared, or old lines go.
local function Remake()
	local filter, without = Filters()
	shown = {}
	for _, kind in ipairs(KINDS) do
		counts[kind] = 0
	end
	for index, line in ipairs(lines) do
		if line.number > cleared then
			counts[line.kind] = counts[line.kind] + 1
		end
		if Passes(line, filter, without) then
			shown[#shown + 1] = index
		end
	end
end

-- What the shown list hangs on, as one text: when it is not what the list was made for, the list is made again.
local function Made()
	local filter, without = Filters()
	local kinds = ""
	for _, kind in ipairs(KINDS) do
		kinds = kinds .. (wanted[kind] and "1" or "0")
	end
	return kinds .. "\n" .. cleared .. "\n" .. filter .. "\n" .. without
end

-- What is new since the last line read, added to the list and, where it passes, to what is shown.
local function ReadNew()
	local read = OpenHOI3.Logs.Read(last, BATCH)
	first = read.first
	if #read.lines == 0 then
		return true
	end
	local filter, without = Filters()
	for _, line in ipairs(read.lines) do
		line.head = Head(line.text)
		lines[#lines + 1] = line
		last = line.number
		counts[line.kind] = (counts[line.kind] or 0) + 1
		if Passes(line, filter, without) then
			shown[#shown + 1] = #lines
		end
	end
	-- The oldest go a quarter at a time, not one a line.
	if #lines > KEEP + KEEP / 4 then
		local kept = {}
		for index = #lines - KEEP + 1, #lines do
			kept[#kept + 1] = lines[index]
		end
		lines = kept
		made = nil
	end
	-- Caught up when this was the last line logged.
	return last >= read.last
end

local function KindBox(kind)
	local label = Kit.Filled("OPENHOI_WIN_LOGS_" .. string.upper(kind), { COUNT = counts[kind] or 0 })
	-- The count is part of the label, so the box is told apart by what follows ###.
	local changed, ticked = ImGui.Checkbox(label .. "###logs_kind_" .. kind, wanted[kind])
	if changed then
		wanted[kind] = ticked
	end
	if ImGui.IsItemHovered() then
		ImGui.SetTooltip(L("OPENHOI_WIN_LOGS_" .. string.upper(kind) .. "_TIP"))
	end
end

local function Copy()
	local text = {}
	for _, index in ipairs(shown) do
		local line = lines[index]
		text[#text + 1] = line.time .. " [" .. line.kind .. "] " .. line.text
	end
	ImGui.SetClipboardText(table.concat(text, "\n"))
end

local function DrawControls()
	for index, kind in ipairs(KINDS) do
		if index > 1 then
			ImGui.SameLine()
		end
		KindBox(kind)
	end

	Kit.FilterBox(state, 220)
	ImGui.SameLine()
	ImGui.SetNextItemWidth(220)
	local changed, typed = ImGui.InputText(L("OPENHOI_WIN_LOGS_EXCLUDE"), exclude)
	if changed then
		exclude = typed
	end
	if ImGui.IsItemHovered() then
		ImGui.SetTooltip(L("OPENHOI_WIN_LOGS_EXCLUDE_TIP"))
	end
	ImGui.SameLine()
	local turned, on = ImGui.Checkbox(L("OPENHOI_WIN_LOGS_FOLLOW"), follow)
	if turned then
		follow = on
	end
	if ImGui.IsItemHovered() then
		ImGui.SetTooltip(L("OPENHOI_WIN_LOGS_FOLLOW_TIP"))
	end
	ImGui.SameLine()
	if cleared == 0 then
		if ImGui.Button(L("OPENHOI_WIN_LOGS_CLEAR")) then
			cleared = last
		end
		if ImGui.IsItemHovered() then
			ImGui.SetTooltip(L("OPENHOI_WIN_LOGS_CLEAR_TIP"))
		end
	elseif ImGui.Button(L("OPENHOI_WIN_LOGS_UNCLEAR")) then
		cleared = 0
	end
	ImGui.SameLine()
	if ImGui.Button(L("OPENHOI_WIN_LOGS_COPY")) then
		Copy()
	end
	if ImGui.IsItemHovered() then
		ImGui.SetTooltip(L("OPENHOI_WIN_LOGS_COPY_TIP"))
	end

	local total = 0
	for _, kind in ipairs(KINDS) do
		total = total + (counts[kind] or 0)
	end
	local status = Kit.Filled("OPENHOI_WIN_LOGS_SHOWING", { SHOWN = #shown, TOTAL = total })
	if first > 1 then
		status = status .. "  " .. Kit.Filled("OPENHOI_WIN_LOGS_DROPPED", { KEPT = KEEP })
	end
	ImGui.TextDisabled(status)
end

local function DrawLines(opening)
	if ImGui.BeginChild("logs_lines", 0, 0) then
		if #shown == 0 then
			ImGui.TextDisabled(L("OPENHOI_WIN_LOGS_EMPTY"))
		end
		-- At the foot before the new lines came, the list goes on following them.
		local atFoot = ImGui.GetScrollY() >= ImGui.GetScrollMaxY()
		for from, to in ImGui.ListClipper(#shown) do
			for row = from, to do
				local line = lines[shown[row]]
				ImGui.TextDisabled(line.time)
				ImGui.SameLine()
				local colour = COLOURS[line.kind] or COLOURS.info
				ImGui.TextColored(colour[1], colour[2], colour[3], colour[4], line.head)
				if ImGui.IsItemHovered() and line.head ~= line.text then
					ImGui.SetTooltip(line.text)
				end
			end
		end
		if follow and (atFoot or opening) then
			ImGui.SetScrollHereY(1.0)
		end
	end
	ImGui.EndChild()
end

-- Whether the page has caught up with the log once since it was first drawn.
local opened = false

return {
	title = "OPENHOI_WIN_LOGS",
	order = 30,
	group = "OPENHOI_WIN_GROUP_DEBUG",
	group_order = 80,

	Draw = function(data, player)
		local caughtUp = ReadNew()
		local now = Made()
		if now ~= made then
			Remake()
			made = now
		end
		DrawControls()
		-- The page opens at the newest line, followed down while the lines logged before it was opened come in.
		DrawLines(not opened)
		opened = opened or caughtUp
	end,
}
