-- The theatres screen's Readiness: the supply throughput and the country's military figures - repair, organisation
-- regained, the delay before an attack, a new unit's experience, the casualties that come back. Its window is
-- declared in interface/openhoi/ui/bice.ui and placed by the theatres screen's (OpenHOI3's docs/mechanics/uilanguage.md,
-- section 17.1).

local Bice = require('openhoi/bicescenes')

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
			rows[#rows + 1] = supply
		end
		for _, row in ipairs(info['Military'] or {}) do
			rows[#rows + 1] = row
		end
		return { rows = rows }
	end,
}
