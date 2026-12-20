-- The diplomacy screen's word on a puppet of ours: the production focus BlackICE has it run, shown in the chosen nation's
-- dossier. Drawn by interface/openhoi/scenes/bice_puppet.tscn in the diplomacy screen's scene, at its node BicePuppet
-- (OpenHOI3's docs/mechanics/nativepages.md, section 7); the scene asks the screen which country is chosen. The focus is
-- set on the BICE screen's Puppets, as on the Insert key's page.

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
			local index = 0
			if BiceData ~= nil and BiceData.Puppets ~= nil then
				index = tonumber(BiceData.Puppets.Focus(tag)) or 0
			end
			puppets[tag] = { focus = index, name = tostring(entry.focus or '') }
		end
		return { puppets = puppets }
	end,
}
