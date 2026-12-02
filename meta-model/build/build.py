#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check the role meta-model data and generate every view.

Usage:
    python meta-model/build/build.py            check, generate views, export PDFs
    python meta-model/build/build.py --no-pdf   skip the PDF export

The data files in meta-model/data are the only source. Everything in
meta-model/views is generated and is overwritten on every run.
"""
import csv
import html
import math
import re
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

import networkx as nx
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
VIEWS = ROOT / "views"

KINDS = ("depth", "reach", "count")
KIND_COL = {"depth": "depth_scale", "reach": "reach_scale", "count": "count_scale"}
KIND_NAME = {"depth": "Depth", "reach": "Reach", "count": "Count", "emphasis": "Emphasis"}
EMPHASIS = ("occasional", "regular", "core")
PARTS = ("core", "supporting", "reach")
BASES = ("sourced", "board", "decided", "derived", "proposed")
DELAY_RANK = {"none": 0, "short": 1, "long": 2}
MINUS = "−"
WHITE = "#fff"
LEVER_GREEN = "#166534"

errors = []


def err(msg):
    errors.append(msg)


def read(name):
    path = DATA / name
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = []
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            if None in row:
                raise SystemExit(f"{name} line {line_no}: more fields than columns. Is a comma unquoted?")
            rows.append({k.strip(): (v or "").strip() for k, v in row.items()})
        return rows


def unique(rows, keys, name):
    seen = set()
    for r in rows:
        k = tuple(r[c] for c in keys)
        if k in seen:
            err(f"{name}: duplicate {' / '.join(k)}")
        seen.add(k)


# ----------------------------------------------------------------------------
# Load
# ----------------------------------------------------------------------------
model = {r["key"]: r["value"] for r in read("model.csv")}
families = sorted(read("families.csv"), key=lambda r: int(r["order"]))
dimensions = sorted(read("dimensions.csv"), key=lambda r: int(r["order"]))
skills = read("skills.csv")
scales = read("scales.csv")
scale_levels = read("scale_levels.csv")
dimension_levels = read("dimension_levels.csv")
roles = sorted(read("roles.csv"), key=lambda r: int(r["order"]))
role_levels = read("role_levels.csv")
skill_levels = read("skill_levels.csv")
board = sorted(read("board_ladder.csv"), key=lambda r: (int(r["step"]), int(r["order"])))
assertions = read("assertions.csv")
market = read("market.csv")
cld_vars = read("cld_variables.csv")
cld_links = read("cld_links.csv")
cld_names = read("cld_loop_names.csv")

FAM = {r["family_id"]: r for r in families}
DIM = {r["dim_id"]: r for r in dimensions}
SKILL = {r["skill_id"]: r for r in skills}
SCALE = {r["scale_id"]: r for r in scales}
ROLE = {r["role_id"]: r for r in roles}
ROLE_IDS = [r["role_id"] for r in roles]
VAR = {r["var_id"]: r for r in cld_vars}

SCALE_LABEL = {(r["scale_id"], int(r["level"])): r["label"] for r in scale_levels}
SCALE_DEF = {(r["scale_id"], int(r["level"])): r["definition"] for r in scale_levels}
SCALE_LEN = defaultdict(int)
for r in scale_levels:
    SCALE_LEN[r["scale_id"]] = max(SCALE_LEN[r["scale_id"]], int(r["level"]))

DIM_SCALE = {}
for d in dimensions:
    for kind in KINDS:
        if d[KIND_COL[kind]]:
            DIM_SCALE[(d["dim_id"], kind)] = d[KIND_COL[kind]]

DIM_LEVEL = {(r["dim_id"], r["scale_kind"], int(r["level"])): r for r in dimension_levels}
RL = {}
RL_ROW = {}
EMPH = {}
for r in role_levels:
    key = (r["role_id"], r["dim_id"], r["scale_kind"])
    RL[key] = int(r["level"])
    RL_ROW[key] = r
    if r["emphasis"]:
        EMPH[(r["role_id"], r["dim_id"])] = r["emphasis"]
SL = {(r["skill_id"], r["role_id"]): int(r["level"]) for r in skill_levels}
SL_ROW = {(r["skill_id"], r["role_id"]): r for r in skill_levels}


def dim_kinds(dim_id):
    return [k for k in KINDS if (dim_id, k) in DIM_SCALE]


def level_text(dim_id, kind, level):
    scale = DIM_SCALE[(dim_id, kind)]
    label = SCALE_LABEL.get((scale, level), "?")
    if kind == "depth":
        return f"{level} {label}"
    if kind == "reach":
        return f"R{level} {label}"
    return label


# ----------------------------------------------------------------------------
# Check 1: unique IDs and valid references
# ----------------------------------------------------------------------------
unique(families, ["family_id"], "families.csv")
unique(dimensions, ["dim_id"], "dimensions.csv")
unique(skills, ["skill_id"], "skills.csv")
unique(scales, ["scale_id"], "scales.csv")
unique(scale_levels, ["scale_id", "level"], "scale_levels.csv")
unique(dimension_levels, ["dim_id", "scale_kind", "level"], "dimension_levels.csv")
unique(roles, ["role_id"], "roles.csv")
unique(role_levels, ["role_id", "dim_id", "scale_kind"], "role_levels.csv")
unique(skill_levels, ["skill_id", "role_id"], "skill_levels.csv")
unique(assertions, ["assert_id"], "assertions.csv")
unique(cld_vars, ["var_id"], "cld_variables.csv")
unique(cld_links, ["from_id", "to_id"], "cld_links.csv")

for d in dimensions:
    if d["family_id"] not in FAM:
        err(f"dimensions.csv: {d['dim_id']} has unknown family {d['family_id']}")
    for kind in KINDS:
        s = d[KIND_COL[kind]]
        if s and s not in SCALE:
            err(f"dimensions.csv: {d['dim_id']} uses unknown scale {s}")
        elif s and SCALE[s]["kind"] != kind:
            err(f"dimensions.csv: {d['dim_id']} uses scale {s} as {kind}, but it is a {SCALE[s]['kind']} scale")
    if d["basis"] not in BASES:
        err(f"dimensions.csv: {d['dim_id']} has unknown basis {d['basis']}")
for s in skills:
    if s["dim_id"] not in DIM:
        err(f"skills.csv: {s['skill_id']} has unknown dimension {s['dim_id']}")
    if s["part"] not in PARTS:
        err(f"skills.csv: {s['skill_id']} has unknown part {s['part']}")
for r in dimension_levels:
    if (r["dim_id"], r["scale_kind"]) not in DIM_SCALE:
        err(f"dimension_levels.csv: {r['dim_id']} has no {r['scale_kind']} scale")
    if r["basis"] not in BASES:
        err(f"dimension_levels.csv: {r['dim_id']} {r['scale_kind']} {r['level']} has unknown basis {r['basis']}")
for r in role_levels:
    if r["role_id"] not in ROLE:
        err(f"role_levels.csv: unknown role {r['role_id']}")
    if (r["dim_id"], r["scale_kind"]) not in DIM_SCALE:
        err(f"role_levels.csv: {r['dim_id']} has no {r['scale_kind']} scale")
    if r["basis"] not in BASES:
        err(f"role_levels.csv: {r['role_id']} {r['dim_id']} has unknown basis {r['basis']}")
    if r["emphasis"] and r["emphasis"] not in EMPHASIS:
        err(f"role_levels.csv: {r['role_id']} {r['dim_id']} has unknown emphasis {r['emphasis']}")
for r in skill_levels:
    if r["skill_id"] not in SKILL:
        err(f"skill_levels.csv: unknown skill {r['skill_id']}")
    if r["role_id"] not in ROLE:
        err(f"skill_levels.csv: unknown role {r['role_id']}")
for r in market:
    if r["dim_id"] not in DIM:
        err(f"market.csv: unknown dimension {r['dim_id']}")
for v in cld_vars:
    if v["dim_id"] and v["dim_id"] not in DIM:
        err(f"cld_variables.csv: {v['var_id']} points to unknown dimension {v['dim_id']}")
for l in cld_links:
    for end in ("from_id", "to_id"):
        if l[end] not in VAR:
            err(f"cld_links.csv: unknown variable {l[end]}")
    if l["sign"] not in ("+", "-"):
        err(f"cld_links.csv: {l['from_id']}>{l['to_id']} has sign {l['sign']!r}")
    if l["delay"] not in DELAY_RANK:
        err(f"cld_links.csv: {l['from_id']}>{l['to_id']} has unknown delay {l['delay']}")
    if l["basis"] not in BASES:
        err(f"cld_links.csv: {l['from_id']}>{l['to_id']} has unknown basis {l['basis']}")
    try:
        if not 0 < float(l["low"]) <= float(l["high"]):
            err(f"cld_links.csv: {l['from_id']}>{l['to_id']} needs 0 < low <= high")
    except ValueError:
        err(f"cld_links.csv: {l['from_id']}>{l['to_id']} has a strength that is not a number")

# ----------------------------------------------------------------------------
# Check 2: every dimension has a scale, every level a description, every role a level
# ----------------------------------------------------------------------------
for d in dimensions:
    kinds = dim_kinds(d["dim_id"])
    if not kinds:
        err(f"{d['dim_id']}: no scale")
    for kind in kinds:
        scale = DIM_SCALE[(d["dim_id"], kind)]
        for level in range(1, SCALE_LEN[scale] + 1):
            row = DIM_LEVEL.get((d["dim_id"], kind, level))
            if not row or not row["description"]:
                err(f"{d['dim_id']}: no description for {kind} level {level}")
            elif not row["evidence"]:
                err(f"{d['dim_id']}: no evidence examples for {kind} level {level}")
        for rid in ROLE_IDS:
            lvl = RL.get((rid, d["dim_id"], kind))
            if lvl is None:
                err(f"{d['dim_id']}: role {rid} has no {kind} level")
            elif not 1 <= lvl <= SCALE_LEN[scale]:
                err(f"{d['dim_id']}: role {rid} {kind} level {lvl} is outside the scale")
    if "depth" in kinds:
        for rid in ROLE_IDS:
            if (rid, d["dim_id"]) not in EMPH:
                err(f"{d['dim_id']}: role {rid} has no emphasis")

# ----------------------------------------------------------------------------
# Check 3: no level falls from left to right
# ----------------------------------------------------------------------------
for d in dimensions:
    for kind in dim_kinds(d["dim_id"]):
        for a, b in zip(ROLE_IDS, ROLE_IDS[1:]):
            la, lb = RL.get((a, d["dim_id"], kind)), RL.get((b, d["dim_id"], kind))
            if la is not None and lb is not None and lb < la:
                err(f"{d['dim_id']} {kind}: level falls from {a} ({la}) to {b} ({lb})")
for s in skills:
    if s["part"] == "reach":
        continue
    for a, b in zip(ROLE_IDS, ROLE_IDS[1:]):
        la, lb = SL.get((s["skill_id"], a)), SL.get((s["skill_id"], b))
        if la is None or lb is None:
            err(f"{s['skill_id']}: no level for {a if la is None else b}")
        elif lb < la:
            err(f"{s['skill_id']}: level falls from {a} ({la}) to {b} ({lb})")

# ----------------------------------------------------------------------------
# Check 4: roll-up by the threshold rule
# ----------------------------------------------------------------------------
ROLLUP = {}
for d in dimensions:
    did = d["dim_id"]
    if "depth" not in dim_kinds(did):
        continue
    core = [s["skill_id"] for s in skills if s["dim_id"] == did and s["part"] == "core"]
    supp = [s["skill_id"] for s in skills if s["dim_id"] == did and s["part"] == "supporting"]
    if not core:
        err(f"{did}: no core skill, so the roll-up rule cannot be applied")
        continue
    top = SCALE_LEN[DIM_SCALE[(did, "depth")]]
    for rid in ROLE_IDS:
        best = 0
        for level in range(1, top + 1):
            if all(SL.get((s, rid), 0) >= level for s in core) and all(SL.get((s, rid), 0) >= level - 1 for s in supp):
                best = level
        ROLLUP[(rid, did)] = best
        stated = RL.get((rid, did, "depth"))
        if stated is not None and stated != best:
            err(f"{did}: role {rid} is stated at depth {stated} but its skills roll up to {best}")

# ----------------------------------------------------------------------------
# Steps
# ----------------------------------------------------------------------------
steps = []
for n, (a, b) in enumerate(zip(ROLE_IDS, ROLE_IDS[1:]), start=1):
    changes = []
    for d in dimensions:
        did = d["dim_id"]
        for kind in dim_kinds(did):
            la, lb = RL.get((a, did, kind)), RL.get((b, did, kind))
            if la is None or lb is None or lb <= la:
                continue
            row = RL_ROW[(b, did, kind)]
            changes.append({"dim": did, "kind": kind, "old": la, "new": lb, "delta": lb - la,
                            "basis": row["basis"], "note": row["note"]})
        ea, eb = EMPH.get((a, did)), EMPH.get((b, did))
        if ea and eb and ea != eb:
            changes.append({"dim": did, "kind": "emphasis", "old": ea, "new": eb, "delta": 0,
                            "basis": RL_ROW[(b, did, "depth")]["basis"], "note": ""})
    steps.append({"n": n, "from": a, "to": b, "changes": changes})

# ----------------------------------------------------------------------------
# Check 5: reconciliation with the workshop board
# ----------------------------------------------------------------------------
BOARD_MAP = defaultdict(set)   # step -> {(dim, kind)}
for r in board:
    n = int(r["step"])
    if r["status"] not in ("mapped", "outside pilot"):
        err(f"board_ladder.csv: '{r['item']}' has unknown status {r['status']}")
    if r["status"] == "mapped" and not r["maps_to"]:
        err(f"board_ladder.csv: '{r['item']}' is marked mapped but maps to nothing")
    if r["status"] == "outside pilot" and not r["note"]:
        err(f"board_ladder.csv: '{r['item']}' is outside the pilot but does not say where it belongs")
    for part in filter(None, r["maps_to"].split(";")):
        did, _, kind = part.partition(":")
        if (did, kind) not in DIM_SCALE:
            err(f"board_ladder.csv: '{r['item']}' maps to unknown {part}")
            continue
        step = next((s for s in steps if s["n"] == n), None)
        if not step or not any(c["dim"] == did and c["kind"] == kind for c in step["changes"]):
            err(f"board_ladder.csv: '{r['item']}' maps to {part}, which does not change in step {n}")
        BOARD_MAP[n].add((did, kind))
for s in steps:
    for c in s["changes"]:
        c["on_board"] = c["kind"] != "emphasis" and (c["dim"], c["kind"]) in BOARD_MAP[s["n"]]

# ----------------------------------------------------------------------------
# Check 6: decisions written as assertions
# ----------------------------------------------------------------------------
ASSERT_RESULT = {}
for a in assertions:
    if a["scale_kind"] == "emphasis":
        actual = EMPH.get((a["role_id"], a["dim_id"]))
        ok = actual == a["value"]
        shown = actual
    else:
        actual = RL.get((a["role_id"], a["dim_id"], a["scale_kind"]))
        try:
            want = int(a["value"])
        except ValueError:
            err(f"assertions.csv: {a['assert_id']} has a value that is not a number")
            continue
        ok = actual is not None and {"eq": actual == want, "le": actual <= want, "ge": actual >= want}.get(a["op"], False)
        shown = level_text(a["dim_id"], a["scale_kind"], actual) if actual is not None else "missing"
    ASSERT_RESULT[a["assert_id"]] = (ok, shown)
    if not ok:
        err(f"Decision {a['assert_id']} is contradicted: {a['description']} (the model has {shown})")

# ----------------------------------------------------------------------------
# Balance
# ----------------------------------------------------------------------------
for s in steps:
    by_kind = defaultdict(int)
    by_family = defaultdict(int)
    for c in s["changes"]:
        by_kind[c["kind"]] += c["delta"]
        by_family[DIM[c["dim"]]["family_id"]] += c["delta"]
    s["by_kind"], s["by_family"] = dict(by_kind), dict(by_family)
    s["size"] = sum(c["delta"] for c in s["changes"])
largest = max((s["size"] for s in steps), default=0)
for s in steps:
    s["light"] = largest > 0 and s["size"] < largest / 2

CAP_DIMS = [d["dim_id"] for d in dimensions if "depth" in dim_kinds(d["dim_id"])]
LOAD_ASSESSED = len(CAP_DIMS) >= 9
role_load = {}
for rid in ROLE_IDS:
    core_n = sum(1 for d in CAP_DIMS if EMPH.get((rid, d)) == "core")
    top_n = sum(1 for d in CAP_DIMS if RL.get((rid, d, "depth")) == SCALE_LEN[DIM_SCALE[(d, "depth")]])
    role_load[rid] = {"core": core_n, "top": top_n,
                      "flag": LOAD_ASSESSED and top_n > len(CAP_DIMS) / 3}

# ----------------------------------------------------------------------------
# Causal loop diagram: loops, gains, leverage
# ----------------------------------------------------------------------------
LINK = {(l["from_id"], l["to_id"]): l for l in cld_links}
G = nx.DiGraph()
G.add_nodes_from(VAR)
G.add_edges_from(LINK)


def canonical(nodes):
    i = nodes.index(min(nodes))
    return ">".join(nodes[i:] + nodes[:i])


NAMED = {}
for r in cld_names:
    NAMED[canonical(r["path"].split(">"))] = r

loops = []
for cyc in nx.simple_cycles(G):
    edges = [(cyc[i], cyc[(i + 1) % len(cyc)]) for i in range(len(cyc))]
    minus = sum(1 for e in edges if LINK[e]["sign"] == "-")
    low = math.prod(float(LINK[e]["low"]) for e in edges)
    high = math.prod(float(LINK[e]["high"]) for e in edges)
    delay = max((LINK[e]["delay"] for e in edges), key=lambda x: DELAY_RANK[x])
    mark = "Above 1" if low > 1 else ("Possibly above 1" if high > 1 else "Below 1")
    sig = canonical(list(cyc))
    # start the printed path at the named loop's own starting point when there is one
    start = NAMED[sig]["path"].split(">")[0] if sig in NAMED else min(cyc)
    i = cyc.index(start)
    ordered = cyc[i:] + cyc[:i]
    loops.append({"nodes": ordered, "edges": edges, "kind": "R" if minus % 2 == 0 else "B",
                  "low": low, "high": high, "delay": delay, "mark": mark, "sig": sig,
                  "name": NAMED[sig]["name"] if sig in NAMED else "",
                  "story": NAMED[sig]["story"] if sig in NAMED else "",
                  "all_sourced": all(LINK[e]["basis"] == "sourced" for e in edges)})
for sig, r in NAMED.items():
    if not any(lp["sig"] == sig for lp in loops):
        err(f"cld_loop_names.csv: '{r['name']}' is not a loop in the link table")
for kind in ("R", "B"):
    group = sorted((lp for lp in loops if lp["kind"] == kind), key=lambda lp: (-lp["high"], -lp["low"], lp["sig"]))
    for i, lp in enumerate(group, start=1):
        lp["id"] = f"{kind}{i}"
loops.sort(key=lambda lp: (lp["kind"] != "R", int(lp["id"][1:])))

leverage = []
for v in cld_vars:
    r_loops = [lp for lp in loops if lp["kind"] == "R" and v["var_id"] in lp["nodes"]]
    leverage.append({"var": v["var_id"], "name": v["name"], "actionable": v["actionable"] == "yes",
                     "r_count": len(r_loops), "score": sum(lp["high"] for lp in r_loops)})
leverage.sort(key=lambda x: (-x["score"], x["name"]))
LEVERAGE_TOP = [x for x in leverage if x["actionable"] and x["r_count"] > 0][:4]

# ----------------------------------------------------------------------------
# Stop here if anything failed
# ----------------------------------------------------------------------------
CHECKS = [
    "Every ID is unique and every reference points to something that exists",
    "Every dimension has a scale, every level has a description with evidence examples, and every role has a level",
    "No level falls from left to right",
    "Each capability dimension's depth agrees with its skills under the roll-up rule",
    "Every board item is mapped to a change in the model or marked as outside the pilot",
    "Every decision check holds",
    "Every named loop exists in the link table",
]
if errors:
    print(f"FAILED: {len(errors)} problem(s)")
    for e in errors:
        print("  -", e)
    sys.exit(1)

VIEWS.mkdir(exist_ok=True)
VERSION = f"Version {model.get('version', '?')} ({model.get('status', '')}), {model.get('date', '')}"
GENERATED = "Generated by `meta-model/build/build.py` from the data files. Do not edit by hand."


def change_text(c):
    name = DIM[c["dim"]]["name"]
    if c["kind"] == "emphasis":
        return f"{name}: emphasis {c['old']} \u2192 {c['new']}"
    return f"{name}, {c['kind']}: {level_text(c['dim'], c['kind'], c['old'])} \u2192 {level_text(c['dim'], c['kind'], c['new'])}"


def loop_path(lp):
    parts = []
    for a, b in zip(lp["nodes"], lp["nodes"][1:] + lp["nodes"][:1]):
        parts.append(f"{VAR[a]['name']} ({LINK[(a, b)]['sign']})")
    return " \u2192 ".join(parts) + f" \u2192 {VAR[lp['nodes'][0]]['name']}"


def gain_text(lp):
    return f"{lp['low']:.2f} to {lp['high']:.2f}"


# ----------------------------------------------------------------------------
# View 1: markdown
# ----------------------------------------------------------------------------
def md_cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(md_cell(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def build_markdown():
    L = []
    add = L.append
    add("# Role meta-model: pilot\n")
    add(f"{VERSION}. {GENERATED}\n")
    add(f"The pilot covers {model.get('scope', '').lower()}. It applies every stage of the "
        "[methodology](../Methodology.md) to test the method before the full model is built.\n")

    add("## 1. Families and dimensions\n")
    add(md_table(["Family", "Question it answers", "Kind of scale"],
                 [[f["name"], f["question"], f["scale_kinds"]] for f in families]) + "\n")
    add(md_table(["Dimension", "Family", "Definition", "Scales", "Basis"],
                 [[d["name"], FAM[d["family_id"]]["name"], d["definition"],
                   ", ".join(dim_kinds(d["dim_id"])), d["basis"]] for d in dimensions]) + "\n")

    add("## 2. Scales\n")
    for s in scales:
        add(f"### {s['name']} ({s['kind']} scale)\n")
        add(f"Measures: {s['measures'].lower()}.\n")
        rows = [[lvl, SCALE_LABEL[(s["scale_id"], lvl)], SCALE_DEF[(s["scale_id"], lvl)]]
                for lvl in range(1, SCALE_LEN[s["scale_id"]] + 1)]
        add(md_table(["Level", "Name", "Meaning"], rows) + "\n")

    add("## 3. Level descriptions\n")
    for d in dimensions:
        add(f"### {d['name']}\n")
        add(d["definition"] + "\n")
        for kind in dim_kinds(d["dim_id"]):
            scale = DIM_SCALE[(d["dim_id"], kind)]
            title = KIND_NAME[kind]
            if kind == "reach" and d["reach_meaning"]:
                title += ": " + d["reach_meaning"][0].lower() + d["reach_meaning"][1:].rstrip(".")
            add(f"**{title}**\n")
            rows = []
            for lvl in range(1, SCALE_LEN[scale] + 1):
                r = DIM_LEVEL[(d["dim_id"], kind, lvl)]
                basis = r["basis"] + (f": {r['source']}" if r["source"] else "")
                rows.append([level_text(d["dim_id"], kind, lvl), r["description"], r["evidence"], basis])
            add(md_table(["Level", "What it looks like", "Examples of evidence", "Basis"], rows) + "\n")

    add("## 4. Skills and roll-up\n")
    add("A dimension is at depth level L when every core skill is at L or above and every supporting "
        "skill is at L minus 1 or above. Skills marked as reach evidence are not rated for depth: "
        "they are the dimension applied at a larger reach.\n")
    for did in CAP_DIMS:
        add(f"### {DIM[did]['name']}\n")
        rows = []
        for s in [s for s in skills if s["dim_id"] == did]:
            if s["part"] == "reach":
                rows.append([s["skill_id"], s["name"], "reach evidence"] +
                            [f"shows R{s['reach_level']} and above"] + [""] * (len(ROLE_IDS) - 1))
            else:
                rows.append([s["skill_id"], s["name"], s["part"]] + [SL[(s["skill_id"], r)] for r in ROLE_IDS])
        rows.append(["", "**Rolled-up depth**", ""] + [f"**{ROLLUP[(r, did)]}**" for r in ROLE_IDS])
        add(md_table(["ID", "Skill", "Part"] + [ROLE[r]["name"] for r in ROLE_IDS], rows) + "\n")

    add("## 5. Role profiles\n")
    add("A profile states the minimum needed to hold the role.\n")
    rows = []
    for d in dimensions:
        for kind in dim_kinds(d["dim_id"]):
            rows.append([d["name"], KIND_NAME[kind]] + [level_text(d["dim_id"], kind, RL[(r, d["dim_id"], kind)]) for r in ROLE_IDS])
        if d["dim_id"] in CAP_DIMS:
            rows.append([d["name"], "Emphasis"] + [EMPH[(r, d["dim_id"])] for r in ROLE_IDS])
    add(md_table(["Dimension", "Scale"] + [ROLE[r]["name"] for r in ROLE_IDS], rows) + "\n")
    add("Basis of each value:\n")
    rows = [[ROLE[r["role_id"]]["name"], DIM[r["dim_id"]]["name"], KIND_NAME[r["scale_kind"]],
             level_text(r["dim_id"], r["scale_kind"], int(r["level"])), r["basis"], r["note"]] for r in role_levels]
    add(md_table(["Role", "Dimension", "Scale", "Level", "Basis", "Note"], rows) + "\n")

    add("## 6. Steps\n")
    add("```")
    for s in steps:
        add(f"{ROLE[s['from']]['name']} + step {s['n']} = {ROLE[s['to']]['name']}")
    add("```\n")
    for s in steps:
        add(f"### Step {s['n']}: {ROLE[s['from']]['name']} to {ROLE[s['to']]['name']}\n")
        rows = [[DIM[c["dim"]]["name"], KIND_NAME[c["kind"]],
                 c["old"] if c["kind"] == "emphasis" else level_text(c["dim"], c["kind"], c["old"]),
                 c["new"] if c["kind"] == "emphasis" else level_text(c["dim"], c["kind"], c["new"]),
                 f"+{c['delta']}" if c["delta"] else "", c["basis"]] for c in s["changes"]]
        add(md_table(["Dimension", "What changes", "From", "To", "Levels", "Basis"], rows) + "\n")

    add("## 7. Reconciliation with the workshop board\n")
    add("Every item on the board is matched to a change in the model or placed in a dimension outside the pilot. "
        "Every change in the model that the board does not mention is listed.\n")
    for s in steps:
        add(f"### Step {s['n']}\n")
        rows = []
        for r in [r for r in board if int(r["step"]) == s["n"]]:
            if r["status"] == "mapped":
                target = "; ".join(f"{DIM[p.split(':')[0]]['name']} ({p.split(':')[1]})" for p in r["maps_to"].split(";"))
                rows.append([r["item"], "Matched", target + (f". {r['note']}" if r["note"] else "")])
            else:
                rows.append([r["item"], "Outside the pilot", r["note"]])
        add(md_table(["On the board", "Status", "In the model"], rows) + "\n")
        extra = [c for c in s["changes"] if c["kind"] != "emphasis" and not c["on_board"]]
        if extra:
            add("Changes in the model that the board does not mention:\n")
            add(md_table(["Change", "Basis", "Reason"], [[change_text(c), c["basis"], c["note"]] for c in extra]) + "\n")
        else:
            add("The model has no change in this step that the board does not mention.\n")

    add("## 8. Decision checks\n")
    add(md_table(["Decision", "Source", "The model has", "Result"],
                 [[a["description"], a["source"], ASSERT_RESULT[a["assert_id"]][1], "Holds"] for a in assertions]) + "\n")

    add("## 9. Balance\n")
    add("The size of a step is the sum of its level increases. With three dimensions these figures only "
        "show how the measure works; they say little about the real ladder.\n")
    rows = [[f"Step {s['n']}: to {ROLE[s['to']]['name']}", s["by_kind"].get("depth", 0), s["by_kind"].get("reach", 0),
             s["by_kind"].get("count", 0), s["size"], "Light: less than half the largest step" if s["light"] else ""] for s in steps]
    add(md_table(["Step", "Depth", "Reach", "Count", "Total", "Flag"], rows) + "\n")
    rows = [[ROLE[r]["name"], role_load[r]["core"], role_load[r]["top"],
             ("Flag" if role_load[r]["flag"] else "") if LOAD_ASSESSED else "Not assessed in the pilot"] for r in ROLE_IDS]
    add(md_table(["Role", "Capability dimensions with core emphasis", "Capability dimensions at depth 5", "Load flag"], rows) + "\n")

    add("## 10. Job market\n")
    add(md_table(["Dimension", "Asked for", "Paid for", "Evidence", "Limits"],
                 [[DIM[r["dim_id"]]["name"], r["asked_for"], r["paid_for"], r["evidence"], r["limits"]] for r in market]) + "\n")

    add("## 11. Causal loop diagram\n")
    add("The diagram is in [causal-loop-diagram.html](causal-loop-diagram.html). Link strengths are estimates, "
        "not measurements, so every gain is a range.\n")
    add("### Variables\n")
    add(md_table(["Variable", "Kind", "Definition", "Can be acted on"],
                 [[v["name"], v["kind"], v["definition"], v["actionable"]] for v in cld_vars]) + "\n")
    add("### Links\n")
    add(md_table(["From", "To", "Sign", "Strength", "Delay", "Basis", "Reason"],
                 [[VAR[l["from_id"]]["name"], VAR[l["to_id"]]["name"], l["sign"], f"{l['low']} to {l['high']}",
                   l["delay"], l["basis"], l["note"]] for l in cld_links]) + "\n")
    add("### Loops\n")
    add(f"The link table contains {len(loops)} loops: {sum(1 for lp in loops if lp['kind'] == 'R')} reinforcing (R) "
        f"and {sum(1 for lp in loops if lp['kind'] == 'B')} balancing (B).\n")
    add(md_table(["Loop", "Name", "Gain", "Mark", "Longest delay", "Path"],
                 [[lp["id"], lp["name"], gain_text(lp), lp["mark"], lp["delay"], loop_path(lp)] for lp in loops]) + "\n")
    named = [lp for lp in loops if lp["name"]]
    if named:
        add("What the named loops say:\n")
        for lp in named:
            add(f"- **{lp['id']} {lp['name']}.** {lp['story']}")
        add("")
    add("### Leverage points\n")
    add("Variables ranked by the reinforcing loops they sit on. The score is the sum of the high-end gains of those loops.\n")
    add(md_table(["Variable", "Reinforcing loops", "Score", "Can be acted on"],
                 [[x["name"], x["r_count"], f"{x['score']:.2f}", "yes" if x["actionable"] else "no"] for x in leverage]) + "\n")

    add("## 12. Checks run\n")
    for c in CHECKS:
        add(f"- {c}: passed")
    add("")
    (VIEWS / "Meta-model pilot.md").write_text("\n".join(L), encoding="utf-8")


# ----------------------------------------------------------------------------
# View 2: spreadsheet
# ----------------------------------------------------------------------------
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
        return ws

    wb.remove(wb.active)
    sheet("Read me", ["Item", "Value"], [
        ["Model", model.get("name", "")], ["Version", VERSION], ["Scope", model.get("scope", "")],
        ["How to change it", "This workbook is generated. Edit the CSV files in meta-model/data and run meta-model/build/build.py."],
        ["Method", "See meta-model/Methodology.md"]], {1: 20, 2: 100})
    sheet("Dimensions", ["ID", "Family", "Dimension", "Definition", "Scales", "What reach means", "Basis"],
          [[d["dim_id"], FAM[d["family_id"]]["name"], d["name"], d["definition"], ", ".join(dim_kinds(d["dim_id"])),
            d["reach_meaning"], d["basis"]] for d in dimensions])
    sheet("Scales", ["Scale", "Kind", "Level", "Name", "Meaning"],
          [[SCALE[r["scale_id"]]["name"], SCALE[r["scale_id"]]["kind"], int(r["level"]), r["label"], r["definition"]] for r in scale_levels])
    sheet("Level descriptions", ["Dimension", "Scale", "Level", "Level name", "What it looks like", "Examples of evidence", "Basis", "Source"],
          [[DIM[r["dim_id"]]["name"], KIND_NAME[r["scale_kind"]], int(r["level"]),
            level_text(r["dim_id"], r["scale_kind"], int(r["level"])), r["description"], r["evidence"], r["basis"], r["source"]]
           for r in dimension_levels])
    rows = []
    for s in skills:
        if s["part"] == "reach":
            rows.append([s["skill_id"], DIM[s["dim_id"]]["name"], s["name"], "reach evidence"] + [""] * len(ROLE_IDS) + [s["note"]])
        else:
            rows.append([s["skill_id"], DIM[s["dim_id"]]["name"], s["name"], s["part"]] + [SL[(s["skill_id"], r)] for r in ROLE_IDS] + [s["note"]])
    sheet("Skills", ["ID", "Dimension", "Skill", "Part"] + [ROLE[r]["name"] for r in ROLE_IDS] + ["Note"], rows)
    rows = []
    for d in dimensions:
        for kind in dim_kinds(d["dim_id"]):
            rows.append([FAM[d["family_id"]]["name"], d["name"], KIND_NAME[kind]] + [RL[(r, d["dim_id"], kind)] for r in ROLE_IDS] +
                        [level_text(d["dim_id"], kind, RL[(r, d["dim_id"], kind)]) for r in ROLE_IDS])
        if d["dim_id"] in CAP_DIMS:
            rows.append([FAM[d["family_id"]]["name"], d["name"], "Emphasis"] + [""] * len(ROLE_IDS) + [EMPH[(r, d["dim_id"])] for r in ROLE_IDS])
    sheet("Role profiles", ["Family", "Dimension", "Scale"] + [f"{r} level" for r in ROLE_IDS] + [ROLE[r]["name"] for r in ROLE_IDS], rows)
    sheet("Profile basis", ["Role", "Dimension", "Scale", "Level", "Emphasis", "Basis", "Note"],
          [[ROLE[r["role_id"]]["name"], DIM[r["dim_id"]]["name"], KIND_NAME[r["scale_kind"]],
            level_text(r["dim_id"], r["scale_kind"], int(r["level"])), r["emphasis"], r["basis"], r["note"]] for r in role_levels])
    rows = []
    for s in steps:
        for c in s["changes"]:
            emph = c["kind"] == "emphasis"
            rows.append([s["n"], ROLE[s["from"]]["name"], ROLE[s["to"]]["name"], DIM[c["dim"]]["name"], KIND_NAME[c["kind"]],
                         c["old"] if emph else level_text(c["dim"], c["kind"], c["old"]),
                         c["new"] if emph else level_text(c["dim"], c["kind"], c["new"]),
                         c["delta"], "" if emph else ("yes" if c["on_board"] else "no"), c["basis"], c["note"]])
    sheet("Steps", ["Step", "From role", "To role", "Dimension", "What changes", "From", "To", "Levels", "On the board", "Basis", "Note"], rows)
    sheet("Board", ["Step", "On the board", "Status", "Maps to", "Note"],
          [[int(r["step"]), r["item"], "Matched" if r["status"] == "mapped" else "Outside the pilot", r["maps_to"], r["note"]] for r in board])
    sheet("Decisions", ["ID", "Decision", "Source", "The model has", "Result"],
          [[a["assert_id"], a["description"], a["source"], ASSERT_RESULT[a["assert_id"]][1], "Holds"] for a in assertions])
    sheet("Balance", ["Step", "Depth", "Reach", "Count", "Total", "Flag"],
          [[f"Step {s['n']}: to {ROLE[s['to']]['name']}", s["by_kind"].get("depth", 0), s["by_kind"].get("reach", 0),
            s["by_kind"].get("count", 0), s["size"], "Light" if s["light"] else ""] for s in steps])
    sheet("Market", ["Dimension", "Asked for", "Paid for", "Evidence", "Limits"],
          [[DIM[r["dim_id"]]["name"], r["asked_for"], r["paid_for"], r["evidence"], r["limits"]] for r in market])
    sheet("CLD variables", ["ID", "Variable", "Kind", "Definition", "Can be acted on"],
          [[v["var_id"], v["name"], v["kind"], v["definition"], v["actionable"]] for v in cld_vars])
    sheet("CLD links", ["From", "To", "Sign", "Strength low", "Strength high", "Delay", "Basis", "Reason"],
          [[VAR[l["from_id"]]["name"], VAR[l["to_id"]]["name"], l["sign"], float(l["low"]), float(l["high"]), l["delay"], l["basis"], l["note"]]
           for l in cld_links])
    sheet("CLD loops", ["Loop", "Name", "Type", "Gain low", "Gain high", "Mark", "Longest delay", "Path", "Story"],
          [[lp["id"], lp["name"], "Reinforcing" if lp["kind"] == "R" else "Balancing", round(lp["low"], 3), round(lp["high"], 3),
            lp["mark"], lp["delay"], loop_path(lp), lp["story"]] for lp in loops])
    sheet("Leverage", ["Variable", "Reinforcing loops", "Score", "Can be acted on"],
          [[x["name"], x["r_count"], round(x["score"], 2), "yes" if x["actionable"] else "no"] for x in leverage])
    wb.save(VIEWS / "meta-model.xlsx")


# ----------------------------------------------------------------------------
# Views 3 to 5: HTML pages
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
.chip { display: inline-block; border-radius: 1mm; padding: 0 1.2mm; font-size: 7pt; font-weight: 600; line-height: 1.5; }
.chip.up { background: #166534; color: #fff; }
.chip.em { background: #e5e7eb; color: #374151; font-weight: 500; }
.chip.warn { background: #fde68a; color: #78350f; }
.chip.ok { background: #dcfce7; color: #14532d; }
.chip.off { background: #f1f5f9; color: #64748b; font-weight: 500; }
"""


