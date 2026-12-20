-- The BlackICE screen, opened from the BICE tab after the country screens' tabs: the strategic resources and their sales, the resource
-- conversion, the strategic trades and the market, and the puppets' production focus. Drawn by
-- interface/openhoi/scenes/bice_window.tscn (OpenHOI3's docs/mechanics/nativepages.md, section 7). Every change is the
-- mod's own data function, the same the Insert key's pages call.

local Bice = require('openhoi/bicescenes')

-- The resource the market is shown for, chosen in the window.
local market = nil

return {
	title = 'OPENHOI_BICE_WINDOW',
	window = 'openhoi_bice_window',
	-- A screen of its own among the country screens, after the six (OpenHOI3's nativepages.md, section 8): made,
	-- opened, shut and layered as they are; the BICE tab opens it.
	screen = 'bice',
	Collect = function(player)
		local shown = { market_key = market or '' }
		local res = Bice.Ask('StratResources', 'Collect')
		if res ~= nil then
			local rows = {}
			for _, row in ipairs(res.rows or {}) do
				rows[#rows + 1] = { key = tostring(row.key), name = tostring(row.name), balance = tonumber(row.balance) or 0,
					sell = tonumber(row.sell) or 0, buy = tonumber(row.buy) or 0, selling = row.selling == true }
			end
			shown.resources = rows
			if market == nil and rows[1] ~= nil then
				market = rows[1].key
				shown.market_key = market
			end
		end
		local trades = Bice.Ask('Trades', 'Collect')
		if trades ~= nil then
			shown.buys = trades.buys or {}
			shown.sales = trades.sales or {}
		end
		if market ~= nil then
			local answer = Bice.Ask('Trades', 'Market', market)
			if answer ~= nil then
				shown.market = answer.rows or {}
			end
		end
		if OpenHOI3.Conversion ~= nil then
			shown.conversion = OpenHOI3.Conversion(player)
		end
		local puppets = Bice.Ask('Puppets', 'Collect')
		if puppets ~= nil then
			local rows = {}
			for _, entry in ipairs(puppets.puppets or {}) do
				local tag = tostring(entry.tag)
				local index = 0
				if BiceData ~= nil and BiceData.Puppets ~= nil then
					index = tonumber(BiceData.Puppets.Focus(tag)) or 0
				end
				rows[#rows + 1] = { tag = tag, focus = index, focus_name = tostring(entry.focus or '') }
			end
			shown.puppets = { rows = rows, names = puppets.focus_names or {}, decision = puppets.decision_enabled == true }
		end
		return shown
	end,
	Act = function(action, value, player)
		if action == 'sell' then
			-- "key:1" sells, "key:0" stops.
			local key, on = string.match(value, '^([%w_]+):(%d)$')
			if key ~= nil then
				Bice.Ask('StratResources', 'SetSelling', key, tonumber(on))
			end
		elseif action == 'market' then
			market = value
		elseif action == 'puppet' then
			-- "TAG:index".
			local tag, index = string.match(value, '^(%w+):(%d+)$')
			if tag ~= nil then
				Bice.Ask('Puppets', 'Select', tag)
				Bice.Ask('Puppets', 'SetFocus', tonumber(index))
			end
		elseif action == 'puppet_decision' then
			Bice.Ask('Puppets', 'SetDecisionEnabled', tonumber(value) or 0)
		elseif action == 'conversion' then
			-- "which:own:per_day:keep:target".
			local which, own, perDay, keep, target = string.match(value, '^(%a[%a_]*):(%d):([%d.]+):([%d.]+):([%d.]+)$')
			if which ~= nil then
				OpenHOI3.SetConversion(player, which, own == '1', tonumber(perDay), tonumber(keep), tonumber(target))
			end
		end
	end,
}
