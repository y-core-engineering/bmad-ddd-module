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


if __name__ == "__main__":
    unittest.main()
