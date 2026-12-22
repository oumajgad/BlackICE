-- The technology screen's research efficiency, beside its Research heading. Its window is declared in
-- interface/openhoi/ui/bice.ui and placed by technology.ui (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1).

local Bice = require('openhoi/bicescenes')

return {
	title = 'OPENHOI_BICE_RESEARCH',
	window = 'openhoi_bice_research',
	host = 'technology',
	dock = 'BiceResearch',
	Collect = function(player)
		local row = Bice.Row(Bice.CountryInfo(), 'Research and supply', 'Research efficiency')
		if row == nil then
			return { missing = true }
		end
		return { text = row.value, good = row.raw > 1, less = row.raw < 1 }
	end,
}
