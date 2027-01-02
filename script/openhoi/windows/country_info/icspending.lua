-- The switch in the production screen's IC Spending: Manual or Auto, and the key to the settings of Auto. What it shows and does is
-- script/openhoi/icspending.lua's, its look interface/openhoi/ui/automatons.ui's (OpenHOI3's docs/mechanics/uilanguage.md, section 17.1).

local Ic = require('openhoi/icspending')

return {
	title = 'OPENHOI_PROD_INDUSTRY',
	window = 'openhoi_blackice_ic_switch',
	host = 'production',
	dock = 'IcSpending',
	Collect = Ic.Switch,
	Act = Ic.Act,
}
