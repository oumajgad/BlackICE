-- The top bar's BlackICE readouts: the national focus with its tier, the war exhaustion, the debt of IC days, and the key
-- that opens the tutorial. Its window is declared in interface/openhoi/ui/bice.ui, which the bar's own declaration places
-- (OpenHOI3's docs/mechanics/uilanguage.md, section 13.3): what is written there is what this answers, words and all. The
-- Insert key's pages show the same, as they did.

local Bice = require('openhoi/bicescenes')

-- What the focus's readout says under the pointer: its name, its tier and days, and what the next tier asks.
local function FocusTip(row)
	local lines = {
		row.name,
		Bice.Words('OPENHOI_BICE_TIER') .. ' ' .. Bice.Roman(row.tier) .. '  -  ' .. row.days .. ' ' .. Bice.Words('OPENHOI_BICE_DAYS'),
	}
	if row.next > 0 then
		lines[#lines + 1] = Bice.Words('OPENHOI_BICE_NEXT_TIER', { DAYS = row.next - row.days })
	else
		lines[#lines + 1] = Bice.Words('OPENHOI_BICE_TOP_TIER')
	end
	return table.concat(lines, '\n')
end

return {
	title = 'OPENHOI_BICE_HUD',
	window = 'openhoi_bice_hud',
	host = 'hud',
	dock = 'BiceHud',
	Collect = function(player)
		local shown = { focus_tip = Bice.Words('OPENHOI_BICE_NO_FOCUS') }
		local focus = Bice.Focus()
		if focus ~= nil then
			for _, row in ipairs(focus.rows) do
				if row.active then
					shown.focus = { key = row.key, figure = row.days .. 'D', tiered = row.tier > 0,
						pips = { row.tier >= 1, row.tier >= 2, row.tier >= 3 } }
					shown.focus_tip = FocusTip(row)
				end
			end
		end
		local info = Bice.CountryInfo()
		local now = Bice.Row(info, 'War exhaustion', 'Current')
		local monthly = Bice.Row(info, 'War exhaustion', 'Monthly')
		local tired, more = now ~= nil and now.raw or 0, monthly ~= nil and monthly.raw or 0
		shown.war = { figure = Bice.Short(tired), some = tired > 0, rising = more > 0,
			tip = Bice.Words('OPENHOI_BICE_WAR_TIP', { NOW = Bice.Figure(tired), MONTH = Bice.Signed(more) }) }
		local days = Bice.ICDays()
		if days ~= nil and days.left > 0 then
			shown.icdays = { figure = Bice.Short(days.left), tip = Bice.Words('OPENHOI_BICE_ICDAYS_TIP',
				{ LEFT = Bice.Figure(days.left, 0), DAILY = Bice.Figure(days.daily, 0), SHARE = math.floor(days.investment) }) }
		end
		return shown
	end,
}
