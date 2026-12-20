-- The BICE tab on the tab row, after the country screens' tabs: it opens and shuts the BICE screen
-- (script/openhoi/windows/bice/window.lua) as their tabs do theirs. Drawn by interface/openhoi/scenes/bice_tab.tscn in the top bar's scene, at
-- its node BiceTab (OpenHOI3's docs/mechanics/nativepages.md, section 7). It gathers nothing: the scene asks whether
-- the screen is open.

return {
	title = 'OPENHOI_BICE_TAB',
	window = 'openhoi_bice_tab',
	host = 'hud',
	dock = 'BiceTab',
	Collect = function(player)
		return {}
	end,
}
