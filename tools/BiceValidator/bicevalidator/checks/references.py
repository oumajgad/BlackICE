"""Whether what a file names exists somewhere else in the mod.

These checks need the whole mod read, so they run once after the per-file pass, over the
parsed events, decisions and `common/`, plus a plain text scan of the folders that only
need to be searched (Lua, histories, technologies).
"""

import difflib
import glob
import os
import re
from collections import defaultdict

from ..diagnostic import Diagnostic, Related
from ..context import describe
from ..declarations import Kinds
from .. import parser, schema as S
from ..guards import loads_oob

_SCOPE_WORDS = {"this", "from", "root", "prev", "all", "random", "none"}
# `exists = yes` is written 157 times; whether the engine reads it as the scope's own
# existence or as a tag called "yes" is not read, so yes/no are left alone.
_NOT_TAGS = _SCOPE_WORDS | {"yes", "no"}

# Keywords whose value is a name of a kind the mod declares.
NAMED_VALUES = {
    "ideology": (Kinds.IDEOLOGY,),
    "ideology_group": (Kinds.IDEOLOGY_GROUP,),
    "government": (Kinds.GOVERNMENT,),
    "region": (Kinds.REGION,),
    "continent": (Kinds.CONTINENT,),
    "has_building": (Kinds.BUILDING,),
    "strategic_resource": (Kinds.RESOURCE,),
    "faction": (Kinds.FACTION,),
    "join_faction": (Kinds.FACTION,),
    "leave_faction": (Kinds.FACTION,),
}

# Where an effect of OpenHOI3's names one: the effect and its key - no key for an effect that is
# one value - with the kind and the words of its own it may be instead.
OPENHOI_NAMES = {
    ("damage_building", "building"): (Kinds.BUILDING, ("all",)),
    ("count_buildings", "building"): (Kinds.BUILDING, ()),
    ("convert_brigade", "type"): (Kinds.UNIT, ()),
    ("upgrade_brigade", "type"): (Kinds.UNIT, ()),
    ("set_technology", "name"): (Kinds.TECH, ()),
    ("change_law", None): (Kinds.LAW, ()),
    # Declared by the schema of common/traits.txt.
    ("add_leader_trait", "trait"): ("trait", ()),
    ("remove_leader_trait", "trait"): ("trait", ()),
}


def openhoi_name(node):
    """(kind, words) of what \\p node's value names in an effect of OpenHOI3's, or None."""
    parent = node.parent.lkey if node.parent is not None else None
    return OPENHOI_NAMES.get((parent, node.lkey)) or OPENHOI_NAMES.get((node.lkey, None))


# Adding or testing a modifier nobody declared is a fault; removing one is harmless, and
# the mod does it routinely to clear a set of alternatives, so `remove_*` is not checked.
MODIFIER_KEYS = {"add_country_modifier", "has_country_modifier",
                 "add_province_modifier", "has_province_modifier"}

FLAG_KEY = re.compile(r"^(set|clr|has)_(country|global|province)_flag$")
FLAG_TEXT = re.compile(r"(set|clr|has)_(country|global|province)_flag\s*=\s*\"?([\w.\-]+)",
                       re.IGNORECASE)
# Lua names a flag as a string; any quoted word there counts as a possible use.
LUA_STRING = re.compile(r"[\"']([\w.\-]+)[\"']")
# Lua also builds names out of pieces - `buildingtype .. "_count_TECH"`,
# `"zDsafe_requestedBuilding" .. name` - so a quoted piece joined on with `..` is the end,
# or the start, of names nothing can list.
LUA_PREFIX = re.compile(r"[\"']([\w.\-]+)[\"']\s*\.\.")
LUA_SUFFIX = re.compile(r"\.\.\s*[\"']([\w.\-]+)[\"']")
LUA_MIDDLE = re.compile(r"\.\.\s*[\"']([\w.\-]+)[\"']\s*\.\.")

LOC_KEY = re.compile(r"^[A-Za-z0-9_.\-]+$")

