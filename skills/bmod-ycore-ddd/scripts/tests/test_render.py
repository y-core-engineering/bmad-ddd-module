"""Tests for render.py markdown. Run from the skill folder: uv run --with pyyaml --with jsonschema python -m unittest discover -s scripts/tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RENDER = HERE / "render.py"
EXAMPLE = HERE.parents[2] / "docs" / "domain-model-format" / "example"


class MarkdownViewsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "model"
        shutil.copytree(EXAMPLE, self.folder, ignore=shutil.ignore_patterns("views", "*.md"))

    def tearDown(self):
        self.tmp.cleanup()

    def render(self, *args):
        return subprocess.run([sys.executable, str(RENDER), "markdown", str(self.folder), *args],
                              capture_output=True, text=True)

    def test_rows_without_actor_or_command_and_ambiguous_terms_render(self):
        import yaml
        p = self.folder / "event-storming.yaml"
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["timeline"].append({"event": "E02"})
        p.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        g = self.folder / "glossary.yaml"
        d = yaml.safe_load(g.read_text(encoding="utf-8"))
        bc = sorted(d["contexts"])[0]
        d["contexts"][bc][0]["ambiguities"] = ["term used as caller and as process"]
        g.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        r = self.render()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("unclear here: term used as caller and as process",
                      (self.folder / "ubiquitous-language.md").read_text(encoding="utf-8"))

    def test_flags_may_come_before_the_folder_and_no_edges_say_none(self):
        self.assertEqual(self.render().returncode, 0)
        p = subprocess.run([sys.executable, str(RENDER), "markdown", "--check", "--no-images", str(self.folder)],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        import yaml
        cm = self.folder / "context-map.yaml"
        d = yaml.safe_load(cm.read_text(encoding="utf-8"))
        d["edges"] = []
        cm.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        self.render()
        self.assertIn("None.", (self.folder / "context-map.md").read_text(encoding="utf-8"))

    def test_open_hotspot_shows_assumption_and_blocks_and_spec_notes_their_id(self):
        import yaml
        p = self.folder / "event-storming.yaml"
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["hotspots"].append({"id": "H09", "question": "Which class?", "status": "open",
                              "assumption": "Supporting", "blocks": ["BC01"]})
        d["open_for_spec"] = [{"id": "S01", "note": "Exit status"}]
        p.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        self.assertEqual(self.render().returncode, 0)
        md = (self.folder / "event-storming.md").read_text(encoding="utf-8")
        self.assertIn("assumption: Supporting; blocks: BC01", md)
        self.assertIn("- S01: Exit status", md)

    def test_big_picture_gaps_show_in_the_design_view(self):
        import yaml
        p = self.folder / "bc02-billing" / "design.yaml"
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["big_picture_gaps"] = [{"id": "BC02-U01", "gap": "K-01 lacks cancelled orders", "refs": ["K-01"], "status": "open"}]
        p.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        self.assertEqual(self.render().returncode, 0)
        md = (self.folder / "bc02-billing" / "design.md").read_text(encoding="utf-8")
        self.assertIn("## Big-Picture gaps", md)
        self.assertIn("BC02-U01", md)

    def test_writes_all_views_and_is_stable(self):
        self.assertEqual(self.render().returncode, 0)
        names = sorted(p.relative_to(self.folder).as_posix() for p in self.folder.rglob("*.md"))
        self.assertEqual(names, ["bc01-ordering/design.md", "bc02-billing/design.md", "context-map.md",
                                 "design-level-catalog.md", "event-storming.md", "ubiquitous-language.md"])
        first = (self.folder / "context-map.md").read_text(encoding="utf-8")
        self.render()
        self.assertEqual(first, (self.folder / "context-map.md").read_text(encoding="utf-8"))
        self.assertEqual(self.render("--check").returncode, 0)

    def test_the_board_is_readable_as_text(self):
        self.render()
        es = (self.folder / "event-storming.md").read_text(encoding="utf-8")
        for needle in ("## Timeline", "A02 Accountant | C03 Create invoice", "## Policies", "## Read Models",
                       "R01 | Open invoices | A02 Accountant", "## External Systems"):
            self.assertIn(needle, es)

    def test_an_empty_section_says_none_and_a_mapping_is_shown(self):
        self.render()
        design = (self.folder / "bc01-ordering" / "design.md").read_text(encoding="utf-8")
        self.assertIn("## External Systems and ACLs\n\n| ID | System | ACL translates | Kept out |\n|---|---|---|---|\n\nNone.",
                      design)
        self.assertIn("| BC01-C01 | Place order | Customer | Authenticated customer | BC01-AGG01 | E01 | C01, actor A01 |", design)
        billing = (self.folder / "bc02-billing" / "design.md").read_text(encoding="utf-8")
        self.assertIn("| BC02-P01 | E01 | BC02-C01 | P01 |", billing)
        self.assertIn("| BC01-INV03 | A placed order is kept for ten years | no | CON01 (constraint) |", design)
        self.assertIn("| BC01-INV01 | The total equals the sum of its lines | no | C01 (Big Picture) |", design)

    def test_design_explains_its_two_id_layers_and_a_lean_design_says_what_it_leaves_out(self):
        self.render()
        full = (self.folder / "bc01-ordering" / "design.md").read_text(encoding="utf-8")
        self.assertIn("IDs without a context prefix", full)
        self.assertIn("Refines (Big Picture)", full)
        self.assertNotIn("Not part of a lean design", full)
        lean = (self.folder / "bc02-billing" / "design.md").read_text(encoding="utf-8")
        self.assertIn("## Not part of a lean design", lean)
        self.assertIn("Implementation order, Flow are left out on purpose", lean)
        self.assertNotIn("Events, Policies", lean.split("## Not part of a lean design")[1])

    def test_the_catalog_lists_constraint_ids_and_marks_the_design_column_as_derived(self):
        self.render()
        catalog = (self.folder / "design-level-catalog.md").read_text(encoding="utf-8")
        self.assertIn("| ID | Context | Constraint | Source |", catalog)
        self.assertIn("| CON01 | BC01 |", catalog)
        self.assertIn("| Design (derived) |", catalog)

    def test_goals_have_their_own_view_and_stay_out_of_the_event_flow(self):
        self.render()
        es = (self.folder / "event-storming.md").read_text(encoding="utf-8")
        self.assertIn("| A01 | Customer | G01 Get the goods I ordered; G02 Cancel an order I no longer want; "
                      "G03 Ordering feels quick (softgoal) |", es)
        self.assertIn("## Goals", es)
        self.assertIn("![Goal model in GRL notation](diagrams/goals.svg)", es)
        self.assertIn("G03@{ shape: cloud",
                      (self.folder / "diagrams" / "goals.mmd").read_text(encoding="utf-8"))
        self.assertIn("G05 Know which invoices are paid (decomposes G04)", es)
        self.assertIn("| C01 | Place order | means-end G01; HELP G03 |", es)
        flow = subprocess.run([sys.executable, str(RENDER), "event-flow", str(self.folder / "event-storming.yaml")],
                              capture_output=True, text=True).stdout
        self.assertNotIn("Get the goods", flow)
        goals = subprocess.run([sys.executable, str(RENDER), "goals", str(self.folder / "event-storming.yaml")],
                               capture_output=True, text=True).stdout
        self.assertIn("G03@{ shape: cloud", goals)  # a softgoal is a cloud
        self.assertIn('C01{{"C01 Place order"}}', goals)  # a Command is a task, a hexagon
        self.assertIn('G05 -- "decomposition" --> G04', goals)
        self.assertIn('C01 -- "means-end" --> G01', goals)
        self.assertIn('C01 -. "HELP" .-> G03', goals)
        self.assertIn('R01["R01 Open invoices"]:::readmodel', goals)  # a Read Model is a resource, a rectangle
        self.assertIn('R01 -. "MAKE" .-> G07', goals)
        self.assertIn("| R01 | Open invoices | A02 Accountant | MAKE G07 |", es)

    def test_read_models_without_goal_links_keep_their_three_columns(self):
        path = self.folder / "event-storming.yaml"
        path.write_text(path.read_text(encoding="utf-8").replace(", contributions: [{to: G07, type: MAKE}]", ""), encoding="utf-8")
        self.render()
        self.assertIn("| ID | Read Model | Serves |\n", (self.folder / "event-storming.md").read_text(encoding="utf-8"))

    def test_the_goal_model_can_be_written_in_the_grl_textual_syntax(self):
        text = subprocess.run([sys.executable, str(RENDER), "grl", str(self.folder / "event-storming.yaml")],
                              capture_output=True, text=True).stdout.splitlines()
        for line in ("ACTOR A01_Customer", "SOFTGOAL G03_OrderingFeelsQuick", "TASK C01_PlaceOrder",
                     "RESOURCE R01_OpenInvoices",
                     "CONTRIBUTION R01_OpenInvoices HAS MAKE CONTRIBUTION-TO G07_WhatIsStillUnpaidIsVisibleAtAnyTime",
                     "DECOMPOSITION FROM G05_KnowWhichInvoicesArePaid TO G04_GetPaidForEveryPlacedOrder",
                     "MEANS-ENDS FROM C01_PlaceOrder TO G01_GetTheGoodsIOrdered",
                     "CONTRIBUTION C01_PlaceOrder HAS HELP CONTRIBUTION-TO G03_OrderingFeelsQuick"):
            self.assertIn(line, text)

    def test_the_glossary_shows_a_term_matrix_and_a_language_map(self):
        self.render()
        ul = (self.folder / "ubiquitous-language.md").read_text(encoding="utf-8")
        self.assertIn("| Term | BC01 Ordering | BC02 Billing |", ul)
        self.assertIn("| Customer | The person who places and cancels orders | The party that is invoiced |", ul)
        self.assertIn("| Invoice | - | The bill for one placed order |", ul)
        self.assertIn("## Language map", ul)
        language = (self.folder / "diagrams" / "language-map.mmd").read_text(encoding="utf-8")
        self.assertIn('T_BC01_Order -- "placed by" --> T_BC01_Customer', language)
        self.assertIn('T_BC01_Customer <-. "same term" .-> T_BC02_Customer', language)

    def test_states_show_up_as_a_line_a_column_and_a_diagram(self):
        self.render()
        design = (self.folder / "bc01-ordering" / "design.md").read_text(encoding="utf-8")
        self.assertIn("States: placed, cancelled", design)
        self.assertIn("| Allowed in | Moves to |", design)
        self.assertIn("| placed | cancelled |", design)
        self.assertIn("| creates | placed |", design)
        states = (self.folder / "bc01-ordering" / "diagrams" / "states-bc01-agg01.mmd").read_text(encoding="utf-8")
        self.assertIn("[*] --> s_placed : Place order", states)
        self.assertIn("s_placed --> s_cancelled : Cancel order", states)

    def test_the_protection_reason_is_a_column_of_the_context_map(self):
        self.render()
        cm = (self.folder / "context-map.md").read_text(encoding="utf-8")
        self.assertIn("| Protection reason |", cm)
        self.assertIn("Delivery addresses are personal data (idea.md, section Result)", cm)

    def test_the_trust_boundary_note_and_several_served_actors_are_shown(self):
        import yaml
        cm_path = self.folder / "context-map.yaml"
        cm = yaml.safe_load(cm_path.read_text(encoding="utf-8"))
        cm["edges"][0]["trust_boundary_note"] = "internal, same operator"
        cm_path.write_text(yaml.safe_dump(cm, allow_unicode=True), encoding="utf-8")
        es_path = self.folder / "event-storming.yaml"
        es = yaml.safe_load(es_path.read_text(encoding="utf-8"))
        es["read_models"][0]["serves"] = ["A01", "A02"]
        es_path.write_text(yaml.safe_dump(es, allow_unicode=True), encoding="utf-8")
        self.render()
        cm_md = (self.folder / "context-map.md").read_text(encoding="utf-8")
        self.assertIn("| no: internal, same operator |", cm_md)
        self.assertIn("| yes: Internet to Billing |", cm_md)
        es_md = (self.folder / "event-storming.md").read_text(encoding="utf-8")
        self.assertRegex(es_md, r"\| R01 \| [^|]+ \| A01 [^|,]+, A02 [^|]+ \|")

    def test_the_catalog_shows_which_designs_exist(self):
        (self.folder / "bc02-billing" / "design.yaml").unlink()
        self.render()
        catalog = (self.folder / "design-level-catalog.md").read_text(encoding="utf-8")
        self.assertIn("| written |", catalog)
        self.assertIn("| not yet written |", catalog)

    def test_check_reports_drift_and_missing(self):
        self.render()
        (self.folder / "context-map.md").write_text("hand edited\n", encoding="utf-8")
        (self.folder / "ubiquitous-language.md").unlink()
        p = self.render("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("context-map.md", p.stdout)
        self.assertIn("ubiquitous-language.md", p.stdout)

    def test_diagrams_are_images_with_a_generated_mermaid_source(self):
        self.render()
        for md in self.folder.rglob("*.md"):
            self.assertNotIn("```mermaid", md.read_text(encoding="utf-8"), md)
        cm = (self.folder / "context-map.md").read_text(encoding="utf-8")
        self.assertIn("![Context Map](diagrams/context-map.svg)", cm)
        self.assertTrue((self.folder / "diagrams" / "context-map.mmd").read_text(encoding="utf-8")
                        .startswith("flowchart LR"))
        for name in ("event-flow", "goals", "language-map"):
            self.assertTrue((self.folder / "diagrams" / f"{name}.mmd").is_file(), name)
        for name in ("flow", "states-bc01-agg01"):
            self.assertTrue((self.folder / "bc01-ordering" / "diagrams" / f"{name}.mmd").is_file(), name)

    def test_no_images_skips_the_image_check(self):
        self.render()
        (self.folder / "diagrams" / "goals.svg").unlink()
        self.assertEqual(self.render("--check", "--no-images").returncode, 0)

    def test_check_reports_a_missing_image(self):
        self.render()
        (self.folder / "diagrams" / "goals.svg").unlink()
        p = self.render("--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("goals.svg", p.stdout)
        self.assertIn("image missing", p.stdout)

    def test_one_next_state_per_event_gives_one_transition_each(self):
        import yaml
        p = self.folder / "bc01-ordering" / "design.yaml"
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["aggregates"][0]["states"] += ["accepted", "rejected"]
        d["commands"].append({**d["commands"][1], "id": "BC01-C03", "name": "Decide on order",
                              "events": ["BC01-E01", "BC01-E02"], "allowed_in": ["placed"],
                              "moves_to": {"BC01-E01": "accepted", "BC01-E02": "rejected"}})
        d["events"].append({"id": "BC01-E01", "name": "Order accepted", "aggregate": "BC01-AGG01"})
        p.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        self.assertEqual(self.render("--no-images").returncode, 0)
        states = (self.folder / "bc01-ordering" / "diagrams" / "states-bc01-agg01.mmd").read_text(encoding="utf-8")
        self.assertIn("s_placed --> s_accepted : Decide on order / Order accepted", states)
        self.assertIn("s_placed --> s_rejected : Decide on order / BC01-E02", states)
        self.assertIn("BC01-E01: accepted, BC01-E02: rejected",
                      (self.folder / "bc01-ordering" / "design.md").read_text(encoding="utf-8"))

    def test_a_decision_shows_what_carries_it(self):
        import yaml
        self.assertEqual(self.render("--no-images").returncode, 0)
        self.assertIn("Only the customer who placed it (carried by BC01-C02, BC01-INV02)",
                      (self.folder / "bc01-ordering" / "design.md").read_text(encoding="utf-8"))
        p = self.folder / "event-storming.yaml"
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["hotspots"].append({"id": "H02", "question": "Refunds?", "status": "decided", "decision": "Not in the MVP",
                              "carried_by": {"none": "out of scope"}})
        p.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        self.assertEqual(self.render("--no-images").returncode, 0)
        self.assertIn("Not in the MVP (no element: out of scope)",
                      (self.folder / "event-storming.md").read_text(encoding="utf-8"))

    def test_merged_hotspot_conflict_term_and_relation_across_contexts(self):
        import yaml
        p = self.folder / "event-storming.yaml"
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        d["hotspots"].append({"id": "H02", "question": "Void on cancel?", "status": "merged", "merged_into": "H01"})
        p.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        g = self.folder / "glossary.yaml"
        d = yaml.safe_load(g.read_text(encoding="utf-8"))
        d["contexts"]["BC01"][2]["conflicts"][0]["term"] = "Debtor"
        d["contexts"]["BC01"][0]["relations"].append({"to": "invoice", "label": "billed by", "context": "BC02"})
        g.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
        r = self.render("--no-images")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("merged into H01", (self.folder / "event-storming.md").read_text(encoding="utf-8"))
        self.assertIn("BC02 (Debtor): The party that is invoiced",
                      (self.folder / "ubiquitous-language.md").read_text(encoding="utf-8"))
        self.assertIn('T_BC01_Order -- "billed by" --> T_BC02_Invoice',
                      (self.folder / "diagrams" / "language-map.mmd").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
