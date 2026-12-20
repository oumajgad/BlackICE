-- The production screen's Industry: the debt of IC days with the share of base IC that pays it off, which the player
-- sets, and the country's industrial figures. Drawn by interface/openhoi/scenes/bice_industry.tscn in the production
-- screen's scene, at its node BiceIndustry (OpenHOI3's docs/mechanics/nativepages.md, section 7).

local Bice = require('openhoi/bicescenes')

return {
	title = 'OPENHOI_BICE_INDUSTRY',
	window = 'openhoi_bice_industry',
	host = 'production',
	dock = 'BiceIndustry',
	Collect = function(player)
		local info = Bice.CountryInfo()
		return { icdays = Bice.ICDays(), figures = info ~= nil and info['Industry'] or {} }
	end,
	Act = function(action, value, player)
		local wanted = tonumber(value)
		if action == 'investment' and wanted ~= nil then
			wanted = math.max(20, math.min(90, math.floor(wanted + 0.5)))
			local source = BiceLibGui ~= nil and BiceLibGui.ICDays or nil
			if source ~= nil then
				source.SetInvestment(wanted)
			end
		end
	end,
}
