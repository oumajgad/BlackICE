import unittest

from bicevalidator import lexer, parser
from bicevalidator.checks import syntax

from .helpers import dedent


def source(text, path="events/test.txt", encoding="cp1252"):
    return lexer.decode(path, text.encode(encoding))


def check(text, path="events/test.txt"):
    src = source(text, path)
    return syntax.check(src, parser.parse(src.text))


class LexerTest(unittest.TestCase):
    def test_positions(self):
        tokens, _ = lexer.tokenize('a = b # c = d\n\tkey = "two words"\n')
        self.assertEqual([(t.text, t.line, t.col) for t in tokens],
                         [("a", 1, 1), ("=", 1, 3), ("b", 1, 5),
                          ("key", 2, 2), ("=", 2, 6), ("two words", 2, 8)])

    def test_string_over_lines_keeps_counting(self):
        tokens, unterminated = lexer.tokenize('desc = "one\ntwo"\nnext = 1')
        self.assertIsNone(unterminated)
        self.assertEqual((tokens[2].line, tokens[2].end_line), (1, 2))
        self.assertEqual((tokens[3].text, tokens[3].line), ("next", 3))

    def test_unterminated_string(self):
        _, unterminated = lexer.tokenize('title = "never closed\nid = 5\n')
        self.assertEqual(unterminated.line, 1)

    def test_windows_1252(self):
        src = source("title = \"Göring\"\n")
        self.assertIn("Göring", src.text)
        self.assertFalse(src.utf8)

    def test_utf8_file_is_noticed(self):
        src = source("title = \"Göring\"\n", encoding="utf-8")
        self.assertTrue(src.utf8)

    def test_bom_is_noticed(self):
        src = lexer.decode("x.txt", b"\xef\xbb\xbfa = b\n")
        self.assertTrue(src.bom)
        self.assertEqual(src.text, "a = b\n")


class ParserTest(unittest.TestCase):
    def test_shapes(self):
        root = parser.parse("a = b\nc = { 0 0 1 }\nd = { e = f }\n{ 1 }\n").root
        a, c, d, anon = root.children
        self.assertTrue(a.is_pair and a.value == "b")
        self.assertEqual([n.key for n in c.children], ["0", "0", "1"])
        self.assertIsNone(c.children[0].op)
        self.assertEqual(d.child("E").value, "f")
        self.assertIsNone(anon.key)

    def test_extra_closer_and_unclosed(self):
        result = parser.parse("a = { b = c } }\nd = {\n")
        self.assertEqual([t.line for t in result.extra_closers], [1])
        self.assertEqual([n.key for n in result.unclosed], ["d"])

    def test_missing_value(self):
        result = parser.parse("points = \nindustry = 5\n")
        self.assertEqual([n.key for n in result.missing_values], ["points"])
        self.assertEqual(result.root.children[1].key, "industry")


class SyntaxTest(unittest.TestCase):
    # The fault that started this tool: an event that lost `picture` and `option = {`,
    # so the option's `}` closed the event and the event's own `}` was left over.
    LOST_OPTION = dedent("""
        country_event = {
        \tid = 1
        \ttitle = "A"
        \toption = {
        \t\tname = "Fine"
        \t}
        }
        country_event = {
        \tid = 2
        \ttitle = "B"
        \t\tname = "Give Permission"
        \t\tmetal = -3500
        \t}
        \toption = {
        \t\tname = "No"
        \t}
        }
        """)

    def test_lost_option_points_at_the_indentation_jump(self):
        found = [d for d in check(self.LOST_OPTION) if d.rule == "BV001"]
        self.assertEqual(len(found), 1)
        d = found[0]
        self.assertEqual(d.line, 17)
        self.assertEqual(d.context, "country_event 2")
        self.assertEqual(d.related[0].line, 11)
        self.assertIn("option = {", d.hint)

    def test_lost_closer_points_at_the_misplaced_bracket(self):
        text = dedent("""
            country_event = {
            \tid = 1
            \toption = {
            \t\tname = "A"
            \toption = {
            \t\tname = "B"
            \t}
            }
            """)
        found = [d for d in check(text) if d.rule == "BV002"]
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].line, 1)
        self.assertEqual(found[0].related[0].line, 8)

    def test_double_equals(self):
        found = check("regiment = { type = militia_brigade = \"Komsomolskiy\" }\n",
                      "history/units/x.txt")
        self.assertEqual([d.rule for d in found], ["BV004"])
        self.assertIn("another `=`", found[0].message)

    def test_value_on_the_next_line(self):
        found = check("points = \nindustry = 5\n", "history/provinces/x.txt")
        self.assertEqual(found[0].rule, "BV004")
        self.assertIn("industry", found[0].hint)

    def test_clean_file(self):
        self.assertEqual(check('a = { b = "c d" e = { 1 2 } }\n'), [])

    def test_string_with_script_inside(self):
        found = check('desc = "runs on\nid = 5 {"\n')
        self.assertEqual([d.rule for d in found], ["BV006"])

    def test_key_with_no_equals_at_the_top_of_a_file(self):
        # Kiskunhalas: the file's own top level is a block of pairs too, and the lost value is
        # one finding with its key, not two.
        found = check("owner = HUN\ninfra = 5\nmanpower 0.66\nterrain = plains\n",
                      "history/provinces/x.txt")
        self.assertEqual([(d.rule, d.line) for d in found], [("BV010", 3)])
        self.assertIn("loses `0.66`", found[0].message)

    def test_bare_word_in_a_nested_block(self):
        found = check('regiment = { type = hq_brigade name "HQ" historical_model = 0 }\n',
                      "history/units/x.txt")
        self.assertEqual([d.rule for d in found], ["BV010"])

    def test_a_list_is_not_a_block_of_pairs(self):
        self.assertEqual(check("color = { 1 2 3 }\n", "common/x.txt"), [])

    def test_text_of_255_characters_is_fine(self):
        # SpanishCivilWar.txt has a description of exactly 255, and it loads.
        self.assertEqual(check('desc = "%s"\n' % ("a" * 255)), [])

    def test_text_over_255_characters(self):
        # Three descriptions of 262 to 312 hung the load at "Loading Events" (2026-12-13).
        found = check('id = 1\ndesc = "%s"\n' % ("a" * 256))
        self.assertEqual([(d.rule, d.line, d.col) for d in found], [("BV011", 2, 8)])
        self.assertIn("256 characters", found[0].message)

    def test_word_over_255_characters(self):
        found = check("name = %s\n" % ("w" * 300), "common/x.txt")
        self.assertEqual([d.rule for d in found], ["BV011"])
        self.assertIn("Word", found[0].message)

    def test_long_text_in_a_file_only_openhoi3_reads(self):
        text = 'desc = "%s"\n' % ("a" * 300)
        self.assertEqual(check(text, "interface/openhoi/x.txt"), [])
        self.assertEqual(check(text, "common/openhoi_enhanced.txt"), [])
        self.assertEqual([d.rule for d in check(text, "common/x.txt")], ["BV011"])


if __name__ == "__main__":
    unittest.main()
