#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml", "jsonschema"]
# ///
"""validate: schema and cross-reference check of a YAML domain model (prototype).

Replaces the Markdown table parsing of check_artifacts.py and check_design.py: the JSON
Schema covers shape, enums and required fields; this script covers what a schema cannot,
the references between and inside the files.

Usage:
  validate.py --folder <domain_model_folder> [--schema <schema.json>] [--root <project root>]
  validate.py --folder <domain_model_folder> --status
  validate.py --folder <domain_model_folder> --context <bc##-name>

Reads context-map.yaml, glossary.yaml, event-storming.yaml, <bc-folder>/design.yaml and, when it
exists, design-level-catalog.yaml. Status mode reports the Design-Level run state per catalog
context and the next target (board.md status lines stay Markdown: they are workshop state).

Output, one JSON object on stdout:
  {"ok": bool, "files_missing": [...], "schema_errors": [{"file", "path", "message"}],
   "cross_refs": [{"file", "problem"}], "hints": [{"file", "hint"}]}
  A hint names a spot where a decision may not have reached the design. It can be right as it stands, so it
  changes neither "ok" nor the exit code.
  status: {"catalog": bool, "catalog_draft": bool, "catalog_problems": [...], "catalog_stale": [...],
           "big_picture_done": bool, "contexts": [{"bc", "context", "folder", "depth", "order", "board_status",
           "last_round_folder", "design_ok", "done"}], "next_target": folder|null, "all_done": bool,
           "big_picture_not_yet_refined": {"commands"|"policies"|"read_models"|"hotspots"|"events": [IDs]},
           "big_picture_revision_needed": [{"context": folder, "gaps": [IDs]}]}  (open big_picture_gaps of a design;
           such a design is not done until the Big Picture is revised and the gaps are resolved)
Exit 0 when no gaps (status: always after a readable folder), 1 when gaps were found, 2 when the folder
cannot be read.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

REQUIRED = ["context-map.yaml", "glossary.yaml", "event-storming.yaml"]
FOLDER = re.compile(r"^bc\d+-[a-z0-9]+(?:-[a-z0-9]+)*$")
CALLS_OPEN = re.compile(r"\b(?:open|pending|unresolved|undecided|unsettled|tbd|offen(?:e[nrms]?)?|"
                        r"ungeklärt\w*|unentschieden\w*|ausstehend\w*)\b(?!\s+host)", re.IGNORECASE)
CLAUSE = re.compile(r"(?<=[.;!?])\s+")
BARE_ID = re.compile(r"(?<![\w-])(?:INV|AGG|[CEHMPR])\d+(?![\w-])")
HOTSPOT_OR_GAP = re.compile(r"(?<![\w-])(?:BC\d+-[HU]\d+|H\d+)(?![\w-])")


def load(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def duplicates(values) -> list[str]:
    seen, dup = set(), []
    for v in values:
        if v in seen and v not in dup:
            dup.append(v)
        seen.add(v)
    return dup


def known_ids(cmap: dict, es: dict | None, catalog: dict | None = None) -> set[str]:
    ids = {c["id"] for c in cmap["contexts"]} | {e["id"] for e in cmap["edges"]}
    ids |= {c["id"] for c in (catalog or {}).get("constraints", [])}
    for kind in ("actors", "commands", "events", "policies", "externals", "read_models", "hotspots"):
        ids |= {x["id"] for x in (es or {}).get(kind, [])}
    return ids


def check_source(src: dict, owner: str, known: set[str], root: Path | None, problem) -> None:
    """A structured source must resolve: an ID to a known ID, a document to a file under --root."""
    if "id" in src and src["id"] not in known:
        problem(f"{owner} cites source {src['id']}, which exists nowhere in the model")
    if "doc" in src and root is not None and not (root / src["doc"]).exists():
        problem(f"{owner} cites document {src['doc']}, which does not exist under {root}")


def check_context_map(model: dict, problem) -> dict[str, str]:
    contexts = {c["id"]: c["name"] for c in model["contexts"]}
    external = {c["id"] for c in model["contexts"] if c.get("subdomain") == "External"}
    for i in duplicates(c["id"] for c in model["contexts"]):
        problem(f"context ID {i} repeated")
    names = [c["name"] for c in model["contexts"]]
    for n in duplicates(names):
        problem(f"context name '{n}' used for more than one ID")
    if not any(i.startswith("BC") for i in contexts):
        problem("no Bounded Context (BC##) in contexts")
    for i in duplicates(e["id"] for e in model["edges"]):
        problem(f"edge ID {i} repeated")
    for e in model["edges"]:
        for end in ("upstream", "downstream"):
            if e[end] not in contexts:
                problem(f"edge {e['id']} {end} {e[end]} is not in contexts")
        if e["upstream"] == e["downstream"]:
            problem(f"edge {e['id']} connects {e['upstream']} to itself")
        if "Anti-Corruption Layer" in e.get("patterns", []) and e["downstream"] in external:
            problem(f"edge {e['id']} has an Anti-Corruption Layer with the External System {e['downstream']} "
                    "downstream: the ACL protects the downstream context, so the External System is upstream")
    return contexts


def same_contexts(f: str, entries: list[dict], contexts: dict[str, str], problem) -> None:
    for c in entries:
        if c["id"] not in contexts:
            problem(f"{c['id']} has no row in context-map.yaml")
        elif "name" in c and c["name"] != contexts[c["id"]]:
            problem(f"{c['id']} is '{c['name']}' here, '{contexts[c['id']]}' in context-map.yaml")


def check_glossary(model: dict, contexts: dict[str, str], problem) -> None:
    bcs = {i for i in contexts if i.startswith("BC")}
    for bc in sorted(bcs - set(model["contexts"])):
        problem(f"{bc} {contexts[bc]} has no glossary section")
    for bc, terms in model["contexts"].items():
        if bc not in bcs:
            problem(f"{bc} is not a Bounded Context of context-map.yaml")
        for t in terms:
            for conflict in t.get("conflicts", []):
                if conflict["context"] not in bcs:
                    problem(f"term '{t['term']}' in {bc} conflicts with unknown context {conflict['context']}")
                elif conflict["context"] == bc:
                    problem(f"term '{t['term']}' in {bc} lists its own context as a conflict")
        for t in duplicates(t["term"] for t in terms):
            problem(f"term '{t}' defined twice in {bc}")
    defined = {bc: {t["term"].casefold() for t in terms} for bc, terms in model["contexts"].items()}
    for bc, terms in model["contexts"].items():
        for t in terms:
            for rel in t.get("relations", []):
                where = rel.get("context", bc)
                if where not in bcs:
                    problem(f"term '{t['term']}' in {bc} relates to '{rel['to']}' in unknown context {where}")
                elif rel["to"].casefold() not in defined.get(where, set()):
                    problem(f"term '{t['term']}' in {bc} relates to '{rel['to']}', which {where} does not define")
                elif where == bc and rel["to"].casefold() == t["term"].casefold():
                    problem(f"term '{t['term']}' in {bc} relates to itself")
    for bc, terms in model["contexts"].items():
        for t in terms:
            for conflict in t.get("conflicts", []):
                other, name = conflict["context"], conflict.get("term", t["term"])
                if other in defined and name.casefold() not in defined[other]:
                    problem(f"term '{t['term']}' in {bc} conflicts with '{name}' in {other}, which does not define it")


NEGATIVE_CONTRIBUTIONS = {"HURT", "BREAK", "SOME-"}


def check_goals(model: dict, problem) -> None:
    """GRL-style goals per Actor: links resolve, decomposition is a tree within one Actor, hard goals have a
    Command as means (directly or through all their sub-goals), a softgoal gets a positive contribution,
    from a Command, another goal or a Read Model that serves its Actor.
    A goal that an open Hotspot names under `blocks` waits for the user's answer and is not reported."""
    held = {i for h in model.get("hotspots", []) if h["status"] == "open" for i in h.get("blocks", [])}
    goals: dict[str, tuple[str, dict]] = {}
    for a in model["actors"]:
        for g in a.get("goals", []):
            if g["id"] in goals:
                problem(f"goal ID {g['id']} used twice")
            goals[g["id"]] = (a["id"], g)
    children: dict[str, list[str]] = {}
    for gid, (actor, g) in goals.items():
        parent = g.get("decomposes")
        if parent:
            if parent not in goals:
                problem(f"{gid} decomposes {parent}, which is not a goal")
            elif goals[parent][0] != actor:
                problem(f"{gid} decomposes {parent}, a goal of another Actor")
            else:
                children.setdefault(parent, []).append(gid)
        seen, cur = {gid}, parent
        while cur in goals:
            if cur in seen:
                problem(f"{gid} is part of a decomposition cycle")
                break
            seen.add(cur)
            cur = goals[cur][1].get("decomposes")
    issued = {(row["actor"], row["command"]) for row in model["timeline"] if "actor" in row and "command" in row}
    means: set[str] = set()
    positive: set[str] = set()

    def contribution(source: str, link: dict) -> None:
        if link["to"] not in goals:
            problem(f"{source} contributes to {link['to']}, which is not a goal")
        elif link["type"] not in NEGATIVE_CONTRIBUTIONS:
            positive.add(link["to"])

    for c in model["commands"]:
        for gid in c.get("means_to", []):
            if gid not in goals:
                problem(f"{c['id']} is a means to {gid}, which is not a goal")
                continue
            issuers = {a for a, cmd in issued if cmd == c["id"]}
            if issuers and goals[gid][0] not in issuers:
                problem(f"{c['id']} is a means to {gid}, but {goals[gid][0]} never issues it on the timeline")
            means.add(gid)
        for link in c.get("contributions", []):
            contribution(c["id"], link)
    for r in model.get("read_models", []):
        for link in r.get("contributions", []):
            contribution(r["id"], link)
            if link["to"] in goals and goals[link["to"]][0] not in served_actors(r):
                problem(f"{r['id']} contributes to {link['to']}, but does not serve its Actor {goals[link['to']][0]}")
    for gid, (_actor, g) in goals.items():
        for link in g.get("contributions", []):
            contribution(gid, link)

    def served(gid: str, trail: frozenset = frozenset()) -> bool:
        if gid in means:
            return True
        hard = [k for k in children.get(gid, []) if goals[k][1].get("kind", "goal") == "goal"]
        return bool(hard) and gid not in trail and all(served(k, trail | {gid}) for k in hard)

    for gid, (actor, g) in goals.items():
        if gid in held:
            continue
        if g.get("kind", "goal") == "goal":
            if not served(gid):
                problem(f"goal {gid} of {actor} has no Command as means, directly or through all its sub-goals")
        elif gid not in positive:
            problem(f"softgoal {gid} of {actor} receives no positive contribution")


