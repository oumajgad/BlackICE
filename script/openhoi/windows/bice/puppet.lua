-- The diplomacy screen's word on a puppet of ours: the production focus BlackICE has it run, shown in the chosen nation's
-- dossier. Its window is declared in interface/openhoi/ui/bice.ui and placed by the diplomacy screen's, which says which
-- country is chosen by the fact chosen_country (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1). The focus is set on
-- the BICE screen's Puppets, as on the Insert key's page.

local Bice = require('openhoi/bicescenes')

return {
	title = 'OPENHOI_BICE_PUPPET',
	window = 'openhoi_bice_puppet',
	host = 'diplomacy',
	dock = 'BicePuppet',
	Collect = function(player)
		local answer = Bice.Ask('Puppets', 'Collect')
		if answer == nil then
			return { puppets = {} }
		end
		local puppets = {}
		for _, entry in ipairs(answer.puppets or {}) do
			local tag = tostring(entry.tag)
			local index = Bice.PuppetFocus(tag)
			local name = tostring(entry.focus or '')
			local set = index > 0 and name ~= ''
			puppets[tag] = { set = set, name = set and name or Bice.Words('OPENHOI_BICE_NO_PUPPET_FOCUS') }
		end
		return { puppets = puppets }
	end,
}
