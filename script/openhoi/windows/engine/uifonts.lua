-- The UI Fonts page: which element of the game's interface is under the mouse, and drawing an element's text in
-- another of the fonts the interface files declare - to see how a window reads in a font before changing its file.
--
-- A page of the mod's own windows for OpenHOI3's enhanced mode (docs/openhoi/README.md); the original never opens
-- it, and there is nothing like it there. It reads the screen and not the game - OpenHOI3.Interface asks no game -
-- so all of it happens as the page draws:
--   UnderMouse()        { held, elements }: every element whose box holds the mouse, the furthest back first, each
--                       { id, name, kind, file, line, takes_mouse, shown, has_font, font, declared_font, text }.
--                       held is true while the mouse is over a window like this one: the answer is then the last
--                       one taken over the interface, so it does not follow the mouse on its way here
--   Element(id)         one of them again, nil once it is gone - its window closed
--   Fonts()             every font the interface files declare: { name, true_type, file }
--   SetFont(id, font, every)   the element's text in that font - with every, each element of its name - answering
--                       how many changed, nil for a font no file declares
--   Restore(), Changed()       every changed element given its file's font back; how many are changed
--   Pick(), CancelPick(), Picking(), TakePicked()   the next click on the interface picks the element under it and
--                       presses nothing; a right click or Escape gives it up
-- A change lasts as long as the element: the window closed and opened again is in its file's font. Nothing of it is
-- saved or sent to the other machines.
--
-- It stands under the Debug tab by its group, below. Its folder is not called "debug" because the repository's
-- .gitignore leaves every folder of that name out.
--
-- Every text comes from the localisation (localisation/openhoi/uifonts.csv), through OpenHOI3.Localise. Names,
-- fonts and an element's own text are shown as the interface files and the game write them.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise
local UI = OpenHOI3.Interface
local Kit = require('openhoi/pagekit')

-- The colour the element a pick would take is named in, in the list and at the mouse.
local MARK = { 1.0, 0.85, 0.45, 1.0 }

-- The page's own state, kept between frames.
local selected = nil        -- the number of the element picked
local chosenFont = nil      -- the name of the font chosen in the list
local every = false         -- whether a change goes to every element of the picked one's name
local label = true          -- whether the element's name is shown at the mouse
local fontFilter = {}       -- what is typed into the fonts' filter
local result = nil          -- what the last change came to, as a text
local fonts = nil           -- the fonts, read once

