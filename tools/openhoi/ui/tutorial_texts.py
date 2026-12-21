# The BlackICE tutorial's texts, laid out for reading: the mod's Introduction/Help events' words (EVTDESC<id> in
# localisation/events.csv) broken into paragraphs, lists and short headings, their typos mended. Written into
# localisation/openhoi/bice.csv as OPENHOI_BICE_TUT_TEXT_<id> by write_tutorial_texts(); the tutorial's page
# (script/openhoi/windows/bice/tutorial.lua) takes them before the events' own. In the text: a blank line parts two
# paragraphs, a line starting "- " is a list item, a short line ending ":" a heading.

TEXTS = {
    61001: """In BlackICE, ministers do not only give flat effects: they are now also responsible for your country's civilian and war economy.

From time to time, depending on the ministers you choose for each post, you gain buildings that cannot normally be built.

One minister of the right type is enough to get the matching building. Several ministers for the same building increase the amount gained.

The national focus you choose also changes how often the bonus comes.""",

    61006: """Each building, and the minister types that give it:

- Training Base: General Staffer, School of Psychology
- Heavy Industry: Silent Workhorse, Administrative Genius
- Small Arms Factory: Old General, Infantry Proponent, Military Entrepreneur, School of Mass Combat, Guns and Butter Doctrine
- Artillery Factory: Old General, Military Entrepreneur, School of Fire Support, Guns and Butter Doctrine
- Manufacturing Plant: Military Entrepreneur, Logistics Specialist
- Tank Factory: Tank Proponent, Armoured Spearhead Doctrine
- Automotive Factory: School of Manoeuvre, Logistics Specialist
- Capital Shipyard: Old Admiral, Battle Fleet Proponent, Decisive Naval Battle Doctrine
- Medium Shipyard: Old Admiral, Battle Fleet Proponent, Open Seas Doctrine
- Small Shipyard: Open Seas Doctrine
- Submarine Shipyard: Submarine Proponent, Indirect Approach Doctrine
- Light Aircraft Factory: Old Air Marshal, Single Engine Aircraft Proponent, Air Superiority Proponent, Air Superiority Doctrine, Naval Aviation Doctrine, Army Aviation Doctrine
- Medium Aircraft Factory: Twin Engine Aircraft Proponent, Vertical Envelopment Doctrine, Naval Aviation Doctrine, Army Aviation Doctrine
- Heavy Aircraft Factory: Strategic Air Proponent, Carpet Bombing Doctrine
- Radar Station: Air Superiority Proponent
- Research Lab: Biased Intellectual, Silent Lawyer, Theoretical Scientist
- Resource Buildings: Resource Industrialist
- Rail Terminus: Logistics Specialist
- Hospital: Man of the People, School of Psychology""",

    61008: """BlackICE adds a new minister, the Science Minister. Each one boosts your research according to their speciality.

- Theoretical Scientist: no direct benefit, but builds Research Centers over time.
- Research Specialist: a direct bonus to research, but builds no Research Centers.
- Technical Specialist: a bonus to available leadership rather than to research.
- The other types are specialists in one field, and passively produce technological progress in it.

Specialist Science Ministers will also ask, through an event, for a bigger budget, which lets them progress faster in their speciality.""",

    61004: """In BlackICE, provinces hold many new buildings with economic, political and combat effects.

Defence:
- Coastal Fort, Beach Defenses: defence against naval invasions
- Pill Box, Fortress: defence in land combat

Industry and resources:
- Heavy Industry: +25% province industry per level (8 industry and 4 Heavy Industry give 16 IC)
- Metal Mine: more metal from the province
- Coalfield: more energy from the province
- Rares Extraction: more rare materials from the province
- Oil Rig: more oil from the province
- Petroleum Refinery: a better oil-to-fuel ratio (the oil turned into fuel each day is half your total IC)
- Manufacturing Plant: more supplies produced, nationwide
- Shipyards and Factories: cheaper units of their kind (see the Industry tab of the Technology screen). They give nothing in a province that is not a core.

Support:
- Training Base: more officers recruited
- Research Center: better research efficiency
- Hospital: more casualties trickle back
- Police Center: less revolt risk in the province and around it
- Rail Terminus: more supply throughput, nationwide

The land itself:
- Desperate Defense: provinces that will resist hard in combat
- Weather: some weather makes a province easier to defend. It changes with the seasons, and in wartime events tell you when it changes around the world.""",

    50922: """Strategic resources are crucial to every nation's military production. If you lack them, other nations may sell them to you. If you have them, there is much money to be made exporting them.

- A trade deal lasts 1 year and costs 2,000 money, half that between allies.
- Each 200 IC needs one level of a resource to avoid penalties. Below 100 IC there are none.
- Puppets hand their surplus to their master, who may sell it on.
- As with ordinary trades, accepting or declining a resource trade changes relations.

Ship build speed:
- Vickers Steel: Copper
- Cemented Armour: Chromite and Manganese
- Special Treatment Steel: Chromite and Nickel

Armour build speed:
- Chromite, Manganese and Molybdenum

Each resource:
- Zinc: +metal, +supplies
- Tungsten: +hard attack, +rares, -supplies
- Rubber: +movement speed, +supply throughput
- Nickel: +rares
- Molybdenum: +rares, +tank build speed
- Manganese: +metal, +tank build speed
- Copper: +supplies
- Chromite: +IC efficiency, +rares
- Aluminium: +air build speed
- Gold: monthly profits, more with a Finance Ministry""",

    61007: """In BlackICE, turning energy into oil (coal liquefaction) is off at the start. In real life the process was very complicated and not readily available on an industrial scale.

At war, it can be switched on through Autarky events. Nations that had invested heavily in it, such as Germany, get it through events before the war.

Once it is on, its conversion ratio improves as usual through a technology in the Industry tab.""",

    61000: """In BlackICE, unit training works a little differently.

As in the base game, the training law sets how much experience new units start with. What changed is how fast units reinforce: the penalties and bonuses are much larger, so with Advanced or Specialist training, strength comes back much more slowly.

As in reality, highly trained reinforcements take far longer to get. In a long war, and above all in long stretches of combat, you may not be able to keep Specialist or even Advanced training for long.""",

    61005: """In BlackICE, combined arms play a crucial role in combat, as they did in real life.

A division is built around one main brigade type, with support brigades that complement it and open up combined arms.

Combat support:
Most support brigades are combat brigades that improve the division's stats, from plain artillery to assault guns and armoured engineers.

Headquarters:
A division needs a headquarters brigade to use combined arms at all.

Transport:
Transport brigades give their own kind of combined arms, and change the division's softness and terrain modifiers.

Mixed support:
Mixed support brigades, regular, motorised or armoured, give their own kind of combined arms and improve the division's stats. What they are made of is chosen through events that fire as you research the technologies for them. The effect of each choice shows in the Special tab of the Technology screen.""",

    61012: """In BICE, how many units a Corps, an Army or an Army Group can hold depends on technology. The limit starts at 4, and technologies raise it through the war.

They are in the four doctrine categories. Each one's description says how much it raises the limit.

A change can take up to a week to apply.

This feature works only when BiceLib.dll is loaded.""",

    61003: """In BlackICE, ordinary transport ships cannot launch naval invasions. Only auxiliary vessels and landing craft can.

- Landing craft are researched.
- Auxiliary vessels can be requisitioned once a year while at war. They stand for all kinds of civilian ships, from fishing boats to merchantmen, so they are much more fragile and slower than warships.

The AI may still invade with ordinary transport ships.""",

    61011: """A port strike can now get a huge bonus to its mission efficiency, for one day.

To prepare one you need the 1939 Port Strike technology, carrier air groups or naval bombers, and to be at war. A decision then lets you prepare the strike.

- Preparing takes 30 days.
- After that you have 15 days to launch the attack. Miss them and the bonus is lost: you start again from scratch.
- After the attack, or when the 15 days run out, there is a 120-day wait before the next.
- Each further Port Strike technology cuts the wait by 10 days.""",

    61009: """These units can be dropped from the air:

- Headquarters (regular and unique)
- Paratroopers
- Commandos
- Airborne Mixed Support
- Airlanding Infantry
- Airborne Engineers
- Elite Light Infantry Battalion
- Gurkha Brigade
- Light Transport
- Motorcycle Recon
- Garrison Detachments
- Battle Commander
- Political Leaders
- Player Leader""",

    61010: """You can hand provinces controlled by you, your puppet or your ally to another country.

- Mark the country that will receive them: in the covert ops menu (in the province window, between the allied objectives and the resources), select its capital and choose "Mark country for province change". It can be you.
- Mark the provinces that will change hands, one at a time, with the covert ops menu again. Several at once does not work.
- Take the decision "Change province controller!".
- Some events fire: just press OK.""",
}


def write_tutorial_texts(root):
    """Puts the texts into localisation/openhoi/bice.csv, between their markers, replacing what was there."""
    import os
    path = os.path.join(root, 'localisation/openhoi/bice.csv')
    raw = open(path, 'rb').read().decode('cp1252')
    lines = raw.split('\r\n')
    begin, end = '#BEGIN tutorial texts (tools/openhoi/ui/tutorial_texts.py);;;;;;;;;;;;;x', '#END tutorial texts;;;;;;;;;;;;;x'
    if begin in lines:
        i, j = lines.index(begin), lines.index(end)
        del lines[i:j + 1]
    while lines and lines[-1] == '':
        lines.pop()
    block = [begin]
    for key, text in TEXTS.items():
        assert ';' not in text and '\\' not in text, key
        block.append(f'OPENHOI_BICE_TUT_TEXT_{key};' + text.replace('\n', '\\n') + ';;;;;;;;;;;;;x')
    block.append(end)
    lines += block + ['']
    open(path, 'wb').write('\r\n'.join(lines).encode('cp1252'))


if __name__ == '__main__':
    import sys
    write_tutorial_texts(sys.argv[1])
    print('wrote', len(TEXTS), 'texts')
