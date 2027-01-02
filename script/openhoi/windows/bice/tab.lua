-- The BICE tab on the tab row, after the country screens' tabs: it opens and shuts the BICE screen
-- (script/openhoi/windows/bice/window.lua) as their tabs do theirs. Its window is declared in interface/openhoi/ui/bice.ui,
-- which the bar's own declaration places (OpenHOI3's docs/mechanics/uilanguage.md, section 13.3). It gathers what the tab warns of - a strategic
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
				-- 1000 under nought until the mod's monthly reckoning has run: not known yet, and nothing short.
				if balance < 0 and balance > -1000 then
					short[#short + 1] = { name = tostring(row.name), balance = balance }
				end
			end
		end
		local trades = Bice.Trades()
		if trades ~= nil then
			for _, trade in ipairs(trades.buys or {}) do
				local days = math.floor(tonumber(trade.expires_in) or 0)
				if days >= 0 and days <= SOON then
					local key = tostring(trade.resource)
					ending[#ending + 1] = { name = names[key] or key, seller = tostring(trade.seller), days = days }
				end
			end
		end
		-- What the tab says under the pointer: what it opens, and what it warns of.
		local lines = { Bice.Words('OPENHOI_BICE_KEY_TIP') }
		if #short > 0 then
			lines[#lines + 1] = ''
			lines[#lines + 1] = '\167R' .. Bice.Words('OPENHOI_BICE_SHORT') .. '\167W'
			for _, row in ipairs(short) do
				lines[#lines + 1] = '  ' .. row.name .. '  ' .. Bice.Figure(row.balance)
			end
		end
		if #ending > 0 then
			lines[#lines + 1] = ''
			lines[#lines + 1] = '\167Y' .. Bice.Words('OPENHOI_BICE_ENDING') .. '\167W'
			for _, row in ipairs(ending) do
				lines[#lines + 1] = '  ' .. row.name .. ' ' .. Bice.Words('OPENHOI_BICE_FROM') .. ' ' .. OpenHOI3.Localise(row.seller)
					.. '  ' .. row.days .. ' ' .. Bice.Words('OPENHOI_BICE_DAYS')
			end
		end
		return { warns = #short + #ending > 0, tip = table.concat(lines, '\n') }
	end,
}
