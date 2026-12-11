#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the role meta-model data and generate every view.

Usage:
    python meta-model/build/build.py                  the generic model, into dist/generic
    python meta-model/build/build.py --profile NAME   profiles/NAME laid over it, into dist/NAME
    python meta-model/build/build.py --no-pdf         skip the PDF export

The data files in meta-model/data are the only source, and a profile adjusts values in them
row by row. Everything under dist is generated and is overwritten on every run.
"""
import csv
import html
import math
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from collections import defaultdict
from pathlib import Path

import networkx as nx
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


NO_PDF = "--no-pdf" in sys.argv


def _option(flag):
    """Read '--flag value' or '--flag=value' from the command line."""
    for i, a in enumerate(sys.argv):
        if a == flag:
            if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith("-"):
                return sys.argv[i + 1]
            raise SystemExit(f"{flag} needs a name, for example: {flag} acme")
        if a.startswith(flag + "="):
            return a.split("=", 1)[1]
    return None


# Every build writes to dist/NAME. Without --profile the name is 'generic': the model as it
# stands, with nothing laid over it, which is both the published model and the reference a
# tailored build is compared against. With --profile NAME the rows in profiles/NAME are laid
# over the data first, and the result is written to dist/NAME beside the generic one.
GENERIC = "generic"
PROFILE_NAME = _option("--profile") or GENERIC
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", PROFILE_NAME):
    raise SystemExit(f"--profile {PROFILE_NAME}: a profile name is lower-case letters, digits and single hyphens")
if PROFILE_NAME == GENERIC:
    PROFILE_DIR = None
else:
    PROFILE_DIR = ROOT.parent / "profiles" / PROFILE_NAME
    if not (PROFILE_DIR / "data").is_dir() and not (PROFILE_DIR / "text").is_dir():
        raise SystemExit(f"--profile {PROFILE_NAME}: expected profiles/{PROFILE_NAME}/data or "
                         f"profiles/{PROFILE_NAME}/text, and found neither")
SOURCE_ROOT = ROOT.parent

EMPHASIS = ("occasional", "regular", "core")
PARTS = ("core", "supporting")
BASES = ("sourced", "board", "decided", "derived", "proposed")
STRENGTHS = ("weak", "moderate", "strong")
LINK_TYPES = ("enables", "influences")
EXTRA_CLASSES = ("Relation", "Method")
SCOPES = ("placed", "later")
ARROW = "\u2192"
MINUS = "\u2212"
WHITE = "#fff"

errors = []


def err(msg):
    errors.append(msg)


# The columns that identify a row in each data file. A profile's rows are matched to the
# generic rows on these, and unique() below checks that its own key list agrees with this one.
KEYS = {
    "area_levels.csv": ["area_id", "level"],
    "area_phases.csv": ["area_id", "phase_id"],
    "area_reach.csv": ["area_id", "reach"],
    "areas.csv": ["area_id"],
    "assertions.csv": ["assert_id"],
    "board_ladder.csv": ["step", "order"],
    "distinction.csv": ["key"],
    "environment.csv": ["party_id"],
    "functions.csv": ["function_id"],
    "index_skills.csv": ["index_id"],
    "input_mapping.csv": ["source", "item", "part"],
    "job_levels.csv": ["track_id", "level"],
    "job_tracks.csv": ["track_id"],
    "kinds.csv": ["kind_id"],
    "levels.csv": ["level"],
    "map_coverage.csv": ["element"],
    "map_leverage.csv": ["var_id"],
    "map_links.csv": ["from_id", "to_id"],
    "map_loops.csv": ["path"],
    "map_variables.csv": ["var_id"],
    "market.csv": ["signal"],
    "methods.csv": ["method_id"],
    "model.csv": ["key"],
    "phases.csv": ["phase_id"],
    "pillar_levels.csv": ["pillar_id", "level"],
    "pillars.csv": ["pillar_id"],
    "reach.csv": ["reach"],
    "relations.csv": ["rel_id"],
    "role_attributes.csv": ["attr_id"],
    "role_choices.csv": ["role_id", "choice"],
    "role_functions.csv": ["role_id", "function_id"],
    "role_job_levels.csv": ["role_id"],
    "role_outcomes.csv": ["role_id", "area_id"],
    "role_profiles.csv": ["role_id", "area_id"],
    "role_side.csv": ["role_id", "attr_id"],
    "role_track.csv": ["role_id", "item"],
    "roles.csv": ["role_id"],
    "rules.csv": ["key"],
    "services.csv": ["service_id"],
    "skill_levels.csv": ["skill_id", "role_id"],
    "skills.csv": ["skill_id"],
    "toolkit.csv": ["tool_id"],
}

overridden = []  # one line per value a profile changed, reported at the end of the build
redundant = []   # profile rows that have stopped differing: the generic model has caught up


def rows_of(path, where):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = []
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            if None in row:
                raise SystemExit(f"{where} line {line_no}: more fields than columns. Is a comma unquoted?")
            rows.append({k.strip(): (v or "").strip() for k, v in row.items()})
        return rows


def read(name):
    """The generic rows of one data file, with the active profile laid over them row by row."""
    rows = rows_of(DATA / name, name)
    if PROFILE_DIR is None:
        return rows
    over = PROFILE_DIR / "data" / name
    if not over.exists():
        return rows
    where = f"profiles/{PROFILE_NAME}/data/{name}"
    keys = KEYS.get(name)
    if keys is None:
        raise SystemExit(f"{where}: no key columns are defined for {name}, so it cannot be overlaid")
    at = {tuple(r[c] for c in keys): r for r in rows}
    for line_no, row in enumerate(rows_of(over, where), start=2):
        missing = [c for c in keys if c not in row]
        if missing:
            raise SystemExit(f"{where} line {line_no}: the key column(s) {', '.join(missing)} must be present")
        k = tuple(row[c] for c in keys)
        base = at.get(k)
        if base is None:
            raise SystemExit(f"{where} line {line_no}: there is no row {' / '.join(k)} in the generic {name}. "
                             f"A profile adjusts rows that already exist; it does not add or remove them.")
        changed = False
        for col, value in row.items():
            if col in keys:
                continue
            if col not in base:
                raise SystemExit(f"{where} line {line_no}: column '{col}' is not in the generic {name}")
            if value != base[col]:
                overridden.append(f"{name}  {' / '.join(k)}  {col}: {base[col] or '(empty)'} -> {value or '(empty)'}")
                changed = True
            base[col] = value
        if not changed:
            redundant.append(f"{where} line {line_no}: {' / '.join(k)} now says what the generic model says")
    return rows


def unique(rows, keys, name):
    if list(KEYS.get(name, keys)) != list(keys):
        raise SystemExit(f"build.py: KEYS[{name!r}] is {KEYS.get(name)}, but the uniqueness check uses "
                         f"{list(keys)}. The two must agree, or a profile would match rows on the wrong columns.")
    seen = set()
    for r in rows:
        k = tuple(r[c] for c in keys)
        if k in seen:
            err(f"{name}: duplicate {' / '.join(x for x in k if x)}")
        seen.add(k)


def num(text, where):
    try:
        return int(text)
    except ValueError:
        err(f"{where}: '{text}' is not a whole number")
        return 0


def by_order(rows):
    return sorted(rows, key=lambda r: int(r["order"]))


# ----------------------------------------------------------------------------
# Load
# ----------------------------------------------------------------------------
model = {r["key"]: r["value"] for r in read("model.csv")}

# ----------------------------------------------------------------------------
# Version and output directory
#
# A build is identified by two numbers. The major is the version of the generic model, declared
# in model.csv and counted in whole numbers. The minor is how far one organisation's tailoring
# has moved since that generic version, declared in profiles/NAME/profile.csv. The generic build
# is always MAJOR.0. Each build writes to dist/NAME/MAJOR.MINOR, so releases sit side by side.
# ----------------------------------------------------------------------------
MAJOR = model.get("version", "")
if not MAJOR.isdigit():
    raise SystemExit(f"model.csv: version is '{MAJOR}'; the generic model is numbered in whole numbers, such as 1")
if PROFILE_DIR is None:
    MINOR, ORG_NAME = "0", None
else:
    settings_file = PROFILE_DIR / "profile.csv"
    if not settings_file.exists():
        raise SystemExit(f"profiles/{PROFILE_NAME}/profile.csv is missing. It declares the organisation's name, "
                         f"the generic version this profile was last reconciled against, and the adjustment number.")
    settings = {r["key"]: r["value"] for r in rows_of(settings_file, f"profiles/{PROFILE_NAME}/profile.csv")}
    ORG_NAME = settings.get("organisation", "")
    MINOR = settings.get("adjustment", "")
    against = settings.get("for_generic", "")
    if not ORG_NAME:
        raise SystemExit(f"profiles/{PROFILE_NAME}/profile.csv: no 'organisation' is named")
    if not MINOR.isdigit():
        raise SystemExit(f"profiles/{PROFILE_NAME}/profile.csv: adjustment is '{MINOR}'; it is a whole number")
    if against != MAJOR:
        raise SystemExit(
            f"profiles/{PROFILE_NAME}/profile.csv says it was written against generic version {against or '(nothing)'}, "
            f"and the generic model is now version {MAJOR}. Read what changed, decide what the profile still needs, "
            f"then set for_generic to {MAJOR} and adjustment back to 0.")
    # Links in the generated HTML are made absolute against repo_url. Left at the generic value, a
    # tailored document would point every link at the public repository, at paths that exist only
    # in the private one, and would carry this profile's name in each of those public URLs.
    if model.get("repo_url") == {r["key"]: r["value"] for r in rows_of(DATA / "model.csv", "model.csv")}.get("repo_url"):
        raise SystemExit(f"profiles/{PROFILE_NAME}/data/model.csv must set repo_url to the repository this profile "
                         f"is published from. It still has the generic one, so every link in the tailored documents "
                         f"would point at the public repository and name this profile in the URL.")

BUILD_VERSION = f"{MAJOR}.{MINOR}"
REPO = SOURCE_ROOT / "dist" / PROFILE_NAME / BUILD_VERSION
VIEWS = REPO / "views"
VIEWS.mkdir(parents=True, exist_ok=True)
DIST_REL = f"dist/{PROFILE_NAME}/{BUILD_VERSION}"   # where this build writes, as a path from the repository root
UP_TO_ROOT = "../" * (DIST_REL.count("/") + 1)  # and the way back out of it, for links in the documents
kinds = by_order(read("kinds.csv"))
relations = by_order(read("relations.csv"))
input_map = read("input_mapping.csv")
phases = by_order(read("phases.csv"))
areas = by_order(read("areas.csv"))
area_phases = read("area_phases.csv")
skills = read("skills.csv")
levels = sorted(read("levels.csv"), key=lambda r: int(r["level"]))
area_levels = read("area_levels.csv")
reach = sorted(read("reach.csv"), key=lambda r: int(r["reach"]))
area_reach = read("area_reach.csv")
pillars = by_order(read("pillars.csv"))
pillar_levels = read("pillar_levels.csv")
distinction = {r["key"]: r["value"] for r in read("distinction.csv")}
roles = by_order(read("roles.csv"))
role_profiles = read("role_profiles.csv")
skill_levels = read("skill_levels.csv")
role_outcomes = read("role_outcomes.csv")
role_choices = read("role_choices.csv")
board = sorted(read("board_ladder.csv"), key=lambda r: (int(r["step"]), int(r["order"])))
assertions = read("assertions.csv")
market = read("market.csv")
role_track = read("role_track.csv")
ADVERTS_FILE = ROOT.parent / "research_notes" / "Job advert sample" / "adverts_coded.csv"
with open(ADVERTS_FILE, newline="", encoding="utf-8-sig") as _f:
    adverts = list(csv.DictReader(_f))
role_attrs = by_order(read("role_attributes.csv"))
role_side = read("role_side.csv")
index_skills = read("index_skills.csv")
methods = read("methods.csv")
map_vars = read("map_variables.csv")
map_links = read("map_links.csv")
map_loops = read("map_loops.csv")
map_leverage = by_order(read("map_leverage.csv"))
map_coverage = read("map_coverage.csv")
functions = by_order(read("functions.csv"))
role_functions = read("role_functions.csv")
services = by_order(read("services.csv"))
toolkit = by_order(read("toolkit.csv"))
environment = by_order(read("environment.csv"))
job_tracks = by_order(read("job_tracks.csv"))
job_levels = read("job_levels.csv")
role_job_levels = read("role_job_levels.csv")

KIND ={r["kind_id"]: r for r in kinds}
KIND_NAMES = [r["name"] for r in kinds]
PHASE = {r["phase_id"]: r for r in phases}
PHASE_ORDER = {r["phase_id"]: int(r["order"]) for r in phases}
AREA = {r["area_id"]: r for r in areas}
AREA_IDS = [r["area_id"] for r in areas]
SKILL = {r["skill_id"]: r for r in skills}
ROLE = {r["role_id"]: r for r in roles}
ROLE_IDS = [r["role_id"] for r in roles]
PILLAR = {r["pillar_id"]: r for r in pillars}
VAR = {r["var_id"]: r for r in map_vars}
LEVEL = {int(r["level"]): r for r in levels}
REACH = {int(r["reach"]): r for r in reach}
TOP_REACH = max(REACH) if REACH else 0
CRAFT_TOP = num(distinction.get("craft_level", "4"), "distinction.csv craft_level")
PILLAR_TOP = num(distinction.get("pillar_level", "4"), "distinction.csv pillar_level")

AREA_PHASES = defaultdict(list)
for r in sorted(area_phases, key=lambda r: PHASE_ORDER.get(r["phase_id"], 99)):
    AREA_PHASES[r["area_id"]].append(r)
AL = {(r["area_id"], num(r["level"], "area_levels.csv")): r for r in area_levels}
AR = {(r["area_id"], num(r["reach"], "area_reach.csv")): r for r in area_reach}
PL = {(r["pillar_id"], num(r["level"], "pillar_levels.csv")): r for r in pillar_levels}
PROFILE = {(r["role_id"], r["area_id"]): r for r in role_profiles}
REQ = {(r["role_id"], r["area_id"]): r.get("requirement", "") for r in role_profiles}
RULES = {r["key"]: r["value"] for r in read("rules.csv")}
SL = {(r["skill_id"], r["role_id"]): num(r["level"], "skill_levels.csv") for r in skill_levels}
OUTC = {(r["role_id"], r["area_id"]): r for r in role_outcomes}
CHOICE = {(r["role_id"], r["choice"]): r for r in role_choices}
SIDE = {(r["role_id"], r["attr_id"]): r for r in role_side}
INDEX = {r["index_id"]: r for r in index_skills}


def entry(role, area):
    return int(PROFILE[(role, area)]["entry_level"])


def creach(role, area):
    return int(PROFILE[(role, area)]["confirm_reach"])


def level_text(n):
    return f"{n} {LEVEL[n]['name']}"


def reach_text(n):
    return f"R{n} {REACH[n]['label']}"


def applies(skill, role):
    """A skill applies to a role when it has no starting reach, or the role's reach has got there."""
    s = SKILL[skill]
    return not s["from_reach"] or int(s["from_reach"]) <= creach(role, s["area_id"])


def pillar_text(role):
    c = CHOICE[(role, "PILLAR")]
    if int(c["k"]) == 0:
        return "None required"
    which = PILLAR[c["restricted_to"]]["name"] if c["restricted_to"] else f"Any {c['k']} of {c['n']}"
    return f"{which}, at P{c['level']}"


def methods_text(role):
    c = CHOICE[(role, "METHODS")]
    k = int(c["k"])
    if k == 0:
        return "Scrum and its variants only"
    text = f"Scrum and its variants, plus at least {k} of {c['n']} further methods"
    text += f" ({c['includes'][0].lower()}{c['includes'][1:]})" if c["includes"] else ""
    return text + (f". {c['k_entry']} on entry" if int(c["k_entry"]) < k else "")


def electives(role):
    return [a for a in AREA_IDS if REQ.get((role, a)) == "elective"]


def mandatory(role):
    return [a for a in AREA_IDS if REQ.get((role, a)) == "mandatory"]


def entry_electives(role):
    """How many of a role's elective areas must be at the full profile on entry."""
    n = len(electives(role))
    if not n:
        return 0
    return max(int(RULES.get("elective_minimum", "1")), int(n * float(RULES.get("elective_share_on_entry", "0.5"))))


def entry_rule_text(role):
    if not electives(role):
        return "Every area, in full."
    return (f"All {len(mandatory(role))} mandatory areas in full, plus any {entry_electives(role)} of the {len(electives(role))} elective areas. "
            "The other elective areas start at the level of the role before and are raised inside the role.")


# ----------------------------------------------------------------------------
# Check 1: unique IDs, valid references and values
# ----------------------------------------------------------------------------
unique(kinds, ["kind_id"], "kinds.csv")
unique(phases, ["phase_id"], "phases.csv")
unique(areas, ["area_id"], "areas.csv")
unique(area_phases, ["area_id", "phase_id"], "area_phases.csv")
unique(skills, ["skill_id"], "skills.csv")
unique(levels, ["level"], "levels.csv")
unique(area_levels, ["area_id", "level"], "area_levels.csv")
unique(reach, ["reach"], "reach.csv")
unique(area_reach, ["area_id", "reach"], "area_reach.csv")
unique(pillars, ["pillar_id"], "pillars.csv")
unique(pillar_levels, ["pillar_id", "level"], "pillar_levels.csv")
unique(roles, ["role_id"], "roles.csv")
unique(role_profiles, ["role_id", "area_id"], "role_profiles.csv")
unique(skill_levels, ["skill_id", "role_id"], "skill_levels.csv")
unique(role_outcomes, ["role_id", "area_id"], "role_outcomes.csv")
unique(role_choices, ["role_id", "choice"], "role_choices.csv")
unique(assertions, ["assert_id"], "assertions.csv")
unique(map_vars, ["var_id"], "map_variables.csv")
unique(map_links, ["from_id", "to_id"], "map_links.csv")

for r in area_phases:
    if r["area_id"] not in AREA:
        err(f"area_phases.csv: unknown area {r['area_id']}")
    if r["phase_id"] not in PHASE:
        err(f"area_phases.csv: unknown phase {r['phase_id']}")
    if r["merges"] and r["merges"] not in PHASE:
        err(f"area_phases.csv: {r['area_id']} {r['phase_id']} merges unknown phase {r['merges']}")
for r in area_levels + area_reach + role_profiles + role_outcomes:
    if r["area_id"] not in AREA:
        err(f"unknown area {r['area_id']}")
for r in role_profiles + role_outcomes + role_choices + skill_levels:
    if r["role_id"] not in ROLE:
        err(f"unknown role {r['role_id']}")
for r in skill_levels:
    if r["skill_id"] not in SKILL:
        err(f"skill_levels.csv: unknown skill {r['skill_id']}")
for r in pillar_levels:
    if r["pillar_id"] not in PILLAR:
        err(f"pillar_levels.csv: unknown pillar {r['pillar_id']}")
for rows, name in ((areas, "areas.csv"), (area_levels, "area_levels.csv"), (area_reach, "area_reach.csv"),
                   (role_profiles, "role_profiles.csv"), (skill_levels, "skill_levels.csv"),
                   (role_outcomes, "role_outcomes.csv"), (role_choices, "role_choices.csv"),
                   (pillar_levels, "pillar_levels.csv")):
    for r in rows:
        if r["basis"] not in BASES:
            err(f"{name}: unknown basis '{r['basis']}'")
for r in role_profiles:
    if r["emphasis"] not in EMPHASIS:
        err(f"role_profiles.csv: {r['role_id']} {r['area_id']} has unknown emphasis '{r['emphasis']}'")

# ----------------------------------------------------------------------------
# Check 2: every input item has exactly one class and a place
# ----------------------------------------------------------------------------
unique(input_map, ["source", "item", "part"], "input_mapping.csv")
for r in input_map:
    if r["class"] not in KIND_NAMES and r["class"] not in EXTRA_CLASSES:
        err(f"input_mapping.csv: '{r['item']}' has unknown class '{r['class']}'")
    if not r["lands_in"]:
        err(f"input_mapping.csv: '{r['item']}' has no place in the model")
    if r["scope"] not in SCOPES:
        err(f"input_mapping.csv: '{r['item']}' has unknown scope '{r['scope']}'")
split_items = defaultdict(set)
for r in input_map:
    split_items[(r["source"], r["item"])].add(r["part"])
for (source, item), parts in split_items.items():
    if len(parts) > 1 and "" in parts:
        err(f"input_mapping.csv: '{item}' appears both whole and in parts")

# ----------------------------------------------------------------------------
# Check 2b: each of the index skills lands in exactly one place
# ----------------------------------------------------------------------------
INDEX_COUNTS = (("ALP", 6), ("FAC", 5), ("COA", 6), ("GLE", 4), ("ADV", 2), ("SRV", 9), ("DEL", 12), ("WOW", 8),
                ("PRD", 4), ("TEC", 10), ("BUS", 3), ("ORG", 8), ("MEA", 7), ("SLF", 3), ("AIX", 8))
INDEX_IDS = [f"{prefix}-{i:02d}" for prefix, n in INDEX_COUNTS for i in range(1, n + 1)]
unique(index_skills, ["index_id"], "index_skills.csv")
for iid in INDEX_IDS:
    if iid not in INDEX:
        err(f"index_skills.csv: {iid} is not placed")
for r in index_skills:
    if r["index_id"] not in INDEX_IDS:
        err(f"index_skills.csv: {r['index_id']} is not a skill of the Skills index")
    if r["lands_as"] not in ("area", "reach", "pillar", "derived", "later"):
        err(f"index_skills.csv: {r['index_id']} has unknown placement '{r['lands_as']}'")
    if r["lands_as"] in ("area", "reach") and r["target"] not in AREA:
        err(f"index_skills.csv: {r['index_id']} points to unknown area {r['target']}")
    if r["lands_as"] == "pillar" and r["target"] not in PILLAR:
        err(f"index_skills.csv: {r['index_id']} points to unknown pillar {r['target']}")
    if r["lands_as"] == "later" and not r["target"]:
        err(f"index_skills.csv: {r['index_id']} waits for an area that is not named")
USED_INDEX = defaultdict(set)
for sk in skills:
    for iid in filter(None, sk["index_ids"].split(";")):
        USED_INDEX[iid].add(sk["area_id"])
        if iid not in INDEX:
            err(f"skills.csv: {sk['skill_id']} cites unknown index skill {iid}")
        elif INDEX[iid]["lands_as"] != "area" or INDEX[iid]["target"] != sk["area_id"]:
            err(f"skills.csv: {sk['skill_id']} cites {iid}, which index_skills.csv places elsewhere")
for r in index_skills:
    if r["lands_as"] == "area" and r["index_id"] not in USED_INDEX:
        err(f"index_skills.csv: {r['index_id']} is placed in {r['target']} but no skill there cites it")

