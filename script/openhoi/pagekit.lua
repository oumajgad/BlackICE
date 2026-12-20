-- What the pages of the mod's own windows for OpenHOI3 share (script/openhoi/windows, docs/openhoi/README.md):
-- the filter box, a table and a list that a filter narrows, a box of text that can be copied, and the two panes
-- of a page that lists things on the left and shows the chosen one on the right.
--
-- Not a page itself, which is why it stands beside the windows folder and not in it: OpenHOI3 takes every file
-- below script/openhoi/windows for a page. A page takes it with  local Kit = require('openhoi/pagekit').
--
-- Everything here only draws. It asks the game nothing, so it may be called from a page's Draw.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise

local Kit = {}

-- The height of one line of text with its spacing, for sharing a pane's height out.
Kit.LINE = 24

-- Whether a text holds the filter, whatever the case of either. An empty filter keeps everything.
function Kit.Matches(text, filter)
	if filter == nil or filter == "" then
		return true
	end
	return string.find(string.lower(tostring(text)), string.lower(filter), 1, true) ~= nil
end

-- A text with its $NAME$ places filled in.
function Kit.Filled(key, values)
	local text = L(key)
	for name, value in pairs(values) do
		text = string.gsub(text, "%$" .. name .. "%$", function() return tostring(value) end)
	end
	return text
end

-- The filter box. state.filter holds what is typed and is kept by the page between frames.
function Kit.FilterBox(state, width)
	if state.filter == nil then
		state.filter = ""
	end
	if width ~= nil then
		ImGui.SetNextItemWidth(width)
	end
	local changed, typed = ImGui.InputText(L("OPENHOI_WIN_FILTER"), state.filter)
	if changed then
		state.filter = typed
	end
	-- While the box is typed into, Home and End are its own and not the list's below it.
	state.typing = ImGui.IsItemActive()
end

-- Two panes side by side with a divider between them that is dragged. The left pane begins at the width given.
--   if Kit.BeginPanes("traits", 280) then  <left pane>  Kit.NextPane()  <right pane>  Kit.EndPanes() end
--   Kit.BeginPanes("traits", 280)  <left pane>  Kit.NextPane()  <right pane>  Kit.EndPanes()
-- Where the panes cannot be drawn - the window too small to show them - the two follow each other on one line.
local panes = {}

