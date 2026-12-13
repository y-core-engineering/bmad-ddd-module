#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""render: deterministic Mermaid views of a ycore-ddd domain model (prototype).

Agents never draw diagrams. The same YAML always yields the same text: nodes and
edges sorted by ID, labels taken verbatim from the model, fixed direction, fixed
sticky colours (see skills/ycore-ddd-big-picture/references/facilitate.md).

Usage:
  render.py context-map <context-map.yaml>
  render.py design <design.yaml>
  render.py event-flow <event-storming.yaml>
  render.py goals <event-storming.yaml>      # goal view in GRL notation
  render.py grl <event-storming.yaml>        # the goal model in GRL textual syntax
  render.py language <glossary.yaml>         # the language map of every context
  render.py markdown <model-folder> [--check] [--no-images]   # write the Markdown views and the .mmd sources of their images, or report drift;
                                                # the SVG images come from mermaid-render.sh (--check reports a missing one)
Exit 0 ok, 1 drift, 2 unreadable input.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ABBREV = {
    "Partnership": "P", "Shared Kernel": "SK", "Customer/Supplier": "CS", "Conformist": "CF",
    "Anti-Corruption Layer": "ACL", "Open Host Service": "OHS", "Published Language": "PL",
    "Separate Ways": "SW",
}

# Sticky colours: Event orange, Command blue, Actor yellow, Policy purple, External pink, Read Model green.
CLASSES = {
    "core": "fill:#1f2937,stroke:#111827,color:#ffffff",
    "supporting": "fill:#dbeafe,stroke:#1d4ed8,color:#111827",
    "generic": "fill:#f3f4f6,stroke:#6b7280,color:#111827",
    "external": "fill:#fbcfe8,stroke:#be185d,color:#111827",
    "event": "fill:#fed7aa,stroke:#c2410c,color:#111827",
    "command": "fill:#bfdbfe,stroke:#1d4ed8,color:#111827",
    "actor": "fill:#fef08a,stroke:#a16207,color:#111827",
    "policy": "fill:#e9d5ff,stroke:#7e22ce,color:#111827",
    "readmodel": "fill:#bbf7d0,stroke:#15803d,color:#111827",
    "aggregate": "fill:#fde68a,stroke:#92400e,color:#111827,stroke-width:3px",
    "foreign": "fill:#ffffff,stroke:#9ca3af,color:#6b7280,stroke-dasharray:4 3",
    "goal": "fill:#ccfbf1,stroke:#0f766e,color:#111827",
    "softgoal": "fill:#f0fdfa,stroke:#0f766e,color:#111827",
    "term": "fill:#ffffff,stroke:#111827,color:#111827",
}


