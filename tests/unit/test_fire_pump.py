"""Fire pump selection by NFPA 20 (EP-004)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.fire_pump import domain, parameters
from fireprotectionharness.modules.fire_pump.module import assembly_inputs, norm_inputs

RAW = dict(suction=dict(min_bar=0.2, max_bar=0.6, source="tank"), discharge_losses_bar=0.3, serves_inside_hose=True,
           system_rating=dict(bar=12.1, source="listing"), driver="electric",
           pressure_maintenance=dict(normal_leakage_l_min=2, min_static_suction_bar=0.2, certified_churn_net_bar=None, source="maker"))


def inputs():
    norm = NormTables.load()
    return (*norm_inputs(norm), *assembly_inputs(norm))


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
        result = domain.run(parameters.parse(RAW), dict(flow_l_min=1343.7, pressure_bar=4.27),
                            dict(inside_hose_l_min=190), *inputs())
        chosen = result["chosen"]
        self.assertEqual(chosen["rated_l_min"], 1136)  # 1533.7 / 1.5 = 1022 -> 1136
        self.assertAlmostEqual(chosen["rated_net_bar"], 4.37 / (1 - 0.35 * (1533.7 / 1136 - 1) / 0.5), places=6)
        self.assertAlmostEqual(result["shutoff"]["pressure_bar"], chosen["rated_net_bar"] * 1.4 + 0.6)
        self.assertTrue(result["shutoff"]["ok"])

    def test_a_small_demand_keeps_the_minimum_net_pressure_and_a_huge_one_fits_no_pump(self):
        small = domain.run(parameters.parse(RAW), dict(flow_l_min=100, pressure_bar=1.0), dict(inside_hose_l_min=0), *inputs())
        self.assertEqual(small["chosen"]["rated_net_bar"], 2.7)
        huge = domain.run(parameters.parse(RAW), dict(flow_l_min=40000, pressure_bar=5), dict(inside_hose_l_min=0), *inputs())
        self.assertIsNone(huge["chosen"])
        self.assertIsNone(huge["assembly"])

    def test_pipe_sizes_of_table_4_28_b(self):
        sizes, _ = assembly_inputs(NormTables.load())
        self.assertEqual(len(sizes), 21)
        row = domain.pipe_sizes(1136, sizes)
        self.assertEqual((row["suction_mm"], row["discharge_mm"], row["relief_valve_mm"], row["meter_mm"]), (100, 100, 65, 85))
        self.assertEqual(domain.pipe_sizes(18925, sizes)["suction_mm"], 400)

    def test_jockey_flow_and_settings_by_hand(self):
        result = domain.run(parameters.parse(RAW), dict(flow_l_min=1343.7, pressure_bar=4.27, remote_l_min=73.2),
                            dict(inside_hose_l_min=190), *inputs())
        j, rated = result["jockey"], result["chosen"]["rated_net_bar"]
        self.assertEqual(j["min_flow_l_min"], 3.8)  # the 1 gpm floor beats the 2 L/min leakage
        self.assertAlmostEqual(j["stop_bar"], rated * 1.4 + 0.2)
        self.assertAlmostEqual(j["start_bar"], j["stop_bar"] - 0.68)
        self.assertAlmostEqual(j["pump_start_bar"], j["stop_bar"] - 1.36)
        self.assertTrue(j["flow_ok"])
        self.assertFalse(j["certified"])

    def test_a_certified_churn_replaces_the_bound_and_a_large_jockey_is_refused(self):
        raw = dict(RAW, pressure_maintenance=dict(normal_leakage_l_min=90, min_static_suction_bar=0.5, certified_churn_net_bar=7.0,
                                                  source="curve"))
        j = domain.run(parameters.parse(raw), dict(flow_l_min=1343.7, pressure_bar=4.27, remote_l_min=73.2),
                       dict(inside_hose_l_min=190), *inputs())["jockey"]
        self.assertAlmostEqual(j["stop_bar"], 7.5)
        self.assertTrue(j["certified"])
        self.assertFalse(j["flow_ok"])  # 90 L/min is more than one sprinkler

    def test_invalid_inputs_are_refused(self):
        for change in (dict(serves_inside_hose="yes"), dict(suction=dict(min_bar=1, max_bar=0.5, source="x")),
                       dict(system_rating=dict(bar=0.5, source="x")), dict(driver="steam")):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(dict(RAW, **change))


if __name__ == "__main__":
    unittest.main()
