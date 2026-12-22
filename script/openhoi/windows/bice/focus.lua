-- The politics screen's National Focus: the seven focuses as tiles, the one active lit, the days each has built up, its
-- tiers and what each gives - and a press of a tile setting it. Its window is declared in interface/openhoi/ui/bice.ui and
-- placed by the politics screen's (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1).

local Bice = require('openhoi/bicescenes')

-- What each focus gives at each tier, read once from the mod's modifiers: key -> { tier -> { "label value", ... } }.
local effects = nil

local function readEffects()
	if effects ~= nil then
		return effects
	end
	local answer = Bice.Ask('NatFocus', 'Effects')
	if answer == nil then
		return {}
	end
	effects = {}
	for _, row in ipairs(answer.rows or {}) do
		local key = tostring(row.key)
		effects[key] = effects[key] or { {}, {}, {} }
		local tier = tonumber(row.tier) or 1
		if tier >= 1 and tier <= 3 then
			local lines = effects[key][tier]
			lines[#lines + 1] = { label = tostring(row.label), value = tostring(row.value) }
		end
	end
	return effects
end

-- What a tile says under the pointer: where the focus stands, what each tier gives, and what switching to it does.
local function tip(row, gives, active, tiers)
	local lines = { row.name, Bice.Words('OPENHOI_BICE_TIER') .. ' ' .. Bice.Roman(row.tier) .. '  -  ' .. row.days .. ' ' .. Bice.Words('OPENHOI_BICE_DAYS') }
	if row.next > 0 then
		lines[#lines + 1] = Bice.Words('OPENHOI_BICE_NEXT_TIER', { DAYS = row.next - row.days })
	else
		lines[#lines + 1] = Bice.Words('OPENHOI_BICE_TOP_TIER')
	end
	for tier, given in ipairs(gives) do
		if #given > 0 then
			lines[#lines + 1] = ''
			lines[#lines + 1] = (tier <= row.tier and '\167G' or '\167Y') .. Bice.Words('OPENHOI_BICE_TIER') .. ' ' .. Bice.Roman(tier) .. '\167W'
			for _, effect in ipairs(given) do
				lines[#lines + 1] = '  ' .. effect.label .. ' ' .. effect.value
			end
		end
	end
	if not row.active then
		lines[#lines + 1] = ''
		if active ~= nil then
			lines[#lines + 1] = Bice.Words('OPENHOI_BICE_SWITCH_FROM', { NAME = active.name, TIER = Bice.Roman(active.tier), DAYS = active.days })
			if active.tier > 0 and tiers[active.tier] ~= nil then
				local fall = active.days - tiers[active.tier] + 1
				if active.tier > 1 then
					lines[#lines + 1] = Bice.Words('OPENHOI_BICE_FALLS_TO', { TIER = Bice.Roman(active.tier - 1), N = fall })
				else
					lines[#lines + 1] = Bice.Words('OPENHOI_BICE_LOSES_ALL', { N = fall })
				end
			end
		end
		lines[#lines + 1] = Bice.Words('OPENHOI_BICE_STARTS_FROM', { DAYS = row.days, TIER = Bice.Roman(row.tier) })
		lines[#lines + 1] = Bice.Words('OPENHOI_BICE_SET_FOCUS')
	end
	return table.concat(lines, '\n')
end

return {
	title = 'OPENHOI_BICE_FOCUS',
	window = 'openhoi_bice_focus',
	host = 'politics',
	dock = 'BiceFocus',
	Collect = function(player)
		local focus = Bice.Focus()
		if focus == nil then
			return { missing = true }
		end
		local all = readEffects()
		local days = Bice.Words('OPENHOI_BICE_DAYS')
		local active = nil
		for _, row in ipairs(focus.rows) do
			if row.active then
				active = row
			end
		end
		local most = focus.tiers[#focus.tiers] or 720
		local rows = {}
		for _, row in ipairs(Bice.InFocusOrder(focus.rows)) do
			rows[#rows + 1] = {
				index = row.index, key = row.key, name = row.name, active = row.active, tiered = row.tier > 0,
				pips = { row.tier > 0, row.tier > 1, row.tier > 2 },
				progress = row.next > 0 and (row.days .. ' / ' .. row.next .. ' ' .. days) or Bice.Words('OPENHOI_BICE_TOP_TIER'),
				share = math.min(1, row.days / most),
				tip = tip(row, all[row.key] or {}, active, focus.tiers),
			}
		end
		local note = active ~= nil and (Bice.Words('OPENHOI_BICE_TIER') .. ' ' .. Bice.Roman(active.tier) .. '  ' .. active.days .. ' ' .. days) or ''
		return { rows = rows, note = note, any = active ~= nil }
	end,
	Act = function(action, value, player)
		if action == 'focus' then
			Bice.Ask('NatFocus', 'Set', tonumber(value) or 0)
		end
	end,
}