# The three keywords that name a variable, each `{ which = <name> value = <number> }`, and
# what each does with it. A variable is a country's, and its name is matched without case
# (reversing/findings/FINDINGS-negatives.md, section 7).
VARIABLE_KEYS = {"set_variable": "set", "change_variable": "change", "check_variable": "check",
                 # OpenHOI3's. The two of arithmetic start from what the variable is, so
                 # neither counts as setting one.
                 "count_buildings": "set", "multiply_variable": "alter", "cap_variable": "alter"}


def own_variable(name):
    """The variable a figure names: `FROM.name` and `THIS.name` are another country's
    variable of that name."""
    return re.sub(r"^(from|this)\.", "", name, flags=re.IGNORECASE)


def named_variable(node):
    """Whether \\p node's value is a variable's name standing for a figure (OpenHOI3)."""
    return node.value is not None and node.parent is not None \
        and node.lkey in S.VARIABLE_VALUES.get(node.parent.lkey, ()) \
        and not re.match(r"[+-]?[\d.]", node.value)


VARIABLE_TEXT = re.compile(r"(set|change|check)_variable\s*=\s*\{([^{}]*)\}", re.IGNORECASE)
SCALE_BY = re.compile(r"\bscale_by\s*=\s*\"?([\w.\-]+)", re.IGNORECASE)
VARIABLE_WHICH = re.compile(r"\bwhich\s*=\s*\"?([\w.\-]+)", re.IGNORECASE)


def _strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _read_text(path):
    with open(path, "rb") as handle:
        return handle.read().decode("cp1252", errors="replace")


def _localisation_keys(root):
    keys = set()
    for path in glob.glob(os.path.join(root, "localisation", "*.csv")):
        for line in _read_text(path).splitlines():
            if not line or line.startswith("#"):
                continue
            key = line.split(";", 1)[0].strip()
            if key:
                keys.add(key.lower())
    return keys


def _flags_elsewhere(root):
    """Flag names set and tested outside events and decisions, and every quoted word in
    the Lua scripts, which may set or test a flag in a way no pattern can follow."""
    set_, tested = defaultdict(set), defaultdict(set)
    for folder, pattern in (("common", "**/*.txt"), ("technologies", "**/*.txt"),
                            ("history", "countries/*.txt"), ("history", "units/**/*.txt"),
                            ("units", "*.txt")):
        for path in glob.glob(os.path.join(root, folder, pattern), recursive=True):
            for verb, scope, name in FLAG_TEXT.findall(_strip_comments(_read_text(path))):
                (tested if verb.lower() == "has" else set_)[scope.lower()].add(name.lower())
    lua = set()
    pieces = (set(), set(), set())
    for path in glob.glob(os.path.join(root, "script", "**", "*.lua"), recursive=True):
        text = _read_text(path)
        lua.update(w.lower() for w in LUA_STRING.findall(text))
        for found, side in ((LUA_PREFIX, 0), (LUA_SUFFIX, 1), (LUA_MIDDLE, 2)):
            pieces[side].update(p.lower() for p in found.findall(text)
                                if len(p) >= 3 and any(ch.isalpha() for ch in p))
    return set_, tested, lua, pieces


def _variables_elsewhere(root):
    """Variable names set (or changed) and tested outside events and decisions: the
    technologies' and the other data files' conditions and effects."""
    set_, tested = set(), set()
    for folder, pattern in (("common", "**/*.txt"), ("technologies", "**/*.txt"),
                            ("history", "countries/*.txt"), ("units", "*.txt")):
        for path in glob.glob(os.path.join(root, folder, pattern), recursive=True):
            text = _read_text(path)
            if "_variable" not in text and "scale_by" not in text:
                continue
            for verb, body in VARIABLE_TEXT.findall(_strip_comments(text)):
                for name in VARIABLE_WHICH.findall(body):
                    (tested if verb.lower() == "check" else set_).add(name.lower())
            # OpenHOI3's: the variable a triggered modifier's values go with.
            tested.update(name.lower() for name in SCALE_BY.findall(_strip_comments(text)))
    return set_, tested


