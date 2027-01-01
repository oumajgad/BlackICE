-- Production's IC Spending as OpenHOI3 shows it: who sets the sliders - the player, or the game each day -, by which of three ways,
-- and the rules of the player's own way. Shared by its two pages, the switch on the production screen and the window of its settings
-- (script/openhoi/windows/country_info/icspending.lua, prodsliders.lua); their looks are in interface/openhoi/ui/automatons.ui.
--
-- Where all of it is kept: the level is the game's own (Manual Control 0, Prioritize Production 1, Prioritize Upgrades/Custom 2,
-- Prioritize Reinforcement 3); the rules are the variables of BiceData.ProdSliders, which the overlay on the original engine sets too.
-- What the sliders would be given is asked of ProductionSliderShares (script/ai_production_minister.lua), the same the day's setting
-- of them posts: no sum is made here a second time.

local Bice = require('openhoi/bicescenes')
local L = OpenHOI3.Localise

local Ic = {}

local MANUAL, PRODUCTION, CUSTOM, REINFORCEMENT = 0, 1, 2, 3
local WAYS = { production = PRODUCTION, reinforce = REINFORCEMENT, upgrade = CUSTOM }

-- The level the player last left for Manual, for Auto to go back to.
local LAST = 'zzDsafe_ProductionSliders_lastLevel'

-- Each category's name, its picture, its colour in the bars, and whose need it is. One a submod adds is shown by its name alone.
local LOOKS = {
	upgrade = { name = 'DISTRIBUTE_UPGRADE', icon = 'gfx/interface/slider_icon_upgrades.dds', hue = '#85C775', at = '_PRODUCTION_UPGRADE_' },
	reinforce = { name = 'DISTRIBUTE_REINFORCE', icon = 'gfx/interface/slider_icon_reinf.dds', hue = '#A07F58', at = '_PRODUCTION_REINFORCEMENT_' },
	supply = { name = 'DISTRIBUTE_SUPPLY', icon = 'gfx/interface/slider_icon_supplies.dds', hue = '#EDBD61', at = '_PRODUCTION_SUPPLY_' },
	production = { name = 'DISTRIBUTE_PRODUCTION', icon = 'gfx/interface/slider_icon_production.dds', hue = '#D9783D', at = '_PRODUCTION_PRODUCTION_' },
	consumer = { name = 'DISTRIBUTE_CONSUMER_GOODS', icon = 'gfx/interface/slider_icon_cgoods.dds', hue = '#6B8FC7', at = '_PRODUCTION_CONSUMER_' },
	lendLease = { name = 'DISTRIBUTE_LENDLEASE', icon = 'gfx/interface/slider_icon_lendlease.dds', hue = '#A6AAB3', at = '_PRODUCTION_LENDLEASE_' },
}

-- The order the game's own three ways serve them in, the engine's table behind CAI.FastNormalizeByPriority: to be read only.
local ORDERS = {
	production = { 'lendLease', 'consumer', 'supply', 'production', 'reinforce', 'upgrade' },
	upgrade = { 'lendLease', 'consumer', 'supply', 'upgrade', 'reinforce', 'production' },
	reinforce = { 'lendLease', 'consumer', 'supply', 'reinforce', 'production', 'upgrade' },
}
local NOTES = { lendLease = 'OPENHOI_IC_BY_HAND', consumer = 'OPENHOI_IC_DISSENT_MORE', supply = 'OPENHOI_IC_STOCK_MORE', production = 'OPENHOI_IC_REST' }

-- The category whose settings stand beside the rows.
local chosen = 'supply'

-- ---- what was ordered and has not reached the game yet: shown as it will be, so that a second press goes on from the first ----------

local sent = {}

local function expect(name, value)
	sent[name] = { value = value, left = 200 }
end

-- What stands under a name, by the game's answer: the ordered value until the game has it, or for so many gatherings.
local function seen(name, value)
	local order = sent[name]
	if order == nil then
		return value
	end
	order.left = order.left - 1
	if order.left < 0 or math.abs((tonumber(value) or 0) - order.value) < 0.0005 then
		sent[name] = nil
		return value
	end
	return order.value
end

-- ---- reading ---------------------------------------------------------------------------------------------------------------------------

local function needed(country, key)
	local look = LOOKS[key]
	if look == nil then
		return 0
	end
	return country:GetProductionDistributionAt(CDistributionSetting[look.at]):GetNeeded():Get()