-- The one element of what is under the mouse a pick takes - the engine's own rule (modwindows.md, section 6.9): the
-- frontmost that draws text in a font, else the one that takes the mouse, else the frontmost.
local function Best(elements)
	for index = #elements, 1, -1 do
		if elements[index].has_font then
			return elements[index]
		end
	end
	for _, element in ipairs(elements) do
		if element.takes_mouse then
			return element
		end
	end
	return elements[#elements]
end

-- Where an element was declared: its file's name and the line.
local function Where(element)
	return (string.match(element.file or "", "[^/\\]+$") or "") .. ":" .. tostring(element.line or 0)
end

local function DrawLabel(element)
	ImGui.BeginTooltip()
	Kit.Coloured(MARK, element.name)
	if element.has_font then
		ImGui.TextDisabled(element.kind .. " - " .. element.font)
	else
		ImGui.TextDisabled(element.kind)
	end
	ImGui.EndTooltip()
end

local function DrawUnderMouse(under)
	ImGui.SeparatorText(L("OPENHOI_WIN_UIFONTS_UNDER"))
	local best = Best(under.elements)
	-- The name at the mouse while it is over the interface; over this window the list says enough.
	if label and not under.held and best ~= nil then
		DrawLabel(best)
	end

	if UI.Picking() then
		Kit.Coloured(Kit.WARNING, L("OPENHOI_WIN_UIFONTS_PICKING"))
		ImGui.SameLine()
		if ImGui.SmallButton(L("OPENHOI_WIN_UIFONTS_CANCEL")) then
			UI.CancelPick()
		end
	else
		if ImGui.Button(L("OPENHOI_WIN_UIFONTS_PICK")) then
			UI.Pick()
		end
		if ImGui.IsItemHovered() then
			ImGui.SetTooltip(L("OPENHOI_WIN_UIFONTS_PICK_TIP"))
		end
	end
	ImGui.SameLine()
	local changed, ticked = ImGui.Checkbox(L("OPENHOI_WIN_UIFONTS_LABEL"), label)
	if changed then
		label = ticked
	end
	ImGui.TextDisabled(L(under.held and "OPENHOI_WIN_UIFONTS_HELD" or "OPENHOI_WIN_UIFONTS_FOLLOWS"))

	if #under.elements == 0 then
		ImGui.TextDisabled(L("OPENHOI_WIN_UIFONTS_NONE"))
		return
	end
	if ImGui.BeginTable("uifonts_under", 5) then
		ImGui.TableSetupColumn(L("OPENHOI_WIN_UIFONTS_COL_NAME"), 220)
		ImGui.TableSetupColumn(L("OPENHOI_WIN_UIFONTS_COL_KIND"), 150)
		ImGui.TableSetupColumn(L("OPENHOI_WIN_UIFONTS_COL_FONT"), 130)
		ImGui.TableSetupColumn(L("OPENHOI_WIN_UIFONTS_COL_MOUSE"), 60)
		ImGui.TableSetupColumn(L("OPENHOI_WIN_UIFONTS_COL_FILE"))
		ImGui.TableHeadersRow()
		for _, element in ipairs(under.elements) do
			ImGui.TableNextRow()
			ImGui.TableNextColumn()
			ImGui.PushID(element.id)
			if ImGui.Selectable(element.name == "" and "-" or element.name, element.id == selected) then
				selected = element.id
				chosenFont = nil
			end
			ImGui.PopID()
			if element == best then
				ImGui.SameLine()
				Kit.Coloured(MARK, "<")
			end
			ImGui.TableNextColumn()
			ImGui.Text(element.kind)
			ImGui.TableNextColumn()
			if element.has_font then
				ImGui.Text(element.font)
			else
				ImGui.TextDisabled("-")
			end
			ImGui.TableNextColumn()
			if element.takes_mouse then
				ImGui.Text(L("OPENHOI_WIN_UIFONTS_YES"))
			end
			ImGui.TableNextColumn()
			ImGui.TextDisabled(Where(element))
		end
		ImGui.EndTable()
	end
end

local function DrawFonts(element)
	if fonts == nil then
		fonts = UI.Fonts()
	end
	Kit.FilterBox(fontFilter, 220)
	ImGui.SameLine()
	ImGui.TextDisabled(Kit.Filled("OPENHOI_WIN_UIFONTS_FONT_COUNT", { COUNT = #fonts }))
	ImGui.BeginChild("uifonts_fonts", 0, 10 * Kit.LINE)
	for _, font in ipairs(fonts) do
		if Kit.Matches(font.name, fontFilter.filter) then
			local text = font.name
			if font.true_type then
				text = text .. "   " .. L("OPENHOI_WIN_UIFONTS_TRUETYPE")
			end
			if font.name == element.font then
				text = text .. "   " .. L("OPENHOI_WIN_UIFONTS_CURRENT")
			end
			if ImGui.Selectable(text .. "##" .. font.name, font.name == chosenFont) then
				chosenFont = font.name
			end
		end
	end
	ImGui.EndChild()

	local changed, ticked = ImGui.Checkbox(L("OPENHOI_WIN_UIFONTS_EVERY"), every)
	if changed then
		every = ticked
	end
	if ImGui.IsItemHovered() then
		ImGui.SetTooltip(L("OPENHOI_WIN_UIFONTS_EVERY_TIP"))
	end
	ImGui.BeginDisabled(chosenFont == nil)
	if ImGui.Button(L("OPENHOI_WIN_UIFONTS_USE")) and chosenFont ~= nil then
		local count = UI.SetFont(element.id, chosenFont, every)
		if count == nil then
			result = Kit.Filled("OPENHOI_WIN_UIFONTS_NO_FONT", { FONT = chosenFont })
		else
			result = Kit.Filled("OPENHOI_WIN_UIFONTS_USED", { COUNT = count, FONT = chosenFont })
		end
	end
	ImGui.EndDisabled()
end

local function DrawPicked()
	ImGui.SeparatorText(L("OPENHOI_WIN_UIFONTS_PICKED"))
	if selected == nil then
		ImGui.TextDisabled(L("OPENHOI_WIN_UIFONTS_NOTHING_PICKED"))
		return
	end
	local element = UI.Element(selected)
	if element == nil then
		Kit.Coloured(Kit.WARNING, L("OPENHOI_WIN_UIFONTS_GONE"))
		return
	end
	Kit.LabelTable("uifonts_picked", {
		{ L("OPENHOI_WIN_UIFONTS_COL_NAME"), element.name },
		{ L("OPENHOI_WIN_UIFONTS_COL_KIND"), element.kind },
		{ L("OPENHOI_WIN_UIFONTS_COL_FILE"), Where(element) },
		{ L("OPENHOI_WIN_UIFONTS_TEXT"), element.text },
		{ L("OPENHOI_WIN_UIFONTS_COL_FONT"), element.has_font and element.font or "-" },
		{ L("OPENHOI_WIN_UIFONTS_DECLARED"), element.declared_font ~= "" and element.declared_font or "-" },
	})
	if not element.has_font then
		ImGui.TextWrapped(L(element.declared_font ~= "" and "OPENHOI_WIN_UIFONTS_NO_CAPTION" or "OPENHOI_WIN_UIFONTS_NO_TEXT"))
		return
	end
	DrawFonts(element)
end

local function DrawChanges()
	ImGui.SeparatorText(L("OPENHOI_WIN_UIFONTS_CHANGES"))
	if result ~= nil then
		ImGui.TextWrapped(result)
	end
	local changed = UI.Changed()
	ImGui.BeginDisabled(changed == 0)
	if ImGui.Button(Kit.Filled("OPENHOI_WIN_UIFONTS_RESTORE", { COUNT = changed })) then
		result = Kit.Filled("OPENHOI_WIN_UIFONTS_RESTORED", { COUNT = UI.Restore() })
	end
	ImGui.EndDisabled()
	ImGui.TextWrapped(L("OPENHOI_WIN_UIFONTS_LASTS"))
end

return {
	title = "OPENHOI_WIN_UIFONTS",
	order = 40,
	group = "OPENHOI_WIN_GROUP_DEBUG",
	group_order = 80,

	Draw = function(data, player)
		local under = UI.UnderMouse()
		if under == nil then
			ImGui.TextDisabled(L("OPENHOI_WIN_UIFONTS_NO_SCREEN"))
			return
		end
		local picked = UI.TakePicked()
		if picked ~= nil then
			selected = picked
			chosenFont = nil
		end
		ImGui.TextWrapped(L("OPENHOI_WIN_UIFONTS_HELP"))
		DrawUnderMouse(under)
		ImGui.Spacing()
		DrawPicked()
		ImGui.Spacing()
		DrawChanges()
	end,
}