class _Collector:
    def __init__(self, decl, pictures=None):
        self.decl = decl
        self.pictures = pictures    # None: the game was not found, so pictures are not checked
        self.out = []
        self.events = {}            # id -> (file, node)
        self.fires = []             # (file, node, id)
        self.flag_set = defaultdict(dict)     # scope -> name -> (file, node)
        self.flag_tested = defaultdict(dict)
        self.variable_set = {}                # lower name -> (file, `which` node)
        self.variable_tested = {}             # lower name -> (file, `which` node, block)
        self.variable_read = {}               # lower name -> (file, node): used as a figure
        self.variable_altered = {}            # lower name -> (file, `which` node): OpenHOI3's sums
        self.picture_spelling = None          # lower name -> as the file spells it

    def picture_names(self):
        if self.picture_spelling is None:
            self.picture_spelling = {n.lower(): n for n in self.pictures.names()}
        return list(self.picture_spelling)

    def report(self, rule, path, node, message, hint="", related=None, at_value=True):
        token = node.value_tok if at_value and node.value_tok is not None else \
            (node.key_tok or node.open_tok)
        self.out.append(Diagnostic(rule, path, token.line, token.col, message,
                                   context=describe(node), hint=hint, related=related or []))


def check(root, files, decl, schema, pictures=None):
    """The reference findings for the parsed \\p files. \\p pictures, a pictures.Pictures
    that found the game, lets event pictures be checked too."""
    c = _Collector(decl, pictures)
    loc = _localisation_keys(root)
    tag_keys = {k for k, entries in schema.keywords.items()
                if any(e.value == S.TAG for e in entries)}
    province_keys = {k for k, entries in schema.keywords.items()
                     if any(e.value in (S.PROVINCE, "province or tag") for e in entries)}

    for rel in sorted(files):
        folder = rel.split("/", 1)[0]
        if folder not in ("events", "decisions"):
            continue
        root_node = files[rel].result.root
        if folder == "events":
            _event_definitions(c, rel, root_node, loc)
        else:
            _decision_definitions(c, rel, root_node, loc)
        for node in parser.walk(root_node):
            _node(c, rel, node, tag_keys, province_keys, root)

    # The original's file, and OpenHOI3's own beside it.
    on_action_files = ("common/on_actions.txt", "common/openhoi_on_actions.txt")
    for on_actions_file in on_action_files:
        on_actions = files.get(on_actions_file)
        if on_actions is None:
            continue
        for node in parser.walk(on_actions.result.root):
            if node.is_pair and node.value and node.value.isdigit() \
                    and node.parent is not None and node.parent.key is not None:
                c.fires.append((on_actions_file, node, node.value))
    # The other files of common/ fire events too: a casus belli's `on_completion`, a
    # covert operation.
    for rel in sorted(files):
        if rel.startswith("common/") and rel not in on_action_files:
            for node in parser.walk(files[rel].result.root):
                if node.lkey in S.EVENT_TYPES:
                    _fire(c, rel, node)
                elif node.lkey == "scale_by" and node.value:
                    c.variable_read.setdefault(node.value.lower(), (rel, node))

    for path, node, ident in c.fires:
        if ident not in c.events:
            c.report("BV201", path, node, "Event %s does not exist" % ident)

    _event_chains(c, files, root)
    _queued_models(c, root, decl)
    elsewhere = _flags_elsewhere(root)
    _flags(c, elsewhere)
    _variables(c, root, elsewhere[2], elsewhere[3])
    _flag_images(c, root, decl)
    return c.out


def _event_definitions(c, rel, root_node, loc):
    for event in root_node.children:
        if not (event.is_block and event.lkey in S.EVENT_TYPES):
            continue
        ident = event.child("id")
        if ident is not None and ident.value:
            if ident.value in c.events:
                first_file, first = c.events[ident.value]
                c.report("BV202", rel, ident, "Event id %s is also used at %s:%d"
                         % (ident.value, first_file, first.line),
                         related=[Related("first event with this id", first_file,
                                          first.line, first.col)])
            else:
                c.events[ident.value] = (rel, ident)
        for key in ("title", "subtitle", "desc"):
            _loc_value(c, rel, event.child(key), loc)
        _picture(c, rel, event.child("picture"))
        for option in event.children:
            if option.is_block and option.lkey == "option":
                _loc_value(c, rel, option.child("name"), loc)


