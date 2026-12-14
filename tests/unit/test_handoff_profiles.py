"""Every handover profile asks only for names that a module publishes, and fits its schema."""
import json
import unittest

from fireprotectionharness.core.registry import Registry
from fireprotectionharness.core.schema import validate
from tests.support import ROOT


class HandoffProfileTest(unittest.TestCase):
    def test_every_profile_fits_the_schema_and_names_published_outputs(self):
        schema = json.loads((ROOT / "schemas" / "handoff-profile.schema.json").read_text(encoding="utf-8"))
        registry = Registry.discover()
        published = {name for module_id in registry.ids() for name in registry.get(module_id).publishes}
        profiles = sorted((ROOT / "handoffs").glob("*.json"))
        self.assertTrue(profiles)
        for path in profiles:
            data = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(profile=path.name):
                self.assertEqual(validate(data, schema), [])
                self.assertEqual(path.stem, data["consumer"])
                self.assertEqual(set(data["outputs"]) - published, set())


if __name__ == "__main__":
    unittest.main()
