-- The theatres screen's Readiness: the supply throughput and the country's military figures - repair, organisation
-- regained, the delay before an attack, a new unit's experience, the casualties that come back. Its window is
-- declared in interface/openhoi/ui/theatres.ui and placed by the theatres screen's (OpenHOI3's docs/mechanics/uilanguage.md,
-- section 17.1).

local Bice = require('openhoi/bicescenes')

-- What a figure is called in words, by its label; and what it is good or bad by: more is better, but for the delay, which is shown as
-- the hours it is shorter or longer than the game's own.
local Tips = {
	['Supply throughput'] = 'OPENHOI_TH_READY_SUPPLY',
	['Repair efficiency'] = 'OPENHOI_TH_READY_REPAIR',
	['Org regain'] = 'OPENHOI_TH_READY_ORG',
	['Attack delay'] = 'OPENHOI_TH_READY_DELAY',
	['Starting experience'] = 'OPENHOI_TH_READY_EXPERIENCE',
	['Trickleback'] = 'OPENHOI_TH_READY_TRICKLE',
}

local function Shown(row)
	local value, feel = row.value, row.raw
	if row.label == 'Attack delay' then
		-- As the others are: how far technologies have moved it from the game's own, shorter being better and none of it the end.
		local change = math.max(row.raw, 0) - defines.military.UNIT_ATTACK_DELAY
		value, feel = string.format('%+.0f h', change), -change
	elseif row.raw > 0 then
		value = '+' .. value
	end
	if row.label == 'Supply throughput' then
		value = value .. '%'
	end
	local tip = Tips[row.label]
	return { label = row.label, value = value, feel = feel, tip = tip and OpenHOI3.Localise(tip) or '' }
end

return {
	title = 'OPENHOI_BICE_READINESS',
	window = 'openhoi_bice_readiness',
	host = 'theatres',
	dock = 'BiceReadiness',
	Collect = function(player)
		local info = Bice.CountryInfo()
		if info == nil then
			return { missing = true }
		end
		local rows = {}
		local supply = Bice.Row(info, 'Research and supply', 'Supply throughput')
		if supply ~= nil then
			rows[#rows + 1] = Shown(supply)
		end
		for _, row in ipairs(info['Military'] or {}) do
			rows[#rows + 1] = Shown(row)
		end
		return { rows = rows }
	end,
}