def page(title, sub, legend, body, foot, zoom, extra_css=""):
    css = BASE_CSS.replace("ZOOM", str(zoom)) + extra_css
    return (f"<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{E(title)}</title><style>{css}</style></head><body><div class=\"page\">"
            f"<header><div><h1>{E(title)}</h1><div class=\"sub\">{E(sub)}</div></div><div class=\"legend\">{legend}</div></header>"
            f"{body}<footer><span>{E(VERSION)}. Generated from the data files in meta-model/data.</span><span>{E(foot)}</span></footer>"
            f"</div></body></html>\n")


def build_map():
    css = """
.map th.role { color: #fff; font-size: 9.6pt; padding: 1.6mm 2mm; border-left: 1mm solid #fff; }
.map th.role small { display: block; font-weight: 400; font-size: 7.2pt; opacity: .95; }
.map td { border-top: .3mm solid #d5d9df; }
.map td.dim { width: 15%; background: #f5f6f8; }
.map td.dim b { display: block; font-size: 9.4pt; }
.map td.dim .fam { font-size: 6.8pt; text-transform: uppercase; letter-spacing: .04em; color: #5b6470; }
.map td.kind { width: 6%; font-weight: 600; color: #374151; }
.map td.cell { width: 19.75%; border-left: 1mm solid #fff; }
.bar { display: flex; gap: .7mm; margin-bottom: 1mm; }
.bar i { height: 2.6mm; flex: 1; border-radius: .6mm; background: #e5e7eb; }
.lvl { font-weight: 700; font-size: 8.6pt; }
.desc { color: #374151; font-size: 7.5pt; margin-top: .6mm; }
.below { display: grid; grid-template-columns: 1.15fr 1fr 1.5fr; gap: 5mm; margin-top: 3.5mm; }
.below table td, .below table th { border-top: .25mm solid #d5d9df; padding: .8mm 1.2mm; font-size: 7.6pt; }
.below th { font-size: 7.2pt; color: #5b6470; font-weight: 600; }
.below p { margin: 0 0 1mm; font-size: 7.6pt; }
"""
    legend = ('<span><i class="chip up">+2</i>Levels gained over the role before</span>'
              '<span><i class="chip em">core</i>How much of the role the capability takes</span>')
    h = ['<table class="map"><thead><tr><th></th><th></th>']
    for rid in ROLE_IDS:
        h.append(f'<th class="role" style="background:{ROLE[rid]["colour"]}">{E(ROLE[rid]["name"])}<small>{E(ROLE[rid]["summary"])}</small></th>')
    h.append("</tr></thead><tbody>")
    for d in dimensions:
        did = d["dim_id"]
        kinds = dim_kinds(did)
        for i, kind in enumerate(kinds):
            scale = DIM_SCALE[(did, kind)]
            h.append("<tr>")
            if i == 0:
                h.append(f'<td class="dim" rowspan="{len(kinds)}"><span class="fam">{E(FAM[d["family_id"]]["name"])}</span>'
                         f'<b>{E(d["name"])}</b><span class="muted">{E(d["definition"])}</span></td>')
            h.append(f'<td class="kind">{KIND_NAME[kind]}</td>')
            prev = None
            for rid in ROLE_IDS:
                lvl = RL[(rid, did, kind)]
                colour = ROLE[rid]["colour"]
                segs = "".join(f'<i style="background:{colour}"></i>' if n <= lvl else "<i></i>" for n in range(1, SCALE_LEN[scale] + 1))
                chips = ""
                if prev is not None and lvl > prev:
                    chips += f' <span class="chip up">+{lvl - prev}</span>'
                if kind == "depth":
                    chips += f' <span class="chip em">{E(EMPH[(rid, did)])}</span>'
                desc = DIM_LEVEL[(did, kind, lvl)]["description"]
                h.append(f'<td class="cell"><div class="bar">{segs}</div><span class="lvl">{E(level_text(did, kind, lvl))}</span>{chips}'
                         f'<div class="desc">{E(desc)}</div></td>')
                prev = lvl
            h.append("</tr>")
    h.append("</tbody></table>")

    h.append('<div class="below"><div><h2>Size of each step</h2><table><tr><th>Step</th><th>Depth</th><th>Reach</th><th>Count</th><th>Total</th><th></th></tr>')
    for s in steps:
        flag = '<span class="chip warn">light</span>' if s["light"] else ""
        h.append(f'<tr><td>Step {s["n"]}: to {E(ROLE[s["to"]]["name"])}</td><td>{s["by_kind"].get("depth", 0)}</td>'
                 f'<td>{s["by_kind"].get("reach", 0)}</td><td>{s["by_kind"].get("count", 0)}</td><td><b>{s["size"]}</b></td><td>{flag}</td></tr>')
    h.append('</table><p class="muted" style="margin-top:1mm">Sum of level increases. A step under half the largest is flagged as light.</p></div>')

    h.append('<div><h2>What the job market asks for</h2><table><tr><th>Dimension</th><th>Asked for</th><th>Paid for</th></tr>')
    for r in market:
        h.append(f'<tr><td>{E(DIM[r["dim_id"]]["name"])}</td><td>{E(r["asked_for"])}</td><td>{E(r["paid_for"])}</td></tr>')
    h.append('</table><p class="muted" style="margin-top:1mm">From tens of UK job adverts per title. Indications only.</p></div>')

    h.append('<div><h2>How to read the map</h2>'
             '<p>Each row is one scale of one dimension. Depth says how well; reach says for how large a situation. '
             'The two are kept apart, so a role can deepen without widening, or widen without deepening.</p>'
             '<p>Each cell shows the minimum a role needs. No level falls from left to right: a role is the role before it plus a step.</p>'
             f'<p class="muted">The pilot covers {len(dimensions)} of about 25 dimensions, so the map shows the method, not yet the full roles.</p></div></div>')

    out = page("Role-to-space map", "Which parts of the space each role covers, and where it grows from one role to the next.",
               legend, "".join(h), "Pilot", 0.9, css)
    (VIEWS / "role-space-map.html").write_text(out, encoding="utf-8")


