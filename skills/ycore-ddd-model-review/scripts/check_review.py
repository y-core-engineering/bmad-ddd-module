#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""check_review: structure check and tally of a domain model review report.

Reads the report written by references/review.md and verifies what has one right
answer: the required sections exist, the findings table has its columns, every
finding has ID, check 1-7, severity, cause, decides and non-empty where, evidence,
finding and next step, every finding with cause "module" is named under "Module
gaps", and every check 1-7 has findings or is named under "Checked and sound" or
"Not checked". Whether a finding is right stays with the reader.

Usage:
  check_review.py --report <report.md> [--scan <review_scan.json>] [--require-decisions]

With --scan, and a report in mode "model" or "all", it also checks the "## Hotspot
coverage" table: one row for every decided Hotspot the scan lists (the Big Picture's and
those of the design the report's "context" names, or of every design), a Verdict of
"carried", "partly", "missing" or "none needed", the elements under "Carried by", and for
"partly" and "missing" a finding of the report. In every mode it checks the "## Earlier
findings" table: one row for every finding the scan lists from earlier reports, a Verdict of
"fixed", "partly", "open" or "obsolete" with its evidence, and for "partly" and "open" the
finding of this report that carries what is left. A finding of Check 7 needs no row in mode
"model", which reads no documents, nor does one about a design other than the report's
"context".

With --require-decisions it also checks the "## Decisions" table the skill adds after
the user has decided: every high and medium finding whose Decides is "user" has a row
whose Decision is "fix", "accept" or "leave open" and whose Follow-up is not empty, and
the frontmatter says "status: final".

Output, one JSON object on stdout:
  {"ok": bool, "sections_missing": [...], "columns_missing": [...],
   "findings": [{"id", "row", "problems": [...]}, ...]   (only rows with problems),
   "checks_unaccounted": [int, ...], "module_gaps_missing": [ids],
   "hotspot_coverage": [problem, ...] (with --scan, mode model or all),
   "earlier_findings": [problem, ...] (with --scan),
   "decisions_missing": [ids] (with --require-decisions),
   "tally": {"total", "by_check": {...}, "by_severity": {...}, "by_cause": {...}}}
Exit 0 when no gaps, 1 when gaps were found, 2 when the report cannot be read.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = ["Frame", "Findings", "Checked and sound", "Not checked", "Module gaps", "Tally"]
COLUMNS = ["ID", "Check", "Severity", "Cause", "Where", "Evidence", "Finding", "Decides", "Next step"]
CHECKS = range(1, 8)
SEVERITIES = ("high", "medium", "low")
CAUSES = ("model", "document", "process", "module")
DECIDERS = ("user", "agent")
DECISIONS = ("fix", "accept", "leave open")
COVERAGE = "Hotspot coverage"
COVERAGE_COLUMNS = ["Hotspot", "Carried by", "Verdict", "Finding"]
VERDICTS = ("carried", "partly", "missing", "none needed")
EARLIER = "Earlier findings"
EARLIER_COLUMNS = ["Report", "ID", "Verdict", "Evidence", "Finding"]
EARLIER_VERDICTS = ("fixed", "partly", "open", "obsolete")
CHECK_LABEL = re.compile(r"^\s*(?:[-*]\s*|#+\s*)?check\s*([1-7])\b", re.IGNORECASE | re.MULTILINE)


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current, lines = None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if current is not None:
                sections[current] = "\n".join(lines)
            current, lines = m.group(1), []
        elif current is not None:
            lines.append(line)
    if current is not None:
        sections[current] = "\n".join(lines)
    return sections


def cells(line: str) -> list[str]:
    inner = line.strip().removeprefix("|").removesuffix("|")
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", inner)]


def parse_table(body: str) -> tuple[list[str], list[list[str]]]:
    rows = [line for line in body.splitlines() if line.strip().startswith("|")]
    if not rows:
        return [], []
    header = cells(rows[0])
    data = [cells(r) for r in rows[1:] if not re.fullmatch(r"[\s|:\-]+", r)]
    return header, data


def front_matter(text: str) -> dict[str, str]:
    front = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    return dict(re.findall(r"^(\w+):\s*(\S+)", front.group(1), re.MULTILINE)) if front else {}


