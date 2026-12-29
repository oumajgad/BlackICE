"""What the engine accepts, read from the mod's own reference pages.

The trigger and effect lists in docs/script were read out of the game - `CTrigger::LoadKey`
and `CEffect::LoadKey` are each one switch over a key's token (reversing/findings/
FINDINGS-script.md) - so they are complete and fixed. This module reads them from those
pages rather than keeping a copy, because a copy drifts from its original and the pages are
what a modder reads anyway. A test pins the counts, so a page edit that breaks the tables
is caught rather than quietly shrinking the schema.

The one copy there is lives inside the bundled exe, so that it can check a mod with no
docs/ folder - an installed copy under tfh/mod. It is taken from docs/script each time the
exe is built and used only when the mod has no pages of its own (locate_keyword_pages).

What the pages do not say - which keys go directly inside an event, an option or a decision
- is in STRUCTURE below, and is inferred from how the mod uses them. Findings that rest on
it say so.
"""

import os
import re
import sys
from dataclasses import dataclass

# How a value is checked. Taken from each keyword's Syntax column.
BOOL, NUMBER, TAG, PROVINCE, BLOCK, ANY = "yes/no", "number", "tag", "province id", "block", "any"

PAGES = ("triggers", "effects", "scopes")
# Where BiceValidator.spec puts the pages inside the exe.
BUNDLED_FOLDER = "keywords"


def _has_pages(folder):
    return all(os.path.isfile(os.path.join(folder, page + ".md")) for page in PAGES)


def locate_keyword_pages(root):
    """(folder, description) of the keyword pages to read for the mod at \\p root.

    The mod's own docs/script first, since that is the source. Then the copy built into
    the exe. Then, when run from source against a mod without docs, the pages of the
    checkout the tool itself sits in.
    """
    own = os.path.join(root, "docs", "script")
    if _has_pages(own):
        return own, "docs/script"
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle is not None:
        folder = os.path.join(bundle, BUNDLED_FOLDER)
        if _has_pages(folder):
            stamp = os.path.join(folder, "BUILT.txt")
            when = open(stamp, encoding="utf-8").read().strip() if os.path.exists(stamp) else ""
            return folder, "built into the exe" + (" (%s)" % when if when else "")
    tool_mod = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    tool_mod = os.path.dirname(tool_mod)
    own = os.path.join(tool_mod, "docs", "script")
    if _has_pages(own):
        return own, "docs/script of %s" % tool_mod
    raise FileNotFoundError("No keyword pages: %s has no docs/script, and this is neither "
                            "the bundled exe nor a copy run from a BlackICE checkout." % root)


@dataclass
class Keyword:
    name: str
    kind: str          # "trigger", "effect", "scope", "header", "option", "combat"
    syntax: str
    value: str         # one of the value types above
    description: str
    unverified: bool
    page: str          # docs/script/<page>.md


@dataclass
class BadKey:
    """A key that reads right and is not a keyword, with what to write instead."""
    name: str
    instead: str
    why: str
    page: str


_ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|(.*)\|\s*$")


def _value_type(syntax, key=""):
    s = syntax.split("#")[0].split("--")[0].lower()
    # Only what follows the keyword's own "=" says what it takes: the Syntax column often
    # shows the scope around it, as in `<province id> = { secede_province = tag }`.
    own = re.search(r"\b%s\s*=?\s*(.*)$" % re.escape(key.lower()), s) if key else None
    if own is not None:
        rhs = own.group(1).strip()
    else:
        rhs = s.split("=", 1)[1].strip() if "=" in s else ""
    if not rhs.startswith("{") and "}" in rhs:
        # The keyword sat inside an example scope: `tag = { end_war = tag2 }`.
        rhs = rhs[:rhs.find("}")].strip()
    if "yes / no" in rhs or "yes/no" in rhs:
        return BOOL
    if rhs.startswith("{"):
        return BLOCK
    if rhs.startswith("<province id>"):
        return PROVINCE
    # `tag2`, `<country tag>`, or a choice of scope words and a tag: `this / from / tag`.
    if re.match(r"tag\d?\b", rhs) or rhs.startswith("<country tag>") \
            or re.fullmatch(r"(this|from|random|tag)( / (this|from|random|tag))+", rhs):
        return TAG
    if re.fullmatch(r"x", rhs):
        return NUMBER
    return ANY


