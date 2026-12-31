"""Whether a data file - an order of battle, a history, a technology, a unit type, a file of
common/ or map/ - holds what its loader reads.

Each kind of file has a schema (schemas/). A key the schema does not list is reported,
because these loaders refuse a key they do not know just as the script loaders do - and in
an order of battle a refused block wrecks the rest of the file (docs/script/oob.md, "One
wrong key wrecks the rest of the file"). Values are checked for their kind, and names for
existing; conditions and effects inside these files go to the script checker.
"""

import decimal
import difflib
import os
import re

from .. import parser
from ..context import describe
from ..diagnostic import Diagnostic
from ..leaders import HISTORY_FUNCTION, date_text, rank_phrase, read_leader
from ..models import PATCH_FILE, bicelib_call
from ..schemas import DECLARED, describe_value

_NUMBER = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)$")
_INTEGER = re.compile(r"^[+-]?\d+$")
_DATE = re.compile(r"^\d{1,4}\.\d{1,2}\.\d{1,2}(\.\d{1,2})?$")
_IDENTIFIER = re.compile(r"^[A-Za-z_][\w.\-]*$")
_UNIT_NUMBER = re.compile(r"^([A-Za-z_]\w*)\.(\d+)$")


class DataChecker:
    def __init__(self, registry, declarations, script_checker=None, root=None):
        self.registry = registry
        self.decl = declarations
        self.script = script_checker
        self.root = root
        # (file, line) where the mod switches on BiceLib's fitting of an order of battle's
        # leaders to their units' ranks, or None
        self.fitted = bicelib_call(root, FIT_FUNCTION) if root else None

    def check(self, source, root_node):
        """Findings for the parsed file, or [] if no schema reads it."""
        schema = self.registry.for_file(source.path)
        if schema is None:
            return []
        self.out = []
        self.path = source.path
        self.schema = schema
        self._block(root_node, schema.root, "this file")
        leaders = getattr(self.decl, "leaders", None)
        if leaders is not None and schema.kind == "oob":
            self._oob_leaders(root_node, leaders)
        elif leaders is not None and schema.kind == "leaders":
            self._leader_ranks(root_node, leaders)
        if schema.kind == "openhoi_prepared_fronts":
            self._prepared_fronts(root_node)
        if schema.kind == "openhoi_released_armies":
            self._released_armies(root_node)
        return self.out

    def _prepared_fronts(self, root_node):
        """The fronts OpenHOI3 leaves out, whose figures say nothing or contradict each other."""
        def figure(front, name):
            node = front.child(name)
            return int(node.value) if node is not None and _INTEGER.match(node.value or "") else 0
        for front in root_node.children or ():
            if not front.is_block or front.key is None:
                continue
            least, most = figure(front, "min_divisions"), figure(front, "max_divisions")
            if least <= 0 and most <= 0:
                self._report("BV304", front, "`%s` has neither `min_divisions` nor "
                             "`max_divisions`, so it is left out" % front.key)
            elif 0 < most < least:
                self._report("BV303", front, "`%s` has a `max_divisions` under its "
                             "`min_divisions`, so it is left out" % front.key)
            allies, count = front.child("from_allies"), front.child("count_allies")
            if count is not None and (count.value or "").lower() == "yes" \
                    and (allies is None or (allies.value or "").lower() != "yes"):
                self._report("BV308", count, "`count_allies` does nothing without `from_allies = yes`")

    def _released_armies(self, root_node):
        """The entries OpenHOI3 leaves out, and what it reads otherwise than it is written."""
        for entry in root_node.children or ():
            if not entry.is_block or entry.key is None:
                continue
            least, most = entry.child("min_divisions"), entry.child("max_divisions")
            least, most = (int(node.value) if node is not None and _INTEGER.match(node.value or "") else None
                           for node in (least, most))
            divisions = [node for node in entry.children or () if node.lkey == "division" and node.is_block]
            if not divisions and most != 0:
                self._report("BV304", entry, "`%s` has no `division` and no `max_divisions = 0`, "
                             "so it is left out" % entry.key)
            elif most and least is not None and most < least:
                self._report("BV303", entry, "`%s` has a `max_divisions` under its "
                             "`min_divisions`, so it is left out" % entry.key)
            for division in divisions:
                if division.child("template") is None and division.child("brigade") is None:
                    self._report("BV304", division, "a `division` needs a `template` or a `brigade`, "
                                 "so it is left out")
            strength = entry.child("strength")
            if strength is not None and _NUMBER.match(strength.value or "") and not 0 < float(strength.value) <= 1:
                self._report("BV303", strength, "`strength` is a share, above 0 and up to 1, so it is read as 1")
            officers = entry.child("officers")
            if officers is not None and _NUMBER.match(officers.value or "") and not 0 < float(officers.value) <= 2:
                self._report("BV303", officers, "`officers` is a share, above 0 and up to 2, so it is not read")

    # --- reporting ---------------------------------------------------------------------

    def _report(self, rule, node, message, hint="", at_value=False):
        token = node.value_tok if at_value and node.value_tok is not None else \
            (node.key_tok or node.open_tok)
        line, col = (token.line, token.col) if token is not None else (1, 1)
        self.out.append(Diagnostic(rule, self.path, line, col, message,
                                   context=describe(node), hint=hint))

    # --- blocks ------------------------------------------------------------------------

    def _block(self, node, block, where):
        seen = {}
        for child in node.children or ():
            if child.key is None:
                if child.is_block and not block.open:
                    self._report("BV303", child, "A block with no key in %s" % where)
                continue
            if child.op is None:
                # A bare word among keys is the syntax check's (BV010); in a list it is
                # one of the list's items.
                if block.list:
                    self._item(child, block.list, where)
                continue
            spec = block.find(child.key, self._takes)
            if spec is not None and not self.registry.counts(spec, self.path):
                # OpenHOI3's, and not read here: as the original sees it, said to be ours.
                self._unknown(child, block, where, engine=spec)
                continue
            if spec is None:
                if not block.open:
                    self._unknown(child, block, where)
                continue
            low = child.lkey
            if not spec.repeat:
                first = seen.get(low)
                if first is not None:
                    self._report("BV305", child, "`%s` given twice in %s; only one of them "
                                 "takes effect" % (child.key, where))
                else:
                    seen[low] = child
            if block.points and child.is_block and spec.value == "number":
                self._points(child, node)
                continue
            self._value(child, spec)
        scale = node.child("scale_by") if block.points and self.registry.openhoi else None
        if scale is not None and not any(
                c.is_block and c.lkey not in ("potential", "trigger") for c in node.children):
            self._report("BV308", scale, "`scale_by` in %s has no value that goes with it" % where,
                         hint="One is written as points: `global_ic = { 1 = 0.05 10 = 0.2 }`. "
                              "`global_ic = 0.1` is the same at every figure of the variable.")
        for name, spec in block.keys.items():
            if spec.required and node.child(name) is None:
                self._report("BV304", node, "%s has no `%s`" % (_cap(where), spec.name),
                             hint=spec.desc)

    def _points(self, node, entry):
        """OpenHOI3's `kind = { figure = value ... }` in \\p entry, a triggered modifier whose
        values go with a variable: its docs/mechanics/modifiers.md, section 5.1."""
        if not self.registry.openhoi:
            self._report("BV303", node, "`%s` expects a number, not a block" % node.key,
                         hint="OpenHOI3's enhanced mode reads a block of points here, for a value "
                              "that goes with a variable; the original does not. Where the mod is "
                              "played on OpenHOI3 alone, set `\"openhoi\": true` in validator.json "
                              "and it is known.")
            return
        seen = {}
        for point in node.children or ():
            if point.key is None or point.value is None or not _NUMBER.match(point.key) \
                    or not _NUMBER.match(point.value):
                self._report("BV303", point, "`%s` in `%s` expects points, as `10 = 0.2` is"
                             % (point.key or "{", node.key))
            elif float(point.key) in seen:
                self._report("BV305", point, "`%s` gives the value at %s twice; the first one "
                             "stands" % (node.key, point.key))
            else:
                seen[float(point.key)] = point
        if not node.children:
            self._report("BV303", node, "`%s` has no points, so it gives nothing" % node.key)
        if entry.child("scale_by") is None:
            self._report("BV304", node, "`%s` goes with a variable, and `%s` has no `scale_by` "
                         "naming it" % (node.key, entry.key))

    def _unknown(self, child, block, where, engine=None):
        """Report \\p child, a key \\p block does not take; \\p engine, where it is a key
        of OpenHOI3's that does not count in this file."""
        if block.confidence != "confirmed":
            rule = "BV302"
        else:
            rule = "BV301" if child.is_block and not block.skips_unknown else "BV308"
        names = [p.match for p in block.patterns if p.match not in ("any", "date")]
        message = "`%s` is not a key of %s" % (child.key, where)
        if names:
            message = "`%s` is neither a key of %s nor %s" % (
                child.key, where, " nor ".join(_a(_pattern_word(n)) for n in names))
        hints = []
        if engine is not None:
            hints.append(self._engine_hint(engine))
        else:
            known = [k for k, spec in block.keys.items()
                     if self.registry.counts(spec, self.path)]
            close = difflib.get_close_matches(child.lkey, known, n=1, cutoff=0.75)
            if close:
                hints.append("Did you mean `%s`?" % block.keys[close[0]].name)
        if child.is_block and block.skips_unknown and rule == "BV308":
            hints.append("This loader drops the whole block; nothing else is lost.")
        elif child.is_block and rule == "BV301":
            hints.append("The game refuses the key but not its block: what is inside is read "
                         "as keys of %s, and the block's own `}` ends %s early." % (where, where))
        elif rule == "BV308":
            hints.append("The game skips the key and its value; nothing else is lost.")
        self._report(rule, child, message, hint=" ".join(hints))

    def _engine_hint(self, spec):
        what = " - %s" % spec.desc if spec.desc else ""
        if not self.registry.openhoi:
            return ("`%s` is OpenHOI3's: its enhanced mode reads it%s. Where the mod is played "
                    "there too, set `\"openhoi\": true` in validator.json and it is known."
                    % (spec.name, what))
        return ("`%s` is OpenHOI3's%s, and that engine reads it only in %s."
                % (spec.name, what, " and ".join("`%s`" % p for p in spec.files)))

    def counts(self, spec, rel):
        """Whether the key \\p spec is read in the file \\p rel (Registry.counts)."""
        return self.registry.counts(spec, rel)

    def takes(self, match, key):
        return self._takes(match, key)

    def block_at(self, rel, chain):
        """(schema, Block) that the innermost block of \\p chain (the file's root first) is
        read as, or (schema, None) where the schema says nothing about it, or (None, None)
        for a file no schema reads."""
        schema = self.registry.for_file(rel)
        if schema is None:
            return None, None
        block = schema.root
        for node in chain[1:]:
            spec = block.find(node.key, self._takes) if node.key else None
            if spec is None or not spec.is_block:
                return schema, None
            block = spec.target
        return schema, block

    def _takes(self, match, key):
        """Whether a pattern's \\p match takes \\p key."""
        if match == "any":
            return True
        if match == "date":
            return bool(_DATE.match(key))
        if match == "integer":
            return bool(_INTEGER.match(key))
        if match == "number":
            return bool(_NUMBER.match(key))
        if match == "modifier name":
            return bool(_IDENTIFIER.match(key))
        if match == "unit type.number":
            found = _UNIT_NUMBER.match(key)
            return bool(found) and self.decl.has("unit type", found.group(1))
        if match.startswith("name:"):
            return self.decl.has(match[5:], key)
        if match.startswith("prefix:"):
            prefix = match[7:]
            return len(key) > len(prefix) and key.lower().startswith(prefix.lower())
        kind = DECLARED.get(match)
        if kind == "province id":
            return key.isdigit()
        if kind is not None:
            return self.decl.has(kind, key)
        return False

    # --- values ------------------------------------------------------------------------

    def _value(self, node, spec):
        kind = spec.value
        where = "`%s`" % node.key
        if spec.is_block or spec.is_list or kind in ("triggers", "effects", "chance",
                                                     "modifiers", "model", "colour"):
            if not node.is_block:
                if node.value is not None:
                    self._report("BV303", node, "`%s` expects a block, not `%s`"
                                 % (node.key, node.value), at_value=True)
                return
            if spec.is_block:
                self._block(node, spec.target, where)
            elif spec.is_list:
                self._list(node, spec.value[5:], where)
            elif kind in ("triggers", "effects", "chance"):
                if self.script is not None:
                    self.out += self.script.check_block(self.path, node, kind)
            elif kind == "modifiers":
                for child in node.children:
                    if child.op is not None and not child.is_block and child.value is not None \
                            and not _NUMBER.match(child.value):
                        self._report("BV303", child, "`%s` expects a number, not `%s`"
                                     % (child.key, child.value), at_value=True)
            elif kind == "model":
                self._model(node)
            elif kind == "colour":
                self._list(node, "number", where)
                count = len([c for c in node.children if c.op is None and c.key is not None])
                if count not in (3, 4):
                    self._report("BV303", node, "`%s` expects three numbers, or four with "
                                 "alpha, not %d" % (node.key, count))
            return
        if node.is_block:
            if kind != "any":
                self._report("BV303", node, "`%s` expects %s, not a block"
                             % (node.key, spec.describe()))
            return
        if node.value is None:
            return      # `key =` with nothing after it is the syntax check's (BV004)
        if not self._scalar(node, kind, node.value, spec.describe()):
            return
        if spec.all_digits:
            self._decimals(node)
        if spec.least is not None and float(node.value) < spec.least:
            self._report("BV303", node, "`%s` cannot be less than %s" % (node.key, spec.least),
                         at_value=True)
        elif spec.above is not None and float(node.value) <= spec.above:
            self._report("BV303", node, "`%s` has to be more than %s" % (node.key, spec.above),
                         at_value=True)

    def _scalar(self, node, kind, value, described, at_value=True):
        """Check one value; False if its shape is wrong."""
        ok = True
        if kind in ("any", "text"):
            return True
        if kind.startswith("one of:"):
            allowed = [v.strip().lower() for v in kind[7:].split("|")]
            ok = value.lower() in allowed
        elif kind.startswith("exactly:"):
            ok = value in [v.strip() for v in kind[8:].split("|")]
        elif value == "" and (kind.startswith("name:") or kind in DECLARED):
            return True     # `buttonFont = ""`: no name at all, which the loaders take
        elif kind == "number":
            ok = bool(_NUMBER.match(value))
        elif kind == "integer":
            ok = bool(_INTEGER.match(value))
        elif kind == "yes/no":
            ok = value.lower() in ("yes", "no")
        elif kind == "date":
            ok = bool(_DATE.match(value))
        elif kind == "province":
            ok = value.isdigit()
        if not ok:
            self._report("BV303", node, "`%s` expects %s, not `%s`"
                         % (node.key or value, described, value), at_value=at_value)
            return False
        if kind in ("place", "place or tag"):
            known = self.decl.has("province id", value) if value.isdigit() else \
                self.decl.has("region", value) \
                or kind == "place or tag" and self.decl.has("country tag", value)
            if not known:
                self._report("BV306", node, "`%s` is not %s" % (value, described), at_value=at_value)
            return True
        if kind == "oob file":
            if self.root and not os.path.exists(os.path.join(self.root, "history", "units",
                                                             value)):
                self._report("BV306", node, "No file history/units/%s" % value,
                             at_value=at_value)
            return True
        if kind.startswith("name:"):
            kind_name = kind[5:]
            # A kind no file declares here cannot be checked, rather than every name of it
            # being reported.
            if self.decl.knows(kind_name) and not self.decl.has(kind_name, value):
                self._report("BV306", node, "%s `%s` does not exist"
                             % (_cap(kind_name), value), at_value=at_value)
            return True
        if kind == "building" and value.isdigit():
            return True     # a savegame gives a building by its place in buildings.txt
        declared = DECLARED.get(kind)
        if declared is not None and not self.decl.has(declared, value):
            self._report("BV306", node, "%s `%s` does not exist"
                         % (_cap(declared), value), at_value=at_value)
        return True

    def _decimals(self, node):
        """BV314: a number of more than three decimals, read by TokenToFixedPoint."""
        value = node.value
        found = _NUMBER.match(value)
        point = value.find(".")
        if not found or point < 0 or len(value) - point - 1 <= 3:
            return
        meant = decimal.Decimal(value).quantize(decimal.Decimal("0.001"),
                                                 rounding=decimal.ROUND_HALF_UP)
        self._report(
            "BV314", node, "`%s = %s` is read as %s"
            % (node.key, value, _thousandths(token_to_fixed_point(value))),
            hint="The game takes every digit after the point as thousandths. Write at most "
                 "three decimals: `%s`." % _thousandths(int(meant * 1000)),
            at_value=True)

    def _list(self, node, kind, where):
        for item in node.children:
            if item.op is None and item.key is not None:
                self._item(item, kind, where)
            elif item.key is not None:
                self._report("BV303", item, "`%s` in %s, which holds a list of %s"
                             % (item.key, where, kind))

    def _item(self, item, kind, where):
        if kind in ("any", "text"):
            return
        self._scalar(item, kind, item.key, describe_value(kind), at_value=False)

    # --- the model of a unit under construction ----------------------------------------

    def _model(self, node):
        items = [c for c in node.children if c.op is None and c.key is not None]
        for item in items:
            if not _INTEGER.match(item.key):
                self._report("BV303", item, "`%s` in a model, which holds technology "
                             "levels" % item.key)
        unit = node.parent.key if node.parent is not None else None
        techs = self.decl.unit_techs.get(unit.lower()) if unit else None
        if techs is None or len(items) == len(techs):
            return
        self._report(
            "BV307", node, "The model has %d levels; `%s` has %d technologies"
            % (len(items), unit, len(techs)),
            hint="A level goes to each of the type's technologies in turn, so a list made "
                 "for an older tech tree gives its levels to other technologies from the "
                 "first one added or removed. %s Hover the list to see which technology "
                 "each number sets now." % ("The last %d levels go to nothing." % (len(items) - len(techs))
                                            if len(items) > len(techs) else
                                            "The last %d technologies get level 0."
                                            % (len(techs) - len(items))))


    # --- the leaders an order of battle names ------------------------------------------

    def _oob_leaders(self, root_node, leaders):
        start = leaders.start_oob(self.path)
        given = {}
        for unit in parser.walk(root_node):
            level = unit.lkey
            if not unit.is_block or level not in UNIT_ARMS:
                continue
            node = unit.child("leader")
            if node is None or not node.value or not node.value.isdigit():
                continue
            leader = leaders.get(node.value)
            if leader is None:
                continue        # BV306, from the schema's `name:leader`
            who = "%s (%s)" % (leader.name or "Leader", leader.ident)
            earlier = given.get(leader.ident)
            if earlier is not None:
                self._report("BV312", node, "%s is given to %s here, after %s on line %d"
                             % (who, _unit(unit), _unit(earlier), earlier.line),
                             hint="Putting a leader on a unit takes him off the one he had, so "
                                  "the first keeps none, and gets the country's best free "
                                  "leader when the file is loaded.", at_value=True)
            given[leader.ident] = unit
            arm = UNIT_ARMS[level]
            if leader.arm and leader.arm != arm:
                self._report("BV310", node, "%s is %s leader, and %s wants %s one"
                             % (who, _a(leader.arm), _unit(unit), _a(arm)),
                             hint="The game gives him to it anyway, and would never choose "
                                  "him for it itself.", at_value=True)
                continue
            if start is not None and leader.country and leader.country != start[0]:
                self._report("BV311", node, "%s is %s's leader, and this order of battle is "
                             "%s's" % (who, leader.country, start[0]),
                             hint="%s's history loads this file as a game starts. The game "
                                  "gives him the unit anyway." % start[0], at_value=True)
            wanted = RANK_WANTED.get(level)
            if wanted is None:
                continue
            # BiceLib fits a land leader of the file's own country as the file is loaded.
            # A file only load_oob loads has no country here, and is taken to name its own.
            own = start is None or not leader.country or leader.country == start[0]
            if self.fitted is not None and own:
                continue
            rank, since = leaders.rank_in(leader, self.path)
            if rank == wanted:
                continue
            said = "%s is %s," % (who, rank_phrase(rank, since, leaders.entry_rank(leader)))
            hint = ("The game itself puts only a rank %d leader on a %s, and will not give "
                    "this one to it. " % (wanted, LEVEL_WORDS[level]))
            if rank < RANK_COUNTED[level]:
                hint += ("Below rank %d it also counts none of his skill for the unit in "
                         "battle, and writes his name in red. " % RANK_COUNTED[level])
            if self.fitted is None:
                hint += ("`BiceLib.Leaders.%s()` in %s would give him the rank as the file "
                         "is loaded." % (FIT_FUNCTION, PATCH_FILE))
            else:
                hint += "BiceLib's %s leaves another country's leader as he is." % FIT_FUNCTION
            self._report("BV309", node, "%s and %s wants rank %d"
                         % (said, _unit(unit), wanted), hint=hint.strip(), at_value=True)

    def _leader_ranks(self, root_node, leaders):
        start = leaders.start
        for block in root_node.children or ():
            if not (block.is_block and block.key and block.key.isdigit()):
                continue
            leader = read_leader(block, self.path)
            ignored = leader.ignored_ranks(start)
            if not ignored:
                continue
            by_line = {}
            history = block.child("history")
            for entry in (history.children if history is not None and history.is_block else ()):
                for child in entry.children or ():
                    if child.lkey == "rank":
                        by_line[child.line] = child
            held, since = leader.rank_in_play(start, leaders.history_applied)
            for when, value, line, why in ignored:
                node = by_line.get(line, block)
                if why == "first" and leaders.history_applied:
                    # BiceLib puts him in service at this rank.
                    continue
                if why == "first":
                    message = ("Leader %s's first rank is %d, on %s; the game puts him in "
                               "service that day at rank 1" % (leader.ident, value,
                                                              date_text(when)))
                    hint = ("Whatever rank is written there, a leader not in service at the "
                            "start comes into it at rank 1. `BiceLib.Leaders.%s()` in %s "
                            "would give him this one." % (HISTORY_FUNCTION, PATCH_FILE))
                else:
                    message = ("Rank %d on %s is never applied to leader %s"
                               % (value, date_text(when), leader.ident))
                    hint = ("After the start the game reads only the date of a leader's first "
                            "rank, so he stays at rank %d unless he is promoted in play."
                            % held)
                self._report("BV313", node, message, hint=hint, at_value=True)


