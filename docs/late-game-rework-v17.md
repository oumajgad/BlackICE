# Late game rework (v17)

**Work in progress.** This page describes the branch `late-game-rework-v17` as it stands on 2026-12-15: what is built,
what the test games showed, and what is planned. Nothing here is released, and every part of it may still change.

The branch sits on upstream master with the open pull request on AI atomic bombs (#39: reactors, uranium sales, the
bomb's schedule) under it. Its own work comes in commits added batch by batch, each tested in a headless game, and is
published as a draft pull request; it will be split and reworded before it is ready.

## What it is, and why

The rework is for **BlackICE v17**, the release after next. The next release is the last made for both engines
([One mod, two engines](openhoi/README.md)); v17 is the first aimed at OpenHOI3. Its aim is that **the Second World
War ends properly, in games of the AI's and in games with players, and that the game stays alive to its end date,
1 January 1968**.

Headless games played by the AI from 1936 to 1960 showed that it did neither:

- **The war never ended.** Japan never surrendered. Germany surrendered and survived on its cores. Yalta never fired.
- **The Italian Social Republic (RSI) kept the war going for a decade** from one unreachable province, Ghat in the
  Libyan desert, which no army could take and so it never capitulated.
- **Exiled governments never came home.** France stayed a government in exile to the end, its land held by its allies:
  the daily return of occupied land skips an owner in exile, and no script ended France's exile.
- **France inherited Germany's annexations** - Prague, Belgrade, Lodz, Finnmark - through two rows of the 2016 design
  that made France the holder of last resort.
- **Nothing happened after the war.** BlackICE has almost no content after 1945, and in AI games the war ended in the
  1950s with twelve to fifteen years still to play.

### Countries restored

Seven countries cut from 2024 on to save memory in the original's 32-bit executable are back, with their country,
history, leader, flag and unit model files and their decisions and events:

| tag | country | what it is for |
| --- | --- | --- |
| `DDR` | German Democratic Republic | released from the Soviet zone of Germany |
| `DFR` | Federal Republic of Germany | released from the Western zones |
| `PRK` | People's Republic of Korea | released from Soviet-held Korea |
| `BIN` | British India | India's independence chain (events 70251, 70252) |
| `ARM`, `AZB`, `GEO` | Armenia, Azerbaijan, Georgia | Germany's Caucasus choice (14853), the uprisings (14858, 14859), the cession in `events/surrender2.txt` |

OpenHOI3 has no 32-bit memory limit, so the cost that removed them does not apply to v17. On the original they cost
memory again; the maintainers decide whether that matters for a release still played there.

**Ukraine and Belarus are left out on purpose.** They were disabled by design, not for memory.

## How the end of the war works

The sections below go theatre by theatre. Each names the events, decisions and flags a tester can look for in a save.

### Flags to read in a save

| flag | kind | set by | means |
| --- | --- | --- | --- |
| `yalta_conference` | country (SOV or ENG) | the Yalta decisions | Yalta has been held |
| `yalta_historical`, `yalta_oder_neisse` | country (SOV) | 94505 | the historical outcome; with the Oder-Neisse line |
| `yalta_rush` | country | 94506, 94507 | set and cleared around adding the puppet goal on Germany |
| `held_at_surrender_sov` / `_usa` / `_fra` / `_eng` / `_allied` | province | `liberate_europe`, the puppet goal, 95157 | who held each German province as Germany surrendered |
| `oder_neisse_fired`, `oder_neisse_done` | global | `oder_neisse_line`, 95155 | the line is fired; answered |
| `oder_neisse_zones` | global | `division_germany`, 95154 | the zones wait on the line |
| `germany_zones_fired`, `division_of_germany` | global | 95152 | the zones are drawn; Germany is settled |
| `yalta_west_kept`, `restore_weimar_republic` | global | 95154 option B, 95252's Weimar option | Germany kept whole as the victor's puppet |
| `germany_stranded` | global | 95157 | Germany was left in exile and shared out by who held it |
| `austria_zones`, `austria_neutral` | global | 95252 and the others; `austria_state_treaty` | Austria is in zones; released neutral |
| `german_expulsion_due` | global | 95155, 95252 | the expulsion of the Germans is waiting on its timer |
| `axis_minor_peace`, `axis_minor_capitulated` | country | 95173 | a minor ally of Germany has left the war |
| `Mussolini_arrest`, `italy_reunited`, `treaty_of_paris` | country (ITA) | 48879 or 95190, 95180, 95181 | Italy's armistice, reunion and peace |
| `potsdam_declaration`, `japan_occupier_usa`, `japan_occupation_fired` | country, global | the Potsdam Declaration, `liberate_asia`, `occupation_japan` | Japan's occupation |
| `soviet_jap_war_declared` | country (SOV) | the Soviet entry | the Soviet Union has entered the Pacific war |
| `potsdam_conference` | global | `potsdam_conference` | the Potsdam conference has been held |

**Timers are modifiers**, as no effect fires an event after a delay: `germany_occupation` (1,461 days),
`austria_occupation` (3,652 days), `german_expulsion` (1,461 days) and `italy_peace_treaty` (640 days), all in
`common/event_modifiers.txt`.

### Yalta

Britain takes `common_wargoal_germany` (event 94504, the goal `liberate_europe`); the Soviet Union then holds Yalta.
**There is no Yalta without a Soviet war with Germany**, and only one outcome is ever taken.

Three decisions in `decisions/WarGoals.txt` take a clear-cut front at any time:

| decision | taker | when | event |
| --- | --- | --- | --- |
| `yalta_conference_historical` | SOV | Paris held by the Allies and Warsaw by the Comintern | 94505, the historical outcome |
| `yalta_conference_comintern` | SOV | Berlin held by the Comintern, Paris by the Axis or the Comintern | 94506, the Soviet rush |
| `yalta_conference_allies` | ENG | Berlin held by the Allies, Warsaw by the Axis or the Allies | 94507, the Western rush |

The old date fallback (1 June 1945) is gone. **Otherwise `yalta_conference_collapse` decides once Germany is half
beaten**: Germany's surrender progress at 50, with Britain or the USA at war with it too. It counts the provinces of
Germany in its 1937 borders (four regions, 263 provinces) each side holds, whoever owns them:

1. **Berlin held by one side** - that side's rush.
2. **A side holding at least 40 of them (15%), at least twice the other's count, with Germany's national unity at 20
   or more** - that side's rush, if the other side does not hold Berlin. Under 20 unity Germany is half beaten by
   unity alone (by bombing, in one test game) and no army need have come in.
3. **Anything else** - the historical outcome, 94505.

94505's options: the Oder-Neisse line and the zones (`oder_neisse_line` and `division_germany`, the AI's choice), or the
zones alone with the border of 1939. The rushes give the rushing power a `puppet` goal on Germany, which the `puppet`
casus belli lets through for Germany only while `yalta_rush` is set.