def node(identifier: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", identifier)


def label(*lines: str) -> str:
    return '"' + "<br/>".join(str(x).replace('"', "#quot;") for x in lines) + '"'


def class_defs(used: set[str]) -> list[str]:
    return [f"    classDef {name} {CLASSES[name]}" for name in sorted(used)]


LEGEND = {
    "core": ("Core subdomain", "box"), "supporting": ("Supporting subdomain", "box"),
    "generic": ("Generic subdomain", "box"), "external": ("External system", "box"),
    "actor": ("Actor", "box"), "command": ("Command", "box"), "aggregate": ("Aggregate", "box"),
    "readmodel": ("Read Model", "box"), "event": ("Domain Event", "round"),
    "goal": ("Goal", "round"), "softgoal": ("Softgoal (a quality)", "cloud"), "term": ("Term", "round"), "policy": ("Policy", "hex"), "foreign": ("Other context", "box"),
}
TRUST_STYLE = "stroke:#dc2626,stroke-width:4px"
SHAPES = {"box": ("[", "]"), "round": ("(", ")"), "hex": ("{{", "}}"), "stadium": ("([", "])")}


def legend(used: set[str], trust_boundary: bool, overrides: dict | None = None) -> list[str]:
    """A generated legend block, so no reader has to guess what a colour or line means."""
    out = ['    subgraph legend["Legend"]', "        direction TB"]
    clouds = []
    for name in sorted(used):
        text, shape = (overrides or {}).get(name, LEGEND[name])
        if shape == "cloud":
            out.append(f"        L_{name}@{{ shape: cloud, label: {label(text)} }}")
            clouds.append(f"    class L_{name} {name}")
            continue
        l, r = SHAPES[shape]
        out.append(f"        L_{name}{l}{label(text)}{r}:::{name}")
    if trust_boundary:
        used.add("generic")  # the sample edge's end points are drawn neutral
        out.append(f"        L_up[{label('upstream')}]:::generic == {label('trust boundary')} ==> L_down[{label('downstream')}]:::generic")
    out += ["    end", "    style legend fill:#ffffff,stroke:#9ca3af"] + clouds
    return out


def context_map(model: dict) -> str:
    out, used = ["flowchart LR"], set()
    for c in sorted(model["contexts"], key=lambda c: c["id"]):
        cls = c["subdomain"].lower()
        used.add(cls)
        sub = "External" if cls == "external" else c["subdomain"] + (" (buy)" if c.get("buy_candidate") else "")
        out.append(f"    {node(c['id'])}[{label(c['id'] + ' ' + c['name'], sub)}]:::{cls}")
    edges = sorted(model["edges"], key=lambda e: e["id"])
    trust = []
    for i, e in enumerate(edges):
        patterns = " / ".join(ABBREV[p] for p in e["patterns"])
        text = label(f"{e['id']} · {patterns}", e["flows"])
        if e["trust_boundary"]:
            trust.append(i)
        out.append(f"    {node(e['upstream'])} -- {text} --> {node(e['downstream'])}")
    out += legend(used, bool(trust))
    styled = trust + ([len(edges)] if trust else [])  # the legend's sample edge comes last
    if styled:
        out.append(f"    linkStyle {','.join(map(str, styled))} {TRUST_STYLE}")
    return "\n".join(out + class_defs(used)) + "\n"


def design_flow(model: dict) -> str:
    out, used, declared = ["flowchart LR"], set(), set()
    aggregates = {a["id"]: a for a in model.get("aggregates", [])}
    commands = {c["id"]: c for c in model.get("commands", [])}
    events = {e["id"]: e for e in model.get("events", [])}

    def declare(identifier: str, text: str, shape: str, cls: str) -> None:
        if identifier in declared:
            return
        declared.add(identifier), used.add(cls)
        l, r = {"box": ("[", "]"), "round": ("(", ")"), "hex": ("{{", "}}")}[shape]
        out.append(f"    {node(identifier)}{l}{label(*text.split(chr(10)))}{r}:::{cls}")

    for a in sorted(aggregates.values(), key=lambda a: a["id"]):
        declare(a["id"], f"«Aggregate»\n{a['id']} {a['name']}", "box", "aggregate")
    for c in sorted(commands.values(), key=lambda c: c["id"]):
        declare(c["id"], f"{c['id']} {c['name']}", "box", "command")
    for e in sorted(events.values(), key=lambda e: e["id"]):
        declare(e["id"], f"{e['id']} {e['name']}", "round", "event")
    for p in sorted(model.get("policies", []), key=lambda p: p["id"]):
        declare(p["id"], f"{p['id']}\nwhenever {p['when']}\nthen {p['then']}", "hex", "policy")
    for c in sorted(commands.values(), key=lambda c: c["id"]):
        declare("actor:" + c["actor"], c["actor"], "box", "actor")
        out.append(f"    {node('actor:' + c['actor'])} --> {node(c['id'])}")
        out.append(f"    {node(c['id'])} --> {node(c['aggregate'])}")
        for ev in sorted(c["events"]):
            out.append(f"    {node(c['aggregate'])} --> {node(ev)}")
    for p in sorted(model.get("policies", []), key=lambda p: p["id"]):
        if p["when"] not in declared:
            declare(p["when"], p["when"], "round", "foreign")
        if p["then"] not in declared:
            declare(p["then"], p["then"], "box", "foreign")
        out.append(f"    {node(p['when'])} --> {node(p['id'])} --> {node(p['then'])}")
    return "\n".join(out + legend(used, False) + class_defs(used)) + "\n"


def event_flow(model: dict) -> str:
    """Big-Picture timeline: Actor, Command, Event (grouped by context), Policy, External, Read Model."""
    out, used, links = ["flowchart LR"], set(), []

    def decl(identifier: str, text: str, shape: str, cls: str, indent: str = "    ") -> str:
        used.add(cls)
        l, r = SHAPES[shape]
        return f"{indent}{node(identifier)}{l}{label(text)}{r}:::{cls}"

    def link(a: str, b: str, dotted: bool = False) -> None:
        line = f"    {node(a)} {'-.->' if dotted else '-->'} {node(b)}"
        if line not in links:
            links.append(line)

    for a in sorted(model["actors"], key=lambda a: a["id"]):
        out.append(decl(a["id"], f"{a['id']} {a['name']}", "box", "actor"))
    for c in sorted(model["commands"], key=lambda c: c["id"]):
        out.append(decl(c["id"], f"{c['id']} {c['name']}", "box", "command"))
    for ctx in sorted(model["contexts"], key=lambda c: c["id"]):
        out.append(f"    subgraph ctx_{node(ctx['id'])}[{label(ctx['id'] + ' ' + ctx['name'])}]")
        for e in sorted((e for e in model["events"] if e["context"] == ctx["id"]), key=lambda e: e["id"]):
            out.append(decl(e["id"], f"{e['id']} {e['name']}", "round", "event", "        "))
        out.append("    end")
        out.append(f"    style ctx_{node(ctx['id'])} fill:#f9fafb,stroke:#6b7280")
    for p in sorted(model.get("policies", []), key=lambda p: p["id"]):
        out.append(decl(p["id"], f"{p['id']} whenever {p['when']} then {p['then']}", "hex", "policy"))
        link(p["when"], p["id"])
        link(p["id"], p["then"])
    for x in sorted(model.get("externals", []), key=lambda x: x["id"]):
        out.append(decl(x["id"], f"{x['id']} {x['name']}", "box", "external"))
    for r in sorted(model.get("read_models", []), key=lambda r: r["id"]):
        out.append(decl(r["id"], f"{r['id']} {r['name']}", "box", "readmodel"))
        for actor in ([r["serves"]] if isinstance(r["serves"], str) else r["serves"]):
            link(r["id"], actor, dotted=True)
    for row in model["timeline"]:
        if "actor" in row and "command" in row:
            link(row["actor"], row["command"])
        if "command" in row:
            link(row["command"], row["event"])
        if "external" in row and "command" in row:
            link(row["command"], row["external"], dotted=True)
    return "\n".join(out + links + legend(used, False) + class_defs(used)) + "\n"


def goal_view(model: dict) -> str:
    """Goals per Actor in the notation of GRL (URN, ITU-T Z.151): goal a rounded rectangle, softgoal a cloud, the
    Command as task a hexagon, the Read Model as resource a rectangle, the Actor as a boundary around its elements; decomposition and means-end links are
    solid, contribution links dotted and labelled with their GRL type. Kept out of every other view. The sources
    describe the element shapes but not the link graphics; the link drawing is this renderer's own."""
    out, used, links, clouds = ["flowchart LR"], set(), [], []

    def decl(ident: str, text: str, shape: str, cls: str, indent: str) -> str:
        used.add(cls)
        if shape == "cloud":
            clouds.append(f"    class {node(ident)} {cls}")
            return f"{indent}{node(ident)}@{{ shape: cloud, label: {label(text)} }}"
        l, r = SHAPES[shape]
        return f"{indent}{node(ident)}{l}{label(text)}{r}:::{cls}"

    def contributions(source: str, element: dict) -> None:
        links.extend(f'    {node(source)} -. "{c["type"]}" .-> {node(c["to"])}' for c in element.get("contributions", []))

    for a in sorted(model["actors"], key=lambda a: a["id"]):
        if not a.get("goals"):
            continue
        out.append(f"    subgraph act_{node(a['id'])}[{label(a['id'] + ' ' + a['name'])}]")
        for g in sorted(a["goals"], key=lambda g: g["id"]):
            soft = g.get("kind") == "softgoal"
            out.append(decl(g["id"], f"{g['id']} {g['text']}", "cloud" if soft else "round",
                            "softgoal" if soft else "goal", "        "))
            if "decomposes" in g:
                links.append(f'    {node(g["id"])} -- "decomposition" --> {node(g["decomposes"])}')
            contributions(g["id"], g)
        out += ["    end", f"    style act_{node(a['id'])} fill:#f9fafb,stroke:#6b7280"]
    for c in sorted((c for c in model["commands"] if c.get("means_to") or c.get("contributions")), key=lambda c: c["id"]):
        out.append(decl(c["id"], f"{c['id']} {c['name']}", "hex", "command", "    "))
        links.extend(f'    {node(c["id"])} -- "means-end" --> {node(g)}' for g in sorted(c.get("means_to", [])))
        contributions(c["id"], c)
    for r in sorted((r for r in model.get("read_models", []) if r.get("contributions")), key=lambda r: r["id"]):
        out.append(decl(r["id"], f"{r['id']} {r['name']}", "box", "readmodel", "    "))
        contributions(r["id"], r)
    legend_lines = legend(used, False, {"command": ("Command (GRL task)", "hex"),
                                        "readmodel": ("Read Model (GRL resource)", "box")})
    return "\n".join(out + links + legend_lines + class_defs(used) + clouds) + "\n"


def grl_ident(identifier: str, text: str) -> str:
    return identifier + "_" + "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", text))


