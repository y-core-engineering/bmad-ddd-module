import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "review_scan.py"

MEMLOG = """---
topic: x
---

- (decision by user) Scope ends at E03
- (decision by facilitator) H02 decided: isolation per run
- (change by facilitator) renamed A01
- (decision by facilitator) H03 decided: retry
"""


class ReviewScanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        skills = self.root / "skills"
        self.script = skills / "ycore-ddd-model-review" / "scripts" / "review_scan.py"
        self.script.parent.mkdir(parents=True)
        shutil.copy(SCRIPT, self.script)
        shutil.copy(SCRIPT.with_name("check_review.py"), self.script.parent)
        module = skills / "bmod-ycore-ddd"
        (module / "scripts").mkdir(parents=True)
        (module / "bmod.toml").write_text('[bmod]\nversion = "9.9.9"\nscripts = ["scripts/validate.py"]\n')
        (module / "scripts" / "validate.py").write_text("print('v')\n")
        installed = self.root / "_bmad" / "ycore-ddd" / "scripts"
        installed.mkdir(parents=True)
        (installed / "validate.py").write_text("print('v')\n")
        self.model = self.root / "docs" / "ddd"
        (self.model / "bc01-ordering").mkdir(parents=True)
        (self.model / "event-storming.yaml").write_text(
            "events:\n  - {id: E01, name: Order placed, context: BC01}\n"
            "hotspots:\n  - {id: H02, question: q, status: decided, decision: d}\n")
        (self.model / "context-map.yaml").write_text(
            "contexts:\n  - {id: BC01, name: Ordering}\nedges:\n  - {id: K-01, upstream: BC01, downstream: X01}\n")
        (self.model / "bc01-ordering" / "design.yaml").write_text(
            "commands:\n  - {id: BC01-C01, name: Place, events: [E01]}\n"
            "  - {id: BC01-C02, name: Abort, events: []}\n  - {id: BC01-C03, name: Hold}\n")
        (self.model / "big-picture.memlog.md").write_text(MEMLOG)
        self.docs = self.root / "out"
        self.docs.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_scan(self, *extra: str) -> dict:
        proc = subprocess.run([sys.executable, str(self.script), "--project-root", str(self.root),
                               "--folder", str(self.model), *extra], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_installed_scripts_match_the_module_copy(self):
        out = self.run_scan()
        self.assertEqual(out["install"]["version"], "9.9.9")
        self.assertEqual(out["install"]["scripts"], {"validate.py": "same"})
        self.assertTrue(out["install"]["consistent"])

    def test_a_hand_patched_script_is_reported(self):
        (self.root / "_bmad" / "ycore-ddd" / "scripts" / "validate.py").write_text("print('patched')\n")
        out = self.run_scan()
        self.assertEqual(out["install"]["scripts"]["validate.py"], "differs")
        self.assertFalse(out["install"]["consistent"])

    def test_memlog_counts_and_facilitator_decisions(self):
        log = self.run_scan()["memlogs"]["docs/ddd/big-picture.memlog.md"]
        self.assertEqual(log["counts"], {"decision by user": 1, "decision by facilitator": 2,
                                         "change by facilitator": 1})
        self.assertEqual([d["line"] for d in log["facilitator_decisions"]], [6, 8])

    def test_decided_hotspots_are_listed_per_file_with_their_carriers(self):
        (self.model / "bc01-ordering" / "design.yaml").write_text(
            "hotspots:\n  - {id: BC01-H01, status: decided, decision: d, carried_by: [BC01-INV01]}\n"
            "  - {id: BC01-H02, status: deferred}\n")
        self.assertEqual(self.run_scan()["decided_hotspots"], {
            "big_picture": [{"id": "H02", "carried_by": None}],
            "bc01-ordering": [{"id": "BC01-H01", "carried_by": ["BC01-INV01"]}]})

    def test_design_commands_without_events(self):
        found = self.run_scan()["design_commands_without_events"]
        self.assertEqual([f["command"] for f in found], ["BC01-C02", "BC01-C03"])

    def test_doc_ids_that_do_not_exist_and_missing_design_source(self):
        (self.docs / "prd.md").write_text(
            "---\nsources:\n  - docs/ddd/event-storming.md\n---\nE01 and H02 and E99 via K-01; INV-1 and OKR-1 stay local; BC01-C09.\n")
        (self.docs / "ux.md").write_text("Built from docs/ddd/bc01-ordering/design.md: BC01-C01.\n")
        docs = {d["path"]: d for d in self.run_scan("--docs", str(self.docs))["docs"]}
        prd, ux = docs["out/prd.md"], docs["out/ux.md"]
        self.assertEqual(prd["unresolved"], ["BC01-C09", "E99"])
        self.assertIn("K-01", prd["cited"])
        self.assertNotIn("INV-1", prd["cited"])
        self.assertTrue(prd["names_model"])
        self.assertFalse(prd["names_design"])
        self.assertTrue(ux["names_design"])
        self.assertEqual(ux["unresolved"], [])

    def test_ticket_metadata_counts_and_ids_without_padding(self):
        (self.docs / "tickets").mkdir()
        (self.docs / "tickets" / "tickets.toml").write_text('[[epic]]\nid = 1\ncovers = ["E01", "H2"]\n')
        (self.docs / "rules.md").write_text("CON07 and BC1 are cited.\n")
        docs = {d["path"]: d for d in self.run_scan("--docs", str(self.docs))["docs"]}
        self.assertEqual(docs["out/tickets/tickets.toml"]["unresolved"], ["H2"])
        self.assertEqual(docs["out/rules.md"]["unresolved"], ["BC1", "CON07"])

    def scan_doc(self, text: str) -> dict:
        (self.docs / "prd.md").write_text(text)
        return self.run_scan("--docs", str(self.docs))["docs"][0]

    def test_a_settled_hotspot_called_open_is_listed(self):
        found = self.scan_doc("# Notes\n- The limit is still open (H02); later.\n- Das ist domain-offen (H02).\n")
        self.assertEqual([(f["line"], f["ids"]) for f in found["called_open"]], [(2, ["H02"]), (3, ["H02"])])

    def test_open_in_another_clause_or_on_an_open_hotspot_is_not_listed(self):
        (self.model / "event-storming.yaml").write_text(
            "hotspots:\n  - {id: H02, question: q, status: decided, decision: d}\n"
            "  - {id: H03, question: q, status: open}\n")
        found = self.scan_doc("H02 is decided; the number is open.\nH03 is open.\nOpen Host Service (H02).\n"
                              "The gate opens after H02.\nS03 is open_for_spec (H02).\n")
        self.assertEqual(found["called_open"], [])

    def write_tree(self, story: str, prd: str = "") -> dict:
        (self.model / "event-storming.yaml").write_text(
            "commands:\n  - {id: C01, name: Place order}\n  - {id: C02, name: Cancel order}\n"
            "  - {id: C03, name: Hold order}\n"
            "events:\n  - {id: E01, name: Order placed}\n  - {id: E02, name: Order cancelled}\n"
            "timeline:\n  - {command: C01, event: E01}\n  - {command: C02, event: E02}\n")
        (self.model / "bc01-ordering" / "design.yaml").write_text(
            "commands:\n  - {id: BC01-C03, name: Hold, from: C03, events: [BC01-E01]}\n"
            "events:\n  - {id: E01, name: Order placed}\n  - {id: BC01-E01, name: Order held}\n"
            "aggregates:\n  - id: BC01-AGG01\n    invariants:\n"
            "      - {id: BC01-INV01, rule: Only the owner cancels, security: true}\n"
            "      - {id: BC01-INV02, rule: Total is the sum, security: false}\n")
        (self.docs / "initiative.md").write_text(prd)
        tickets = self.docs / "tickets" / "epic-a" / "tickets"
        tickets.mkdir(parents=True)
        (tickets / "tickets.toml").write_text("next_id = 2\n")
        (tickets / "story-a.md").write_text(story)
        return self.run_scan("--docs", str(self.docs))["ticket_coverage"]

    def test_ticket_coverage_lists_what_no_ticket_cites(self):
        out = self.write_tree("E01 and BC01-C03.", prd="Later: C02 and BC01-INV01.")
        self.assertEqual(out["commands"], [{"id": "C02", "name": "Cancel order", "elsewhere": True}])
        self.assertEqual([(e["id"], e["elsewhere"]) for e in out["events"]], [("E02", False), ("BC01-E01", False)])
        self.assertEqual(out["security_invariants"],
                         [{"id": "BC01-INV01", "name": "Only the owner cancels", "elsewhere": True}])

    def test_ticket_coverage_is_empty_when_all_is_cited(self):
        out = self.write_tree("E01, E02, BC01-C03, BC01-E01, BC01-INV01.")
        self.assertEqual(out, {"commands": [], "events": [], "security_invariants": [], "stories": []})

    def story(self, requirements: str, rest: str = "", kind: str = "story") -> list[dict]:
        self.write_tree("")
        design = self.model / "bc01-ordering" / "design.yaml"
        design.write_text(design.read_text().replace("rule: Only the owner cancels,", "rule: Only the owner cancels (C02/E02),")
                          + "      - {id: BC01-INV03, rule: A hold ends by itself, security: true, source: {id: BC01-C03}}\n")
        (self.docs / "tickets" / "epic-a" / "tickets" / "story-a.md").write_text(
            f"---\ntype: {kind}\n---\n# S\n\n## Requirements\n{requirements}\n\n## Invariants & Boundaries\n{rest}\n")
        (self.docs / "tickets" / "epic-a" / "tickets" / "story-b.md").write_text(
            "---\ntype: story\n---\n## Requirements\nBC01-INV01 and BC01-INV03 hold.\n")
        return self.run_scan("--docs", str(self.docs))["ticket_coverage"]["stories"]

    def test_a_story_lacks_the_invariant_of_what_it_builds_though_another_story_cites_it(self):
        found = self.story("Cancel the order (C02).")
        self.assertEqual([s["path"] for s in found], ["out/tickets/epic-a/tickets/story-a.md"])
        self.assertEqual([(i["id"], i["through"]) for i in found[0]["security_invariants"]], [("BC01-INV01", ["C02"])])

    def test_the_source_and_the_refining_command_lead_to_an_invariant_too(self):
        self.assertEqual([i["id"] for i in self.story("Hold the order (C03).")[0]["security_invariants"]], ["BC01-INV03"])

    def test_a_story_that_cites_it_also_in_short_form_or_only_mentions_the_command_lacks_nothing(self):
        for story in (("C02, C03", "BC01-INV01/03"), ("E01", "Must not change: C02 and C03."), ("C02", "", "epic")):
            self.assertEqual(self.story(*story), [])
            shutil.rmtree(self.docs / "tickets")

    def earlier(self, **reports: str) -> list[tuple]:
        reviews = self.root / "reviews"
        reviews.mkdir(exist_ok=True)
        for name, text in reports.items():
            (reviews / f"model-review-{name.replace('_', '-')}.md").write_text(text)
        return [(f["report"], f["id"], f["decision"])
                for f in self.run_scan("--review-folder", str(reviews))["earlier_findings"]]

    FINDINGS = ("## Findings\n| ID | Check | Severity | Where | Finding |\n|---|---|---|---|---|\n"
                "| MR-1 | 2 | high | design.yaml | a |\n| MR-2 | 7 | low | prd.md | b |\n")

    def test_findings_of_a_draft_stay_on_the_list(self):
        self.assertEqual(self.earlier(a=self.FINDINGS), [("model-review-a", "MR-1", None), ("model-review-a", "MR-2", None)])

    def test_a_finding_leaves_the_list_when_accepted_or_taken_up_later(self):
        decisions = "## Decisions\n| Finding | Decision | Follow-up |\n|---|---|---|\n| MR-1 | accept | - |\n| MR-2 | fix | John |\n"
        self.assertEqual(self.earlier(a=self.FINDINGS + decisions), [("model-review-a", "MR-2", "fix")])
        self.assertEqual(self.earlier(b="## Earlier findings\n| Report | ID | Verdict | Evidence | Finding |\n|---|---|---|---|---|\n"
                                        "| model-review-a | MR-2 | fixed | prd.md | - |\n"), [])

    def test_no_review_folder_no_earlier_findings(self):
        self.assertEqual(self.run_scan()["earlier_findings"], [])

    def test_a_command_with_one_of_two_events_cited_is_listed(self):
        self.write_tree("")
        model = self.model / "event-storming.yaml"
        model.write_text(model.read_text() + "  - {command: C01, event: E02}\n")
        (self.docs / "tickets" / "epic-a" / "tickets" / "story-a.md").write_text("E01, BC01-C03")
        commands = self.run_scan("--docs", str(self.docs))["ticket_coverage"]["commands"]
        self.assertEqual([c["id"] for c in commands], ["C01", "C02"])

    def test_no_ticket_tree_no_coverage(self):
        self.scan_doc("E01\n")
        self.assertIsNone(self.run_scan("--docs", str(self.docs))["ticket_coverage"])

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def test_delta_starts_at_the_newest_committed_report(self):
        reviews = self.root / "reviews"
        reviews.mkdir()
        self.git("init", "-q")
        self.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "start")
        (reviews / "model-review-model-2026-01-01.md").write_text("r")
        self.git("add", ".")
        self.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "review")
        (self.model / "glossary.yaml").write_text("contexts: {}\n")
        self.git("add", ".")
        self.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "glossary")
        (reviews / "model-review-model-2026-01-02.md").write_text("uncommitted")
        out = self.run_scan("--review-folder", str(reviews))["delta"]
        self.assertTrue(out["since"])
        self.assertEqual(out["files"], ["docs/ddd/glossary.yaml"])

    def test_delta_with_only_uncommitted_reports_is_empty(self):
        reviews = self.root / "reviews"
        reviews.mkdir()
        self.git("init", "-q")
        (reviews / "model-review-model-2026-01-01.md").write_text("r")
        self.assertEqual(self.run_scan("--review-folder", str(reviews))["delta"], {"since": None, "files": []})

    def test_missing_model_folder_exits_2(self):
        proc = subprocess.run([sys.executable, str(self.script), "--project-root", str(self.root),
                               "--folder", str(self.root / "nope")], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)

    def test_delta_without_since_is_empty(self):
        self.assertEqual(self.run_scan()["delta"], {"since": None, "files": []})


if __name__ == "__main__":
    unittest.main()
