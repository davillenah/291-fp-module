"""Inspection, testing and maintenance plan by NFPA 25 (CHG-016)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.itm_plan import domain, parameters
from fireprotectionharness.modules.itm_plan.module import norm_inputs

RAW = dict(systems=["sprinklers", "fire_pump"], features=["wet"])


def run(raw=RAW, pump=None):
    return domain.run(parameters.parse(raw), pump, norm_inputs(NormTables.load()))


def items(result, system):
    return {x["item"]: x["frequency"] for b in result["blocks"] if b["system"] == system for x in b["rows"]}


class ItmPlanTest(unittest.TestCase):
    def test_values_of_the_summary_tables(self):
        r = run(pump=dict(driver="electric"))
        self.assertEqual(items(r, "sprinklers")["Sprinklers"], "Annually")
        self.assertEqual(items(r, "sprinklers")["Sprinklers (all)"], "At 50 years and every 10 years thereafter")
        pump = items(r, "fire_pump")
        self.assertEqual(pump["Electric motor-driven fire pump (no flow)"], "Weekly/monthly")
        self.assertEqual(pump["Pump performance (flow)"], "Annually")
        self.assertNotIn("Diesel fuel testing", pump)

    def test_the_driver_of_the_pump_chooses_its_rows(self):
        pump = items(run(pump=dict(driver="diesel")), "fire_pump")
        self.assertEqual(pump["Diesel engine-driven fire pump (no flow)"], "Weekly")
        self.assertNotIn("Electric motor-driven fire pump (no flow)", pump)

    def test_valves_always_close_the_plan_and_features_choose_rows(self):
        r = run(dict(systems=["sprinklers"], features=["dry"]))
        self.assertEqual([b["system"] for b in r["blocks"]], ["sprinklers", "valves"])
        self.assertIn("Dry pipe valves, trip test", items(r, "valves"))
        self.assertIn("Sprinklers (dry)", items(r, "sprinklers"))
        self.assertNotIn("Alarm valves, exterior", items(r, "valves"))

    def test_rows_are_ordered_by_activity(self):
        for block in run()["blocks"]:
            order = [domain.ACTIVITIES.index(x["activity"]) for x in block["rows"]]
            self.assertEqual(order, sorted(order))

    def test_invalid_inputs_are_refused(self):
        for raw in (dict(systems=[], features=[]), dict(systems=["foam"], features=[]), dict(systems=["sprinklers"], features=["x"])):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