def _decision_definitions(c, rel, root_node, loc):
    for category in root_node.children:
        if not (category.is_block and category.lkey in S.DECISION_CATEGORIES):
            continue
        for decision in category.children:
            # A decision's name is looked up as `<name>_title` (localisation/zDD-Decisions.csv
            # has AI_multiroleboost_title for decision AI_multiroleboost).
            if decision.is_block and decision.key \
                    and (decision.key + "_title").lower() not in loc \
                    and decision.key.lower() not in loc:
                c.report("BV206", rel, decision, "Decision `%s` has no `%s_title` localisation"
                         % (decision.key, decision.key), at_value=False)


def _picture(c, rel, node):
    if c.pictures is None or node is None or not node.value:
        return
    if c.pictures.find(node.value) is not None:
        return
    hint = ""
    low = node.value.lower()
    # A name that differs only in its digits is another picture, not a typo of this one:
    # evtpicture14688 is not meant to be evtpicture14889.
    close = [n for n in difflib.get_close_matches(low, c.picture_names(), n=3, cutoff=0.88)
             if re.sub(r"\d", "", n) != re.sub(r"\d", "", low)]
    if close:
        hint = "Did you mean `%s`?" % c.picture_spelling[close[0]]
    c.report("BV212", rel, node, "Event picture `%s` not found" % node.value, hint=hint)


def _loc_value(c, rel, node, loc):
    if node is None or not node.value:
        return
    value = node.value
    if LOC_KEY.match(value) and value.lower() not in loc and not value.isdigit():
        # A single word with no localisation could be inline text, so only keys that look
        # like keys - containing a digit or an underscore, or in capitals - are reported.
        if any(ch.isdigit() for ch in value) or "_" in value or value.isupper():
            c.report("BV206", rel, node, "No localisation for `%s`" % value)


def _node(c, rel, node, tag_keys, province_keys, root):
    low = node.lkey
    if low is None or node.op is None:
        return
    decl = c.decl

    if low in S.EVENT_TYPES:
        _fire(c, rel, node)
        return

    if node.is_block and low.isdigit():
        # Inside random_list a number is a weight, `0 = { ... }` included, not a province.
        if node.parent is not None and node.parent.lkey == "random_list":
            return
        if not decl.has(Kinds.PROVINCE, low):
            c.report("BV205", rel, node, "Province %s does not exist" % low, at_value=False)
        return

    if low in VARIABLE_KEYS and node.is_block:
        which = node.child("which")
        if which is not None and which.value:
            name = which.value.lower()
            if VARIABLE_KEYS[low] == "check":
                c.variable_tested.setdefault(name, (rel, which, node))
            elif VARIABLE_KEYS[low] == "alter":
                c.variable_altered.setdefault(name, (rel, which))
            else:
                c.variable_set.setdefault(name, (rel, which))
        return

    value = node.value
    if value is None:
        if low in MODIFIER_KEYS and node.is_block:
            name = node.child("name")
            if name is not None and name.value and not decl.has(Kinds.MODIFIER, name.value):
                c.report("BV207", rel, name, "Modifier `%s` is not declared" % name.value)
        return
    vlow = value.lower()

    if named_variable(node):
        c.variable_read.setdefault(own_variable(vlow), (rel, node))
        return

    named = openhoi_name(node)
    if named is not None:
        kind, words = named
        if vlow not in words and not decl.has(kind, value):
            c.report("BV211", rel, node, "`%s` is not a declared %s" % (value, kind))
        return

    if loads_oob(node):
        target = os.path.join(root, "history", "units", value)
        if not os.path.exists(target):
            c.report("BV203", rel, node, "No file history/units/%s" % value)
        return

    if node.parent is not None and (node.parent.lkey == "relocate" and low in ("from", "to")
                                    or node.parent.lkey == "to" and low == "province"):
        # Provinces of OpenHOI3's load_oob_openhoi; `any` is a word of its own.
        if value.isdigit() and not decl.has(Kinds.PROVINCE, value):
            c.report("BV205", rel, node, "Province %s does not exist" % value)
        return

    if low in MODIFIER_KEYS:
        if not decl.has(Kinds.MODIFIER, value):
            c.report("BV207", rel, node, "Modifier `%s` is not declared" % value)
        return

    match = FLAG_KEY.match(low)
    if match:
        verb, scope = match.group(1), match.group(2)
        table = c.flag_tested if verb == "has" else c.flag_set
        table[scope].setdefault(vlow, (rel, node))
        return

    if low in NAMED_VALUES and vlow not in _SCOPE_WORDS:
        kinds = NAMED_VALUES[low]
        if not any(decl.has(kind, value) for kind in kinds):
            c.report("BV211", rel, node, "`%s` is not a declared %s"
                     % (value, " or ".join(kinds)))
        return

    if low in tag_keys and vlow not in _NOT_TAGS and not vlow.isdigit():
        if not decl.has(Kinds.TAG, value):
            c.report("BV204", rel, node, "Country `%s` does not exist" % value)
        return

    if low in province_keys and value.isdigit():
        if not decl.has(Kinds.PROVINCE, value):
            c.report("BV205", rel, node, "Province %s does not exist" % value)


