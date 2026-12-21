-- The Memory page: what the program holds - the process's own memory, the collector's heap, the video memory and
-- the engine's objects - and a button that writes a memory report into the logs folder.
--
-- A page of the mod's own windows for OpenHOI3's enhanced mode (docs/openhoi/README.md); the original never opens
-- it, and there is nothing like it there. It is for a game whose memory climbs: the figures move as it is watched,
-- paused or not, and the report says what the memory is made of - the address space summed up, the engine's objects
-- and nodes by class, the textures by size, the Lua states - in a file to send along with the log.
--
-- OpenHOI3.Memory.Read() answers the figures by key, memory in megabytes:
--   private_mb, resident_mb, peak_resident_mb    the process's own memory, what of it is in physical memory, and
--                                                the most that ever was
--   managed_mb, managed_committed_mb             the collector's heap and what it holds from the system for it
--   collections, collections_full                how often the collector ran, and how often through the whole heap
--   video_mb, textures_mb, buffers_mb            the video memory the engine counts, and the textures' and the
--                                                buffers' part of it
--   objects, nodes, resources                    the engine's objects alive, and the nodes and resources among them
-- OpenHOI3.Memory.Report() writes the report and answers its file's path, or nil where it could not be written.
-- OpenHOI3.Memory.Objects() counts the engine's objects and answers
--   numerous    the ten classes there are most objects of, the commonest first: { name, count }
--   largest     the ten largest single objects whose size can be told - images, textures, meshes, Lua states -
--               the largest first: { name, mb, about }, about where the size is worked out and not counted
-- or nil where the engine cannot list them. It walks every object, so it is called once as the page is first shown
-- and then on a press, not every time the page draws. None of the three asks the game. The engine also writes the figures into its log every five minutes by
-- itself, and a report by itself where the memory reaches twelve gigabytes.
--
-- It stands under the Debug tab by its group, below. Every text comes from the localisation
-- (localisation/openhoi/windows.csv), through OpenHOI3.Localise.

local ImGui = OpenHOI3.ImGui
local L = OpenHOI3.Localise
local Kit = require('openhoi/pagekit')

-- The last report's path, and whether the last press wrote none.
local written = nil
local failed = false

-- The objects as last counted, and whether a count was asked for that gave none.
local objects = nil
local uncounted = false

-- The figures in the order they are shown; the counts are written whole and the memory in megabytes.
local FIGURES = {
	"private_mb", "resident_mb", "peak_resident_mb", "managed_mb", "managed_committed_mb", "collections",
	"collections_full", "video_mb", "textures_mb", "buffers_mb", "objects", "nodes", "resources",
}

-- A whole number with its thousands set apart.
local function Whole(value)
	local digits = string.format("%.0f", value)
	local grouped = string.reverse(string.gsub(string.reverse(digits), "(%d%d%d)", "%1,"))
	return (string.gsub(grouped, "^,", ""))
end

return {
	title = "OPENHOI_WIN_MEMORY",
	order = 12,
	group = "OPENHOI_WIN_GROUP_DEBUG",
	group_order = 80,

	Collect = function(player)
		-- An engine from before the page has no Memory to ask.
		return { available = OpenHOI3.Memory ~= nil }
	end,

	Draw = function(data, player)
		if data == nil or not data.available then
			ImGui.TextDisabled(L("OPENHOI_WIN_MEMORY_OLD_ENGINE"))
			return
		end
		ImGui.TextWrapped(L("OPENHOI_WIN_MEMORY_HELP"))
		ImGui.Separator()

		local figures = OpenHOI3.Memory.Read()
		local rows = {}
		for _, key in ipairs(FIGURES) do
			if figures[key] ~= nil then
				rows[#rows + 1] = { L("OPENHOI_WIN_MEMORY_FIG_" .. string.upper(key)), Whole(figures[key]) }
			end
		end
		Kit.LabelTable("memory_figures", rows)
		ImGui.Separator()

		ImGui.TextWrapped(L("OPENHOI_WIN_MEMORY_REPORT_HELP"))
		if ImGui.Button(L("OPENHOI_WIN_MEMORY_REPORT")) then
			written = OpenHOI3.Memory.Report()
			failed = written == nil
		end
		if written ~= nil then
			Kit.Coloured(Kit.SUCCESS, L("OPENHOI_WIN_MEMORY_WRITTEN"))
			ImGui.TextWrapped(written)
		elseif failed then
			Kit.Coloured(Kit.WARNING, L("OPENHOI_WIN_MEMORY_NOT_WRITTEN"))
		end

		-- An engine from before the count has the figures and the report alone.
		if OpenHOI3.Memory.Objects == nil then
			return
		end
		ImGui.Separator()
		ImGui.TextWrapped(L("OPENHOI_WIN_MEMORY_OBJECTS_HELP"))
		-- Counted once as the page is first shown, and again on the press.
		local first = objects == nil and not uncounted
		if ImGui.Button(L("OPENHOI_WIN_MEMORY_OBJECTS_COUNT")) or first then
			objects = OpenHOI3.Memory.Objects()
			uncounted = objects == nil
		end
		if objects ~= nil then
			ImGui.Text(L("OPENHOI_WIN_MEMORY_NUMEROUS"))
			local numerous = {}
			for _, class in ipairs(objects.numerous) do
				numerous[#numerous + 1] = { class.name, Whole(class.count) }
			end
			Kit.LabelTable("memory_numerous", numerous)
			ImGui.Text(L("OPENHOI_WIN_MEMORY_LARGEST"))
			local largest = {}
			for _, one in ipairs(objects.largest) do
				local size = Kit.Filled(one.about and "OPENHOI_WIN_MEMORY_ABOUT" or "OPENHOI_WIN_MEMORY_EXACT",
					{ MB = string.format("%.1f", one.mb) })
				largest[#largest + 1] = { one.name, size }
			end
			Kit.LabelTable("memory_largest", largest)
		elseif uncounted then
			Kit.Coloured(Kit.WARNING, L("OPENHOI_WIN_MEMORY_OBJECTS_NONE"))
		end
	end,
}
