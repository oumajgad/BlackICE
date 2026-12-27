"""OpenHOI3's effects in events and decisions: the mod's docs/openhoi/README.md, *Effects of
OpenHOI3's own*."""

import unittest

from bicevalidator import lexer, parser, rules, runner, schema
from bicevalidator.checks.script import ScriptChecker
from bicevalidator.declarations import Declarations
from bicevalidator.guards import path_flags, path_guards
from bicevalidator.session import Session

from .helpers import DOCS, TinyMod, dedent
from .test_navigate import place

GOOD = """
    if = {
        limit = { controls = 1 }
        dissent = 1
        else = {
            if = { limit = { ai = yes } dissent = 2 }
        }
    }
    country_event = { id = 2 days = 30 }
    set_variable = { which = sum value = other }
    change_variable = { which = sum value = -1.5 }
    multiply_variable = { which = sum value = 2 }
    cap_variable = { which = sum min = 0 max = other }
    count_buildings = { which = other building = industry limit = { controlled_by = GER } }
    damage_stockpile = { resource = all share = 0.25 }
    1 = {
        damage_building = { building = all share = 0.5 }
        damage_building = { building = industry damage = 2 }
        damage_units = { strength = 0.3 organisation = 0.5 }
    }
    remove_unit = "1. Infanterie-Division"
    convert_brigade = { name = "A" type = infantry_brigade new_name = "B" strength = 0.5 organisation = 1 }
    upgrade_brigade = { name = "A" type = infantry_brigade progress = 0.5 }
    set_technology = { name = infantry_theory_tech level = sum }
    add_leader_trait = { leader = 1001 trait = logistics_wizard }
    remove_leader_trait = { leader = 1001 trait = logistics_wizard }
    change_leader_skill = { leader = 1001 value = -1 include_inactive = yes }
    change_leader_skill = { leader = all value = 1 }
    add_leader_trait = { leader = all trait = logistics_wizard include_inactive = yes }
    change_law = war_economy
    add_nukes = 2
    add_convoys = { transports = 10 escorts = 5 }
    load_oob_openhoi = { file = real_oob.txt relocate = { from = any trigger = { openhoi_days_sieged = 1 } to = 2 } }
"""


def event(option, ident=1):
    return "country_event = {\nid = %d\nis_triggered_only = yes\noption = {\nname = A\n%s\n}\n}\n" \
        % (ident, option)


class EffectsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        declared = Declarations(cls.mod.root)
        keywords = schema.Schema(DOCS)
        cls.on = ScriptChecker(keywords, declared, openhoi=True)
        cls.off = ScriptChecker(keywords, declared)

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def find(self, checker, option):
        src = lexer.decode("events/test.txt", event(dedent(option)).encode("cp1252"))
        return checker.check_events(src, parser.parse(src.text).root)

    def one(self, option):
        (found,) = self.find(self.on, option)
        return found.rule, found.message

    def test_every_effect_is_known_where_the_mod_is_played_on_openhoi3(self):
        self.assertEqual([(d.rule, d.message) for d in self.find(self.on, GOOD)], [])

    def test_every_block_has_its_keys_and_every_key_its_block(self):
        self.assertEqual(set(schema.OPENHOI_EFFECT_KEYS),
                         set(schema.OPENHOI_EFFECT_BLOCKS) | set(schema.OPENHOI_EFFECT_VALUES)
                         | {"if", schema.OPENHOI_LOAD_OOB})
        for fields, needs in schema.OPENHOI_EFFECT_BLOCKS.values():
            self.assertLessEqual({k for group in needs for k in group}, set(fields))

    def test_off_each_is_the_originals_finding_said_to_be_openhoi3s(self):
        found = self.find(self.off, GOOD)
        unknown = {d.message.split("`")[1] for d in found if d.rule == "BV101"}
        self.assertEqual(unknown, set(schema.OPENHOI_EFFECT_KEYS))
        self.assertTrue(all("OpenHOI3" in d.hint for d in found))
        self.assertEqual(sorted(d.rule for d in found if d.rule != "BV101"), ["BV105", "BV111"])

    def test_what_an_effect_does_nothing_without(self):
        self.assertEqual(self.one("damage_building = { building = industry }"),
                         ("BV111", "`damage_building` has no `damage` or `share`, so it does nothing"))
        self.assertEqual(self.one("if = { dissent = 1 }"),
                         ("BV111", "`if` has no `limit`, so its effects always happen"))

    def test_wrong_keys_and_values(self):
        self.assertEqual(self.one("add_convoys = { transport = 1 escorts = 1 }"),
                         ("BV111", "`transport` is not expected in `add_convoys`"))
        self.assertEqual(self.one("damage_stockpile = { resource = oil share = 1 }")[0], "BV105")
        self.assertEqual(self.one("set_variable = { which = x value = 1.2.3 }"),
                         ("BV105", "`value` expects a number or a variable's name, not `1.2.3`"))
        self.assertEqual(self.one("remove_unit = { name = x }")[0], "BV105")
        self.assertEqual(self.one("change_leader_skill = { leader = 1 value = 1 include_inactive = 2 }"),
                         ("BV105", "`include_inactive` expects yes or no, not `2`"))
        self.assertEqual(self.one('upgrade_brigade = { name = "A" type = infantry_brigade strength = 1 }')[0], "BV111")
        self.assertEqual(self.one("change_leader_skill = { leader = every value = 1 }"),
                         ("BV105", "`leader` expects a number or `all`, not `every`"))
        self.assertEqual(self.one("country_event = { id = 1 days = soon }")[0], "BV105")

    def test_script_inside_an_if_is_read(self):
        text = "if = { limit = { ai = yes made_up = 1 } dissent = 1 else = { made_up_too = 1 } }"
        self.assertEqual([d.message.split("`")[1] for d in self.find(self.on, text)],
                         ["made_up", "made_up_too"])

    def test_an_else_needs_its_if(self):
        self.assertEqual(self.one("else = { dissent = 1 }"), ("BV104", "`else` outside an `if`"))
        self.assertEqual(self.one("if = { limit = { ai = yes } else = { dissent = 1 } "
                                  "else = { dissent = 2 } }"), ("BV106", "`else` given twice"))


class EffectReferencesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        cls.text = event(dedent("""
            country_event = { id = 99 days = 3 }
            country_event = { id = 2 days = 3 }
            set_variable = { which = counted value = 1 }
            set_variable = { which = target value = counted }
            multiply_variable = { which = never_set value = 2 }
            set_technology = { name = infantry_theory_tech level = missing_level }
            set_technology = { name = no_such_tech level = 1 }
            convert_brigade = { name = "A" type = no_such_brigade }
            1 = { damage_building = { building = all share = 1 } }
            1 = { damage_building = { building = no_such_building share = 1 } }
            change_law = no_such_law
            """)) + event("set_variable = { which = lonely value = 1 }", 2)
        cls.mod.write("events/a.txt", cls.text)
        result = runner.run(cls.mod.root, [rules.REFERENCES], workers=1, openhoi=True)
        cls.found = {(d.rule, d.message) for d in result.diagnostics}

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def of(self, rule):
        return {m for r, m in self.found if r == rule}

    def test_events_that_come_later(self):
        self.assertEqual(self.of("BV201"), {"Event 99 does not exist"})
        self.assertNotIn("Event 2 is triggered only, and nothing fires it", self.of("BV213"))

    def test_names(self):
        self.assertEqual(self.of("BV211"), {"`no_such_tech` is not a declared technology",
                                            "`no_such_brigade` is not a declared unit type",
                                            "`no_such_building` is not a declared building",
                                            "`no_such_law` is not a declared law"})

    def test_variables_used_as_figures(self):
        self.assertEqual(self.of("BV215"), {"Variable `never_set` is used but never set",
                                            "Variable `missing_level` is used but never set"})
        self.assertEqual(self.of("BV216"), {"Variable `target` is set but never tested",
                                            "Variable `lonely` is set but never tested"})

    def test_the_editor_knows_them(self):
        nav = Session(self.mod.root).navigator
        parsed = nav.session.parse(self.text)
        line, col = place(self.text, "value = counted", 9)
        target = nav.target("events/a.txt", parsed, line, col)
        self.assertEqual((target.what, target.name), ("variable", "counted"))
        line, col = place(self.text, "no_such_building", 1)
        self.assertIsNone(nav.target("events/a.txt", parsed, line, col))


def decision(body):
    return "diplomatic_decisions = {\nbuy = {\n%s\n}\n}\n" % body


class DecisionAndConditionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = TinyMod()
        declared = Declarations(cls.mod.root)
        keywords = schema.Schema(DOCS)
        cls.on = ScriptChecker(keywords, declared, openhoi=True)
        cls.off = ScriptChecker(keywords, declared)

    @classmethod
    def tearDownClass(cls):
        cls.mod.close()

    def find(self, checker, body):
        src = lexer.decode("decisions/test.txt", decision(body).encode("cp1252"))
        return [(d.rule, d.message) for d in checker.check_decisions(src, parser.parse(src.text).root)]

    def asks(self, checker, condition):
        return self.find(checker, "allow = { %s }" % condition)

    def test_a_target(self):
        self.assertEqual(self.find(self.on, "target = { limit = { ai = yes } }"), [])
        self.assertEqual(self.find(self.on, "target = { limit = { made_up = 1 } }")[0][0], "BV101")
        self.assertEqual(self.find(self.on, "target = { ai = yes }"),
                         [("BV111", "`ai` is not expected in `target`"),
                          ("BV111", "`target` has no `limit`, so the decision is offered against "
                                    "every other country")])
        self.assertEqual(self.find(self.on, "target = GER")[0][0], "BV105")
        self.assertEqual(self.find(self.off, "target = { limit = { ai = yes } }"),
                         [("BV104", "`target` directly in a decision")])

    def test_check_variable(self):
        for good in ("which = a value = 1", "which = a min = 1 max = 5.5", "which = a max = other",
                     "which = a value = other", "which = a value = FROM.other",
                     "which = a min = this.other"):
            self.assertEqual(self.asks(self.on, "check_variable = { %s }" % good), [])
        self.assertEqual(self.asks(self.on, "check_variable = { which = a max = 1.2.3 }")[0][0], "BV105")
        self.assertEqual(self.asks(self.on, "check_variable = { which = a }")[0][0], "BV111")
        self.assertEqual(self.asks(self.off, "check_variable = { which = a min = 1 }"),
                         [("BV111", "`min` is not expected in `check_variable`")])
        self.assertEqual(self.asks(self.off, "check_variable = { which = a value = other }"),
                         [("BV105", "`value` expects a number, not `other`")])

    def test_lost_unit(self):
        self.assertEqual(self.asks(self.on, 'lost_unit = "Bismarck"'), [])
        self.assertEqual(self.asks(self.off, 'lost_unit = "Bismarck"')[0][0], "BV101")

    def test_the_editor_offers_them(self):
        nav = Session(self.mod.root).navigator
        nav.session.checker.openhoi = True
        for body, wanted in (("\nTHERE\n", "target"), ("target = {\nTHERE\n}", "limit"),
                             ("target = {\nlimit = {\nTHERE\n}\n}", "check_variable"),
                             ("allow = {\nTHERE\n}", "lost_unit")):
            text = decision(body)
            line, col = place(text, "THERE", 0)
            found = nav.completions("decisions/a.txt", nav.session.parse(text), line, col)
            self.assertIn(wanted, {c.label for c in (found[0] if isinstance(found, tuple) else found)})


class ScalingTest(unittest.TestCase):
    MODIFIERS = """
        labs = {
            trigger = { check_variable = { which = labs min = 1 } }
            scale_by = labs
            research_efficiency = { 1 = 0.02 10 = 0.2 }
            global_ic = 0.1
        }
        """
    ACTIONS = """
        on_monthly = { 100 = 1 }
        on_unit_lost = { 100 = 1 }
        on_province_captured = { 100 = 1 }
        """

    def run_on(self, modifiers, openhoi=True):
        mod = TinyMod()
        self.addCleanup(mod.close)
        mod.write("events/a.txt", event("set_variable = { which = counted value = 1 }"))
        mod.write("common/triggered_modifiers.txt", dedent(modifiers))
        mod.write("common/on_actions.txt", dedent(self.ACTIONS))
        result = runner.run(mod.root, workers=1, openhoi=openhoi)
        return [(d.rule, d.message) for d in result.diagnostics
                if d.file in ("common/triggered_modifiers.txt", "common/on_actions.txt") or d.rule == "BV216"]

    def test_known_where_the_mod_is_played_on_openhoi3(self):
        self.assertEqual(self.run_on(self.MODIFIERS.replace("= labs", "= counted")), [])

    def test_off_they_are_not(self):
        found = self.run_on(self.MODIFIERS, openhoi=False)
        text = " ".join(m for _, m in found)
        for name in ("scale_by", "research_efficiency", "on_monthly", "on_unit_lost", "on_province_captured"):
            self.assertIn("`%s`" % name, text)

    def test_points_written_wrong(self):
        found = self.run_on("x = {\nscale_by = counted\nglobal_ic = { 1 = 0.1 1 = 0.2 lots = 1 }\n}\n")
        self.assertEqual(sorted(r for r, _ in found), ["BV303", "BV305"])
        self.assertIn("BV304", [r for r, _ in self.run_on("x = {\nglobal_ic = { 1 = 0.1 }\n}\n")])


class GuardTest(unittest.TestCase):
    def test_an_ifs_limit_holds_in_it_and_not_in_its_else(self):
        root = parser.parse(dedent("""
            option = {
                limit = { controls = 1 }
                if = {
                    limit = { controls = 2 has_country_flag = f }
                    load_oob = a.txt
                    else = { load_oob = b.txt }
                }
            }
            """)).root
        first, second = [n for n in parser.walk(root) if n.lkey == "load_oob"]
        self.assertEqual((path_guards(first), path_flags(first)), ({"1", "2"}, {"f"}))
        self.assertEqual((path_guards(second), path_flags(second)), ({"1"}, set()))


if __name__ == "__main__":
    unittest.main()
