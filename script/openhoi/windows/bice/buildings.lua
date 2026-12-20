-- The politics screen's Minister Buildings: how far each kind of building the ministers place has come towards the next,
-- which ministers feed it, and whether the national focus doubles it. Drawn by interface/openhoi/scenes/bice_buildings.tscn
-- in the politics screen's scene, at its node BiceBuildings (OpenHOI3's docs/mechanics/nativepages.md, section 7). The
-- counters are the mod's, kept by its decisions and events: nothing here sets them.

local Bice = require('openhoi/bicescenes')

-- Each building's card in the mod's help (BiceData.Help, section ministers) by the building's key: who feeds it.
local CARDS = {
	smallarms_factory = 'Smallarms Factory', tank_factory = 'Tank Factory', light_aircraft_factory = 'Light Aircraft Factory',
	medium_aircraft_factory = 'Medium Aircraft Factory', heavy_aircraft_factory = 'Heavy Aircraft Factory',
	small_ship_shipyard = 'Small Shipyard', medium_ship_shipyard = 'Medium Shipyard', capital_ship_shipyard = 'Capital Shipyard',
	submarine_shipyard = 'Submarine Shipyard', heavy_industry = 'Heavy Industry', supplies_factory = 'Manufacturing Plant',
	research_lab = 'Research Lab', military_college = 'Training Base', artillery_factory = 'Artillery Factory',
	radar_station = 'Radar Station', automotive_factory = 'Automotive Factory', resource_buildings = 'Resource buildings',
	rail_terminus = 'Rail Terminous', hospital = 'Hospital',
}

-- The focus a card's subtitle names, as the national focus's keys: the one that doubles the building's speed.
local FOCUSES = {
	{ 'Army', 'ground_forces' }, { 'Air', 'air_force' }, { 'Navy', 'navy' }, { 'Econom', 'economy' },
	{ 'Science', 'science' }, { 'Health', 'health_and_education' }, { 'Resource', 'natural_resources' },
}

-- The help's cards by title, read once.
local cards = nil

local function readCards()
	if cards ~= nil then
		return cards
	end
	local answer = Bice.Ask('Help', 'Section', 'ministers')
	if answer == nil then
		return {}
	end
	cards = {}
	for _, entry in ipairs(answer.entries or {}) do
		if entry.kind == 'card' then
			local focus = ''
			for _, pair in ipairs(FOCUSES) do
				if string.find(tostring(entry.subtitle), pair[1], 1, true) ~= nil then
					focus = pair[2]
					break
				end
			end
			local lines = {}
			for _, line in ipairs(entry.lines or {}) do
				lines[#lines + 1] = tostring(line)
			end
			cards[tostring(entry.title)] = { focus = focus, ministers = lines }
		end
	end
	return cards
end

return {
	title = 'OPENHOI_BICE_BUILDINGS',
	window = 'openhoi_bice_buildings',
	host = 'politics',
	dock = 'BiceBuildings',
	Collect = function(player)
		local answer = Bice.Ask('MinisterBuildings', 'Collect')
		if answer == nil then
			return { missing = true }
		end
		local known = readCards()
		local active = ''
		local focus = Bice.Focus()
		if focus ~= nil then
			for _, row in ipairs(focus.rows) do
				if row.active then
					active = row.key
				end
			end
		end
		local rows = {}
		for _, row in ipairs(answer.rows or {}) do
			local key = tostring(row.key)
			local card = known[CARDS[key] or ''] or { focus = '', ministers = {} }
			rows[#rows + 1] = { key = key, name = tostring(row.name), count = math.max(0, math.floor(tonumber(row.count) or 0)),
				trigger = tonumber(row.trigger) or 0, ministers = card.ministers, doubled = card.focus ~= '' and card.focus == active }
		end
		return { rows = rows }
	end,
}
