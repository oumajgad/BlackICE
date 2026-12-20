-- The BlackICE screen, opened from the BICE tab after the country screens' tabs: the strategic resources and their sales, the resource
-- conversion, the strategic trades and the market, and the puppets' production focus. Drawn by
-- interface/openhoi/scenes/bice_window.tscn (OpenHOI3's docs/mechanics/nativepages.md, section 7). Every change is the
-- mod's own data function, the same the Insert key's pages call.

local Bice = require('openhoi/bicescenes')

-- The mod's help, read once: its national focus table and its two sections of text (script/utility_data/bicedata_help.lua),
-- what the Insert key's Help pages show.
local help = nil

local function readHelp()
	if help ~= nil then
		return help
	end
	local shown = { focus = {}, tiers = {}, ministers = {}, misc = {} }
	local effects = Bice.Ask('NatFocus', 'Effects')
	if effects ~= nil then
		local byKey = {}
		for _, row in ipairs(effects.rows or {}) do
			local key = tostring(row.key)
			local focus = byKey[key]
			if focus == nil then
				focus = { key = key, name = tostring(row.name), tiers = { {}, {}, {} } }
				byKey[key] = focus
				shown.focus[#shown.focus + 1] = focus
			end
			local tier = tonumber(row.tier) or 0
			if focus.tiers[tier] ~= nil then
				local lines = focus.tiers[tier]
				lines[#lines + 1] = tostring(row.label) .. ' ' .. tostring(row.value)
			end
		end
		for _, label in ipairs(effects.tierLabels or {}) do
			shown.tiers[#shown.tiers + 1] = tostring(label)
		end
	end
	for _, section in ipairs({ 'ministers', 'misc' }) do
		local answer = Bice.Ask('Help', 'Section', section)
		for _, entry in ipairs((answer or {}).entries or {}) do
			local lines = {}
			for _, line in ipairs(entry.lines or {}) do
				lines[#lines + 1] = tostring(line)
			end
			shown[section][#shown[section] + 1] = { kind = tostring(entry.kind), text = tostring(entry.text or ''),
				title = tostring(entry.title or ''), subtitle = tostring(entry.subtitle or ''), lines = lines }
		end
	end
	-- Kept once anything came: the data may not be loaded on the first asking.
	if #shown.focus > 0 or #shown.ministers > 0 then
		help = shown
	end
	return shown
end

-- The resource the market is shown for, chosen in the window.
local market = nil

return {
	title = 'OPENHOI_BICE_WINDOW',
	window = 'openhoi_bice_window',
	-- A screen of its own among the country screens, after the six (OpenHOI3's nativepages.md, section 8): made,
	-- opened, shut and layered as they are; the BICE tab opens it.
	screen = 'bice',
	-- Its key, as F1 to F6 are the six's.
	shortcut = 'F9',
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
				local index = Bice.PuppetFocus(tag)
				rows[#rows + 1] = { tag = tag, focus = index, focus_name = tostring(entry.focus or '') }
			end
			shown.puppets = { rows = rows, names = puppets.focus_names or {}, decision = puppets.decision_enabled == true }
		end
		shown.help = readHelp()
		return shown
	end,
	Act = function(action, value, player)
		-- What the scene hands is a word; nothing, or anything else, is taken as an empty one, which no action matches.
		value = type(value) == 'string' and value or (type(value) == 'number' and tostring(value) or '')
		if action == 'sell' then
			-- "key:1" sells, "key:0" stops.
			local key, on = string.match(value, '^([%w_]+):(%d)$')
			if key ~= nil then
				Bice.Ask('StratResources', 'SetSelling', key, tonumber(on))
			end
		elseif action == 'market' then
			-- A resource's key, as the resources' list gives them.
			if string.match(value, '^[%w_]+$') then
				market = value
			end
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
