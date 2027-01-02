-- The production screen's Industry: the debt of IC days with the share of base IC that pays it off, which the player
-- sets, and the country's industrial figures. Its window is declared in interface/openhoi/ui/bice.ui and placed by the
-- production screen's (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1).

local Bice = require('openhoi/bicescenes')

return {
	title = 'OPENHOI_BICE_INDUSTRY',
	window = 'openhoi_bice_industry',
	host = 'production',
	dock = 'BiceIndustry',
	Collect = function(player)
		local info = Bice.CountryInfo()
		local shown = { figures = info ~= nil and info['Industry'] or {} }
		local owed = Bice.ICDays()
		if owed ~= nil then
			-- What each share would pay off a day, by the share: the slider's words as it is dragged.
			local daily = {}
			for share = 1, owed.most do
				daily[share] = Bice.Words('OPENHOI_BICE_PER_DAY', { N = Bice.Figure(owed.base * share / 100, 0) })
			end
			shown.icdays = { owes = owed.left > 0, left = Bice.Figure(owed.left, 0), investment = owed.investment, least = owed.least,
				most = owed.most, daily = daily }
		end
		return shown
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
