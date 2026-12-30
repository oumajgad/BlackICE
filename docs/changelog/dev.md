# BlackICE dev

In development: not released yet, and not yet given its version's number. How this file is laid out, and how a
line is added to it, is in [README.md](README.md).

## [dev] - Unreleased

### Changed

#### Map

- On OpenHOI3, temperatures follow real 1936-1950 data: 24 climates, each with its own summer and winter, day and night.
- On OpenHOI3, the seasons change gradually instead of jumping from one season to the next.
- Weather fronts now also form in winter, so European winters bring rain and snow.
- On OpenHOI3, each climate has its own rain, cloud and wind, matched to real 1936-1950 weather.
- On OpenHOI3, frozen land clouds over and snows in winter instead of staying clear for weeks.
- On OpenHOI3, temperatures change gradually across climate borders instead of in one sharp step.
- On OpenHOI3, heavy rain makes mud more slowly, so land without roads is no longer muddy all year; the monsoon and the wet tropics are muddy in their rains.
- On OpenHOI3, frozen ground turns to mud only when it thaws above 0°C.
- On OpenHOI3, China, Korea, Japan and Indochina get monsoon weather: wet summers and drier winters.
- On OpenHOI3, a mild, rainy winter no longer leaves the ground muddy for months.
- On OpenHOI3, autumn mud keeps slowing armies through light night frosts until the ground freezes hard.
- On OpenHOI3, deserts and dry lands such as the Sahara, Gobi and northern Mexico rain far less.
- On OpenHOI3, mountains and cold lands stay frozen through winter instead of thawing every afternoon.
- On OpenHOI3, the southern hemisphere has its own seasons, with summer in January.
- On OpenHOI3, South America, southern Africa and Brazil get their own rainy and dry seasons.
- On OpenHOI3, each year's weather differs: some winters are harder, some summers wetter, region by region.
- On OpenHOI3, West Africa, Central America and South-East Asia have their rains in the right season again.
- On OpenHOI3, Russia's spring and autumn are drier, and western Europe and the oceans cloudier and wetter, as they really were.
- On OpenHOI3, winds in the tropics are calmer and the trade winds stronger, as they really were.
- On OpenHOI3, Siberia's winters snow less, and the dry seasons of Mozambique and northern Australia are drier.
- On OpenHOI3, the Amazon's rains last into April, and Russia's spring and autumn rain as rarely as they really did.
- On OpenHOI3, the Cascades and the Oregon plateau stay snowbound through winter.
- On OpenHOI3, cold northern seas stay overcast without raining as often, and the Caribbean's trade winds blow harder.
- On OpenHOI3, Siberia and northern Canada stay overcast through winter with light snow, as they really did.
- On OpenHOI3, India stays dry until the monsoon instead of raining through the spring.
- On OpenHOI3, weather also swings every few weeks: a hard cold snap or a wet spell can come in a mild year.
- On OpenHOI3, the dry seasons of Australia and India rain far less often, month by month.
- On OpenHOI3, western Europe's years differ more from one another, and the tropics' less, as they really did.
- On OpenHOI3, temperatures match the real daily highs and lows of 1936-1950 weather stations: North Africa's winters are warmer, and afternoons everywhere no longer fall short.
- On OpenHOI3, Australia, India, the Middle East, California, Mexico, the Horn of Africa and the oceans have weather closer to the 1936-1950 records.
- On OpenHOI3, Libya and Egypt stay warm into the autumn, and Egypt's winter nights are milder.
- On OpenHOI3, autumns and springs everywhere match the 1936-1950 weather stations; October is no longer several degrees too cold.
- On OpenHOI3, Southeast Asia is warmer by day, India's dry season cloudier, and the Andes and Guyana wetter in their wet season.
- On OpenHOI3, winters differ far more from year to year, so hard winters and mild ones come as they really did, and the seas' weather is steadier from one year to the next.
- On OpenHOI3, Denmark, southern Sweden and southern Norway rain less often, and are less muddy in spring and late autumn.
- On OpenHOI3, rain and cloud are closer to the 1936-1950 records nearly everywhere, above all in Germany, Poland, Ukraine, Turkey, Japan, the East Indies and the oceans.
- On OpenHOI3, mountains are colder than the lowlands beside them, so the Alps, the Balkans, Anatolia and others freeze more in winter.
- On OpenHOI3, weather fronts cross the date line, so the Pacific's weather is no longer cut in two there.
- On OpenHOI3, how hard it rains differs by place and month, so Russia, Europe, the monsoon lands, southern China, the Amazon and West Africa are muddy for closer to as long as they really were.
- On OpenHOI3, the seas are as overcast as they really were without raining as often, above all the North Pacific and the southern oceans.
- On OpenHOI3, northern Russia turns muddy in September, ahead of the rest, as it really did.
- On OpenHOI3, Britain's and France's temperatures differ much less from year to year, as they really did; their rain still varies.
- On OpenHOI3, about one winter in five is a winter of the century, far colder than usual over half a continent, and about one summer in five a scorching one.
- On OpenHOI3, good roads no longer keep mud away; they soften its slowdown and supply losses instead, so Britain and western Europe get their real wet-season mud.
### Added

