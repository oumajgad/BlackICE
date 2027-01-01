"""Data files against their schemas: an order of battle, the order of a model's levels, and
what a schema can declare and include."""

import json
import os
import shutil
import tempfile
import unittest

from bicevalidator import rules, runner
from bicevalidator.declarations import Declarations, tech_files
from bicevalidator.schemas import Registry, SchemaError
from bicevalidator.session import Session

from .helpers import TinyMod, dedent

OOB = dedent("""
    corps = {
        name = "First"
        location = 1
        division = {
            name = "Nested, so no location needed"
            regiment = { type = infantry_brigade historical_model = 0 }
            regment = { type = infantry_brigade }
        }
    }
    division = {
        name = "Thrown away"
        regiment = { type = made_up_brigade historical_model = 0 }
    }
    military_construction = {
        country = GER
        is_prioritized = yes
        infantry_brigade = {
            name = "Built"
            strength = 100
            model = { 1 2 }
        }
    }
    unit_deployment = {
        air = { name = "Pooled, so no base needed" wing = { type = infantry_brigade } }
    }
    """)

# Two technology files whose order depends on comparing names in lower case: `B_late`
# sorts after `a_early` that way, and before it when upper case comes first.
TECH_A = "early_tech = { infantry_brigade = { soft_attack = 1 } }\n"
TECH_B = "late_tech = { infantry_brigade = { hard_attack = 1 } }\n"


class OobTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.mod.write("technologies/a_early.txt", TECH_A)
        cls.mod.write("technologies/B_late.txt", TECH_B)
        cls.mod.write("history/units/test.txt", OOB)
        result = runner.run(cls.mod.root, [rules.CODE], workers=1)
        cls.found = [(d.rule, d.message) for d in result.diagnostics
                     if d.file == "history/units/test.txt"]

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def has(self, rule, fragment):
        return any(r == rule and fragment in m for r, m in self.found)

    def test_a_refused_block_and_a_refused_value_are_told_apart(self):
        self.assertTrue(self.has("BV301", "`regment`"))
        self.assertTrue(self.has("BV308", "`strength`"))
        self.assertTrue(self.has("BV308", "`is_prioritized`"))

    def test_only_a_top_level_formation_needs_a_location(self):
        located = [m for r, m in self.found if r == "BV304"]
        self.assertEqual(located, ["`division` has no `location`"])

    def test_names_are_checked(self):
        self.assertTrue(self.has("BV306", "Unit type `made_up_brigade` does not exist"))

    def test_a_model_is_held_to_its_unit_types_technologies(self):
        self.assertFalse(self.has("BV307", ""))

    def test_the_technologies_are_read_in_lower_case_name_order(self):
        self.assertEqual(tech_files(self.mod.root),
                         ["technologies/a_early.txt", "technologies/B_late.txt",
                          "technologies/infantry.txt"])
        decl = Declarations(self.mod.root)
        self.assertEqual(decl.unit_techs["infantry_brigade"], ["early_tech", "late_tech"])

    def test_only_the_keys_a_loader_takes_are_coloured(self):
        session = Session(self.mod.root)
        parsed = session.parse(OOB)
        lines = OOB.split("\n")
        coloured = {lines[line - 1][col - 1:col - 1 + length]
                    for line, col, length in session.navigator.data_keys(
                        "history/units/test.txt", parsed)}
        self.assertTrue({"corps", "name", "location", "division", "regiment", "type",
                         "historical_model", "military_construction", "model",
                         "unit_deployment"} <= coloured)
        # A misspelt key, a refused one and a unit type used as a key are not.
        self.assertFalse({"regment", "strength", "is_prioritized", "infantry_brigade"} & coloured)
        self.assertEqual(session.navigator.data_keys("events/a.txt", parsed), [])

    def test_the_editor_names_each_level(self):
        session = Session(self.mod.root)
        parsed = session.parse(OOB)
        nav = session.navigator
        lines = OOB.split("\n")
        line = next(i for i, text in enumerate(lines, 1) if "model = { 1 2 }" in text)
        two = lines[line - 1].index("2 }") + 1
        hints = nav.model_hints(parsed, 1, 100)
        self.assertEqual([(l, t) for l, _, t in hints], [(line, "early_tech"), (line, "late_tech")])
        target = nav.target("history/units/test.txt", parsed, line, two)
        self.assertEqual(target.what, "model level")
        text = nav.hover(target)
        self.assertIn("Level 2 of `late_tech`", text)
        self.assertIn("hard_attack = 1", text)
        model = nav.model_at(parsed, line, lines[line - 1].index("model") + 2)
        self.assertEqual(nav.annotated_model(model, "\t"),
                         "{\n\t\t1\t# 1 early_tech\n\t\t2\t# 2 late_tech\n\t}")