### Germany's surrender

Which path runs depends on the Yalta outcome and on who Germany surrenders to:

| case | event | what happens |
| --- | --- | --- |
| historical Yalta, Germany surrenders to the Soviet Union | `division_germany` -> 95155 -> 95152 -> 95252 | the Oder-Neisse line, then the zones; Germany annexed and gone |
| historical Yalta, Germany surrenders to the West first, the Soviet Union still at war | 95154, for Britain | **Honour** (AI 80): the line and the zones as above. **Keep** (AI 20): each keeps what it held at the surrender; Germany the victor's puppet in the Allies, West Germany released from it later (`free_germany`); Soviet-held German land Soviet, later East German |
| no Yalta, or a Soviet Yalta with the Soviet Union at peace with Germany | 95156, for the enforcer of `liberate_europe` | Germany and Austria shared out by who held them at the surrender; the victor takes what Germany still holds |
| a Yalta rush | the `puppet` goal -> 95159 | Germany in its 1937 borders the rushing power's puppet, but for the other side's held zone; Austria by who held it; four years later East or West Germany is made of it (`commie_germany`, `free_germany`) |
| Germany left in exile (a made-up `conquer` goal; 80% exile with a host) | 95157, MTTH 14 days, Berlin held by the Allies or Comintern | what it held of others given back as `liberate_europe` does, then 95156 for Berlin's holder, or its bloc's power where the holder is a minor |