def served_actors(read_model: dict) -> list[str]:
    serves = read_model["serves"]
    return [serves] if isinstance(serves, str) else list(serves)


def name_parts(name: str) -> list[str]:
    """The name with its parenthesised parts taken out, and each of those parts, casefolded:
    'Orchestration (App Workshop)' gives 'orchestration' and 'app workshop'."""
    inner = re.findall(r"\(([^()]*)\)", name)
    outer = re.sub(r"\([^()]*\)", " ", name)
    return [" ".join(p.split()).casefold() for p in [outer, *inner] if p.strip()]


def check_event_storming(model: dict, contexts: dict[str, str], problem, edges: frozenset = frozenset()) -> None:
    same_contexts("event-storming.yaml", model["contexts"], contexts, problem)
    bcs = {i for i in contexts if i.startswith("BC")}
    for bc in sorted(bcs - {c["id"] for c in model["contexts"]}):
        problem(f"{bc} {contexts[bc]} has no entry under contexts")
    ids = {k: {x["id"] for x in model.get(k, [])} for k in
           ("actors", "commands", "events", "policies", "externals", "read_models")}
    every = [x["id"] for k in ids for x in model.get(k, [])]
    for i in duplicates(every):
        problem(f"ID {i} used twice")
    for e in model["events"]:
        if e["context"] not in bcs:
            problem(f"{e['id']} belongs to {e['context']}, not a Bounded Context")
    policies = {p["id"]: p for p in model.get("policies", [])}
    for p in model.get("policies", []):
        if p["when"] not in ids["events"]:
            problem(f"{p['id']} reacts to {p['when']}, not an Event")
        if p["then"] not in ids["commands"]:
            problem(f"{p['id']} triggers {p['then']}, not a Command")
    for r in model.get("read_models", []):
        for a in served_actors(r):
            if a not in ids["actors"]:
                problem(f"{r['id']} serves {a}, not an Actor")
    for x in model.get("externals", []):
        if contexts.get(x["id"]) is None:
            problem(f"{x['id']} has no X row in context-map.yaml")
    for n, row in enumerate(model["timeline"], start=1):
        for key, kind in (("actor", "actors"), ("command", "commands"), ("event", "events"),
                          ("policy", "policies"), ("external", "externals"), ("read_model", "read_models")):
            if key in row and row[key] not in ids[kind]:
                problem(f"timeline row {n} names {key} {row[key]}, which is not defined")
        if "actor" in row and "command" not in row:
            problem(f"timeline row {n} names actor {row['actor']} without a command: an Actor stands on a row "
                    "only where it issues a Command")
        policy = policies.get(row.get("policy"))
        if policy and policy["when"] != row["event"]:
            problem(f"timeline row {n} names {policy['id']}, which reacts to {policy['when']}, not to the row's "
                    f"Event {row['event']}: a row's policy is the one its Event triggers")
    produced: dict[str, set[str]] = {}
    for row in model["timeline"]:
        if "command" in row:
            produced.setdefault(row["command"], set()).add(row["event"])
    for p in policies.values():
        if p["when"] in produced.get(p["then"], ()):
            problem(f"{p['id']} reacts to {p['when']} with {p['then']}, which produces {p['when']} again: "
                    "a Policy cannot trigger the Command that causes its own Event")
    issued = {row["command"] for row in model["timeline"] if "actor" in row and "command" in row}
    triggered = {p["then"] for p in policies.values()}
    held = {b for h in model["hotspots"] if h["status"] == "open" for b in h.get("blocks", [])}
    for c in model["commands"]:
        if c["id"] in produced and c["id"] not in issued | triggered | held:
            problem(f"{c['id']} {c['name']} has no Actor on any timeline row and no Policy triggers it: a Command "
                    "is issued by an Actor or triggered by a Policy")
    used = {row[k] for row in model["timeline"] for k in row}
    for e in sorted(ids["events"] - used):
        problem(f"{e} appears on no timeline row")
    for c in sorted(ids["commands"] - used):
        problem(f"{c} appears on no timeline row")
    issuing = {row["actor"] for row in model["timeline"] if "actor" in row and "command" in row}
    names = {n.casefold(): i for i, n in contexts.items()}
    for a in model["actors"]:
        if a["id"] not in issuing:
            problem(f"{a['id']} {a['name']} issues no Command on the timeline: an Actor is a person or role "
                    "who issues Commands, a system is an External System or a context")
        for part in name_parts(a["name"]):
            if part in names:
                problem(f"{a['id']} {a['name']} has the name of {names[part]}: a system is no Actor")
                break
    goal_ids = {g["id"] for a in model["actors"] for g in a.get("goals", [])}
    hotspot_ids = {h["id"]: h for h in model["hotspots"]}
    blockable = set(every) | goal_ids | set(hotspot_ids) | set(contexts) | set(edges)
    for h in model["hotspots"]:
        if h["status"] == "open":
            if not h.get("assumption"):
                problem(f"open Hotspot {h['id']} has no assumption that work continues under")
            if not h.get("blocks"):
                problem(f"open Hotspot {h['id']} names nothing under blocks")
        for b in h.get("blocks", []):
            if b not in blockable:
                problem(f"Hotspot {h['id']} blocks {b}, which exists nowhere in the model")
        if h["status"] == "merged":
            target = hotspot_ids.get(h.get("merged_into"))
            if target is None or target["id"] == h["id"]:
                problem(f"Hotspot {h['id']} is merged into {h.get('merged_into')}, not another Hotspot")
            elif target["status"] == "merged":
                problem(f"Hotspot {h['id']} is merged into {target['id']}, which is merged itself")
    for bc in model.get("deepen_next", []):
        if bc not in bcs:
            problem(f"deepen_next names {bc}, not a Bounded Context")
    if model.get("deepen_next") and model.get("ddd_lite_reason"):
        problem("deepen_next and ddd_lite_reason are both set")
    if not model.get("deepen_next") and not model.get("ddd_lite_reason"):
        problem("neither deepen_next nor ddd_lite_reason is set: name the contexts to design next, "
                "or why a lightweight approach suffices")
    check_goals(model, problem)


