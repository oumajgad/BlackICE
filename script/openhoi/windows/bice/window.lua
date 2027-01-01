-- The BlackICE screen, opened from the BICE tab after the country screens' tabs: the strategic resources and their sales, the resource
-- conversion, the strategic trades and the market, the puppets' production focus, and the mod's help. Its window is declared in
-- interface/openhoi/ui/bice.ui, which reads what Collect answers as `data` (OpenHOI3's docs/mechanics/uilanguage.md, sections 13.3
-- and 17.1). Every change is the mod's own data function, the same the Insert key's pages call.

local Bice = require('openhoi/bicescenes')

-- ---- the help ------------------------------------------------------------------------------------------------------------

-- The national focuses: what each does, a line an effect, with its figure at each of the three tiers.
local function focusHelp()
	local focus = Bice.Focus()
	if focus == nil or #focus.tiers == 0 then
		return nil
	end
	local shown = { rows = {}, tiers = {} }
	for tier, days in ipairs(focus.tiers) do
		shown.tiers[tier] = { days = days .. ' ' .. Bice.Words('OPENHOI_BICE_DAYS'),
			tip = Bice.Words('OPENHOI_BICE_TIER_TIP', { TIER = Bice.Roman(tier), DAYS = days }) }
	end
	for _, row in ipairs(Bice.InFocusOrder(focus.rows)) do
		local lines, byLabel = {}, {}
		for tier = 1, #focus.tiers do
			for _, effect in ipairs(Bice.FocusGives(row.key, tier)) do
				local line = byLabel[effect.label]
				if line == nil then
					line = { label = effect.label, tiers = {} }
					for i = 1, #focus.tiers do
						line.tiers[i] = { value = '' }
					end
					byLabel[effect.label] = line
					lines[#lines + 1] = line
				end
				line.tiers[tier] = { value = effect.value, good = effect.worth > 0, bad = effect.worth < 0 }
			end
		end
		table.sort(lines, function(a, b) return a.label < b.label end)
		if #lines == 0 then
			return nil                                     -- the mod's modifiers are not read yet
		end
		shown.rows[#shown.rows + 1] = { key = row.key, name = row.name, lines = lines }
	end
	return shown
end

local function trimmed(text)
	return (string.gsub(tostring(text or ''), '^%s*(.-)%s*$', '%1'))
end

-- A name with each of its words begun by a capital, the small ones left: the mod's help writes some so and some not.
local SMALL = { ['and'] = true, ['of'] = true, ['the'] = true, ['only'] = true }

local function named(text)
	local first = true
	return (string.gsub(trimmed(text), '%a[%w\']*', function(word)
		local small = SMALL[word] and not first
		first = false
		return small and word or string.upper(string.sub(word, 1, 1)) .. string.sub(word, 2)
	end))
end

-- The buildings the mod's help (BiceData.Help) calls otherwise than the counters of the ministers' work do (BiceData.MinisterBuildings),
-- which Politics shows: by one name on both pages, Politics'.
local BUILDINGS = {
	['Smallarms Factory'] = 'Small Arms Factory', ['Rail Terminous'] = 'Railway Terminus', ['Manufacturing Plant'] = 'Manufacturing (Supply)',
	['Research Lab'] = 'Research Centers', ['Training Base'] = 'Training Centers', ['Resource buildings'] = 'Resource Mines',
}

-- The focus a card's second line names, by the national focuses' keys: said by the name it has on every page.
local FOCUSES = {
	{ 'Army', 'ground_forces' }, { 'Air', 'air_force' }, { 'Navy', 'navy' }, { 'Econom', 'economy' },
	{ 'Science', 'science' }, { 'Health', 'health_and_education' }, { 'Resource', 'natural_resources' },
}

local function focusOf(subtitle)
	for _, pair in ipairs(FOCUSES) do
		if string.find(tostring(subtitle), pair[1], 1, true) ~= nil then
			for _, row in ipairs((Bice.Focus() or {}).rows or {}) do
				if row.key == pair[2] then
					return Bice.Words('OPENHOI_BICE_FASTER_WITH', { NAME = row.name })
				end
			end
		end
	end
	return ''
end

-- The ministers' buildings: what is said of them, and a card for each building.
local function ministersHelp()
	local answer = Bice.Ask('Help', 'Section', 'ministers')
	if answer == nil or Bice.Focus() == nil then
		return nil
	end
	local shown = { words = {}, cards = {} }
	for _, entry in ipairs(answer.entries or {}) do
		if entry.kind == 'card' then
			local lines = {}
			for _, line in ipairs(entry.lines or {}) do
				local times, minister = string.match(tostring(line), '^(%dx) (.*)$')
				lines[#lines + 1] = { times = times or '', minister = named(minister or line), more = times ~= nil and times ~= '1x' }
			end
			local title = tostring(entry.title or '')
			shown.cards[#shown.cards + 1] = { title = BUILDINGS[title] or named(title), focus = focusOf(entry.subtitle), lines = lines }
		else
			for line in string.gmatch(tostring(entry.text or '') .. '\n', '(.-)\n') do
				line = trimmed(line)
				if line ~= '' then
					shown.words[#shown.words + 1] = line
				end
			end
		end
	end
	return shown
end

-- The notes, in two columns that hold about as much. Their text is the mod's own help (BiceData.Help, section misc) put right and laid
-- out for reading, OPENHOI_BICE_NOTES: a line begun '# ' heads a part, '- ' is an item of a list, '! ' a remark, any other a paragraph.
local function notesHelp()
	local blocks, all = {}, 0
	local function add(line, size, list, more)
		if list ~= nil then
			blocks[#blocks + 1] = { texts = {}, items = {}, size = 0, [list] = line }
		end
		local block = blocks[#blocks]
		if more ~= nil and block ~= nil then
			block[more][#block[more] + 1] = line
		end
		if block ~= nil then
			block.size, all = block.size + size, all + size
		end
	end
	for line in string.gmatch(string.gsub(Bice.Words('OPENHOI_BICE_NOTES'), '\\n', '\n') .. '\n', '(.-)\n') do
		local kind, words = string.match(line, '^([#!%-]) (.*)$')
		if kind == '#' then
			add(words, 2.2, 'title')
		elseif kind == '!' then
			add(words, 1.4, 'remark')
		elseif kind == '-' then
			add(words, 0.55, nil, 'items')
		elseif line ~= '' then
			add(line, 0.4 + math.ceil(#line / 85), nil, 'texts')
		end
	end
	local columns, filled = { { blocks = {} }, { blocks = {} } }, 0
	for i, block in ipairs(blocks) do
		-- In the first column while the most of it falls in the first half.
		local at = i > 1 and filled + block.size / 2 > all / 2 and 2 or 1
		columns[at].blocks[#columns[at].blocks + 1] = block
		filled = filled + block.size
	end
	return columns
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

-- A purchase or a sale about to end is said so.
local SOON = 30

-- The resources' names by their keys, as the resources were last gathered.
local names = {}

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
		names[key] = tostring(row.name)
		shown.short = shown.short or (known and balance < 0)
		rows[#rows + 1] = { key = key, name = names[key], icon = Bice.Resource(key),
			balance = known and ((balance > 0 and '+' or '') .. Bice.Figure(balance, 0)) or '-',
			more = known and balance > 0, less = known and balance < 0, unknown = not known,
			sell = tostring(tonumber(row.sell) or 0), buy = tostring(tonumber(row.buy) or 0), selling = row.selling == true,
			turned = key .. ':' .. (row.selling == true and '0' or '1') }
	end
	if market == nil and rows[1] ~= nil then
		market = rows[1].key
	end
	for _, row in ipairs(rows) do
		row.on_market = row.key == market
		row.market_tip = Bice.Words('OPENHOI_BICE_GOOD_TIP', { NAME = row.name }) .. '\n' .. Bice.Words('OPENHOI_BICE_GOOD_TIP_BALANCE', { BALANCE = row.balance })
	end
	shown.resources = rows
	-- The same in two columns, for a page that is wide and low.
	local deep = math.ceil(#rows / 2)
	shown.halves = { { rows = {} }, { rows = {} } }
	for i, row in ipairs(rows) do
		local half = shown.halves[i <= deep and 1 or 2].rows
		half[#half + 1] = row
	end
end

local function trades(shown)
	local answer = Bice.Trades()
	if answer == nil then
		return
	end
	local rows = {}
	for _, kind in ipairs({ 'buys', 'sales' }) do
		for _, trade in ipairs(answer[kind] or {}) do
			local buying = kind == 'buys'
			local other = tostring((buying and trade.seller or trade.buyer) or '')
			local days = math.floor(tonumber(trade.expires_in) or 0)
			local resource = tostring(trade.resource or '')
			-- What the BICE tab warns of: a purchase that ends within the month.
			local ending = buying and days >= 0 and days <= SOON
			shown.ending = shown.ending or ending
			rows[#rows + 1] = { place = #rows, id = #rows, icon = Bice.Resource(resource), what = names[resource] or resource,
				way = buying and 'OPENHOI_BICE_BOUGHT_FROM' or 'OPENHOI_BICE_SOLD_TO', ending = ending, flag = Bice.Flag(other),
				who = OpenHOI3.Localise(other), days = days .. ' ' .. Bice.Words('OPENHOI_BICE_DAYS'), ends = days, soon = days < SOON }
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
		shown.market_key = market
		local offered = Bice.Ask('Trades', 'Market', market)
		-- Whom we can buy from: not ourselves, whom the mod's market lists too. What it says of us there is what our buildings make less
		-- what our industry needs (<good>_building_balance), reckoned a day before the balance shown beside the goods (<good>_ActualBalance:
		-- the same with our trades), so that on a game's first day the one said 3 and the other 0.
		local own = tostring(BiceData ~= nil and BiceData.Players ~= nil and BiceData.Players.CurrentTag() or '')
		local sellers = {}
		for _, row in ipairs((offered or {}).rows or {}) do
			local tag = tostring(row.tag)
			local spare = tonumber(row.available) or 0
			if tag ~= own then
				sellers[#sellers + 1] = { tag = tag, flag = Bice.Flag(tag), who = OpenHOI3.Localise(tag), spare = Bice.Figure(spare, 0), some = spare > 0, levels = spare, place = #sellers }
			end
		end
		-- Who has the most first.
		table.sort(sellers, function(a, b)
			if a.levels ~= b.levels then
				return a.levels > b.levels
			end
			return a.place < b.place
		end)
		shown.market = sellers
	end
end

-- What a puppet may be told to make, in the order shown: none, the forces, the materials; each by the name the mod's data has for it.
local CHOICES = { 'None', 'Army', 'Air', 'Navy', 'Energy', 'Metal', 'Rares', 'Oil' }

local function puppets(shown)
	local answer = Bice.Ask('Puppets', 'Collect')
	if answer == nil then
		return
	end
	-- The mod keeps a focus by its place in its own list.
	local places = {}
	for i, name in ipairs(answer.focus_names or {}) do
		places[tostring(name)] = i
	end
	local rows = {}
	for _, entry in ipairs(answer.puppets or {}) do
		local tag = tostring(entry.tag)
		local index = Bice.PuppetFocus(tag)
		local set = index >= 1 and index <= #(answer.focus_names or {})      -- never told anything: none
		local choices = {}
		for _, name in ipairs(CHOICES) do
			if places[name] ~= nil then
				choices[#choices + 1] = { name = Bice.Words('OPENHOI_BICE_MAKES_' .. string.upper(name)), tip = Bice.Words('OPENHOI_BICE_MAKES_' .. string.upper(name) .. '_TIP'),
					on = index == places[name] or (name == 'None' and not set), value = tag .. ':' .. places[name] }
			end
		end
		rows[#rows + 1] = { tag = tag, flag = Bice.Flag(tag), who = OpenHOI3.Localise(tag), choices = choices }
	end
	shown.puppets = rows
	shown.decision = answer.decision_enabled == true
	shown.decision_turned = answer.decision_enabled == true and '0' or '1'
end

-- ---- the conversion --------------------------------------------------------------------------------------------------------

-- The conversion's figures as the player has stepped or typed them, by what is converted, until Apply gives them to the mod.
local edits = {}

-- Their words are those of the Insert key's page (windows.csv): what a figure is of, and what it does. The cap is what we may convert today.
local CONVERSIONS = {
	{ which = 'energy', setting = 'energy_conversion', cap = 'energy_cap', title = 'OPENHOI_BICE_ENERGY', words = 'OPENHOI_WIN_CONV_ENERGY_' },
	{ which = 'crude_oil', setting = 'crude_oil_conversion', cap = 'crude_cap', title = 'OPENHOI_BICE_CRUDE', words = 'OPENHOI_WIN_CONV_CRUDE_' },
}

local FIELDS = {
	{ key = 'per_day', word = 'PER_DAY', step = 1 },
	{ key = 'keep', word = 'KEEP', label = 'OPENHOI_WIN_CONV_KEEP', step = 100 },
	{ key = 'target', word = 'TARGET', step = 100 },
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

-- The most we may convert today, 0 where nothing converts yet; and the whole of what is known of it.
local function mostOf(which, player)
	local settings = OpenHOI3.Conversion ~= nil and OpenHOI3.Conversion(player) or nil
	for _, conversion in ipairs(CONVERSIONS) do
		if conversion.which == which and type(settings) == 'table' then
			return tonumber(settings[conversion.cap]) or 0, settings
		end
	end
	return 0, {}
end

-- The most that may be typed as so much a day, as the card writes it; any where nothing converts yet, and of the other figures.
local function mostTyped(which, field, player)
	local most = field == 'per_day' and mostOf(which, player) or 0
	return most > 0 and math.floor(most + 0.5) or nil
end

-- What the card says of that: how much, and why; that energy cannot be turned into oil yet; that more was asked for than may be.
local function limitOf(which, now, player)
	local most, settings = mostOf(which, player)
	local rate = tonumber(settings.oil_rate) or 0
	if which == 'energy' and rate <= 0 then
		return { note = Bice.Words('OPENHOI_WIN_CONV_ENERGY_SHUT_TITLE'), warns = true,
			tip = Bice.Words('OPENHOI_WIN_CONV_ENERGY_SHUT', { RATE = Bice.Figure(rate, 2) }) .. ' ' .. Bice.Words('OPENHOI_WIN_CONV_ENERGY_SHUT_HOW') }
	end
	-- As the figures are written, whole: 38 of the 37.6 we may is no more than what stands here.
	local over = now.own and most > 0 and now.per_day > math.floor(most + 0.5)
	return { note = Bice.Words(over and 'OPENHOI_BICE_CONV_OVER' or 'OPENHOI_BICE_CONV_MOST', { CAP = Bice.Figure(most, 0) }), warns = over,
		tip = which == 'energy' and Bice.Words('OPENHOI_WIN_CONV_ENERGY_TODAY', { CAP = Bice.Figure(most, 2), RATE = Bice.Figure(rate, 2), FLOOR = Bice.Figure(tonumber(settings.energy_floor) or 0, 0) })
			or Bice.Words('OPENHOI_WIN_CONV_CRUDE_TODAY', { CAP = Bice.Figure(most, 0) }) }
end

local function conversions(shown, player)
	local rows = {}
	for _, conversion in ipairs(CONVERSIONS) do
		local now = conversionOf(conversion.which, player)
		if now ~= nil then
			local limit = limitOf(conversion.which, now, player)
			local fields = {}
			for i, field in ipairs(FIELDS) do
				fields[i] = { on = now.own, label = field.label or conversion.words .. field.word, tip = Bice.Words(conversion.words .. field.word .. '_TIP'), figure = Bice.Figure(now[field.key], 0),
					less = conversion.which .. ':' .. field.key .. ':-' .. field.step, more = conversion.which .. ':' .. field.key .. ':' .. field.step,
					which = conversion.which, typed = conversion.which .. ':' .. field.key .. ':', most = mostTyped(conversion.which, field.key, player) }
			end
			rows[#rows + 1] = { which = conversion.which, title = conversion.title, own = now.own, own_tip = Bice.Words(conversion.words .. 'OWN_TIP'), fields = fields, changed = edits[conversion.which] ~= nil,
				limit = limit.note, limit_tip = limit.tip, limit_warns = limit.warns }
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
		elseif action == 'type' then
			-- "which:field:figure".
			local which, field, figure = string.match(value, '^(%a[%a_]*):(%a[%a_]*):(%d+)$')
			local now = which ~= nil and conversionOf(which, player) or nil
			if now ~= nil and now.own and type(now[field]) == 'number' then
				now[field] = tonumber(figure)
				edits[which] = now
				OpenHOI3.Refresh()
			end
		elseif action == 'conversion' then
			local now = edits[value]
			if now ~= nil then
				-- More a day than we may convert today is brought down to that; where nothing converts yet the figure is kept for later.
				local most = mostOf(value, player)
				if most > 0 and now.per_day > most then
					now.per_day = most
				end
				OpenHOI3.SetConversion(player, value, now.own, now.per_day, now.keep, now.target)
				edits[value] = nil
			end
		end
	end,
}
