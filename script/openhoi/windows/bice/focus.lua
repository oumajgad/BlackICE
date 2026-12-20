-- The politics screen's National Focus: the seven focuses as tiles, the one active lit, the days each has built up, its
-- tiers and what each gives - and a press of a tile setting it. Drawn by interface/openhoi/scenes/bice_focus.tscn in
-- the politics screen's scene, at its node BiceFocus (OpenHOI3's docs/mechanics/nativepages.md, section 7).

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
		for _, row in ipairs(focus.rows) do
			row.effects = all[row.key] or { {}, {}, {} }
		end
		return focus
	end,
	Act = function(action, value, player)
		if action == 'focus' then
			Bice.Ask('NatFocus', 'Set', tonumber(value) or 0)
		end
	end,
}