def build_ladder():
    css = """
.ladder { display: grid; grid-template-columns: 1fr 1.32fr 1fr 1.32fr 1fr 1.32fr 1fr; gap: 2mm; align-items: stretch; }
.role { border-radius: 1.6mm; color: #fff; padding: 2.2mm 2.4mm; }
.role h2 { font-size: 10.4pt; color: #fff; margin-bottom: .6mm; }
.role .sum { font-size: 7.4pt; opacity: .95; margin-bottom: 2mm; }
.role dl { margin: 0; background: rgba(255,255,255,.14); border-radius: 1.2mm; padding: 1.4mm 1.6mm; }
.role dt { font-size: 7pt; opacity: .9; margin-top: 1.2mm; }
.role dt:first-child { margin-top: 0; }
.role dd { margin: 0; font-size: 7.8pt; font-weight: 600; }
.step { border: .35mm dashed #94a3b8; border-radius: 1.6mm; padding: 1.8mm 2mm; background: #fafbfc; position: relative; }
.step .plus { font-size: 15pt; font-weight: 700; color: #334155; line-height: 1; float: left; margin-right: 1.5mm; }
.step h2 { font-size: 9.4pt; }
.step h3 { font-size: 7pt; text-transform: uppercase; letter-spacing: .04em; color: #5b6470; margin: 2mm 0 .8mm; clear: both; }
.step ul { list-style: none; margin: 0; padding: 0; }
.step li { font-size: 7.6pt; padding: .7mm 0; border-top: .2mm solid #e2e8f0; }
.step li:first-child { border-top: 0; }
.step li.out { color: #64748b; }
.step .size { margin-top: 2mm; font-size: 7.4pt; color: #334155; }
.eq { margin: 0 0 3mm; font-size: 9pt; }
.eq b { font-weight: 700; }
"""
    legend = ('<span><i class="chip ok">matched</i>Board item found in the model</span>'
              '<span><i class="chip off">outside the pilot</i>Belongs to a dimension not yet modelled</span>'
              '<span><i class="chip warn">not on the board</i>The model adds it; the board is silent</span>')
    h = ['<p class="eq">' + " &nbsp;&nbsp; ".join(
        f'<b>{E(ROLE[s["from"]]["name"])}</b> + step {s["n"]} = <b>{E(ROLE[s["to"]]["name"])}</b>' for s in steps) + "</p>",
        '<div class="ladder">']

    def role_card(rid):
        c = [f'<div class="role" style="background:{ROLE[rid]["colour"]}"><h2>{E(ROLE[rid]["name"])}</h2>'
             f'<div class="sum">{E(ROLE[rid]["summary"])}</div><dl>']
        for d in dimensions:
            vals = ", ".join(level_text(d["dim_id"], k, RL[(rid, d["dim_id"], k)]) for k in dim_kinds(d["dim_id"]))
            c.append(f'<dt>{E(d["name"])}</dt><dd>{E(vals)}</dd>')
        c.append("</dl></div>")
        return "".join(c)

    for i, rid in enumerate(ROLE_IDS):
        h.append(role_card(rid))
        if i < len(steps):
            s = steps[i]
            h.append(f'<div class="step"><span class="plus">+</span><h2>Step {s["n"]}</h2><h3>In the model</h3><ul>')
            for c in s["changes"]:
                tag = ""
                if c["kind"] != "emphasis" and not c["on_board"]:
                    tag = ' <span class="chip warn">not on the board</span>'
                h.append(f'<li>{E(change_text(c))}{tag}</li>')
            h.append("</ul><h3>On the workshop board</h3><ul>")
            for r in [r for r in board if int(r["step"]) == s["n"]]:
                if r["status"] == "mapped":
                    h.append(f'<li>{E(r["item"])} <span class="chip ok">matched</span></li>')
                else:
                    h.append(f'<li class="out">{E(r["item"])} <span class="chip off">outside the pilot</span></li>')
            flag = ' <span class="chip warn">light</span>' if s["light"] else ""
            h.append(f'</ul><div class="size">Size of the step in the pilot: <b>{s["size"]}</b> level increases{flag}</div></div>')
    h.append("</div>")
    out = page("The ladder as steps", "Each role is the role before it plus a step. The steps are calculated from the role profiles and compared with the workshop board.",
               legend, "".join(h), "Pilot: three dimensions", 0.9, css)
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


