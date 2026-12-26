# BlackICE dev

In development: not released yet, and not yet given its version's number. How this file is laid out, and how a
line is added to it, is in [README.md](README.md).

## [dev] - Unreleased

### Added

#### Units and combat balance

- New leader trait Artillery Specialist: OpenHOI3 gives divisions with artillery more combined arms bonus, and it is earned in combined arms battles with medium or heavy artillery

#### Models/Graphics/Sounds

- OpenHOI3: loading pictures of the war from many countries, and music of its own in the main menu

#### Map

- OpenHOI3: a new look for the map, with richer country colours over the relief, smooth borders and coasts and a deeper sea; "Legacy map" in the options brings the old look back
- OpenHOI3: unit counters glide from province to province, and an order's arrow fills evenly
- OpenHOI3: gunfire, smoke, ships and aircraft on the map show where a battle is fought and who is winning it
- OpenHOI3: a battle's marker is a plate from close by and a small badge from far off
- OpenHOI3: your allies' battles have a marker of their own where you see the province

#### GUI/GFX

- A new look for the interface, dark iron with red seams, from the main menu to the top bar and the country screens
- OpenHOI3: a new game opens with a welcome, and a tutorial window on the top bar holds the mod's help topics
- OpenHOI3: four interface themes to choose from, "Black ICE", "Military", "Cold War" and "Propaganda Poster", each with its own main menu, loading pictures and map colours
- OpenHOI3: a "Compact" interface density shows more at once, in smaller type and thinner rows
- OpenHOI3: options for the theme, the density, the panels' sway, the camera's lean, gliding units, battle effects, allied battles and the legacy map

### Changed

#### General

- OpenHOI3: a "Phony War" - the AI's France and Germany leave the Westwall and the Maginot Line quiet until the campaign in the west begins
- OpenHOI3: during the "Phony War" the AI mans the Westwall and the Maginot Line with a limited force and keeps the rest behind them as a reserve
- OpenHOI3: Germany lines up for Weserubung, Fall Gelb, Yugoslavia and Barbarossa beforehand, France behind the Belgian border
- OpenHOI3: the outliner groups fleets and air units under their theatres and headquarters, as it does the land units
- In 1941 Germany calls its allies into its war once the Axis holds Belgrade, not from July on
- Hungary joins Germany's war within days of the attack on Yugoslavia
- A Moscow surrounded by the AI is devastated within days, not weeks, and loses its fortress and its stored supplies too
- OpenHOI3: the southern hemisphere has seasons now, half a year apart from the north's, instead of summer all year

#### Units and combat balance

- Land leader traits reworked; on OpenHOI3 most of their new bonuses count only with the right brigades
  - Tank Buster gives +3% hard attack a level instead of tactical attack and combined arms
  - Battle Expert (Panzer Leader) gives its combined arms bonus only to divisions with tanks, and armoured divisions take 5% less combat width a level
  - Commando, Paratrooper and Marine give a combined arms bonus to divisions with commandos or elite light infantry, paratroopers or airlanding infantry, marines or naval infantry
  - Winter Specialist loses its arctic terrain bonuses and instead takes 5% a level off the attack penalty of cold weather
  - Level I gives +2% combined arms and level II +3% more, 5% in all
  - On the original game only the traits' other effects remain, so Tank Buster keeps only its naval attack penalty and Battle Expert no longer gives combined arms

#### Models/Graphics/Sounds

- 1,359 American generals now show their real photograph instead of the Army or Air Force emblem
- Battle and bombing sounds are quieter

### Fixed

- OpenHOI3: the AI no longer storms the Maginot Line and the Westwall at hopeless odds