95252's second option, *Restore the Weimar Republic*, is chosen only when Germany is played by a person.

Before any of these, what Germany holds of other countries goes back to them, not to France: `liberate_europe` (and the
same block in 95152 and 95157) releases each country whose capital Germany still owns. A country brought back with its
capital held by the Comintern becomes the Soviet Union's puppet (95178); held by the Allies, it is free in the Allies
(95179); held by neither, neutral. Leftovers of a country whose capital another power owns go to that power, for its
liberation decision. The Sudetenland follows Czechoslovakia.

### The zones and the releases

95252 draws the zones of 1945 by province (`events/cb_types.txt`): British in the north-west, French in the Palatinate
and Wurttemberg-Hohenzollern, American in the rest of the west, Soviet in the east (with the Altmark and southern
Thuringia). Austria: Vienna, Lower Austria, Burgenland and the Muehlviertel Soviet; Styria, Carinthia and East Tyrol
British; Tyrol and Vorarlberg French; the rest American. France takes its zones even in exile. A zone whose occupier
cannot take it goes American, then British. `DDR` holds cores on the Soviet zone only; `DFR` on the Western zones and,
until the expulsion, the land east of the Oder and the Neisse.

The releases are decisions in `decisions/FRG.txt`, offered once an occupier's timer has run:

| decision | who | after | result |
| --- | --- | --- | --- |
| `division_germany_comintern` | SOV | 4 years (1949) | East Germany, the Soviet Union's puppet in the Comintern, even without Berlin |
| `division_germany_allies` | USA, ENG, FRA | 4 years | West Germany in the Allies; each occupier releases its own zone, France from exile too |
| `commie_germany` | GER, the Soviet puppet | 4 years | East Germany of Germany's 1937 borders; anything beyond them to the Soviet Union |
| `free_germany` | GER, in the Allies | 4 years | West Germany |
| `austria_state_treaty` | each occupier of Austria | 10 years (1955) | Austria, neutral where its occupiers stand in different factions; otherwise in the single occupier's bloc |

`DFR_1945` and `DDR_1945` (`decisions/PostwarBorder.txt`) reunite the two Germanies if one comes to the other's bloc or
ideology; `KOR_1945` and `PRK_1945` do the same for Korea.

### Oder-Neisse and the expulsion

95155 makes the transfers `oder_neisse_line` used to make: Memel and northern East Prussia to the Soviet Union, the land
east of the Oder and the Neisse to Poland, Bialystok back to Poland, eastern Poland to the Soviet Union. Where Poland
does not exist, Poland's share goes to Warsaw's owner, for its liberation decision. **Four years later 95184, the
expulsion of the Germans**, removes every German core (Germany's, East and West Germany's) from that land and gives its
owners theirs.

### Germany's minor allies