def check_design(model: dict, folder_name: str, contexts: dict[str, str], world: dict, problem) -> None:
    ctx = model["context"]
    bp, designs = world["bp"], world["designs"]
    bc = ctx["id"]
    if ctx["id"] not in contexts:
        problem(f"{bc} has no row in context-map.yaml")
    elif ctx["name"] != contexts[ctx["id"]]:
        problem(f"{bc} is '{ctx['name']}' here, '{contexts[bc]}' in context-map.yaml")
    if not FOLDER.fullmatch(folder_name) or not folder_name.startswith(bc.lower() + "-"):
        problem(f"folder '{folder_name}' is not {bc.lower()}-<ascii-kebab-name>")

    patterns = {
        "aggregates": rf"{bc}-AGG\d+", "commands": rf"{bc}-C\d+", "events": rf"E\d+|{bc}-E\d+",
        "policies": rf"{bc}-P\d+", "read_models": rf"{bc}-R\d+", "externals": r"X\d+",
        "abuse_cases": rf"{bc}-M\d+", "hotspots": rf"H\d+|{bc}-H\d+",
    }
    ids = []
    for section, pattern in patterns.items():
        for item in model.get(section, []):
            ids.append(item["id"])
            if not re.fullmatch(pattern, item["id"]):
                problem(f"{section} ID '{item['id']}' does not match {pattern}")
    invariants = {}
    for a in model.get("aggregates", []):
        for inv in a["invariants"]:
            ids.append(inv["id"])
            invariants[inv["id"]] = a["id"]
            if not re.fullmatch(rf"{bc}-INV\d+", inv["id"]):
                problem(f"invariant ID '{inv['id']}' does not match {bc}-INV##")
        if not a["invariants"]:
            problem(f"{a['id']} has no invariant")
    if not model.get("aggregates"):
        problem("no aggregate")
    for i in duplicates(ids):
        problem(f"ID {i} used twice")

    aggregates = {a["id"] for a in model.get("aggregates", [])}
    commands = {c["id"] for c in model.get("commands", [])}
    events = {e["id"] for e in model.get("events", [])}
    hotspots = {h["id"] for h in model.get("hotspots", [])}
    settled = {h["id"]: h["status"] for h in model.get("hotspots", []) if h["status"] in ("decided", "moot")}
    produced: set[str] = set()
    for c in model.get("commands", []):
        if "from" in c and c["from"] not in bp["commands"]:
            problem(f"{c['id']} is from {c['from']}, not a Command of event-storming.yaml")
        if "actor_from" in c:
            if c["actor_from"] not in world["actors"]:
                problem(f"{c['id']} actor_from {c['actor_from']} is not an Actor of event-storming.yaml")
            elif world["actors"][c["actor_from"]] != c["actor"]:
                problem(f"{c['id']} names actor '{c['actor']}', event-storming.yaml calls {c['actor_from']} "
                        f"'{world['actors'][c['actor_from']]}'")
        if c["aggregate"] not in aggregates:
            problem(f"{c['id']} names aggregate {c['aggregate']} not defined here")
        if "hotspot" in c["may"] and c["may"]["hotspot"] not in hotspots:
            problem(f"{c['id']} May names Hotspot {c['may']['hotspot']}, not in hotspots")
        elif c["may"].get("hotspot") in settled:
            problem(f"{c['id']} May names Hotspot {c['may']['hotspot']} as what keeps the permission open, but it is "
                    f"{settled[c['may']['hotspot']]}: write the decision into the rule and remove `hotspot`")
        for e in c["events"]:
            produced.add(e)
            if "events" in model and e not in events:
                problem(f"{c['id']} produces {e}, which is not in events")
    for e in model.get("events", []):
        if e["aggregate"] not in aggregates:
            problem(f"{e['id']} names aggregate {e['aggregate']} not defined here")
        if "commands" in model and e["id"] not in produced:
            problem(f"{e['id']} is produced by no Command")
        if re.fullmatch(r"E\d+", e["id"]) and e["id"] not in bp["events"]:
            problem(f"{e['id']} is not an Event of event-storming.yaml")
    spec_refs = {o.get("board_ref") for o in model.get("open_for_spec", [])}
    for p in model.get("policies", []):
        if "from" in p and p["from"] not in bp["policies"]:
            problem(f"{p['id']} is from {p['from']}, not a Policy of event-storming.yaml")
        when, then = p["when"], p["then"]
        from_upstream = False
        if when in events:
            pass
        elif when in world["event_context"]:
            origin = world["event_context"][when]
            if origin == bc:
                problem(f"{p['id']} reacts to {when}, an Event of {bc} that this design does not list in events")
            elif origin in world["upstream"].get(bc, set()):
                from_upstream = True
            else:
                problem(f"{p['id']} reacts to {when} of {origin}, which is not upstream of {bc} in the Context Map: "
                        f"when {origin} reports this back, the Context Map needs an edge from {origin} to {bc} that "
                        "carries the Event; that is an entry for big_picture_gaps")
        else:
            problem(f"{p['id']} reacts to {when}, not an Event of this file or of an upstream context")
        if not re.fullmatch(rf"{bc}-C\d+", then):
            problem(f"{p['id']} then '{then}' is not a Command of {bc}: a Policy reacts in its own context, so it "
                    f"belongs in the design of the context whose Command it triggers")
        elif then not in commands:
            problem(f"{p['id']} then {then} is not in commands")
        if from_upstream and p["id"] not in spec_refs:
            problem(f"{p['id']} reacts to {when} of an upstream context: list it under open_for_spec with "
                    f"board_ref {p['id']}, so the architecture decides how it is delivered")
    for x in model.get("externals", []):
        if x["id"] not in contexts:
            problem(f"{x['id']} has no X row in context-map.yaml")
    for r in model.get("read_models", []):
        if "from" in r and r["from"] not in bp["read_models"]:
            problem(f"{r['id']} is from {r['from']}, not a Read Model of event-storming.yaml")
    for a in model.get("abuse_cases", []):
        allowed = (set(invariants) | commands | hotspots | {r["id"] for r in model.get("read_models", [])}
                   | {x["id"] for x in model.get("externals", [])} | {k for k in world["known"] if k.startswith("K-")})
        if a["prevented_by"] not in allowed:
            problem(f"{a['id']} names no invariant, Command, Read Model, External System, edge or Hotspot as defence")
        elif settled.get(a["prevented_by"]):
            problem(f"{a['id']} is prevented by {a['prevented_by']}, which is {settled[a['prevented_by']]}: a settled "
                    "Hotspot is no defence, name the invariant, Command or other element its decision brought")
    for h in model.get("hotspots", []):
        if "from" in h and h["from"] not in bp["hotspots"]:
            problem(f"{h['id']} is from {h['from']}, not a Hotspot of event-storming.yaml")
        if h["status"] not in ("deferred", "open") and not h.get("decision"):
            problem(f"{h['id']} is {h['status']} but has no decision")
    for g in model.get("big_picture_gaps", []):
        if not g["id"].startswith(f"{bc}-U"):
            problem(f"{g['id']} does not start with {bc}-U")
        for ref in g["refs"]:
            if ref not in world["known"]:
                problem(f"{g['id']} refers to {ref}, which is no element of the Big Picture")
        if g["status"] == "resolved" and not g.get("resolution"):
            problem(f"{g['id']} is resolved but has no resolution")
    own = world["known"] | set(ids)
    for a in model.get("aggregates", []):
        for inv in a["invariants"]:
            check_source(inv["source"], inv["id"], own, world["root"], problem)
    for i in model.get("implementation_order", []):
        if i not in aggregates:
            problem(f"implementation_order names {i}, not an Aggregate of this file")
    states = {a["id"]: a.get("states", []) for a in model.get("aggregates", [])}
    for c in model.get("commands", []):
        if c.get("creates") and (c.get("allowed_in") or "moves_to" not in c):
            problem(f"{c['id']} creates its Aggregate: it needs moves_to and no allowed_in")
        if states.get(c["aggregate"]) and not c.get("creates") and not c.get("allowed_in"):
            problem(f"{c['id']} needs allowed_in or creates: true, since {c['aggregate']} has states")
    for c in model.get("commands", []):
        named = list(c.get("allowed_in", [])) + next_states(c)
        for e in c["moves_to"] if isinstance(c.get("moves_to"), dict) else []:
            if e not in c["events"]:
                problem(f"{c['id']} names a next state for {e}, which is not among its events")
        if named and not states.get(c["aggregate"]):
            problem(f"{c['id']} names states, but {c['aggregate']} lists none")
        for st in named if states.get(c["aggregate"]) else []:
            if st not in states[c["aggregate"]]:
                problem(f"{c['id']} names state '{st}', which {c['aggregate']} does not list")


