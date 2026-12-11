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
they cite that do not exist and whether they name the designs among their sources.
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
   "docs": [{"path", "cited", "unresolved": [...], "names_model": bool, "names_design": bool}],
   "delta": {"since": ref|null, "files": [...]}}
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

ENTRY = re.compile(r"^- \((\w+) by (\w+)\)\s*(.*)$")
MODEL_ID = re.compile(r"(?<![\w-])(?:BC\d+-(?:INV|AGG|C|E|P|R|M|H|U)\d+|BC\d+|CON\d+|[ACEGHPRSTX]\d+|K-\d+)(?![\w-])")
DOC_SUFFIXES = {".md", ".toml", ".yaml", ".yml"}
MODEL_FILES = ("context-map", "glossary", "event-storming", "ubiquitous-language", "workshop-brief")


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


def doc_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(f for f in p.rglob("*") if f.suffix in DOC_SUFFIXES and f.is_file()))
        elif p.is_file():
            files.append(p)
    return files


def scan_docs(paths: list[Path], ids: set[str], design_folders: list[str], root: Path) -> list[dict]:
    out = []
    for path in doc_files(paths):
        text = path.read_text(encoding="utf-8", errors="replace")
        cited = sorted(set(MODEL_ID.findall(text)))
        out.append({
            "path": rel(path, root),
            "cited": cited,
            "unresolved": [i for i in cited if i not in ids],
            "names_model": any(name in text for name in MODEL_FILES),
            "names_design": any(f"{folder}/design" in text for folder in design_folders),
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
        "docs": scan_docs(args.docs, ids, design_folders, root),
        "delta": delta(root, args.since, args.review_folder, [folder, *args.docs]),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