When Germany is settled, **95173** takes each of its European, African and Middle Eastern allies out of the Axis and its
wars (not Italy, the RSI or Japan's side). One whose capital the Allies or the Comintern hold capitulates and becomes the
puppet of that power, or of its bloc's leader. Slovakia goes back to Czechoslovakia, Croatia to Yugoslavia, Vichy to
France; what their armies hold of others goes back at once (95174). 95175 returns Slovakia to Czechoslovakia from
whoever owns it after the war.

### Potsdam

`potsdam_conference` is taken once, by an independent member of the Allies or the Comintern (no puppet), with Germany
and Italy each gone or in the Allies or the Comintern. It hands back the occupied land of the victors' allies that the
Western Allies and the Soviet Union came to own (Britain owned Corsica), Poland's, Czechoslovakia's, Yugoslavia's and
Albania's land, and what the countries that changed sides or left the Axis hold of an existing country that is not their
core. **95185** does the same, once, for a former ally of Germany that joins a bloc after the conference.
`czech_border_1945` now runs once.

### Liberation decisions

The liberation decisions (`decisions/LiberationAllies.txt`, `LiberationComintern.txt`) are taken only by an independent
member of the bloc, never a puppet and never East or West Germany; the freed country joins the liberator's side.
`liberation_allies_GER` and `liberation_comintern_GER` free Germany in its 1937 borders only where no zone or Yalta
outcome is in charge of it, stripping its claims beyond them first. Austria's liberation waits for its zones; South Tyrol
stays Italian.

`release` hands a country every province with its core the liberator owns, and 88401/88402 then gathered its cores
from every country - so a Soviet-freed Poland took Minsk, a Hungary Northern Transylvania from Romania, a Greece Istanbul
from Turkey. Every liberation of a country with claims beyond its postwar border now takes its cores off land that
also carries a core of the country that kept it, releases, and puts them back; 88401/88402 skip the same land:

| country | held back: its cores on land that is also | given |
| --- | --- | --- |
| Greece | Turkish, Albanian, British (Istanbul and Thrace, Northern Epirus, Cyprus) | Rhodes |
| Bulgaria | Yugoslav, Greek (Macedonia, western Thrace) | Southern Dobruja |
| Hungary | Czechoslovak, Soviet, Romanian, Yugoslav; Northern Transylvania and Ruthenia by region | - |
| Poland | Soviet, Czechoslovak, Lithuanian (beyond the Riga and Curzon lines, Teschen, Wilno) | - |
| Finland | Soviet (East Karelia, the 1940 and 1944 cessions) | - |
| Romania | Bulgarian, Soviet (Southern Dobruja, Bessarabia, Bukovina) | Northern Transylvania, its cores put back first |
| Czechoslovakia | Soviet | - |
| Austria | Italian (South Tyrol) | - |
| Italy | Swiss, Yugoslav, French, British, Greek, Ethiopian (Ticino, Zara, Malta, Rhodes, Eritrea) | - |
| Japan | Korean, Soviet (Korea, Sakhalin, the Kurils) | - |
| Denmark | Icelandic | - |
| Turkey | Iraqi, British, Syrian but Hatay | Hatay |
| Britain | Egyptian, but the Sudan and the Sinai | - |
| Ireland, Yemen, China, Panama, Argentina, Chile, Siam | British; Saudi and British; British and Portuguese; American; British and Caleta Josefina; Ushuaia; French and British | - |

Germany's own decisions keep stripping its claims for good, as before. Released from Germany's land at its surrender
(`liberate_europe`, 95152, 95157), Greece leaves Northern Epirus, Cyprus and - while Italy exists - Rhodes, which
Italy takes back for the Treaty of Paris; coming home from exile (95167) it no longer takes Rhodes from Germany either.

The Second Vienna Award (2302) takes Romania's cores off Northern Transylvania, so `hungarian_border_1945`, which
handed back land with a Romanian core, never returned it: a test game's Hungary kept it into 1958. It now hands back
`transsylvania_region` with Romania's cores restored.

### Exiles coming home

`events/ExileReturn.txt`:

| events | for | when |
| --- | --- | --- |
| 95160-95172 | France, Poland, the Netherlands, Belgium, Luxembourg, Denmark, Norway, Greece, Yugoslavia, Czechoslovakia, Albania, Ethiopia, the Philippines | its capital and its biggest cities by victory points in its own or friendly hands; it comes home with +20 national unity and takes back what its faction holds of its land |
| 95191-95203 | the same countries with no land left | asked of the holder of the capital, which gives it back, takes the exile into its faction and fires its event |
| 95176 | any other exile | owns and holds its capital and is at war with nobody |
| 95177 | any other exile | owns nothing and is at war with nobody: dissolved, still releasable |

These are not once-only: a country overrun and freed again comes home again. The original's rule stands that annexation
and release leave an exile as it was; 95176 and 95177 are the safety nets for it.

### Italy, 1943-1947

- **The armistice**: `Mussolini_arrested` (`decisions/zBI_Italy_decisions.txt`) at Italy's surrender progress 13 - Sicily
  and Africa lost - with Germany in the Axis and at war, fires **48879**. Italy leaves the Axis for the Allies and keeps
  the land it holds in the south; its colonies go to the Ally holding them, otherwise Britain; Corsica to France; Germany
  seizes the north, the centre and Italy's zones abroad. Italy's puppets pass to Germany (95186).
- **Operation Achse** is a brief exile: units on German-held ground are lost and manpower cut to a tenth, as in 1943.
- **The RSI**: Operation Eiche (48880-48883) leads to 48888, which makes the RSI with cores, as Germany's puppet with its
  own army (`history/units/RSI_1943.txt`). Italian land Germany retakes goes to the RSI (95183).
- **Reunion**: once Germany is beaten, **95180** - the RSI falls with Germany and Italy takes back its land, staying a
  co-belligerent in the Allies, not a puppet. 95182 covers an Italy gone while the RSI stands.
- **The Treaty of Paris**: **95181**, 640 days after the reunion (or after Potsdam for an Italy that never switched):
  Istria, Fiume and Zara to Yugoslavia; Trieste to Yugoslavia only where it or the Soviet side held the city at the
  reunion (`trieste_yugoslav`); the Dodecanese to Greece; Albania and Ethiopia (with Eritrea) independent; Libya British;
  South Tyrol Italian. It replaces the old decision `italy_1945`.
- **An Italy that outlives Germany** in the Axis takes `Mussolini_arrested_late` -> 95190: the armistice with nothing
  ceded to Germany and no RSI; 95180 reunites it next.

### Japan and Korea

- **Cairo** (94508, Britain: `liberate_asia`) and **the Potsdam Declaration** (94509, the USA: `occupation_japan`), now on
  26 July 1945, or at Japan's surrender progress 25, or with the Allies beside Tokyo.
- **At Japan's surrender** either goal fires the puppet chain **95153 -> 95253 -> 95353** once
  (`japan_occupation_fired`). **The USA is the occupier** if it is at war with Japan (`japan_occupier_usa`), whoever
  enforced the goal. Japan leaves the Axis and its wars, and joins the Allies with its occupier.
- **The Soviet entry**: the 1941 pact lapses after five years (50058), so a war still going in 1946 kept the Soviet Union
  out for good. `soviet_jap_war_after_pact` (`decisions/Soviet.txt`, AI) declares war once Yalta is held or Germany is
  beaten, with `liberate_asia` and `occupation_japan` as its goals.
- **Japan left in exile** with Tokyo held by the Allies or the Comintern: **95158** after about two weeks, then 95258
  undoes its empire as `liberate_asia` does, before it is made a puppet.
- **Korea**: the Soviet Union releases North Korea (`PRK`) from what it owns, the USA (or the enforcer) Korea (`KOR`) from
  the rest. `independent_allies_KOR` and `independent_comintern_PRK` release them from a later holder.

### India

India's chain is restored: 70251 (1937, Britain's choice: the AI takes the independence movement), then
`Indian_independence_1942` to `_1945` roll 5, 10, 20 and 25% for 70252. The decisions' flags are fixed, so all four can
now come. **Open bug**: the decisions send 70252 to `IND`, which does not exist yet, and the event is lost; the release
has to move into the decision. `BIN` owns no province, so its `inherit` gives India nothing either.