LEADERS = dedent("""
    10 = {
        name = "Corporal" country = GER type = land skill = 1
        history = { 1936.1.1 = { rank = 1 } }
    }
    11 = {
        name = "Marshal" country = GER type = land skill = 3
        history = { 1930.1.1 = { rank = 2 } 1935.1.1 = { rank = 4 } 1940.1.1 = { rank = 2 } }
    }
    12 = {
        name = "Late" country = GER type = land skill = 2
        history = { 1939.1.1 = { rank = 3 } }
    }
    13 = {
        name = "Admiral" country = GER type = sea skill = 1
        history = { 1936.1.1 = { rank = 1 } }
    }
    14 = {
        name = "Briton" country = ENG type = land skill = 1
        history = { 1936.1.1 = { rank = 2 } }
    }
    15 = {
        name = "General" country = GER type = land skill = 2
        history = { 1936.1.1 = { rank = 2 } }
    }
    """)

START_OOB = dedent("""
    corps = {
        name = "Led by a corporal"
        location = 1
        leader = 10
        division = { name = "Led by one not in service" leader = 12 }
        division = { name = "Led by an admiral" leader = 13 }
        division = { name = "Led by a Briton" leader = 14 }
        division = { name = "Led by nobody that exists" leader = 99 }
    }
    army = {
        name = "Led by the corporal again"
        location = 2
        leader = 10
    }
    """)

# Loaded only by load_oob, at a date nothing knows: a leader is taken at the rank he holds
# once in service, and his country is not asked.
LATER_OOB = dedent("""
    corps = { name = "Late, once in service" location = 1 leader = 12 }
    army = { name = "Briton" location = 1 leader = 14 }
    """)