def _fire(c, rel, node):
    """Note the event \\p node fires, if it fires one: `country_event = <id>`, or the block
    form with an `id`. An event's own `country_event = { ... }` at the top of a file is
    its definition, not a firing."""
    if node.op is None or node.parent is None or node.parent.key is None:
        return
    if node.value and node.value.isdigit():
        c.fires.append((rel, node, node.value))
    elif node.is_block:
        ident = node.child("id")
        if ident is not None and ident.value and ident.value.isdigit():
            c.fires.append((rel, ident, ident.value))


def _event_chains(c, files, root):
    """BV213 and BV214: events that can never happen, because nothing that happens fires
    them (chains.py); and BV217, units loaded where nothing checks who holds the province
    (guards.py)."""
    from ..chains import Chains
    from ..index import facts, indexes
    events, fires, decisions, loads = {}, {}, {}, []
    for rel in sorted(files):
        if not indexes(rel):
            continue
        part = facts(rel, files[rel].result.root)
        for event in part.events:
            events.setdefault(event.id, []).append(event)
        for ident, site in part.fires:
            fires.setdefault(ident, []).append(site)
        for decision in part.decisions:
            decisions.setdefault(decision.name.lower(), []).append(decision)
        loads += part.loads
    chains = Chains(events, fires, decisions)
    _unguarded_loads(c, root, chains, loads)
    for event, why, sources in chains.dead():
        site = event.id_site
        context = "%s %s" % (event.type, event.id)
        if why == "unfired":
            c.out.append(Diagnostic(
                "BV213", event.file, site.line, site.col,
                "Event %s is triggered only, and nothing fires it" % event.id,
                context=context,
                hint="No event, decision, entry of common/on_actions.txt or other file of "
                     "common/ fires it, so it never happens - unless it is fired by hand "
                     "from the console."))
            continue
        named = ", ".join(sources[:3]) + (" and %d more" % (len(sources) - 3)
                                          if len(sources) > 3 else "")
        related = [Related("fired here, from event %s" % s.source.name, s.file, s.line, s.col)
                   for s in chains.fired_from(event.id)][:10]
        c.out.append(Diagnostic(
            "BV214", event.file, site.line, site.col,
            "Event %s is fired only by event%s %s, which never happen%s"
            % (event.id, "s" if len(sources) > 1 else "", named,
               "" if len(sources) > 1 else "s"),
            context=context, related=related,
            hint="Each event that fires it is itself triggered only and fired by nothing that "
                 "happens. Show Call Hierarchy (Shift+Alt+H) on the id in VS Code walks the "
                 "chain."))


def _flags(c, elsewhere):
    set_elsewhere, tested_elsewhere, lua, _ = elsewhere
    for scope, names in c.flag_tested.items():
        for name, (rel, node) in names.items():
            if name in c.flag_set[scope] or name in set_elsewhere[scope] or name in lua:
                continue
            c.report("BV208", rel, node, "%s flag `%s` is tested but never set"
                     % (scope.capitalize(), node.value))
    for scope, names in c.flag_set.items():
        for name, (rel, node) in names.items():
            if node.lkey.startswith("clr"):
                continue
            if name in c.flag_tested[scope] or name in tested_elsewhere[scope] or name in lua:
                continue
            c.report("BV209", rel, node, "%s flag `%s` is set but never tested"
                     % (scope.capitalize(), node.value))


