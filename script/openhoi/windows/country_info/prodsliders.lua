-- The settings of the automatic IC spending: which of three ways, and the rules of the player's own. A key of the production screen's
-- IC Spending opens it. What it shows and does is script/openhoi/icspending.lua's, its look interface/openhoi/ui/automatons.ui's
-- (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1).

-- An older OpenHOI3, which has no level of the sliders to ask for, keeps the form it can draw.
if OpenHOI3.SliderAutomation == nil then
	return require('openhoi/prodslidersform')
end

local Ic = require('openhoi/icspending')

return {
	title = 'OPENHOI_IC_AUTOMATIC',
	window = 'openhoi_blackice_ic_spending',
	host = 'production',
	Collect = Ic.Settings,
	Act = Ic.Act,
}