### Smaller fixes

- The AI USA and Britain declare war on a neutral only on a threat over 30 (`script/country/USA.lua`, `ENG.lua`): the
  USA no longer attacks Spain in 1946.
- `common_wargoal_germany` and the Potsdam Declaration could never be taken; both now set a flag instead of asking
  `has_wargoal`.
- `any_country` and `random_country` never visit their own scope's country; several blocks, among them the Baltic
  releases in 14848 (also broken on upstream master), are walked from another country now.
- Croatia moves to Germany at Italy's armistice; Mussolini's OOB falls back to Milano if L'Aquila is not Axis-held.

## The OpenHOI3 side

The rework relies on two fixes of OpenHOI3's enhanced mode, each a pull request on the OpenHOI3 repository (#21 for
`stranded_land_blocks`, #22 for `ai_industry_capital_cut_off`) and listed in the comments of
`common/openhoi_enhanced.txt`:

| fix | what it does |
| --- | --- |
| `stranded_land_blocks` | land no army can reach, cut off from its side's reachable ground, goes whole once a week to the enemy around it that holds the most of its neighbours. The original hands it over only where a single enemy surrounds it - which is how the RSI kept Ghat |
| `ai_industry_capital_cut_off` | an enemy capital in no supply area - Tokyo after this mod's atomic bomb sets its infrastructure to -20 - still hands the AI its war industry, so bombers keep a target |