def _unguarded_loads(c, root, chains, loads):
    """BV217: a `load_oob` whose file puts units in provinces whose controller nothing on
    the way to it has tested."""
    from ..guards import unguarded, unit_places
    from .. import lexer
    places = {}
    names = None
    for oob, site in loads:
        if oob not in places:
            rel = "history/units/" + oob
            places[oob] = unit_places(parser.parse(lexer.read(root, rel).text).root) \
                if os.path.exists(os.path.join(root, rel)) else []
        guarded = chains.site_guards(site)
        open_ = unguarded(places[oob], guarded)
        if not open_:
            continue
        if names is None:
            names = _province_names(root)
        listed = ", ".join("%s (%s)" % (names[i], i) if i in names else i
                           for i, _ in open_[:4])
        if len(open_) > 4:
            listed += " and %d more" % (len(open_) - 4)
        c.out.append(Diagnostic(
            "BV217", site.file, site.line, site.col,
            "%s puts units in %d province%s nothing checks the controller of: %s"
            % (oob, len(open_), "" if len(open_) == 1 else "s", listed),
            context="load_oob = %s" % oob,
            hint="A loaded unit goes where its file says, even into a province an enemy "
                 "holds. Test each with `controls = <id>` or `<id> = { controller = ... }` in "
                 "the event's trigger, the decision's allow, a limit around the load, or "
                 "whatever fires the event - and load a fallback where the test fails. Hover "
                 "the file name in VS Code for which provinces are tested.",
            related=[Related("unit placed here", "history/units/" + oob, line, 1)
                     for _, line in open_[:10]]))


def _queued_models(c, root, decl):
    """BV218: a brigade of a production line that names a historical model, which the
    line will build with levels on technologies other than the model's (models.py)."""
    from ..models import Models, queued_brigades
    tags = {v[0].upper() for v in decl.names[Kinds.TAG].values()}
    queued = [q for q in queued_brigades(root, decl.unit_techs, getattr(decl, "leaders", None),
                                         tags) if q.tag is not None]
    models = Models(root, decl.unit_techs, tags) if queued else None
    users = {}          # model -> the queued brigades it is built wrong for
    for q in queued:
        built = models.built(q.tag, q.brigade.key, q.number)
        if built is None or not (built.wrong or built.lost):
            continue
        users.setdefault(id(built.model), (built, []))[1].append(q)
        wrong, lost = built.wrong, built.lost
        said = ", ".join("%s %s (model: %s)" % (t, got, want or "none")
                         for t, want, got in wrong[:3])
        if len(wrong) > 3:
            said += " and %d more" % (len(wrong) - 3)
        message = "historical_model = %s builds %s with %d level%s on other technologies" \
            % (q.which.value, q.brigade.key, len(wrong), "" if len(wrong) == 1 else "s")
        message += (": " + said) if wrong else ""
        if lost:
            message += "; %d of the model's levels go%s to no technology" % (
                len(lost), "es" if len(lost) == 1 else "")
        model = built.model
        gap = built.gap
        c.out.append(Diagnostic(
            "BV218", q.file, q.which.line, q.which.value_tok.col if q.which.value_tok else 1,
            message, context="%s = { ... }" % q.brigade.key,
            hint="%s's %s model %d (%s:%d, %s) leaves out %s. A queued brigade takes a "
                 "model's levels in its type's order, skipping what the model leaves out, and "
                 "is built with them by position, so every level after a gap lands on the "
                 "technology before the one it is meant for "
                 "(reversing/findings/FINDINGS-buildqueue.md, section 10). On the map the same "
                 "model is right. BiceLib mends it: call "
                 "`BiceLib.ComplexPatches.fixQueuedHistoricalModel()` in "
                 "script/bicelib_lua.lua. Without it, write the levels out with "
                 "`model = { ... }` - hover the line in VS Code for each technology."
                 % (q.tag, q.brigade.key, model.number, model.file, model.line, q.how,
                    "`%s`, among others" % gap if gap else "technologies of its type"),
            related=[Related("the model", model.file, model.line, 1)]))
    # BV219: the same, once on each model, where it would be mended.
    for built, queued_by in users.values():
        model = built.model
        wrong, lost = built.wrong, built.lost
        message = "%s.%d is queued by %d brigade%s, and a production line builds %s with %d " \
                  "level%s on other technologies" % (
                      model.unit, model.number, len(queued_by),
                      "" if len(queued_by) == 1 else "s",
                      "it" if len(queued_by) == 1 else "them", len(wrong),
                      "" if len(wrong) == 1 else "s")
        if lost:
            message += " and %d going to no technology" % len(lost)
        c.out.append(Diagnostic(
            "BV219", model.file, model.line, 1, message, context=model.unit + ".%d" % model.number,
            hint="It leaves out `%s`, a technology of %s that comes before ones it names. A "
                 "queued brigade takes the model's levels in its type's order, skipping what "
                 "the model leaves out, and is built with them by position "
                 "(reversing/findings/FINDINGS-buildqueue.md, section 10); on the map the "
                 "model is right. BiceLib mends it: call "
                 "`BiceLib.ComplexPatches.fixQueuedHistoricalModel()` in "
                 "script/bicelib_lua.lua. Padding the model with `= 0` lines instead changes "
                 "which model the game picks for a unit, since it scores a model only over "
                 "what it names. Hover the name in VS Code for each technology."
                 % (built.gap, model.unit),
            related=[Related("queued here", q.file, q.which.line,
                             q.which.value_tok.col if q.which.value_tok else 1)
                     for q in queued_by[:10]]))