def _cells(rest):
    # Split the rest of a row on unescaped pipes; descriptions never contain a bare one.
    return [c.strip() for c in rest.split("|")]


def _read_tables(path):
    """(section heading, key, other cells) for every keyword row of a page."""
    section = ""
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#"):
                section = line.lstrip("#").strip()
                continue
            match = _ROW.match(line.rstrip("\n"))
            if match:
                yield section, match.group(1), _cells(match.group(2))


_SECTION_KIND = {
    ("triggers", "Event header keys"): "header",
    ("triggers", "Conditions"): "trigger",
    ("triggers", "Combat scope conditions"): "combat",
    ("effects", "Effects"): "effect",
    ("effects", "Inside an option"): "option",
    ("scopes", "Scopes"): "scope",
}


class Schema:
    def __init__(self, docs_dir):
        self.docs_dir = docs_dir
        self.keywords = {}      # lower name -> list of Keyword (a name can be both kinds)
        self.bad_keys = {}      # lower name -> BadKey
        for page in ("triggers", "effects", "scopes"):
            path = os.path.join(docs_dir, page + ".md")
            for section, key, cells in _read_tables(path):
                if page == "triggers" and section == "Keys that do not work":
                    self.bad_keys[key.lower()] = BadKey(key, cells[0].strip("`"),
                                                        cells[1], page)
                    continue
                kind = _SECTION_KIND.get((page, section))
                if kind is None or " " in key:
                    # "country tag", "province id" and the like are placeholders in the
                    # scopes table, handled as declared names rather than keywords.
                    continue
                description, syntax = cells[0], cells[1] if len(cells) > 1 else ""
                syntax = syntax.strip("`")
                value = VALUE_OVERRIDES.get(key.lower(), _value_type(syntax, key))
                self.keywords.setdefault(key.lower(), []).append(Keyword(
                    key, kind, syntax, value, description,
                    "(unverified)" in description, page))

    def kinds(self, key):
        return {k.kind for k in self.keywords.get(key.lower(), ())}

    def get(self, key, kind):
        for k in self.keywords.get(key.lower(), ()):
            if k.kind == kind:
                return k
        return None

    def names(self, kind):
        return {k for k, entries in self.keywords.items() if any(e.kind == kind for e in entries)}


# Where a page's Syntax column is narrower than what the game takes. Each was checked
# against the mod's own use, and against the pages' own examples where they show one.
VALUE_OVERRIDES = {
    # A date, not a number: `date = 1939.5.1`.
    "date": "date",
    # In a province scope these take the country: `is_core = CHI` is the README's own
    # example, and the mod writes the tag form hundreds of times.
    "is_core": "province or tag",
    "add_core": "province or tag",
    "remove_core": "province or tag",
    # `country_units_in_province = THIS` in a province scope, 50 times in the mod.
    "country_units_in_province": "number or tag",
}

# Keys that need no keyword to be valid in a script block: they are scopes the event
# system handles before either switch is consulted. From docs/script/scopes.md, minus the
# ones that are also triggers or effects (those are keywords already).
GENERIC_SCOPES = {"this", "from", "owner", "controller", "capital_scope"}

# The structure of the files themselves, which the keyword pages do not cover. Inferred
# from how the mod writes them: every key here is used hundreds of times in files that work,
# but for `subtitle` and `immediate`, which the mod does not use and the game reads all the same
# (CEvent::LoadKey, reversing/findings/FINDINGS-eventfiles.md).
EVENT_TYPES = {"country_event", "province_event"}
EVENT_KEYS = {
    "id": NUMBER, "title": ANY, "subtitle": ANY, "desc": ANY, "picture": ANY,
    "is_triggered_only": BOOL,
    "fire_only_once": BOOL, "major": BOOL, "trigger": BLOCK, "mean_time_to_happen": BLOCK,
    "immediate": BLOCK, "option": BLOCK,
}
DECISION_CATEGORIES = {"diplomatic_decisions", "political_decisions", "economic_decisions"}
DECISION_KEYS = {"potential": BLOCK, "allow": BLOCK, "effect": BLOCK, "ai_will_do": BLOCK,
                 "major": BOOL}
