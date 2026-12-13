"""Tests for validate.py. Run from the skill folder: uv run --with pyyaml --with jsonschema python -m unittest discover -s scripts/tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
SCRIPT = HERE / "validate.py"
EXAMPLE = HERE.parents[2] / "docs" / "domain-model-format" / "example"


class ValidateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "model"
        shutil.copytree(EXAMPLE, self.folder, ignore=shutil.ignore_patterns("views"))

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, name, fn):
        path = self.folder / name
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        fn(data)
        path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    def run_validate(self):
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder)],
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def problems(self, out):
        return [x["problem"] for x in out["cross_refs"]]

    def assert_problem(self, text, file_edit):
        file_edit()
        code, out = self.run_validate()
        self.assertEqual(code, 1, out)
        self.assertTrue(any(text in p for p in self.problems(out)), (text, out))

    def test_example_is_clean(self):
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_missing_folder(self):
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder / "nope")],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)

    def test_missing_file(self):
        (self.folder / "glossary.yaml").unlink()
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual(out["files_missing"], ["glossary.yaml"])

    def test_schema_error(self):
        self.edit("context-map.yaml", lambda d: d["contexts"][0].update(subdomain="Huge"))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(out["schema_errors"], out)

    def test_edge_endpoint_unknown(self):
        self.assert_problem("BC09 is not in contexts",
                            lambda: self.edit("context-map.yaml", lambda d: d["edges"][0].update(downstream="BC09")))

    def test_glossary_section_missing(self):
        self.assert_problem("has no glossary section",
                            lambda: self.edit("glossary.yaml", lambda d: d["contexts"].pop("BC02")))

    def test_event_on_no_timeline_row(self):
        self.assert_problem("appears on no timeline row",
                            lambda: self.edit("event-storming.yaml", lambda d: d["events"].append(
                                {"id": "E09", "name": "Orphan happened", "context": "BC01"})))

    def test_timeline_names_undefined_command(self):
        self.assert_problem("command C99",
                            lambda: self.edit("event-storming.yaml", lambda d: d["timeline"][0].update(command="C99")))

    def test_event_storming_context_name_differs(self):
        self.assert_problem("here, 'Billing' in context-map.yaml",
                            lambda: self.edit("event-storming.yaml",
                                              lambda d: d["contexts"][1].update(name="Invoicing")))

    def test_design_unknown_aggregate(self):
        self.assert_problem("aggregate BC01-AGG99",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["commands"][0].update(aggregate="BC01-AGG99")))

    def test_design_event_produced_by_no_command(self):
        self.assert_problem("is produced by no Command",
                            lambda: self.edit("bc01-ordering/design.yaml", lambda d: d["events"].append(
                                {"id": "BC01-E09", "name": "Orphaned", "aggregate": "BC01-AGG01"})))

    def test_design_context_name_differs(self):
        self.assert_problem("here, 'Ordering' in context-map.yaml",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["context"].update(name="Orders")))

    def test_design_folder_name(self):
        def rename():
            (self.folder / "bc01-ordering").rename(self.folder / "ordering")
        self.assert_problem("is not bc01-<ascii-kebab-name>", rename)

    def test_design_duplicate_id(self):
        self.assert_problem("used twice",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["events"][1].update(id="E01")))

    def test_design_decided_hotspot_needs_decision(self):
        def change(d):
            d["hotspots"][0].pop("deferred")
            d["hotspots"][0]["status"] = "decided"
        self.assert_problem("has no decision",
                            lambda: self.edit("bc01-ordering/design.yaml", change))

    def test_catalog_unknown_event(self):
        self.assert_problem("lists Event E99",
                            lambda: self.edit("design-level-catalog.yaml",
                                              lambda d: d["contexts"][0]["events"].append("E99")))

    def test_catalog_event_of_another_context(self):
        self.assert_problem("which belongs to BC02",
                            lambda: self.edit("design-level-catalog.yaml",
                                              lambda d: d["contexts"][0]["events"].append("E03")))

    def test_catalog_stale_against_context_map(self):
        self.assert_problem("is in context-map.yaml but not in the catalog",
                            lambda: self.edit("design-level-catalog.yaml", lambda d: d["contexts"].pop(1)))

    def test_catalog_subdomain_differs(self):
        self.assert_problem("in the catalog",
                            lambda: self.edit("design-level-catalog.yaml",
                                              lambda d: d["contexts"][1].update(subdomain="Generic")))

    def test_catalog_full_context_needs_team(self):
        self.assert_problem("is full but has no team entry",
                            lambda: self.edit("design-level-catalog.yaml", lambda d: d["team"].clear()))

    def test_catalog_depth_differs_from_design(self):
        def change(d):
            d["contexts"][0].update(depth="lean")
            d["contexts"][0].pop("order")
        self.assert_problem("its design.yaml full", lambda: self.edit("design-level-catalog.yaml", change))

    def test_catalog_design_misses_a_catalog_event(self):
        def change(d):
            d["events"].pop(); d["commands"][1]["events"] = ["E01"]
        self.assert_problem("is missing from the events of", lambda: self.edit("bc01-ordering/design.yaml", change))

    def test_catalog_lean_with_order_is_a_schema_error(self):
        self.edit("design-level-catalog.yaml", lambda d: d["contexts"][1].update(order=2))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(any(e["file"] == "design-level-catalog.yaml" for e in out["schema_errors"]), out)

    def test_full_design_needs_implementation_order(self):
        self.edit("bc01-ordering/design.yaml", lambda d: d.pop("implementation_order"))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(any(e["file"] == "bc01-ordering/design.yaml" for e in out["schema_errors"]), out)

    def test_status_names_the_next_target_and_design_state(self):
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), "--status"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        st = json.loads(p.stdout)
        self.assertEqual(st["next_target"], "bc01-ordering")
        self.assertEqual([c["design_ok"] for c in st["contexts"]], [True, True])
        (self.folder / "bc01-ordering" / "board.md").write_text("Status: done | x\n", encoding="utf-8")
        st = json.loads(subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), "--status"],
                                       capture_output=True, text=True).stdout)
        self.assertEqual(st["next_target"], "bc02-billing")
        self.assertTrue(st["contexts"][0]["done"])

    def test_command_from_must_be_a_big_picture_command(self):
        self.assert_problem("is from C99",
                            lambda: self.edit("bc01-ordering/design.yaml", lambda d: d["commands"][0].update({"from": "C99"})))

    def test_source_id_must_resolve(self):
        def change(d):
            d["aggregates"][0]["invariants"][1]["source"] = {"id": "H77"}
        self.assert_problem("cites source H77", lambda: self.edit("bc01-ordering/design.yaml", change))

    def test_source_document_is_checked_under_root(self):
        (self.folder / "idea.md").unlink()
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), "--root", str(self.folder)],
                           capture_output=True, text=True)
        out = json.loads(p.stdout)
        self.assertEqual(p.returncode, 1)
        self.assertTrue(any("idea.md" in x for x in self.problems(out)), out)
        (self.folder / "idea.md").write_text("# Idea\n", encoding="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), "--root", str(self.folder)],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_may_can_hold_a_rule_and_the_hotspot_that_keeps_it_open(self):
        self.edit("bc01-ordering/design.yaml",
                  lambda d: d["commands"][1].update(may={"rule": "The owner", "hotspot": "BC01-H01"}))
        self.assertEqual(self.run_validate()[0], 0)

    def test_may_must_not_be_empty(self):
        self.edit("bc01-ordering/design.yaml", lambda d: d["commands"][1].update(may={}))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(out["schema_errors"], out)

    def test_a_deferred_hotspot_does_not_block_a_run(self):
        self.assert_problem("already deferred in event-storming.yaml",
                            lambda: self.edit("design-level-catalog.yaml", lambda d: d["blocking_hotspots"].append(
                                {"id": "H01", "question": "Q", "context": "BC01", "round": 3, "source": {"id": "H01"}})))

    def test_an_open_big_picture_hotspot_blocks_a_run(self):
        self.edit("event-storming.yaml", lambda d: d["hotspots"].append(
            {"id": "H02", "question": "Who refunds?", "status": "open", "assumption": "Nobody", "blocks": ["E01"]}))
        self.edit("design-level-catalog.yaml", lambda d: d["blocking_hotspots"].append(
            {"id": "H02", "question": "Who refunds?", "context": "BC01", "round": 3, "source": {"id": "H02"}}))
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_a_catalog_source_may_cite_any_model_id(self):
        self.edit("design-level-catalog.yaml", lambda d: d["constraints"][0].update(source={"id": "E01"}))
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_a_catalog_source_must_exist_in_the_model(self):
        self.assert_problem("constraint of BC01 cites source E99, which exists nowhere in the model",
                            lambda: self.edit("design-level-catalog.yaml",
                                              lambda d: d["constraints"][0].update(source={"id": "E99"})))

    def test_actor_from_must_be_a_big_picture_actor(self):
        self.assert_problem("actor_from A99",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["commands"][0].update(actor_from="A99")))

    def test_actor_name_must_match_the_big_picture_actor(self):
        self.assert_problem("event-storming.yaml calls A01 'Customer'",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["commands"][0].update(actor="Client")))

    def test_read_model_from_must_be_a_big_picture_read_model(self):
        self.assert_problem("is from R99",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["read_models"][0].update({"from": "R99"})))

    def test_constraint_ids_are_unique_and_citable(self):
        self.assert_problem("constraint ID CON01 used twice",
                            lambda: self.edit("design-level-catalog.yaml", lambda d: d["constraints"].append(
                                {"id": "CON01", "context": "BC01", "text": "Again", "source": {"doc": "idea.md"}})))

    def test_a_design_can_cite_a_constraint_as_source(self):
        def change(d):
            d["aggregates"][0]["invariants"][0]["source"] = {"id": "CON01"}
        self.edit("bc01-ordering/design.yaml", change)
        self.assertEqual(self.run_validate()[0], 0)

    def test_a_hard_goal_must_be_served_by_a_command(self):
        def change(d):
            d["commands"][0].pop("means_to")
        self.assert_problem("goal G01 of A01 has no Command as means",
                            lambda: self.edit("event-storming.yaml", change))

    def test_a_softgoal_needs_a_positive_contribution_not_a_command(self):
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)  # G03 is a softgoal, C01 helps it, no Command is a means to it

    def test_a_softgoal_with_only_a_negative_contribution_is_unsupported(self):
        def change(d):
            d["commands"][0]["contributions"] = [{"to": "G03", "type": "HURT"}]
        self.assert_problem("softgoal G03 of A01 receives no positive contribution",
                            lambda: self.edit("event-storming.yaml", change))

    def test_a_decomposed_goal_is_served_when_all_its_sub_goals_are(self):
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)  # G04 has no Command of its own, G05 and G06 have

    def test_a_decomposed_goal_is_not_served_when_one_sub_goal_is_not(self):
        def change(d):
            d["commands"][2].pop("means_to")  # C03 was the means to G06
        self.assert_problem("goal G04 of A02 has no Command as means",
                            lambda: self.edit("event-storming.yaml", change))

    def test_a_read_model_that_serves_the_actor_helps_its_softgoal(self):
        self.assertEqual(self.run_validate()[0], 0)  # only R01 contributes to G07
        self.assert_problem("softgoal G07 of A02 receives no positive contribution",
                            lambda: self.edit("event-storming.yaml", lambda d: d["read_models"][0].pop("contributions")))

    def test_a_read_model_helps_no_goal_of_an_actor_it_does_not_serve(self):
        self.assert_problem("R01 contributes to G07, but does not serve its Actor A02",
                            lambda: self.edit("event-storming.yaml", lambda d: d["read_models"][0].update(serves="A01")))

    def test_a_read_model_is_no_means_to_a_goal(self):
        def change(d):
            d["commands"][3].pop("means_to")  # C04 was the means to G05
            d["read_models"][0]["contributions"].append({"to": "G05", "type": "MAKE"})
        self.assert_problem("goal G05 of A02 has no Command as means", lambda: self.edit("event-storming.yaml", change))

    def test_a_contribution_must_name_a_goal(self):
        def change(d):
            d["commands"][0]["contributions"] = [{"to": "G99", "type": "HELP"}]
        self.assert_problem("contributes to G99", lambda: self.edit("event-storming.yaml", change))

    def test_a_contribution_type_must_be_a_grl_type(self):
        self.edit("event-storming.yaml", lambda d: d["commands"][0].update(contributions=[{"to": "G03", "type": "MAYBE"}]))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(out["schema_errors"], out)

    def test_means_to_must_name_a_goal(self):
        self.assert_problem("is a means to G99",
                            lambda: self.edit("event-storming.yaml", lambda d: d["commands"][0].update(means_to=["G99"])))

    def test_an_actor_must_issue_the_command_that_serves_its_goal(self):
        self.assert_problem("A02 never issues it on the timeline",
                            lambda: self.edit("event-storming.yaml", lambda d: d["commands"][0].update(means_to=["G04"])))

    def test_refinement_stays_within_one_actor(self):
        def change(d):
            d["actors"][0]["goals"][1]["decomposes"] = "G04"
        self.assert_problem("a goal of another Actor", lambda: self.edit("event-storming.yaml", change))

    def test_refinement_must_not_be_a_cycle(self):
        def change(d):
            d["actors"][1]["goals"][0]["decomposes"] = "G05"
        self.assert_problem("decomposition cycle", lambda: self.edit("event-storming.yaml", change))

    def test_a_command_may_only_name_states_its_aggregate_lists(self):
        self.assert_problem("names state 'shipped'",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["commands"][1].update(allowed_in=["shipped"])))

    def test_states_need_an_aggregate_that_lists_them(self):
        self.assert_problem("names states, but BC01-AGG01 lists none",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["aggregates"][0].pop("states")))

    def test_the_protection_reason_source_must_resolve(self):
        def change(d):
            d["contexts"][0]["protection_reason"]["source"] = {"id": "H77"}
        self.assert_problem("BC01 protection reason cites source H77",
                            lambda: self.edit("context-map.yaml", change))

    def test_a_term_relation_stays_inside_its_context(self):
        def change(d):
            d["contexts"]["BC01"][0]["relations"] = [{"to": "Invoice"}]
        self.assert_problem("relates to 'Invoice', which BC01 does not define",
                            lambda: self.edit("glossary.yaml", change))

    def test_a_conflict_must_name_a_context_that_defines_the_term(self):
        def change(d):
            d["contexts"]["BC02"] = [t for t in d["contexts"]["BC02"] if t["term"] != "Customer"]
        self.assert_problem("in BC02, which does not define it",
                            lambda: self.edit("glossary.yaml", change))

    def test_design_big_picture_event_unknown(self):
        def change(d):
            d["events"][0]["id"] = "E99"
            d["commands"][0]["events"] = ["E99"]
        self.assert_problem("not an Event of event-storming.yaml", lambda: self.edit("bc01-ordering/design.yaml", change))

    def test_policy_reacts_in_its_own_context(self):
        self.assert_problem("a Policy reacts in its own context",
                            lambda: self.edit("bc02-billing/design.yaml", lambda d: d["policies"][0].update(then="BC01-C01")))

    def test_policy_reacts_to_an_event_of_an_upstream_context(self):
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)  # BC02-P01 reacts to E01 of BC01, which is upstream of BC02

    def test_policy_must_not_react_to_an_event_of_a_context_that_is_not_upstream(self):
        self.assert_problem("not upstream of BC01 in the Context Map",
                            lambda: self.edit("bc01-ordering/design.yaml", lambda d: d["policies"].append(
                                {"id": "BC01-P09", "when": "E03", "then": "BC01-C02"})))

    def test_policy_reacts_to_an_unknown_event(self):
        self.assert_problem("not an Event of this file or of an upstream context",
                            lambda: self.edit("bc02-billing/design.yaml", lambda d: d["policies"][0].update(when="E99")))

    def test_policy_on_an_own_big_picture_event_the_design_does_not_list(self):
        self.assert_problem("that this design does not list in events",
                            lambda: self.edit("bc01-ordering/design.yaml", lambda d: d["policies"].append(
                                {"id": "BC01-P09", "when": "E02", "then": "BC01-C02"}) or d["events"].pop()))

    def test_a_policy_on_an_upstream_event_must_be_listed_for_the_architecture(self):
        self.assert_problem("list it under open_for_spec",
                            lambda: self.edit("bc02-billing/design.yaml", lambda d: d.pop("open_for_spec")))

    def test_an_abuse_case_may_be_prevented_by_a_read_model_an_external_system_or_an_edge(self):
        for target in ("BC01-R01", "K-01"):
            self.edit("bc01-ordering/design.yaml", lambda d, t=target: d["abuse_cases"][0].update(prevented_by=t))
            self.assertEqual(self.run_validate()[0], 0, target)

    def test_design_abuse_case_without_defence(self):
        self.assert_problem("names no invariant, Command, Read Model, External System, edge or Hotspot",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["abuse_cases"][0].update(prevented_by="BC01-INV99")))

    def test_an_open_or_deferred_hotspot_may_stand_as_defence(self):
        self.edit("bc01-ordering/design.yaml", lambda d: d["abuse_cases"][0].update(prevented_by="BC01-H01"))
        probs = self.problems(self.run_validate()[1])
        self.assertFalse(any("a settled Hotspot is no defence" in p for p in probs), probs)

    def test_a_settled_hotspot_is_no_defence(self):
        def settled(d):
            d["abuse_cases"][0]["prevented_by"] = "BC01-H01"
            h = d["hotspots"][0]
            h["status"] = "decided"
            h["decision"] = "A cancelled order voids its invoice"
            h.pop("deferred", None)
        self.assert_problem("BC01-M01 is prevented by BC01-H01, which is decided: a settled Hotspot is no defence",
                            lambda: self.edit("bc01-ordering/design.yaml", settled))

    def decide(self, d):
        h = d["hotspots"][0]
        h.pop("deferred", None)
        h.update(status="decided", decision="Only the owner", carried_by=["BC01-INV02"])

    def test_may_must_not_name_a_settled_hotspot(self):
        def change(d):
            self.decide(d)
            d["commands"][1].update(may={"rule": "The owner", "hotspot": "BC01-H01"})
        self.assert_problem("May names Hotspot BC01-H01 as what keeps the permission open, but it is decided",
                            lambda: self.edit("bc01-ordering/design.yaml", change))

    def hints(self):
        return [h["hint"] for h in self.run_validate()[1]["hints"]]

    def test_the_example_has_no_hints(self):
        self.assertEqual(self.hints(), [])

    def test_a_rule_that_calls_a_settled_hotspot_open_is_a_hint_and_no_gap(self):
        def change(d):
            self.decide(d)
            d["aggregates"][0]["invariants"][0]["rule"] = "The total is the sum. Rounding is pending BC01-H01."
        self.edit("bc01-ordering/design.yaml", change)
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"], len(out["hints"])), (0, True, 1), out)
        self.assertIn("BC01-INV01 calls something open next to BC01-H01", out["hints"][0]["hint"])

    def test_a_rule_that_names_an_open_hotspot_or_the_decision_is_no_hint(self):
        rule = lambda text: lambda d: d["aggregates"][0]["invariants"][0].update(rule=text)
        self.edit("bc01-ordering/design.yaml", rule("Rounding is pending BC01-H01."))
        self.assertEqual(self.hints(), [])
        self.edit("bc01-ordering/design.yaml", self.decide)
        self.edit("bc01-ordering/design.yaml", rule("Decided in BC01-H01; the number is open."))
        self.assertEqual(self.hints(), [])

    def test_an_own_id_without_the_context_prefix_is_a_hint(self):
        rule = lambda text: lambda d: d["aggregates"][0]["invariants"][0].update(rule=text)
        self.edit("bc01-ordering/design.yaml", rule("The total is the sum (INV02, H01, BC01-INV02)."))
        code, out = self.run_validate()
        self.assertEqual((code, len(out["hints"])), (0, 1), out)
        self.assertIn("without the context prefix: INV02. Write BC01-INV02", out["hints"][0]["hint"])  # H01 is the Big Picture's

    def carried_by(self, value):
        def change(d):
            self.decide(d)
            d["hotspots"][0].pop("carried_by")
            if value is not None:
                d["hotspots"][0]["carried_by"] = value
        return change

    def test_a_decision_without_carried_by_is_a_hint_and_no_gap(self):
        self.edit("bc01-ordering/design.yaml", self.carried_by(None))
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"], len(out["hints"])), (0, True, 1), out)
        self.assertIn("decided without carried_by: BC01-H01.", out["hints"][0]["hint"])

    def test_a_big_picture_decision_without_carried_by_is_a_hint(self):
        self.edit("event-storming.yaml", lambda d: d["hotspots"].append(
            {"id": "H02", "question": "q", "status": "decided", "decision": "d"}))
        self.assertIn("decided without carried_by: H02.", self.hints()[0])

    def test_a_decision_may_be_carried_by_any_element_or_by_none(self):
        for value in (["BC01-C02", "BC02-INV01", "E01", "K-01", "BC01", "CON01", "G01"], {"none": "Out of scope"}):
            self.edit("bc01-ordering/design.yaml", self.carried_by(value))
            code, out = self.run_validate()
            self.assertEqual((code, out["hints"]), (0, []), out)

    def test_carried_by_must_name_an_element(self):
        for value in ("BC01-INV99", "BC01-H02", "H01"):
            self.assert_problem(f"BC01-H01 is carried by {value}, which is no element of the model",
                                lambda: self.edit("bc01-ordering/design.yaml", self.carried_by([value])))

    def test_only_a_decided_hotspot_has_carried_by(self):
        self.assert_problem("BC01-H01 is deferred but names carried_by",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["hotspots"][0].update(carried_by=["BC01-C02"])))

    def test_an_empty_carried_by_is_a_schema_error(self):
        self.edit("bc01-ordering/design.yaml", self.carried_by([]))
        self.assertTrue(self.run_validate()[1]["schema_errors"])

    def lifecycle(self, *commands):
        def change(d):
            d["aggregates"][0]["states"] = ["placed", "paid", "rejected", "cancelled"]
            d["commands"][1]["allowed_in"] = ["placed", "paid", "rejected"]
            for n, states in enumerate(commands, start=3):
                d["commands"].append({**d["commands"][1], "id": f"BC01-C0{n}", "allowed_in": states,
                                      "moves_to": ["paid", "rejected"][min(n - 3, 1)]})
        self.edit("bc01-ordering/design.yaml", change)
        return self.hints()

    def test_a_state_left_only_by_the_command_allowed_everywhere_is_a_hint(self):
        found = self.lifecycle(["placed"], ["paid"])
        self.assertEqual(len(found), 1, found)
        self.assertIn("leaves the state 'rejected' only by BC01-C02", found[0])
        self.assertIn("write a Policy on that Event", found[0])

    def outcomes(self, moves_to):
        def change(d):
            d["aggregates"][0]["states"] += ["accepted", "rejected"]
            d["commands"].append({**d["commands"][1], "id": "BC01-C03", "name": "Accept or reject order",
                                  "events": ["BC01-E01", "BC01-E02"], "allowed_in": ["placed"], "moves_to": moves_to})
            d["events"] += [{"id": f"BC01-E0{n}", "name": name, "aggregate": "BC01-AGG01"}
                            for n, name in ((1, "Order accepted"), (2, "Order rejected"))]
        self.edit("bc01-ordering/design.yaml", change)
        return self.run_validate()

    def test_a_command_may_name_one_next_state_per_event(self):
        code, out = self.outcomes({"BC01-E01": "accepted", "BC01-E02": "rejected"})
        self.assertEqual((code, out["hints"]), (0, []), out)

    def test_a_next_state_belongs_to_an_event_of_the_command_and_a_listed_state(self):
        code, out = self.outcomes({"E01": "accepted", "BC01-E02": "gone"})
        self.assertEqual(code, 1, out)
        self.assertTrue(any("names a next state for E01, which is not among its events" in p for p in self.problems(out)))
        self.assertTrue(any("names state 'gone'" in p for p in self.problems(out)))

    def test_a_next_state_needs_an_event_id_as_key(self):
        self.assertTrue(self.outcomes({"accepted": "accepted"})[1]["schema_errors"])

    def test_a_state_no_command_leads_to_is_a_hint(self):
        self.edit("bc01-ordering/design.yaml", lambda d: d["aggregates"][0]["states"].extend(["paid", "shipped"]))
        found = self.hints()
        self.assertEqual(len(found), 1, found)
        self.assertIn("BC01-AGG01: no Command leads to the state 'paid', 'shipped'", found[0])

    def test_a_report_back_from_downstream_names_the_missing_edge(self):
        def change(d):
            d["policies"] = [{"id": "BC01-P01", "when": "E04", "then": "BC01-C02"}]
            d["open_for_spec"] = [{"note": "Transport", "board_ref": "BC01-P01"}]
        self.assert_problem("the Context Map needs an edge from BC02 to BC01 that carries the Event",
                            lambda: self.edit("bc01-ordering/design.yaml", change))
        self.edit("context-map.yaml", lambda d: d["edges"].append(
            {**d["edges"][0], "id": "K-09", "upstream": "BC02", "downstream": "BC01", "flows": "Payment received"}))
        self.assertEqual(self.run_validate()[0], 0)

    def test_an_event_of_another_context_moves_an_aggregate_through_a_policy_and_a_command(self):
        def change(d):
            d["aggregates"][0]["states"].append("voided")
            d["commands"].append({"id": "BC02-C03", "name": "Void invoice", "actor": "system",
                                  "may": {"rule": "Only the Policy on a cancelled order"}, "aggregate": "BC02-AGG01",
                                  "events": ["BC02-E01"], "allowed_in": ["open"], "moves_to": "voided"})
            d["events"].append({"id": "BC02-E01", "name": "Invoice voided", "aggregate": "BC02-AGG01"})
            d["policies"].append({"id": "BC02-P02", "when": "E02", "then": "BC02-C03"})
            d["open_for_spec"].append({"note": "Transport of the cancelled order", "board_ref": "BC02-P02"})
        self.edit("bc02-billing/design.yaml", change)
        code, out = self.run_validate()
        self.assertEqual((code, out["cross_refs"], out["hints"]), (0, [], []), out)

    def test_a_state_with_a_command_of_its_own_is_no_hint(self):
        self.assertEqual(self.lifecycle(["placed"], ["paid", "rejected"]), [])

    def test_hints_of_another_context_stay_out_of_a_context_run(self):
        self.lifecycle(["placed"], ["paid"])
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), "--context", "bc02-billing"],
                           capture_output=True, text=True)
        self.assertEqual(json.loads(p.stdout)["hints"], [])

    def test_a_catalog_hotspot_must_be_carried_by_the_design_of_its_context(self):
        self.assert_problem("carries none from it",
                            lambda: self.edit("bc02-billing/design.yaml", lambda d: d["hotspots"].clear()))

    def test_a_constraint_must_be_cited_by_an_invariant_of_its_design(self):
        def change(d):
            d["aggregates"][0]["invariants"].pop()
        self.assert_problem("constraint CON01 of BC01 is cited by no invariant",
                            lambda: self.edit("bc01-ordering/design.yaml", change))

    def test_a_command_in_an_aggregate_with_states_needs_allowed_in_or_creates(self):
        self.assert_problem("needs allowed_in or creates: true",
                            lambda: self.edit("bc01-ordering/design.yaml", lambda d: d["commands"][0].pop("creates")))

    def test_a_creating_command_needs_moves_to_and_no_allowed_in(self):
        self.assert_problem("creates its Aggregate",
                            lambda: self.edit("bc01-ordering/design.yaml",
                                              lambda d: d["commands"][0].update(allowed_in=["placed"])))

    def test_status_lists_what_no_design_refines_yet(self):
        def status():
            p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), "--status"],
                               capture_output=True, text=True)
            return json.loads(p.stdout)["big_picture_not_yet_refined"]
        self.assertEqual(status(), {"commands": [], "policies": [], "read_models": [], "hotspots": [], "events": []})
        self.edit("bc01-ordering/design.yaml", lambda d: d["commands"][0].pop("from"))
        self.assertEqual(status()["commands"], ["C01"])
        self.edit("bc02-billing/design.yaml", lambda d: d.pop("read_models"))
        self.assertEqual(status()["read_models"], ["R01"])

    def run_args(self, *args):
        p = subprocess.run([sys.executable, str(SCRIPT), "--folder", str(self.folder), *args], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_context_mode_limits_the_result_to_one_design(self):
        self.edit("bc02-billing/design.yaml", lambda d: d["commands"][0].update(aggregate="BC02-AGG99"))
        self.assertEqual(self.run_args("--context", "bc01-ordering")[0], 0)
        code, out = self.run_args("--context", "bc02-billing")
        self.assertEqual(code, 1)
        self.assertTrue(any("BC02-AGG99" in c["problem"] for c in out["cross_refs"]), out)

    def test_context_mode_reports_a_missing_design(self):
        code, out = self.run_args("--context", "bc09-nothing")
        self.assertEqual(code, 1)
        self.assertEqual(out["files_missing"], ["bc09-nothing/design.yaml"])

    def test_context_mode_rejects_a_folder_name_that_is_not_a_context_folder(self):
        code, out = self.run_args("--context", "ordering")
        self.assertEqual(code, 1)
        self.assertTrue(any("is not bc##-<ascii-kebab-name>" in c["problem"] for c in out["cross_refs"]), out)

    def test_context_mode_accepts_a_trailing_slash_and_backticks(self):
        for name in ("bc01-ordering/", "`bc01-ordering`"):
            self.assertEqual(self.run_args("--context", name)[0], 0, name)

    def test_a_folder_with_only_the_big_picture_is_valid(self):
        for d in ("bc01-ordering", "bc02-billing"):
            shutil.rmtree(self.folder / d)
        (self.folder / "design-level-catalog.yaml").unlink()
        self.assertEqual(self.run_validate()[0], 0)

    def test_status_without_a_catalog(self):
        (self.folder / "design-level-catalog.yaml").unlink()
        st = self.run_args("--status")[1]
        self.assertEqual((st["catalog"], st["contexts"], st["next_target"], st["all_done"]), (False, [], None, False))

    def test_status_reports_a_draft_catalog_and_its_problems(self):
        shutil.move(self.folder / "design-level-catalog.yaml", self.folder / "design-level-catalog.draft.yaml")
        st = self.run_args("--status")[1]
        self.assertEqual((st["catalog"], st["catalog_draft"], st["catalog_draft_problems"]), (False, True, []))
        self.edit("design-level-catalog.draft.yaml", lambda d: d.update(rounds=3))
        code, out = self.run_args()
        st = self.run_args("--status")[1]
        self.assertEqual(code, 1)
        self.assertTrue(st["catalog_draft_problems"], st)

    def test_status_reads_an_unreadable_board(self):
        (self.folder / "bc01-ordering" / "board.md").write_text("what is this\n", encoding="utf-8")
        st = self.run_args("--status")[1]
        self.assertEqual(st["contexts"][0]["board_status"], "unreadable")
        self.assertFalse(st["contexts"][0]["done"])

    def test_status_is_all_done_when_every_design_is_ok_and_every_board_done(self):
        for d in ("bc01-ordering", "bc02-billing"):
            (self.folder / d / "board.md").write_text("BC: x | Status: done | y\n", encoding="utf-8")
        st = self.run_args("--status")[1]
        self.assertTrue(st["all_done"], st)
        self.assertIsNone(st["next_target"])

    def test_big_picture_done_comes_from_the_root_board(self):
        (self.folder / "board.md").write_text("Status: done | review passed\n", encoding="utf-8")
        self.assertTrue(self.run_args("--status")[1]["big_picture_done"])

    def test_a_deferred_hotspot_must_not_stay_deferred_at_the_step_that_should_close_it(self):
        def change(d):
            d["hotspots"][0]["deferred"]["target_step"] = "Design-Level of Billing"
        self.assert_problem("is deferred to 'Design-Level of Billing' again",
                            lambda: self.edit("bc02-billing/design.yaml", change))

    def test_a_target_design_may_decide_the_hotspot(self):
        def change(d):
            d["hotspots"][0].pop("deferred")
            d["hotspots"][0].update(status="decided", decision="A cancelled order voids its invoice")
        self.edit("bc02-billing/design.yaml", change)
        self.assertEqual(self.run_validate()[0], 0)

    def test_a_context_on_a_trust_boundary_needs_an_abuse_case(self):
        self.assert_problem("lies on the trust boundary of K-02 but its design has no abuse case",
                            lambda: self.edit("bc02-billing/design.yaml", lambda d: d.pop("abuse_cases")))

    def test_an_open_hotspot_is_fine_at_the_checkpoint_but_not_at_done(self):
        def reopen(d):
            d["hotspots"].append({"id": "H09", "question": "Which subdomain type?", "status": "open",
                                  "assumption": "Ordering is Core", "blocks": ["BC01"]})
        self.edit("event-storming.yaml", reopen)
        (self.folder / "board.md").write_text("Status: checkpoint | waiting\n", encoding="utf-8")
        self.assertEqual(self.run_validate()[0], 0)
        (self.folder / "board.md").write_text("Status: done | accepted\n", encoding="utf-8")
        code, out = self.run_validate()
        self.assertEqual(code, 1, out)
        self.assertTrue(any("open Hotspots H09" in p for p in self.problems(out)), out)

    def test_a_timeline_row_needs_only_an_event(self):
        def rows(d):
            d["timeline"].append({"event": "E02"})
        self.edit("event-storming.yaml", rows)
        code, out = self.run_validate()
        self.assertFalse(out["schema_errors"], out)
        self.assertFalse([p for p in self.problems(out) if "timeline" in p or "E02" in p and "appears" in p], out)

    def test_an_unknown_protection_need_points_at_a_hotspot(self):
        def unknown(d):
            d["contexts"][0]["protection_need"] = "unknown"
        self.edit("context-map.yaml", unknown)
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(any("needs protection_need_hotspot" in p for p in self.problems(out)), out)

        def point(d):
            d["contexts"][0]["protection_need_hotspot"] = "H01"
        self.edit("context-map.yaml", point)
        self.assertEqual(self.run_validate()[0], 0)

        def wrong(d):
            d["contexts"][0]["protection_need_hotspot"] = "H77"
        self.edit("context-map.yaml", wrong)
        self.assertTrue(any("H77 is not a Hotspot" in p for p in self.problems(self.run_validate()[1])))

    def test_a_hotspot_only_on_the_board_is_reported(self):
        (self.folder / "board.md").write_text("Status: checkpoint | waiting\n\n| H01 | ok |\n| H09 | missing |\nBC01-H09 is a design id\n", encoding="utf-8")
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertEqual([p for p in self.problems(out) if "board.md" in p],
                         ["board.md names Hotspot H09, which event-storming.yaml lacks"])

    def test_a_system_command_may_be_a_means_but_not_for_another_actor(self):
        def system(d):
            d["timeline"].append({"command": "C03", "event": "E03"})
            for r in d["timeline"]:
                if r.get("command") == "C03" and "actor" in r:
                    r.pop("actor")
            d["commands"][2]["means_to"] = ["G01"]
        self.edit("event-storming.yaml", system)
        code, out = self.run_validate()
        self.assertFalse([p for p in self.problems(out) if "never issues" in p], out)

    def test_a_protection_reason_must_not_cite_the_hotspot_that_asks_the_question(self):
        def circular(d):
            d["contexts"][0]["protection_need"] = "unknown"
            d["contexts"][0]["protection_need_hotspot"] = "H01"
            d["contexts"][0]["protection_reason"] = {"reason": "unknown", "source": {"id": "H01"}}
        self.edit("context-map.yaml", circular)
        code, out = self.run_validate()
        self.assertTrue(any("the Hotspot that asks for the need" in p for p in self.problems(out)), out)

    def test_a_design_hotspot_may_be_open_without_a_decision(self):
        def reopen(d):
            d["hotspots"][0].pop("deferred", None)
            d["hotspots"][0].update(status="open")
        self.edit("bc02-billing/design.yaml", reopen)
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)

    def test_an_open_big_picture_gap_holds_a_design_back_until_it_is_resolved(self):
        for d in ("bc01-ordering", "bc02-billing"):
            (self.folder / d / "board.md").write_text("BC: x | Status: done | y\n", encoding="utf-8")

        def gap(d):
            d["big_picture_gaps"] = [{"id": "BC02-U01", "gap": "K-01 carries no cancelled orders", "refs": ["K-01", "E02"],
                                      "status": "open"}]
        self.edit("bc02-billing/design.yaml", gap)
        st = self.run_args("--status")[1]
        self.assertFalse(st["all_done"], st)
        self.assertEqual(st["big_picture_revision_needed"], [{"context": "bc02-billing", "gaps": ["BC02-U01"]}])

        def resolve(d):
            d["big_picture_gaps"][0].update(status="resolved", resolution="K-01 now names cancelled orders")
        self.edit("bc02-billing/design.yaml", resolve)
        st = self.run_args("--status")[1]
        self.assertTrue(st["all_done"], st)

    def test_a_big_picture_gap_must_name_real_elements(self):
        def gap(d):
            d["big_picture_gaps"] = [{"id": "BC02-U01", "gap": "x", "refs": ["E99"], "status": "open"},
                                     {"id": "BC02-U02", "gap": "y", "refs": ["E01"], "status": "resolved"}]
        self.edit("bc02-billing/design.yaml", gap)
        out = self.run_validate()[1]
        probs = self.problems(out)
        self.assertTrue(any("E99, which is no element" in p for p in probs), out)
        self.assertTrue(any("resolved but has no resolution" in p for p in probs), out)

    def test_a_schema_error_names_the_failing_key(self):
        self.edit("event-storming.yaml", lambda d: d["hotspots"][0].update(status="maybe"))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertIn("hotspots/0/status", [e["path"] for e in out["schema_errors"]], out)

    # Rules from the review of a headless Big Picture (ACL direction, Actors, timeline, Hotspots, scope of files)

    def test_acl_with_an_external_system_downstream(self):
        def flip(d):
            k = d["edges"][1]
            k["upstream"], k["downstream"] = k["downstream"], k["upstream"]
        self.assert_problem("External System X01 downstream", lambda: self.edit("context-map.yaml", flip))

    def test_conflict_may_name_the_term_the_other_context_uses(self):
        def other_name(d):
            d["contexts"]["BC02"][3]["term"] = "Debtor"
            d["contexts"]["BC02"][1]["relations"][1]["to"] = "Debtor"
            d["contexts"]["BC01"][2]["conflicts"][0]["term"] = "Debtor"
        self.edit("glossary.yaml", other_name)
        self.assertEqual(self.run_validate()[0], 0)
        self.assert_problem("conflicts with 'Payer' in BC02", lambda: self.edit(
            "glossary.yaml", lambda d: d["contexts"]["BC01"][2]["conflicts"][0].update(term="Payer")))

    def test_relation_may_point_into_another_context(self):
        rel = lambda to: lambda d: d["contexts"]["BC01"][0]["relations"].append(
            {"to": to, "label": "billed by", "context": "BC02"})
        self.edit("glossary.yaml", rel("Invoice"))
        self.assertEqual(self.run_validate()[0], 0)
        self.assert_problem("'Receipt', which BC02 does not define", lambda: self.edit("glossary.yaml", rel("Receipt")))

    def test_actor_on_a_row_without_command(self):
        self.assert_problem("timeline row 2 names actor A01 without a command",
                            lambda: self.edit("event-storming.yaml", lambda d: d["timeline"][1].pop("command")))

    def test_command_on_no_timeline_row(self):
        self.assert_problem("C09 appears on no timeline row", lambda: self.edit(
            "event-storming.yaml", lambda d: d["commands"].append({"id": "C09", "name": "Archive order"})))

    def test_actor_that_issues_nothing_is_no_actor(self):
        self.assert_problem("A03 Payment gateway issues no Command", lambda: self.edit(
            "event-storming.yaml", lambda d: d["actors"].append({"id": "A03", "name": "Payment gateway"})))

    def test_actor_named_like_a_system(self):
        def system(d):
            d["actors"][1]["name"] = "Payment provider"
        self.assert_problem("has the name of X01", lambda: self.edit("event-storming.yaml", system))

    def test_actor_named_like_a_context_with_a_parenthesis(self):
        def system(d):
            d["actors"][1]["name"] = "Billing (the shop system)"
        self.assert_problem("has the name of BC02", lambda: self.edit("event-storming.yaml", system))

    def test_actor_whose_parenthesis_names_a_system(self):
        def system(d):
            d["actors"][1]["name"] = "Settlement (Payment provider)"
        self.assert_problem("has the name of X01", lambda: self.edit("event-storming.yaml", system))

    def test_a_role_with_a_parenthesis_is_no_system(self):
        self.edit("event-storming.yaml", lambda d: d["actors"][1].update(name="Accountant (back office)"))
        probs = self.problems(self.run_validate()[1])
        self.assertFalse(any("has the name of" in p for p in probs), probs)

    def test_a_policy_cannot_trigger_the_command_of_its_own_event(self):
        def cycle(d):
            d["policies"].append({"id": "P02", "when": "E03", "then": "C03"})
        self.assert_problem("P02 reacts to E03 with C03, which produces E03 again",
                            lambda: self.edit("event-storming.yaml", cycle))

    def test_a_row_policy_reacts_to_the_row_event(self):
        def shifted(d):
            d["timeline"][0].pop("policy")
            d["timeline"][2]["policy"] = "P01"
        self.assert_problem("timeline row 3 names P01, which reacts to E01, not to the row's Event E03",
                            lambda: self.edit("event-storming.yaml", shifted))

    def test_a_command_without_actor_needs_a_policy(self):
        self.assert_problem("C02 Cancel order has no Actor on any timeline row and no Policy triggers it",
                            lambda: self.edit("event-storming.yaml", lambda d: d["timeline"][1].pop("actor")))

    def test_a_command_a_policy_triggers_needs_no_actor(self):
        self.edit("event-storming.yaml", lambda d: d["timeline"][2].pop("actor"))
        probs = self.problems(self.run_validate()[1])
        self.assertFalse(any("no Policy triggers it" in p for p in probs), probs)

    def test_an_open_hotspot_holds_a_command_without_cause(self):
        def held(d):
            d["timeline"][1].pop("actor")
            d["hotspots"].append({"id": "H02", "question": "Who cancels an order?", "status": "open",
                                  "assumption": "The customer cancels", "blocks": ["C02"]})
        self.edit("event-storming.yaml", held)
        probs = self.problems(self.run_validate()[1])
        self.assertFalse(any("no Policy triggers it" in p for p in probs), probs)

    def test_a_read_model_may_serve_several_actors(self):
        self.edit("event-storming.yaml", lambda d: d["read_models"][0].update(serves=["A01", "A02"]))
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_every_actor_a_read_model_serves_must_exist(self):
        self.assert_problem("R01 serves A09, not an Actor", lambda: self.edit(
            "event-storming.yaml", lambda d: d["read_models"][0].update(serves=["A02", "A09"])))

    def test_a_trust_boundary_is_true_or_false_and_true_needs_a_note(self):
        self.edit("context-map.yaml", lambda d: d["edges"][0].update(trust_boundary="no (internal)"))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(out["schema_errors"], out)
        self.edit("context-map.yaml", lambda d: d["edges"][0].update(trust_boundary=True))
        code, out = self.run_validate()
        self.assertEqual(code, 1)
        self.assertTrue(any("trust_boundary_note" in e["message"] for e in out["schema_errors"]), out)

    def test_an_edge_without_trust_boundary_may_carry_a_note(self):
        self.edit("context-map.yaml", lambda d: d["edges"][0].update(trust_boundary_note="internal, same operator"))
        code, out = self.run_validate()
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_open_hotspot_needs_assumption_and_blocks(self):
        def bare(d):
            d["hotspots"].append({"id": "H02", "question": "Who refunds?", "status": "open"})
        self.edit("event-storming.yaml", bare)
        probs = self.problems(self.run_validate()[1])
        self.assertTrue(any("H02 has no assumption" in p for p in probs), probs)
        self.assertTrue(any("H02 names nothing under blocks" in p for p in probs), probs)

    def test_hotspot_blocks_must_resolve(self):
        self.assert_problem("blocks E77, which exists nowhere", lambda: self.edit(
            "event-storming.yaml", lambda d: d["hotspots"].append(
                {"id": "H02", "question": "q", "status": "open", "assumption": "a", "blocks": ["E77"]})))

    def test_open_hotspot_that_blocks_a_goal_holds_its_check(self):
        def unserved(d):
            d["actors"][0]["goals"].append({"id": "G08", "text": "Track my parcel"})
        self.assert_problem("goal G08 of A01 has no Command", lambda: self.edit("event-storming.yaml", unserved))
        self.edit("event-storming.yaml", lambda d: d["hotspots"].append(
            {"id": "H02", "question": "Is tracking in scope?", "status": "open",
             "assumption": "Tracking is out of scope", "blocks": ["G08"]}))
        self.assertEqual(self.run_validate()[0], 0)

    def test_merged_hotspot(self):
        dup = lambda **kw: lambda d: d["hotspots"].append({"id": "H02", "question": "Void on cancel?",
                                                          "status": "merged", **kw})
        self.edit("event-storming.yaml", dup(merged_into="H01"))
        self.assertEqual(self.run_validate()[0], 0)
        self.tearDown()
        self.setUp()
        self.edit("event-storming.yaml", dup())
        self.assertTrue(self.run_validate()[1]["schema_errors"])
        self.tearDown()
        self.setUp()
        self.assert_problem("merged into H02, not another Hotspot",
                            lambda: self.edit("event-storming.yaml", dup(merged_into="H02")))

    def test_deepen_next_or_ddd_lite_reason_is_required(self):
        self.assert_problem("neither deepen_next nor ddd_lite_reason",
                            lambda: self.edit("event-storming.yaml", lambda d: d.pop("deepen_next")))

    def test_stray_yaml_file_in_the_model_folder(self):
        def stray():
            (self.folder / "event-storming.part1.yaml").write_text("kind: event-storming\n", encoding="utf-8")
        self.assert_problem("event-storming.part1.yaml is no file of the domain model", stray)


if __name__ == "__main__":
    unittest.main()