def grl_text(model: dict) -> str:
    """The goal model in the textual syntax shown on the GRL ontology page (ACTOR, GOAL, SOFTGOAL, TASK,
    RESOURCE, DECOMPOSITION, MEANS-ENDS, CONTRIBUTION). Written from the page's examples, not checked by a GRL parser."""
    names = {}
    for a in model["actors"]:
        for g in a.get("goals", []):
            names[g["id"]] = grl_ident(g["id"], g["text"])
    for c in model["commands"]:
        names[c["id"]] = grl_ident(c["id"], c["name"])
    lines = []
    for a in sorted(model["actors"], key=lambda a: a["id"]):
        if a.get("goals"):
            lines.append(f"ACTOR {grl_ident(a['id'], a['name'])}")
        lines += [f"{'SOFTGOAL' if g.get('kind') == 'softgoal' else 'GOAL'} {names[g['id']]}"
                  for g in sorted(a.get("goals", []), key=lambda g: g["id"])]
    tasks = sorted((c for c in model["commands"] if c.get("means_to") or c.get("contributions")), key=lambda c: c["id"])
    lines += [f"TASK {names[c['id']]}" for c in tasks]
    resources = sorted((r for r in model.get("read_models", []) if r.get("contributions")), key=lambda r: r["id"])
    names |= {r["id"]: grl_ident(r["id"], r["name"]) for r in resources}
    lines += [f"RESOURCE {names[r['id']]}" for r in resources]
    for a in sorted(model["actors"], key=lambda a: a["id"]):
        for g in sorted(a.get("goals", []), key=lambda g: g["id"]):
            if "decomposes" in g:
                lines.append(f"DECOMPOSITION FROM {names[g['id']]} TO {names[g['decomposes']]}")
            lines += [f"CONTRIBUTION {names[g['id']]} HAS {c['type']} CONTRIBUTION-TO {names[c['to']]}"
                      for c in g.get("contributions", [])]
    for c in tasks:
        lines += [f"MEANS-ENDS FROM {names[c['id']]} TO {names[g]}" for g in sorted(c.get("means_to", []))]
        lines += [f"CONTRIBUTION {names[c['id']]} HAS {k['type']} CONTRIBUTION-TO {names[k['to']]}"
                  for k in c.get("contributions", [])]
    for r in resources:
        lines += [f"CONTRIBUTION {names[r['id']]} HAS {k['type']} CONTRIBUTION-TO {names[k['to']]}"
                  for k in r["contributions"]]
    return "\n".join(lines) + "\n"