# the methods list: the requirement is a count over it
unique(methods, ["method_id"], "methods.csv")
FURTHER = [m for m in methods if m["family"] == "further"]
SCALING = [m for m in FURTHER if m["scaling"] == "yes"]
for m in methods:
    if m["family"] not in ("scrum", "further"):
        err(f"methods.csv: {m['method_id']} has unknown family {m['family']}")
for r in role_choices:
    if r["choice"] == "METHODS":
        if num(r["n"], "role_choices.csv") != len(FURTHER):
            err(f"{r['role_id']} METHODS: says {r['n']} further methods to choose from, but methods.csv lists {len(FURTHER)}")
        ms = num(r["min_scaling"] or "0", "role_choices.csv")
        if ms > len(SCALING) or ms > num(r["k"], "role_choices.csv"):
            err(f"{r['role_id']} METHODS: asks for {ms} scaling frameworks, which cannot be met")

# ----------------------------------------------------------------------------
# Check 2c: the role side is complete
# ----------------------------------------------------------------------------
unique(role_side, ["role_id", "attr_id"], "role_side.csv")
ATTR_IDS = [a["attr_id"] for a in role_attrs]
for r in role_side:
    if r["role_id"] not in ROLE:
        err(f"role_side.csv: unknown role {r['role_id']}")
    if r["attr_id"] not in ATTR_IDS:
        err(f"role_side.csv: unknown attribute {r['attr_id']}")
    if r["basis"] not in BASES:
        err(f"role_side.csv: unknown basis '{r['basis']}'")
for rid in ROLE_IDS:
    for a in ATTR_IDS:
        if (rid, a) not in SIDE or not SIDE[(rid, a)]["value"]:
            err(f"role side: {rid} has no {a}")

# ----------------------------------------------------------------------------
# Check 3: every skill belongs to one area and one phase of that area
# ----------------------------------------------------------------------------
for s in skills:
    if s["area_id"] not in AREA:
        err(f"skills.csv: {s['skill_id']} has unknown area {s['area_id']}")
    elif s["phase_id"] not in [p["phase_id"] for p in AREA_PHASES[s["area_id"]]]:
        err(f"skills.csv: {s['skill_id']} is in phase {s['phase_id']}, which {s['area_id']} does not have")
    if s["part"] not in PARTS:
        err(f"skills.csv: {s['skill_id']} has unknown part '{s['part']}'")
    if s["from_reach"] and not 1 <= num(s["from_reach"], f"skills.csv {s['skill_id']}") <= TOP_REACH:
        err(f"skills.csv: {s['skill_id']} starts at a reach that is not on the scale")
for a in AREA_IDS:
    if not AREA_PHASES[a]:
        err(f"{a}: no work cycle")
    for p in AREA_PHASES[a]:
        if not any(s["area_id"] == a and s["phase_id"] == p["phase_id"] for s in skills):
            err(f"{a}: phase {p['phase_id']} has no skill")

# ----------------------------------------------------------------------------
# Check 4: every level of every area has all three statements
# ----------------------------------------------------------------------------
for a in AREA_IDS:
    for n in range(1, CRAFT_TOP + 1):
        row = AL.get((a, n))
        if not row:
            err(f"{a}: level {n} has no statements")
            continue
        for field in ("skill", "behaviour", "outcome", "evidence"):
            if not row[field]:
                err(f"{a}: level {n} has no {field} statement")
    if any(k[0] == a and k[1] > CRAFT_TOP for k in AL):
        err(f"{a}: has statements above level {CRAFT_TOP}; level 5 is described once, for the whole person")
    for n in REACH:
        if (a, n) not in AR:
            err(f"{a}: reach R{n} has no meaning or minimum level")

# ----------------------------------------------------------------------------
# Checks 5 to 7: reach within skill, no role at level 5, both gates
# ----------------------------------------------------------------------------
for rid in ROLE_IDS:
    for a in AREA_IDS:
        if (rid, a) not in PROFILE:
            err(f"{rid} {a}: no entry gate (no profile row)")
            continue
        p = PROFILE[(rid, a)]
        lvl, rch = num(p["entry_level"], "role_profiles.csv"), num(p["confirm_reach"], "role_profiles.csv")
        if rch not in REACH:
            err(f"{rid} {a}: reach R{rch} is not on the scale")
        elif (a, rch) in AR and lvl < int(AR[(a, rch)]["min_level"]):
            err(f"{rid} {a}: reach R{rch} needs at least level {AR[(a, rch)]['min_level']}, but the role enters at level {lvl}")
        if lvl > CRAFT_TOP:
            err(f"{rid} {a}: requires level {lvl}; no role may require more than level {CRAFT_TOP}")
        o = OUTC.get((rid, a))
        if not o or not o["own_output"] or not o["team_result"] or not o["period"]:
            err(f"{rid} {a}: no confirmation gate (own output, result in the teams and period are all needed)")
for (skill, rid), lvl in SL.items():
    if lvl > CRAFT_TOP:
        err(f"{skill}: role {rid} requires level {lvl}; no role may require more than level {CRAFT_TOP}")
    cap = SKILL[skill].get("cap", "") if skill in SKILL else ""
    if cap and lvl > int(cap):
        err(f"{skill}: role {rid} requires level {lvl}, above the cap of {cap} set for this skill")

# mandatory and elective areas; what is needed on entry
for r in role_profiles:
    if r.get("requirement") not in ("mandatory", "elective"):
        err(f"role_profiles.csv: {r['role_id']} {r['area_id']} must be mandatory or elective")
if ROLE_IDS:
    if electives(ROLE_IDS[0]):
        err(f"{ROLE_IDS[0]}: the first role on the ladder has no role before it, so it cannot have elective areas")
    for rid in ROLE_IDS[1:]:
        if not mandatory(rid):
            err(f"{rid}: has no mandatory area")
for a, b in zip(ROLE_IDS, ROLE_IDS[1:]):
    ca, cb = CHOICE.get((a, "METHODS")), CHOICE.get((b, "METHODS"))
    if ca and cb and not int(ca["k"]) <= num(cb["k_entry"], "role_choices.csv") <= int(cb["k"]):
        err(f"{b} METHODS: the number on entry must lie between the role before ({ca['k']}) and the role's own ({cb['k']})")

# ----------------------------------------------------------------------------
# Check 8: every choice requirement can be met
# ----------------------------------------------------------------------------
for rid in ROLE_IDS:
    for choice in ("PILLAR", "METHODS"):
        c = CHOICE.get((rid, choice))
        if not c:
            err(f"{rid}: no {choice} requirement")
            continue
        k, n, lvl = num(c["k"], "role_choices.csv"), num(c["n"], "role_choices.csv"), num(c["level"], "role_choices.csv")
        if k > n:
            err(f"{rid} {choice}: asks for {k} of {n}, which cannot be met")
        if choice == "PILLAR":
            if c["restricted_to"] and c["restricted_to"] not in PILLAR:
                err(f"{rid} PILLAR: restricted to unknown pillar {c['restricted_to']}")
            pool = 1 if c["restricted_to"] else len(pillars)
            if n != pool:
                err(f"{rid} PILLAR: says {n} to choose from, but there are {pool}")
            if k > 0 and not 1 <= lvl <= PILLAR_TOP:
                err(f"{rid} PILLAR: level P{lvl} is not on the scale")
            if lvl >= PILLAR_TOP:
                err(f"{rid} PILLAR: requires P{lvl}; the top pillar level belongs to level 5, which no role requires")
for p in PILLAR:
    for n in range(1, PILLAR_TOP + 1):
        if (p, n) not in PL or not PL[(p, n)]["description"]:
            err(f"pillar {p}: level P{n} has no description")

# ----------------------------------------------------------------------------
# Check 9: nothing falls from left to right
# ----------------------------------------------------------------------------
if not errors:
    for a, b in zip(ROLE_IDS, ROLE_IDS[1:]):
        for area in AREA_IDS:
            if entry(b, area) < entry(a, area):
                err(f"{area}: entry level falls from {a} to {b}")
            if creach(b, area) < creach(a, area):
                err(f"{area}: reach falls from {a} to {b}")
        for choice in ("PILLAR", "METHODS"):
            if int(CHOICE[(b, choice)]["k"]) < int(CHOICE[(a, choice)]["k"]):
                err(f"{choice}: the number required falls from {a} to {b}")
        if int(CHOICE[(b, "PILLAR")]["level"]) < int(CHOICE[(a, "PILLAR")]["level"]):
            err(f"PILLAR: level falls from {a} to {b}")
        for s in SKILL:
            if (s, a) in SL and (s, b) in SL and SL[(s, b)] < SL[(s, a)]:
                err(f"{s}: level falls from {a} to {b}")

# ----------------------------------------------------------------------------
# Check 10: roll-up by the threshold rule, over the skills that apply at the role's reach
# ----------------------------------------------------------------------------
ROLLUP = {}
if not errors:
    for area in AREA_IDS:
        for rid in ROLE_IDS:
            mine = [s for s in skills if s["area_id"] == area]
            for s in mine:
                has = (s["skill_id"], rid) in SL
                if applies(s["skill_id"], rid) and not has:
                    err(f"{s['skill_id']}: applies to {rid} at its reach but has no level")
                if not applies(s["skill_id"], rid) and has:
                    err(f"{s['skill_id']}: has a level for {rid}, but only applies from reach R{s['from_reach']}")
            core = [s["skill_id"] for s in mine if s["part"] == "core" and applies(s["skill_id"], rid)]
            supp = [s["skill_id"] for s in mine if s["part"] == "supporting" and applies(s["skill_id"], rid)]
            best = 0
            for n in range(1, CRAFT_TOP + 1):
                if core and all(SL.get((s, rid), 0) >= n for s in core) and all(SL.get((s, rid), 0) >= n - 1 for s in supp):
                    best = n
            ROLLUP[(rid, area)] = best
            if best != entry(rid, area):
                err(f"{area}: role {rid} enters at level {entry(rid, area)} but its skills roll up to {best}")

# ----------------------------------------------------------------------------
# Steps
# ----------------------------------------------------------------------------
steps = []
if not errors:
    for n, (a, b) in enumerate(zip(ROLE_IDS, ROLE_IDS[1:]), start=1):
        changes = []
        for area in AREA_IDS:
            name = AREA[area]["name"]
            pb = PROFILE[(b, area)]
            if entry(b, area) > entry(a, area):
                changes.append({"key": f"{area}:level", "short": f"level {entry(a, area)} {ARROW} {entry(b, area)}", "delta": entry(b, area) - entry(a, area), "basis": pb["basis"], "note": pb["note"],
                                "text": f"{name}: entry level {level_text(entry(a, area))} {ARROW} {level_text(entry(b, area))}"})
            if creach(b, area) > creach(a, area):
                changes.append({"key": f"{area}:reach", "short": f"reach R{creach(a, area)} {ARROW} R{creach(b, area)}", "delta": creach(b, area) - creach(a, area), "basis": pb["basis"], "note": pb["note"],
                                "text": f"{name}: reach {reach_text(creach(a, area))} {ARROW} {reach_text(creach(b, area))}"})
            added = [s for s in skills if s["area_id"] == area and applies(s["skill_id"], b) and not applies(s["skill_id"], a)]
            if added:
                changes.append({"key": f"{area}:skills", "short": f"+{len(added)} skill" + ("s" if len(added) > 1 else ""), "delta": len(added), "basis": "proposed",
                                "note": "Skills that exist only from this reach upward.",
                                "text": f"{name}: skills added: " + "; ".join(s["name"][0].lower() + s["name"][1:] for s in added)})
            ea, eb = PROFILE[(a, area)]["emphasis"], pb["emphasis"]
            if ea != eb:
                changes.append({"key": f"{area}:emphasis", "short": f"emphasis {ea} {ARROW} {eb}", "delta": 0, "basis": pb["basis"], "note": "", "info": True,
                                "text": f"{name}: emphasis {ea} {ARROW} {eb}"})
        pa, pb = CHOICE[(a, "PILLAR")], CHOICE[(b, "PILLAR")]
        if pillar_text(a) != pillar_text(b):
            delta = int(pb["level"]) - int(pa["level"])
            changes.append({"key": "PILLAR", "short": f"{pillar_text(a)[0].lower()}{pillar_text(a)[1:]} {ARROW} {pillar_text(b)[0].lower()}{pillar_text(b)[1:]}", "delta": delta, "basis": pb["basis"], "note": pb["note"], "info": delta == 0,
                            "text": f"Second pillar: {pillar_text(a)[0].lower()}{pillar_text(a)[1:]} {ARROW} {pillar_text(b)[0].lower()}{pillar_text(b)[1:]}"})
        ma, mb = CHOICE[(a, "METHODS")], CHOICE[(b, "METHODS")]
        if int(mb["k"]) > int(ma["k"]):
            changes.append({"key": "METHODS", "short": f"at least {ma['k']} {ARROW} at least {mb['k']} of {mb['n']}", "delta": int(mb["k"]) - int(ma["k"]), "basis": mb["basis"], "note": mb["note"],
                            "text": f"Further methods: at least {ma['k']} {ARROW} at least {mb['k']} of {mb['n']}"
                                    + (f" ({mb['includes'][0].lower()}{mb['includes'][1:]})" if mb["includes"] else "")})
        steps.append({"n": n, "from": a, "to": b, "changes": changes, "size": sum(c["delta"] for c in changes)})

# ----------------------------------------------------------------------------
# Check 11: reconciliation with the workshop board
# ----------------------------------------------------------------------------
BOARD_MAP = defaultdict(set)
VALID_KEYS = {"PILLAR", "METHODS"} | {f"{a}:{k}" for a in AREA_IDS for k in ("level", "reach", "skills")}
for r in board:
    n = num(r["step"], "board_ladder.csv")
    if r["status"] not in ("mapped", "later"):
        err(f"board_ladder.csv: '{r['item']}' has unknown status {r['status']}")
    if r["status"] == "mapped" and not r["maps_to"]:
        err(f"board_ladder.csv: '{r['item']}' is marked mapped but maps to nothing")
    if r["status"] == "later" and not r["note"]:
        err(f"board_ladder.csv: '{r['item']}' is not placed yet but does not say where it will go")
    for key in filter(None, r["maps_to"].split(";")):
        if key not in VALID_KEYS:
            err(f"board_ladder.csv: '{r['item']}' maps to unknown {key}")
            continue
        step = next((s for s in steps if s["n"] == n), None)
        if steps and (not step or not any(c["key"] == key for c in step["changes"])):
            err(f"board_ladder.csv: '{r['item']}' maps to {key}, which does not change in step {n}")
        BOARD_MAP[n].add(key)
for s in steps:
    for c in s["changes"]:
        c["on_board"] = c["key"] in BOARD_MAP[s["n"]]

# ----------------------------------------------------------------------------
# Check 12: decisions written as assertions
# ----------------------------------------------------------------------------
ASSERT_RESULT = {}


def actual_value(role, element):
    subject, _, field = element.partition(":")
    if subject in AREA and (role, subject) in PROFILE:
        p = PROFILE[(role, subject)]
        if field == "level":
            return int(p["entry_level"]), level_text(int(p["entry_level"]))
        if field == "reach":
            return int(p["confirm_reach"]), reach_text(int(p["confirm_reach"]))
        if field == "emphasis":
            return p["emphasis"], p["emphasis"]
        if field == "requirement":
            return p["requirement"], p["requirement"]
    if subject in ("PILLAR", "METHODS") and (role, subject) in CHOICE:
        c = CHOICE[(role, subject)]
        if field in ("k", "level", "k_entry"):
            return int(c[field]), c[field]
        if field == "restricted_to":
            return c["restricted_to"], PILLAR[c["restricted_to"]]["name"] if c["restricted_to"] in PILLAR else "any pillar"
    return None, "missing"


if not errors:
    for a in assertions:
        actual, shown = actual_value(a["role_id"], a["element"])
        if actual is None:
            err(f"assertions.csv: {a['assert_id']} points to unknown element {a['element']}")
            continue
        want = int(a["value"]) if isinstance(actual, int) else a["value"]
        ok = {"eq": actual == want, "le": isinstance(actual, int) and actual <= want,
              "ge": isinstance(actual, int) and actual >= want}.get(a["op"], False)
        ASSERT_RESULT[a["assert_id"]] = shown
        if not ok:
            err(f"Decision {a['assert_id']} is contradicted: {a['description']} (the model has {shown})")

# ----------------------------------------------------------------------------
# Balance
# ----------------------------------------------------------------------------
largest = max((s["size"] for s in steps), default=0)
for s in steps:
    s["light"] = largest > 0 and s["size"] < largest / 2
    # the size needed to enter: mandatory areas, the pillar, the methods asked on entry,
    # and the smallest (or largest) choice of electives
    b = s["to"]
    # reach is not part of the entry gate: it is confirmed in the role, so it is counted apart
    area_size = {a: sum(c["delta"] for c in s["changes"] if c["key"].startswith(a + ":") and c["key"] != a + ":reach")
                 for a in AREA_IDS}
    s["reach_size"] = sum(c["delta"] for c in s["changes"] if c["key"].endswith(":reach"))
    fixed = sum(area_size[a] for a in mandatory(b))
    fixed += sum(c["delta"] for c in s["changes"] if c["key"] == "PILLAR")
    fixed += int(CHOICE[(b, "METHODS")]["k_entry"]) - int(CHOICE[(s["from"], "METHODS")]["k"])
    chosen = sorted(area_size[a] for a in electives(b))
    k = entry_electives(b)
    s["entry_min"] = fixed + sum(chosen[:k])
    s["entry_max"] = fixed + sum(chosen[len(chosen) - k:]) if k else fixed
    s["inside"] = s["size"] - s["reach_size"] - s["entry_min"]

# ----------------------------------------------------------------------------
# System map: loops and leverage
# ----------------------------------------------------------------------------
for v in map_vars:
    if v["kind"] not in KIND:
        err(f"map_variables.csv: {v['var_id']} has unknown kind {v['kind']}")
for l in map_links:
    for end in ("from_id", "to_id"):
        if l[end] not in VAR:
            err(f"map_links.csv: unknown variable {l[end]}")
    if l["type"] not in LINK_TYPES:
        err(f"map_links.csv: {l['from_id']}>{l['to_id']} has unknown type {l['type']}")
    if l["sign"] not in ("+", "-"):
        err(f"map_links.csv: {l['from_id']}>{l['to_id']} has sign {l['sign']!r}")
    if l["strength"] not in STRENGTHS:
        err(f"map_links.csv: {l['from_id']}>{l['to_id']} has unknown strength {l['strength']}")
    if not l["reason"]:
        err(f"map_links.csv: {l['from_id']}>{l['to_id']} has no reason")
LINK = {(l["from_id"], l["to_id"]): l for l in map_links}
G = nx.DiGraph()
G.add_nodes_from(VAR)
G.add_edges_from(k for k in LINK if k[0] in VAR and k[1] in VAR)


def canonical(nodes):
    i = nodes.index(min(nodes))
    return ">".join(nodes[i:] + nodes[:i])


NAMED = {canonical(r["path"].split(">")): r for r in map_loops}
loops = []
for cyc in nx.simple_cycles(G):
    edges = [(cyc[i], cyc[(i + 1) % len(cyc)]) for i in range(len(cyc))]
    strengths = [LINK[e]["strength"] for e in edges]
    reinforcing = sum(1 for e in edges if LINK[e]["sign"] == "-") % 2 == 0
    if not reinforcing:
        mark = "Brake"
    elif all(s == "strong" for s in strengths):
        mark = "Self-amplifying"
    elif "weak" not in strengths:
        mark = "Amplifying"
    else:
        mark = "Mild"
    sig = canonical(list(cyc))
    start = NAMED[sig]["path"].split(">")[0] if sig in NAMED else min(cyc)
    i = cyc.index(start)
    loops.append({"nodes": cyc[i:] + cyc[:i], "edges": edges, "kind": "R" if reinforcing else "B", "mark": mark, "sig": sig,
                  "delay": any(LINK[e]["delay"] for e in edges),
                  "name": NAMED[sig]["name"] if sig in NAMED else "", "story": NAMED[sig]["story"] if sig in NAMED else ""})
for sig, r in NAMED.items():
    if not any(lp["sig"] == sig for lp in loops):
        err(f"map_loops.csv: '{r['name']}' is not a loop in the link table")
MARK_RANK = {"Self-amplifying": 0, "Amplifying": 1, "Mild": 2, "Brake": 3}
for kind in ("R", "B"):
    group = sorted((lp for lp in loops if lp["kind"] == kind),
                   key=lambda lp: (not lp["name"], MARK_RANK[lp["mark"]], len(lp["nodes"]), lp["sig"]))
    for i, lp in enumerate(group, start=1):
        lp["id"] = f"{kind}{i}"
loops.sort(key=lambda lp: (lp["kind"] != "R", int(lp["id"][1:])))
R_COUNT = {v: sum(1 for lp in loops if lp["kind"] == "R" and v in lp["nodes"]) for v in VAR}
for r in map_leverage:
    if r["var_id"] not in VAR:
        err(f"map_leverage.csv: unknown variable {r['var_id']}")
    elif VAR[r["var_id"]]["actionable"] != "yes":
        err(f"map_leverage.csv: {r['var_id']} is listed as a leverage point but is not marked as something that can be acted on")

# ----------------------------------------------------------------------------
# System map: every element of the model has a place on it
# ----------------------------------------------------------------------------
COVER_FIXED = ("METHODS", "PILLAR", "REACH", "TRACK", "ROLE", "ENTRY", "JOBLEVEL")
COVER = {r["element"]: r for r in map_coverage}
unique(map_coverage, ("element",), "map_coverage.csv")
for el in list(AREA_IDS) + list(COVER_FIXED):
    if el not in COVER:
        err(f"map_coverage.csv: the model element {el} has no place on the system map")
for r in map_coverage:
    if r["element"] not in AREA and r["element"] not in COVER_FIXED:
        err(f"map_coverage.csv: unknown element '{r['element']}'")
    ids = [v for v in r["var_ids"].split(";") if v]
    if not ids:
        err(f"map_coverage.csv: {r['element']} names no variable")
    for v in ids:
        if v not in VAR:
            err(f"map_coverage.csv: {r['element']} names the unknown variable {v}")
    known = [v for v in ids if v in VAR]
    for v in known[1:]:
        if not nx.has_path(G, known[0], v):
            err(f"map_coverage.csv: {r['element']}: the map has no path from {VAR[known[0]]['name']} to {VAR[v]['name']}")

# ----------------------------------------------------------------------------
# Track record: what the confirmation gate asks of the past
# ----------------------------------------------------------------------------
# The gate each item belongs to. Decided on 11 December 2026: the years are what a candidate
# brings to the role, so they are asked at entry; the rest is what the role shows, so it is asked
# at confirmation. Methodology 8.1.
TRACK_ITEMS = (("practice", "Time in practice", "Entry"), ("coaching_hours", "Coaching hours", "Confirmation"),
               ("breadth", "Breadth of settings", "Confirmation"), ("changes", "Changes taken part in or led", "Confirmation"))
