-- The BlackICE screen, opened from the BICE tab after the country screens' tabs: the strategic resources and their sales, the resource
-- conversion, the strategic trades and the market, the puppets' production focus, and the mod's help. Its window is declared in
-- interface/openhoi/ui/bice.ui, which reads what Collect answers as `data` (OpenHOI3's docs/mechanics/uilanguage.md, sections 13.3
-- and 17.1). Every change is the mod's own data function, the same the Insert key's pages call.

local Bice = require('openhoi/bicescenes')

-- ---- the help ------------------------------------------------------------------------------------------------------------

-- The national focus table: each focus with what its three tiers give.
local function focusHelp()
	local effects = Bice.Ask('NatFocus', 'Effects')
	if effects == nil then
		return nil
	end
	local rows, byKey = {}, {}
	for _, row in ipairs(effects.rows or {}) do
		local key = tostring(row.key)
		if byKey[key] == nil then
			byKey[key] = { key = key, name = tostring(row.name), tiers = { { lines = {} }, { lines = {} }, { lines = {} } } }
			rows[#rows + 1] = byKey[key]
		end
		local tier = byKey[key].tiers[tonumber(row.tier) or 0]
		if tier ~= nil then
			tier.lines[#tier.lines + 1] = { label = tostring(row.label), value = tostring(row.value) }
		end
	end
	local tiers = {}
	for tier = 1, 3 do
		local label = (effects.tierLabels or {})[tier]
		tiers[tier] = Bice.Words('OPENHOI_BICE_TIER') .. ' ' .. Bice.Roman(tier) .. (label ~= nil and '  -  ' .. tostring(label) or '')
	end
	return { rows = Bice.InFocusOrder(rows), tiers = tiers }
end

local function trimmed(text)
	return (string.gsub(tostring(text or ''), '^%s*(.-)%s*$', '%1'))
end

-- The ministers' buildings: what is said of them, and a card for each building.
local function ministersHelp()
	local answer = Bice.Ask('Help', 'Section', 'ministers')
	if answer == nil then
		return nil
	end
	local shown = { words = {}, cards = {} }
	for _, entry in ipairs(answer.entries or {}) do
		if entry.kind == 'heading' then
			shown.words[#shown.words + 1] = { head = trimmed(entry.text) }
		elseif entry.kind == 'text' then
			shown.words[#shown.words + 1] = { text = trimmed(entry.text) }
		elseif entry.kind == 'card' then
			local lines = {}
			for _, line in ipairs(entry.lines or {}) do
				local times, minister = string.match(tostring(line), '^(%dx) (.*)$')
				lines[#lines + 1] = { times = times or '', minister = minister or tostring(line) }
			end
			shown.cards[#shown.cards + 1] = { title = tostring(entry.title or ''), subtitle = tostring(entry.subtitle or ''), lines = lines }
		end
	end
	return shown
end

-- The notes, by their headings; a heading with nothing under it is a remark of its own.
local function notesHelp()
	local answer = Bice.Ask('Help', 'Section', 'misc')
	if answer == nil then
		return nil
	end
	local blocks = {}
	local block = nil
	for _, entry in ipairs(answer.entries or {}) do
		if entry.kind == 'heading' then
			block = { title = trimmed(entry.text), texts = {}, items = {}, remark = true }
			blocks[#blocks + 1] = block
		elseif block ~= nil then
			local list = entry.kind == 'item' and block.items or block.texts
			list[#list + 1] = trimmed(entry.text)
			block.remark = false
		end
	end
	return blocks
end

-- Read once, each part as soon as the mod's data answers.
local help = {}

local function readHelp()
	help.focus = help.focus or focusHelp()
	help.ministers = help.ministers or ministersHelp()
	help.notes = help.notes or notesHelp()
	return help
end

-- ---- the resources, the trades, the puppets --------------------------------------------------------------------------------

-- The resource the market is shown for, chosen in the window.
local market = nil

local function resources(shown)
	local answer = Bice.Ask('StratResources', 'Collect')
	if answer == nil then
		return
	end
	local rows = {}
	for _, row in ipairs(answer.rows or {}) do
		local key, balance = tostring(row.key), tonumber(row.balance) or 0
		-- The mod's balance stands 1000 under nought until its monthly reckoning has run: nothing to show yet.
		local known = balance > -1000
		rows[#rows + 1] = { key = key, name = tostring(row.name), icon = Bice.Resource(key),
			balance = known and ((balance >= 0 and '+' or '') .. Bice.Figure(balance, 0)) or '-',
			more = known and balance > 0, less = known and balance < 0, unknown = not known,
			sell = tostring(tonumber(row.sell) or 0), buy = tostring(tonumber(row.buy) or 0), selling = row.selling == true,
			turned = key .. ':' .. (row.selling == true and '0' or '1') }
	end
	if market == nil and rows[1] ~= nil then
		market = rows[1].key
	end
	for _, row in ipairs(rows) do
		row.on_market = row.key == market
	end
	shown.resources = rows
end

-- A purchase or a sale about to end is said so.
local SOON = 30

local function trades(shown)
	local answer = Bice.Ask('Trades', 'Collect')
	if answer == nil then
		return
	end
	local rows = {}
	for _, kind in ipairs({ 'buys', 'sales' }) do
		for _, trade in ipairs(answer[kind] or {}) do
			local buying = kind == 'buys'
			local other = tostring((buying and trade.seller or trade.buyer) or '')
			local days = math.floor(tonumber(trade.expires_in) or 0)
			rows[#rows + 1] = { place = #rows, id = #rows, icon = Bice.Resource(tostring(trade.resource or '')), flag = Bice.Flag(other),
				who = OpenHOI3.Localise(other), buying = buying, days = days .. ' ' .. Bice.Words('OPENHOI_BICE_DAYS'), ends = days, soon = days < SOON }
		end
	end
	table.sort(rows, function(a, b)
		if a.ends ~= b.ends then
			return a.ends < b.ends
		end
		return a.place < b.place
	end)
	shown.trades = rows
	if market ~= nil then
		local offered = Bice.Ask('Trades', 'Market', market)
		local sellers = {}
		for _, row in ipairs((offered or {}).rows or {}) do
			local tag = tostring(row.tag)
			sellers[#sellers + 1] = { tag = tag, flag = Bice.Flag(tag), who = OpenHOI3.Localise(tag), spare = Bice.Figure(tonumber(row.available) or 0, 0) }
		end
		shown.market = sellers
	end
end

local function puppets(shown)
	local answer = Bice.Ask('Puppets', 'Collect')
	if answer == nil then
		return
	end
	local rows = {}
	for _, entry in ipairs(answer.puppets or {}) do
		local tag = tostring(entry.tag)
		local index = Bice.PuppetFocus(tag)
		local choices = {}
		for i, name in ipairs(answer.focus_names or {}) do
			choices[i] = { name = tostring(name), on = i == index, value = tag .. ':' .. i }
		end
		rows[#rows + 1] = { tag = tag, flag = Bice.Flag(tag), who = OpenHOI3.Localise(tag), choices = choices }
	end
	shown.puppets = rows
	shown.decision = answer.decision_enabled == true
	shown.decision_turned = answer.decision_enabled == true and '0' or '1'
end

-- ---- the conversion --------------------------------------------------------------------------------------------------------

-- The conversion's figures as the player has stepped them, by what is converted, until Apply gives them to the mod.
local edits = {}

local CONVERSIONS = {
	{ which = 'energy', setting = 'energy_conversion', title = 'OPENHOI_BICE_ENERGY' },
	{ which = 'crude_oil', setting = 'crude_oil_conversion', title = 'OPENHOI_BICE_CRUDE' },
}

local FIELDS = {
	{ key = 'per_day', label = 'OPENHOI_BICE_PER_DAY_LABEL', step = 1 },
	{ key = 'keep', label = 'OPENHOI_BICE_KEEP', step = 100 },
	{ key = 'target', label = 'OPENHOI_BICE_TARGET', step = 100 },
}

-- What is converted as it stands: the player's figures where some wait for Apply, else the mod's.
local function conversionOf(which, player)
	if edits[which] ~= nil then
		return edits[which]
	end
	if OpenHOI3.Conversion == nil then
		return nil
	end
	local settings = OpenHOI3.Conversion(player)
	for _, conversion in ipairs(CONVERSIONS) do
		if conversion.which == which and type(settings) == 'table' then
			local setting = settings[conversion.setting] or {}
			return { own = setting.own == true, per_day = tonumber(setting.per_day) or 0, keep = tonumber(setting.keep) or 0,
				target = tonumber(setting.target) or 0 }
		end
	end
	return nil
end

local function conversions(shown, player)
	local rows = {}
	for _, conversion in ipairs(CONVERSIONS) do
		local now = conversionOf(conversion.which, player)
		if now ~= nil then
			local fields = {}
			for i, field in ipairs(FIELDS) do
				fields[i] = { on = now.own, label = field.label, figure = Bice.Figure(now[field.key], 0),
					less = conversion.which .. ':' .. field.key .. ':-' .. field.step, more = conversion.which .. ':' .. field.key .. ':' .. field.step }
			end
			rows[#rows + 1] = { which = conversion.which, title = conversion.title, own = now.own, fields = fields, changed = edits[conversion.which] ~= nil }
		end
	end
	shown.conversions = rows
end

-- ---- the page --------------------------------------------------------------------------------------------------------------

return {
	title = 'OPENHOI_BICE_WINDOW',
	window = 'openhoi_bice_window',
	-- A screen of its own among the country screens, after the six (OpenHOI3's nativepages.md, section 8): made,
	-- opened, shut and layered as they are; the BICE tab opens it.
	screen = 'bice',
	-- Its key, as F1 to F6 are the six's.
	shortcut = 'F9',
	Collect = function(player)
		local shown = {}
		resources(shown)
		trades(shown)
		puppets(shown)
		conversions(shown, player)
		shown.help = readHelp()
		shown.gathered = true
		return shown
	end,
	Act = function(action, value, player)
		-- What the window hands is a word; nothing, or anything else, is taken as an empty one, which no action matches.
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
				OpenHOI3.Refresh()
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
		elseif action == 'own' then
			local now = conversionOf(value, player)
			if now ~= nil then
				now.own = not now.own
				edits[value] = now
				OpenHOI3.Refresh()
			end
		elseif action == 'step' then
			-- "which:field:by".
			local which, field, by = string.match(value, '^(%a[%a_]*):(%a[%a_]*):(%-?%d+)$')
			local now = which ~= nil and conversionOf(which, player) or nil
			if now ~= nil and now.own and type(now[field]) == 'number' then
				now[field] = math.max(0, now[field] + tonumber(by))
				edits[which] = now
				OpenHOI3.Refresh()
			end
		elseif action == 'conversion' then
			local now = edits[value]
			if now ~= nil then
				OpenHOI3.SetConversion(player, value, now.own, now.per_day, now.keep, now.target)
				edits[value] = nil
			end
		end
	end,
}