function Kit.BeginPanes(id, width)
	local open = ImGui.BeginPanes(id, 2)
	panes[#panes + 1] = open
	if open then
		ImGui.TableSetupColumn("left", width)
		ImGui.TableSetupColumn("right")
		ImGui.TableNextRow()
		ImGui.TableNextColumn()
	end
end

function Kit.NextPane()
	if panes[#panes] then
		ImGui.TableNextColumn()
	else
		ImGui.SameLine()
	end
end

function Kit.EndPanes()
	if table.remove(panes) then
		ImGui.EndTable()
	end
end

-- A table of rows under a filter box with its "shown/all" counter.
--   rows     a list of tables
--   columns  a list of { title = <localisation key>, field = <the row's field> }; the filter looks at the first
function Kit.FilteredTable(id, state, rows, columns)
	Kit.FilterBox(state, 260)
	local shown = {}
	for _, row in ipairs(rows) do
		if Kit.Matches(row[columns[1].field], state.filter) then
			shown[#shown + 1] = row
		end
	end
	ImGui.SameLine()
	ImGui.TextDisabled(#shown .. "/" .. #rows)

	if ImGui.BeginChild(id .. "_rows", 0, 0) then
		if ImGui.BeginTable(id, #columns) then
			for _, column in ipairs(columns) do
				ImGui.TableSetupColumn(L(column.title))
			end
			ImGui.TableHeadersRow()
			for _, row in ipairs(shown) do
				ImGui.TableNextRow()
				for _, column in ipairs(columns) do
					ImGui.TableNextColumn()
					ImGui.Text(tostring(row[column.field]))
				end
			end
			ImGui.EndTable()
		end
	end
	ImGui.EndChild()
end

-- A list of texts under a filter box, one of which is chosen by a click or by the keyboard. state.selected holds
-- the chosen text and is kept though the filter hides it. Answers true in the frame another row is chosen.
--   label  optional: a function giving the text shown for an item, where that is not the item itself
--
-- While the list was the last thing clicked and the filter is not being typed into, Down chooses the next row
-- shown and Up the one before, Home the first and End the last, stopping at either end; the row chosen is
-- scrolled to the middle.
function Kit.FilteredList(id, state, items, width, height, label)
	local chosen = false
	if ImGui.BeginChild(id, width or 0, height or 0) then
		Kit.FilterBox(state, -50)
		local shown, at = {}, nil
		for index, item in ipairs(items) do
			local text = label and label(item) or item
			if Kit.Matches(text, state.filter) then
				shown[#shown + 1] = item
				if state.selected == item then
					at = #shown
				end
				-- The index keeps two rows of one text apart.
				if ImGui.Selectable(text .. "##" .. index, state.selected == item) then
					state.selected = item
					chosen = true
				end
				if state.scrollTo == item then
					ImGui.SetScrollHereY(0.5)
					state.scrollTo = nil
				end
			end
		end

		if #shown > 0 and not state.typing and ImGui.IsWindowFocused() then
			local to = nil
			if ImGui.IsKeyPressed("DownArrow") then
				to = at and math.min(at + 1, #shown) or 1
			elseif ImGui.IsKeyPressed("UpArrow") then
				to = at and math.max(at - 1, 1) or #shown
			elseif ImGui.IsKeyPressed("Home") then
				to = 1
			elseif ImGui.IsKeyPressed("End") then
				to = #shown
			end
			if to ~= nil and to ~= at then
				state.selected = shown[to]
				-- Scrolled to as it is next drawn.
				state.scrollTo = shown[to]
				chosen = true
			end
		end
	end
	ImGui.EndChild()
	return chosen
end

-- A box of text that can be selected and copied but not changed. A height of nought takes the room left.
function Kit.TextBox(id, text, height)
	if text == nil or text == "" then
		text = L("OPENHOI_WIN_NONE")
	end
	ImGui.InputTextMultiline("##" .. id, text, -1, height or -1, true)
end

-- The answer of one of the mod's own data functions (BiceLibGui...), which says { available = false, reason = }
-- where it has nothing. Draws the reason and answers false then.
function Kit.Available(answer)
	if answer == nil then
		ImGui.TextDisabled(L("OPENHOI_WIN_LOADING"))
		return false
	end
	if answer.available == false then
		ImGui.TextDisabled(tostring(answer.reason or L("OPENHOI_WIN_UNAVAILABLE")))
		return false
	end
	return true
end

-- The country the pages report on and write to: the one chosen on the Setup tab's Country page - the mod's Lua
-- global G_PlayerCountry, which follows the country played until one is chosen - or, where the mod's data is not
-- loaded, the country played. It asks the game, so it is for a page's Collect:
--   Collect = function(player)  player = Kit.Selected(player)  ...
function Kit.Selected(player)
	if BiceData ~= nil and BiceData.Players ~= nil and BiceData.Players.CurrentTag ~= nil then
		local ok, tag = pcall(BiceData.Players.CurrentTag)
		if ok and tag ~= nil and tag ~= "" then
			return tostring(tag)
		end
	end
	return player
end

-- The mod's data functions are loaded by autoexec.lua (gui-imgui.lua) where the utility is switched on. Answers
-- that table's part of the given name, or draws why there is none and answers nil.
function Kit.Data(name)
	if BiceLibGui == nil or BiceLibGui[name] == nil then
		return nil
	end
	return BiceLibGui[name]
end

-- ---------------------------------------------------------------------------------------------------------------
-- A page that changes something.
--
-- The mod's data functions change the game as they always did: they post the game's own command
-- (CSetVariableCommand) through CCurrentGameState.Post. That needs the game, which a page has only in its Collect.
-- So a press is noted while drawing - Kit.Ask(function() ... end) - and done at the page's next Collect, which
-- OpenHOI3 is asked to run at once. What is posted there OpenHOI3 sends as an order of the player's.
-- ---------------------------------------------------------------------------------------------------------------

local asked = {}

-- Notes something to do with the game at the next Collect, and asks for that Collect at once.
function Kit.Ask(action)
	asked[#asked + 1] = action
	OpenHOI3.Refresh()
end

-- Whether something asked is still to be done.
function Kit.Asking()
	return #asked > 0
end

-- Does what was asked. A page calls it at the head of its Collect - Kit.Gather does. An action that fails is
-- written to the log and the rest still run.
function Kit.RunAsked()
	local actions = asked
	asked = {}
	for _, action in ipairs(actions) do
		local ok, problem = pcall(action)
		if not ok and Utils ~= nil and Utils.LUA_DEBUGOUT ~= nil then
			Utils.LUA_DEBUGOUT("openhoi page: " .. tostring(problem))
		end
	end
end

-- A page's Collect over one of the mod's data tables (BiceLibGui.<name>): what was asked is done first, and
-- collect(source) answers what the page will draw. Where the data is not loaded the answer says so.
function Kit.Gather(name, collect)
	local source = Kit.Data(name)
	if source == nil then
		return { missing = true }
	end
	Kit.RunAsked()
	return collect(source)
end

-- At the head of a page's Draw: whether there is something to draw. data is what Kit.Gather answered, answer the
-- data function's own table in it. Draws the reason where there is nothing.
function Kit.Ready(data, answer)
	if data == nil then
		return false
	end
	if data.missing then
		ImGui.TextDisabled(L("OPENHOI_WIN_NO_DATA"))
		return false
	end
	return Kit.Available(answer)
end

-- A change on its way. An order takes a moment to reach the game, and until it has the game still answers the
-- old value: so the value asked for is kept under a name, and shown in the place of the game's until the game
-- answers the same - or five seconds have passed, should the game have refused it.
local pending = {}

function Kit.Pend(name, wanted)
	pending[name] = { wanted = wanted, since = os.time() }
end

-- The value to show for a name: the one asked for while it is on its way, else the game's. The second answer is
-- whether it is still on its way.
function Kit.Shown(name, actual)
	local change = pending[name]
	if change == nil then
		return actual, false
	end
	if change.wanted == actual or os.time() - change.since > 5 then
		pending[name] = nil
		return actual, false
	end
	return change.wanted, true
end

Kit.WARNING = { 0.80, 0.60, 0.20, 1.0 }
Kit.ERROR = { 0.85, 0.35, 0.35, 1.0 }
-- The same, said more quietly: the overlay's dim red, 158, 87, 87.
Kit.ERROR_DIM = { 0.62, 0.34, 0.34, 1.0 }
Kit.SUCCESS = { 0.45, 0.85, 0.45, 1.0 }

function Kit.Coloured(colour, text)
	ImGui.TextColored(colour[1], colour[2], colour[3], colour[4], text)
end

-- A text, in the warning colour with three dots behind it while its change is on its way.
function Kit.PendingText(text, waiting)
	if waiting then
		Kit.Coloured(Kit.WARNING, text .. "...")
		if ImGui.IsItemHovered() then
			ImGui.SetTooltip(L("OPENHOI_WIN_WAITING"))
		end
	else
		ImGui.Text(text)
	end
end

-- A table of two columns with no heading: a label and its value, a row each. rows is a list of { label, value }.
function Kit.LabelTable(id, rows)
	if ImGui.BeginTable(id, 2) then
		for _, row in ipairs(rows) do
			ImGui.TableNextRow()
			ImGui.TableNextColumn()
			ImGui.Text(tostring(row[1]))
			ImGui.TableNextColumn()
			if type(row[2]) == "function" then
				row[2]()
			else
				ImGui.Text(tostring(row[2]))
			end
		end
		ImGui.EndTable()
	end
end

-- A section of the mod's help text (BiceData.Help, script/utility_data/bicedata_help.lua), entry by entry: a
-- heading as a titled line - or as a paragraph where it is a sentence, longer than sixty characters - an item
-- with a dash before it, a run of cards as one table of building, focus and ministers, and anything else as a
-- paragraph.
function Kit.HelpSection(id, entries)
	local index = 1
	while index <= #entries do
		local entry = entries[index]
		if entry.kind == "card" then
			local drawn = ImGui.BeginTable(id .. "_cards" .. index, 3)
			if drawn then
				ImGui.TableSetupColumn(L("OPENHOI_WIN_HELP_BUILDING"))
				ImGui.TableSetupColumn(L("OPENHOI_WIN_HELP_FOCUS"))
				ImGui.TableSetupColumn(L("OPENHOI_WIN_HELP_MINISTERS"))
				ImGui.TableHeadersRow()
			end
			-- A run of cards is one table; where it is not drawn its cards are passed over all the same.
			while index <= #entries and entries[index].kind == "card" do
				local card = entries[index]
				if drawn then
					ImGui.TableNextRow()
					ImGui.TableNextColumn()
					ImGui.Text(tostring(card.title or ""))
					ImGui.TableNextColumn()
					ImGui.TextDisabled(tostring(card.subtitle or ""))
					ImGui.TableNextColumn()
					for _, line in ipairs(card.lines or {}) do
						ImGui.Text(tostring(line))
					end
				end
				index = index + 1
			end
			if drawn then
				ImGui.EndTable()
			end
		else
			local text = tostring(entry.text or "")
			if entry.kind == "heading" then
				if #text > 60 then
					ImGui.Spacing()
					ImGui.TextWrapped(text)
				else
					ImGui.SeparatorText(text)
				end
			elseif entry.kind == "item" then
				ImGui.TextWrapped("- " .. text)
			else
				ImGui.TextWrapped(text)
				ImGui.Spacing()
			end
			index = index + 1
		end
	end
end

-- A page of the Help tab that is one section of that text: read once, when the page is first shown, and kept.
function Kit.HelpPage(title, order, section)
	local entries = nil
	return {
		title = title,
		order = order,
		group = "OPENHOI_WIN_GROUP_HELP",
		group_order = 70,

		Collect = function(player)
			return Kit.Gather("Help", function(source)
				if entries == nil then
					local answer = source.Section(section)
					if answer.available == false then
						return { answer = answer }
					end
					entries = answer.entries or {}
				end
				return { answer = { available = true } }
			end)
		end,

		Draw = function(data, player)
			if not Kit.Ready(data, data and data.answer) or entries == nil then
				return
			end
			if ImGui.BeginChild("help", 0, 0) then
				Kit.HelpSection(section, entries)
			end
			ImGui.EndChild()
		end,
	}
end

return Kit
