-- The BICE tab on the tab row, after the country screens' tabs: it opens and shuts the BICE screen
-- (script/openhoi/windows/bice/window.lua) as their tabs do theirs. Drawn by interface/openhoi/scenes/bice_tab.tscn in the top bar's scene, at
-- its node BiceTab (OpenHOI3's docs/mechanics/nativepages.md, section 7). It gathers what the tab warns of - a strategic
-- resource in deficit, a strategic purchase ending within a month - from the mod's own data, the same the BICE screen shows.

local Bice = require('openhoi/bicescenes')

-- A purchase ending within this many days is warned of.
local SOON = 30

return {
	title = 'OPENHOI_BICE_TAB',
	window = 'openhoi_bice_tab',
	host = 'hud',
	dock = 'BiceTab',
	Collect = function(player)
		local short, ending = {}, {}
		local names = {}
		local res = Bice.Ask('StratResources', 'Collect')
		if res ~= nil then
			for _, row in ipairs(res.rows or {}) do
				names[tostring(row.key)] = tostring(row.name)
				local balance = tonumber(row.balance) or 0
				if balance < 0 then
					short[#short + 1] = { name = tostring(row.name), balance = balance }
				end
			end
		end
		local trades = Bice.Ask('Trades', 'Collect')
		if trades ~= nil then
			for _, trade in ipairs(trades.buys or {}) do
				local days = math.floor(tonumber(trade.expires_in) or 0)
				if days >= 0 and days <= SOON then
					local key = tostring(trade.resource)
					ending[#ending + 1] = { name = names[key] or key, seller = tostring(trade.seller), days = days }
				end
			end
		end
		return { short = short, ending = ending }
	end,
}