# The BiceLib call that fits an order of battle's leaders, made in models.PATCH_FILE
FIT_FUNCTION = "activateOobLeaderRanks"

# The unit blocks of an order of battle, and the arm of leader each takes.
UNIT_ARMS = {"theatre": "land", "armygroup": "land", "army": "land", "corps": "land",
             "division": "land", "navy": "sea", "air": "air"}
LEVEL_WORDS = {"theatre": "theatre", "armygroup": "army group", "army": "army",
               "corps": "corps", "division": "division", "navy": "fleet", "air": "air unit"}
# The rank each land level takes: the game's own exact rank, CUnit::MayTakeLeader
# (reversing/findings/FINDINGS-leaderassign.md, section 6) - what a player or the automatic
# choice may put on such a unit. BiceLib fits an order of battle's leaders to it
# (BiceLib/Hooks/OobLeaderRanks.hpp) and its load_oob tooltip says so. Until 2026-11-01 this
# was the maintainer's own rule, everything above a corps at rank 3.
RANK_WANTED = {"division": 1, "corps": 2, "army": 3, "armygroup": 4, "theatre": 4}
# The rank below which the game itself counts none of a leader's skill for his unit:
# CUnit::LeaderHasRankForCommand (reversing/findings/FINDINGS-leaderassign.md, section 7).
RANK_COUNTED = {"division": 0, "corps": 1, "army": 2, "armygroup": 3, "theatre": 3}