def language_map(model: dict, names: dict[str, str] | None = None) -> str:
    """Per Bounded Context its terms and the relations between them, like a concept map of the context's
    Ubiquitous Language; the same term in two contexts is linked by a dotted line, each with its own relations."""
    names = names or {}
    out, links, seen = ["flowchart LR"], [], {}
    tid = lambda bc, term: node(f"T_{bc}_{term}")
    for bc in sorted(model["contexts"]):
        out.append(f"    subgraph ctx_{bc}[{label((bc + ' ' + names.get(bc, '')).strip() + ' · Ubiquitous Language')}]")
        for t in model["contexts"][bc]:
            out.append(f"        {tid(bc, t['term'])}({label(t['term'])}):::term")
            seen.setdefault(t["term"].casefold(), []).append((bc, t["term"]))
            for rel in t.get("relations", []):
                text = f' -- {label(rel["label"])} -->' if rel.get("label") else " -->"
                target = rel.get("context", bc)
                to = next((x["term"] for x in model["contexts"].get(target, [])
                           if x["term"].casefold() == rel["to"].casefold()), rel["to"])
                links.append(f"    {tid(bc, t['term'])}{text} {tid(target, to)}")
        out += ["    end", f"    style ctx_{bc} fill:#ffffff,stroke:#6b7280"]
    for places in seen.values():
        for (bc_a, term_a), (bc_b, term_b) in zip(places, places[1:]):
            links.append(f'    {tid(bc_a, term_a)} <-. "same term" .-> {tid(bc_b, term_b)}')
    return "\n".join(out + links + ["    classDef term " + CLASSES["term"]]) + "\n"


def state_diagram(model: dict, agg: dict) -> str:
    """The lifecycle of one Aggregate from the states its Commands name."""
    out = ["stateDiagram-v2"]
    for st in agg["states"]:
        out.append(f'    state "{st}" as {node("s_" + st)}')
    names = {e["id"]: e["name"] for e in model.get("events", [])}
    for c in sorted((c for c in model.get("commands", []) if c["aggregate"] == agg["id"] and "moves_to" in c),
                    key=lambda c: c["id"]):
        for source in c.get("allowed_in") or ["[*]"]:
            origin = "[*]" if source == "[*]" else node("s_" + source)
            if isinstance(c["moves_to"], dict):
                for event, state in sorted(c["moves_to"].items()):
                    out.append(f"    {origin} --> {node('s_' + state)} : {c['name']} / {names.get(event, event)}")
            else:
                out.append(f"    {origin} --> {node('s_' + c['moves_to'])} : {c['name']}")
    return "\n".join(out) + "\n"


VIEWS = {"context-map": context_map, "design": design_flow, "event-flow": event_flow, "goals": goal_view,
         "grl": grl_text, "language": language_map}


def render(view: str, path: Path) -> str:
    model = yaml.safe_load(path.read_text(encoding="utf-8"))
    return VIEWS[view](model)


GENERATED = "<!-- Generated by render.py from {src}. Do not edit; change the YAML and render again. -->"


def row(*cells) -> str:
    return "| " + " | ".join(str(c).replace("\n", " ") for c in cells) + " |"


def table(header: list[str], rows: list[list]) -> list[str]:
    return [row(*header), "|" + "---|" * len(header)] + [row(*r) for r in rows]


def none_if_empty(lines: list[str], rows: list) -> list[str]:
    """A table without rows says so, so an empty section does not look like an omission."""
    return lines + ([] if rows else ["", "None."])


def source_text(src: dict, origins: dict[str, str] | None = None) -> str:
    """A source as text; an ID that belongs to another file says where it comes from (C01 (Big Picture))."""
    if "id" in src:
        return f"{src['id']} ({origins[src['id']]})" if origins and src["id"] in origins else src["id"]
    return src["doc"] + (f", section {src['section']}" if "section" in src else "")


