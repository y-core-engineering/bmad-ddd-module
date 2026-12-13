#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""review_scan: the mechanical part of a domain model review.

Collects what has one right answer, so the reviewer reads for meaning instead of
counting: whether the installed module scripts match the module's own copy, the
memlog entries by type and author with every decision logged by the facilitator,
the design Commands that produce no Event, and for planning documents the model IDs
they cite that do not exist, whether they name the designs among their sources and
the lines that call a settled Hotspot open. When the documents hold a ticket tree, it
also lists the model elements no ticket cites and, per story, the security invariants of
the Commands and Events it builds that it does not cite. From the earlier reports it
lists every finding that no later report has settled.
It judges nothing; the reviewer decides what a count means.

Usage:
  review_scan.py --project-root <dir> --folder <domain model folder>
                 [--docs <file or folder> ...] [--since <git ref>] [--review-folder <dir>]

Without --since, the delta starts at the commit of the newest committed model-review-*.md
in --review-folder; when there is none, or no --review-folder, it is empty and "since" is
null. In folders given to --docs, .md, .toml and .yaml files are read, so a ticket tree's
tickets.toml counts as a document.

Output, one JSON object on stdout:
  {"install": {"version", "module_copy", "scripts": {name: "same|differs|missing"}, "consistent"},
   "memlogs": {path: {"counts": {"decision by user": n, ...}, "facilitator_decisions": [{"line", "text"}]}},
   "design_commands_without_events": [{"design", "command"}],
   "designs": [folder, ...],
   "decided_hotspots": {"big_picture": [{"id", "carried_by"}], <design folder>: [...]},
   "docs": [{"path", "cited", "unresolved": [...], "names_model": bool, "names_design": bool,
             "called_open": [{"line", "ids", "text"}]}],
   "ticket_coverage": null | {"commands": [{"id", "name", "elsewhere"}], "events": [...],
                              "security_invariants": [{"id", "name", "elsewhere"}],
                              "stories": [{"path", "security_invariants": [{"id", "name", "through"}]}]},
   "earlier_findings": [{"report", "id", "check", "severity", "where", "finding", "decision"}],
   "delta": {"since": ref|null, "files": [...]}}
"decided_hotspots" is the list the review's Hotspot coverage table has to hold, with the
"carried_by" of the model or null. "called_open" names decided or moot Hotspots and resolved gaps on a line that says open,
pending, unresolved or the like (English and German words only). "ticket_coverage" lists
what no file of the ticket tree cites (a tree is every folder with a tickets.toml);
"elsewhere" says whether another document, such as the PRD, cites it, which may be a
deferral. A Command counts as cited when a ticket cites it, the design Command made from
it, or every Event on its timeline rows. "stories" looks at each Markdown file beside a
tickets.toml whose frontmatter says "type: story": a security invariant is listed when it
names, in its rule or as its source, a Command or Event that the story's Requirements
section cites ("through"), and the story does not cite the invariant. Another story that
cites it does not help the one listed. A short form such as BC02-INV35/45 counts as both IDs.
"earlier_findings" comes from the model-review-*.md in --review-folder, drafts included. A
finding leaves the list when its report's Decisions accept it, or when a later report has a
row for it in its "## Earlier findings" table, since what is left of it is then a finding
of that report. "decision" is that of its own report, or null.
Exit 0 on success, 2 when the model folder does not exist.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

sys.dont_write_bytecode = True  # the skill folder belongs to the user's project
from check_review import EARLIER, parse_table, split_sections

ENTRY = re.compile(r"^- \((\w+) by (\w+)\)\s*(.*)$")
MODEL_ID = re.compile(r"(?<![\w-])(?:BC\d+-(?:INV|AGG|C|E|P|R|M|H|U)\d+|BC\d+|CON\d+|[ACEGHPRSTX]\d+|K-\d+)(?![\w-])")
SHORT_FORM = re.compile(r"(?<![\w-])((?:BC\d+-)?[A-Z]+)(\d+)((?:/\d+)+)(?![\w-])")
DOC_SUFFIXES = {".md", ".toml", ".yaml", ".yml"}
MODEL_FILES = ("context-map", "glossary", "event-storming", "ubiquitous-language", "workshop-brief")