def _province_names(root):
    """Province id -> its English name, from the PROV<id> localisation keys."""
    names = {}
    for path in sorted(glob.glob(os.path.join(root, "localisation", "*.csv"))):
        for line in _read_text(path).splitlines():
            if line[:4].upper() == "PROV":
                parts = line.split(";")
                key = parts[0].strip()
                if key[4:].isdigit() and len(parts) > 1 and parts[1].strip():
                    names.setdefault(key[4:], parts[1].strip())
    return names


def _variables(c, root, lua, pieces):
    """BV215 and BV216: a variable tested that nothing sets, and one set that nothing
    tests. Names are compared without case, as the game compares them. Lua reads and sets
    variables too, so a name its scripts write in quotes (\\p lua, lower case) counts as
    both, and so does one that starts, ends or has in its middle a piece Lua builds names
    from (\\p pieces: prefixes, suffixes and middles)."""
    set_elsewhere, tested_elsewhere = _variables_elsewhere(root)
    prefixes, suffixes, middles = pieces

    def in_lua(name):
        return name in lua or name.startswith(tuple(prefixes)) \
            or name.endswith(tuple(suffixes)) or any(m in name for m in middles)

    for name, (rel, which, block) in sorted(c.variable_tested.items()):
        if name in c.variable_set or name in set_elsewhere or in_lua(name):
            continue
        value = block.child("value")
        hint = ("`check_variable` on a variable nothing has set finds nothing, makes it at 0 "
                "and compares 0 with `value`")
        number = _number(value.value) if value is not None else 0.0
        if any(block.child(name) is not None for name in S.OPENHOI_CHECK_KEYS):
            hint = "It is 0 where nothing has set it."
        elif number is not None:
            hint += ", so this test is always %s." % ("true" if number <= 0 else "false")
        else:
            hint += "."
        c.report("BV215", rel, which, "Variable `%s` is tested but never set" % which.value,
                 hint=hint + " Often a typo in one of the two names.")
    for name, (rel, node) in sorted({**c.variable_altered, **c.variable_read}.items()):
        if name in c.variable_tested or name in c.variable_set or name in set_elsewhere \
                or in_lua(name):
            continue
        c.report("BV215", rel, node, "Variable `%s` is used but never set" % node.value,
                 hint="It is 0 where nothing has set it. Often a typo in one of the two names.")
    for name, (rel, which) in sorted(c.variable_set.items()):
        if name in c.variable_tested or name in c.variable_read or name in tested_elsewhere or in_lua(name):
            continue
        c.report("BV216", rel, which, "Variable `%s` is set but never tested" % which.value)


def _number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def _flag_images(c, root, decl):
    folder = os.path.join(root, "gfx", "flags")
    present = {f.lower() for f in os.listdir(folder)} if os.path.isdir(folder) else set()
    for low, (name, rel, line) in sorted(decl.names[Kinds.TAG].items()):
        if (low + ".tga") not in present:
            c.out.append(Diagnostic("BV210", rel, line, 1,
                                    "Country `%s` has no gfx/flags/%s.tga" % (name, name),
                                    context=name))
