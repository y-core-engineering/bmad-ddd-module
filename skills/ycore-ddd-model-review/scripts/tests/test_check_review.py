import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check_review.py"

HEADER = ("| ID | Check | Severity | Cause | Where | Evidence | Finding | Decides | Next step |\n"
          "|---|---|---|---|---|---|---|---|---|\n")
ROW_HIGH = "| MR-1 | 2 | high | model | design.yaml BC02-M11 | BC02-H26 decided | no invariant | user | design-level revision |\n"
ROW_MODULE = "| MR-2 | 6 | medium | module | design.yaml BC02-C29 | memlog line 22 | forced command | user | issue for the module |\n"
ROW_AGENT = "| MR-3 | 7 | low | document | prd.md UJ-1 | H12 cited for H06 | wrong ID | agent | John updates the PRD |\n"


def report(rows: str, sound: str = "Check 1: validator ok.\nCheck 3: consistent.\nCheck 4: names fit.\nCheck 5: provenance ok.",
           not_checked: str = "none", gaps: str = "- MR-2: validator forces a command per event",
           extra: str = "", status: str = "draft") -> str:
    return (f"---\nstatus: {status}\nmode: all\n---\n# Review\n\n## Frame\nmode all\n\n## Findings\n{HEADER}{rows}\n"
            f"## Checked and sound\n{sound}\n\n## Not checked\n{not_checked}\n\n"
            f"## Module gaps\n{gaps}\n\n## Tally\n{extra}")


class CheckReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_on(self, text: str, *extra: str):
        path = self.root / "review.md"
        path.write_text(text)
        proc = subprocess.run([sys.executable, str(SCRIPT), "--report", str(path), *extra],
                              capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_clean_report_tallies(self):
        code, out = self.run_on(report(ROW_HIGH + ROW_MODULE + ROW_AGENT))
        self.assertEqual(code, 0, out)
        self.assertEqual(out["tally"]["total"], 3)
        self.assertEqual(out["tally"]["by_cause"], {"model": 1, "document": 1, "process": 0, "module": 1})
        self.assertEqual(out["tally"]["by_severity"]["high"], 1)

    def test_bad_values_are_named(self):
        row = "| X-1 | 9 | urgent | code | | | x | everyone | |\n"
        code, out = self.run_on(report(row, gaps="none"))
        self.assertEqual(code, 1)
        problems = " ".join(out["findings"][0]["problems"])
        for part in ("not MR-", "not 1-7", "not high", "not model", "not user", "where empty",
                     "evidence empty", "next step empty"):
            self.assertIn(part, problems)

    def test_checks_must_be_accounted_for(self):
        code, out = self.run_on(report(ROW_HIGH, sound="Check 1: ok.", gaps="none"))
        self.assertEqual(code, 1)
        self.assertEqual(out["checks_unaccounted"], [3, 4, 5, 6, 7])

    def test_module_finding_must_appear_under_module_gaps(self):
        code, out = self.run_on(report(ROW_HIGH + ROW_MODULE + ROW_AGENT, gaps="none"))
        self.assertEqual(code, 1)
        self.assertEqual(out["module_gaps_missing"], ["MR-2"])

    def test_missing_section(self):
        text = report(ROW_HIGH + ROW_MODULE + ROW_AGENT).replace("## Module gaps", "## Gaps")
        code, out = self.run_on(text)
        self.assertEqual(code, 1)
        self.assertIn("Module gaps", out["sections_missing"])

    def test_decisions_required_for_weighty_user_findings_only(self):
        decisions = ("\n## Decisions\n| Finding | Decision | Follow-up |\n|---|---|---|\n"
                     "| MR-1 | fix | design-level revision of BC02 |\n")
        code, out = self.run_on(report(ROW_HIGH + ROW_MODULE + ROW_AGENT, extra=decisions), "--require-decisions")
        self.assertEqual(code, 1)
        self.assertEqual(out["decisions_missing"], ["MR-2", "status: final"])
        decisions += "| MR-2 | accept | reported to the module |\n"
        code, out = self.run_on(report(ROW_HIGH + ROW_MODULE + ROW_AGENT, extra=decisions, status="final"),
                                "--require-decisions")
        self.assertEqual(code, 0, out)

    def test_decision_cell_may_carry_a_label_and_status_counts_only_in_frontmatter(self):
        decisions = ("\n## Decisions\n| Finding | Decision | Follow-up |\n|---|---|---|\n"
                     "| MR-1 (missing invariant) | fix | revision |\n| MR-2 | accept | issue |\n"
                     "status: final\n")
        code, out = self.run_on(report(ROW_HIGH + ROW_MODULE + ROW_AGENT, extra=decisions), "--require-decisions")
        self.assertEqual(out["decisions_missing"], ["status: final"])

    def test_tally_section_is_required(self):
        text = report(ROW_HIGH + ROW_MODULE + ROW_AGENT).replace("## Tally", "## Count")
        code, out = self.run_on(text)
        self.assertIn("Tally", out["sections_missing"])

    def test_missing_report_exits_2(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--report", str(self.root / "nope.md")],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


    SCAN = {"decided_hotspots": {"big_picture": [{"id": "H01", "carried_by": None}],
                                 "bc01-ordering": [{"id": "BC01-H01", "carried_by": ["BC01-INV01"]}],
                                 "bc02-billing": [{"id": "BC02-H01", "carried_by": None}]}}

    def coverage(self, rows: str, context: str = "bc01-ordering", mode: str = "model", scan: dict | None = None):
        path = self.root / "scan.json"
        path.write_text(json.dumps(scan or self.SCAN))
        table = f"\n## Hotspot coverage\n| Hotspot | Carried by | Verdict | Finding |\n|---|---|---|---|\n{rows}" if rows else ""
        text = report(ROW_HIGH, sound="Check 1, 3: ok.\nCheck 1: ok\nCheck 3: ok\nCheck 4: ok\nCheck 5: ok\nCheck 6: ok",
                      not_checked="Check 7: no documents", gaps="none", extra=table)
        text = text.replace("mode: all", f"mode: {mode}" + (f"\ncontext: {context}" if context else ""), 1)
        return self.run_on(text, "--scan", str(path))

    def test_a_row_per_decided_hotspot_of_big_picture_and_context_is_complete(self):
        code, out = self.coverage("| H01 | E01, P01 | carried | - |\n| BC01-H01 | BC01-INV01 | partly | MR-1 |\n")
        self.assertEqual((code, out["hotspot_coverage"]), (0, []), out)

    def test_a_hotspot_without_a_row_is_named(self):
        code, out = self.coverage("| H01 | E01 | carried | - |\n", context="")
        self.assertEqual(code, 1)
        self.assertEqual(out["hotspot_coverage"], ["no row for BC01-H01, BC02-H01"])

    def test_a_missing_table_is_a_gap_in_model_mode_only(self):
        self.assertIn("needs a table", self.coverage("")[1]["hotspot_coverage"][0])
        code, out = self.coverage("", mode="planning")
        self.assertEqual(code, 0, out)
        self.assertNotIn("hotspot_coverage", out)

    def test_coverage_rows_need_element_verdict_and_finding(self):
        found = " ".join(self.coverage("| H01 | - | carried | - |\n| BC01-H01 | x | perhaps | - |\n"
                                       "| BC01-H01 | x | partly | MR-9 |\n| H77 | - | missing | MR-1 |\n")[1]["hotspot_coverage"])
        for part in ("H01 is carried but names no element", "verdict 'perhaps'", "BC01-H01 has more than one row",
                     "BC01-H01 is partly but names no finding", "H77 is no decided Hotspot"):
            self.assertIn(part, found)

    OLD = {"designs": ["bc01-ordering", "bc02-billing"], "earlier_findings": [
        {"report": "model-review-a", "id": "MR-1", "check": "2", "where": "bc02-billing/design.yaml"},
        {"report": "model-review-a", "id": "MR-2", "check": "7", "where": "prd.md"}]}

    def earlier(self, rows: str, mode: str = "planning", context: str = ""):
        path = self.root / "scan.json"
        path.write_text(json.dumps(self.OLD))
        table = ("\n## Earlier findings\n| Report | ID | Verdict | Evidence | Finding |\n|---|---|---|---|---|\n" + rows) if rows else ""
        text = report(ROW_HIGH + ROW_MODULE + ROW_AGENT, extra=table)
        text = text.replace("mode: all", f"mode: {mode}" + (f"\ncontext: {context}" if context else ""), 1)
        code, out = self.run_on(text, "--scan", str(path))
        return code, out["earlier_findings"]

    def test_every_earlier_finding_needs_a_row(self):
        self.assertIn("needs a table", self.earlier("")[1][0])
        self.assertEqual(self.earlier("| model-review-a.md | MR-1 | fixed | BC02-INV03 | - |\n"),
                         (1, ["no row for model-review-a MR-2"]))
        self.assertEqual(self.earlier("| model-review-a | MR-1 | fixed | BC02-INV03 | - |\n"
                                      "| model-review-a | MR-2 | partly | prd.md R2 | MR-3 |\n"), (0, []))

    def test_earlier_rows_need_verdict_evidence_and_finding(self):
        found = " ".join(self.earlier("| model-review-a | MR-1 | done | - | - |\n| model-review-a | MR-2 | open | prd.md | - |\n"
                                      "| model-review-a | MR-2 | open | prd.md | MR-1 |\n| model-review-b | MR-9 | fixed | x | - |\n")[1])
        for part in ("verdict 'done'", "MR-1 names no evidence", "MR-2 is open but names no finding",
                     "MR-2 has more than one row", "model-review-b MR-9 is no unsettled finding"):
            self.assertIn(part, found)

    def test_a_model_run_owes_no_row_for_documents_or_another_design(self):
        self.assertEqual(self.earlier("", mode="model", context="bc01-ordering"), (0, []))
        self.assertIn("needs a table", self.earlier("", mode="model", context="bc02-billing")[1][0])

    def test_an_unreadable_scan_is_an_error(self):
        self.assertEqual(self.run_on(report(ROW_HIGH), "--scan", str(self.root / "none.json"))[0], 2)


if __name__ == "__main__":
    unittest.main()