def may_text(may: dict) -> str:
    rule, hotspot = may.get("rule", ""), may.get("hotspot", "")
    return f"{rule} (open: {hotspot})" if rule and hotspot else rule or hotspot


def image(alt: str, name: str) -> list[str]:
    """The Markdown shows a diagram as an SVG image; its Mermaid source is generated beside it (diagrams/<name>.mmd)."""
    return [f"![{alt}](diagrams/{name}.svg)"]


def fenced(mermaid: str) -> list[str]:
    return ["```mermaid", mermaid.rstrip("\n"), "```"]


def md_context_map(model: dict, diagrams: dict[str, str]) -> str:
    rows = []
    for c in model["contexts"]:
        resp = c.get("responsibility", "") + (" (buy candidate)" if c.get("buy_candidate") else "")
        why = c.get("protection_reason")
        rows.append([c["id"], c["name"], c["subdomain"], resp.strip(), c.get("most_sensitive_data", ""),
                     c.get("protection_need", ""), f"{why['reason']} ({source_text(why['source'])})" if why else ""])
    edges = [[e["id"], e["upstream"], e["downstream"], " / ".join(e["patterns"]), e["flows"],
              ("yes" if e["trust_boundary"] else "no") + (f": {e['trust_boundary_note']}" if e.get("trust_boundary_note") else "")]
             for e in model["edges"]]
    out = ["# Context Map", "", GENERATED.format(src="context-map.yaml"), "", "## Contexts", ""]
    out += table(["ID", "Context", "Subdomain", "Responsibility", "Most sensitive data", "Protection need",
                  "Protection reason"], rows)
    out += ["", "## Edges", ""]
    out += none_if_empty(table(["ID", "From", "To", "Pattern", "What flows", "Trust boundary"], edges), edges)
    diagrams["context-map"] = context_map(model)
    out += ["", "## Diagram", ""] + image("Context Map", "context-map")
    return "\n".join(out) + "\n"


def md_term_matrix(model: dict, names: dict[str, str]) -> list[str]:
    """Terms as rows, contexts as columns: the same term with different meanings reads across one row."""
    contexts = sorted(model["contexts"])
    spelled, cell = {}, {}
    for bc in contexts:
        for t in model["contexts"][bc]:
            spelled.setdefault(t["term"].casefold(), t["term"])
            cell[(bc, t["term"].casefold())] = t["definition"]
    rows = [[spelled[k]] + [cell.get((bc, k), "-") for bc in contexts] for k in sorted(spelled)]
    return table(["Term"] + [f"{bc} {names.get(bc, '')}".strip() for bc in contexts], rows)


def md_glossary(model: dict, names: dict[str, str], diagrams: dict[str, str]) -> str:
    out = ["# Ubiquitous Language", "", GENERATED.format(src="glossary.yaml")]
    for bc in sorted(model["contexts"]):
        out += ["", f"## {bc} {names.get(bc, '')}".rstrip(), ""]
        out += table(["Term", "Definition", "Conflicts"],
                     [[t["term"], t["definition"], "; ".join([f"{c['context']}{' (' + c['term'] + ')' if c.get('term') else ''}: {c['meaning']}"
                                          for c in t.get("conflicts", [])]
                                + [f"unclear here: {a}" for a in t.get("ambiguities", [])])]
                      for t in model["contexts"][bc]])
    out += ["", "## Term matrix", ""] + md_term_matrix(model, names)
    out += ["", "## Language map", "",
            "Each context draws its terms and the relations between them. A dotted line joins the same term in "
            "another context, which keeps its own meaning and relations there.", ""] + image("Language map", "language-map")
    diagrams["language-map"] = language_map(model, names)
    return "\n".join(out) + "\n"


def moves_to_text(c: dict) -> str:
    to = c.get("moves_to", "-")
    return ", ".join(f"{e}: {st}" for e, st in sorted(to.items())) if isinstance(to, dict) else to


def hotspot_decision(h: dict) -> str:
    if h["status"] == "deferred":
        d = h["deferred"]
        return f"assumption: {d['assumption']}; owner: {d['owner']}; target step: {d['target_step']}"
    if h["status"] == "merged":
        return f"merged into {h['merged_into']}"
    if h["status"] == "open":
        parts = ([f"assumption: {h['assumption']}"] if h.get("assumption") else []) \
            + ([f"blocks: {', '.join(h['blocks'])}"] if h.get("blocks") else [])
        return "; ".join(parts)
    carried, decision = h.get("carried_by"), h.get("decision", "")
    if isinstance(carried, dict):
        return f"{decision} (no element: {carried['none']})"
    return f"{decision} (carried by {', '.join(carried)})" if carried else decision


