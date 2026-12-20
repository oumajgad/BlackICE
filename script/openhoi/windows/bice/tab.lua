-- The BICE tab on the tab row, after the country screens' tabs: it opens and shuts the BlackICE page
-- (script/openhoi/windows/bice/window.lua). Drawn by interface/openhoi/scenes/bice_tab.tscn in the top bar's scene, at
-- its node BiceTab (OpenHOI3's docs/mechanics/nativepages.md, section 7). It gathers nothing: the scene asks whether
-- the page is up.

return {
	title = 'OPENHOI_BICE_TAB',
	window = 'openhoi_bice_tab',
	host = 'hud',
	dock = 'BiceTab',
	Collect = function(player)
		return {}
	end,
}