#### General

- OpenHOI3: "Observer game" in the lobby starts a game nobody plays, with the difficulty of each AI chosen first

#### Units and combat balance

- New leader trait Artillery Specialist: OpenHOI3 gives divisions with artillery more combined arms bonus, and it is earned in combined arms battles with medium or heavy artillery
- OpenHOI3: the division designer shows the next division's name, and its Edit button sets up names of your own such as "#. Sturm-Division"

#### Models/Graphics/Sounds

- OpenHOI3: a new page of the Utility, Options > Sound Volumes, to configure how loud each sound effect is
- OpenHOI3: mission dates are quicker to set: Alt, Ctrl or Shift moves them by 5, 10 or 100, the mouse wheel works on them, and setting one unticks "continuous"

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
- OpenHOI3: a new version takes over the battle plans you saved in an earlier version
- OpenHOI3: new corps, armies, army groups, fleets and air units are named in their country's own way, such as "XIII. A.K.", "First Army" or "20-y Strelkovyy Korpus" instead of "1st Corps"
- The Strategic Effects window has one entry each for IC days investment, the finance ministry and US mobilisation, in place of one for every level. Their values are the same as before.
- OpenHOI3: the list of strategic resource trades no longer offers to buy from your own country, and the Philippines can sell chromite once independent
- OpenHOI3: any country that holds a uranium province can sell its uranium, not only 27 of them
- OpenHOI3: the news that a famous ship is lost comes in the hour it sinks, and no longer for one that is refitted or renamed
- OpenHOI3: Hiryu, Soryu, Andrea Doria and Caio Duilio loss events no longer depend on any state of war
- Soviet divisions formed in Moscow from November 1942 to January 1943 appear in Kuybyshev or Sverdlovsk while Moscow is surrounded
- OpenHOI3: the AI keeps its corps, armies and army groups together, each on its own stretch of the front, with their headquarters behind them

#### Units and combat balance

- Land leader traits reworked; on OpenHOI3 most of their new bonuses count only with the right brigades
  - Tank Buster gives +3% hard attack a level instead of tactical attack and combined arms
  - Battle Expert (Panzer Leader) gives its combined arms bonus only to divisions with tanks, and armoured divisions take 5% less combat width a level
  - Commando, Paratrooper and Marine give a combined arms bonus to divisions with commandos or elite light infantry, paratroopers or airlanding infantry, marines or naval infantry
  - Winter Specialist loses its arctic terrain bonuses and instead takes 5% a level off the attack penalty of cold weather
  - Level I gives +2% combined arms and level II +3% more, 5% in all
- OpenHOI3: aircraft hit submarines with their submarine attack, not their naval attack: naval bombers and flying boats remain a threat to them, carrier air groups cannot harm them
- Octane Conservation takes only 1 submarine attack a level from bombers, instead of 7 to 14

#### Models/Graphics/Sounds

- 1,359 American generals now show their real photograph instead of the Army or Air Force emblem
- The sounds of battles and bombing are quieter, close to the base game's
- OpenHOI3: the sound of a battle stops when you close its window

### Fixed

- Spelling corrected in a number of event, decision, trait and tech texts, among them "Expeditionary Force", "Gotterdammerung", "Messerschmitt", "Military Virtue", "Air Liaison" and the spy messages' "acquired"
- Many units left out of technologies now get their bonuses, among them the Luftwaffe, NKVD, Gurkha and SS-Polizei brigades and the battleship California
- Ministers corrected for Belgium, Luxembourg, Iceland and Uruguay
- Units without a counter have one now, and unique units show their own
- War exhaustion now goes by the head of state, the foreign minister and the minister of security as intended, such as +7.5 a month at war under a Prince of Terror
- The buildings ministers bring go by the ministers in office on the day, no longer by those of up to five days before
- OpenHOI3: events you have not answered yet come up again after loading a save or a multiplayer sync
- OpenHOI3: a province an event renames, such as Abrene to Pytalovo, keeps its new name after loading a save
- Germany's "Don't ask more than planned" for Poland takes the provinces it claims, Katowice among them, and no longer leaves provinces cut off
- Germany can form the XXII. A.K.(mot), and so bring Ewald von Kleist back, after retiring him
