-- The top bar's BlackICE readouts: the national focus with its tier, the war exhaustion, the debt of IC days, and the key
-- that opens the BlackICE window. Drawn by interface/openhoi/scenes/bice_hud.tscn in the top bar's scene, at its node
-- BiceHud (OpenHOI3's docs/mechanics/nativepages.md, section 7). The Insert key's pages show the same, as they did.

local Bice = require('openhoi/bicescenes')

return {
	title = 'OPENHOI_BICE_HUD',
	window = 'openhoi_bice_hud',
	host = 'hud',
	dock = 'BiceHud',
	Collect = function(player)
		local shown = {}
		local focus = Bice.Focus()
		if focus ~= nil then
			for _, row in ipairs(focus.rows) do
				if row.active then
					shown.focus = { key = row.key, name = row.name, tier = row.tier, days = row.days, next = row.next }
				end
			end
			shown.tiers = focus.tiers
		end
		local info = Bice.CountryInfo()
		local now = Bice.Row(info, 'War exhaustion', 'Current')
		local monthly = Bice.Row(info, 'War exhaustion', 'Monthly')
		if now ~= nil then
			shown.war = { now = now.raw, monthly = monthly ~= nil and monthly.raw or 0 }
		end
		local days = Bice.ICDays()
		if days ~= nil then
			shown.icdays = days
		end
		return shown
	end,
}