Both are on in an enhanced game from the OpenHOI3 release that has them, unless named under `without`. **The mod stays
valid in the original**: the rework is plain script with the original's keys, and on the original those two situations
stay as the original has them.

## Status and testing

Tested in headless 1936-1960 games of OpenHOI3's savegame tool (`common/openhoi_headless.txt`), played by the AI only,
with two code reviews of the script between them. No Lua error in any run.

### What the test games showed

**Run 4** (after the first review): the European front froze from 1943 to 1953, and everything at the war's end came in
1953. Italy's switch, Achse, the RSI, the reunion and the treaty worked; Yalta fired through the collapse decision as a
Soviet rush; exiles came home and none capitulated again; the USSR entered the Pacific war; Japan surrendered to Britain
and became the USA's puppet in the Allies; Korea one country; Potsdam held. Problems: the Soviet-rush path gave East
Germany all Germany had annexed and made it the liberator of five countries; the RSI lived on as a landless exile.

**Run 5** (from 1949 on the first WIP commit): Yalta in March 1956, historical (15 provinces Soviet-held to 2 Western).
Germany surrendered to the USSR two days later: the line, the zones (US 68, UK 55, France 24 provinces in the west;
Soviet 52 and Polish 42 in the east; Austria in four zones, Vienna Soviet), Germany annexed. Italy's chain ran again, the
treaty in 1958; every exile home in 1956; Japan surrendered to Britain and became the USA's puppet. Problems: Germany's
minor allies fought on and held Berlin and Vienna; the RSI took the Potsdam conference; exiles outlived annexation;
Spain kept south-west France; `czech_border_1945` was taken 1,033 times; Croatia stayed Italy's puppet in the Axis; East
and West German cores overlapped.