# What OpenHOI3's enhanced mode reads in a decision and the original steps over, each with
# what it is for: one value each, never a block, which the original cannot step over there
# (OpenHOI3's CDecisionReader.CategoryKey; its docs/mechanics/events.md, section 12). They
# count only where the mod's validator.json says `"openhoi": true`.
OPENHOI_DECISION_KEYS = {
    "openhoi_category": "the group of the decision list it is shown under",
}
# And what it reads there as a block, which the original does not step over
# (its docs/mechanics/events.md, section 9.1): each with what it is for and the keys in it.
OPENHOI_DECISION_BLOCKS = {
    "target": ("offers the decision against each other country its `limit` holds for",
               {"limit": BLOCK}),
}
# OpenHOI3's conditions: of a battle, for a gainable trait's or a tactic's trigger, and of a province: each one line,
# which the original logs as a key it does not know and steps over.
OPENHOI_TRIGGER_KEYS = {
    "openhoi_has_brigade": "a unit of the side - the leader's own, for a gainable trait - holds a "
                           "brigade of that type or unit_group",
    "openhoi_has_carrier": "a fleet of the side has a carrier",
    "openhoi_has_capital": "a fleet of the side has a capital ship that is not a carrier",
    # Not of a battle, but of an on_unit_lost's event (docs/mechanics/events.md, section 8.1).
    "lost_unit": "the brigade, ship or wing of that name is the one an on_unit_lost is fired for",
    # Of a province, in any trigger (OpenHOI3's docs/mechanics/events.md, section 8.2).
    "openhoi_days_encircled": "the province has been encircled (no supply depot, no port in its pocket) for at least that many days",
    "openhoi_days_sieged": "the province has been sieged (enemies around it, no land of its own side beside it) for at least that many days",
}

# Those of them that ask about a battle, and mean nothing in an event's or a decision's trigger.
OPENHOI_BATTLE_KEYS = ("openhoi_has_brigade", "openhoi_has_carrier", "openhoi_has_capital")

# OpenHOI3's effects, for an event or a decision (that engine's docs/mechanics/effects.md,
# section 10, and the mod's docs/openhoi/README.md), and what each does. The original has none
# of them and does not step over a block it does not know here.
OPENHOI_LOAD_OOB = "load_oob_openhoi"
OPENHOI_EFFECT_KEYS = {
    OPENHOI_LOAD_OOB: "loads a file as `load_oob` does, and can put its units in other provinces",
    "if": "does its effects where its limit holds, those of its `else` where not",
    "multiply_variable": "multiplies a variable",
    "cap_variable": "keeps a variable between a least and a most",
    "count_buildings": "counts a building's levels in the controlled provinces into a variable",
    "damage_building": "damages a province's building, which is then repaired",
    "damage_stockpile": "takes a share of the country's stockpile",
    "damage_units": "damages the units standing in a province",
    "remove_unit": "takes the unit of that name out of the game",
    "convert_brigade": "makes the brigade of that name another type at once",
    "upgrade_brigade": "begins the upgrade of the brigade of that name to another type",
    "set_technology": "puts a technology at a level",
    "add_leader_trait": "gives a leader a trait",
    "remove_leader_trait": "takes a trait from a leader",
    "change_leader_skill": "changes a leader's skill",
    "change_law": "puts a law in force",
    "add_nukes": "gives nuclear bombs",
    "add_convoys": "gives transports and escorts",
}


def openhoi_keyword(low):
    """(what it is, what it does) of a keyword of OpenHOI3's, or None. `target` and `else` are
    left out: they are that only in their place."""
    if low in OPENHOI_EFFECT_KEYS:
        return "effect", OPENHOI_EFFECT_KEYS[low]
    if low in OPENHOI_TRIGGER_KEYS:
        return "condition", OPENHOI_TRIGGER_KEYS[low]
    return None


