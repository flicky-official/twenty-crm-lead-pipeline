import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import add_fields  # noqa: E402
import create_views  # noqa: E402
from twenty_client import Client, TwentyError  # noqa: E402


class AddFieldsTest(unittest.TestCase):
    def test_plan_skips_existing(self):
        names = {f["name"] for f in add_fields.plan(set())}
        self.assertEqual(names, {"leadSource", "leadScore", "lastContactedAt"})
        self.assertEqual([f["name"] for f in add_fields.plan({"leadScore"})], ["leadSource", "lastContactedAt"])

    def test_plan_idempotent_when_all_exist(self):
        self.assertEqual(add_fields.plan({"leadSource", "leadScore", "lastContactedAt"}), [])

    def test_select_options_have_value_label_position_color(self):
        select = add_fields.FIELDS[0]
        for opt in select["options"]:
            self.assertEqual(set(opt), {"value", "label", "position", "color"})


class PeopleFieldsTest(unittest.TestCase):
    def test_people_field_names_and_types(self):
        got = {f["name"]: f["type"] for f in add_fields.PEOPLE_FIELDS}
        self.assertEqual(got, {"leadStatus": "SELECT", "nextFollowUp": "DATE", "marketingOptIn": "BOOLEAN"})

    def test_lead_status_options_exact_and_ordered(self):
        status = add_fields.PEOPLE_FIELDS[0]
        self.assertEqual(
            [o["value"] for o in status["options"]],
            ["NEW", "CONTACTED", "FOLLOW_UP_DUE", "CONSULTATION_BOOKED", "CLIENT", "NOT_INTERESTED", "DO_NOT_CONTACT"],
        )
        self.assertEqual([o["position"] for o in status["options"]], list(range(7)))
        self.assertEqual(status["defaultValue"], "'NEW'")

    def test_marketing_opt_in_defaults_to_false(self):
        opt_in = [f for f in add_fields.PEOPLE_FIELDS if f["name"] == "marketingOptIn"][0]
        self.assertIs(opt_in["defaultValue"], False)

    def test_people_plan_idempotent(self):
        names = {f["name"] for f in add_fields.PEOPLE_FIELDS}
        self.assertEqual(add_fields.plan(names, add_fields.PEOPLE_FIELDS), [])
        self.assertEqual(len(add_fields.plan(set(), add_fields.PEOPLE_FIELDS)), 3)

    def test_both_objects_are_planned(self):
        self.assertEqual(set(add_fields.FIELDS_BY_OBJECT), {"opportunity", "person"})


class MarketingViewTest(unittest.TestCase):
    def test_filter_excludes_do_not_contact(self):
        self.assertEqual(json.loads(create_views.marketing_filter_value()), ["DO_NOT_CONTACT"])

    def test_marketing_view_exists_check(self):
        self.assertTrue(create_views.view_exists([{"name": "Marketing list"}], create_views.MARKETING_VIEW_NAME))
        self.assertFalse(create_views.view_exists([{"name": "Lead Pipeline"}], create_views.MARKETING_VIEW_NAME))

    def test_field_named_raises_when_missing(self):
        with self.assertRaises(TwentyError):
            create_views.field_named({"nameSingular": "person", "fields": []}, "leadStatus")


class CreateViewsTest(unittest.TestCase):
    def test_view_exists(self):
        self.assertTrue(create_views.view_exists([{"name": "Lead Pipeline"}]))
        self.assertFalse(create_views.view_exists([{"name": "Other"}]))

    def test_missing_options_skips_groups_twenty_created(self):
        opts = [{"value": "A"}, {"value": "B"}]
        self.assertEqual(create_views.missing_options(opts, {"A", "B"}), [])
        self.assertEqual(create_views.missing_options(opts, {"A"}), [{"value": "B"}])


class ClientTest(unittest.TestCase):
    def test_missing_key_raises(self):
        old = os.environ.pop("TWENTY_API_KEY", None)
        try:
            with self.assertRaises(TwentyError):
                Client()
        finally:
            if old is not None:
                os.environ["TWENTY_API_KEY"] = old


class WorkflowTest(unittest.TestCase):
    def test_workflow_json_valid_and_connected(self):
        with open(os.path.join(ROOT, "workflows", "lead_intake.n8n.json")) as fh:
            wf = json.load(fh)
        names = {n["name"] for n in wf["nodes"]}
        self.assertTrue(set(wf["connections"]) <= names)
        self.assertFalse(wf["active"])


class EnquiryWorkflowTest(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "workflows", "enquiry-to-twenty.json")) as fh:
            self.wf = json.load(fh)
        self.nodes = {n["name"]: n for n in self.wf["nodes"]}

    def test_connections_reference_real_nodes(self):
        for src, outs in self.wf["connections"].items():
            self.assertIn(src, self.nodes)
            for branch in outs["main"]:
                for link in branch:
                    self.assertIn(link["node"], self.nodes)

    def test_opt_in_only_for_exact_yes(self):
        code = self.nodes["Validate"]["parameters"]["jsCode"]
        self.assertIn("=== 'yes'", code)
        self.assertIn("b.marketing", code)

    def test_person_payload_sends_status_and_opt_in(self):
        body = self.nodes["Create Person"]["parameters"]["jsonBody"]
        self.assertIn("leadStatus: 'NEW'", body)
        self.assertIn("marketingOptIn:", body)

    def test_no_secret_in_workflow(self):
        raw = json.dumps(self.wf)
        self.assertIn("$env.TWENTY_API_KEY", raw)
        self.assertNotIn("eyJ", raw)


class ArchitectureDiagramTest(unittest.TestCase):
    def test_svg_mentions_what_is_created(self):
        with open(os.path.join(ROOT, "docs", "architecture.svg")) as fh:
            svg = fh.read()
        for word in ("Marketing list", "Lead Pipeline", "leadStatus", "marketingOptIn", "DO_NOT_CONTACT"):
            self.assertIn(word, svg)


if __name__ == "__main__":
    unittest.main()
