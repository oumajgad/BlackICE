# BlackICE dev

In development: not released yet, and not yet given its version's number. How this file is laid out, and how a
line is added to it, is in [README.md](README.md).

## [dev] - Unreleased

### Added

#### General

- OpenHOI3: "Observer game" in the lobby starts a game nobody plays, with the difficulty of each AI chosen first
- South Africa's parliament votes on the war when Britain goes to war with Germany. If Hertzog's neutrality motion wins, South Africa leaves the Allies, Britain gets no South African units, and Smuts can bring the country into the war later if the Axis reaches Commonwealth Africa or Japan reaches the Indian Ocean
- OpenHOI3: a convoy map mode, opened with a right click on the naval map mode button: draw manual convoys from harbour to harbour, and remove them with a click. The automatic convoys never end, move or replace them
- OpenHOI3: mark seas your convoys should avoid or never enter, in the convoy map mode
- OpenHOI3: a convoy that does not sail says why, in its window and its tooltip

#### Units and combat balance

- New leader trait Artillery Specialist: OpenHOI3 gives divisions with artillery more combined arms bonus, and it is earned in combined arms battles with medium or heavy artillery
- OpenHOI3: the division designer shows the next division's name, and its Edit button sets up names of your own such as "#. Sturm-Division"

#### Models/Graphics/Sounds

- OpenHOI3: loading pictures of the war from many countries, and music of its own in the main menu
- OpenHOI3: a new page of the Utility, Options > Sound Volumes, to configure how loud each sound effect is
- OpenHOI3: mission dates are quicker to set: Alt, Ctrl or Shift moves them by 5, 10 or 100, the mouse wheel works on them, and setting one unticks "continuous"

#### Map

- OpenHOI3: a new look for the map, with richer country colours over the relief, smooth borders and coasts and a deeper sea; "Legacy map" in the options brings the old look back
- OpenHOI3: unit counters glide from province to province, and an order's arrow fills evenly
- OpenHOI3: gunfire, smoke, ships and aircraft on the map show where a battle is fought and who is winning it
- OpenHOI3: a battle's marker is a plate from close by and a small badge from far off
- OpenHOI3: your allies' battles have a marker of their own where you see the province

#### GUI/GFX

- A new look for the interface, dark iron with red seams, from the main menu to the top bar and the country screens
- OpenHOI3: a new game opens with a welcome, and a tutorial window on the top bar holds the mod's help topics
- OpenHOI3: five interface themes to choose from: "Black ICE", "Military", "Cold War" and "Propaganda Poster", each with its own main menu, loading pictures and map colours, and "Classic", the windows, the map and the main menu as the game and BlackICE had them before, drawn sharp and with animations; each has mouse cursors of its own
- OpenHOI3: a "Compact" interface density shows more at once, in smaller type and thinner rows
- OpenHOI3: options for the theme, the density, how fast the interface moves, the panels' sway, the camera's sway, dragging the map with the right mouse button, gliding units, battle effects, allied battles and the legacy map

### Changed

#### General

- BlackICE no longer supports the original game: it is played on OpenHOI3
- The installer no longer ships patches, files, etc for the original game
- The installer needs a 64-bit Windows 10 or later
- OpenHOI3: "Phony War" - France and Germany leave the Westwall and the Maginot Line quiet until the campaign in the west begins
- OpenHOI3: Germany lines up for Weserubung, Fall Gelb, Yugoslavia and Barbarossa beforehand, France behind the Belgian border
- OpenHOI3: the outliner groups fleets and air units under their theatres and headquarters, as it does the land units
- In 1941 Germany calls its allies into its war once the Axis holds Belgrade, not from July on
- Hungary joins Germany's war within days of the attack on Yugoslavia
- OpenHOI3: the southern hemisphere has seasons now, half a year apart from the north's, instead of summer all year
- OpenHOI3: texts on battle plans take the colour you choose, as arrows and icons do
- OpenHOI3: new corps, armies, army groups, fleets and air units are named in their country's own way, such as "XIII. A.K.", "First Army" or "20-y Strelkovyy Korpus" instead of "1st Corps"
- The Strategic Effects window has one entry each for IC days investment, the finance ministry and US mobilisation, in place of one for every level. Their values are the same as before.
- OpenHOI3: the list of strategic resource trades no longer offers to buy from your own country, and the Philippines can sell chromite once independent
- OpenHOI3: any country that holds a uranium province can sell its uranium, not only 27 of them
- OpenHOI3: the news that a famous ship is lost comes in the hour it sinks, and no longer for one that is refitted or renamed
- OpenHOI3: Hiryu, Soryu, Andrea Doria and Caio Duilio loss events no longer depend on any state of war
- Soviet divisions formed in Moscow from November 1942 to January 1943 appear in Kuybyshev or Sverdlovsk while Moscow is surrounded
- OpenHOI3: the AI keeps its corps, armies and army groups together, each on its own stretch of the front, with their headquarters behind them
- OpenHOI3: refineries now decide how much crude oil you can turn into fuel each day, 20 a level, instead of your IC. They no longer make each crude oil yield more fuel; the Oil Refining technology does instead, 60% a level instead of 22%
- The Soviet AI now favours researching Oil Refining, as the other major powers do
- OpenHOI3: a released country starts with up to 6 infantry divisions of its own kind at half strength, with the officers they need, and at least one, instead of three bare infantry brigades in every province with industry
- The "American Manpower" event at the start no longer adds 83 manpower to US cities on top of their own, and no longer gives any to Chico and Colusa: after it fires, each city has the manpower its population warrants
- "Control the revolts" now comes only once Military Police has been researched, and every country can act on its choice: up to five security units (military police or a party militia, with recon cavalry) or police stations in up to five of its main cities, where before only the major powers could. France can now choose police stations too
- Japan moves into French Indochina in two steps, as it did: once it holds Hainan, bases in the north (Tonkin, northern Annam and northern Laos), and from July 1941 the rest, with Kwangchowan following in February 1943, instead of all of it at once. France keeps its claims on the colony. The American oil embargo and Japan's AI strike south follow the second step
- After the fall of Poland, Germany can hand Nowy Targ to Slovakia, for the Orava and Spis districts Slovakia recovered in 1939
- OpenHOI3: the AI steers its convoys around dangerous seas, and supplies harbours along its own coast by sea where the land route fails
- OpenHOI3: a convoy no longer loads more supplies, fuel or resources than its harbour holds