class OpenHoiTest(unittest.TestCase):
    """What OpenHOI3 reads in its enhanced mode and the original drops: reported as the
    original sees it, said to be OpenHOI3's, unless validator.json's `openhoi` is on - and
    then a block key of its own only in the folder the original never opens."""

    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.mod.write("common/triggered_modifiers.txt", dedent("""
            corps_limit = {
                potential = { tag = GER }
                trigger = { tag = GER }
                corps_unit_limit = 1
                army_unit_limt = 1
            }
            """))
        cls.mod.write("common/buildings.txt",
                      "oil_refinery = { cost = 1 time = 1 refinery_capacity = 20 }\n")
        element = dedent("""
            guiTypes = {
                iconType = {
                    name = "panel"
                    built_in = { style = panel size = { x = 10 y = 10 } color = { 0 255 0 } }
                }
            }
            """)
        cls.mod.write("interface/openhoi/page.gui",
                      element + "openhoi_unscaled = { panel }\n")
        cls.mod.write("interface/page.gui", element)
        cls.mod.write("common/openhoi_enhanced.txt",
                      "without = { southern_seasons }\nwithot = { debt_repaid }\n"
                      "with = { sub_surprise_per_ship }\n"
                      "lua_encoding = \"game\"\n")
        cls.mod.write("common/openhoi_headless.txt", dedent("""
            player = GER
            decisions = { Black_ICE }
            decisions = { taken = yes }
            answers = {
                48957 = "Normal"
                50179 = 3
                not_an_id = "Normal"
                50180 = { Normal }
            }
            watch = GER
            choices = { 50179 48957 }
            answer = { 1 = 1 }
            """))
        cls.mod.write("decisions/grouped.txt", dedent("""
            diplomatic_decisions = {
                grouped_one = {
                    openhoi_category = economy
                    potential = { tag = GER }
                    allow = { tag = GER }
                    effect = { add_country_modifier = { name = real_modifier duration = 5 } }
                }
                grouped_two = {
                    openhoi_category = { economy }
                    openhoi_categry = economy
                    potential = { tag = GER }
                    allow = { tag = GER }
                    effect = { add_country_modifier = { name = real_modifier duration = 5 } }
                }
            }
            """))
        cls.mod.write("interface/openhoi/decision_categories.txt", dedent("""
            group_quiet_at_bottom = yes
            fallback_category = misc
            category = { id = economy collapsed = yes }
            category = { id = war colapsed = yes }
            category = { id = late collapsed = perhaps }
            quiet_at_bottom = yes
            """))
        # A file of OpenHOI3's there that has no schema is read for its brackets alone.
        cls.mod.write("interface/openhoi/builtin_styles.txt", "mine = { fill = { 1 2 3 } }\n")
        cls.found = {}
        for openhoi in (False, True):
            result = runner.run(cls.mod.root, [rules.CODE], workers=1, openhoi=openhoi)
            cls.found[openhoi] = [(d.file, d.rule, d.message, d.hint)
                                  for d in result.diagnostics
                                  if d.file.startswith(("common/", "interface/", "decisions/"))]

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def about(self, openhoi, fragment):
        return [f for f in self.found[openhoi] if fragment in f[2]]

    def test_off_each_is_the_originals_finding_told_apart_from_a_typo(self):
        (limit,) = self.about(False, "`corps_unit_limit`")
        self.assertEqual(limit[1], "BV308")
        self.assertIn("is OpenHOI3's", limit[3])
        self.assertIn('"openhoi": true', limit[3])
        (typo,) = self.about(False, "`army_unit_limt`")
        self.assertNotIn("OpenHOI3", typo[3])
        self.assertNotIn("Did you mean", typo[3])
        self.assertEqual(len(self.about(False, "`built_in`")), 2)
        self.assertEqual(len(self.about(False, "`openhoi_unscaled`")), 1)

    def test_off_the_enhanced_modes_file_is_not_read(self):
        self.assertEqual([f for f in self.found[False]
                          if f[0] == "common/openhoi_enhanced.txt"], [])

    def test_on_they_are_known_where_openhoi3_reads_them(self):
        self.assertEqual(self.about(True, "`corps_unit_limit`"), [])
        (typo,) = self.about(True, "`army_unit_limt`")
        self.assertIn("Did you mean `army_unit_limit`?", typo[3])
        self.assertEqual(self.about(True, "`openhoi_unscaled`"), [])
        (outside,) = self.about(True, "`built_in`")
        self.assertEqual(outside[0], "interface/page.gui")
        self.assertIn("only in `interface/openhoi/**/*.gui`", outside[3])

    def test_a_kind_of_openhoi3s_is_known_on_a_building_too(self):
        (off,) = self.about(False, "`refinery_capacity`")
        self.assertEqual(off[0], "common/buildings.txt")
        self.assertIn("is OpenHOI3's", off[3])
        self.assertEqual(self.about(True, "`refinery_capacity`"), [])

    def test_on_the_enhanced_modes_file_is_checked(self):
        found = [(r, m) for f, r, m, _ in self.found[True]
                 if f == "common/openhoi_enhanced.txt"]
        self.assertEqual(found, [("BV308", "`withot` is not a key of this file")])

    def test_off_the_headless_set_up_is_not_read(self):
        self.assertEqual([f for f in self.found[False]
                          if f[0] == "common/openhoi_headless.txt"], [])

    def test_on_the_headless_set_up_is_checked(self):
        # A second `decisions` list and an option given by its place are fine; what
        # OpenHOI3's reader would report and ignore is found here too.
        found = sorted((r, m) for f, r, m, _ in self.found[True]
                       if f == "common/openhoi_headless.txt")
        self.assertEqual(found, [
            ("BV303", "`50180` expects a word or quoted text, not a block"),
            ("BV303", "`taken` in `decisions`, which holds a list of text"),
            ("BV308", "`answer` is not a key of this file"),
            ("BV308", "`not_an_id` is neither a key of `answers` nor a number"),
        ])

    def test_off_a_decisions_group_is_the_originals_finding_told_apart_from_a_typo(self):
        one, block = self.about(False, "`openhoi_category`")
        for found in (one, block):
            self.assertEqual(found[:2], ("decisions/grouped.txt", "BV104"))
            self.assertIn("is OpenHOI3's", found[3])
            self.assertIn('"openhoi": true', found[3])
        self.assertIn("skips the key and its value", one[3])
        self.assertIn("does not step over a block", block[3])
        (typo,) = self.about(False, "`openhoi_categry`")
        self.assertNotIn("OpenHOI3", typo[3])

    def test_on_a_decisions_group_is_known_and_takes_one_word(self):
        (block,) = self.about(True, "`openhoi_category`")
        self.assertEqual(block[:3], ("decisions/grouped.txt", "BV105",
                                     "`openhoi_category` expects one word, not a block"))
        (typo,) = self.about(True, "`openhoi_categry`")
        self.assertEqual(typo[1], "BV104")

    def test_off_the_decision_lists_groups_are_not_read(self):
        self.assertEqual([f for f in self.found[False]
                          if f[0].startswith("interface/openhoi/") and f[0].endswith(".txt")], [])

    def test_on_the_decision_lists_groups_are_checked(self):
        found = sorted((r, m) for f, r, m, _ in self.found[True]
                       if f == "interface/openhoi/decision_categories.txt")
        self.assertEqual(found, [
            ("BV303", "`collapsed` expects yes or no, not `perhaps`"),
            ("BV308", "`colapsed` is not a key of `category`"),
            ("BV308", "`quiet_at_bottom` is not a key of this file"),
        ])
        self.assertEqual([f for f in self.found[True]
                          if f[0] == "interface/openhoi/builtin_styles.txt"], [])

    def test_the_switch_is_kept_in_validator_json(self):
        from bicevalidator.config import Config
        path = os.path.join(self.mod.root, "validator.json")
        config = Config.load(path)
        self.assertFalse(config.openhoi)
        config.openhoi = True
        config.save()
        self.assertTrue(Config.load(path).openhoi)


