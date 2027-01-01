-- Production's automatic IC spending: what gets IC first, how much of its need, and what that gives today.
--
-- A native page of OpenHOI3's enhanced mode (docs/openhoi/README.md): it gives the window openhoi_blackice_prodsliders
-- of interface/openhoi/ui/automatons.ui its data. TRIAL for choosing between arrangements: it shows, and sets nothing yet.
-- The data is the mod's own, shared with the overlay on the original engine: BiceLibGui.ProdSliders, over the
-- variables zzDsafe_CustomProductionSliders_...; the sum is CustomBalanceProductionSlidersAi's (ai_production_minister.lua).

local Bice = require('openhoi/bicescenes')

local LOOKS = {
	upgrade = { icon = 'gfx/interface/slider_icon_upgrades.dds', name = 'Upgrades', hue = '#85C775', at = '_PRODUCTION_UPGRADE_' },
	reinforce = { icon = 'gfx/interface/slider_icon_reinf.dds', name = 'Reinforcement', hue = '#C9B98A', at = '_PRODUCTION_REINFORCEMENT_' },
	supply = { icon = 'gfx/interface/slider_icon_supplies.dds', name = 'Supplies', hue = '#EDBD61', at = '_PRODUCTION_SUPPLY_' },
	production = { icon = 'gfx/interface/slider_icon_production.dds', name = 'Production', hue = '#D9783D', at = '_PRODUCTION_PRODUCTION_' },
	consumer = { icon = 'gfx/interface/slider_icon_cgoods.dds', name = 'Consumer Goods', hue = '#6B8FC7', at = '_PRODUCTION_CONSUMER_' },
	lendLease = { icon = 'gfx/interface/slider_icon_lendlease.dds', name = 'Lend-Lease', hue = '#A6AAB3', at = '_PRODUCTION_LENDLEASE_' },
}

local function figure(value)
	return string.format('%.2f', value)
end

-- What every category would have today, in the order they are served, by the script's own sum.
local function shares(rows, country, total, stock, dissent)
	local left = total
	for _, row in ipairs(rows) do
		local need = math.max(0, row.need)
		local wants = need
		if row.key == 'consumer' and row.reduceDissent and dissent > 0.01 then
			wants = math.max(0.075 * total, need * 1.5)
		end
		if row.extra == 'limit' and row.limitActive then
			wants = math.min(wants, row.limit)
		end
		row.more = 0
		if row.extra == 'goal' and row.goalActive and stock < row.goal then
			wants = math.max(need + (total > 100 and 10 or 3), need * 1.2)
			row.more = wants - need
		end
		local asks = row.flat and row.amount or wants * row.amount / 100
		row.from = total - left
		row.gets = math.max(0, math.min(left, asks))
		left = left - row.gets
		row.left = left
	end
	return left
end

