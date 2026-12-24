-- What BlackICE's own pages share (script/openhoi/windows/bice/*.lua): each gathers with the mod's own data functions -
-- BiceLibGui.<name>, the same the Insert key's pages and the overlay on the original use - and answers plain tables, which its
-- window reads as `data` (interface/openhoi/ui/bice.ui; OpenHOI3's docs/mechanics/uilanguage.md, sections 13.3 and 17.1). What a
-- page shows is worked out here - its words, its order, what is good and what is bad -, how it looks in the window's file.
--
-- Kept beside pagekit.lua and out of the pages' folder, where every file is a page: required as 'openhoi/bicescenes'.

local Kit = require('openhoi/pagekit')

local Bice = {}

-- A data function's answer, or nil where the data is not loaded or answers that it is unavailable.
function Bice.Ask(name, call, ...)
	local source = Kit.Data(name)
	if source == nil or type(source[call]) ~= 'function' then
		return nil
	end
	local ok, answer = pcall(source[call], ...)
	if not ok or type(answer) ~= 'table' or answer.available == false then
		return nil
	end
	return answer
end

-- The strategic trades of the country the pages report on: { buys, sales }, each of { buyer, seller, resource, expires_in }.
-- BiceData.Trades reads them from GlobalTradesData, which the mod's daily scripts keep in the AI's Lua; the pages run in a Lua of
-- their own, where nothing fills it. They are read here from the variables the mod keeps each trade in - what InitTradingData
-- (ai_variable.lua) makes the table from after a load -, once a day: a trade is made and ended by the day.
local kept = { day = nil, tag = nil, answer = nil }

function Bice.Trades()
	if BiceData == nil or BiceData.Players == nil or BiceData.Country == nil or G_CountryListAll == nil then
		return nil
	end
	local tag = BiceData.Players.CurrentTag()
	if tag == nil then
		return nil
	end
	local today = CCurrentGameState.GetCurrentDate():GetTotalDays()
	if kept.answer ~= nil and kept.day == today and kept.tag == tag then
		return kept.answer
	end
	local Get = BiceData.Country.Get
	local function whole(vars, name)
		return math.floor((tonumber(Get(vars, name)) or 0) + 0.5)
	end
	local answer = { buys = {}, sales = {} }
	for _, buyer in ipairs(G_CountryListAll) do
		local vars = BiceData.Country.VariablesOf(buyer)
		local active = vars ~= nil and whole(vars, 'zDsafe_activeTrades') or 0
		if active > 0 then
			local total = whole(vars, 'zDsafe_totalTrades')
			for i = math.max(1, total - active + 1), total do
				local trade = 'zDsafe_trade_' .. i
				local seller = G_CountryListAll[whole(vars, trade .. '_seller')]
				local resource = G_StratResourceListGlobal[whole(vars, trade .. '_resource')]
				local ends = whole(vars, trade .. '_expiryDate') - today
				if seller ~= nil and resource ~= nil and ends >= 0 and (buyer == tag or seller == tag) then
					local into = buyer == tag and answer.buys or answer.sales
					into[#into + 1] = { buyer = buyer, seller = seller, resource = resource, expires_in = ends }
				end
			end
		end
	end
	kept.day, kept.tag, kept.answer = today, tag, answer
	return answer
end

-- The production focus BlackICE has a puppet of ours run, by its index (BiceData.Puppets.Focus); 0 where it cannot be
-- read, as an answer that is not there is taken by Ask.
function Bice.PuppetFocus(tag)
	if BiceData == nil or BiceData.Puppets == nil or type(BiceData.Puppets.Focus) ~= 'function' then
		return 0
	end
	local ok, index = pcall(BiceData.Puppets.Focus, tag)
	return ok and tonumber(index) or 0
end

-- The country's figures by section and label, as the Country Modifiers page lists them: rows of { label, value, raw }.
function Bice.CountryInfo()
	local answer = Bice.Ask('CountryInfo', 'Collect')
	if answer == nil then
		return nil
	end
	local sections = {}
	for _, section in ipairs(answer.sections or {}) do
		local rows = {}
		for _, row in ipairs(section.rows or {}) do
			rows[#rows + 1] = { label = tostring(row.label), value = tostring(row.value), raw = tonumber(row.raw) or 0 }
		end
		sections[tostring(section.name)] = rows
	end
	return sections
end

-- A row of a section by its label, or nil.
function Bice.Row(sections, section, label)
	for _, row in ipairs((sections or {})[section] or {}) do
		if row.label == label then
			return row
		end
	end
	return nil
end

-- The national focus as it stands: every focus with its days and tier, the active one's index, the tiers' days.
function Bice.Focus()
	local answer = Bice.Ask('NatFocus', 'Collect')
	if answer == nil then
		return nil
	end
	local rows = {}
	for _, row in ipairs(answer.rows or {}) do
		rows[#rows + 1] = {
			index = tonumber(row.index) or 0,
			key = tostring(row.key),
			name = tostring(row.name),
			days = math.floor(tonumber(row.days) or 0),
			tier = tonumber(row.tier) or 0,
			next = tonumber(row.nextTier) or 0,
			active = row.active == true,
		}
	end
	local tiers = {}
	if BiceData ~= nil and BiceData.NatFocus ~= nil and type(BiceData.NatFocus.Tiers) == 'function' then
		local ok, list = pcall(BiceData.NatFocus.Tiers)
		if ok and type(list) == 'table' then
			for _, days in ipairs(list) do
				tiers[#tiers + 1] = days
			end
		end
	end
	return { active = tonumber(answer.active) or 0, rows = rows, tiers = tiers }
end

-- The mod's words for a key, its $NAME$s filled from a table and its $BR$s made line breaks.
function Bice.Words(key, values)
	local text = OpenHOI3.Localise(key)
	for name, value in pairs(values or {}) do
		text = string.gsub(text, '%$' .. name .. '%$', (string.gsub(tostring(value), '%%', '%%%%')))
	end
	return (string.gsub(text, '%$BR%$', '\n'))
end

-- A figure with so many decimals, one of them where not said; and with its sign.
function Bice.Figure(value, decimals)
	return string.format('%.' .. (decimals or 1) .. 'f', value)
end

function Bice.Signed(value)
	return (value >= 0 and '+' or '') .. Bice.Figure(value)
end

-- A large figure shortened: 16827.5 as 16.8K.
function Bice.Short(value)
	local size = math.abs(value)
	if size >= 10000 then
		return Bice.Figure(value / 1000) .. 'K'
	end
	return Bice.Figure(value, size >= 1000 and 0 or 1)
end

local ROMAN = { [0] = '0', 'I', 'II', 'III', 'IV', 'V' }

function Bice.Roman(tier)
	return ROMAN[tier] or tostring(tier)
end

-- The focuses in the order every page lists them.
Bice.FocusOrder = { 'ground_forces', 'air_force', 'navy', 'economy', 'science', 'health_and_education', 'natural_resources' }

-- A figure the mod's data has written, with its sign and no noughts at its end: "10.00%" as "+10%".
function Bice.Gain(text)
	local number, unit = string.match(tostring(text), '^%s*(%-?%d+%.?%d*)(.*)$')
	if number == nil then
		return tostring(text)
	end
	if string.find(number, '.', 1, true) ~= nil then
		number = string.gsub(string.gsub(number, '0+$', ''), '%.$', '')
	end
	return ((tonumber(number) or 0) > 0 and '+' or '') .. number .. unit
end

-- The effects that are better the lower they are; of every other, more is better.
local LESS_IS_BETTER = { 'build_speed$', '_consumption$', 'consumer_goods_demand$', 'dissent', 'revolt_risk', '^threat_impact$', 'reserves_penalty', 'recruitment_time$', '_cost$' }

-- Whether an effect of a modifier is to the country's good (1), its harm (-1), or neither (0), by the modifier's own key.
function Bice.Worth(key, value)
	local number = tonumber((string.match(tostring(value), '%-?%d+%.?%d*')))
	if number == nil or number == 0 then
		return 0
	end
	for _, pattern in ipairs(LESS_IS_BETTER) do
		if string.find(tostring(key), pattern) ~= nil then
			return number < 0 and 1 or -1
		end
	end
	return number > 0 and 1 or -1
end

-- What a focus gives at a tier: rows of { label, value, worth }, the figure with its sign. Nothing where the mod's data is not there.
function Bice.FocusGives(key, tier)
	if BiceData == nil or BiceData.NatFocus == nil or type(BiceData.NatFocus.EffectsAt) ~= 'function' then
		return {}
	end
	local ok, effects = pcall(BiceData.NatFocus.EffectsAt, key, tier)
	local rows = {}
	for _, effect in ipairs(ok and type(effects) == 'table' and effects or {}) do
		rows[#rows + 1] = { label = tostring(effect.label), value = Bice.Gain(effect.value), worth = Bice.Worth(effect.key, effect.value) }
	end
	return rows
end

-- A list of rows that have a key, put in the focuses' order.
function Bice.InFocusOrder(rows)
	local byKey, sorted = {}, {}
	for _, row in ipairs(rows) do
		byKey[row.key] = row
	end
	for _, key in ipairs(Bice.FocusOrder) do
		sorted[#sorted + 1] = byKey[key]
	end
	return sorted
end

-- A country's flag as the game's files have it.
function Bice.Flag(tag)
	return 'gfx/flags/' .. tag .. '.tga'
end

function Bice.Resource(key)
	return 'gfx/mapitems/strategic_resources/strategic_resource_' .. key .. '.dds'
end

-- The debt of IC days: what is left, the base IC, the share paid off with (20 to 90) and the IC days a day.
function Bice.ICDays()
	local answer = Bice.Ask('ICDays', 'Collect')
	if answer == nil then
		return nil
	end
	return {
		left = tonumber(answer.ic_days_left) or 0,
		base = tonumber(answer.base_ic) or 0,
		investment = tonumber(answer.investment) or 0,
		daily = tonumber(answer.daily_reduction) or 0,
		least = 20,
		most = 90,
	}
end

return Bice