class DecimalsTest(unittest.TestCase):
    """BV314: TokenToFixedPoint keeps every digit after the point, so a unit figure of more
    than three decimals is read too large. A modifier's reader cuts to three, so it is not."""

    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.mod.write("units/tank.txt", dedent("""
            tank = {
                type = land
                build_cost_ic = 0.3375
                soft_attack = 1.25
                plains = { attack = -0.0500 }
                extra_amphibious_defence = { infantry_brigade = 0.12345 }
            }
            """))
        cls.mod.write("technologies/size.txt", dedent("""
            size_tech = {
                tank = { build_cost_ic = -0.3375 }
                infantry_brigade = { hard_attack = 0.125 }
            }
            """))
        cls.mod.write("common/static_modifiers.txt",
                      "war = { national_unity = -0.0025 }\n")
        result = runner.run(cls.mod.root, [rules.CODE], workers=1)
        cls.found = [(d.file, d.message, d.hint) for d in result.diagnostics
                     if d.rule == "BV314"]

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def test_unit_files_technologies_and_adjusters(self):
        self.assertEqual(sorted(m for _, m, _ in self.found), [
            "`attack = -0.0500` is read as -0.5",
            "`build_cost_ic = -0.3375` is read as -3.375",
            "`build_cost_ic = 0.3375` is read as 3.375",
            "`infantry_brigade = 0.12345` is read as 12.345"])

    def test_the_hint_rounds_to_three(self):
        hints = {m: h for _, m, h in self.found}
        self.assertIn("`0.338`", hints["`build_cost_ic = 0.3375` is read as 3.375"])
        self.assertIn("`-0.338`", hints["`build_cost_ic = -0.3375` is read as -3.375"])
        self.assertIn("`-0.05`", hints["`attack = -0.0500` is read as -0.5"])

    def test_the_reader(self):
        from bicevalidator.checks.data import token_to_fixed_point
        for text, read in (("0.5", 500), ("1.25", 1250), ("2", 2000), ("-1.5", -1500),
                           ("-0.5", -500), ("0.3375", 3375), ("0.0025", 25),
                           ("1.0001", 1001), (".5", 500), ("-0.0500", -500)):
            self.assertEqual(token_to_fixed_point(text), read, text)


class LeaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.mod.write("common/bookmarks.txt", "bookmark = { name = X date = 1936.1.1 }\n")
        cls.mod.write("history/countries/GER - Germany.txt", 'capital = 1\noob = "GER_1936.txt"\n')
        cls.mod.write("history/leaders/GER.txt", LEADERS)
        cls.mod.write("history/units/GER_1936.txt", START_OOB)
        cls.mod.write("history/units/later.txt", LATER_OOB)
        result = runner.run(cls.mod.root, [rules.CODE], workers=1)
        cls.found = [(d.file, d.rule, d.message) for d in result.diagnostics
                     if d.rule in ("BV306", "BV309", "BV310", "BV311", "BV312", "BV313")]

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def messages(self, rule, file):
        return [m for f, r, m in self.found if r == rule and f == file]

    def test_rank_is_the_one_the_game_gives(self):
        start = self.messages("BV309", "history/units/GER_1936.txt")
        self.assertIn('Corporal (10) is rank 1, and the corps Led by a corporal wants rank 2',
                      start)
        # His history's 1939 rank 3 is not his on the start date: he has none until then.
        self.assertIn('Late (12) is rank 0 until 1939.1.1, then rank 1, and the division Led '
                      'by one not in service wants rank 1', start)
        self.assertIn('Corporal (10) is rank 1, and the army Led by the corporal again wants '
                      'rank 3', start)
        # A file only load_oob loads takes him once in service - at rank 1, not 3.
        self.assertEqual(self.messages("BV309", "history/units/later.txt"),
                         ['Late (12) is rank 1 from 1939.1.1, and the corps Late, once in '
                          'service wants rank 2',
                          'Briton (14) is rank 2, and the army Briton wants rank 3'])

    def test_the_rank_is_exact(self):
        # The game puts only a rank 1 leader on a division: one above it is reported too.
        self.assertIn('Briton (14) is rank 2, and the division Led by a Briton wants rank 1',
                      self.messages("BV309", "history/units/GER_1936.txt"))

    def test_arm_country_twice_and_missing(self):
        start = "history/units/GER_1936.txt"
        self.assertEqual(self.messages("BV310", start),
                         ["Admiral (13) is a sea leader, and the division Led by an admiral "
                          "wants a land one"])
        self.assertEqual(self.messages("BV311", start),
                         ["Briton (14) is ENG's leader, and this order of battle is GER's"])
        self.assertEqual(self.messages("BV311", "history/units/later.txt"), [])
        self.assertEqual(self.messages("BV312", start),
                         ["Corporal (10) is given to the army Led by the corporal again here, "
                          "after the corps Led by a corporal on line 1"])
        self.assertEqual(self.messages("BV306", start), ["Leader `99` does not exist"])

    def test_ranks_the_history_writes_and_the_game_does_not_apply(self):
        self.assertEqual(self.messages("BV313", "history/leaders/GER.txt"),
                         ["Rank 2 on 1940.1.1 is never applied to leader 11",
                          "Leader 12's first rank is 3, on 1939.1.1; the game puts him in "
                          "service that day at rank 1"])

    def test_the_editor_names_ids_and_offers_leaders(self):
        session = Session(self.mod.root)
        nav = session.navigator
        rel = "history/units/GER_1936.txt"
        parsed = session.parse(START_OOB)
        names = {(line, name) for line, _, name in nav.id_names(rel, parsed, 1, 100)}
        self.assertIn((4, "Corporal, rank 1"), names)
        self.assertIn((5, "Late, rank 0 until 1939.1.1, then rank 1"), names)
        line = START_OOB.split("\n")[4]
        target = nav.target(rel, parsed, 5, line.index("12") + 1)
        self.assertEqual(target.what, "leader")
        text = nav.hover(target)
        self.assertIn("**Late** — leader 12 of GER", text)
        self.assertIn("as GER's history loads this file on 1936.1.1", text)
        self.assertIn("the game applies only the first after the start, and as rank 1", text)
        self.assertEqual([(p.file, p.line) for p in nav.definitions(target)],
                         [("history/leaders/GER.txt", 9)])
        # In the army, after `leader = `: GER's land leaders of rank 3 first - there are none -
        # then the nearest, free ones before those the file already uses (10 and 12), the
        # other arm last - and only GER's, since GER's history loads the file.
        line = START_OOB.split("\n")[12]
        items, _ = nav.completions(rel, parsed, 13, line.index("10") + 1)
        self.assertEqual([i.label for i in items], ["11", "15", "10", "12", "13"])
        self.assertIn("Marshal, GER land, rank 4", items[0].detail)