def next_states(command: dict) -> list[str]:
    """The states a Command leads to: one, or one per Event."""
    to = command.get("moves_to")
    return list(dict.fromkeys(to.values())) if isinstance(to, dict) else [to] if to else []


def texts(node) -> list[str]:
    """Every string value below a node."""
    if isinstance(node, str):
        return [node]
    values = node.values() if isinstance(node, dict) else node if isinstance(node, list) else []
    return [t for v in values for t in texts(v)]


def bare_ids(model: dict, es: dict) -> list[str]:
    """IDs of this design written without its context prefix. A bare ID names a Big-Picture element, so one that
    the Big Picture has as well is left alone."""
    own = {x["id"] for section in ("aggregates", "commands", "events", "policies", "read_models", "abuse_cases",
                                   "hotspots") for x in model.get(section, [])}
    own |= {inv["id"] for a in model.get("aggregates", []) for inv in a["invariants"]}
    upstream = {x["id"] for section in ("commands", "events", "policies", "read_models", "hotspots")
                for x in es.get(section, [])}
    cited = {i for text in texts(model) for i in BARE_ID.findall(text)}
    return sorted(i for i in cited - upstream if f"{model['context']['id']}-{i}" in own)


def design_hints(model: dict, es: dict | None, hint) -> None:
    """Spots where a decision may not have reached the design; a person judges them."""
    settled = {h["id"] for h in (es or {}).get("hotspots", []) + model.get("hotspots", [])
               if h["status"] in ("decided", "moot")}
    settled |= {g["id"] for g in model.get("big_picture_gaps", []) if g["status"] == "resolved"}
    rules = [(inv["id"], inv["rule"]) for a in model.get("aggregates", []) for inv in a["invariants"]]
    rules += [(c["id"], c["may"]["rule"]) for c in model.get("commands", []) if "rule" in c["may"]]
    for owner, rule in rules:
        stale = sorted({i for clause in CLAUSE.split(rule) if CALLS_OPEN.search(clause)
                        for i in HOTSPOT_OR_GAP.findall(clause)} & settled)
        if stale:
            hint(f"the rule of {owner} calls something open next to {', '.join(stale)}, which is settled: "
                 "write the decision into the rule")
    bare = bare_ids(model, es) if es else []
    if bare:
        hint(f"cites elements of this design without the context prefix: {', '.join(bare)}. Write "
             f"{model['context']['id']}-{bare[0]}: a ticket that takes over the text takes over the ID, and there it "
             "names nothing")
    for a in model.get("aggregates", []):
        commands = [c for c in model.get("commands", []) if c["aggregate"] == a["id"]]
        reached = {st for c in commands for st in next_states(c)}
        unreached = [st for st in a.get("states", []) if st not in reached]
        if unreached and commands:
            hint(f"{a['id']}: no Command leads to the state {', '.join(repr(st) for st in unreached)}: write moves_to on "
                 "the Command that does, one state per Event when its outcomes differ")
        allowed = {c["id"]: set(c.get("allowed_in", [])) for c in model.get("commands", [])
                   if c["aggregate"] == a["id"]}
        left = set().union(*allowed.values())
        # a Command allowed in every state that has one, such as an abort, is no next step of any of them
        everywhere = {c for c, states in allowed.items() if states == left}
        if len(left) < 3 or everywhere == {c for c, states in allowed.items() if states}:
            continue
        for state in a.get("states", []):
            if state in left and not any(state in states for c, states in allowed.items() if c not in everywhere):
                hint(f"{a['id']} leaves the state '{state}' only by {', '.join(sorted(everywhere))}, which is allowed "
                     "in every state: name the Command that continues from here; if an Event of another context "
                     "does, write a Policy on that Event and the Command it triggers (a downstream context needs "
                     "an edge of its own back to this one first)")