**Fixed since**: all the problems of both runs listed above - the rush path (95159, `commie_germany`, the liberation
decisions' tests), the RSI's end, the minors (95173-95175), Potsdam's faction test and side-switchers (95185), the exile
safety nets (95176, 95177), Croatia (95186), the cores and the expulsion (95184). They have not been played in a full
game yet; a test from run 5's 1956 save to 1961 played them:

**1956-1961 test** (run 5's 1956.1.1 save, played on with the fixes): Germany surrendered to the USSR on 1956.10.13 and
was annexed; the next day Czechoslovakia, Yugoslavia, Albania and Luxembourg came back and Germany's minors left the Axis
(95173); Italy reunited in November and the treaty followed; the USSR took Potsdam in 1957 and freed Hungary, Romania and
Bulgaria as its puppets; East Germany (56 provinces) and West Germany (147) were released in 1960, four years on; the
expulsion ran; the late side-switcher event ran once. No Lua error. Two problems, fixed since and checked in short
headless runs from the test's saves:
- Hungary, Romania and Bulgaria were back in the Axis within days or months of leaving it, and so in the new
  Soviet-Japanese war: once Germany was gone Japan led the Axis, and the AI's diplomacy invited every country with no
  faction. A country that left with `axis_minor_peace` now scores no Axis invitation (`script/ai_diplomacy.lua`).
- The USSR took `liberation_comintern_FIN` almost every day from 1959: upstream's `finland_1945` ceded the `Finland`
  region, which is the whole country, leaving Finland with no land and no cores for the decision to free. It now cedes
  Petsamo only, as in 1944, and every liberation decision asks for the country's core on its key province, so a country
  with no cores can't loop.

### Not yet seen in play

- Austria's release (`austria_state_treaty`), due ten years after the zones.
- The Western rush, 95154's *Keep* option, 95156, 95157 and 95158.
- India's independence, the Caucasus states, and a reunification of the two Germanies or the two Koreas.
- Any game with a person playing.

### Known limits

- **The AI's front freezes**, so in AI games the war ends in the 1950s. Neither side's AI concentrates its army or
  invades in strength: the theatre balancing never moves divisions to the German front, and the West's landings are a
  division or three. This is a matter of the engine's AI and out of scope here. AI-only runs say little about games with
  players, who concentrate and invade where the AI does not.
- **The original's own rules are kept**: an exile survives annexation and release; the daily return of occupied land
  skips an owner in exile; the AI never offers peace; no effect frees a puppet, so Italy is a co-belligerent rather than
  a puppet and Japan stays the USA's puppet.
- Italy after Achse is small and was overrun in both runs (a balance question). Spain, Portugal and Persia became British
  puppets; the Dutch East Indies stay British; Siam's release takes Laos, northern Malaya and the Shan states (upstream).
- Seen in an early run and not investigated: Yugoslavia released again and again in 1949-1953.

## Roadmap

Agreed to be done step by step, with a test run after each batch.

### After the war

All ten approved:

1. **An armistice and end-of-war layer**: a global `ww2_over`; the war ended for countries with no land or cores; an
   armistice for a stalemated front.
2. **India 1946-48**: the chance rolls fixed, a transfer of power releasing India and Pakistan, Kashmir contested.
3. **Generic decolonisation**: colonial pressure on each colonial core, rising after the war, then revolts and grant-or-
   fight decisions, whoever owns the land.
4. **The Chinese civil war resuming** once Japan is out, with Taiwan for the loser.
5. **A cold-war layer**: global tension; the Allies as NATO, the Comintern as the Warsaw Pact; neutrals that drifted
   into a bloc taken out in peacetime; proxy wars when tension is high.
6. **Freeing puppets**: Japan, the Philippines, Spain, Portugal, Persia (may need an engine effect).
7. **Korea 1950**, when the two Koreas are in different blocs.
8. **Europe's crises**: the Berlin blockade, the Greek civil war, Tito's split, 1953 and 1956.
9. **The Middle East**: Israel in 1948, Suez in 1956, Syria's independence from whoever holds it.
10. **The atomic race and Stalin's death**: the Soviet bomb raising tension, a successor and a thaw.

Countries to restore for the independences of 1956-61: **`SUD`, `CYP`, `KWT`, `SOM`, `MAD`**.

### The unhistorical branches

To be designed to the same level of detail as the historical end of the war, region by region:

- **Axis victory or peace**: resistance in the Reichskommissariate and the Caucasus, a German-Japanese split, a beaten
  Britain decolonised.
- **Soviet collapse**: a Siberian rump, Japan in the Far East, the Caucasus released.
- **A Soviet rush to the Atlantic**.
- **The West keeping Germany whole**: grievance and a Berlin crisis.
- **Japan never surrendering**: a Pacific armistice, Japan's puppets decolonised.
- **Britain lost, or the USA neutral**: the dominions or the USA leading, early Indian and Egyptian independence.
- **Early nuclear war**: an armistice chance with each bomb.
- **China communist early, or never**.

**Operation Unthinkable / a third world war** is a branch for players: a decision for the USA or Britain (and a Soviet
mirror), with a low chance for the AI, a war that is not limited, and the armistice layer to end it.
