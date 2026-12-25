# BlackICE dev

In development: not released yet, and not yet given its version's number. How this file is laid out, and how a
line is added to it, is in [README.md](README.md).

## [dev] - Unreleased

### Added

#### Units and combat balance

- New leader trait Artillery Specialist: OpenHOI3 gives divisions with artillery more combined arms bonus, and it is earned in combined arms battles with medium or heavy artillery

#### Map

- OpenHOI3: a right click on the Political map mode button offers "Factions", which colours the map by faction

### Changed

#### General

- The installer no longer ticks your other BlackICE versions for removal by default, and lists the ones you tick before it installs
- OpenHOI3: a "Phony War" - the AI's France and Germany leave the Westwall and the Maginot Line quiet until the campaign in the west begins
- OpenHOI3: during the "Phony War" the AI mans the Westwall and the Maginot Line with a limited force and keeps the rest behind them as a reserve
- OpenHOI3: Germany lines up for Weserubung, Fall Gelb, Yugoslavia and Barbarossa beforehand, France behind the Belgian border
- OpenHOI3: the outliner groups fleets and air units under their theatres and headquarters, as it does the land units
- In 1941 Germany calls its allies into its war once the Axis holds Belgrade, not from July on
- OpenHOI3: a new version takes over your settings from the version you played last
- Hungary joins Germany's war within days of the attack on Yugoslavia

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

### Fixed

- OpenHOI3: the AI no longer storms the Maginot Line and the Westwall at hopeless odds
- The installer offers removal of older versions consistently now
- Countries no longer judge their decisions using the wrong data
- Denmark no longer joins the Allies before it is at war
- OpenHOI3: military access to an ally no longer stops attacks out of its land