def build_cld():
    W, H = 1090, 575
    top3 = {x["var"] for x in LEVERAGE_TOP[:3]}
    geo = {}
    for v in cld_vars:
        lines = wrap(v["name"], 17)
        geo[v["var_id"]] = {"x": float(v["x"]), "y": float(v["y"]), "lines": lines,
                            "w": max(len(s) for s in lines) * 6.4 + 24, "h": len(lines) * 14 + 14}

    def inside(p, g, pad):
        return abs(p[0] - g["x"]) <= g["w"] / 2 + pad and abs(p[1] - g["y"]) <= g["h"] / 2 + pad

    svg = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Causal loop diagram">',
           '<defs>'
           '<marker id="ap" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#334155"/></marker>'
           '<marker id="am" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#b91c1c"/></marker>'
           '</defs>']
    for l in cld_links:
        a, b = geo[l["from_id"]], geo[l["to_id"]]
        x0, y0, x1, y1 = a["x"], a["y"], b["x"], b["y"]
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy) or 1.0
        nx_, ny_ = -dy / dist, dx / dist
        curv = float(l["curve"]) if l["curve"] else 0.14
        cx, cy = (x0 + x1) / 2 + nx_ * curv * dist, (y0 + y1) / 2 + ny_ * curv * dist
        pts = []
        for i in range(121):
            t = i / 120
            pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                        (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
        outside = [i for i, p in enumerate(pts) if not inside(p, a, 2) and not inside(p, b, 6)]
        if len(outside) < 3:
            continue
        seg = pts[outside[0]:outside[-1] + 1]
        minus = l["sign"] == "-"
        colour = "#b91c1c" if minus else "#334155"
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in seg)
        svg.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="1.5" marker-end="url(#{"am" if minus else "ap"})"/>')

        def at(frac):
            i = min(max(int(len(seg) * frac), 1), len(seg) - 2)
            (xa, ya), (xb, yb) = seg[i - 1], seg[i + 1]
            tl = math.hypot(xb - xa, yb - ya) or 1.0
            return seg[i], ((xb - xa) / tl, (yb - ya) / tl)

        (sx, sy), (tx, ty) = at(0.8)
        sign_char = MINUS if minus else "+"
        svg.append(f'<text x="{sx - ty * 10:.1f}" y="{sy + tx * 10 + 4:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="{colour}">{sign_char}</text>')
        if l["delay"] == "long":
            (mx, my), (tx, ty) = at(0.45)
            for off in (-2.5, 2.5):
                px, py = mx + tx * off, my + ty * off
                svg.append(f'<line x1="{px - ty * 6:.1f}" y1="{py + tx * 6:.1f}" x2="{px + ty * 6:.1f}" y2="{py - tx * 6:.1f}" stroke="{colour}" stroke-width="1.3"/>')

    for r in cld_names:
        lp = next(x for x in loops if x["sig"] == canonical(r["path"].split(">")))
        colour = "#b45309" if lp["kind"] == "R" else "#1d4ed8"
        hot = lp["mark"] != "Below 1"
        x, y = float(r["label_x"]), float(r["label_y"])
        fill_c = colour if hot else WHITE
        text_c = WHITE if hot else colour
        svg.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{fill_c}" stroke="{colour}" stroke-width="2"/>')
        svg.append(f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="{text_c}">{lp["id"]}</text>')
        svg.append(f'<text x="{x}" y="{y + 25}" text-anchor="middle" font-size="9.5" font-style="italic" fill="{colour}">{E(lp["name"])}</text>')

    styles = {"dimension": ("#fdf0d9", "#b45309", ""), "outcome": ("#ffffff", "#475569", ""),
              "condition": ("#eef2f7", "#475569", ' stroke-dasharray="5 3"')}
    for v in cld_vars:
        g = geo[v["var_id"]]
        fill, stroke, dash = styles[v["kind"]]
        lever = v["var_id"] in top3
        stroke_c = LEVER_GREEN if lever else stroke
        stroke_w = 3 if lever else 1.4
        dash_s = "" if lever else dash
        svg.append(f'<rect x="{g["x"] - g["w"] / 2:.1f}" y="{g["y"] - g["h"] / 2:.1f}" width="{g["w"]:.1f}" height="{g["h"]:.1f}" rx="7" '
                   f'fill="{fill}" stroke="{stroke_c}" stroke-width="{stroke_w}"{dash_s}/>')
        y = g["y"] - (len(g["lines"]) - 1) * 7 + 4
        for line in g["lines"]:
            svg.append(f'<text x="{g["x"]:.1f}" y="{y:.1f}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#1c1f24">{E(line)}</text>')
            y += 14
    svg.append("</svg>")

    css = """
svg { width: 100%; height: auto; display: block; font-family: "Segoe UI", system-ui, Arial, sans-serif; }
@media print { svg { width: 78%; margin: 0 auto; } }
.below { display: grid; grid-template-columns: 2.1fr 1fr; gap: 5mm; margin-top: 1.5mm; }
.below td, .below th { border-top: .25mm solid #d5d9df; padding: .7mm 1.2mm; font-size: 7.5pt; }
.below th { font-size: 7.1pt; color: #5b6470; font-weight: 600; }
.below p { margin: 0 0 1mm; font-size: 7.5pt; }
.k { display: inline-block; width: 3.6mm; height: 2.8mm; border-radius: .8mm; vertical-align: -0.4mm; }
.rb { display: inline-block; min-width: 5.4mm; text-align: center; border-radius: 3mm; padding: 0 1mm; font-weight: 700; font-size: 7.2pt; }
"""
    legend = ('<span><b style="color:#334155">+</b>&nbsp;moves the same way</span>'
              '<span><b style="color:#b91c1c">\u2212</b>&nbsp;moves the opposite way</span>'
              '<span><b>||</b>&nbsp;long delay</span>'
              '<span><i class="k" style="background:#fdf0d9;border:.4mm solid #b45309"></i>Model dimension</span>'
              '<span><i class="k" style="background:#fff;border:.4mm solid #475569"></i>Outcome</span>'
              '<span><i class="k" style="background:#eef2f7;border:.4mm dashed #475569"></i>Condition</span>'
              '<span><i class="k" style="background:#fff;border:.7mm solid #166534"></i>Leverage point</span>')
    named = [lp for lp in loops if lp["name"]]
    t = ['<div class="below"><div><h2>Named loops</h2><table><tr><th></th><th>Loop</th><th>What it says</th><th>Gain</th><th>Mark</th></tr>']
    for lp in named:
        colour = "#b45309" if lp["kind"] == "R" else "#1d4ed8"
        hot = lp["mark"] != "Below 1"
        fill_c = colour if hot else WHITE
        text_c = WHITE if hot else colour
        badge = f'<span class="rb" style="background:{fill_c};color:{text_c};border:.4mm solid {colour}">{lp["id"]}</span>'
        t.append(f'<tr><td>{badge}</td><td><b>{E(lp["name"])}</b></td><td>{E(lp["story"])}</td><td style="white-space:nowrap">{gain_text(lp)}</td><td style="white-space:nowrap">{E(lp["mark"])}</td></tr>')
    t.append("</table></div><div><h2>Leverage points</h2><table><tr><th>Variable that can be acted on</th><th>Reinforcing loops</th></tr>")
    for x in LEVERAGE_TOP:
        t.append(f'<tr><td>{E(x["name"])}</td><td>{x["r_count"]}</td></tr>')
    r_n = sum(1 for lp in loops if lp["kind"] == "R")
    t.append(f'</table><p class="muted" style="margin-top:1.2mm">R loops reinforce, B loops balance. The link table holds {len(loops)} loops '
             f'({r_n} reinforcing); the unnamed ones are in the model document. A filled badge means the gain may exceed 1, '
             'so the loop can amplify itself. Strengths are estimates, not measurements.</p></div></div>')
    out = page("How the elements drive each other", "Causal loop diagram for the pilot: what makes the role succeed or fail in practice.",
               legend, "".join(svg) + "".join(t), "Pilot", 0.88, css)
    (VIEWS / "causal-loop-diagram.html").write_text(out, encoding="utf-8")


# ----------------------------------------------------------------------------
# PDF export through a headless browser, when one is installed
# ----------------------------------------------------------------------------
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/usr/bin/chromium", "/usr/bin/google-chrome"]


def export_pdfs(names):
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        print("PDF export skipped: no Edge or Chrome found.")
        return {}
    pages = {}
    profile = Path(tempfile.gettempdir()) / "meta-model-headless-profile"
    for name in names:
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


build_markdown()
build_xlsx()
build_map()
build_ladder()
build_cld()

print("All checks passed:")
for c in CHECKS:
    print("  -", c)
print(f"Dimensions: {len(dimensions)}. Skills: {len(skills)}. Roles: {len(roles)}. Steps: {len(steps)}.")
print("Step sizes: " + ", ".join(f"step {s['n']} = {s['size']}" for s in steps))
print(f"Loops: {len(loops)} ({sum(1 for lp in loops if lp['kind'] == 'R')} reinforcing, "
      f"{sum(1 for lp in loops if lp['mark'] != 'Below 1')} with a gain that may exceed 1).")
print("Views written to", VIEWS)
if "--no-pdf" not in sys.argv:
    for name, n in export_pdfs(["role-space-map", "role-ladder", "causal-loop-diagram"]).items():
        print(f"  {name}.pdf: " + ("not created" if n is None else f"{n} page(s)"))