TRACK_LABEL = {item: label for item, label, _ in TRACK_ITEMS}
TRACK_GATE = {item: gate for item, _, gate in TRACK_ITEMS}
TRACK_COUNTED = ("practice", "coaching_hours")
TRACK = {(r["role_id"], r["item"]): r for r in role_track}
unique(role_track, ("role_id", "item"), "role_track.csv")
for r in role_track:
    if r["role_id"] not in ROLE:
        err(f"role_track.csv: unknown role '{r['role_id']}'")
    if r["item"] not in TRACK_LABEL:
        err(f"role_track.csv: unknown item '{r['item']}'")
    if r["basis"] not in BASES:
        err(f"role_track.csv: {r['role_id']} {r['item']} has unknown basis '{r['basis']}'")
    if not r["statement"]:
        err(f"role_track.csv: {r['role_id']} {r['item']} has no statement")
for item, label, _gate in TRACK_ITEMS:
    before = None
    for rid in ROLE_IDS:
        r = TRACK.get((rid, item))
        if not r:
            err(f"role_track.csv: role {rid} has no row for '{item}'")
            continue
        if item in TRACK_COUNTED:
            amount = num(r["amount"], f"role_track.csv {rid} {item}")
            if before is not None and amount < before:
                err(f"role_track.csv: '{item}' falls from {before} to {amount} at role {rid}")
            before = amount


def track_short(rid):
    parts = [TRACK[(rid, item)]["statement"] for item in TRACK_LABEL
             if (rid, item) in TRACK and TRACK[(rid, item)]["amount"] not in ("", "0")]
    if not any(TRACK.get((rid, item), {}).get("amount") not in ("", "0") for item in TRACK_COUNTED):
        return "None required."
    return " ".join(parts)


# ----------------------------------------------------------------------------
# Job market: what the coded advert sample says about each area
# ----------------------------------------------------------------------------
ADVERT_COLUMNS = {"FAC": "facilitation", "COA": "coaching", "TDV": "team_development", "TEA": "teaching_mentoring",
                  "ALP": "agile_lean_practice", "WOW": "ways_of_working_design", "DEL": "delivery_project_management",
                  "MEA": "measurement_improvement", "TRN": "change_transformation", "LDR": "leadership_management",
                  "ADV": "advising", "PRD": "product_value", "TEC": "technical_literacy", "SLF": "self_mastery_ethics"}
TITLE_GROUPS = (("SM", "Scrum Master"), ("ADL", "Agile Delivery Lead"), ("AC", "Agile Coach"), ("EAC", "Enterprise Agile Coach"))
ADVERT_N = {g: sum(1 for r in adverts if r["title_group"] == g) for g, _ in TITLE_GROUPS}
for g, label in TITLE_GROUPS:
    if not ADVERT_N[g]:
        err(f"adverts_coded.csv: no adverts for the title group {g}")


def advert_share(g, test):
    n = ADVERT_N[g]
    return round(100 * sum(1 for r in adverts if r["title_group"] == g and test(r)) / n) if n else 0


def advert_median(g, value):
    vals = sorted(v for v in (value(r) for r in adverts if r["title_group"] == g) if v is not None)
    if not vals:
        return None
    mid = len(vals) // 2
    return vals[mid] if len(vals) % 2 else (vals[mid - 1] + vals[mid]) / 2


def advert_years(r):
    m = re.search(r"(\d+)[^a-zA-Z]{0,12}years", r["years_experience"])
    return int(m.group(1)) if m else None


def advert_methods(r):
    return len([m for m in re.split(r";\s*", r["methods_named"]) if m.strip()])


EMPH_RANK = {"core": 3, "regular": 2, "occasional": 1}
MARKET_AREAS = []
for a in AREA_IDS:
    col = ADVERT_COLUMNS.get(a)
    if not col or (adverts and col not in adverts[0]):
        err(f"Job advert sample: capability area {a} has no column in adverts_coded.csv")
        continue
    s = {g: advert_share(g, lambda r, col=col: r[col] == "1") for g, _ in TITLE_GROUPS}
    change = s["EAC"] - s["SM"]
    first, last = ROLE_IDS[0], ROLE_IDS[-1]
    level_rises = entry(last, a) > entry(first, a)
    emph_change = EMPH_RANK[PROFILE[(last, a)]["emphasis"]] - EMPH_RANK[PROFILE[(first, a)]["emphasis"]]
    if max(s.values()) < 40:
        pattern, agrees = "Rarely named", "Not from adverts"
        reading = "Adverts seldom name it. The model takes it from the published frameworks."
    elif change >= 20:
        pattern = "Rises along the ladder"
        agrees = "Agrees" if level_rises or emph_change > 0 else "Differs"
        reading = "In the model the level rises too." if level_rises else (
            "In the model the emphasis rises." if emph_change > 0 else "The model keeps level and emphasis the same along the ladder.")
    elif change <= -20:
        pattern = "Falls along the ladder"
        agrees = "Agrees" if emph_change < 0 else "Differs"
        reading = "In the model the level stays and the emphasis falls." if emph_change < 0 else (
            "The model does not lower the emphasis along the ladder.")
    elif min(s.values()) >= 50:
        pattern, agrees, reading = "Asked for at every title", "Agrees", "Every role in the model has it."
    else:
        pattern, agrees, reading = "No clear pattern", "Open", "The shares neither rise nor fall clearly."
    MARKET_AREAS.append({"area": a, "share": s, "pattern": pattern, "agrees": agrees, "reading": reading})

SIGNAL_VALUES = {
    "delivery_accountable": lambda g: f"{advert_share(g, lambda r: r['delivery_accountable'] == '1')}%",
    "senior_people": lambda g: f"{advert_share(g, lambda r: r['people_served'] in ('senior_leaders', 'executives'))}%",
    "domain_knowledge": lambda g: f"{advert_share(g, lambda r: 'domain_or_industry_knowledge' in r['second_pillar'])}%",
    "leadership_experience": lambda g: f"{advert_share(g, lambda r: 'leadership_experience' in r['second_pillar'])}%",
    "methods_named": lambda g: f"{advert_median(g, advert_methods):g}",
    "years_experience": lambda g: f"{advert_median(g, advert_years):g}",
}
MARKET_SIGNALS = []
for r in market:
    if r["signal"] not in SIGNAL_VALUES:
        err(f"market.csv: unknown signal '{r['signal']}'")
        continue
    MARKET_SIGNALS.append([r["name"]] + [SIGNAL_VALUES[r["signal"]](g) for g, _ in TITLE_GROUPS] + [r["reading"]])
MARKET_HEAD = ["Capability area"] + [f"{label} (n={ADVERT_N[g]})" for g, label in TITLE_GROUPS] + ["Pattern", "Against the model", "Reading"]
MARKET_TABLE = [[AREA[m["area"]]["name"]] + [f"{m['share'][g]}%" for g, _ in TITLE_GROUPS] + [m["pattern"], m["agrees"], m["reading"]]
                for m in MARKET_AREAS]
SIGNAL_HEAD = ["Signal"] + [label for g, label in TITLE_GROUPS] + ["Reading"]
MARKET_LIMITS = (
    f"The figures come from {len(adverts)} job adverts collected and coded in this project "
    "(`research_notes/Job advert sample`). Each figure is the share of a title's adverts that name the area in words, "
    "which is less than what the roles need. The sample is a snapshot of late 2026, in English only, and two countries supply 41% of it. "
    f"The Enterprise Agile Coach group is small ({ADVERT_N['EAC']} adverts), so one advert moves a share by about 7 points. "
    "No advert group exists for the Agile Team Coach: the title is not on the market. The Agile Delivery Lead is shown as its nearest neighbour on the delivery side. "
    "Pay is not compared, because salaries are stated in mixed currencies and periods.")

# ----------------------------------------------------------------------------
# The role side, second part: functions, services, toolkit and the people around the role
# ----------------------------------------------------------------------------
FUNCTION = {r["function_id"]: r for r in functions}
FUNCTION_PARTS = ("performs", "contributes", "none")
PART_LABEL = {"performs": "Performs", "contributes": "Contributes", "none": "No part"}
RELATIONSHIPS = ("client", "partner", "sponsor", "source", "peer")
RELATIONSHIP_LABEL = {"client": "Client", "partner": "Partner", "sponsor": "Sponsor; the coach reports to this manager",
                      "source": "Gives the role its inputs", "peer": "Peer"}
RF = {(r["role_id"], r["function_id"]): r for r in role_functions}
unique(functions, ("function_id",), "functions.csv")
unique(role_functions, ("role_id", "function_id"), "role_functions.csv")
unique(services, ("service_id",), "services.csv")
unique(toolkit, ("tool_id",), "toolkit.csv")
unique(environment, ("party_id",), "environment.csv")
for f in functions:
    ids = [a for a in f["area_ids"].split(";") if a]
    if not ids:
        err(f"functions.csv: {f['function_id']} draws on no capability area")
    for a in ids:
        if a not in AREA:
            err(f"functions.csv: {f['function_id']} names the unknown area {a}")
    if not f["statement"] or not f["works_with"]:
        err(f"functions.csv: {f['function_id']} needs a statement and who it works with")
    if f["basis"] not in BASES:
        err(f"functions.csv: {f['function_id']} has unknown basis '{f['basis']}'")
FUNCTION_AREAS = {f["function_id"]: [a for a in f["area_ids"].split(";") if a in AREA] for f in functions}
for a in AREA_IDS:
    if not any(a in ids for ids in FUNCTION_AREAS.values()):
        err(f"functions.csv: no function draws on the capability area {a}")
for r in role_functions:
    if r["role_id"] not in ROLE:
        err(f"role_functions.csv: unknown role '{r['role_id']}'")
    if r["function_id"] not in FUNCTION:
        err(f"role_functions.csv: unknown function '{r['function_id']}'")
    if r["part"] not in FUNCTION_PARTS:
        err(f"role_functions.csv: {r['role_id']} {r['function_id']} has unknown part '{r['part']}'")
    if not r["how"]:
        err(f"role_functions.csv: {r['role_id']} {r['function_id']} does not say how")
    if r["basis"] not in BASES:
        err(f"role_functions.csv: {r['role_id']} {r['function_id']} has unknown basis '{r['basis']}'")
for f in functions:
    for rid in ROLE_IDS:
        if (rid, f["function_id"]) not in RF:
            err(f"role_functions.csv: {rid} has no part stated in the function {f['function_id']}")
    if not any(RF.get((rid, f["function_id"]), {}).get("part") == "performs" for rid in ROLE_IDS):
        err(f"functions.csv: no role performs the function {f['function_id']}")


def has_part(rid, fid):
    return RF.get((rid, fid), {}).get("part") in ("performs", "contributes")


for rid in ROLE_IDS:
    for a in mandatory(rid):
        if not any(has_part(rid, fid) and a in FUNCTION_AREAS[fid] for fid in FUNCTION):
            err(f"role_functions.csv: {a} is mandatory for {rid}, but no function the role has a part in draws on it")
for s in services:
    if s["role_id"] not in ROLE:
        err(f"services.csv: {s['service_id']} names the unknown role '{s['role_id']}'")
    elif s["function_id"] not in FUNCTION:
        err(f"services.csv: {s['service_id']} belongs to the unknown function '{s['function_id']}'")
    elif not has_part(s["role_id"], s["function_id"]):
        err(f"services.csv: {s['service_id']} belongs to the function {s['function_id']}, in which {s['role_id']} has no part")
    for field in ("name", "asked_by", "gets", "length"):
        if not s[field]:
            err(f"services.csv: {s['service_id']} has no {field}")
    if s["basis"] not in BASES:
        err(f"services.csv: {s['service_id']} has unknown basis '{s['basis']}'")
for t in toolkit:
    if t["role_id"] not in ROLE:
        err(f"toolkit.csv: {t['tool_id']} names the unknown role '{t['role_id']}'")
    if t["area_id"] not in AREA:
        err(f"toolkit.csv: {t['tool_id']} names the unknown area '{t['area_id']}'")
    if not t["name"] or not t["used_for"]:
        err(f"toolkit.csv: {t['tool_id']} needs a name and what it is used for")
for e in environment:
    if e["role_id"] not in ROLE:
        err(f"environment.csv: {e['party_id']} names the unknown role '{e['role_id']}'")
    if e["relationship"] not in RELATIONSHIPS:
        err(f"environment.csv: {e['party_id']} has unknown relationship '{e['relationship']}'")
    if not e["party"] or not e["gives"] or not e["needs"]:
        err(f"environment.csv: {e['party_id']} needs a party, what the role gives and what it needs")
for rid in sorted({e["role_id"] for e in environment if e["role_id"] in ROLE}):
    mine = [e["relationship"] for e in environment if e["role_id"] == rid]
    if mine.count("sponsor") != 1:
        err(f"environment.csv: {rid} must have exactly one sponsor, the party it reports to")
    if "client" not in mine:
        err(f"environment.csv: {rid} has no client")

# ----------------------------------------------------------------------------
# Job levels: where the roles sit in a job architecture.
# Depth of skill describes a person; a job level describes a job. The two are kept apart, and
# nothing here is derived from the skill levels or the other way round.
# ----------------------------------------------------------------------------
YES_NO = ("yes", "no")
ACCOUNTABILITY = ("advisory", "accountable")
JOB_TRACK = {t["track_id"]: t for t in job_tracks}
unique(job_tracks, ("track_id",), "job_tracks.csv")
unique(job_levels, ("track_id", "level"), "job_levels.csv")
unique(role_job_levels, ("role_id",), "role_job_levels.csv")
for t in job_tracks:
    for field in ("individual_contributor", "holds_the_ladder"):
        if t[field] not in YES_NO:
            err(f"job_tracks.csv: {t['track_id']} must say yes or no for {field}")
    if not t["name"] or not t["definition"]:
        err(f"job_tracks.csv: {t['track_id']} needs a name and a definition")
    if t["basis"] not in BASES:
        err(f"job_tracks.csv: {t['track_id']} has unknown basis '{t['basis']}'")
LADDER_TRACKS = [t["track_id"] for t in job_tracks if t["holds_the_ladder"] == "yes"]
if len(LADDER_TRACKS) != 1:
    err(f"job_tracks.csv: exactly one track holds the ladder, and {len(LADDER_TRACKS)} say they do")
LADDER_TRACK = LADDER_TRACKS[0] if LADDER_TRACKS else ""
JOB_LEVEL = {}
for l in job_levels:
    where = f"job_levels.csv {l['track_id']} {l['level']}"
    if l["track_id"] not in JOB_TRACK:
        err(f"{where}: unknown track")
    for field in ("name", "scope", "complexity", "impact"):
        if not l[field]:
            err(f"{where}: no {field}")
    if l["career_level"] not in YES_NO:
        err(f"{where}: career_level must be yes or no")
    if l["basis"] not in BASES:
        err(f"{where}: unknown basis '{l['basis']}'")
    l["years"] = num(l["experience_from_years"], f"{where} experience_from_years")
    JOB_LEVEL[(l["track_id"], int(num(l["level"], where)))] = l
for tid in JOB_TRACK:
    have = sorted(n for (t, n) in JOB_LEVEL if t == tid)
    if have and have != list(range(1, len(have) + 1)):
        err(f"job_levels.csv: the levels of {tid} must run from 1 without a gap, and are {have}")
    for below, n in zip(have, have[1:]):
        if JOB_LEVEL[(tid, n)]["years"] < JOB_LEVEL[(tid, below)]["years"]:
            err(f"job_levels.csv: {tid} {n} asks for less experience than the level below it")
if LADDER_TRACK:
    careers = [n for (t, n), l in JOB_LEVEL.items() if t == LADDER_TRACK and l["career_level"] == "yes"]
    if len(careers) != 1:
        err(f"job_levels.csv: the track {LADDER_TRACK} needs exactly one career level, and has {len(careers)}")
ROLE_JOB = {r["role_id"]: r for r in role_job_levels}
JOB_RANGE = {}
for r in role_job_levels:
    where = f"role_job_levels.csv {r['role_id']}"
    if r["role_id"] not in ROLE:
        err(f"{where}: unknown role")
    if r["track_id"] != LADDER_TRACK:
        err(f"{where}: is on the track '{r['track_id']}', and the ladder is held by '{LADDER_TRACK}'")
    if r["accountability"] not in ACCOUNTABILITY:
        err(f"{where}: accountability must be one of {', '.join(ACCOUNTABILITY)}")
    if r["basis"] not in BASES:
        err(f"{where}: unknown basis '{r['basis']}'")
    low, typical, high = (int(num(r[f], f"{where} {f}")) for f in ("min_level", "typical_level", "max_level"))
    for n in (low, typical, high):
        if (r["track_id"], n) not in JOB_LEVEL:
            err(f"{where}: level {n} is not defined for the track {r['track_id']}")
    if not low <= typical <= high:
        err(f"{where}: the typical level {typical} lies outside its range {low} to {high}")
    JOB_RANGE[r["role_id"]] = (low, typical, high)
for field, i in (("min_level", 0), ("typical_level", 1), ("max_level", 2)):
    before = None
    for rid in ROLE_IDS:
        if rid not in JOB_RANGE:
            if i == 0:
                err(f"role_job_levels.csv: the role {rid} has no job level")
            continue
        if before is not None and JOB_RANGE[rid][i] < before:
            err(f"role_job_levels.csv: {field} falls from {before} to {JOB_RANGE[rid][i]} at role {rid}")
        before = JOB_RANGE[rid][i]


def job_level_text(rid):
    """A role's job level in words. Professional levels are written out: 'P2' already means a pillar level."""
    low, typical, high = JOB_RANGE[rid]
    track = JOB_TRACK[ROLE_JOB[rid]["track_id"]]["name"].lower()
    return f"{track.capitalize()} level {typical}" + (f" (seen from {low} to {high})" if low != high else "")


def yes_no(value):
    return "Yes" if value == "yes" else "No"


def source_once(header, rows):
    """A table for the model document. A source that every row shares is said once, under the table."""
    sources = {r[-1] for r in rows}
    if header[-1] != "Source" or len(sources) != 1:
        return md_table(header, rows) + "\n"
    return md_table(header[:-1], [r[:-1] for r in rows]) + "\n\nSource: " + sources.pop() + "\n"


def job_track_rows():
    return [[t["name"], yes_no(t["individual_contributor"]), yes_no(t["holds_the_ladder"]), t["definition"], t["basis"], t["source"]]
            for t in job_tracks]


def job_level_rows():
    """The levels of every track that has any, in track order and then by level."""
    rows = []
    for t in job_tracks:
        for (tid, n), l in sorted(JOB_LEVEL.items()):
            if tid == t["track_id"]:
                rows.append([t["name"], n, l["name"], l["scope"], l["complexity"], l["impact"], l["years"], yes_no(l["career_level"])]
                            + ([l["comparable_management"]] if PAIRED_WITH_MANAGEMENT else []) + [l["basis"], l["source"]])
    return rows


def role_job_rows():
    rows = []
    for rid in ROLE_IDS:
        r, (low, typical, high) = ROLE_JOB[rid], JOB_RANGE[rid]
        takes = r["condition_for_max"] or ("Nothing more: the typical level is the highest." if typical == high else "Not stated.")
        rows.append([ROLE[rid]["name"], JOB_TRACK[r["track_id"]]["name"], typical, low, high, r["accountability"].capitalize(),
                     takes, r["basis"], r["note"]])
    return rows


JOB_TRACK_HEAD = ["Track", "Individual contributor", "Holds the ladder", "What it is", "Basis", "Source"]
# Which management title a level is comparable to is set by each employer, so the column is shown only when a profile fills it.
PAIRED_WITH_MANAGEMENT = any(l["comparable_management"] for l in job_levels)
JOB_LEVEL_HEAD = (["Track", "Level", "Name", "Scope", "Complexity", "Impact", "Usual experience, from (years)", "Career level"]
                  + (["Comparable on the management track"] if PAIRED_WITH_MANAGEMENT else []) + ["Basis", "Source"])
ROLE_JOB_HEAD = ["Role", "Track", "Typical level", "Lowest", "Highest", "Accountability", "What the highest level takes", "Basis", "Note"]


# ----------------------------------------------------------------------------
# Stop here if anything failed
# ----------------------------------------------------------------------------
CHECKS = [
    "Every ID is unique and every reference points to something that exists",
    "Every input item has exactly one class and a place in the model",
    "Each of the 95 skills of the Skills index lands in exactly one place",
    "The role side is complete for every role",
    "Every skill belongs to one area and one phase of that area",
    "Every level of every area has all three statements",
    "No role is given a reach that its skill level cannot sustain",
    "No role requires level 5, and no capped skill is required above its cap",
    "Every area of every role is mandatory or elective, and the first role has no electives",
    "Every role has both gates in every area",
    "Every choice requirement can be met, and the methods requirement matches the methods list",
    "No level, reach or pillar falls from left to right",
    "Each area's level agrees with its skills under the roll-up rule",
    "Every board item is matched to a change in the model or waits for a named area",
    "Every decision check holds",
    "Every named loop exists in the link table and every leverage point can be acted on",
    "Every element of the model has a place on the system map, joined by a path of links",
    "Every role has a track record, and its counted thresholds do not fall from left to right",
    "Every capability area has a column in the job advert sample",
    "Every function draws on a capability area, every area is drawn on, and every role's part in every function is stated",
    "Every area that is mandatory for a role is drawn on by a function the role has a part in",
    "Every service belongs to one function the role has a part in",
    "Every toolkit item belongs to one area, and the role's surroundings name its clients and one sponsor",
    "Every role has one job level on the track that holds the ladder, inside its range, on levels that are defined",
    "No job level falls from left to right; one track holds the ladder, and it has one career level",
    "Every marker in the text of the role documents is filled from the model, and every link in them leads somewhere",
]
if errors:
    print(f"FAILED: {len(errors)} problem(s)")
    for e in errors:
        print("  -", e)
    sys.exit(1)

VIEWS.mkdir(exist_ok=True)
VERSION = (f"Version {BUILD_VERSION}" + (f" for {ORG_NAME}" if ORG_NAME else "")
           + f" ({model.get('status', '')}), {model.get('date', '')}")
GENERATED = "Generated by `meta-model/build/build.py` from the data files. Do not edit by hand."


def loop_path(lp):
    parts = [f"{VAR[a]['name']} ({LINK[(a, b)]['sign']})" for a, b in zip(lp["nodes"], lp["nodes"][1:] + lp["nodes"][:1])]
    return f" {ARROW} ".join(parts) + f" {ARROW} {VAR[lp['nodes'][0]]['name']}"