def _unit(node):
    name = node.child("name")
    word = LEVEL_WORDS.get(node.lkey, node.key)
    if name is not None and name.value:
        return "the %s %s" % (word, name.value)
    return "a %s" % word


def _pattern_word(match):
    if match.startswith("name:"):
        return match[5:]
    return {"integer": "number", "unit type.number": "unit type and model number",
            "modifier name": "modifier"}.get(match, match)


def _a(text):
    vowel = text[:1] in "aeiou" and not text.startswith(("uni", "use", "eu"))
    return ("an " if vowel else "a ") + text


def _cap(text):
    return text[:1].upper() + text[1:]


def token_to_fixed_point(text):
    """What the engine's TokenToFixedPoint makes of \\p text, in thousandths: atoi of the
    text times 1000, plus every digit after the first `.` read as one 32-bit number - padded
    with zeros to three digits where there are fewer, never cut where there are more - and
    negated when the text begins with `-` (reversing/findings/FINDINGS-bicereadings.md,
    section 2)."""
    whole = re.match(r"\s*([+-]?\d*)", text).group(1)
    whole = int(whole) if whole.strip("+-") else 0
    fraction, digits = 0, 0
    point = text.find(".")
    if point >= 0:
        for char in text[point + 1:]:
            if not char.isdigit():
                break
            fraction = (fraction * 10 + int(char)) & 0xFFFFFFFF
            digits += 1
        while digits < 3:
            fraction = (fraction * 10) & 0xFFFFFFFF
            digits += 1
    if fraction >= 0x80000000:
        fraction -= 0x100000000
    if text.lstrip().startswith("-"):
        fraction = -fraction
    total = (whole * 1000 + fraction) & 0xFFFFFFFF
    return total - 0x100000000 if total >= 0x80000000 else total


def _thousandths(value):
    """\\p value thousandths as a mod file writes it: `3.375`, `5`, `-0.25`."""
    sign = "-" if value < 0 else ""
    whole, part = divmod(abs(value), 1000)
    return sign + (("%d.%03d" % (whole, part)).rstrip("0").rstrip(".") if part else str(whole))