def check_carried_by(models: dict[str, dict], world: dict, problem_for, hint_for) -> None:
    """Every decided Hotspot names the elements that carry its decision, or why none does."""
    es = models.get("event-storming.yaml") or {}
    elements = world["known"] | {o["id"] for o in es.get("open_for_spec", []) if "id" in o}
    elements |= {g["id"] for a in es.get("actors", []) for g in a.get("goals", [])}
    for design in world["designs"].values():
        for section in ("aggregates", "commands", "events", "policies", "read_models", "externals", "abuse_cases"):
            elements |= {x["id"] for x in design.get(section, [])}
        elements |= {inv["id"] for a in design.get("aggregates", []) for inv in a["invariants"]}
    elements -= {i for i in elements if re.fullmatch(r"(?:BC\d+-)?H\d+", i)}
    for name, model in models.items():
        if name != "event-storming.yaml" and not name.endswith("/design.yaml"):
            continue
        unnamed = []
        for h in model.get("hotspots", []):
            carried = h.get("carried_by")
            if carried is None:
                if h["status"] == "decided":
                    unnamed.append(h["id"])
                continue
            if h["status"] != "decided":
                problem_for(name, f"{h['id']} is {h['status']} but names carried_by: only a decision is carried")
            for i in carried if isinstance(carried, list) else []:
                if i not in elements:
                    problem_for(name, f"{h['id']} is carried by {i}, which is no element of the model")
        if unnamed:
            hint_for(name, f"decided without carried_by: {', '.join(unnamed)}. Name the elements that carry each "
                           "decision, or {none: <why it needs none>}")