#### Units and combat balance

- Land leader traits reworked; on OpenHOI3 most of their new bonuses count only with the right brigades
  - Tank Buster gives +3% hard attack a level instead of tactical attack and combined arms
  - Battle Expert (Panzer Leader) gives its combined arms bonus only to divisions with tanks, and armoured divisions take 5% less combat width a level
  - Commando, Paratrooper and Marine give a combined arms bonus to divisions with commandos or elite light infantry, paratroopers or airlanding infantry, marines or naval infantry
  - Winter Specialist loses its arctic terrain bonuses and instead takes 5% a level off the attack penalty of cold weather
  - Level I gives +2% combined arms and level II +3% more, 5% in all

#### Models/Graphics/Sounds

- 1,359 American generals now show their real photograph instead of the Army or Air Force emblem
- The sounds of battles and bombing are quieter, close to the base game's
- OpenHOI3: the sound of a battle stops when you close its window
- Elections and changes of government in 24 countries now show that country's own parliament building, mostly in a photograph from the period, instead of one picture for all

#### Map

- OpenHOI3: the map has new climates and weather regions, with temperature, rain, cloud and wind fitted to the records of 1936-1950
- OpenHOI3: temperatures change gradually through the year and from one climate to the next, instead of in steps
- OpenHOI3: the weather differs from year to year, with cold, warm, wet and dry spells of several weeks. About one winter and one summer in five is extreme
- OpenHOI3: weather fronts form in winter too, cross the date line, and lose moisture over land, so the interiors of continents are drier
- OpenHOI3: frozen land clouds over and gets snow
- OpenHOI3: heavy rain makes mud more slowly, and mud slows armies until the ground is half frozen
- OpenHOI3: frozen ground thaws only above 2°C, so mild afternoons no longer undo the frost
- OpenHOI3: good roads no longer keep mud away. Above infrastructure 4 they reduce its slowdown and supply losses instead
- OpenHOI3: bad weather grounds aircraft far more often, in about a quarter of all hours over land

### Fixed

- Spelling corrected in a number of event, decision, trait and tech texts, among them "Expeditionary Force", "Gotterdammerung", "Messerschmitt", "Military Virtue", "Air Liaison" and the spy messages' "acquired"
- Many units left out of technologies now get their bonuses, among them the Luftwaffe, NKVD, Gurkha and SS-Polizei brigades and the battleship California
- Ministers corrected for Belgium, Luxembourg, Iceland and Uruguay
- Units without a counter have one now, and unique units show their own
- War exhaustion now goes by the head of state, the foreign minister and the minister of security as intended, such as +7.5 a month at war under a Prince of Terror
- The buildings ministers bring go by the ministers in office on the day, no longer by those of up to five days before
- OpenHOI3: events you have not answered yet come up again after loading a save or a multiplayer sync
- OpenHOI3: a battle plan text you have not placed yet no longer stays on the map when you close the window
- Greece becomes the Metaxas dictatorship on 4 August 1936, with Metaxas prime minister from April; it never happened before
- Celal Bayar becomes prime minister of Turkey in October 1937
- New Zealand holds its 1938 and 1943 general elections on their real days, with the swings of those years
- OpenHOI3: impassable provinces no longer fall to rebels rising beside them, and those they already hold go back to their country
- Events that hand over territory now do: Finland gets Karelia and Kola once the Axis holds them, a Lithuania restored by Germany gets its provinces, Croatia gets Zagreb, and Free India the Andaman and Nicobar Islands
- The Sliders AI gives reinforcement its full need when no consumer goods are needed, instead of a few percent less
- OpenHOI3: the production slider automation counts the supplies other countries buy from you the same day, so the supplies slider no longer stands too low
