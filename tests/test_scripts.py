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


if __name__ == "__main__":
    unittest.main()