def md_event_storming(model: dict, context_map_model: dict, diagrams: dict[str, str]) -> str:
    cm = {c["id"]: c for c in context_map_model["contexts"]}
    out = ["# Event Storming", "", GENERATED.format(src="event-storming.yaml"), "", "## Event flow", ""]
    diagrams["event-flow"] = event_flow(model)
    out += image("Event flow", "event-flow")
    names = {x["id"]: x["name"] for k in ("actors", "commands", "events", "policies", "externals", "read_models")
             for x in model.get(k, []) if "name" in x}
    label_of = lambda i: f"{i} {names[i]}" if i in names else i
    def goal_text(g: dict) -> str:
        notes = ", ".join(filter(None, ["softgoal" if g.get("kind") == "softgoal" else "",
                                        f"decomposes {g['decomposes']}" if "decomposes" in g else ""]
                                       + [f"{c['type']} {c['to']}" for c in g.get("contributions", [])]))
        return f"{g['id']} {g['text']}" + (f" ({notes})" if notes else "")

    out += ["", "## Actors", ""]
    out += table(["ID", "Actor", "Goals"], [[a["id"], a["name"], "; ".join(goal_text(g) for g in a.get("goals", []))]
                                            for a in model["actors"]])
    if any(c.get("means_to") or c.get("contributions") for c in model["commands"]):
        out += ["", "## Commands", ""]
        out += table(["ID", "Command", "Goal links"],
                     [[c["id"], c["name"], "; ".join([f"means-end {g}" for g in c.get("means_to", [])]
                                                      + [f"{k['type']} {k['to']}" for k in c.get("contributions", [])])]
                      for c in model["commands"]])
    out += ["", "## Timeline", ""]
    out += table(["#", "Actor", "Command", "Event", "Policy", "External", "Read Model"],
                 [[n, label_of(r["actor"]) if "actor" in r else "", label_of(r["command"]) if "command" in r else "", label_of(r["event"]),
                   label_of(r["policy"]) if "policy" in r else "", label_of(r["external"]) if "external" in r else "",
                   label_of(r["read_model"]) if "read_model" in r else ""] for n, r in enumerate(model["timeline"], 1)])
    pol = [[p["id"], label_of(p["when"]), label_of(p["then"])] for p in model.get("policies", [])]
    out += ["", "## Policies", ""] + none_if_empty(table(["ID", "Whenever", "Then"], pol), pol)
    linked = any(r.get("contributions") for r in model.get("read_models", []))
    rms = [[r["id"], r["name"], ", ".join(label_of(a) for a in ([r["serves"]] if isinstance(r["serves"], str) else r["serves"]))]
           + (["; ".join(f"{k['type']} {k['to']}" for k in r.get("contributions", []))] if linked else [])
           for r in model.get("read_models", [])]
    header = ["ID", "Read Model", "Serves"] + (["Goal links"] if linked else [])
    out += ["", "## Read Models", ""] + none_if_empty(table(header, rms), rms)
    exts = [[x["id"], x["name"]] for x in model.get("externals", [])]
    out += ["", "## External Systems", ""] + none_if_empty(table(["ID", "System"], exts), exts)
    if any(a.get("goals") for a in model["actors"]):
        diagrams["goals"] = goal_view(model)
        out += ["", "## Goals", ""] + image("Goal model in GRL notation", "goals")
    out += ["", "## Subdomains", ""]
    out += table(["Context", "Subdomain", "Reason"],
                 [[f"{c['id']} {c['name']}", cm[c["id"]]["subdomain"] if c["id"] in cm else "", c["subdomain_reason"]]
                  for c in model["contexts"]])
    for c in model["contexts"]:
        out += ["", f"## {c['id']} {c['name']}", "", f"Responsibility: {cm.get(c['id'], {}).get('responsibility', '')}".rstrip(),
                "", "Events:", ""]
        out += [f"- {e['id']} {e['name']}" for e in model["events"] if e["context"] == c["id"]]
    deferred = [h for h in model["hotspots"] if h["status"] == "deferred"]
    out += ["", "## Hotspots", ""]
    out += table(["ID", "Question", "Status", "Decision"],
                 [[h["id"], h["question"], h["status"], hotspot_decision(h)] for h in model["hotspots"]])
    if model.get("open_for_spec"):
        out += ["", "## Open for spec", ""] + [f"- {o['id'] + ': ' if o.get('id') else ''}{o['note']}" for o in model["open_for_spec"]]
    out += ["", "## Next", ""]
    if model.get("deepen_next"):
        out.append("Deepen in a Design-Level: " + ", ".join(model["deepen_next"]) + ".")
    elif model.get("ddd_lite_reason"):
        out.append("DDD-lite: " + model["ddd_lite_reason"])
    else:
        out.append("Nothing named.")
    return "\n".join(out) + "\n"