def check_coverage(body: str, decided: dict[str, list[dict]], context: str | None, findings: set[str]) -> list[str]:
    """Problems of the Hotspot coverage table against the decided Hotspots of the scan."""
    expected = [h["id"] for name, hotspots in decided.items()
                if name == "big_picture" or not context or name == context for h in hotspots]
    header, rows = parse_table(body)
    if not expected and not rows:
        return []
    missing = [c for c in COVERAGE_COLUMNS if c not in header]
    if missing:
        return [f"section '{COVERAGE}' needs a table with the columns {', '.join(COVERAGE_COLUMNS)}"]
    problems, seen = [], set()
    for r in rows:
        cell = dict(zip(header, r))
        hid, verdict = cell["Hotspot"], cell.get("Verdict", "").lower()
        if hid in seen:
            problems.append(f"{hid} has more than one row")
        seen.add(hid)
        if hid not in expected:
            problems.append(f"{hid} is no decided Hotspot of the scan")
        if verdict not in VERDICTS:
            problems.append(f"{hid}: verdict '{cell.get('Verdict', '')}' is not {', '.join(VERDICTS)}")
        if verdict in ("carried", "partly") and cell.get("Carried by", "") in ("", "-", "—"):
            problems.append(f"{hid} is {verdict} but names no element")
        named = set(re.findall(r"MR-\d+", cell.get("Finding", "")))
        if verdict in ("partly", "missing") and not named & findings:
            problems.append(f"{hid} is {verdict} but names no finding of this report")
    absent = [h for h in expected if h not in seen]
    if absent:
        problems.append(f"no row for {', '.join(absent)}")
    return problems


def check_earlier(body: str, scan: dict, mode: str | None, context: str | None, findings: set[str]) -> list[str]:
    """Problems of the Earlier findings table against the unsettled findings of the earlier reports."""
    others = [d for d in scan.get("designs", []) if d != context] if context else []
    known = {(f["report"], f["id"]) for f in scan["earlier_findings"]}
    expected = [(f["report"], f["id"]) for f in scan["earlier_findings"]
                if not (mode == "model" and f["check"] == "7") 
                and (context and context in f["where"] or not any(d in f["where"] for d in others))]
    header, rows = parse_table(body)
    if not expected and not rows:
        return []
    if [c for c in EARLIER_COLUMNS if c not in header]:
        return [f"section '{EARLIER}' needs a table with the columns {', '.join(EARLIER_COLUMNS)}"]
    problems, seen = [], set()
    for r in rows:
        cell = dict(zip(header, r))
        key = (Path(cell["Report"]).stem, cell.get("ID", ""))
        name, verdict = " ".join(key), cell.get("Verdict", "").lower()
        if key in seen:
            problems.append(f"{name} has more than one row")
        seen.add(key)
        if key not in known:
            problems.append(f"{name} is no unsettled finding of the scan")
        if verdict not in EARLIER_VERDICTS:
            problems.append(f"{name}: verdict '{cell.get('Verdict', '')}' is not {', '.join(EARLIER_VERDICTS)}")
        if cell.get("Evidence", "") in ("", "-", "—"):
            problems.append(f"{name} names no evidence")
        if verdict in ("partly", "open") and not set(re.findall(r"MR-\d+", cell.get("Finding", ""))) & findings:
            problems.append(f"{name} is {verdict} but names no finding of this report")
    absent = [" ".join(k) for k in expected if k not in seen]
    if absent:
        problems.append(f"no row for {', '.join(absent)}")
    return problems


