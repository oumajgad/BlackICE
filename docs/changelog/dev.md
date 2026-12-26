# BlackICE dev

In development: not released yet, and not yet given its version's number. How this file is laid out, and how a
line is added to it, is in [README.md](README.md).

## [dev] - Unreleased

### Added

#### Units and combat balance

- New leader trait Artillery Specialist: OpenHOI3 gives divisions with artillery more combined arms bonus, and it is earned in combined arms battles with medium or heavy artillery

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
- The training law is split into three, one each for land, air and naval forces; on OpenHOI3 each gives starting experience to its own service only
  - Each law speeds or slows the building of its own service's units, where the old law changed every unit's
  - On OpenHOI3 each law speeds or slows the reinforcement of its own service only
  - The land law keeps the old law's effects on officers, money and manpower, and its organisation and combat movement bonuses
  - The air and naval laws give their service's organisation and starting experience, and cost money from Advanced Training up
  - On the original game the training laws no longer give starting experience or change reinforcement speed
  - On OpenHOI3 the Utility's country page shows repair and starting experience for each service
  - The AI trains its navy and air force harder or softer than its army by how big each is
- OpenHOI3: purges, Operation Zet, veteran expertise and other single-service effects change starting experience for that service only

#### Models/Graphics/Sounds

- 1,359 American generals now show their real photograph instead of the Army or Air Force emblem

### Fixed

- OpenHOI3: the AI no longer storms the Maginot Line and the Westwall at hopeless odds
- The German recon battalion "Aufklärungs-Abteilung 11" sent to Finland for Barbarossa no longer shows a garbled name
- The "Port Strike Ready to Launch!" event no longer comes back every day until the strike is launched
- Spelling corrected in a number of event, decision, trait and tech texts, among them "Expeditionary Force", "Gotterdammerung", "Messerschmitt", "Military Virtue", "Air Liaison" and the spy messages' "acquired"