# A figure, or the name of a variable of the country read as the effect runs.
NUMBER_OR_VARIABLE = "number or variable"
# A number whose decimals the engine cuts off.
WHOLE = "whole number"
# A leader's number, or the word for every one.
NUMBER_OR_ALL = "number or all"
# What those that are one value take; the rest are blocks.
OPENHOI_EFFECT_VALUES = {"remove_unit": ANY, "change_law": ANY, "add_nukes": NUMBER}
# The keys of each block, and what it does nothing without: of each group, one at least. `if`
# holds effects and is not here. A tuple is the words a key may be.
_TRAIT = {"leader": NUMBER_OR_ALL, "trait": ANY, "include_inactive": BOOL}
_BRIGADE = {"name": ANY, "type": ANY, "new_name": ANY}
_REACH = {"which": ANY, "value": NUMBER_OR_VARIABLE}
OPENHOI_EFFECT_BLOCKS = {
    "multiply_variable": (_REACH, (("which",), ("value",))),
    "cap_variable": ({"which": ANY, "min": NUMBER_OR_VARIABLE, "max": NUMBER_OR_VARIABLE},
                     (("which",), ("min", "max"))),
    "count_buildings": ({"which": ANY, "building": ANY, "limit": BLOCK},
                        (("which",), ("building",))),
    "damage_building": ({"building": ANY, "damage": NUMBER, "share": NUMBER},
                        (("building",), ("damage", "share"))),
    "damage_stockpile": ({"resource": ("supplies", "fuel", "money", "crude_oil", "metal",
                                       "energy", "rare_materials", "all"), "share": NUMBER},
                         (("resource",), ("share",))),
    "damage_units": ({"strength": NUMBER, "organisation": NUMBER},
                     (("strength", "organisation"),)),
    "convert_brigade": ({**_BRIGADE, "strength": NUMBER, "organisation": NUMBER},
                        (("name",), ("type",))),
    "upgrade_brigade": ({**_BRIGADE, "progress": NUMBER}, (("name",), ("type",))),
    "set_technology": ({"name": ANY, "level": NUMBER_OR_VARIABLE}, (("name",), ("level",))),
    "add_leader_trait": (_TRAIT, (("leader",), ("trait",))),
    "remove_leader_trait": (_TRAIT, (("leader",), ("trait",))),
    "change_leader_skill": ({"leader": NUMBER_OR_ALL, "value": WHOLE, "include_inactive": BOOL},
                            (("leader",), ("value",))),
    "add_convoys": ({"transports": WHOLE, "escorts": WHOLE}, (("transports", "escorts"),)),
}
# The keys of an event fired by a block, `country_event = { id = 1 days = 30 }`.
OPENHOI_EVENT_KEYS = {"id": WHOLE, "days": WHOLE}
# The keys whose value may name a variable, by the block they stand in.
VARIABLE_VALUES = {
    "set_variable": ("value",), "change_variable": ("value",), "multiply_variable": ("value",),
    "cap_variable": ("min", "max"), "set_technology": ("level",),
    "check_variable": ("value", "min", "max"),
}
# What `check_variable` takes there beside the original's two keys (docs/mechanics/triggers.md,
# section 9).
OPENHOI_CHECK_KEYS = ("min", "max")
# load_oob_openhoi's own keys, those of a `relocate` and those of a `to` written as a block.
OPENHOI_LOAD_OOB_KEYS = {"file": ANY, "relocate": BLOCK}
OPENHOI_RELOCATE_KEYS = {"from": "a province id or `any`", "trigger": BLOCK, "to": "a province id or a block"}
OPENHOI_TO_KEYS = {"province": PROVINCE, "trigger": BLOCK}


def openhoi_load_oob_keys(node):
    """The keys of \p node, a block of `load_oob_openhoi`: the effect's own, a `relocate`'s or a
    `to`'s; None for any other block, a `trigger` among them."""
    if node.lkey == OPENHOI_LOAD_OOB:
        return OPENHOI_LOAD_OOB_KEYS
    parent = node.parent
    if node.lkey == "relocate" and parent is not None and parent.lkey == OPENHOI_LOAD_OOB:
        return OPENHOI_RELOCATE_KEYS
    if node.lkey == "to" and parent is not None and parent.lkey == "relocate":
        return OPENHOI_TO_KEYS
    return None


OPTION_KEYS = {"name": ANY, "ai_chance": BLOCK}
MTTH_KEYS = {"days": NUMBER, "months": NUMBER, "years": NUMBER, "modifier": BLOCK}
CHANCE_KEYS = {"factor": NUMBER, "modifier": BLOCK}

# Keyword blocks whose insides are named fields rather than script. Inner keys are inferred
# from use; an unknown one is a warning, not an error.
BLOCK_FIELDS = {
    "add_country_modifier": {"name", "duration"},
    "add_province_modifier": {"name", "duration"},
    "relation": {"who", "value"},
    "threat": {"who", "value"},
    "check_variable": {"which", "value"},
    "set_variable": {"which", "value"},
    "change_variable": {"which", "value"},
    "war": {"target", "attacker_goal", "defender_goal"},
    "add_wargoal": {"target", "war_goal", "type"},
    "has_cb": {"actor", "type"},
    "casus_belli": {"target", "type"},
}
