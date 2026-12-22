-- The technology screen's research efficiency, beside its Research heading. Drawn by
-- interface/openhoi/scenes/bice_research.tscn where interface/openhoi/ui/technology.ui places its window
-- (OpenHOI3's docs/mechanics/nativepages.md, section 7).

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
		return { efficiency = row.raw, text = row.value }
	end,
}