return {
	title = 'OPENHOI_WIN_PRODSLIDERS',
	window = 'openhoi_blackice_prodsliders',
	host = 'production',
	opener = 'openhoi_blackice_prodsliders_opener',
	Collect = function(player)
		local source = BiceLibGui ~= nil and BiceLibGui.ProdSliders or nil
		local answer = source ~= nil and source.Collect() or nil
		local country = BiceData.Country.Selected()
		if answer == nil or answer.available == false or country == nil then
			return { missing = true }
		end
		local total = country:GetTotalIC()
		local stock = country:GetPool():Get(CGoodsPool._SUPPLIES_):Get()
		local dissent = country:GetDissent():Get()
		local rows = {}
		for _, row in ipairs(answer.rows) do
			local look = LOOKS[row.key]
			row.icon, row.hue, row.name = look.icon, look.hue, look.name
			row.need = country:GetProductionDistributionAt(CDistributionSetting[look.at]):GetNeeded():Get()
			row.flat = row.fixedMode or (tonumber(row.mode) or 0) == 1
			rows[#rows + 1] = row
		end
		table.sort(rows, function(a, b) return a.prio < b.prio end)
		local left = shares(rows, country, total, stock, dissent)
		local shown, bars = {}, {}
		for place, row in ipairs(rows) do
			local needs = math.max(0, row.need)
			local gets = row.gets
			if row.key == 'production' and left > 0.01 * total then
				gets = gets + left
			end
			local item = {
				key = row.key, name = row.name, icon = row.icon, hue = row.hue, place = place,
				first = place == 1, last = place == #rows,
				flat = row.flat, share = not row.flat, free = not row.fixedMode, fixed = row.fixedMode or false,
				amount = tostring(math.floor(row.amount + 0.5)), most = row.flat and math.floor(total) or 200,
				need = figure(needs), needs = needs > 0, gets = figure(gets), left = figure(row.left),
				from = row.from / total, to = math.min(1, (row.from + gets) / total), some = gets > 0.005,
				met = needs > 0 and math.min(1, gets / needs) or 0, none = needs <= 0, lent = row.key == 'lendLease',
				short = needs > 0 and gets < needs - 0.05, enough = needs <= 0 or gets >= needs - 0.05,
				is_limit = row.extra == 'limit' and not row.flat, is_goal = row.extra == 'goal' and not row.flat,
				is_dissent = row.extra == 'dissent' and not row.flat, is_rest = row.key == 'production',
				plain = (row.extra == '' or row.flat) and row.key ~= 'production',
			}
			if item.is_limit then
				item.on, item.extra = row.limitActive, tostring(math.floor(row.limit))
			elseif item.is_goal then
				item.on, item.extra = row.goalActive, tostring(math.floor(row.goal))
				item.stock, item.filled, item.more = Bice.Figure(stock, 0), math.min(1, stock / math.max(1, row.goal)), figure(row.more)
			elseif item.is_dissent then
				item.on = row.reduceDissent
				item.dissent = figure(dissent)
			end
			shown[place] = item
			bars[#rows + 1 - place] = item
		end
		-- The game's own two ways, for reading only: the order of CLuaShares.Priorities, and BalanceProductionSliders' sum.
		local named = {}
		for _, row in ipairs(rows) do
			named[row.key] = row
		end
		local lent = country:GetProductionDistributionAt(CDistributionSetting._PRODUCTION_LENDLEASE_):GetPercentage():Get()
		local function ordered(keys)
			local free, parts = 1, {}
			for _, key in ipairs(keys) do
				local wants = key == 'lendLease' and lent or math.max(0, named[key].need) / total
				if key == 'consumer' and dissent > 0.01 then
					wants = wants + 0.8
				elseif key == 'supply' then
					local share = math.min(2, (math.min(99999, 90 * total + 7500) / math.max(1, stock)) ^ 2)
					if stock >= 90000 then share = 0.1 elseif stock >= 75000 then share = 0.5 elseif stock >= 50000 then share = 1 end
					wants = wants * share
				end
				parts[key] = math.min(free, wants)
				free = free - parts[key]
			end
			local over = dissent > 0.01 and 'consumer' or 'production'
			parts[over] = parts[over] + free
			local list, past, back = {}, 0, {}
			for place, key in ipairs(keys) do
				local row, gets, needs = named[key], parts[key] * total, math.max(0, named[key].need)
				past = past + parts[key]
				list[place] = { key = key, name = row.name, icon = row.icon, hue = row.hue, to = math.min(1, past),
					gets = figure(gets), need = figure(needs), needs = needs > 0, none = needs <= 0, lent = key == 'lendLease',
					met = needs > 0 and math.min(1, gets / needs) or 0, short = needs > 0 and gets < needs - 0.05,
					hand = key == 'lendLease', stock = key == 'supply', rest = key == 'production', calm = key == 'consumer' }
				back[#keys + 1 - place] = list[place]
			end
			return { rows = list, bars = back }
		end
		local orders = { reinforce = ordered({ 'lendLease', 'consumer', 'supply', 'reinforce', 'production', 'upgrade' }),
			production = ordered({ 'lendLease', 'consumer', 'supply', 'production', 'reinforce', 'upgrade' }) }
		return { orders = orders, ic = Bice.Figure(total, 0), rows = shown, bars = bars, stock = Bice.Figure(stock, 0) }
	end,
	Act = function(action, value, player)
	end,
}