def md_design(model: dict, diagrams: dict[str, str], origins: dict[str, str] | None = None) -> str:
    ctx = model["context"]
    out = [f"# {ctx['id']} {ctx['name']} · Design", f"Depth: {model['depth']}", "", GENERATED.format(src="design.yaml")]
    out += ["", "IDs without a context prefix (E01, C01, P01, H01, A01) belong to event-storming.md; IDs with the "
            "prefix of this context are this design's own. The column Refines (Big Picture) links the two."]
    if model["depth"] == "lean":
        out += ["", "## Why lean", "", model["why_lean"]]
    out += ["", "## Aggregates"]
    for a in model.get("aggregates", []):
        out += ["", f"### {a['id']} {a['name']}", "", f"Root: {a['root']}",
                f"Entities: {', '.join(a.get('entities', [])) or 'none'}",
                f"Value Objects: {', '.join(a.get('value_objects', [])) or 'none'}"]
        if a.get("states"):
            out.append(f"States: {', '.join(a['states'])}")
        out.append("")
        out += table(["ID", "Invariant", "Security", "Source"],
                     [[i["id"], i["rule"], "yes" if i["security"] else "no", source_text(i["source"], origins)]
                      for i in a["invariants"]])
    sections = [
        ("Commands", "commands", ["ID", "Command", "Actor", "May", "Aggregate", "Events", "Refines (Big Picture)"],
         lambda c: [c["id"], c["name"], c["actor"], may_text(c["may"]), c["aggregate"], ", ".join(c["events"]),
                    ", ".join(filter(None, [c.get("from"), f"actor {c['actor_from']}" if "actor_from" in c else ""])) or "-"]),
        ("Events", "events", ["ID", "Event", "Aggregate"], lambda e: [e["id"], e["name"], e["aggregate"]]),
        ("Policies", "policies", ["ID", "Whenever", "Then", "Refines (Big Picture)"],
         lambda p: [p["id"], p["when"], p["then"], p.get("from", "-")]),
        ("Read Models", "read_models", ["ID", "Read Model", "Serves", "Content", "Refines (Big Picture)"],
         lambda r: [r["id"], r["name"], r["serves"], r["content"], r.get("from", "-")]),
        ("External Systems and ACLs", "externals", ["ID", "System", "ACL translates", "Kept out"],
         lambda x: [x["id"], x["system"], x["acl_translates"], x["kept_out"]]),
        ("Abuse cases", "abuse_cases", ["ID", "Abuse case", "STRIDE", "Prevented by", "Protection need"],
         lambda a: [a["id"], a["abuse"], "".join(a["stride"]), a["prevented_by"], a["protection_need"]]),
        ("Hotspots", "hotspots", ["ID", "Question", "Status", "Decision", "Refines (Big Picture)"],
         lambda h: [h["id"], h["question"], h["status"], hotspot_decision(h), h.get("from", "-")]),
    ]
    stateful = any("allowed_in" in c or "moves_to" in c or "creates" in c for c in model.get("commands", []))
    if stateful:
        sections[0] = (sections[0][0], sections[0][1], sections[0][2] + ["Allowed in", "Moves to"],
                       lambda c, base=sections[0][3]: base(c) + [
                           "creates" if c.get("creates") else ", ".join(c.get("allowed_in", [])) or "-",
                           moves_to_text(c)])
    for title, key, header, cells in sections:
        if key in model:
            rows = [cells(x) for x in model[key]]
            out += ["", f"## {title}", ""] + none_if_empty(table(header, rows), rows)
    if model["depth"] == "lean":
        left_out = [title for title, key in (("Events", "events"), ("Policies", "policies"),
                                             ("Read Models", "read_models"), ("Abuse cases", "abuse_cases"),
                                             ("Implementation order", "implementation_order")) if key not in model]
        left_out.append("Flow")
        out += ["", "## Not part of a lean design", "",
                f"{', '.join(left_out)} {'are' if len(left_out) > 1 else 'is'} left out on purpose; a later full run "
                f"adds {'them' if len(left_out) > 1 else 'it'} after promotion."]
    if model["depth"] == "full":
        diagrams["flow"] = design_flow(model)
        out += ["", "## Flow", ""] + image("Command, Aggregate, Event and Policy flow", "flow")
    state_aggs = [a for a in model.get("aggregates", []) if a.get("states")]
    if state_aggs:
        out += ["", "## States"]
        for a in state_aggs:
            diagrams[f"states-{a['id'].lower()}"] = state_diagram(model, a)
            out += ["", f"### {a['id']} {a['name']}", ""] + image(f"States of {a['name']}", f"states-{a['id'].lower()}")
    if model.get("open_for_spec"):
        out += ["", "## Open for spec", ""] + [
            f"- {o['note']}" + (f" ({o['board_ref']})" if o.get("board_ref") else "") for o in model["open_for_spec"]]
    if model.get("big_picture_gaps"):
        out += ["", "## Big-Picture gaps", ""] + table(
            ["ID", "Gap", "Refers to", "Status", "Resolution"],
            [[g["id"], g["gap"], ", ".join(g["refs"]), g["status"], g.get("resolution", "")]
             for g in model["big_picture_gaps"]])
    if "implementation_order" in model:
        out += ["", "## Implementation order", ""] + [f"{n}. {i}" for n, i in enumerate(model["implementation_order"], 1)]
    return "\n".join(out) + "\n"


