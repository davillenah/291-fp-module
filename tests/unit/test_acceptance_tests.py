"""Acceptance tests by NFPA 13, 14, 20, 24, 2001 and 72 (CHG-017)."""
import math
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.acceptance_tests import domain, parameters
from fireprotectionharness.modules.acceptance_tests.module import norm_inputs

RAW = dict(max_static_bar=0.6, static_source="tank", sprinkler_system="wet",
           underground=[dict(id="A", nominal_mm=200, length_m=15, pumped=False), dict(id="B", nominal_mm=150, length_m=120, pumped=True)])
PUMP = dict(rated_l_min=1136, rated_net_bar=5.79, shutoff_bar=8.71, demand_l_min=1533.7, suction_mm=100, driver="electric")


def run(raw=RAW, **available):
    return domain.run(parameters.parse(raw), available, norm_inputs(NormTables.load()))


class AcceptanceTestsTest(unittest.TestCase):
    def test_with_a_pump_the_working_pressure_is_its_shutoff(self):
        r = run(**{"pump.selection": PUMP, "sprinklers.demand": {}, "standpipe.demand": {}})
        self.assertEqual(r["working_bar"], 8.71)
        self.assertEqual(r["sprinklers"]["pressure_bar"], 14)
        self.assertEqual(r["standpipes"]["pressure_bar"], 14)

    def test_above_10_bar_the_sprinkler_test_adds_3_4_bar(self):
        r = run(**{"pump.selection": dict(PUMP, shutoff_bar=12), "sprinklers.demand": {}, "standpipe.demand": {}})
        self.assertAlmostEqual(r["sprinklers"]["pressure_bar"], 15.4)
        self.assertAlmostEqual(r["standpipes"]["pressure_bar"], 15.4)

    def test_a_dry_system_adds_the_air_test(self):
        r = run(dict(RAW, sprinkler_system="dry"), **{"sprinklers.demand": {}})
        self.assertEqual((r["sprinklers"]["air"]["test_bar"], r["sprinklers"]["air"]["duration_h"]), (2.8, 24))
        self.assertEqual(r["working_bar"], 0.6)

    def test_underground_flushing_and_makeup_by_hand(self):
        rows = run(**{"pump.selection": dict(PUMP, shutoff_bar=12)})["underground"]
        self.assertEqual((rows[0]["flush_l_min"], rows[0]["pressure_bar"], rows[0]["working_bar"]), (5900, 14, 0.6))
        self.assertAlmostEqual(rows[0]["makeup_l_h"], 0.944 * 0.15)
        self.assertAlmostEqual(rows[1]["pressure_bar"], 15.4)
        self.assertAlmostEqual(rows[1]["makeup_l_h"], 0.708 * 1.2 * math.sqrt(15.4 / 14))

    def test_pump_points_controller_and_suction_flushing(self):
        x = run(**{"pump.selection": PUMP})["pump"]
        self.assertEqual([(r["point"], r["flow_l_min"]) for r in x["rows"]], [("churn", 0), ("rated", 1136), ("peak", 1704)])
        self.assertAlmostEqual(x["rows"][0]["net_bar"], 5.79 * 1.4)
        self.assertAlmostEqual(x["rows"][2]["net_bar"], 5.79 * 0.65)
        self.assertEqual((x["controller"]["automatic_starts"], x["controller"]["total_run_min"]), (6, 60))
        self.assertEqual(x["suction_flush_l_min"], 2240)

    def test_clean_agent_and_alarm(self):
        r = run(**{"clean_agent.quantities": {"B": 10, "A": 5}, "detectors.totals": {"by_type": {"smoke": 7, "heat": 2}}})
        self.assertEqual(r["clean_agent"]["enclosures"], ["A", "B"])
        self.assertEqual((r["clean_agent"]["retention_ratio"], r["clean_agent"]["retention_min"]), (0.85, 10))
        self.assertEqual(r["alarm"]["devices"], 9)
        self.assertNotIn("pump", r)

    def test_invalid_inputs_are_refused(self):
        for change in (dict(sprinkler_system="deluge"), dict(underground=[dict(id="A", nominal_mm=150, length_m=1, pumped="no")])):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(dict(RAW, **change))


if __name__ == "__main__":
    unittest.main()