def check(report: Path, require_decisions: bool = False, scan: dict | None = None) -> dict:
    text = report.read_text(encoding="utf-8")
    sections = split_sections(text)
    front = front_matter(text)
    result: dict = {
        "sections_missing": [s for s in REQUIRED_SECTIONS if s not in sections],
        "columns_missing": [],
        "findings": [],
        "checks_unaccounted": [],
        "module_gaps_missing": [],
    }
    tally = {"total": 0, "by_check": {str(n): 0 for n in CHECKS},
             "by_severity": {s: 0 for s in SEVERITIES}, "by_cause": {c: 0 for c in CAUSES}}

    header, rows = parse_table(sections.get("Findings", ""))
    if rows or header:
        result["columns_missing"] = [c for c in COLUMNS if c not in header]
    col = {name: header.index(name) for name in COLUMNS if name in header}
    seen: set[str] = set()
    checks_found: set[int] = set()
    module_ids: list[str] = []
    weighty: list[str] = []

    for i, row in enumerate(rows, start=1):
        get = lambda name: row[col[name]] if name in col and col[name] < len(row) else ""
        problems = []
        if len(row) != len(header):
            problems.append(f"row has {len(row)} cells, header {len(header)}")
        fid = get("ID")
        if not re.fullmatch(r"MR-\d+", fid):
            problems.append(f"ID '{fid}' is not MR-<n>")
        elif fid in seen:
            problems.append(f"ID {fid} repeated")
        seen.add(fid)

        chk = get("Check")
        if chk.isdigit() and int(chk) in CHECKS:
            checks_found.add(int(chk))
            tally["by_check"][chk] += 1
        else:
            problems.append(f"check '{chk}' is not 1-7")

        sev = get("Severity").lower()
        if sev in SEVERITIES:
            tally["by_severity"][sev] += 1
        else:
            problems.append(f"severity '{get('Severity')}' is not high, medium or low")

        cause = get("Cause").lower()
        if cause in CAUSES:
            tally["by_cause"][cause] += 1
            if cause == "module":
                module_ids.append(fid)
        else:
            problems.append(f"cause '{get('Cause')}' is not model, document, process or module")

        decides = get("Decides").lower()
        if decides not in DECIDERS:
            problems.append(f"decides '{get('Decides')}' is not user or agent")
        elif decides == "user" and sev in ("high", "medium"):
            weighty.append(fid)

        for name in ("Where", "Evidence", "Finding", "Next step"):
            if not get(name) or get(name) in ("-", "—"):
                problems.append(f"{name.lower()} empty")

        tally["total"] += 1
        if problems:
            result["findings"].append({"id": fid, "row": i, "problems": problems})

    mentioned = {int(m) for key in ("Checked and sound", "Not checked")
                 for m in CHECK_LABEL.findall(sections.get(key, ""))}
    result["checks_unaccounted"] = [n for n in CHECKS if n not in checks_found and n not in mentioned]
    gaps_text = sections.get("Module gaps", "")
    result["module_gaps_missing"] = [fid for fid in module_ids
                                     if not re.search(rf"(?<![\w-]){re.escape(fid)}(?!\d)", gaps_text)]
    result["tally"] = tally

    if scan is not None and front.get("mode") in ("model", "all"):
        result["hotspot_coverage"] = check_coverage(sections.get(COVERAGE, ""), scan.get("decided_hotspots", {}),
                                                    front.get("context"), seen)

    if scan is not None and "earlier_findings" in scan:
        result["earlier_findings"] = check_earlier(sections.get(EARLIER, ""), scan, front.get("mode"),
                                                   front.get("context"), seen)

    if require_decisions:
        d_header, d_rows = parse_table(sections.get("Decisions", ""))
        decided = set()
        for r in d_rows:
            cell = dict(zip(d_header, r))
            found = re.search(r"MR-\d+", cell.get("Finding", ""))
            if found and cell.get("Decision", "").lower() in DECISIONS and cell.get("Follow-up"):
                decided.add(found.group(0))
        result["decisions_missing"] = [fid for fid in weighty if fid not in decided]
        if front.get("status") != "final":
            result["decisions_missing"].append("status: final")

    result["ok"] = not (result["sections_missing"] or result["columns_missing"] or result["findings"]
                        or result["checks_unaccounted"] or result["module_gaps_missing"]
                        or result.get("hotspot_coverage") or result.get("earlier_findings")
                        or result.get("decisions_missing"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--report", required=True, type=Path, help="report markdown file")
    parser.add_argument("--scan", type=Path, help="JSON of review_scan.py, to check the Hotspot coverage and Earlier findings tables")
    parser.add_argument("--require-decisions", action="store_true",
                        help="also require a decision for every high and medium finding the user decides")
    args = parser.parse_args()
    if not args.report.is_file():
        print(json.dumps({"ok": False, "error": f"report not found: {args.report}"}))
        return 2
    scan = None
    if args.scan:
        try:
            scan = json.loads(args.scan.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(json.dumps({"ok": False, "error": f"scan cannot be read: {e}"}))
            return 2
    result = check(args.report, args.require_decisions, scan)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