class FittedLeaderTest(unittest.TestCase):
    """With BiceLib fitting an order of battle's leaders, BV309 is left only for another
    country's."""

    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.mod.write("common/bookmarks.txt", "bookmark = { name = X date = 1936.1.1 }\n")
        cls.mod.write("history/countries/GER - Germany.txt", 'capital = 1\noob = "GER_1936.txt"\n')
        cls.mod.write("history/leaders/GER.txt", LEADERS)
        cls.mod.write("history/units/GER_1936.txt", START_OOB)
        cls.mod.write("history/units/later.txt", LATER_OOB)
        cls.mod.write("script/bicelib_lua.lua",
                      "-- BiceLib.Leaders.activateCtrlUnassignSelected()\n"
                      "BiceLib.Leaders.activateOobLeaderRanks()\n")
        result = runner.run(cls.mod.root, [rules.CODE], workers=1)
        cls.found = [(d.file, d.rule, d.message, d.hint) for d in result.diagnostics
                     if d.rule == "BV309"]

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def test_only_another_countrys_leader_is_left(self):
        self.assertEqual([m for f, _, m, _ in self.found],
                         ['Briton (14) is rank 2, and the division Led by a Briton wants rank 1'])
        self.assertIn("leaves another country's leader as he is", self.found[0][3])

    def test_the_editor_follows_the_call(self):
        # The language server hands a changed bicelib_lua.lua to files_changed; BV309 has to
        # come and go with the call without a restart.
        session = Session(self.mod.root)
        rel = "history/units/GER_1936.txt"

        def corporal():
            return [d for d in session.check_text(rel, START_OOB)
                    if d.rule == "BV309" and d.message.startswith("Corporal (10)")]

        self.assertEqual(corporal(), [])
        try:
            self.mod.write("script/bicelib_lua.lua", "-- nothing switched on\n")
            self.assertTrue(session.files_changed(["script/bicelib_lua.lua"]))
            self.assertNotEqual(corporal(), [])
        finally:
            self.mod.write("script/bicelib_lua.lua",
                           "BiceLib.Leaders.activateOobLeaderRanks()\n")
        self.assertTrue(session.files_changed(["script/bicelib_lua.lua"]))
        self.assertEqual(corporal(), [])

    def test_a_call_in_a_comment_does_not_count(self):
        self.mod.write("script/bicelib_lua.lua",
                       "-- BiceLib.Leaders.activateOobLeaderRanks()\n")
        try:
            result = runner.run(self.mod.root, [rules.CODE], workers=1)
            found = [d for d in result.diagnostics if d.rule == "BV309"]
            self.assertIn("Corporal (10) is rank 1, and the corps Led by a corporal wants "
                          "rank 2", [d.message for d in found])
            self.assertTrue(any("activateOobLeaderRanks()` in script/bicelib_lua.lua would"
                                in d.hint for d in found))
        finally:
            self.mod.write("script/bicelib_lua.lua",
                           "BiceLib.Leaders.activateOobLeaderRanks()\n")


class HistoryRankTest(unittest.TestCase):
    """With BiceLib putting a leader in service at his history's first rank, BV313 is left
    only for a later rank, and every rank the validator works out follows it."""

    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.mod.write("common/bookmarks.txt", "bookmark = { name = X date = 1936.1.1 }\n")
        cls.mod.write("history/countries/GER - Germany.txt", 'capital = 1\noob = "GER_1936.txt"\n')
        cls.mod.write("history/leaders/GER.txt", LEADERS)
        cls.mod.write("history/units/GER_1936.txt", START_OOB)
        cls.mod.write("history/units/later.txt", LATER_OOB)
        cls.mod.write("script/bicelib_lua.lua", "BiceLib.Leaders.activateHistoryLeaderRanks()\n")
        result = runner.run(cls.mod.root, [rules.CODE], workers=1)
        cls.found = [(d.file, d.rule, d.message) for d in result.diagnostics
                     if d.rule in ("BV309", "BV313")]

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def messages(self, rule, file):
        return [m for f, r, m in self.found if r == rule and f == file]

    def test_only_a_later_rank_is_left(self):
        self.assertEqual(self.messages("BV313", "history/leaders/GER.txt"),
                         ["Rank 2 on 1940.1.1 is never applied to leader 11"])

    def test_he_comes_into_service_at_his_historys_rank(self):
        self.assertIn('Late (12) is rank 0 until 1939.1.1, then rank 3, and the division Led '
                      'by one not in service wants rank 1',
                      self.messages("BV309", "history/units/GER_1936.txt"))
        self.assertIn('Late (12) is rank 3 from 1939.1.1, and the corps Late, once in service '
                      'wants rank 2', self.messages("BV309", "history/units/later.txt"))

    def test_the_editor_follows_the_call(self):
        session = Session(self.mod.root)
        rel = "history/leaders/GER.txt"

        def first_ranks():
            return [d for d in session.check_text(rel, LEADERS)
                    if d.rule == "BV313" and "first rank" in d.message]

        self.assertEqual(first_ranks(), [])
        try:
            self.mod.write("script/bicelib_lua.lua", "-- nothing switched on\n")
            self.assertTrue(session.files_changed(["script/bicelib_lua.lua"]))
            self.assertEqual(len(first_ranks()), 1)
        finally:
            self.mod.write("script/bicelib_lua.lua",
                           "BiceLib.Leaders.activateHistoryLeaderRanks()\n")
        self.assertTrue(session.files_changed(["script/bicelib_lua.lua"]))
        self.assertEqual(first_ranks(), [])


class SchemaFeaturesTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="bicevalidator-schemas-")
        self.mod = TinyMod()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)
        self.mod.close()

    def schema(self, name, data):
        with open(os.path.join(self.folder, name + ".json"), "w", encoding="utf-8") as handle:
            json.dump(data, handle)

    def test_declared_names_and_included_blocks(self):
        self.schema("traits", {
            "kind": "traits", "files": ["common/traits.txt"],
            "declares": [{"kind": "trait", "depth": 0}],
            "blocks": {"file": {"open": True}, "shared": {
                "confidence": "confirmed",
                "keys": {"skill": {"value": "integer"}}}}})
        self.schema("leaders", {
            "kind": "leaders", "files": ["history/leaders/*.txt"],
            "blocks": {"file": {"confidence": "confirmed", "patterns": [
                {"match": "integer", "value": "block:leader", "repeat": True}]},
                "leader": {"confidence": "confirmed", "include": ["traits:shared"],
                           "keys": {"traits": {"value": "list:name:trait"}}}}})
        self.mod.write("common/traits.txt", "brave = { }\nclever = { }\n")
        self.mod.write("history/leaders/GER.txt",
                       "1 = { skill = 3 traits = { brave stupid } }\n2 = { skil = 1 }\n")
        os.environ["BICEVALIDATOR_SCHEMAS"] = self.folder
        try:
            result = runner.run(self.mod.root, [rules.CODE], workers=1)
        finally:
            del os.environ["BICEVALIDATOR_SCHEMAS"]
        found = {(d.rule, d.message) for d in result.diagnostics
                 if d.file == "history/leaders/GER.txt"}
        self.assertEqual(found, {("BV306", "Trait `stupid` does not exist"),
                                 ("BV308", "`skil` is not a key of `2`")})

    def test_a_key_of_openhois_counts_only_where_it_is_read(self):
        self.schema("gui", {"kind": "gui", "files": ["interface/**/*.gui"], "blocks": {
            "file": {"confidence": "confirmed", "keys": {
                "a": {"value": "integer"},
                "b": {"value": "integer", "engine": "openhoi",
                      "files": ["interface/openhoi/**/*.gui"]}}}}})
        self.mod.write("interface/openhoi/x.gui", "a = 1\nb = 2\n")
        self.mod.write("interface/y.gui", "b = 2\n")
        found = {}
        for openhoi in (False, True):
            os.environ["BICEVALIDATOR_SCHEMAS"] = self.folder
            try:
                result = runner.run(self.mod.root, [rules.CODE], workers=1, openhoi=openhoi)
            finally:
                del os.environ["BICEVALIDATOR_SCHEMAS"]
            found[openhoi] = {(d.file, d.rule) for d in result.diagnostics
                              if d.file.startswith("interface/")}
        self.assertEqual(found[False], {("interface/openhoi/x.gui", "BV308"),
                                        ("interface/y.gui", "BV308")})
        self.assertEqual(found[True], {("interface/y.gui", "BV308")})

    def test_a_broken_schema_says_where(self):
        self.schema("broken", {"kind": "broken", "files": ["x.txt"],
                               "blocks": {"file": {"keys": {"a": {"value": "block:nowhere"}}}}})
        with self.assertRaises(SchemaError) as raised:
            Registry([self.folder])
        self.assertIn("nowhere", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
