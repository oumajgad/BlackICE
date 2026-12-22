-- BlackICE's tutorial: the notes on the mod's mechanics that its Introduction/Help events (events/IntroduceFeatures.txt,
-- 59999 and 59998 and the topics they open) showed one event at a time - each topic's own text and picture, read from
-- those events - in a window of its own, opened by the tutorial key on the top bar's rail. Declared in
-- interface/openhoi/ui/bice.ui (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1). In an enhanced game
-- the help events are not fired at the start (decisions/OMG_Decisions.txt); the original fires them as before.

-- The topics in the order a newcomer needs them: the event, its title as the event gives it, its picture. The title is
-- shown by its key, OPENHOI_BICE_TUT_<id> (localisation/openhoi/bice.csv) - the events write theirs in English rather
-- than by a key - and the English here stands where no table has the key.
local TOPICS = {
	{ id = 61001, title = 'Ministers and Economy', picture = 'minister_resign' },
	{ id = 61006, title = 'Buildings each Minister type gives', picture = 'minister_resign' },
	{ id = 61008, title = 'Science Minister', picture = 'commando-sabotage-research-facility' },
	{ id = 61004, title = 'Buildings', picture = '4yearplan1939' },
	{ id = 50922, title = 'Strategic Resources Trade', picture = 'strat_resources' },
	{ id = 61007, title = 'Energy to Oil Conversion', picture = 'commando-sabotage-oil-pipeline' },
	{ id = 61000, title = 'Unit Training and Combat Experience', picture = 'battle_commander' },
	{ id = 61005, title = 'Division Composition', picture = 'Mixed_Support_Event' },
	{ id = 61012, title = 'Variable OOB Unit limit', picture = 'politics2' },
	{ id = 61003, title = 'Naval Invasions', picture = 'blockade-underway' },
	{ id = 61011, title = 'Port Strike Mission', picture = 'port_attack' },
	{ id = 61009, title = 'Air Droppable Units', picture = 'unitguide_paratroop_brigade' },
	{ id = 61010, title = 'Change controller of provinces', picture = 'political_storm' },
}

local Bice = require('openhoi/bicescenes')

-- A text by its lines: an empty one parts paragraphs, one that begins '- ' is an item of a list, a short one that ends in a
-- colon heads what follows.
local function body(text)
	local parts = {}
	for line in string.gmatch(text .. '\n', '(.-)\n') do
		line = string.gsub(string.gsub(line, '\167.', ''), '^%s*(.-)%s*$', '%1')
		if line == '' then
			parts[#parts + 1] = { gap = true }
		elseif string.sub(line, 1, 2) == '- ' then
			parts[#parts + 1] = { item = string.gsub(string.sub(line, 3), '^%s+', '') .. '' }
		elseif #line <= 48 and string.sub(line, -1) == ':' then
			parts[#parts + 1] = { head = string.sub(line, 1, -2) }
		else
			parts[#parts + 1] = { text = line }
		end
	end
	return parts
end

-- Read once: the texts do not change during a game.
local shown = nil

return {
	title = 'OPENHOI_BICE_TUTORIAL',
	window = 'openhoi_bice_tutorial',
	Collect = function(player)
		if shown ~= nil then
			return shown
		end
		local topics = {}
		for i, topic in ipairs(TOPICS) do
			-- The text laid out for reading, OPENHOI_BICE_TUT_TEXT_<id> (tools/openhoi/ui/tutorial_texts.py), where a table has it;
			-- else the event's own. Both break their lines with a written \n, as the event window reads them.
			local textKey = 'OPENHOI_BICE_TUT_TEXT_' .. topic.id
			local text = tostring(OpenHOI3.Localise(textKey) or '')
			if text == '' or text == textKey then
				text = tostring(OpenHOI3.Localise('EVTDESC' .. topic.id) or '')
			end
			text = string.gsub(text, '\\n', '\n')
			local key = 'OPENHOI_BICE_TUT_' .. topic.id
			local title = tostring(OpenHOI3.Localise(key) or '')
			if title == '' or title == key then
				title = topic.title
			end
			topics[i] = { nth = string.format('%02d', i), title = title, body = body(text), picture = 'gfx/pictures/events/' .. topic.picture .. '.tga',
				place = Bice.Words('OPENHOI_BICE_TOPIC', { N = i, OF = #TOPICS }) }
		end
		shown = { topics = topics }
		return shown
	end,
}