def md_cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(md_cell(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def role_names():
    return [ROLE[r]["name"] for r in ROLE_IDS]


# ----------------------------------------------------------------------------
# View 1: the model document
# ----------------------------------------------------------------------------
BUILT = f"{len(areas)} of 14 capability areas"


def build_markdown():
    L = []
    add = L.append
    add("# Role meta-model\n")
    add(f"{VERSION}. {GENERATED}\n")
    add(f"The model so far holds: {model.get('scope', '').lower()}. It follows the [methodology]({UP_TO_ROOT}../meta-model/Methodology.md). "
        "Where every input item landed is in [Input mapping](Input%20mapping.md).\n")

    add("## 1. Kinds of thing and relations\n")
    add(md_table(["Kind", "What it is", "Example"], [[k["name"], k["definition"], k["example"]] for k in kinds]) + "\n")
    add(md_table(["Relation", "Between", "Meaning"], [[r["name"], r["between"], r["meaning"]] for r in relations]) + "\n")

    add("## 2. The role side\n")
    add("What each role is for, who it serves, what it answers for, where it operates and who it reports to.\n")
    add(md_table([""] + role_names(), [[a["name"]] + [SIDE[(r, a["attr_id"])]["value"] for r in ROLE_IDS] for a in role_attrs]) + "\n")
    add("Basis of each value:\n")
    add(md_table(["Role", "Item", "Basis", "Note"],
                 [[ROLE[r["role_id"]]["name"], next(a["name"] for a in role_attrs if a["attr_id"] == r["attr_id"]), r["basis"], r["note"]] for r in role_side]) + "\n")

    add("### Functions\n")
    add("A function is a named piece of work that a role on the ladder does. Each is defined once and draws on one or more capability areas. "
        "A role performs a function, contributes to it, or has no part in it.\n")
    add(md_table(["Function", "Works with", "What it is", "Capability areas"],
                 [[f["name"], f["works_with"], f["statement"], ", ".join(AREA[a]["name"] for a in FUNCTION_AREAS[f["function_id"]])] for f in functions]) + "\n")
    add(md_table(["Function"] + role_names(), [[f["name"]] + [part_text(r, f["function_id"]) for r in ROLE_IDS] for f in functions]) + "\n")
    for rid in [r for r in ROLE_IDS if any(s["role_id"] == r for s in services)]:
        add(f"### Services of the {ROLE[rid]['name']}\n")
        add("A service is something a team or a manager can ask the role for. Each belongs to one function.\n")
        add(md_table(["Service", "Who asks", "What they get", "Usual length", "Function", "Basis"],
                     [[s["name"], s["asked_by"], s["gets"], s["length"], FUNCTION[s["function_id"]]["name"], s["basis"]] for s in services if s["role_id"] == rid]) + "\n")
    for rid in [r for r in ROLE_IDS if any(t["role_id"] == r for t in toolkit)]:
        add(f"### Toolkit of the {ROLE[rid]['name']}\n")
        add("Techniques and instruments the role works with, by capability area. They are examples; the coach chooses what fits.\n")
        add(md_table(["Capability area", "Technique or instrument", "What it is used for"],
                     [[AREA[t["area_id"]]["name"], t["name"], t["used_for"]] for t in toolkit if t["role_id"] == rid]) + "\n")
    for rid in [r for r in ROLE_IDS if any(e["role_id"] == r for e in environment)]:
        add(f"### The people around the {ROLE[rid]['name']}\n")
        add(md_table(["Who", "Relationship", "What the coach gives", "What the coach needs", "Basis"],
                     [[e["party"], RELATIONSHIP_LABEL[e["relationship"]], e["gives"], e["needs"], e["basis"]] for e in environment if e["role_id"] == rid]) + "\n")

    add("## 3. The work cycle and the capability areas\n")
    add(md_table(["Phase", "What happens", "What it leaves behind"], [[p["name"], p["what_happens"], p["leaves_behind"]] for p in phases]) + "\n")
    for a in areas:
        add(f"### {a['name']}\n")
        add(a["definition"] + "\n")
        rows = []
        for p in AREA_PHASES[a["area_id"]]:
            merged = f"Also covers: {PHASE[p['merges']]['name'].lower()}" if p["merges"] else ""
            mine = [s for s in skills if s["area_id"] == a["area_id"] and s["phase_id"] == p["phase_id"]]
            listed = "; ".join(f"{s['name']} ({s['part']}" + (f", from R{s['from_reach']}" if s["from_reach"] else "") + ")" for s in mine)
            rows.append([p["name_in_area"], merged, p["output"], listed])
        add(md_table(["Phase in this area", "Merged phases", "Output", "Skills"], rows) + "\n")

    add("## 4. Levels\n")
    add(md_table(["Level", "Name", "How much of the cycle the person owns", "How the person works"],
                 [[r["level"], r["name"], r["owns"], r["how_the_person_works"]] for r in levels]) + "\n")
    add(f"**Level 5.** {distinction.get('definition', '')}\n")
    for a in areas:
        aid = a["area_id"]
        add(f"### {a['name']}: three statements per level\n")
        rows = [[level_text(n), AL[(aid, n)]["skill"], AL[(aid, n)]["behaviour"], AL[(aid, n)]["outcome"], AL[(aid, n)]["evidence"]]
                for n in range(1, CRAFT_TOP + 1)]
        add(md_table(["Level", "Skill: can", "Behaviour: does", "Outcome: achieves", "Examples of evidence"], rows) + "\n")
        bases = sorted({AL[(aid, n)]["basis"] for n in range(1, CRAFT_TOP + 1)})
        sources = sorted({AL[(aid, n)]["source"].split(", level")[0] for n in range(1, CRAFT_TOP + 1) if AL[(aid, n)]["source"]})
        add("Basis: " + ", ".join(bases) + ("." if not sources else ". " + "; ".join(sources) + ".") + "\n")

    add("## 5. Reach, and the skill it needs\n")
    add("Each reach step states the lowest level that can sustain it. A role whose entry level is below the minimum for its reach is rejected by the build.\n")
    for a in areas:
        aid = a["area_id"]
        add(f"### {a['name']}\n")
        add(a["reach_meaning"] + "\n")
        rows = []
        for n in sorted(REACH):
            r = AR[(aid, n)]
            starts = "; ".join(s["name"] for s in skills if s["area_id"] == aid and s["from_reach"] == str(n))
            rows.append([reach_text(n), r["meaning"], level_text(int(r["min_level"])), starts, r["basis"] + (f": {r['source']}" if r["source"] else "")])
        add(md_table(["Reach", "What it means here", "Lowest level that can sustain it", "Skills that start here", "Basis"], rows) + "\n")

    add("## 6. The second pillar\n")
    add("One pillar is enough. The examples are the ones given when the pillar was defined.\n")
    add(md_table(["Pillar", "What it is", "Examples given"], [[p["name"], p["definition"], p["examples_given"]] for p in pillars]) + "\n")
    rows = [[p["name"]] + [PL[(p["pillar_id"], n)]["description"] for n in range(1, PILLAR_TOP + 1)] for p in pillars]
    add(md_table(["Pillar"] + [f"P{n}" for n in range(1, PILLAR_TOP + 1)], rows) + "\n")

    add("### Methods\n")
    add("Methods mastered is a count: the methods a person holds at level 3 or above. Scrum and its popular variants count as one. "
        f"A role asks for a number of the {len(FURTHER)} further methods, of the coach's own choice.\n")
    add(md_table(["Method", "Counts as", "Scaling framework", "Note"],
                 [[m["name"], "Scrum" if m["family"] == "scrum" else "A further method", m["scaling"], m["note"]] for m in methods]) + "\n")

    add("## 7. Role profiles\n")
    add("Every role has two gates, and two profiles: what is needed on entry, and the full profile reached inside the role.\n")
    add("### What is needed on entry\n")
    add("A role's areas are either mandatory or elective. Mandatory areas are needed in full on entry. "
        "Of the elective areas, a share is needed in full on entry, chosen to fit the local need; the rest start at the level of the role before "
        "and are raised inside the role. The second pillar is needed on entry.\n")
    add(md_table(["Role", "On entry"], [[ROLE[r]["name"], entry_rule_text(r)] for r in ROLE_IDS]) + "\n")
    add("### Full profile: demonstrated skill\n")
    rows = [[AREA[a]["name"]] + [f"{level_text(entry(r, a))} ({REQ[(r, a)]}; {PROFILE[(r, a)]['emphasis']} emphasis)" for r in ROLE_IDS] for a in AREA_IDS]
    rows.append(["Second pillar"] + [pillar_text(r) for r in ROLE_IDS])
    rows.append(["Methods"] + [methods_text(r) for r in ROLE_IDS])
    add(md_table(["Level in the full profile"] + role_names(), rows) + "\n")
    add("### Confirmation gate: observed behaviour and outcomes\n")
    add("Results in the teams are shared with the teams and their managers. They confirm impact; they are not the coach's alone.\n")
    for a in AREA_IDS:
        add(f"**{AREA[a]['name']}**\n")
        rows = [["Reach"] + [reach_text(creach(r, a)) for r in ROLE_IDS],
                ["Behaviour seen"] + [AL[(a, entry(r, a))]["behaviour"] for r in ROLE_IDS],
                ["Own outputs"] + [OUTC[(r, a)]["own_output"] for r in ROLE_IDS],
                ["Results in the teams"] + [OUTC[(r, a)]["team_result"] for r in ROLE_IDS],
                ["Within"] + [OUTC[(r, a)]["period"] for r in ROLE_IDS]]
        add(md_table([""] + role_names(), rows) + "\n")
    add("### Skills and roll-up\n")
    add("An area is at level L when every core skill is at L or above and every supporting skill is at L minus 1 or above. "
        "A dash means the skill does not yet apply at the role's reach.\n")
    for a in AREA_IDS:
        rows = []
        for s in [s for s in skills if s["area_id"] == a]:
            rows.append([s["skill_id"], s["name"], next(p["name_in_area"] for p in AREA_PHASES[a] if p["phase_id"] == s["phase_id"]), s["part"],
                         f"R{s['from_reach']}" if s["from_reach"] else "any"] + [SL.get((s["skill_id"], r), "\u2013") for r in ROLE_IDS])
        rows.append(["", "**Rolled-up level**", "", "", ""] + [f"**{ROLLUP[(r, a)]}**" for r in ROLE_IDS])
        add(f"**{AREA[a]['name']}**\n")
        add(md_table(["ID", "Skill", "Phase", "Part", "Applies from"] + role_names(), rows) + "\n")
    add("### Basis of each profile value\n")
    add(md_table(["Role", "Area", "Entry level", "Reach", "Basis", "Note"],
                 [[ROLE[p["role_id"]]["name"], AREA[p["area_id"]]["name"], level_text(int(p["entry_level"])), reach_text(int(p["confirm_reach"])),
                   p["basis"], p["note"]] for p in role_profiles]) + "\n")
    add(md_table(["Role", "Requirement", "Value", "Basis", "Note"],
                 [[ROLE[c["role_id"]]["name"], "Second pillar" if c["choice"] == "PILLAR" else "Methods",
                   pillar_text(c["role_id"]) if c["choice"] == "PILLAR" else methods_text(c["role_id"]), c["basis"], c["note"]] for c in role_choices]) + "\n")

    add("### Track record\n")
    add("The track record is the record of past performance. It is split across the two gates: the time in practice is what a "
        "candidate brings, so it is asked on entry; the hours, the breadth of settings and the changes are what the role shows, "
        "so they are asked at confirmation, next to the outcomes in each area. "
        "The thresholds are proposals. Where a published credential asks for something comparable, it is named.\n")
    add(md_table(["Item", "Gate"] + role_names(),
                 [[label, gate] + [TRACK[(r, item)]["statement"] for r in ROLE_IDS] for item, label, gate in TRACK_ITEMS]) + "\n")
    add(md_table(["Role", "Item", "Basis", "Comparable published threshold or source"],
                 [[ROLE[r["role_id"]]["name"], TRACK_LABEL[r["item"]], r["basis"], r["source"]] for r in role_track if r["source"]]) + "\n")

    add("### Job levels\n")
    add("A job level says what a job is, whoever holds it. The skill levels of this model say what a person can do. "
        "The two scales are kept apart, and neither is worked out from the other (methodology, sections 4.5 and 8.5). "
        f"All {len(ROLE_IDS)} roles sit on one track, the {JOB_TRACK[LADDER_TRACK]['name'].lower()} track.\n")
    add(md_table(["Role", "Typical level", "Seen from", "To", "Accountability", "What the highest level takes"],
                 [[r[0], r[2], r[3], r[4], r[5], r[6]] for r in role_job_rows()]) + "\n")
    add(md_table(["Role", "Basis", "Note"], [[r[0], r[7], r[8]] for r in role_job_rows()]) + "\n")
    add("The tracks:\n")
    add(source_once(JOB_TRACK_HEAD, job_track_rows()))
    add("The levels. The career level is the level of the fully qualified professional, who works independently; "
        "many employers treat it as a level at which a whole career can be spent. "
        "The years here count a whole career, while the track record above counts time in the role on top of an earlier "
        "career, so the two are not the same number and are not meant to agree. A Scrum Master with two years in the role "
        "and some years of work before it reaches level 3 on a figure the method reads as about five. "
        "They are the pattern most often published and differ between employers.\n")
    add(source_once(JOB_LEVEL_HEAD, job_level_rows()))

    add("## 8. Steps\n")
    add("```")
    for s in steps:
        add(f"{ROLE[s['from']]['name']} + step {s['n']} = {ROLE[s['to']]['name']}")
    add(f"{ROLE[distinction['above_role']]['name']} + a second pillar at P{PILLAR_TOP} = level 5, a distinction")
    add("```\n")
    for s in steps:
        add(f"### Step {s['n']}: {ROLE[s['from']]['name']} to {ROLE[s['to']]['name']}\n")
        add(md_table(["What changes", "Size", "On the board", "Basis"],
                     [[c["text"], f"+{c['delta']}" if c["delta"] else "", "" if c.get("info") else ("yes" if c["on_board"] else "no"), c["basis"]]
                      for c in s["changes"]]) + "\n")

    add("## 9. Reconciliation with the workshop board\n")
    for s in steps:
        add(f"### Step {s['n']}\n")
        rows = []
        for r in [r for r in board if int(r["step"]) == s["n"]]:
            rows.append([r["item"], "Matched" if r["status"] == "mapped" else "Not built yet", r["maps_to"].replace(";", ", ") or r["note"]])
        add(md_table(["On the board", "Status", "In the model"], rows) + "\n")
        extra = [c for c in s["changes"] if not c.get("info") and not c["on_board"]]
        if extra:
            add("Changes in the model that the board does not mention:\n")
            add(md_table(["Change", "Basis", "Reason"], [[c["text"], c["basis"], c["note"]] for c in extra]) + "\n")
        else:
            add("The model has no change in this step that the board does not mention.\n")

    add("## 10. Decision checks\n")
    add(md_table(["Decision", "Source", "The model has", "Result"],
                 [[a["description"], a["source"], ASSERT_RESULT[a["assert_id"]], "Holds"] for a in assertions]) + "\n")

    add("## 11. Balance\n")
    add("The size of a step is the sum of its level, reach, pillar and method increases plus the number of skills added. "
        f"The figures cover {BUILT} and will change as the rest is built.\n")
    add("A step has three parts. The part needed to enter is skill: the level and skill increases in the mandatory areas and the chosen electives, "
        "the second pillar and the methods asked on entry. It is a range, because it depends on which electives are chosen. "
        "The reach is not asked before entry: it is confirmed in the role, within the confirmation period. "
        "The rest, the remaining electives and methods, is raised inside the role.\n")
    add(md_table(["Step", "Needed to enter (skill)", "Confirmed in the role (reach)", "Raised inside the role", "Full step", "Flag"],
                 [[f"Step {s['n']}: to {ROLE[s['to']]['name']}",
                   f"{s['entry_min']} to {s['entry_max']}" if s["entry_min"] != s["entry_max"] else s["entry_min"],
                   s["reach_size"], f"up to {s['inside']}", s["size"],
                   "Light: less than half the largest step" if s["light"] else ""] for s in steps]) + "\n")

    add("## 12. Where the skills of the Skills index land\n")
    kinds_of = defaultdict(int)
    for r in index_skills:
        kinds_of[r["lands_as"]] += 1
    add(f"Of the {len(index_skills)} skills in the Skills index, {kinds_of['area']} are placed in a capability area, {kinds_of['reach']} "
        f"became a reach step, {kinds_of['pillar']} moved to the second pillar, {kinds_of['derived']} became a count, "
        f"and {kinds_of['later']} wait for areas that are not built yet.\n")

    def where(r):
        if r["lands_as"] == "reach":
            return "Reach step of " + AREA[r["target"]]["name"]
        if r["lands_as"] == "pillar":
            return "Second pillar: " + PILLAR[r["target"]]["name"]
        return "The methods count"

    rows = [[r["index_id"], where(r), r["note"]] for r in index_skills if r["lands_as"] in ("reach", "pillar", "derived")]
    add(md_table(["Index skill", "Where it lands", "Note"], rows) + "\n")
    waiting = defaultdict(list)
    for r in index_skills:
        if r["lands_as"] == "later":
            waiting[r["target"]].append(r["index_id"])
    if waiting:
        add(md_table(["Area not built yet", "Index skills waiting for it"], [[k, ", ".join(v)] for k, v in waiting.items()]) + "\n")

    add("## 13. Job market\n")
    add(MARKET_LIMITS + "\n")
    add("### What adverts ask for, by capability area\n")
    add(md_table(MARKET_HEAD, MARKET_TABLE) + "\n")
    differs = [AREA[m["area"]]["name"] for m in MARKET_AREAS if m["agrees"] == "Differs"]
    rare = [AREA[m["area"]]["name"] for m in MARKET_AREAS if m["agrees"] == "Not from adverts"]
    add(f"Areas where the adverts and the model differ: {', '.join(differs) if differs else 'none'}. "
        f"Areas the adverts seldom name: {', '.join(rare) if rare else 'none'}.\n")
    add("### Other signals in the adverts\n")
    add(md_table(SIGNAL_HEAD, MARKET_SIGNALS) + "\n")

    add("## 14. System map\n")
    add("The map is in [system-map.html](system-map.html). It is a thinking aid. Directions and strengths rest on common sense "
        "and on views widely shared among practitioners, not on measurement.\n")
    add("### Variables\n")
    add(md_table(["Variable", "Kind", "Definition", "Builds up over time", "Can be acted on"],
                 [[v["name"], KIND[v["kind"]]["name"], v["definition"], v["accumulates"], v["actionable"]] for v in map_vars]) + "\n")
    add("### Links\n")
    add(md_table(["From", "To", "Type", "Sign", "Strength", "Long delay", "Reason"],
                 [[VAR[l["from_id"]]["name"], VAR[l["to_id"]]["name"], l["type"], l["sign"], l["strength"], l["delay"] or "no", l["reason"]]
                  for l in map_links]) + "\n")
    add("### Loops\n")
    by_mark = defaultdict(int)
    for lp in loops:
        by_mark[lp["mark"]] += 1
    add(f"The links form {len(loops)} loops: " + ", ".join(f"{by_mark[m]} {m.lower()}" for m in MARK_RANK if by_mark[m]) + ". "
        "A reinforcing loop is self-amplifying when every link in it is strong, amplifying when none is weak, and mild otherwise. "
        "A balancing loop is a brake. The named loops are the ones that matter most for the role; the full list is in the spreadsheet.\n")
    named = [lp for lp in loops if lp["name"]]
    add(md_table(["Loop", "Name", "Mark", "What it says", "Path"],
                 [[lp["id"], lp["name"], lp["mark"], lp["story"], loop_path(lp)] for lp in named]) + "\n")
    add("### Leverage points\n")
    add(md_table(["Variable", "Why it is a leverage point", "Who can act", "How", "Reinforcing loops it sits on"],
                 [[VAR[r["var_id"]]["name"], r["why"], r["who"], r["how"], R_COUNT[r["var_id"]]] for r in map_leverage]) + "\n")

    add("### Where the elements of the model sit on the map\n")
    add("The map was reviewed against the finished model. Each capability area and each other element of the model is placed on one or more variables. "
        "The build checks that a path of links joins them.\n")
    add(md_table(["Element of the model", "Variables on the map", "Note"],
                 [[r["name"], ", ".join(VAR[v]["name"] for v in r["var_ids"].split(";")), r["note"]] for r in map_coverage]) + "\n")

    add("## 15. Checks run\n")
    for c in CHECKS:
        add(f"- {c}: passed")
    add("")
    (VIEWS / "Meta-model.md").write_text("\n".join(L), encoding="utf-8")


# ----------------------------------------------------------------------------
# View 2: where every input item landed
# ----------------------------------------------------------------------------
def build_input_mapping():
    L = []
    add = L.append
    add("# Input mapping\n")
    add(f"{VERSION}. {GENERATED}\n")
    add("Every item on the workshop board, in the role brief and in the repository description is given one class and one place "
        "in the model. The class is one of the six kinds, a relation, or method. An item that says two things at once is split into parts first. "
        "\"Placed\" means the place exists in the model; \"later\" means it belongs to a part that is not built yet.\n")
    counts = defaultdict(int)
    scope_counts = defaultdict(int)
    for r in input_map:
        counts[r["class"]] += 1
        scope_counts[r["scope"]] += 1
    add(f"{len(input_map)} items: {scope_counts['placed']} are placed and {scope_counts['later']} wait for parts of the model that are not built yet.\n")
    add(md_table(["Class", "Items"], [[c, counts[c]] for c in KIND_NAMES + list(EXTRA_CLASSES) if counts[c]]) + "\n")
    seen = []
    for r in input_map:
        if (r["source"], r["section"]) not in seen:
            seen.append((r["source"], r["section"]))
    current = None
    for source, section in seen:
        if source != current:
            add(f"## {source}\n")
            current = source
        add(f"### {section}\n")
        rows = [[r["item"] + (f" (part {r['part']})" if r["part"] else ""), r["class"], r["lands_in"], r["scope"]]
                for r in input_map if r["source"] == source and r["section"] == section]
        add(md_table(["Item", "Class", "Where it lands", "Status"], rows) + "\n")
    (VIEWS / "Input mapping.md").write_text("\n".join(L), encoding="utf-8")


# ----------------------------------------------------------------------------
# View 3: spreadsheet
# ----------------------------------------------------------------------------
def settle_xlsx(path):
    """Make the workbook the same file on every build of the same model.

    The library stamps the file, and every part packed inside it, with the time of the run, so
    the workbook changed on every build although nothing in it had. It is restamped here with
    the date of the model.
    """
    y, m, d = (int(x) for x in model["date"].split("-"))
    stamp = f"{y:04d}-{m:02d}-{d:02d}T00:00:00Z".encode()
    with zipfile.ZipFile(path) as z:
        parts = [(i.filename, z.read(i.filename)) for i in z.infolist()]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            if name == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:(?:created|modified)[^>]*>)[^<]*", lambda found: found.group(1) + stamp, data)
            info = zipfile.ZipInfo(name, date_time=(max(y, 1980), m, d, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)


def build_xlsx():
    wb = Workbook()
    head_font = Font(bold=True, color="FFFFFF")
    head_fill = PatternFill("solid", fgColor="334155")

    def sheet(title, header, rows, widths=None):
        ws = wb.create_sheet(title)
        ws.append(header)
        for row in rows:
            ws.append(list(row))
        for i, _ in enumerate(header, start=1):
            cell = ws.cell(row=1, column=i)
            cell.font, cell.fill = head_font, head_fill
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            width = (widths or {}).get(i)
            if width is None:
                longest = max([len(str(header[i - 1]))] + [len(str(r[i - 1])) for r in rows if i - 1 < len(r)])
                width = min(max(10, longest + 2), 60)
            ws.column_dimensions[get_column_letter(i)].width = width
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    wb.remove(wb.active)
    sheet("Read me", ["Item", "Value"], [
        ["Model", model.get("name", "")], ["Version", VERSION], ["Scope", model.get("scope", "")],
        ["How to change it", "This workbook is generated. Edit the CSV files in meta-model/data and run meta-model/build/build.py."],
        ["Method", "See meta-model/Methodology.md"]], {1: 20, 2: 100})
    sheet("Kinds", ["Kind", "What it is", "Example"], [[k["name"], k["definition"], k["example"]] for k in kinds])
    sheet("Role side", ["Role", "Item", "Value", "Basis", "Note"],
          [[ROLE[r["role_id"]]["name"], next(a["name"] for a in role_attrs if a["attr_id"] == r["attr_id"]), r["value"], r["basis"], r["note"]] for r in role_side])
    sheet("Functions", ["ID", "Function", "Works with", "What it is", "Capability areas"] + role_names(),
          [[f["function_id"], f["name"], f["works_with"], f["statement"], ", ".join(AREA[a]["name"] for a in FUNCTION_AREAS[f["function_id"]])]
           + [part_text(r, f["function_id"]) for r in ROLE_IDS] for f in functions])
    sheet("Services", ["ID", "Role", "Service", "Who asks", "What they get", "Usual length", "Function", "Basis"],
          [[s["service_id"], ROLE[s["role_id"]]["name"], s["name"], s["asked_by"], s["gets"], s["length"], FUNCTION[s["function_id"]]["name"], s["basis"]] for s in services])
    sheet("Toolkit", ["ID", "Role", "Capability area", "Technique or instrument", "What it is used for", "Basis"],
          [[t["tool_id"], ROLE[t["role_id"]]["name"], AREA[t["area_id"]]["name"], t["name"], t["used_for"], t["basis"]] for t in toolkit])
    sheet("Surroundings", ["ID", "Role", "Who", "Relationship", "What the coach gives", "What the coach needs", "Basis"],
          [[e["party_id"], ROLE[e["role_id"]]["name"], e["party"], RELATIONSHIP_LABEL[e["relationship"]], e["gives"], e["needs"], e["basis"]] for e in environment])
    sheet("Input mapping", ["Source", "Section", "Item", "Part", "Class", "Where it lands", "Status"],
          [[r["source"], r["section"], r["item"], r["part"], r["class"], r["lands_in"], r["scope"]] for r in input_map])
    sheet("Index skills", ["Index skill", "Lands as", "Target", "Note"],
          [[r["index_id"], r["lands_as"], AREA[r["target"]]["name"] if r["target"] in AREA else (PILLAR[r["target"]]["name"] if r["target"] in PILLAR else r["target"]), r["note"]]
           for r in index_skills])
    sheet("Methods", ["Method", "Counts as", "Scaling framework", "Note"],
          [[m["name"], "Scrum" if m["family"] == "scrum" else "A further method", m["scaling"], m["note"]] for m in methods])
    sheet("Work cycle", ["Area", "Phase", "Phase in this area", "Also covers", "Output"],
          [[AREA[p["area_id"]]["name"], PHASE[p["phase_id"]]["name"], p["name_in_area"],
            PHASE[p["merges"]]["name"] if p["merges"] else "", p["output"]] for a in AREA_IDS for p in AREA_PHASES[a]])
    sheet("Skills", ["ID", "Area", "Phase", "Skill", "Part", "Applies from reach", "Skills index IDs"] + role_names() + ["Note"],
          [[s["skill_id"], AREA[s["area_id"]]["name"], PHASE[s["phase_id"]]["name"], s["name"], s["part"],
            f"R{s['from_reach']}" if s["from_reach"] else "any", s["index_ids"]] + [SL.get((s["skill_id"], r), "") for r in ROLE_IDS] + [s["note"]]
           for s in skills])
    sheet("Levels", ["Level", "Name", "Owns", "How the person works"], [[int(r["level"]), r["name"], r["owns"], r["how_the_person_works"]] for r in levels])
    sheet("Level statements", ["Area", "Level", "Skill: can", "Behaviour: does", "Outcome: achieves", "Examples of evidence", "Basis", "Source"],
          [[AREA[r["area_id"]]["name"], level_text(int(r["level"])), r["skill"], r["behaviour"], r["outcome"], r["evidence"], r["basis"], r["source"]]
           for r in area_levels])
    sheet("Reach", ["Area", "Reach", "What it means here", "Lowest level that can sustain it", "Basis", "Source"],
          [[AREA[r["area_id"]]["name"], reach_text(int(r["reach"])), r["meaning"], int(r["min_level"]), r["basis"], r["source"]] for r in area_reach])
    sheet("Pillars", ["Pillar", "Level", "Description", "Basis"],
          [[PILLAR[r["pillar_id"]]["name"], f"P{r['level']}", r["description"], r["basis"]] for r in pillar_levels])
    rows = []
    for a in AREA_IDS:
        rows.append([AREA[a]["name"], "Level"] + [level_text(entry(r, a)) for r in ROLE_IDS])
        rows.append([AREA[a]["name"], "On entry"] + [REQ[(r, a)] for r in ROLE_IDS])
        rows.append([AREA[a]["name"], "Emphasis"] + [PROFILE[(r, a)]["emphasis"] for r in ROLE_IDS])
        rows.append([AREA[a]["name"], "Reach to confirm at"] + [reach_text(creach(r, a)) for r in ROLE_IDS])
        rows.append([AREA[a]["name"], "Own outputs"] + [OUTC[(r, a)]["own_output"] for r in ROLE_IDS])
        rows.append([AREA[a]["name"], "Results in the teams"] + [OUTC[(r, a)]["team_result"] for r in ROLE_IDS])
        rows.append([AREA[a]["name"], "Confirmed within"] + [OUTC[(r, a)]["period"] for r in ROLE_IDS])
    rows.append(["Second pillar", "Requirement"] + [pillar_text(r) for r in ROLE_IDS])
    rows.append(["Methods", "Requirement"] + [methods_text(r) for r in ROLE_IDS])
    rows.append(["On entry", "Rule"] + [entry_rule_text(r) for r in ROLE_IDS])
    sheet("Role profiles", ["Area", "Item"] + role_names(), rows)
    rows = []
    for s in steps:
        for c in s["changes"]:
            rows.append([s["n"], ROLE[s["from"]]["name"], ROLE[s["to"]]["name"], c["text"], c["delta"],
                         "" if c.get("info") else ("yes" if c["on_board"] else "no"), c["basis"], c["note"]])
    sheet("Steps", ["Step", "From role", "To role", "What changes", "Size", "On the board", "Basis", "Note"], rows)
    sheet("Board", ["Step", "On the board", "Status", "Maps to", "Note"],
          [[int(r["step"]), r["item"], "Matched" if r["status"] == "mapped" else "Not built yet", r["maps_to"], r["note"]] for r in board])
    sheet("Decisions", ["ID", "Decision", "Source", "The model has", "Result"],
          [[a["assert_id"], a["description"], a["source"], ASSERT_RESULT[a["assert_id"]], "Holds"] for a in assertions])
    sheet("Track record", ["Role", "Item", "Gate", "Amount", "Unit", "Statement", "Basis", "Source"],
          [[ROLE[r["role_id"]]["name"], TRACK_LABEL[r["item"]], TRACK_GATE[r["item"]], r["amount"], r["unit"],
            r["statement"], r["basis"], r["source"]] for r in role_track])
    sheet("Job tracks", JOB_TRACK_HEAD, job_track_rows())
    sheet("Job levels", JOB_LEVEL_HEAD, job_level_rows())
    sheet("Role job levels", ROLE_JOB_HEAD, role_job_rows())
    sheet("Market", MARKET_HEAD, MARKET_TABLE)
    sheet("Market signals", SIGNAL_HEAD, MARKET_SIGNALS)
    sheet("Map variables", ["ID", "Variable", "Kind", "Definition", "Builds up over time", "Can be acted on"],
          [[v["var_id"], v["name"], KIND[v["kind"]]["name"], v["definition"], v["accumulates"], v["actionable"]] for v in map_vars])
    sheet("Map links", ["From", "To", "Type", "Sign", "Strength", "Long delay", "Reason"],
          [[VAR[l["from_id"]]["name"], VAR[l["to_id"]]["name"], l["type"], l["sign"], l["strength"], l["delay"] or "no", l["reason"]] for l in map_links])
    sheet("Map loops", ["Loop", "Name", "Type", "Mark", "Has a long delay", "Path", "What it says"],
          [[lp["id"], lp["name"], "Reinforcing" if lp["kind"] == "R" else "Balancing", lp["mark"], "yes" if lp["delay"] else "no",
            loop_path(lp), lp["story"]] for lp in loops])
    sheet("Map coverage", ["Element of the model", "Variables on the map", "Note"],
          [[r["name"], ", ".join(VAR[v]["name"] for v in r["var_ids"].split(";")), r["note"]] for r in map_coverage])
    sheet("Leverage", ["Variable", "Why", "Who can act", "How", "Reinforcing loops"],
          [[VAR[r["var_id"]]["name"], r["why"], r["who"], r["how"], R_COUNT[r["var_id"]]] for r in map_leverage])
    wb.save(VIEWS / "meta-model.xlsx")
    settle_xlsx(VIEWS / "meta-model.xlsx")


# ----------------------------------------------------------------------------
# Views 4 to 7: HTML pages
# ----------------------------------------------------------------------------
E = html.escape

BASE_CSS = """
@page { size: A4 landscape; margin: 8mm; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin: 0; background: #eef0f3; color: #1c1f24;
  font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif; font-size: 8.4pt; line-height: 1.3; }
.page { width: 281mm; margin: 6mm auto; padding: 6mm 7mm 5mm; background: #fff; box-shadow: 0 1px 6px rgba(0,0,0,.15); }
@media print { html, body { background: #fff; } .page { margin: 0; box-shadow: none; width: auto; padding: 0; zoom: ZOOM; } }
header { display: flex; justify-content: space-between; align-items: flex-end; gap: 8mm; margin-bottom: 3mm; }
h1 { font-size: 15pt; margin: 0; letter-spacing: -.01em; }
h2 { font-size: 9.6pt; margin: 0 0 1mm; }
.sub { color: #5b6470; font-size: 8.6pt; margin-top: .8mm; }
.legend { display: flex; flex-wrap: wrap; gap: 3.5mm; font-size: 7.6pt; color: #5b6470; justify-content: flex-end; }
.legend span { display: inline-flex; align-items: center; gap: 1.3mm; white-space: nowrap; }
.muted { color: #5b6470; }
footer { margin-top: 2.5mm; font-size: 7pt; color: #5b6470; display: flex; justify-content: space-between; gap: 6mm; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; vertical-align: top; padding: 1.2mm 1.6mm; }
.chip { display: inline-block; border-radius: 1mm; padding: 0 1.2mm; font-size: 7pt; font-weight: 600; line-height: 1.5; white-space: nowrap; }
.chip.up { background: #166534; color: #fff; }
.chip.em { background: #e5e7eb; color: #374151; font-weight: 500; }
.chip.warn { background: #fde68a; color: #78350f; }
.chip.ok { background: #dcfce7; color: #14532d; }
.chip.off { background: #f1f5f9; color: #64748b; font-weight: 500; }
"""


def document(title, css, body, zoom):
    css = BASE_CSS.replace("ZOOM", str(zoom)) + css
    return (f"<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{E(title)}</title><style>{css}</style></head><body>{body}</body></html>\n")


def foot(text):
    return f"<footer><span>{E(VERSION)}. Generated from the data files in meta-model/data.</span><span>{E(text)}</span></footer>"


def page(title, sub, legend, body, foot_text, zoom, extra_css=""):
    inner = (f'<div class="page"><header><div><h1>{E(title)}</h1><div class="sub">{E(sub)}</div></div>'
             f'<div class="legend">{legend}</div></header>{body}{foot(foot_text)}</div>')
    return document(title, extra_css, inner, zoom)


def up(now, before):
    return f' <span class="chip up">+{now - before}</span>' if before is not None and now > before else ""


def added_skills(rid, prev, area):
    if prev is None:
        return []
    return [s for s in skills if area in (None, s["area_id"]) and applies(s["skill_id"], rid) and not applies(s["skill_id"], prev)]


def build_map():
    css = """
.map th.role { color: #fff; font-size: 9.4pt; padding: 1.3mm 1.8mm; border-left: 1mm solid #fff; width: 21%; }
.map th.role small { display: block; font-weight: 400; font-size: 7pt; opacity: .95; }
.map td { border-top: .3mm solid #d5d9df; font-size: 7.5pt; padding: .9mm 1.6mm; }
.map td.area { width: 16%; background: #f5f6f8; }
.map td.area b { font-size: 8.4pt; }
.map td.cell { border-left: 1mm solid #fff; }
.lvl { font-weight: 700; font-size: 8pt; }
.chip.mand { background: #111827; color: #fff; }
.chip.elec { background: #fff; color: #374151; border: .25mm solid #9ca3af; font-weight: 500; }
.gate td { font-weight: 700; font-size: 7.2pt; text-transform: uppercase; letter-spacing: .04em; color: #334155; padding: .8mm 1.6mm; background: #f8fafc; }
.add { color: #166534; font-weight: 600; white-space: nowrap; }
.l5band { margin-top: 2.5mm; border-radius: 1.6mm; overflow: hidden; border: .3mm solid #111827; }
.l5head { background: #111827; color: #fff; padding: 1mm 2mm; font-size: 8pt; }
.l5head b { font-size: 9.2pt; margin-right: 3mm; }
.l5body { display: grid; grid-template-columns: 1.25fr repeat(5, 1fr); gap: 3mm; padding: 1.4mm 2mm; font-size: 7.2pt; background: #f3f4f6; }
"""
    legend = ('<span><b>L</b>&nbsp;level, 1 to 4</span><span><b>R</b>&nbsp;reach to confirm at</span>'
              '<span><i class="chip up">+1</i>Gained over the role before</span>'
              '<span><i class="chip mand">mandatory</i>Needed in full on entry</span>'
              '<span><i class="chip elec">elective</i>A share needed on entry, the rest raised inside the role</span>'
              '<span><b class="add">+1 skill</b>&nbsp;A skill that exists only from this reach upward</span>')
    cols = len(ROLE_IDS) + 1
    h = ['<table class="map"><thead><tr><th></th>']
    for rid in ROLE_IDS:
        h.append(f'<th class="role" style="background:{ROLE[rid]["colour"]}">{E(ROLE[rid]["name"])}<small>{E(ROLE[rid]["summary"])}</small></th>')
    h.append('</tr></thead><tbody>')
    h.append(f'<tr class="gate"><td colspan="{cols}">The role</td></tr>')
    for a in role_attrs:
        h.append(f'<tr><td class="area"><b>{E(a["name"])}</b></td>'
                 + "".join(f'<td class="cell">{E(SIDE[(rid, a["attr_id"])]["value"])}</td>' for rid in ROLE_IDS) + "</tr>")
    h.append(f'<tr class="gate"><td colspan="{cols}">What the role requires: level and the reach it is confirmed at, by capability area</td></tr>')
    h.append('<tr><td class="area"><b>On entry</b></td>' + "".join(f'<td class="cell">{E(entry_rule_text(rid))}</td>' for rid in ROLE_IDS) + "</tr>")
    for a in AREA_IDS:
        h.append(f'<tr><td class="area"><b>{E(AREA[a]["name"])}</b></td>')
        prev = None
        for rid in ROLE_IDS:
            lvl, r = entry(rid, a), creach(rid, a)
            new = added_skills(rid, prev, a)
            plus = f' <span class="add">+{len(new)} skill{"s" if len(new) > 1 else ""}</span>' if new else ""
            h.append(f'<td class="cell"><span class="lvl">L{lvl}</span> {E(LEVEL[lvl]["name"])}{up(lvl, entry(prev, a) if prev else None)}'
                     f' <span class="chip {REQ[(rid, a)][:4]}">{REQ[(rid, a)]}</span><br>'
                     f'<span class="lvl">R{r}</span> {E(REACH[r]["label"])}{up(r, creach(prev, a) if prev else None)}{plus}</td>')
            prev = rid
        h.append("</tr>")
    h.append('<tr><td class="area"><b>Second pillar</b></td>')
    prev = None
    for rid in ROLE_IDS:
        c = CHOICE[(rid, "PILLAR")]
        h.append(f'<td class="cell"><span class="lvl">{E(pillar_text(rid))}</span>'
                 f'{up(int(c["level"]), int(CHOICE[(prev, "PILLAR")]["level"]) if prev else None)}</td>')
        prev = rid
    h.append('</tr><tr><td class="area"><b>Methods</b></td>')
    prev = None
    for rid in ROLE_IDS:
        c = CHOICE[(rid, "METHODS")]
        h.append(f'<td class="cell">{E(methods_text(rid))}{up(int(c["k"]), int(CHOICE[(prev, "METHODS")]["k"]) if prev else None)}</td>')
        prev = rid
    h.append('</tr><tr><td class="area"><b>Track record</b></td>')
    for rid in ROLE_IDS:
        h.append(f'<td class="cell">{E(track_short(rid))}</td>')
    h.append("</tr></tbody></table>")
    h.append(f'<div class="l5band"><div class="l5head"><b>Level 5</b><span>A distinction above the ladder, not a role. No role requires it.</span></div>'
             f'<div class="l5body"><div><b>The craft at level {CRAFT_TOP}, plus one second pillar at P{PILLAR_TOP}.</b> '
             'It describes the whole person and cannot be reached through coaching practice alone.</div>'
             + "".join(f'<div><b>{E(p["name"])}</b><br>{E(PL[(p["pillar_id"], PILLAR_TOP)]["description"])}</div>' for p in pillars)
             + '</div></div>')
    out = page("Role-to-space map", "What each role is, what it needs, and the reach at which it is confirmed. The cells show the full profile; the row On entry says how much of it is needed to start.",
               legend, "".join(h), f"So far: {BUILT}", 0.6, css)
    (VIEWS / "role-space-map.html").write_text(out, encoding="utf-8")


def build_area_pages():
    css = """
.page { page-break-after: always; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-top: 3mm; }
td, th { border-top: .25mm solid #d5d9df; font-size: 7.4pt; padding: .9mm 1.3mm; }
th { font-size: 7pt; color: #5b6470; font-weight: 600; }
th.role { color: #fff; font-size: 8pt; }
.lv { white-space: nowrap; font-weight: 700; }
.c { text-align: center; }
"""
    parts = []
    for i, a in enumerate(areas, start=1):
        aid = a["area_id"]
        b = [f'<div class="page"><header><div><h1>{E(a["name"])}</h1><div class="sub">{E(a["definition"])}</div></div>'
             f'<div class="legend"><span>Area page {i} of {len(areas)}</span></div></header>']
        b.append('<h2>Levels: what the person can do, is seen doing, and achieves</h2><table><tr><th>Level</th><th>Skill: can</th><th>Behaviour: does</th><th>Outcome: achieves</th><th>Examples of evidence</th></tr>')
        for n in range(1, CRAFT_TOP + 1):
            r = AL[(aid, n)]
            b.append(f'<tr><td class="lv">{E(level_text(n))}</td><td>{E(r["skill"])}</td><td>{E(r["behaviour"])}</td><td>{E(r["outcome"])}</td><td class="muted">{E(r["evidence"])}</td></tr>')
        b.append('</table><div class="cols"><div><h2>Work cycle and skills</h2><table><tr><th>Phase</th><th>Output</th><th>Skills</th></tr>')
        for p in AREA_PHASES[aid]:
            mine = [s for s in skills if s["area_id"] == aid and s["phase_id"] == p["phase_id"]]
            listed = "<br>".join(E(s["name"]) + f' <span class="muted">({s["part"]}' + (f', from R{s["from_reach"]}' if s["from_reach"] else "") + ")</span>" for s in mine)
            b.append(f'<tr><td><b>{E(p["name_in_area"])}</b></td><td>{E(p["output"])}</td><td>{listed}</td></tr>')
        b.append(f'</table></div><div><h2>Reach: {E(a["reach_meaning"][0].lower() + a["reach_meaning"][1:])}</h2><table><tr><th>Reach</th><th>What it means here</th><th>Lowest level</th></tr>')
        for n in sorted(REACH):
            r = AR[(aid, n)]
            b.append(f'<tr><td class="lv">R{n}</td><td>{E(r["meaning"])}</td><td class="c">{r["min_level"]}</td></tr>')
        b.append('</table></div></div>')
        b.append('<h2 style="margin-top:3mm">The four roles in this area</h2><table><tr><th></th>'
                 + "".join(f'<th class="role" style="background:{ROLE[r]["colour"]}">{E(ROLE[r]["name"])}</th>' for r in ROLE_IDS) + "</tr>")
        b.append("<tr><td><b>Level</b></td>" + "".join(f'<td><span class="lv">{E(level_text(entry(r, aid)))}</span> <span class="chip em">{E(PROFILE[(r, aid)]["emphasis"])} emphasis</span></td>' for r in ROLE_IDS) + "</tr>")
        b.append("<tr><td><b>On entry</b></td>" + "".join(f'<td>{"Needed in full" if REQ[(r, aid)] == "mandatory" else "Elective: in full, or at the level of the role before"}</td>' for r in ROLE_IDS) + "</tr>")
        b.append("<tr><td><b>Confirmed at</b></td>" + "".join(f'<td><span class="lv">{E(reach_text(creach(r, aid)))}</span></td>' for r in ROLE_IDS) + "</tr>")
        b.append("<tr><td><b>Own outputs</b></td>" + "".join(f'<td>{E(OUTC[(r, aid)]["own_output"])}</td>' for r in ROLE_IDS) + "</tr>")
        b.append("<tr><td><b>Results in the teams</b></td>" + "".join(f'<td>{E(OUTC[(r, aid)]["team_result"])} <span class="muted">Within {E(OUTC[(r, aid)]["period"])}.</span></td>' for r in ROLE_IDS) + "</tr>")
        for s in [s for s in skills if s["area_id"] == aid]:
            b.append(f'<tr><td>{E(s["name"])}</td>' + "".join(f'<td class="c">{SL.get((s["skill_id"], r), "&ndash;")}</td>' for r in ROLE_IDS) + "</tr>")
        b.append("</table>" + foot("A dash means the skill does not yet apply at the role's reach") + "</div>")
        parts.append("".join(b))
    (VIEWS / "area-pages.html").write_text(document("Capability areas", css, "".join(parts), 0.65), encoding="utf-8")


def build_ladder():
    css = """
.ladder { display: grid; grid-template-columns: 1fr 1.5fr 1fr 1.5fr 1fr 1.5fr 1fr .9fr; gap: 1.8mm; align-items: stretch; }
.role { border-radius: 1.6mm; color: #fff; padding: 2mm 2.2mm; }
.role h2 { font-size: 10pt; color: #fff; margin-bottom: .6mm; }
.role .sum { font-size: 7.2pt; opacity: .95; margin-bottom: 1.8mm; }
.role dl { margin: 0; background: rgba(255,255,255,.14); border-radius: 1.2mm; padding: 1.3mm 1.5mm; }
.role dt { font-size: 6.8pt; opacity: .9; margin-top: 1.1mm; }
.role dt:first-child { margin-top: 0; }
.role dd { margin: 0; font-size: 7.3pt; font-weight: 600; }
.step { border: .35mm dashed #94a3b8; border-radius: 1.6mm; padding: 1.6mm 1.8mm; background: #fafbfc; }
.step .plus { font-size: 15pt; font-weight: 700; color: #334155; line-height: 1; float: left; margin-right: 1.5mm; }
.step h2 { font-size: 9.2pt; }
.step h3 { font-size: 6.8pt; text-transform: uppercase; letter-spacing: .04em; color: #5b6470; margin: 1.6mm 0 .6mm; clear: both; }
.step ul { list-style: none; margin: 0; padding: 0; }
.step li { font-size: 7.2pt; padding: .5mm 0; border-top: .2mm solid #e2e8f0; }
.step li:first-child { border-top: 0; }
.step li.out { color: #64748b; }
.step .size { margin-top: 1.6mm; font-size: 7.2pt; color: #334155; }
.l5 { background: #111827; }
.eq { margin: 0 0 3mm; font-size: 8.6pt; }
"""
    legend = ('<span><i class="chip ok">matched</i>Board item found in the model</span>'
              '<span><i class="chip off">not built yet</i>Waits for an area still to be built</span>'
              '<span><i class="chip warn">not on the board</i>The model adds it; the board is silent</span>')
    eq = " &nbsp;&nbsp; ".join(f'<b>{E(ROLE[s["from"]]["name"])}</b> + step {s["n"]} = <b>{E(ROLE[s["to"]]["name"])}</b>' for s in steps)
    h = [f'<p class="eq">{eq}</p><div class="ladder">']

    def step_lines(s):
        out = []
        groups = [(AREA[a]["name"] + ("" if REQ[(s["to"], a)] == "mandatory" else " (elective)"),
                   [c for c in s["changes"] if c["key"].startswith(a + ":") and not c["key"].endswith(":emphasis")]) for a in AREA_IDS]
        groups.append(("Second pillar", [c for c in s["changes"] if c["key"] == "PILLAR"]))
        groups.append(("Further methods", [c for c in s["changes"] if c["key"] == "METHODS"]))
        for name, cs in groups:
            if not cs:
                continue
            silent = [c["key"].split(":")[-1].lower() for c in cs if not c.get("info") and not c["on_board"]]
            tag = ""
            if silent and len(silent) == len([c for c in cs if not c.get("info")]):
                tag = ' <span class="chip warn">not on the board</span>'
            elif silent:
                tag = f' <span class="chip warn">not on the board: {E(", ".join(silent))}</span>'
            out.append(f'<li><b>{E(name)}:</b> {E("; ".join(c["short"] for c in cs))}{tag}</li>')
        return "".join(out)

    for i, rid in enumerate(ROLE_IDS):
        h.append(f'<div class="role" style="background:{ROLE[rid]["colour"]}"><h2>{E(ROLE[rid]["name"])}</h2>'
                 f'<div class="sum">{E(SIDE[(rid, "purpose")]["value"])}</div><dl>'
                 f'<dt>Serves</dt><dd>{E(SIDE[(rid, "serves")]["value"])}</dd>'
                 f'<dt>Second pillar</dt><dd>{E(pillar_text(rid))}</dd><dt>Methods</dt><dd>{E(methods_text(rid))}</dd></dl></div>')
        if i < len(steps):
            s = steps[i]
            h.append(f'<div class="step"><span class="plus">+</span><h2>Step {s["n"]}</h2><h3>In the model</h3><ul>{step_lines(s)}</ul>'
                     '<h3>On the workshop board</h3><ul>')
            for r in [r for r in board if int(r["step"]) == s["n"]]:
                if r["status"] == "mapped":
                    h.append(f'<li>{E(r["item"])} <span class="chip ok">matched</span></li>')
                else:
                    h.append(f'<li class="out">{E(r["item"])} <span class="chip off">not built yet</span></li>')
            flag = ' <span class="chip warn">light</span>' if s["light"] else ""
            rng = f'{s["entry_min"]} to {s["entry_max"]}' if s["entry_min"] != s["entry_max"] else str(s["entry_min"])
            h.append(f'</ul><div class="size">Needed to enter: <b>{rng}</b>. Reach, confirmed in the role: <b>{s["reach_size"]}</b>. '
                     f'Raised inside the role: up to <b>{s["inside"]}</b>. Full step: <b>{s["size"]}</b>{flag}<br>'
                     f'On entry: {E(entry_rule_text(s["to"]))}</div></div>')
    h.append(f'<div class="role l5"><h2>Level 5</h2><div class="sum">A distinction above the ladder, not a role</div><dl>'
             f'<dt>Craft</dt><dd>Level {CRAFT_TOP}</dd><dt>Plus a second pillar</dt><dd>Any one, at P{PILLAR_TOP}</dd>'
             f'<dt>Reached by</dt><dd>Leadership, a domain, an organisation, science or technology. Not by coaching alone</dd></dl></div>')
    h.append("</div>")
    out = page("The ladder as steps", "Each role is the role before it plus a step. A step is made in two moves: acquire the skills, then show them at the larger reach.",
               legend, "".join(h), f"So far: {BUILT}", 0.74, css)  # 0.74 also fits with Arial or Liberation Sans
    (VIEWS / "role-ladder.html").write_text(out, encoding="utf-8")


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        lines.append(cur)
    return lines


KIND_STYLE = {"ROLE": ("#e0e7ff", "#3730a3"), "PERSON": ("#fdf0d9", "#b45309"), "SITUATION": ("#e5e7eb", "#475569"),
              "PERFORMANCE": ("#ffffff", "#475569"), "OUTCOME": ("#dcfce7", "#166534"), "CAPABILITY": ("#ffffff", "#475569")}
LINK_WIDTH = {"strong": 2.4, "moderate": 1.5, "weak": 0.9}
MARK_COLOUR = {"Self-amplifying": "#b45309", "Amplifying": "#b45309", "Mild": "#b45309", "Brake": "#1d4ed8"}


def build_system_map():
    W, H = 1140, 650
    lever_order = {r["var_id"]: int(r["order"]) for r in map_leverage}
    geo = {}
    for v in map_vars:
        lines = wrap(v["name"], 17)
        geo[v["var_id"]] = {"x": float(v["x"]), "y": float(v["y"]), "lines": lines,
                            "w": max(len(s) for s in lines) * 6.4 + 26, "h": len(lines) * 14 + 14}

    def inside(p, g, pad):
        return abs(p[0] - g["x"]) <= g["w"] / 2 + pad and abs(p[1] - g["y"]) <= g["h"] / 2 + pad

    svg = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="System map">', "<defs>"]
    for mid, colour in (("ap", "#334155"), ("am", "#b91c1c"), ("ae", "#0f766e")):
        svg.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
                   f'<path d="M0,0 L10,5 L0,10 z" fill="{colour}"/></marker>')
    svg.append("</defs>")
    for l in map_links:
        a, b = geo[l["from_id"]], geo[l["to_id"]]
        x0, y0, x1, y1 = a["x"], a["y"], b["x"], b["y"]
        dist = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx_, ny_ = -(y1 - y0) / dist, (x1 - x0) / dist
        curv = float(l["curve"]) if l["curve"] else 0.14
        cx, cy = (x0 + x1) / 2 + nx_ * curv * dist, (y0 + y1) / 2 + ny_ * curv * dist
        pts = []
        for i in range(121):
            t = i / 120
            pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
        outside = [i for i, p in enumerate(pts) if not inside(p, a, 2) and not inside(p, b, 6)]
        if len(outside) < 3:
            continue
        seg = pts[outside[0]:outside[-1] + 1]
        enables, minus = l["type"] == "enables", l["sign"] == "-"
        colour = "#0f766e" if enables else ("#b91c1c" if minus else "#334155")
        marker = "ae" if enables else ("am" if minus else "ap")
        dash = ' stroke-dasharray="3 3"' if l["strength"] == "weak" else ""
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in seg)
        svg.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{LINK_WIDTH[l["strength"]]}"{dash} marker-end="url(#{marker})"/>')

        def at(frac):
            i = min(max(int(len(seg) * frac), 1), len(seg) - 2)
            (xa, ya), (xb, yb) = seg[i - 1], seg[i + 1]
            tl = math.hypot(xb - xa, yb - ya) or 1.0
            return seg[i], ((xb - xa) / tl, (yb - ya) / tl)

        (sx, sy), (tx, ty) = at(0.5 if enables else 0.8)
        label = "enables" if enables else (MINUS if minus else "+")
        size, weight = (9.5, 600) if enables else (14, 700)
        style = ' font-style="italic"' if enables else ""
        svg.append(f'<text x="{sx - ty * 11:.1f}" y="{sy + tx * 11 + 4:.1f}" text-anchor="middle" font-size="{size}" font-weight="{weight}"{style} fill="{colour}">{label}</text>')
        if l["delay"]:
            (mx, my), (tx, ty) = at(0.45)
            for off in (-2.5, 2.5):
                px, py = mx + tx * off, my + ty * off
                svg.append(f'<line x1="{px - ty * 6:.1f}" y1="{py + tx * 6:.1f}" x2="{px + ty * 6:.1f}" y2="{py - tx * 6:.1f}" stroke="{colour}" stroke-width="1.3"/>')

    for r in map_loops:
        lp = next(x for x in loops if x["sig"] == canonical(r["path"].split(">")))
        colour = MARK_COLOUR[lp["mark"]]
        filled = lp["mark"] == "Self-amplifying"
        fill_c, text_c = (colour, WHITE) if filled else (WHITE, colour)
        width = 3 if lp["mark"] in ("Self-amplifying", "Amplifying") else 1.4
        x, y = float(r["label_x"]), float(r["label_y"])
        svg.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{fill_c}" stroke="{colour}" stroke-width="{width}"/>')
        svg.append(f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="{text_c}">{lp["id"]}</text>')
        svg.append(f'<text x="{x}" y="{y + 25}" text-anchor="middle" font-size="9.5" font-style="italic" fill="{colour}">{E(lp["name"])}</text>')

    for v in map_vars:
        g = geo[v["var_id"]]
        fill, stroke = KIND_STYLE[v["kind"]]
        x, y, w, h = g["x"] - g["w"] / 2, g["y"] - g["h"] / 2, g["w"], g["h"]
        svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        if v["accumulates"] == "yes":
            svg.append(f'<rect x="{x + 3:.1f}" y="{y + 3:.1f}" width="{w - 6:.1f}" height="{h - 6:.1f}" rx="5" fill="none" stroke="{stroke}" stroke-width="0.8"/>')
        ty_ = g["y"] - (len(g["lines"]) - 1) * 7 + 4
        for line in g["lines"]:
            svg.append(f'<text x="{g["x"]:.1f}" y="{ty_:.1f}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#1c1f24">{E(line)}</text>')
            ty_ += 14
        if v["var_id"] in lever_order:
            svg.append(f'<circle cx="{x + w - 2:.1f}" cy="{y + 2:.1f}" r="8.5" fill="#111827"/>')
            svg.append(f'<text x="{x + w - 2:.1f}" y="{y + 5.5:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">{lever_order[v["var_id"]]}</text>')
    svg.append("</svg>")

    css = """
svg { width: 100%; height: auto; display: block; font-family: "Segoe UI", system-ui, Arial, sans-serif; }
@media print { svg { width: 64%; margin: 0 auto; } }
.below { display: grid; grid-template-columns: 1.15fr 1fr; gap: 5mm; margin-top: 1mm; }
.below td, .below th { border-top: .25mm solid #d5d9df; padding: .6mm 1.1mm; font-size: 7.2pt; }
.below th { font-size: 6.9pt; color: #5b6470; font-weight: 600; }
.below p { margin: 1mm 0 0; font-size: 7.1pt; }
.k { display: inline-block; width: 3.6mm; height: 2.8mm; border-radius: .8mm; vertical-align: -0.4mm; }
.rb { display: inline-block; min-width: 5.4mm; text-align: center; border-radius: 3mm; padding: 0 1mm; font-weight: 700; font-size: 7pt; }
.n { display: inline-block; width: 3.6mm; height: 3.6mm; border-radius: 50%; background: #111827; color: #fff; font-weight: 700; font-size: 6.6pt; text-align: center; line-height: 3.6mm; }
"""
    used_kinds = [k for k in kinds if any(v["kind"] == k["kind_id"] for v in map_vars)]
    legend = "".join(f'<span><i class="k" style="background:{KIND_STYLE[k["kind_id"]][0]};border:.4mm solid {KIND_STYLE[k["kind_id"]][1]}"></i>{E(k["name"])}</span>'
                     for k in used_kinds)
    legend += ('<span><b style="color:#0f766e">enables</b></span><span><b style="color:#334155">+</b>&nbsp;same way</span>'
               f'<span><b style="color:#b91c1c">{MINUS}</b>&nbsp;opposite way</span><span><b>||</b>&nbsp;long delay</span>'
               '<span>Thicker line = stronger</span><span>Double border = builds up over time</span><span><i class="n">1</i>Leverage point</span>')
    named = [lp for lp in loops if lp["name"]]
    t = ['<div class="below"><div><h2>Loops that matter most</h2><table><tr><th></th><th>Loop</th><th>What it says</th><th>Mark</th></tr>']
    for lp in named:
        colour = MARK_COLOUR[lp["mark"]]
        filled = lp["mark"] == "Self-amplifying"
        fill_c, text_c = (colour, WHITE) if filled else (WHITE, colour)
        t.append(f'<tr><td><span class="rb" style="background:{fill_c};color:{text_c};border:.4mm solid {colour}">{lp["id"]}</span></td>'
                 f'<td><b>{E(lp["name"])}</b></td><td>{E(lp["story"])}</td><td style="white-space:nowrap">{E(lp["mark"])}</td></tr>')
    t.append('</table><p class="muted">Self-amplifying: every link in the loop is strong, so it can feed itself in either direction. '
             'Amplifying: no weak link. A brake is a balancing loop.</p></div>')
    t.append('<div><h2>Leverage points</h2><table><tr><th></th><th>Where</th><th>Who can act</th><th>How</th></tr>')
    for r in map_leverage:
        t.append(f'<tr><td><span class="n">{r["order"]}</span></td><td><b>{E(VAR[r["var_id"]]["name"])}</b></td><td>{E(r["who"])}</td><td>{E(r["how"])}</td></tr>')
    t.append('</table><p class="muted">A thinking aid. Directions and strengths rest on common sense and widely shared views, not on measurement.</p></div></div>')
    out = page("How the elements play together", "A conceptual system map of the whole model: what makes the role succeed or fail in practice.",
               legend, "".join(svg) + "".join(t), "Concept level", 0.8, css)
    (VIEWS / "system-map.html").write_text(out, encoding="utf-8")


# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# View 8: the one-page role comparison, written to the top of dist/NAME
# ----------------------------------------------------------------------------
ONE_PAGER = "Agile Team Coach - one-page role comparison"
EMPH_SHADE = {"core": "1", "regular": ".6", "occasional": ".3"}


def entry_short(rid):
    m, e = len(mandatory(rid)), len(electives(rid))
    if not e:
        return "Every area."
    return (f"{m} mandatory areas in full, plus any {entry_electives(rid)} of the {e} elective areas. "
            "The rest is raised inside the role.")


def role_reach(rid):
    """The reach most of the role's areas are confirmed at."""
    values = [creach(rid, a) for a in AREA_IDS]
    return max(sorted(set(values)), key=values.count)


def build_one_pager():
    focus = model.get("focus_role", "")
    if focus and focus not in ROLE:
        raise SystemExit(f"model.csv: focus_role '{focus}' is not a role")
    css = """
.op { table-layout: fixed; border-collapse: separate; border-spacing: 1.2mm 0; }
.op col.lab { width: 15%; }
.op th.role { color: #fff; font-size: 11pt; padding: 1.6mm 2.2mm; border-radius: 1.6mm 1.6mm 0 0; }
.op th.role small { display: block; font-weight: 400; font-size: 7.6pt; opacity: .96; margin-top: .4mm; line-height: 1.25; }
.op th.role .new { float: right; background: #fff; border-radius: 1mm; padding: 0 1.4mm; font-size: 7pt; font-weight: 700; line-height: 1.6; }
.op td { font-size: 7.9pt; padding: .85mm 2.2mm; border-top: .3mm solid #e2e5ea; background: #fff; }
.op td.lab { font-weight: 600; font-size: 8pt; padding-left: 0; border-top-color: #cfd4db; }
.op tr.sec td { border-top: none; padding: 2mm 0 .6mm; font-size: 7.2pt; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: #334155; background: none; }
.op tr.sk td { padding: .5mm 1.8mm; white-space: nowrap; font-size: 7.7pt; }
.skc { display: flex; align-items: center; }
.op tr.sk td.lab { padding-left: 0; white-space: normal; }
.op td.fx { border-left: .7mm solid var(--fx); border-right: .7mm solid var(--fx); background: var(--fxt); }
.op tr.last td.fx { border-bottom: .7mm solid var(--fx); }
.op tr.big td { font-size: 8.2pt; }
.mt { display: inline-flex; gap: .7mm; vertical-align: middle; margin-right: 1.4mm; }
.mt i { width: 2.5mm; height: 2.5mm; border-radius: 50%; border: .3mm solid var(--c); display: inline-block; }
.mt i.on { background: var(--c); opacity: var(--o); border-color: transparent; }
.ln { display: inline-block; }
.rq { font-size: 6.8pt; color: #6b7280; margin-left: auto; padding-left: 1.5mm; }
.legend .rq { margin-left: 0; padding-left: 0; }
.rq.mand { color: #111827; font-weight: 700; }
.l5 { margin-top: 2.2mm; border-radius: 1.4mm; background: #111827; color: #fff; padding: 1.2mm 2.4mm; font-size: 7.9pt; }
.l5 b { font-size: 9pt; margin-right: 2mm; }
"""
    legend = ('<span><span class="mt" style="--c:#374151;--o:1"><i class="on"></i><i class="on"></i><i class="on"></i><i></i></span>Level, 1 to 4</span>'
              '<span>Darker dots: a larger part of the job</span>'
              '<span><i class="chip up">+1</i>Higher than the role before</span>'
              '<span><b class="rq mand">mandatory</b>&nbsp;needed in full to start</span>'
              '<span><span class="rq">elective</span>&nbsp;chosen to fit the local need</span>')

    def cell(rid, content, extra=""):
        fx = " fx" if rid == focus else ""
        return f'<td class="{(extra + fx).strip()}">{content}</td>'

    def row(label, values, cls=""):
        return (f'<tr class="{cls}"><td class="lab">{E(label)}</td>'
                + "".join(cell(rid, E(v)) for rid, v in zip(ROLE_IDS, values)) + "</tr>")

    cols = len(ROLE_IDS) + 1
    style = ""
    if focus:
        style = f' style="--fx:{ROLE[focus]["colour"]};--fxt:#fffaf0"'
    h = [f'<table class="op"{style}><colgroup><col class="lab">' + "<col>" * len(ROLE_IDS) + "</colgroup><thead><tr><th></th>"]
    for rid in ROLE_IDS:
        badge = f'<span class="new" style="color:{ROLE[rid]["colour"]}">the new role</span>' if rid == focus else ""
        h.append(f'<th class="role" style="background:{ROLE[rid]["colour"]}">{badge}{E(ROLE[rid]["name"])}<small>{E(ROLE[rid]["summary"])}</small></th>')
    h.append("</tr></thead><tbody>")
    h.append(f'<tr class="sec"><td colspan="{cols}">The role</td></tr>')
    for a in role_attrs:
        h.append(row(a["name"], [SIDE[(rid, a["attr_id"])]["value"] for rid in ROLE_IDS], "big"))
    h.append(row("Reach", [REACH[role_reach(rid)]["label"] for rid in ROLE_IDS], "big"))
    h.append(f'<tr class="sec"><td colspan="{cols}">Skills: the level each role needs in the {len(AREA_IDS)} capability areas</td></tr>')
    for a in AREA_IDS:
        h.append(f'<tr class="sk"><td class="lab">{E(AREA[a]["name"])}</td>')
        prev = None
        for rid in ROLE_IDS:
            lvl = entry(rid, a)
            dots = "".join(f'<i class="{"on" if i <= lvl else ""}"></i>' for i in range(1, 5))
            shade = EMPH_SHADE[PROFILE[(rid, a)]["emphasis"]]
            req = "" if prev is None else f'<span class="rq {REQ[(rid, a)][:4]}">{REQ[(rid, a)]}</span>'
            h.append(cell(rid, f'<div class="skc"><span class="mt" style="--c:{ROLE[rid]["colour"]};--o:{shade}">{dots}</span>'
                               f'<span class="ln">{E(LEVEL[lvl]["name"])}{up(lvl, entry(prev, a) if prev else None)}</span>{req}</div>'))
            prev = rid
        h.append("</tr>")
    h.append(f'<tr class="sec"><td colspan="{cols}">Besides the skills</td></tr>')
    h.append(row("Needed to start", [entry_short(rid) for rid in ROLE_IDS]))
    h.append(row("Second pillar", [pillar_text(rid) for rid in ROLE_IDS]))
    h.append(row("Methods", [methods_text(rid) for rid in ROLE_IDS]))
    h.append(row("Track record", [track_short(rid) for rid in ROLE_IDS], "last"))
    h.append("</tbody></table>")
    names = ", ".join(p["name"][0].lower() + p["name"][1:] for p in pillars)
    h.append(f'<div class="l5"><b>Level 5</b>A distinction above the ladder, not a role. It is the craft at level {CRAFT_TOP} '
             f'plus one second pillar at its highest level: {E(names)}.</div>')
    sub_text = "Four roles on one ladder. Each role is the role before it plus a step."
    if focus:
        before = ROLE_IDS[ROLE_IDS.index(focus) - 1] if ROLE_IDS.index(focus) > 0 else None
        after = ROLE_IDS[ROLE_IDS.index(focus) + 1] if ROLE_IDS.index(focus) + 1 < len(ROLE_IDS) else None
        if before and after:
            sub_text += f" The {ROLE[focus]['name']} is the new role between the {ROLE[before]['name']} and the {ROLE[after]['name']}."
    title = f"{ROLE[focus]['name']}: role comparison" if focus else "Role comparison"
    out = page(title, sub_text, legend, "".join(h), "Detail in views", 0.74, css + TAB_CSS)
    out = out.replace('<div class="page">', f'<div class="page">{tab_bar("index.html")}', 1)
    (REPO / "index.html").write_text(out, encoding="utf-8")


# ----------------------------------------------------------------------------
# View 9: the two role documents, written to the top of dist/NAME.
# The prose is in meta-model/text; markers of the form {{name:argument}} are filled from the model.
# ----------------------------------------------------------------------------
TEXT = ROOT / "text"
DOCS = (("positioning-overview", "Agile Team Coach - positioning overview"),
        ("role-definition", "Agile Team Coach - role definition and skills"))
# The release notes are a fourth document, but not one of DOCS: their text is composed here
# from the written account and a generated comparison, not read from meta-model/text.
RELEASE_KEY, RELEASE_NAME = "release-notes", "Agile Team Coach - release notes"
REPO_URL = model.get("repo_url", "").rstrip("/")
VIEWS_PREFIX = "meta-model/views/"


def repo_path(url):
    """A link as the text writes it, rewritten to where the build actually puts that file.

    The prose links to things as they sit in the repository: 'meta-model/views/Meta-model.md',
    'index/Skills index.md', a sibling role document. Generated files now live in dist/NAME, so
    the first two kinds resolve differently; source files are untouched.
    """
    path, hash_, anchor = url.partition("#")
    siblings = {f"{name}{ext}" for name in [n for _, n in DOCS] + [ONE_PAGER, RELEASE_NAME]
                for ext in (".md", ".pdf", ".html")}
    if path.replace("%20", " ") in siblings:
        return f"{DIST_REL}/{path}{hash_}{anchor}"
    if path.startswith(VIEWS_PREFIX):
        return f"{DIST_REL}/views/{path[len(VIEWS_PREFIX):]}{hash_}{anchor}"
    return url


def doc_path(url):
    """The same link, relative to the document that carries it, inside dist/NAME."""
    target = repo_path(url)
    return target[len(DIST_REL) + 1:] if target.startswith(DIST_REL + "/") else UP_TO_ROOT + target
MARKER = re.compile(r"\{\{([^{}]+)\}\}")
NUMBER_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
                "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
doc_errors = []


def words(n):
    return NUMBER_WORDS[n] if 0 <= n < len(NUMBER_WORDS) else str(n)


def lower_first(text):
    return text[:1].lower() + text[1:]


def listing(items):
    items = list(items)
    if len(items) < 3:
        return " and ".join(items)
    return ", ".join(items[:-1]) + ", and " + items[-1]


def long_date():
    y, m, d = (int(x) for x in model["date"].split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def count(what, rid=""):
    table = {
        "areas": lambda: len(AREA_IDS), "skills": lambda: len(skills), "roles": lambda: len(ROLE_IDS),
        "functions": lambda: len(functions), "methods": lambda: len(FURTHER), "adverts": lambda: len(adverts),
        "pillars": lambda: len(pillars), "steps": lambda: len(steps),
        "mandatory": lambda: len(mandatory(rid)), "elective": lambda: len(electives(rid)),
        "entry_electives": lambda: entry_electives(rid),
        "later_electives": lambda: len(electives(rid)) - entry_electives(rid),
        "services": lambda: sum(1 for s in services if s["role_id"] == rid),
        "tools": lambda: sum(1 for t in toolkit if t["role_id"] == rid),
        "parties": lambda: sum(1 for e in environment if e["role_id"] == rid),
        "methods_k": lambda: int(CHOICE[(rid, "METHODS")]["k"]),
        "methods_entry": lambda: int(CHOICE[(rid, "METHODS")]["k_entry"]),
        "performs": lambda: sum(1 for f in functions if RF[(rid, f["function_id"])]["part"] == "performs"),
        "contributes": lambda: sum(1 for f in functions if RF[(rid, f["function_id"])]["part"] == "contributes"),
        "no_part": lambda: sum(1 for f in functions if RF[(rid, f["function_id"])]["part"] == "none"),
        "new_skills": lambda: len(added_skills(rid, ROLE_IDS[ROLE_IDS.index(rid) - 1], None)),
    }
    if what in ("rises", "unchanged", "level_with", "below"):
        return len(compared(what, rid))
    return table[what]()


def step_value(n, part):
    s = steps[int(n) - 1]
    if part == "entry":
        return f"{s['entry_min']} to {s['entry_max']}" if s["entry_min"] != s["entry_max"] else str(s["entry_min"])
    return str({"reach": s["reach_size"], "inside": s["inside"], "size": s["size"]}[part])


def period(rid):
    values = [OUTC[(rid, a)]["period"] for a in AREA_IDS]
    return max(sorted(set(values)), key=values.count)


def area_names(kind, rid):
    ids = mandatory(rid) if kind == "mandatory" else electives(rid)
    return listing(lower_first(AREA[a]["name"]) for a in ids)


def amount(rid, item):
    return f"{int(TRACK[(rid, item)]['amount']):,}"


def compared(kind, rid):
    """Areas of a role set against its neighbours: where it rises above the role before, and how it stands to the role after."""
    i = ROLE_IDS.index(rid)
    before, after = ROLE_IDS[i - 1], ROLE_IDS[min(i + 1, len(ROLE_IDS) - 1)]
    test = {"rises": lambda a: entry(rid, a) > entry(before, a), "unchanged": lambda a: entry(rid, a) == entry(before, a),
            "level_with": lambda a: entry(rid, a) == entry(after, a), "below": lambda a: entry(rid, a) < entry(after, a)}[kind]
    return [a for a in AREA_IDS if test(a)]


INLINE = {
    "version": lambda: BUILD_VERSION,
    "date": long_date,
    "role": lambda rid: ROLE[rid]["name"],
    "reach": lambda rid: REACH[role_reach(rid)]["label"].lower(),
    "span": lambda rid: REACH[role_reach(rid)]["label"].lower().replace(" teams", ""),
    "Reach": lambda rid: REACH[role_reach(rid)]["label"],
    "compared": lambda kind, rid: listing(lower_first(AREA[a]["name"]) for a in compared(kind, rid)),
    "level": lambda rid, a: f"level {entry(rid, a)} ({LEVEL[entry(rid, a)]['name'].lower()})",
    "levelname": lambda n: LEVEL[int(n)]["name"].lower(),
    "top": lambda: str(CRAFT_TOP),
    "side": lambda rid, attr: SIDE[(rid, attr)]["value"],
    "pillar": lambda rid: lower_first(pillar_text(rid)),
    "pillarlevel": lambda pid, n: PL[(pid, int(n))]["description"],
    "methods": methods_text,
    "n": lambda what, rid="": str(count(what, rid)),
    "w": lambda what, rid="": words(count(what, rid)),
    "areas": area_names,
    "track": lambda rid, item: TRACK[(rid, item)]["statement"],
    "amount": amount,
    "step": step_value,
    "period": period,
    "entry_rule": entry_rule_text,
}


def bold_up(rid, a):
    """The level of a role in an area, in bold when it is higher than in the role before."""
    i = ROLE_IDS.index(rid)
    text = level_text(entry(rid, a))
    return f"**{text}**" if i and entry(rid, a) > entry(ROLE_IDS[i - 1], a) else text


def t_side_by_side():
    rows = [[f"**{a['name']}**"] + [SIDE[(r, a["attr_id"])]["value"] for r in ROLE_IDS] for a in role_attrs]
    rows.append(["**Reach**"] + [REACH[role_reach(r)]["label"] for r in ROLE_IDS])
    rows.append(["**Methods**"] + [methods_text(r) for r in ROLE_IDS])
    rows.append(["**Second pillar**"] + [pillar_text(r) for r in ROLE_IDS])
    rows.append(["**Needed to start**"] + [entry_short(r) for r in ROLE_IDS])
    rows.append(["**Track record**"] + [track_short(r) for r in ROLE_IDS])
    return md_table(["Dimension"] + role_names(), rows)


def part_text(rid, fid):
    r = RF[(rid, fid)]
    return f"{PART_LABEL[r['part']]}. {r['how']}"


def t_functions_by_role():
    return md_table(["Function"] + role_names(),
                    [[f"**{f['name']}**"] + [part_text(r, f["function_id"]) for r in ROLE_IDS] for f in functions])


def t_functions(rid):
    rows = [[f"**{f['name']}**", f["works_with"], f["statement"], part_text(rid, f["function_id"]),
             "; ".join(AREA[a]["name"] for a in FUNCTION_AREAS[f["function_id"]])]
            for f in functions if has_part(rid, f["function_id"])]
    return md_table(["Function", "Works with", "What it is", f"The part of the {ROLE[rid]['name']}", "Capability areas it draws on"], rows)


def t_not_functions(rid):
    rows = []
    for f in functions:
        if not has_part(rid, f["function_id"]):
            doers = [ROLE[r]["name"] for r in ROLE_IDS if RF[(r, f["function_id"])]["part"] == "performs"]
            rows.append([f"**{f['name']}**", f["statement"], RF[(rid, f["function_id"])]["how"], listing(doers)])
    return md_table(["Function", "What it is", f"Why it is not the work of the {ROLE[rid]['name']}", "Who performs it"], rows)


def t_services(rid):
    return md_table(["Service", "Who asks", "What they get", "Usual length", "Function"],
                    [[f"**{s['name']}**", s["asked_by"], s["gets"], s["length"], FUNCTION[s["function_id"]]["name"]]
                     for s in services if s["role_id"] == rid])


def t_levels():
    rows = [[r["level"], r["name"], r["owns"], r["how_the_person_works"]] for r in levels if int(r["level"]) <= CRAFT_TOP]
    return md_table(["Level", "Name", "How much of the work cycle the person owns", "How the person works"], rows)


def t_skills_by_role(rid):
    rows = [[f"**{AREA[a]['name']}**"] + [bold_up(r, a) for r in ROLE_IDS] + [REQ[(rid, a)], PROFILE[(rid, a)]["emphasis"]] for a in AREA_IDS]
    name = ROLE[rid]["name"]
    return md_table(["Capability area"] + role_names() + [f"To start as {name}", f"Part of the job of the {name}"], rows)


def t_statements(rid, kind):
    rows = [[f"**{AREA[a]['name']}** (level {entry(rid, a)}, {LEVEL[entry(rid, a)]['name'].lower()})", AL[(a, entry(rid, a))]["skill"],
             AL[(a, entry(rid, a))]["behaviour"], AL[(a, entry(rid, a))]["outcome"]]
            for a in AREA_IDS if REQ[(rid, a)] == kind]
    return md_table(["Area and level", "Skill: can", "Behaviour: does", "Outcome: achieves"], rows)


def t_confirmation(rid):
    rows = [[f"**{AREA[a]['name']}**", OUTC[(rid, a)]["own_output"], OUTC[(rid, a)]["team_result"], OUTC[(rid, a)]["period"]] for a in AREA_IDS]
    return md_table(["Capability area", "The coach's own outputs", "Results in the teams", "Within"], rows)


def t_new_skills(rid):
    prev = ROLE_IDS[ROLE_IDS.index(rid) - 1]
    rows = [[s["skill_id"], AREA[s["area_id"]]["name"], s["name"], level_text(SL[(s["skill_id"], rid)])] for s in added_skills(rid, prev, None)]
    return md_table(["ID", "Capability area", "Skill", f"Level asked of the {ROLE[rid]['name']}"], rows)


def t_skill_changes(rid):
    prev = ROLE_IDS[ROLE_IDS.index(rid) - 1]
    rows = []
    for a in AREA_IDS:
        mine = [s["skill_id"] for s in skills if s["area_id"] == a]
        raised = sum(1 for s in mine if (s, prev) in SL and (s, rid) in SL and SL[(s, rid)] > SL[(s, prev)])
        new = len(added_skills(rid, prev, a))
        shown = sum(1 for s in mine if (s, rid) in SL)
        rows.append([f"**{AREA[a]['name']}**", level_text(entry(prev, a)), bold_up(rid, a), shown, raised or "", new or ""])
    return md_table(["Capability area", ROLE[prev]["name"], ROLE[rid]["name"], "Skills in the area", "Skills at a higher level", "Skills added"], rows)


def t_pillars():
    return md_table(["Second pillar", "What it is"], [[f"**{p['name']}**", p["definition"]] for p in pillars])


def t_pillar_levels(pid):
    return md_table(["Level", PILLAR[pid]["name"]], [[f"P{n}", PL[(pid, n)]["description"]] for n in range(1, PILLAR_TOP + 1)])


def t_methods():
    scrum = [m["name"] for m in methods if m["family"] == "scrum"]
    rows = [["Scrum", listing(scrum), "Counts as one"],
            ["Further methods", ", ".join(m["name"] for m in FURTHER if m["scaling"] != "yes"), "Each counts as one"],
            ["Further methods that are scaling frameworks", ", ".join(m["name"] for m in SCALING), "Each counts as one"]]
    return md_table(["Group", "Methods", "How they count"], rows)


def t_methods_by_role():
    rows = []
    for r in ROLE_IDS:
        c = CHOICE[(r, "METHODS")]
        rows.append([f"**{ROLE[r]['name']}**", methods_text(r).split(". ")[0], f"Scrum plus {c['k_entry']}" if int(c["k"]) else "Scrum"])
    return md_table(["Role", "Methods held at level 3 or above, in the full profile", "On entry"], rows)


def t_toolkit(rid):
    return md_table(["Capability area", "Technique or instrument", "What it is used for"],
                    [[AREA[t["area_id"]]["name"], f"**{t['name']}**", t["used_for"]] for t in toolkit if t["role_id"] == rid])


def t_entry_profile(rid):
    prev = ROLE_IDS[ROLE_IDS.index(rid) - 1]
    rows = []
    for a in AREA_IDS:
        before, full = entry(prev, a), entry(rid, a)
        if REQ[(rid, a)] == "mandatory":
            means = "Needed in full"
        elif full > before:
            means = "Needed in full if chosen. Otherwise it starts at the level of the role before and is raised inside the role"
        else:
            means = "The level of the role before is enough. What is new is the larger reach"
        rows.append([f"**{AREA[a]['name']}**", REQ[(rid, a)], level_text(before), bold_up(rid, a), means])
    return md_table(["Capability area", "Requirement", ROLE[prev]["name"], f"{ROLE[rid]['name']}, full profile", "On entry"], rows)


def t_track():
    return md_table(["Item", "Gate"] + role_names(),
                    [[f"**{label}**", gate] + [TRACK[(r, item)]["statement"] for r in ROLE_IDS]
                     for item, label, gate in TRACK_ITEMS])


def t_balance():
    return md_table(["Step", "Skill needed to enter", "Reach, confirmed in the role", "Raised inside the role", "Full step"],
                    [[f"Step {s['n']}: {ROLE[s['from']]['name']} to {ROLE[s['to']]['name']}", step_value(s["n"], "entry"),
                      s["reach_size"], f"up to {s['inside']}", s["size"]] for s in steps])


def t_step(n):
    s = steps[int(n) - 1]
    a, b = s["from"], s["to"]

    def reach_change(area):
        if creach(b, area) > creach(a, area):
            return f"{REACH[creach(a, area)]['label']} {ARROW} {lower_first(REACH[creach(b, area)]['label'])}"
        return "unchanged"

    same_reach = len({reach_change(area) for area in AREA_IDS}) == 1
    rows = []
    for area in AREA_IDS:
        level = f"{entry(a, area)} {ARROW} {entry(b, area)}" if entry(b, area) > entry(a, area) else f"stays at {entry(b, area)}"
        new = "; ".join(x["name"] for x in added_skills(b, a, area))
        rows.append([f"**{AREA[area]['name']}**", REQ[(b, area)], level] + ([] if same_reach else [reach_change(area)]) + [new])
    pad = [] if same_reach else [""]
    if same_reach:
        rows.append(["**Reach**", "confirmed in the role", reach_change(AREA_IDS[0]), "The same in every area"])
    rows.append(["**Second pillar**", "needed on entry", f"{lower_first(pillar_text(a))} {ARROW} {lower_first(pillar_text(b))}"] + pad + [""])
    rows.append(["**Methods**", f"{CHOICE[(b, 'METHODS')]['k_entry']} further on entry",
                 f"{CHOICE[(a, 'METHODS')]['k']} {ARROW} {CHOICE[(b, 'METHODS')]['k']} further methods"] + pad + [""])
    return md_table(["What changes", "Requirement", "Level"] + ([] if same_reach else ["Reach"]) + ["Skills that exist only from this reach"], rows)


def t_steps_short():
    rows = []
    for s in steps:
        a, b = s["from"], s["to"]
        up_areas = [f"{lower_first(AREA[x]['name'])} ({entry(a, x)} {ARROW} {entry(b, x)})" for x in AREA_IDS if entry(b, x) > entry(a, x)]
        rows.append([f"**Step {s['n']}: {ROLE[a]['name']} to {ROLE[b]['name']}**",
                     f"{REACH[role_reach(a)]['label']} {ARROW} {lower_first(REACH[role_reach(b)]['label'])}",
                     "; ".join(up_areas), f"{pillar_text(a)} {ARROW} {lower_first(pillar_text(b))}",
                     f"{CHOICE[(a, 'METHODS')]['k']} {ARROW} {CHOICE[(b, 'METHODS')]['k']} further methods", s["size"]])
    return md_table(["Step", "Reach", "Areas whose level rises", "Second pillar", "Methods", "Size"], rows)


def t_environment(rid):
    return md_table(["Who", "Relationship", "What the coach gives", "What the coach needs"],
                    [[f"**{e['party']}**", RELATIONSHIP_LABEL[e["relationship"]], e["gives"], e["needs"]] for e in environment if e["role_id"] == rid])


def t_market_signals():
    return md_table(SIGNAL_HEAD, MARKET_SIGNALS)


def t_market_areas():
    return md_table(MARKET_HEAD[:-1], [row[:-1] for row in MARKET_TABLE])


TABLES = {"side_by_side": t_side_by_side, "functions_by_role": t_functions_by_role, "functions": t_functions,
          "not_functions": t_not_functions, "services": t_services, "levels": t_levels, "skills_by_role": t_skills_by_role,
          "statements": t_statements, "confirmation": t_confirmation, "new_skills": t_new_skills, "skill_changes": t_skill_changes,
          "pillars": t_pillars, "pillar_levels": t_pillar_levels, "methods": t_methods, "methods_by_role": t_methods_by_role,
          "toolkit": t_toolkit, "entry_profile": t_entry_profile, "track": t_track, "balance": t_balance, "step": t_step,
          "steps_short": t_steps_short, "environment": t_environment, "market_signals": t_market_signals, "market_areas": t_market_areas}


def slug(heading):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*]", "", text).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text))


def render_text(key):
    """Fill the markers of one text file. Problems are collected in doc_errors."""
    source = TEXT / f"{key}.md"
    if PROFILE_DIR is not None and (PROFILE_DIR / "text" / f"{key}.md").exists():
        # prose is replaced whole, not merged: a profile either keeps the generic wording or writes its own
        source = PROFILE_DIR / "text" / f"{key}.md"
        overridden.append(f"text/{key}.md  replaced by profiles/{PROFILE_NAME}/text/{key}.md")
    if not source.exists():
        doc_errors.append(f"text/{key}.md is missing")
        return ""

    def fill(match):
        name, *args = [p.strip() for p in match.group(1).split(":")]
        try:
            if name == "table":
                return TABLES[args[0]](*args[1:])
            return str(INLINE[name](*args))
        except Exception as exc:  # an unknown marker, a wrong argument or a value the model does not hold
            doc_errors.append(f"text/{key}.md: the marker {match.group(0)} cannot be filled ({type(exc).__name__}: {exc})")
            return match.group(0)

    note = (f"Model version {BUILD_VERSION}" + (f" for {ORG_NAME}" if ORG_NAME else "")
            + f", {long_date()}. This file is generated by `meta-model/build/build.py` "
            f"from `meta-model/text/{key}.md` and the model data. Do not edit it by hand.")
    return MARKER.sub(fill, source.read_text(encoding="utf-8").replace("{{generated}}", note))


def check_links(key, text, generated=False):
    """Check the links of one document.

    A document links both to source files, which exist before the build, and to files this build
    is about to generate. The source links are checked first, so that a typo stops the build
    before anything is written; the generated ones are checked again at the end, once they exist.
    """
    anchors = {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.*)$", text, flags=re.M)}
    for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", text):
        url = m.group(1)
        if re.match(r"^[a-z]+:", url):
            continue
        path, _, anchor = url.partition("#")
        if not path:
            if not generated and anchor not in anchors:
                doc_errors.append(f"text/{key}.md: the link #{anchor} matches no heading in the document")
            continue
        target = repo_path(path)
        if target.startswith(DIST_REL + "/") != generated:
            continue
        if generated and NO_PDF and target.endswith(".pdf"):
            continue    # this run was asked not to make the PDFs, so their absence is not a fault
        if not (SOURCE_ROOT / target.replace("%20", " ")).exists():
            doc_errors.append(f"text/{key}.md: the link {url} leads to a file that does not exist")


PAGE_DIR = ""   # directory of the HTML page being rendered, relative to the top of dist/NAME/VERSION
FOR_PRINT = False   # set while the form of a page that is printed to PDF is rendered


def href(url):
    """Resolve a link for the page being rendered.

    A target this build produces is linked relatively, so the documents work wherever they are
    served from and need no repository behind them. Anything else is a file in the repository
    and is linked absolutely, through repo_url.

    A PDF is the exception. It is read away from the build, and a browser printing a relative
    link writes it into the PDF as a file path on the machine that ran the build. So the form
    that is printed links everything through repo_url, to the file as it sits in the repository.
    """
    if re.match(r"^[a-z]+:", url) or url.startswith("#"):
        return url
    target = repo_path(url)
    if FOR_PRINT and REPO_URL:
        return f"{REPO_URL}/{target}"
    if not target.startswith(DIST_REL + "/"):
        return f"{REPO_URL}/{target}" if REPO_URL else url
    inside = target[len(DIST_REL) + 1:]
    # a reader of the HTML wants the other document as HTML, not as the markdown the text names
    for key, name in DOCS:
        if inside.replace("%20", " ").partition("#")[0] == f"{name}.md":
            inside = f"{key}.html" + inside.partition("#")[1] + inside.partition("#")[2]
    return posixpath.relpath(inside, PAGE_DIR or ".")


def inline_html(text):
    codes = []

    def keep(match):
        codes.append(match.group(1))
        return f"\x00{len(codes) - 1}\x00"

    text = E(re.sub(r"`([^`]+)`", keep, text), quote=False)

    def link(match):
        label, url = match.group(1), match.group(2)
        return f'<a href="{href(url)}">{label}</a>'

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{E(codes[int(m.group(1))])}</code>", text)


def md_to_html(text):
    """A small converter for the markdown the role documents use: headings, paragraphs, lists, tables and inline marks."""
    out, para, lines = [], [], text.split("\n")
    role_colour = {r["name"]: r["colour"] for r in roles}

    def flush():
        if para:
            out.append("<p>" + inline_html(" ".join(para)) + "</p>")
            para.clear()

    def cells(line):
        return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]

    i = 0
    while i < len(lines):
        line = lines[i]
        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        if heading:
            flush()
            n = len(heading.group(1))
            out.append(f'<h{n} id="{slug(heading.group(2))}">{inline_html(heading.group(2))}</h{n}>')
        elif line.startswith("|"):
            flush()
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            head = cells(block[0])
            wide = " wide" if len(head) >= 5 else ""
            wide += " roles" if all(name in head for name in role_colour) and len(head) == len(role_colour) + 1 else ""
            out.append(f'<table class="c{len(head)}{wide}"><thead><tr>')
            for c in head:
                style = f' style="background:{role_colour[c]}"' if c in role_colour else ""
                out.append(f"<th{style}>{inline_html(c)}</th>")
            out.append("</tr></thead><tbody>")
            for row in block[2:]:
                out.append("<tr>" + "".join(f"<td>{inline_html(c)}</td>" for c in cells(row)) + "</tr>")
            out.append("</tbody></table>")
            continue
        elif re.match(r"^(-|\d+\.)\s+", line):
            flush()
            tag = "ul" if line.startswith("-") else "ol"
            out.append(f"<{tag}>")
            while i < len(lines) and re.match(r"^(-|\d+\.)\s+", lines[i]):
                out.append("<li>" + inline_html(re.sub(r"^(-|\d+\.)\s+", "", lines[i])) + "</li>")
                i += 1
            out.append(f"</{tag}>")
            continue
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


DOC_CSS = """
@page { size: A4; margin: 15mm 15mm 17mm; @bottom-center { content: counter(page); font-size: 8pt; color: #6b7280; } }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin: 0; background: #fff; color: #1c1f24;
  font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif; font-size: 9.6pt; line-height: 1.42; }
.doc { max-width: 182mm; margin: 0 auto; padding: 10mm 0 14mm; }
@media print { .doc { max-width: none; padding: 0; } }
h1 { font-size: 19pt; line-height: 1.2; margin: 0 0 2mm; letter-spacing: -.01em; }
h1 + p { color: #5b6470; font-size: 8.6pt; }
h2 { font-size: 13.5pt; margin: 7mm 0 2.2mm; padding-bottom: 1mm; border-bottom: .3mm solid #cbd5e1; break-after: avoid; }
h3 { font-size: 11pt; margin: 5mm 0 1.6mm; break-after: avoid; }
h4 { font-size: 9.8pt; margin: 4mm 0 1.2mm; break-after: avoid; }
p { margin: 0 0 2.4mm; }
ul, ol { margin: 0 0 2.6mm; padding-left: 5.5mm; }
li { margin-bottom: .8mm; }
a { color: #1d4ed8; text-decoration: none; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: .9em; background: #f1f5f9; padding: 0 .8mm; border-radius: .6mm; }
table { border-collapse: collapse; width: 100%; margin: 1.2mm 0 4mm; font-size: 8.2pt; line-height: 1.33; }
table.wide { font-size: 7.5pt; }
thead { display: table-header-group; }
th { background: #334155; color: #fff; text-align: left; vertical-align: bottom; padding: 1.2mm 1.6mm; font-weight: 600; }
td { border-bottom: .2mm solid #d5dae1; padding: 1.2mm 1.6mm; vertical-align: top; }
tr { break-inside: avoid; }
td:first-child { width: 17%; }
table.roles { table-layout: fixed; }
table.roles th:first-child { width: 15%; }
table.c2 td:first-child, table.c3 td:first-child { width: 24%; }
"""


def render_role_docs():
    return {key: render_text(key) for key, _ in DOCS}


def localise(text):
    """Point the links of a markdown document at the files as seen from dist/NAME."""
    def one(m):
        url = m.group(2)
        if re.match(r"^[a-z]+:", url) or url.startswith("#"):
            return m.group(0)
        return f"[{m.group(1)}]({doc_path(url)})"
    return re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", one, text)


# The three documents a reader opens in a browser. They sit at the top of dist/NAME/VERSION,
# the first of them as index.html, and each carries the same bar so a reader can move between
# them. The bar is navigation, not content, so it is left out of the printed PDF.
TABS = (("index.html", "One-page comparison"),
        ("role-definition.html", "Role definition and skills"),
        ("positioning-overview.html", "Positioning overview"),
        ("release-notes.html", "Release notes"))

TAB_CSS = """
.tabs{display:flex;flex-wrap:wrap;align-items:baseline;gap:.25rem 1.5rem;margin:0 0 1.75rem;
padding:0 0 .6rem;border-bottom:1px solid #d9d9d6;font:14px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
.tabs .ver{margin-left:auto;color:#8a8a8a;font-size:.82em}
/* One frame for all three documents, so the bar does not move as a reader changes tab.
   .page is the one-page comparison, .frame the two prose documents. The width is absolute
   on purpose: rem would resolve differently on the two, whose root font sizes differ. */
@media screen{
  html,body{background:#eef0f3}
  .page,.frame{width:auto;max-width:1280px;margin:6mm auto;padding:6mm 7mm 8mm;
    background:#fff;box-shadow:0 1px 6px rgba(0,0,0,.15)}
}
.tabs a{color:#0b4f9e;text-decoration:none;padding:.15rem 0;border-bottom:2px solid transparent}
.tabs a:hover{border-bottom-color:#b9c9dd}
.tabs a[aria-current=page]{color:#1a1a1a;font-weight:600;border-bottom-color:#1a1a1a}
@media print{.tabs{display:none}}
"""


# Screen layout for the two prose documents. The printed page is set for A4 and is right as it
# is, so every rule here is inside @media screen and the PDFs are not affected: a wide reading
# layout with the sections down the left, prose held to a readable measure, and tables given the
# rest of the width, which is where the A4 column hurts most.
READER_CSS = """
@media screen{
  .shell{display:flex;gap:2rem;align-items:flex-start}
  .toc{position:sticky;top:1rem;flex:0 0 15rem;max-height:calc(100vh - 2rem);overflow-y:auto;padding:.2rem .5rem 2rem 0}
  .toc h2{font-size:.7rem;text-transform:uppercase;letter-spacing:.1em;color:#6b7280;font-weight:600;
    margin:0 0 .7rem;padding:0;border:0}
  .toc ol{list-style:none;margin:0;padding:0}
  .toc li{margin:0}
  .toc a{display:block;padding:.32rem .7rem;color:#48525f;border-left:2px solid #e0e0db;line-height:1.3;font-size:.82rem}
  .toc a:hover{background:#e9e9e4;color:#15181c}
  .toc a.here{color:#15181c;font-weight:600;border-left-color:#15181c;background:#e9e9e4}
  .doc{max-width:none;width:100%;min-width:0;margin:0;padding:0}
  .doc>p,.doc>ul,.doc>ol{max-width:46rem}
  .doc table{font-size:9.2pt}
  .doc table.wide{font-size:8.6pt}
}
@media print{.toc{display:none}.shell{display:block}
  .frame{max-width:none;margin:0;padding:0;background:#fff;box-shadow:none}}
"""

# Marks the section being read. Without it the list still works; it simply does not follow.
READER_JS = """
(function(){
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  if(!links.length||!window.IntersectionObserver)return;
  var by={},order=[],seen={};
  links.forEach(function(a){
    var id=decodeURIComponent(a.getAttribute('href').slice(1));
    by[id]=a;order.push(id);
  });
  var obs=new IntersectionObserver(function(entries){
    entries.forEach(function(e){seen[e.target.id]=e.isIntersecting;});
    var here=order.filter(function(id){return seen[id];})[0];
    if(!here)return;
    links.forEach(function(a){a.classList.remove('here');});
    by[here].classList.add('here');
  },{rootMargin:'0px 0px -75% 0px'});
  order.forEach(function(id){
    var el=document.getElementById(id);
    if(el)obs.observe(el);
  });
})();
"""


def contents(text):
    """The section list of a document, from its second-level headings."""
    items = "".join(f'<li><a href="#{slug(m.group(1))}">{inline_html(m.group(1))}</a></li>'
                    for m in re.finditer(r"^##\s+(.*)$", text, flags=re.M))
    return f'<nav class="toc"><h2>Contents</h2><ol>{items}</ol></nav>' if items else ""


def tab_bar(current):
    """The navigation bar, with `current` the file name of the page it is being put on."""
    links = "".join(
        '<a href="' + ("./" if f == "index.html" else f) + '"'
        + (' aria-current="page"' if f == current else "") + f'>{E(label)}</a>'
        for f, label in TABS)   # written without a backslash inside an f-string, which needs Python 3.12
    return f'<nav class="tabs">{links}<span class="ver">{E(VERSION)}</span></nav>'


PRINT_SOURCE = {}   # for each role document, the page its PDF is printed from
PRINT_DIR = None    # a temporary directory outside dist that holds those pages


def role_doc_page(key, name, text, for_print):
    """One role document as an HTML page: the form that is published, or the form that is printed."""
    global FOR_PRINT
    FOR_PRINT = for_print
    try:
        content = md_to_html(text)
        section_list = "" if for_print else contents(text)
    finally:
        FOR_PRINT = False
    title = re.search(r"^#\s+(.*)$", text, flags=re.M)
    # The bar and the section list are navigation, and the reading layout is for a screen.
    # The printed form carries none of them: it is the document alone, set for A4.
    if for_print:
        body, screen_css, script = f'<div class="doc">{content}</div>', "", ""
    else:
        # one white card holding the bar, the contents and the document, as the one-page
        # comparison has one holding its bar and its table, so the bar does not move between tabs
        body = (f'<div class="frame">{tab_bar(f"{key}.html")}<div class="shell">{section_list}'
                f'<div class="doc">{content}</div></div></div>')
        screen_css, script = READER_CSS, f"<script>{READER_JS}</script>"
    return (f"<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{E(title.group(1) if title else name)}</title>"
            f"<style>{DOC_CSS}{TAB_CSS}{screen_css}</style></head><body>{body}{script}</body></html>\n")


RELEASES = SOURCE_ROOT / "meta-model" / "releases"


def release_baselines():
    """version -> (baseline revision, its name, note), from meta-model/releases/baselines.csv."""
    path = RELEASES / "baselines.csv"
    if not path.exists():
        return {}
    return {r["version"]: (r["baseline"], r.get("baseline_name", r["baseline"]), r.get("note", ""))
            for r in rows_of(path, "baselines.csv")}


def generated_changes(baseline):
    """The list of what changed, produced from the data rather than written.

    Needs git and the baseline tag. A copy of the repository without its history can still be
    built; it gets the written account alone, and says so rather than leaving a silent gap.
    """
    try:
        sys.path.insert(0, str(SOURCE_ROOT / "tools"))
        import model_diff
        body, totals = model_diff.report(baseline, None)
        return body, totals
    except SystemExit as exc:                      # the baseline is not a revision in this copy
        return f"*The list of changes needs the repository's history, which this copy does not have ({exc}).*\n", {}
    except Exception as exc:                       # noqa: BLE001 - never fail a build over the notes
        return f"*The list of changes could not be generated: {exc}*\n", {}


def leading_points(text):
    """The first bulleted list of a release file: the short answer to what changed.

    A release file opens with it, so the published index can show the points under that
    version without anybody writing them a second time.
    """
    points, started = [], False
    for line in re.sub(r"^#[^\n]*\n", "", text, count=1).splitlines():
        if re.match(r"\s*[-*]\s+", line):
            points.append(re.sub(r"^\s*[-*]\s+", "", line).strip())
            started = True
        elif started and line.startswith((" ", "\t")) and line.strip():
            points[-1] += " " + line.strip()          # a bullet wrapped over two lines
        elif started and line.strip():
            break
    return points


def demote(text, levels):
    """Push every heading down, so a release file reads as a section of the notes."""
    return re.sub(r"^(#{1,5})(?=\s)", lambda m: "#" * (len(m.group(1)) + levels), text, flags=re.M)


def release_notes_text():
    """The release notes document: what this version means, what changed, and what came before."""
    baselines = release_baselines()
    parts = [f"# Release notes\n", f"The model is at version {MAJOR}. "
             "Each version is described twice over: what the release means, written by hand, and "
             "what changed in it, generated from the model so that the two cannot disagree.\n"]
    # A tailored build leads with what this organisation changed, because that is what its
    # readers are being asked to look at; the generic version it rests on follows.
    if PROFILE_DIR is not None:
        mine = PROFILE_DIR / "releases" / f"{BUILD_VERSION}.md"
        parts.append(demote(mine.read_text(encoding="utf-8"), 1).rstrip() + "\n" if mine.exists()
                     else f"## Adjustment {MINOR}\n\n*No written account of this adjustment yet: "
                          f"add `{mine.relative_to(SOURCE_ROOT)}`.*\n")
        parts.append(f"## The model this is built on: version {MAJOR}\n")
    here = RELEASES / f"{MAJOR}.md"
    if here.exists():
        parts.append(demote(here.read_text(encoding="utf-8"), 1 if PROFILE_DIR is None else 2).rstrip() + "\n")
    else:
        parts.append(f"## Version {MAJOR}\n\n*No written account of this version yet: "
                     f"add `meta-model/releases/{MAJOR}.md`.*\n")
    baseline, baseline_name, note = baselines.get(str(MAJOR), (None, "", ""))
    parts.append("## What changed in the model\n")
    if baseline:
        parts.append(f"Compared with {baseline_name}.{(' ' + note) if note else ''}\n")
        body, _ = generated_changes(baseline)
        parts.append(body)
    else:
        parts.append(f"*No baseline is recorded for version {MAJOR} in "
                     "`meta-model/releases/baselines.csv`, so the comparison was not made.*\n")
    earlier = sorted((p for p in RELEASES.glob("*.md") if p.stem != str(MAJOR)),
                     key=lambda p: version_sort(p.stem), reverse=True)
    if earlier:
        parts.append("## Earlier versions\n")
        for p in earlier:
            parts.append(demote(p.read_text(encoding="utf-8"), 2).rstrip() + "\n")
    return "\n".join(parts)


def version_sort(name):
    return [int(n) if n.isdigit() else 0 for n in re.split(r"[.\-]", name)]


def build_release_notes():
    """Write the fourth document, and the short summary the published index shows per version."""
    text = release_notes_text()
    (REPO / f"{RELEASE_NAME}.md").write_text(localise(text), encoding="utf-8")
    (REPO / f"{RELEASE_KEY}.html").write_text(role_doc_page(RELEASE_KEY, RELEASE_NAME, text, False), encoding="utf-8")
    if PRINT_DIR is not None:
        PRINT_SOURCE[RELEASE_KEY] = PRINT_DIR / f"{RELEASE_KEY}.html"
        PRINT_SOURCE[RELEASE_KEY].write_text(role_doc_page(RELEASE_KEY, RELEASE_NAME, text, True), encoding="utf-8")
    # The published index copies builds rather than rebuilding them, so it cannot work out what
    # changed. It reads this instead: the opening of the written account, and the counts.
    here = (PROFILE_DIR / "releases" / f"{BUILD_VERSION}.md") if PROFILE_DIR is not None \
        else (RELEASES / f"{MAJOR}.md")
    points = leading_points(here.read_text(encoding="utf-8")) if here.exists() else []
    (REPO / "release-summary.md").write_text(
        f"# Version {BUILD_VERSION}\n\n" + "".join(f"- {p}\n" for p in points), encoding="utf-8")


def build_role_docs(texts):
    global PAGE_DIR, PRINT_DIR
    PAGE_DIR = ""       # these pages sit at the top of the build, beside index.html
    if not NO_PDF:
        PRINT_DIR = Path(tempfile.mkdtemp(prefix="meta-model-print-"))
    for key, name in DOCS:
        (REPO / f"{name}.md").write_text(localise(texts[key]), encoding="utf-8")
        (REPO / f"{key}.html").write_text(role_doc_page(key, name, texts[key], False), encoding="utf-8")
        if PRINT_DIR is not None:
            PRINT_SOURCE[key] = PRINT_DIR / f"{key}.html"
            PRINT_SOURCE[key].write_text(role_doc_page(key, name, texts[key], True), encoding="utf-8")


# PDF export through a headless browser, when one is installed
# ----------------------------------------------------------------------------
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/usr/bin/chromium", "/usr/bin/google-chrome"]


ONE_PAGE_VIEWS = ("role-space-map", "role-ladder", "system-map", "one-page role comparison")


def export_pdfs(names):
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        print("PDF export skipped: no Edge or Chrome found.")
        return {}
    pages = {}
    profile = Path(tempfile.gettempdir()) / "meta-model-headless-profile"
    for name in names:
        if isinstance(name, tuple):
            name, src, dst = name
        else:
            src, dst = VIEWS / f"{name}.html", VIEWS / f"{name}.pdf"
        if dst.exists():
            dst.unlink()
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={profile}", f"--print-to-pdf={dst}", src.as_uri()],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False)
        # the browser's launcher can return before the file is written, so wait for it
        last = -1
        for _ in range(80):
            size = dst.stat().st_size if dst.exists() else -1
            if size > 0 and size == last:
                break
            last = size
            time.sleep(0.5)
        if dst.exists():
            counts = [int(n) for n in re.findall(rb"/Count (\d+)", dst.read_bytes())]
            pages[name] = max(counts) if counts else 0
        else:
            pages[name] = None
    return pages


for stale in ("Meta-model pilot.md", "positioning-overview.html", "role-definition.html"):
    if (VIEWS / stale).exists():
        # the two role documents used to be written here; they are now at the top of the build
        (VIEWS / stale).unlink()
if (REPO / f"{ONE_PAGER}.html").exists():
    (REPO / f"{ONE_PAGER}.html").unlink()   # the one-page comparison is now index.html
# the role documents are rendered first, so that a marker that cannot be filled stops the build before anything is written
ROLE_DOC_TEXT = render_role_docs()
for _key, _text in ROLE_DOC_TEXT.items():
    check_links(_key, _text)
if doc_errors:
    print(f"FAILED: {len(doc_errors)} problem(s) in the role documents")
    for e in doc_errors:
        print("  -", e)
    sys.exit(1)
build_markdown()
build_input_mapping()
build_xlsx()
build_map()
build_area_pages()
build_ladder()
build_system_map()
build_one_pager()
build_role_docs(ROLE_DOC_TEXT)
build_release_notes()

print("All checks passed:")
for c in CHECKS:
    print("  -", c)
print(f"Input items: {len(input_map)}. Areas: {len(areas)}. Skills: {len(skills)}. Roles: {len(roles)}. Steps: {len(steps)}.")
print("Step sizes: " + ", ".join(f"step {s['n']} = {s['size']}" for s in steps))
marks = defaultdict(int)
for lp in loops:
    marks[lp["mark"]] += 1
print(f"Loops: {len(loops)} (" + ", ".join(f"{marks[m]} {m.lower()}" for m in MARK_RANK if marks[m]) + ").")
if PROFILE_DIR is None:
    print(f"Version {BUILD_VERSION}: the generic model, nothing laid over it.")
else:
    print(f"Version {BUILD_VERSION}: {ORG_NAME}, adjustment {MINOR} to generic version {MAJOR}.")
    print(f"{len(overridden)} value(s) changed:")
    for o in overridden:
        print("  -", o)
    if redundant:
        print(f"{len(redundant)} profile row(s) no longer adjust anything and can be deleted:")
        for r in redundant:
            print("  -", r)
print("Written to", REPO)
if not NO_PDF:
    for name, n in export_pdfs(["role-space-map", "role-ladder", "system-map", "area-pages",
                                ("one-page role comparison", REPO / "index.html", REPO / f"{ONE_PAGER}.pdf")]
                               + [(key, PRINT_SOURCE[key], REPO / f"{name}.pdf")
                                  for key, name in list(DOCS) + [(RELEASE_KEY, RELEASE_NAME)]]).items():
        print(f"  {name}.pdf: " + ("not created" if n is None else f"{n} page(s)"))
        if name in ONE_PAGE_VIEWS and n and n > 1:
            print(f"  WARNING: {name}.pdf is made to fit one page and has {n}. The fonts on this machine are wider "
                  f"than the layout allows for; lower the scale of that view in build.py.")

if PRINT_DIR is not None:
    shutil.rmtree(PRINT_DIR, ignore_errors=True)

# the links to generated files can only be checked once the build has written them, PDFs included
for _key, _text in ROLE_DOC_TEXT.items():
    check_links(_key, _text, generated=True)
# a relative link that reaches a PDF becomes a path on the machine that ran the build: dead for
# every reader, and it publishes a local folder name
# and a relative link in a generated markdown file has to lead to a file that exists
for _md in sorted(REPO.rglob("*.md")):
    for _m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", _md.read_text(encoding="utf-8")):
        _url = _m.group(1).partition("#")[0]
        if not _url or re.match(r"^[a-z]+:", _url) or (NO_PDF and _url.endswith(".pdf")):
            continue
        if not (_md.parent / _url.replace("%20", " ")).exists():
            doc_errors.append(f"{_md.relative_to(REPO).as_posix()}: the link {_m.group(1)} leads to a file that does not exist")
if not NO_PDF:
    for _pdf in sorted(REPO.rglob("*.pdf")):
        _local = len(re.findall(rb"/URI\s*\(file:", _pdf.read_bytes()))
        if _local:
            doc_errors.append(f"{_pdf.relative_to(REPO).as_posix()} holds {_local} link(s) to a file on this machine")
if doc_errors:
    print(f"FAILED: {len(doc_errors)} problem(s) with links in the generated files")
    for e in doc_errors:
        print("  -", e)
    sys.exit(1)

# Containment: nothing specific to an organisation may sit outside profiles/NAME and dist/NAME.
# tools/containment.py looks through the files git tracks or would add, what was just written
# included, and through the commit messages. It is the last step, so a build that passes is
# one that may be committed.
_guard = SOURCE_ROOT / "tools" / "containment.py"
if _guard.exists() and subprocess.run([sys.executable, str(_guard)]).returncode:
    sys.exit(1)
