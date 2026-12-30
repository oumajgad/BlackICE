# BlackICE dev

In development: not released yet, and not yet given its version's number. How this file is laid out, and how a
line is added to it, is in [README.md](README.md).

## [dev] - Unreleased

### Added

#### Units and combat balance

- New leader trait Artillery Specialist: OpenHOI3 gives divisions with artillery more combined arms bonus, and it is earned in combined arms battles with medium or heavy artillery
- OpenHOI3: carrier strikes on a port can take it by surprise while the enemy does not see the carriers, and land-based ones more rarely where no enemy radar covers it

### Changed

#### General

- OpenHOI3: a "Phony War" - the AI's France and Germany leave the Westwall and the Maginot Line quiet until the campaign in the west begins
- OpenHOI3: during the "Phony War" the AI mans the Westwall and the Maginot Line with a limited force and keeps the rest behind them as a reserve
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
- OpenHOI3: the production bonuses from shipyards and factories follow the number a country holds at once, up and down
- Two German events no longer give levels of the small arms factory and submarine shipyard bonuses
- OpenHOI3: the news that a famous ship is lost comes in the hour it sinks, and no longer for one that is refitted or renamed
- OpenHOI3: Hiryu and Soryu are mourned also while Japan is at war with China, Andrea Doria and Caio Duilio in any war
- Soviet divisions formed in Moscow from November 1942 to January 1943 appear in Kuybyshev or Sverdlovsk while Moscow is surrounded
- BlackICE no longer supports the original game: it is played on OpenHOI3

#### Units and combat balance

- Land leader traits reworked; on OpenHOI3 most of their new bonuses count only with the right brigades
  - Tank Buster gives +3% hard attack a level instead of tactical attack and combined arms
  - Battle Expert (Panzer Leader) gives its combined arms bonus only to divisions with tanks, and armoured divisions take 5% less combat width a level
  - Commando, Paratrooper and Marine give a combined arms bonus to divisions with commandos or elite light infantry, paratroopers or airlanding infantry, marines or naval infantry
  - Winter Specialist loses its arctic terrain bonuses and instead takes 5% a level off the attack penalty of cold weather
  - Level I gives +2% combined arms and level II +3% more, 5% in all
  - On the original game only the traits' other effects remain, so Tank Buster keeps only its naval attack penalty and Battle Expert no longer gives combined arms
- OpenHOI3: port strikes do twice the damage to ships in harbour

#### Models/Graphics/Sounds

- 1,359 American generals now show their real photograph instead of the Army or Air Force emblem

### Removed

#### Units and combat balance

- The Port Strike Mission decisions and their one-day mission efficiency bonus

### Fixed

- Spelling corrected in a number of event, decision, trait and tech texts, among them "Expeditionary Force", "Gotterdammerung", "Messerschmitt", "Military Virtue", "Air Liaison" and the spy messages' "acquired"
- Many units left out of technologies now get their bonuses, among them the Luftwaffe, NKVD, Gurkha and SS-Polizei brigades and the battleship California
- Ministers corrected for Belgium, Luxembourg, Iceland and Uruguay
- Units without a counter have one now, and unique units show their own