SETTLED = {"decided", "moot", "resolved"}
CALLS_OPEN = re.compile(r"\b(?:open|pending|unresolved|undecided|unsettled|tbd|offen(?:e[nrms]?)?|"
                        r"ungeklärt\w*|unentschieden\w*|ausstehend\w*)\b(?!\s+host)", re.IGNORECASE)
CLAUSE = re.compile(r"(?<=[.;!?])\s+")


def collect_ids(node, out: set[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "id" and isinstance(value, str):
                out.add(value)
            elif isinstance(key, str) and re.fullmatch(r"BC\d+", key):
                out.add(key)
            collect_ids(value, out)
    elif isinstance(node, list):
        for item in node:
            collect_ids(item, out)


def load(path: Path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return None


def model_ids(folder: Path) -> set[str]:
    ids: set[str] = set()
    for path in sorted(folder.rglob("*.yaml")):
        collect_ids(load(path), ids)
    return ids


def designs(folder: Path) -> list[Path]:
    return sorted(p for p in folder.glob("*/design.yaml"))


def install(project_root: Path, skill_root: Path) -> dict:
    module = skill_root.parent / "bmod-ycore-ddd"
    result: dict = {"version": None, "module_copy": str(module), "scripts": {}, "consistent": False}
    try:
        bmod = tomllib.loads((module / "bmod.toml").read_text(encoding="utf-8"))["bmod"]
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        return result
    result["version"] = bmod.get("version")
    for entry in bmod.get("scripts", []):
        name = Path(entry).name
        source, installed = module / entry, project_root / "_bmad" / "ycore-ddd" / "scripts" / name
        if not installed.is_file():
            result["scripts"][name] = "missing"
        elif not source.is_file() or source.read_bytes() != installed.read_bytes():
            result["scripts"][name] = "differs"
        else:
            result["scripts"][name] = "same"
    result["consistent"] = bool(result["scripts"]) and all(v == "same" for v in result["scripts"].values())
    return result


def memlogs(folder: Path, root: Path) -> dict:
    out = {}
    for path in sorted(folder.rglob("*.memlog.md")):
        counts: dict[str, int] = {}
        facilitator = []
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            m = ENTRY.match(line)
            if not m:
                continue
            kind = f"{m.group(1)} by {m.group(2)}"
            counts[kind] = counts.get(kind, 0) + 1
            if m.group(1) == "decision" and m.group(2) == "facilitator":
                facilitator.append({"line": n, "text": m.group(3)[:200]})
        out[rel(path, root)] = {"counts": counts, "facilitator_decisions": facilitator}
    return out


def commands_without_events(folder: Path, root: Path) -> list[dict]:
    found = []
    for path in designs(folder):
        for command in (load(path) or {}).get("commands", []) or []:
            if isinstance(command, dict) and not command.get("events"):
                found.append({"design": rel(path, root), "command": command.get("id")})
    return found


def decided_hotspots(folder: Path) -> dict[str, list[dict]]:
    """The decided Hotspots per file, with the elements the model names as their carriers."""
    files = {"big_picture": folder / "event-storming.yaml", **{p.parent.name: p for p in designs(folder)}}
    return {name: [{"id": h.get("id"), "carried_by": h.get("carried_by")}
                   for h in (load(path) or {}).get("hotspots") or []
                   if isinstance(h, dict) and h.get("status") == "decided"]
            for name, path in files.items()}


def cited_ids(text: str) -> set[str]:
    """The model IDs of a text, a short form such as BC02-INV35/45 taken as both."""
    long = SHORT_FORM.sub(lambda m: " ".join(m[1] + n for n in [m[2], *m[3][1:].split("/")]), text)
    return set(MODEL_ID.findall(long))


def doc_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(f for f in p.rglob("*") if f.suffix in DOC_SUFFIXES and f.is_file()))
        elif p.is_file():
            files.append(p)
    return files


def settled_ids(folder: Path) -> set[str]:
    """Hotspots that are decided or moot and Big-Picture gaps that are resolved."""
    out = set()
    for path in [folder / "event-storming.yaml", *designs(folder)]:
        model = load(path) or {}
        for item in (model.get("hotspots") or []) + (model.get("big_picture_gaps") or []):
            if isinstance(item, dict) and item.get("status") in SETTLED:
                out.add(item.get("id"))
    return out


def called_open(text: str, settled: set[str]) -> list[dict]:
    found = []
    for n, line in enumerate(text.splitlines(), start=1):
        for clause in CLAUSE.split(line):
            ids = sorted(set(MODEL_ID.findall(clause)) & settled)
            if ids and CALLS_OPEN.search(clause):
                found.append({"line": n, "ids": ids, "text": clause.strip()[:200]})
    return found


def story_invariants(text: str, models: list[dict], refined_by: dict[str, set[str]]) -> list[dict]:
    """The security invariants that name a Command or Event of the story's requirements and that it does not cite."""
    requirements = split_sections(text).get("Requirements", text)
    built = {i for i in cited_ids(requirements) if re.fullmatch(r"(?:BC\d+-)?[CE]\d+", i)}
    built |= {d for i in built for d in refined_by.get(i, set())}
    cited, out = cited_ids(text), []
    for inv in (i for m in models for a in m.get("aggregates") or [] for i in a.get("invariants") or []):
        source = inv.get("source")
        named = cited_ids(f"{inv.get('rule', '')} {source.get('id', '') if isinstance(source, dict) else ''}")
        if inv.get("security") and inv["id"] not in cited and named & built:
            out.append({"id": inv["id"], "name": str(inv.get("rule", ""))[:200], "through": sorted(named & built)})
    return out


def is_story(path: Path, text: str) -> bool:
    front = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    return path.suffix == ".md" and bool(front and re.search(r"^type:\s*[\"']?story\b", front[1], re.MULTILINE))


def ticket_coverage(paths: list[Path], folder: Path, root: Path) -> dict | None:
    files = doc_files(paths)
    trees = [f.parent.resolve() for f in files if f.name == "tickets.toml"]
    if not trees:
        return None
    in_tree, elsewhere = set(), set()
    for f in files:
        cited = cited_ids(f.read_text(encoding="utf-8", errors="replace"))
        (in_tree if any(t in f.resolve().parents for t in trees) else elsewhere).update(cited)
    big = load(folder / "event-storming.yaml") or {}
    models = [load(p) or {} for p in designs(folder)]
    produces: dict[str, set[str]] = {}
    refined_by: dict[str, set[str]] = {}
    for row in big.get("timeline") or []:
        if row.get("command") and row.get("event"):
            produces.setdefault(row["command"], set()).add(row["event"])
    for command in (c for m in models for c in m.get("commands") or []):
        if command.get("from"):
            refined_by.setdefault(command["from"], set()).add(command["id"])

    def covered(i: str, cited: set[str]) -> bool:
        events = produces.get(i, set())
        return bool(({i} | refined_by.get(i, set())) & cited) or bool(events) and events <= cited

    def missing(items, label="name"):
        return [{"id": i["id"], "name": str(i.get(label, ""))[:200], "elsewhere": covered(i["id"], elsewhere)}
                for i in items if not covered(i["id"], in_tree)]

    stories = []
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        if any(t in f.resolve().parents for t in trees) and is_story(f, text):
            lacking = story_invariants(text, models, refined_by)
            if lacking:
                stories.append({"path": rel(f, root), "security_invariants": lacking})

    return {
        "commands": missing(big.get("commands") or []),
        "events": missing([*(big.get("events") or []),
                           *(e for m in models for e in m.get("events") or [] if e["id"].startswith("BC"))]),
        "security_invariants": missing([i for m in models for a in m.get("aggregates") or []
                                        for i in a.get("invariants") or [] if i.get("security")], label="rule"),
        "stories": stories,
    }


def earlier_findings(review_folder: Path | None) -> list[dict]:
    """The findings of the earlier reports that no later one has taken up and the user has not accepted."""
    if review_folder is None or not review_folder.is_dir():
        return []
    found, settled = [], set()
    for path in sorted(review_folder.glob("model-review-*.md")):
        sections = split_sections(path.read_text(encoding="utf-8", errors="replace"))
        table = lambda name: [dict(zip(header, r)) for header, rows in [parse_table(sections.get(name, ""))]
                              for r in rows]
        decisions = {m[0]: row.get("Decision", "").lower() for row in table("Decisions")
                     if (m := re.search(r"MR-\d+", row.get("Finding", "")))}
        for row in table(EARLIER):
            settled.add((Path(row.get("Report", "")).stem, row.get("ID", "")))
        for row in table("Findings"):
            fid = row.get("ID", "")
            if re.fullmatch(r"MR-\d+", fid) and decisions.get(fid) != "accept":
                found.append({"report": path.stem, "id": fid, "check": row.get("Check", ""),
                              "severity": row.get("Severity", "").lower(), "where": row.get("Where", ""),
                              "finding": row.get("Finding", ""), "decision": decisions.get(fid)})
    return [f for f in found if (f["report"], f["id"]) not in settled]


def scan_docs(paths: list[Path], ids: set[str], settled: set[str], design_folders: list[str],
              root: Path) -> list[dict]:
    out = []
    for path in doc_files(paths):
        text = path.read_text(encoding="utf-8", errors="replace")
        cited = sorted(cited_ids(text))
        out.append({
            "path": rel(path, root),
            "cited": cited,
            "unresolved": [i for i in cited if i not in ids],
            "names_model": any(name in text for name in MODEL_FILES),
            "names_design": any(f"{folder}/design" in text for folder in design_folders),
            "called_open": called_open(text, settled),
        })
    return out


def git(root: Path, *args: str) -> str | None:
    proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def delta(root: Path, since: str | None, review_folder: Path | None, paths: list[Path]) -> dict:
    if since is None and review_folder is not None and review_folder.is_dir():
        committed = []
        for report in review_folder.glob("model-review-*.md"):
            stamp = git(root, "log", "-1", "--format=%ct %h", "--", str(report))
            if stamp:
                seconds, short = stamp.split()
                committed.append((int(seconds), short))
        since = max(committed)[1] if committed else None
    if not since:
        return {"since": None, "files": []}
    listed = git(root, "diff", "--name-only", f"{since}..HEAD", "--", *map(str, paths))
    return {"since": since, "files": listed.splitlines() if listed else []}


def rel(path: Path, root: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve()))
    except ValueError:
        return str(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--folder", required=True, type=Path, help="domain model folder")
    parser.add_argument("--docs", nargs="*", default=[], type=Path, help="planning documents or folders")
    parser.add_argument("--since", help="git ref the delta starts at")
    parser.add_argument("--review-folder", type=Path, help="folder of earlier model-review reports")
    args = parser.parse_args()
    root, folder = args.project_root, args.folder
    if not folder.is_dir():
        print(json.dumps({"error": f"model folder not found: {folder}"}))
        return 2
    ids = model_ids(folder)
    design_folders = [p.parent.name for p in designs(folder)]
    result = {
        "install": install(root, Path(__file__).resolve().parents[1]),
        "memlogs": memlogs(folder, root),
        "design_commands_without_events": commands_without_events(folder, root),
        "designs": design_folders,
        "decided_hotspots": decided_hotspots(folder),
        "docs": scan_docs(args.docs, ids, settled_ids(folder), design_folders, root),
        "ticket_coverage": ticket_coverage(args.docs, folder, root),
        "earlier_findings": earlier_findings(args.review_folder),
        "delta": delta(root, args.since, args.review_folder, [folder, *args.docs]),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