def md_catalog(model: dict, folder: Path) -> str:
    out = ["# Design-Level Catalog", "", GENERATED.format(src="design-level-catalog.yaml"), "", "## Contexts", ""]
    out += table(["BC", "Context", "Folder", "Subdomain", "MVP", "Depth", "Order", "Events", "Aggregate candidates",
                  "Hotspots", "External systems", "Design (derived)"],
                 [[c["bc"], c["name"], c["folder"], c["subdomain"], "yes" if c["mvp"] else "no", c["depth"],
                   c.get("order", "-"), ", ".join(c["events"]), ", ".join(c["aggregate_candidates"]),
                   ", ".join(c["hotspots"]), ", ".join(c["external_systems"]),
                   "written" if (folder / c["folder"] / "design.yaml").is_file() else "not yet written"]
                  for c in model["contexts"]])
    out += ["", "## Constraints", ""]
    rows = [[c["id"], c["context"], c["text"], source_text(c["source"])] for c in model["constraints"]]
    out += none_if_empty(table(["ID", "Context", "Constraint", "Source"], rows), rows)
    out += ["", "## Team", ""]
    out += table(["Context", "Domain Experts"], [[t["context"], ", ".join(t["experts"])] for t in model["team"]])
    out += ["", "## Blocking Hotspots", ""]
    rows = [[h["id"], h["question"], h["context"], h["round"], source_text(h["source"])]
            for h in model["blocking_hotspots"]]
    out += none_if_empty(table(["ID", "Question", "Context", "Round", "Source"], rows), rows)
    out += ["", "## Working mode", "", model["working_mode"], "", "## Rounds", "", str(model["rounds"])]
    return "\n".join(out) + "\n"


def markdown_views(folder: Path) -> dict[Path, str]:
    """Every generated file of a model folder, by path: the Markdown views and the Mermaid sources of their images."""
    cmap = yaml.safe_load((folder / "context-map.yaml").read_text(encoding="utf-8"))
    names = {c["id"]: c["name"] for c in cmap["contexts"]}
    views: dict[Path, str] = {}

    def add(md_path: Path, text: str, diagrams: dict[str, str]) -> None:
        views[md_path] = text
        views.update({md_path.parent / "diagrams" / f"{name}.mmd": source for name, source in diagrams.items()})

    diagrams: dict[str, str] = {}
    add(folder / "context-map.md", md_context_map(cmap, diagrams), diagrams)
    origins: dict[str, str] = {}
    es = None
    if (folder / "event-storming.yaml").is_file():
        es = yaml.safe_load((folder / "event-storming.yaml").read_text(encoding="utf-8"))
        for kind in ("actors", "commands", "events", "policies", "externals", "read_models", "hotspots"):
            origins.update({i["id"]: "Big Picture" for i in es.get(kind, [])})
    if (folder / "design-level-catalog.yaml").is_file():
        cat = yaml.safe_load((folder / "design-level-catalog.yaml").read_text(encoding="utf-8"))
        origins.update({c["id"]: "constraint" for c in cat.get("constraints", [])})
        views[folder / "design-level-catalog.md"] = md_catalog(cat, folder)
    if (folder / "glossary.yaml").is_file():
        diagrams = {}
        glossary = yaml.safe_load((folder / "glossary.yaml").read_text(encoding="utf-8"))
        add(folder / "ubiquitous-language.md", md_glossary(glossary, names, diagrams), diagrams)
    if es is not None:
        diagrams = {}
        add(folder / "event-storming.md", md_event_storming(es, cmap, diagrams), diagrams)
    for d in sorted(p for p in folder.iterdir() if p.is_dir() and (p / "design.yaml").is_file()):
        diagrams = {}
        design = yaml.safe_load((d / "design.yaml").read_text(encoding="utf-8"))
        add(d / "design.md", md_design(design, diagrams, origins), diagrams)
    return views


def main(argv: list[str]) -> int:
    try:
        if len(argv) == 3 and argv[1] in VIEWS:
            sys.stdout.write(render(argv[1], Path(argv[2])))
            return 0
        flags = {a for a in argv[2:] if a.startswith("--")}
        folders = [a for a in argv[2:] if not a.startswith("--")]
        if len(folders) == 1 and argv[1] == "markdown" and flags <= {"--check", "--no-images"}:
            views = markdown_views(Path(folders[0]))
            if "--check" in flags:
                drift = [str(p) for p, text in views.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
                if "--no-images" not in flags:
                    drift += [f"{p.with_suffix('.svg')} (image missing: render it with mermaid-render.sh)" for p in views
                              if p.suffix == ".mmd" and not p.with_suffix(".svg").is_file()]
                print("\n".join(f"drift: {p}" for p in drift) or "ok")
                return 1 if drift else 0
            for path, text in views.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
                print(f"wrote {path}")
            if any(p.suffix == ".mmd" for p in views):
                print("images: render the .mmd files with mermaid-render.sh (for example: "
                      f"mermaid-render.sh {Path(folders[0]) / 'diagrams'})")
            return 0
    except (OSError, yaml.YAMLError, KeyError, TypeError) as exc:
        print(f"unreadable: {exc!r}", file=sys.stderr)
        return 2
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