def check_across_designs(cmap: dict, es: dict | None, designs: dict[str, dict], problem_for) -> None:
    """Rules that need the Context Map, the Big Picture and several designs at once."""
    for h in (es or {}).get("hotspots", []):
        deferred = h.get("deferred") or {}
        target = deferred.get("target_context")
        if h["status"] != "deferred" or target not in designs:
            continue
        carried = [x for x in designs[target].get("hotspots", []) if x.get("from") == h["id"] or x["id"] == h["id"]]
        for x in carried:
            again = x["status"] == "deferred" and x["deferred"]["target_step"] == deferred["target_step"]
            if again:
                problem_for(f"{designs[target]['_folder']}/design.yaml",
                            f"{x['id']} is deferred to '{deferred['target_step']}' again, but the design of {target} "
                            f"is that step: decide it, mark it moot, or name a later step")
    for e in cmap["edges"]:
        if not e["trust_boundary"]:
            continue
        for end in (e["upstream"], e["downstream"]):
            design = designs.get(end)
            if design and not design.get("abuse_cases"):
                problem_for(f"{design['_folder']}/design.yaml",
                            f"{end} lies on the trust boundary of {e['id']} but its design has no abuse case")


def check_catalog(model: dict, cmap: dict, es: dict | None, designs: dict[str, dict], known: set[str],
                  root: Path | None, problem, stale) -> None:
    """The catalog against the Context Map (stale), the Big Picture and the designs written so far."""
    bcs = {c["id"]: c for c in cmap["contexts"] if c["id"].startswith("BC")}
    rows = {c["bc"]: c for c in model["contexts"]}
    for bc in duplicates(c["bc"] for c in model["contexts"]):
        problem(f"catalog row {bc} repeated")
    for f in duplicates(c["folder"] for c in model["contexts"]):
        problem(f"catalog folder {f} used for more than one context")
    for n in duplicates(c["order"] for c in model["contexts"] if "order" in c):
        problem(f"catalog Order {n} used twice")
    for i in duplicates(c["id"] for c in model["constraints"]):
        problem(f"constraint ID {i} used twice")
    for bc in sorted(set(bcs) - set(rows)):
        stale(f"{bc} {bcs[bc]['name']} is in context-map.yaml but not in the catalog")
    es_events = {e["id"]: e["context"] for e in es["events"]} if es else {}
    es_hotspots = {h["id"]: h["status"] for h in es["hotspots"]} if es else {}
    x_ids = {c["id"] for c in cmap["contexts"] if c["id"].startswith("X")}
    for bc, c in rows.items():
        if bc not in bcs:
            problem(f"catalog row {bc} has no row in context-map.yaml")
            continue
        if bcs[bc]["name"] != c["name"]:
            stale(f"{bc} is '{bcs[bc]['name']}' in context-map.yaml, '{c['name']}' in the catalog")
        if bcs[bc]["subdomain"] != c["subdomain"]:
            stale(f"{bc} is {bcs[bc]['subdomain']} in context-map.yaml, {c['subdomain']} in the catalog")
        if not c["folder"].startswith(bc.lower() + "-"):
            problem(f"catalog row {bc} folder '{c['folder']}' is not {bc.lower()}-<ascii-kebab-name>")
        for e in c["events"]:
            if es and e not in es_events:
                problem(f"catalog row {bc} lists Event {e}, not in event-storming.yaml")
            elif es and es_events[e] != bc:
                problem(f"catalog row {bc} lists Event {e}, which belongs to {es_events[e]}")
        for h in c["hotspots"]:
            if es and h not in es_hotspots:
                problem(f"catalog row {bc} lists Hotspot {h}, not in event-storming.yaml")
        for x in c["external_systems"]:
            if x not in x_ids:
                problem(f"catalog row {bc} lists {x}, which has no X row in context-map.yaml")
        design = designs.get(c["folder"])
        if design:
            if design["depth"] != c["depth"]:
                problem(f"catalog row {bc} is {c['depth']}, its design.yaml {design['depth']}")
            carried = {h["id"] for h in design.get("hotspots", [])} | {h["from"] for h in design.get("hotspots", [])
                                                                       if "from" in h}
            for h in c["hotspots"]:
                if h not in carried:
                    problem(f"catalog row {bc} lists Hotspot {h}, but {c['folder']}/design.yaml carries none from it")
            if c["depth"] == "full":
                have = {e["id"] for e in design.get("events", [])}
                for e in c["events"]:
                    if re.fullmatch(r"E\d+", e) and e not in have:
                        problem(f"catalog Event {e} is missing from the events of {c['folder']}/design.yaml")
    for item in model["constraints"] + model["team"] + model["blocking_hotspots"]:
        if item["context"] not in rows:
            problem(f"'{item['context']}' is not a context of the catalog")
    for con in model["constraints"]:
        cdesign = designs.get(rows[con["context"]]["folder"]) if con["context"] in rows else None
        if cdesign and not any(inv["source"].get("id") == con["id"]
                               for a in cdesign.get("aggregates", []) for inv in a["invariants"]):
            problem(f"constraint {con['id']} of {con['context']} is cited by no invariant of its design")
    team = {t["context"] for t in model["team"]}
    for bc, c in rows.items():
        if c["depth"] == "full" and bc not in team:
            problem(f"{bc} is full but has no team entry")
    for h in model["blocking_hotspots"]:
        if es_hotspots.get(h["id"], "open") != "open":
            problem(f"blocking Hotspot {h['id']} is already {es_hotspots[h['id']]} in event-storming.yaml, "
                    f"so it does not block a run")
        check_source(h["source"], h["id"], known, root, problem)
    for c in model["constraints"]:
        check_source(c["source"], f"constraint of {c['context']}", known, root, problem)


