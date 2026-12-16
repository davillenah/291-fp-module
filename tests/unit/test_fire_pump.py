"""Fire pump selection by NFPA 20 (EP-004)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.fire_pump import domain, parameters
from fireprotectionharness.modules.fire_pump.module import norm_inputs

RAW = dict(suction=dict(min_bar=0.2, max_bar=0.6, source="tank"), discharge_losses_bar=0.3, serves_inside_hose=True,
           system_rating=dict(bar=12.1, source="listing"))


class FirePumpTest(unittest.TestCase):
    def test_the_norm_tables(self):
        capacities, limits = norm_inputs(NormTables.load())
        self.assertEqual((capacities[0], capacities[-1], len(capacities)), (95, 18925, 21))
        self.assertEqual((limits["max_demand_to_rated_flow"], limits["min_head_ratio_at_overload"], limits["max_shutoff_head_ratio"]),
                         (1.5, 0.65, 1.4))

    def test_guaranteed_pressure_falls_on_a_line_to_65_percent(self):
        self.assertEqual(domain.guaranteed_ratio(0.8, 1.5, 0.65), 1.0)
        self.assertAlmostEqual(domain.guaranteed_ratio(1.5, 1.5, 0.65), 0.65)
        self.assertAlmostEqual(domain.guaranteed_ratio(1.35, 1.5, 0.65), 0.755)

    def test_selection_and_shutoff_by_hand(self):
        capacities, limits = norm_inputs(NormTables.load())
        result = domain.run(parameters.parse(RAW), dict(flow_l_min=1343.7, pressure_bar=4.27),
                            dict(inside_hose_l_min=190), capacities, limits)
        chosen = result["chosen"]
        self.assertEqual(chosen["rated_l_min"], 1136)  # 1533.7 / 1.5 = 1022 -> 1136
        self.assertAlmostEqual(chosen["rated_net_bar"], 4.37 / (1 - 0.35 * (1533.7 / 1136 - 1) / 0.5), places=6)
        self.assertAlmostEqual(result["shutoff"]["pressure_bar"], chosen["rated_net_bar"] * 1.4 + 0.6)
        self.assertTrue(result["shutoff"]["ok"])

    def test_a_small_demand_keeps_the_minimum_net_pressure_and_a_huge_one_fits_no_pump(self):
        capacities, limits = norm_inputs(NormTables.load())
        small = domain.run(parameters.parse(RAW), dict(flow_l_min=100, pressure_bar=1.0), dict(inside_hose_l_min=0), capacities, limits)
        self.assertEqual(small["chosen"]["rated_net_bar"], 2.7)
        huge = domain.run(parameters.parse(RAW), dict(flow_l_min=40000, pressure_bar=5), dict(inside_hose_l_min=0), capacities, limits)
        self.assertIsNone(huge["chosen"])

    def test_invalid_inputs_are_refused(self):
        for change in (dict(serves_inside_hose="yes"), dict(suction=dict(min_bar=1, max_bar=0.5, source="x")),
                       dict(system_rating=dict(bar=0.5, source="x"))):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(dict(RAW, **change))


if __name__ == "__main__":
    unittest.main()