end

-- The level, and whether the AI runs the whole of production; nil where this engine has no such thing to ask.
local function automation(player)
	local now = OpenHOI3.SliderAutomation ~= nil and OpenHOI3.SliderAutomation(player) or nil
	if now == nil then
		return nil
	end
	return math.floor(seen('level', now.level) + 0.5), now.delegated
end

-- The rules as the player has them, in the order of serving: BiceData's rows, each with what was ordered laid over it.
local function rules()
	local answer = Bice.Ask('ProdSliders', 'Collect')
	if answer == nil then
		return nil
	end
	local rows = {}
	for _, row in ipairs(answer.rows) do
		row.prio = seen(row.key .. 'Prio', row.prio)
		row.amount = seen(row.key .. 'Amount', row.amount)
		row.mode = seen(row.key .. 'InvestMode', row.mode)
		row.flat = row.fixedMode or row.mode == 1
		if row.extra == 'limit' then
			row.limit = seen(row.key .. 'Limit', row.limit)
			row.limitActive = seen(row.key .. 'Limit_active', row.limitActive and 1 or 0) == 1
		elseif row.extra == 'goal' then
			row.goal = seen('supplyGoal', row.goal)
			row.goalActive = seen('supplyGoal_active', row.goalActive and 1 or 0) == 1
		elseif row.extra == 'dissent' then
			row.reduceDissent = seen('reduceDissent', row.reduceDissent and 1 or 0) == 1
		end
		row.place = #rows + 1
		rows[#rows + 1] = row
	end
	table.sort(rows, function(a, b)
		if a.prio ~= b.prio then
			return a.prio < b.prio
		end
		return a.place < b.place
	end)
	return rows, seen('active', answer.active and 1 or 0) == 1, answer.configured
end

-- What the day's setting of the sliders would give each category now, in IC: the script's own shares, and then what the game's command
-- makes of them - each over their sum, none below nought.
local function given(country, level)
	local total = country:GetTotalIC()
	if total <= 0 then
		return {}
	end
	local function need(key)
		return math.max(0, needed(country, key)) / total
	end
	local lent = math.max(0, country:GetProductionDistributionAt(CDistributionSetting._PRODUCTION_LENDLEASE_):GetPercentage():Get())
	local ok, lendLease, consumer, production, supply, reinforce, upgrade = pcall(ProductionSliderShares, country, level,
		lent, need('consumer'), need('production'), need('supply'), need('reinforce'), need('upgrade'), false)
	if not ok then
		return {}
	end
	local shares = { lendLease = lendLease, consumer = consumer, production = production, supply = supply, reinforce = reinforce, upgrade = upgrade }
	local sum = 0
	for _, share in pairs(shares) do
		sum = sum + math.max(0, share)
	end
	for key, share in pairs(shares) do
		shares[key] = sum > 0 and math.max(0, share) / sum * total or 0
	end
	return shares
end

local function two(value)
	return Bice.Figure(value, 2)
end

local function whole(value)
	return tostring(math.floor((tonumber(value) or 0) + 0.5))
end

-- A row as its window shows it: what it is given of what it needs, and where on the bar of the whole IC that stands.
local function shown(key, name, country, gets, past, total)
	local look = LOOKS[key]
	local needs = math.max(0, needed(country, key))
	gets = gets or 0
	return {
		key = key, name = look ~= nil and L(look.name) or name, icon = look ~= nil and look.icon or nil, hue = look ~= nil and look.hue or '#A6AAB3',
		gets = two(gets), need = Bice.Words('OPENHOI_IC_OF', { N = two(needs) }), needs = needs > 0, short = gets < needs - 0.05,
		no_need = needs <= 0 and key ~= 'lendLease', met = needs > 0 and math.min(1, gets / needs) or 0,
		from = total > 0 and math.min(1, past / total) or 0, to = total > 0 and math.min(1, (past + gets) / total) or 0,
	}
end

-- ---- the two pages' data ---------------------------------------------------------------------------------------------------------------

-- The switch on the production screen.
function Ic.Switch(player)
	local level, delegated = automation(player)
	if level == nil then
		return { missing = true }
	end
	if next(sent) ~= nil then
		OpenHOI3.Refresh()
	end
	return { auto = level > MANUAL, manual = level == MANUAL, free = not delegated }
end

local function settings(player)
	local level = automation(player)
	local country = BiceData.Country.Of(player)
	local rows, active = rules()
	if level == nil or country == nil or rows == nil then
		return { missing = true }
	end
	if next(sent) ~= nil then
		OpenHOI3.Refresh()                                   -- gathered again at the next frame, until the game has it
	end
	local way = level == PRODUCTION and 'production' or level == REINFORCEMENT and 'reinforce' or level == CUSTOM and (active and 'custom' or 'upgrade') or 'none'
	local total = country:GetTotalIC()
	local answer = { way = { [way] = true }, ic = Bice.Words('OPENHOI_IC_TOTAL', { N = whole(total) }) }
	if way == 'none' then
		return answer
	end
	local gets = given(country, level)
	local past, list = 0, {}

	if way ~= 'custom' then
		local bars = {}
		for place, key in ipairs(ORDERS[way]) do
			local item = shown(key, key, country, gets[key], past, total)
			item.note = NOTES[key] ~= nil and L(NOTES[key]) or ''
			past = past + (gets[key] or 0)
			list[place] = item
		end
		for place = #list, 1, -1 do
			bars[#bars + 1] = list[place]
		end
		answer.fixed = { rows = list, bars = bars }
		return answer
	end

	local stock = country:GetPool():Get(CGoodsPool._SUPPLIES_):Get()
	local own, first = nil, nil
	for place, row in ipairs(rows) do
		local item = shown(row.key, row.name, country, gets[row.key], past, total)
		past = past + (gets[row.key] or 0)
		item.first, item.last = place == 1, place == #rows
		item.flat, item.share, item.fixed = row.flat, not row.flat, row.fixedMode
		item.amount = whole(row.amount)
		item.most = math.max(tonumber(item.amount), row.flat and math.floor(total) or 200)
		item.rest = row.key == 'production'
		-- What a category has beside its amount; of a fixed amount of IC the script asks none of it.
		if row.extra == 'limit' and not row.flat then
			item.limit, item.on, item.figure = true, row.limitActive, whole(row.limit)
		elseif row.extra == 'goal' and not row.flat then
			item.goal, item.on, item.figure = true, row.goalActive, whole(row.goal)
			item.stock = Bice.Words('OPENHOI_IC_IN_STOCK', { N = whole(stock) })
			item.filled = math.min(1, math.max(0, stock) / math.max(1, row.goal))
			local more = (gets[row.key] or 0) - math.max(0, needed(country, row.key)) * row.amount / 100
			item.more = row.goalActive and stock < row.goal and more > 0.005 and Bice.Words('OPENHOI_IC_EXTRA', { N = two(more) }) or nil
		elseif row.extra == 'dissent' and not row.flat then
			item.dissent, item.on = true, row.reduceDissent
		end
		item.more_to_set = item.limit or item.goal or item.dissent or item.rest or false
		list[place] = item
		first = first or item
		if row.key == chosen then
			own = item
		end
	end
	own = own or first
	if own ~= nil then
		own.chosen = true
		answer.own = { own }
	end
	answer.rows = list
	return answer
end

-- What the mod's data functions report on is the country chosen in the utility's Country page; here it is always the player's.
local function asPlayer(player, call, ...)
	local was = G_PlayerCountry
	G_PlayerCountry = player
	local ok, answer = pcall(call, ...)
	G_PlayerCountry = was
	if not ok then
		error(answer, 0)
	end
	return answer
end

-- The window of the settings.
function Ic.Settings(player)
	return asPlayer(player, settings, player)
end

-- ---- what the keys do ------------------------------------------------------------------------------------------------------------------

-- Sets some of the rules. A country that has none yet is given them all first, as the page shows them.
local function set(fields, all)
	local source = BiceLibGui ~= nil and BiceLibGui.ProdSliders or nil
	if source == nil then
		return
	end
	source.Discard()
	local rows, _, configured = rules()
	if rows == nil then
		return
	end
	if all or not configured then
		for _, row in ipairs(rows) do
			source.SetValue(row.key .. 'Prio', row.prio)
			source.SetValue(row.key .. 'Amount', row.amount)
			source.SetValue(row.key .. 'InvestMode', row.mode)
			if row.extra == 'limit' then
				source.SetValue(row.key .. 'Limit', row.limit)
				source.SetValue(row.key .. 'Limit_active', row.limitActive and 1 or 0)
			elseif row.extra == 'goal' then
				source.SetValue('supplyGoal', row.goal)
				source.SetValue('supplyGoal_active', row.goalActive and 1 or 0)
			elseif row.extra == 'dissent' then
				source.SetValue('reduceDissent', row.reduceDissent and 1 or 0)
			end
		end
	end
	for name, value in pairs(fields) do
		source.SetValue(name, value)
		expect(name, value)
	end
	source.Commit()
end

local function setLevel(player, level)
	OpenHOI3.SetSliderAutomation(player, level)
	expect('level', level)
end

-- The rules in force: all of them there, switched on, and then the level, which sets the sliders by them.
local function setCustom(player)
	local _, active, configured = rules()
	if not configured then
		set({}, true)
	end
	if not active then
		BiceLibGui.ProdSliders.SetActive(1)
		expect('active', 1)
	end
	setLevel(player, CUSTOM)
end

local function rowOf(rows, key)
	for place, row in ipairs(rows or {}) do
		if row.key == key then
			return row, place
		end
	end
end

-- A row moved a place up or down, the order numbered afresh from one: no two ever share a number.
local function move(key, by)
	local rows = rules()
	local row, place = rowOf(rows, key)
	local other = row ~= nil and rows[place + by] or nil
	if other == nil then
		return
	end
	rows[place], rows[place + by] = other, row
	local fields = {}
	for at, each in ipairs(rows) do
		if each.prio ~= at then
			fields[each.key .. 'Prio'] = at
		end
	end
	set(fields)
end

-- A share of the need turned into the IC it comes to today, or the other way round, so that the press alone changes little.
local function turn(key, mode, player)
	local row = rowOf(rules(), key)
	if row == nil or row.fixedMode or row.mode == mode then
		return
	end
	local needs = math.max(0, needed(BiceData.Country.Of(player), key))
	local amount = mode == 1 and needs * row.amount / 100 or needs > 0 and math.min(200, row.amount / needs * 100) or 100
	set({ [key .. 'InvestMode'] = mode, [key .. 'Amount'] = math.floor(amount + 0.5) })
end

local DO = {
	manual = function(player)
		local level = automation(player)
		if level ~= nil and level ~= MANUAL then
			BiceData.Country.Set(player, LAST, level)
			expect('last', level)
			setLevel(player, MANUAL)
		end
	end,
	auto = function(player)
		if automation(player) ~= MANUAL then
			return
		end
		local last = math.floor(seen('last', BiceData.Country.Get(BiceData.Country.VariablesOf(player), LAST)) + 0.5)
		if last >= PRODUCTION and last <= REINFORCEMENT then
			setLevel(player, last)
		else
			setCustom(player)
		end
	end,
	way = function(player, way)
		if way == 'custom' then
			setCustom(player)
		elseif WAYS[way] ~= nil then
			setLevel(player, WAYS[way])
		end
	end,
	choose = function(_, key) chosen = key end,
	up = function(_, key) move(key, -1) end,
	down = function(_, key) move(key, 1) end,
	share = function(player, key) turn(key, 0, player) end,
	flat = function(player, key) turn(key, 1, player) end,
	amount = function(_, key, figure) set({ [key .. 'Amount'] = figure }) end,
	figure = function(_, key, figure)
		local row = rowOf(rules(), key)
		if row ~= nil then
			set({ [row.extra == 'goal' and 'supplyGoal' or key .. 'Limit'] = figure })
		end
	end,
	turn = function(_, key)
		local row = rowOf(rules(), key)
		if row == nil then
			return
		elseif row.extra == 'limit' then
			set({ [key .. 'Limit_active'] = row.limitActive and 0 or 1 })
		elseif row.extra == 'goal' then
			set({ supplyGoal_active = row.goalActive and 0 or 1 })
		elseif row.extra == 'dissent' then
			set({ reduceDissent = row.reduceDissent and 0 or 1 })
		end
	end,
}

-- A key's press, for both pages: `value` is a way or a category, and after a colon the figure typed or dragged to.
function Ic.Act(action, value, player)
	if DO[action] == nil or OpenHOI3.SetSliderAutomation == nil then
		return
	end
	local key, figure = string.match(tostring(value or ''), '^([%w_]*):?(.*)$')
	figure = tonumber(figure)
	if (action == 'amount' or action == 'figure') and (figure == nil or figure < 0) then
		return
	end
	asPlayer(player, DO[action], player, key, figure)
	OpenHOI3.Refresh()
end

return Ic