def run(folder: Path, schema_path: Path, root: Path | None = None) -> tuple[dict, dict]:
    result = {"files_missing": [], "schema_errors": [], "cross_refs": [], "hints": []}
    info = {"catalog_problems": [], "catalog_stale": []}
    validator = Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
    models: dict[str, dict] = {}
    files: dict[str, Path] = {n: folder / n for n in REQUIRED}
    for d in sorted(p for p in folder.iterdir() if p.is_dir()):
        if (d / "design.yaml").is_file():
            files[f"{d.name}/design.yaml"] = d / "design.yaml"
    if (folder / "design-level-catalog.yaml").is_file():
        files["design-level-catalog.yaml"] = folder / "design-level-catalog.yaml"
    if (folder / "design-level-catalog.draft.yaml").is_file():
        files["design-level-catalog.draft.yaml"] = folder / "design-level-catalog.draft.yaml"

    for name, path in files.items():
        if not path.is_file():
            result["files_missing"].append(name)
            continue
        try:
            data = load(path)
        except yaml.YAMLError as exc:
            result["schema_errors"].append({"file": name, "path": "", "message": f"not valid YAML: {exc}"})
            continue
        errors = sorted(validator.iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))
        for e in errors:
            # oneOf by kind hides the real cause; report the deepest best match with its own path
            # (only the branch of the file's own kind matters: the others fail on `kind`)
            other = {c.schema_path[0] for c in e.context if list(c.absolute_path) == ["kind"]}
            own = [c for c in e.context if c.schema_path[0] not in other]
            best = (best_match(own) if own else None) or e
            result["schema_errors"].append({"file": name, "path": "/".join(map(str, best.absolute_path)),
                                            "message": best.message[:200]})
        if not errors and name != "design-level-catalog.draft.yaml":
            models[name] = data

    def reporter(name: str):
        return lambda text: result["cross_refs"].append({"file": name, "problem": text})

    contexts = {}
    if "context-map.yaml" in models:
        contexts = check_context_map(models["context-map.yaml"], reporter("context-map.yaml"))
        if "glossary.yaml" in models:
            check_glossary(models["glossary.yaml"], contexts, reporter("glossary.yaml"))
        if "event-storming.yaml" in models:
            check_event_storming(models["event-storming.yaml"], contexts, reporter("event-storming.yaml"),
                                 frozenset(e["id"] for e in models["context-map.yaml"]["edges"]))
        es = models.get("event-storming.yaml")
        world = {"bp": {k: {x["id"] for x in (es or {}).get(k, [])}
                        for k in ("events", "commands", "policies", "hotspots", "read_models")},
                 "actors": {a["id"]: a["name"] for a in (es or {}).get("actors", [])},
                 "event_context": {e["id"]: e["context"] for e in (es or {}).get("events", [])},
                 "upstream": {d: {e["upstream"] for e in models["context-map.yaml"]["edges"] if e["downstream"] == d}
                              for d in {e["downstream"] for e in models["context-map.yaml"]["edges"]}},
                 "known": known_ids(models["context-map.yaml"], es, models.get("design-level-catalog.yaml")),
                 "root": root,
                 "designs": {m["context"]["id"]: m for n, m in models.items() if n.endswith("/design.yaml")}}
        for c in models["context-map.yaml"]["contexts"]:
            if "protection_reason" in c:
                check_source(c["protection_reason"]["source"], f"{c['id']} protection reason", world["known"], root,
                             reporter("context-map.yaml"))
        for name, model in models.items():
            if name.endswith("/design.yaml"):
                check_design(model, name.split("/")[0], contexts, world, reporter(name))
                design_hints(model, es, lambda text, file=name: result["hints"].append({"file": file, "hint": text}))
        check_carried_by(models, world,
                         lambda name, text: result["cross_refs"].append({"file": name, "problem": text}),
                         lambda name, text: result["hints"].append({"file": name, "hint": text}))
        by_bc = {m["context"]["id"]: {**m, "_folder": n.split("/")[0]} for n, m in models.items()
                 if n.endswith("/design.yaml")}
        check_across_designs(models["context-map.yaml"], es, by_bc,
                             lambda name, text: result["cross_refs"].append({"file": name, "problem": text}))
        open_hotspots = sorted(h["id"] for h in (es or {}).get("hotspots", []) if h["status"] == "open")
        if open_hotspots and board_status(folder / "board.md") == "done":
            reporter("event-storming.yaml")(
                f"open Hotspots {', '.join(open_hotspots)} at board status done: "
                "decide, set them moot or deferred with the user's word, or return to the checkpoint")
        known_hotspots = {h["id"] for h in (es or {}).get("hotspots", [])}
        board = folder / "board.md"
        if es is not None and board.is_file():
            on_board = set(re.findall(r"(?<![\w-])H\d+\b", board.read_text(encoding="utf-8")))
            for missing in sorted(on_board - known_hotspots):
                reporter("event-storming.yaml")(f"board.md names Hotspot {missing}, which event-storming.yaml lacks")
        for c in models["context-map.yaml"]["contexts"]:
            ref = c.get("protection_need_hotspot")
            if c["protection_need"].strip().lower() == "unknown":
                if not ref:
                    reporter("context-map.yaml")(f"{c['id']} protection need is unknown, so it needs protection_need_hotspot")
            why = c.get("protection_reason", {}).get("source", {})
            if ref and why.get("id") == ref:
                reporter("context-map.yaml")(f"{c['id']} protection reason cites {ref}, the Hotspot that asks for the need: "
                                             "name the idea, the brief or the user as the source of the reason")
            if ref and es is not None and ref not in known_hotspots:
                reporter("context-map.yaml")(f"{c['id']} protection_need_hotspot {ref} is not a Hotspot of event-storming.yaml")
        if "design-level-catalog.yaml" in models:
            report = reporter("design-level-catalog.yaml")

            def problem(text):
                info["catalog_problems"].append(text)
                report(text)

            def stale(text):
                info["catalog_stale"].append(text)
                report(text)

            designs = {n.split("/")[0]: m for n, m in models.items() if n.endswith("/design.yaml")}
            check_catalog(models["design-level-catalog.yaml"], models["context-map.yaml"],
                          models.get("event-storming.yaml"), designs, world["known"], root, problem, stale)
    elif any(n in models for n in files if n != "context-map.yaml"):
        result["cross_refs"].append({"file": "context-map.yaml",
                                     "problem": "unusable, so cross references were not checked"})

    for stray in sorted(p.name for p in folder.glob("*.y*ml") if p.name not in files):
        result["cross_refs"].append({"file": stray, "problem": f"{stray} is no file of the domain model: "
                                     "merge a partial file into its source and delete it"})
    result["ok"] = not any(result[k] for k in ("files_missing", "schema_errors", "cross_refs"))
    return result, info


def board_status(path: Path) -> str | None:
    if not path.is_file():
        return None
    first = path.read_text(encoding="utf-8").splitlines()[:1]
    m = re.search(r"Status:\s*(round\s+\d+|checkpoint|revision\s+\d+|review|done)\s*(\||$)", first[0]) if first else None
    return m.group(1) if m else "unreadable"


def not_yet_refined(folder: Path) -> dict | None:
    """Big-Picture elements that no written design refines (by `from`, or by the Event ID itself)."""
    try:
        es = load(folder / "event-storming.yaml")
        designs = [load(d / "design.yaml") for d in sorted(folder.iterdir())
                   if d.is_dir() and (d / "design.yaml").is_file()]
        refined = {
            "commands": {c["from"] for d in designs for c in d.get("commands", []) if "from" in c},
            "policies": {p["from"] for d in designs for p in d.get("policies", []) if "from" in p},
            "read_models": {r["from"] for d in designs for r in d.get("read_models", []) if "from" in r},
            "hotspots": {h["from"] for d in designs for h in d.get("hotspots", []) if "from" in h},
            "events": {e["id"] for d in designs for e in d.get("events", [])},
        }
        return {k: sorted(x["id"] for x in es.get(k, []) if x["id"] not in refined[k]) for k in refined}
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return None


def status(folder: Path, schema_path: Path, root: Path | None = None) -> dict:
    result, info = run(folder, schema_path, root)
    path = folder / "design-level-catalog.yaml"
    out = {"catalog": path.is_file(), "catalog_draft": (folder / "design-level-catalog.draft.yaml").is_file(),
           "catalog_problems": info["catalog_problems"], "catalog_stale": info["catalog_stale"],
           "catalog_draft_problems": [f"{e['path']}: {e['message']}" for e in result["schema_errors"]
                                      if e["file"] == "design-level-catalog.draft.yaml"],
           "big_picture_done": board_status(folder / "board.md") == "done",
           "big_picture_not_yet_refined": not_yet_refined(folder), "contexts": [], "big_picture_revision_needed": [],
           "next_target": None, "all_done": False}
    if not path.is_file():
        return out
    if any(e["file"] == "design-level-catalog.yaml" for e in result["schema_errors"]):
        out["catalog_problems"] = [f"schema: {e['path']}: {e['message']}" for e in result["schema_errors"]
                                   if e["file"] == "design-level-catalog.yaml"]
        return out
    rows = yaml.safe_load(path.read_text(encoding="utf-8"))["contexts"]
    for r in rows:
        ctx = folder / r["folder"]
        file = f"{r['folder']}/design.yaml"
        rounds = sorted(p.name for p in (ctx / "rounds").iterdir() if p.is_dir()) if (ctx / "rounds").is_dir() else []
        board = board_status(ctx / "board.md")
        design_ok = (ctx / "design.yaml").is_file() and not any(
            e["file"] == file for e in result["schema_errors"] + result["cross_refs"])
        gaps = []
        if design_ok:
            design = yaml.safe_load((ctx / "design.yaml").read_text(encoding="utf-8"))
            gaps = [g["id"] for g in design.get("big_picture_gaps", []) if g["status"] == "open"]
        out["contexts"].append({"bc": r["bc"], "context": r["name"], "folder": r["folder"], "depth": r["depth"],
                                "order": str(r["order"]) if "order" in r else "-", "board_status": board,
                                "last_round_folder": rounds[-1] if rounds else None, "design_ok": design_ok,
                                "open_big_picture_gaps": gaps,
                                "done": design_ok and board == "done" and not gaps})
    out["big_picture_revision_needed"] = [{"context": c["folder"], "gaps": c["open_big_picture_gaps"]}
                                          for c in out["contexts"] if c["open_big_picture_gaps"]]
    full = sorted((c for c in out["contexts"] if c["depth"] == "full"), key=lambda c: int(c["order"]))
    pending = [c for c in full + [c for c in out["contexts"] if c["depth"] == "lean"] if not c["done"]]
    out["next_target"] = pending[0]["folder"] if pending else None
    out["all_done"] = not pending and not out["catalog_problems"] and not out["catalog_stale"]
    return out


FOLDER_NAME = re.compile(r"^bc\d+-[a-z0-9]+(?:-[a-z0-9]+)*$")


def only_context(result: dict, folder_name: str) -> dict:
    """The result of one design: its schema errors and cross references, whatever the other files say."""
    name = f"{folder_name}/design.yaml"
    out = {"files_missing": [f for f in result["files_missing"] if f == name],
           "schema_errors": [e for e in result["schema_errors"] if e["file"] == name],
           "cross_refs": [c for c in result["cross_refs"] if c["file"] == name],
           "hints": [h for h in result["hints"] if h["file"] == name]}
    if not FOLDER_NAME.match(folder_name):
        out["cross_refs"].append({"file": folder_name, "problem": f"folder '{folder_name}' is not bc##-<ascii-kebab-name>"})
    out["ok"] = not any(out[k] for k in ("files_missing", "schema_errors", "cross_refs"))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--folder", required=True, type=Path, help="the domain model folder")
    parser.add_argument("--schema", type=Path, default=Path(__file__).with_name("schema.json"))
    parser.add_argument("--root", type=Path, help="project root; when given, document sources must exist under it")
    parser.add_argument("--status", action="store_true", help="the Design-Level run state per catalog context")
    parser.add_argument("--context", help="check only this context folder, for example bc01-ordering")
    args = parser.parse_args()
    if not args.folder.is_dir():
        print(json.dumps({"ok": False, "error": f"folder not found: {args.folder}"}))
        return 2
    try:
        if args.status:
            print(json.dumps(status(args.folder, args.schema, args.root), indent=2, ensure_ascii=False))
            return 0
        result, _info = run(args.folder, args.schema, args.root)
        if args.context:
            folder_name = args.context.strip().strip("`/ ")
            if not (args.folder / folder_name / "design.yaml").is_file():
                result["files_missing"].append(f"{folder_name}/design.yaml")
            result = only_context(result, folder_name)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": f"unreadable: {exc}"}))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
