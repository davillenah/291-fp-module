"""Water supply: reserve, tank by NFPA 22 and private main by NFPA 24 (CHG-015)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.water_supply import domain, parameters
from fireprotectionharness.modules.water_supply.module import norm_inputs
from fireprotectionharness.shared.hydraulics import friction_bar_per_m

MAIN = dict(supplies_hydrants=True, nominal_mm=150, internal_diameter_mm=154.1, length_m=100, equivalent_length_m=20,
            pipe="cement_lined_iron", rise_m=2)
RAW = dict(tank=dict(net_capacity_m3=None, source="steel"), refill=dict(automatic_l_min=0, fill_l_min=400, source="mains"),
           private_main=MAIN)
WATER = dict(flow_l_min=2294, duration_min=60, volume_m3=137.64)


def run(raw, water=WATER, standpipe=None):
    p = parameters.parse(raw)
    return domain.run(p, water, standpipe, norm_inputs(p, NormTables.load()))


class WaterSupplyTest(unittest.TestCase):
    def test_the_norm_values(self):
        values = norm_inputs(parameters.parse(RAW), NormTables.load())
        self.assertEqual((values["standpipe_duration_min"], values["max_fill_hours"], values["min_hydrant_main_mm"]), (30, 8, 150))
        self.assertEqual((values["standard_sizes"][0], values["standard_sizes"][-1], len(values["standard_sizes"])), (18.93, 1892.5, 15))

    def test_smallest_standard_tank_and_filling_by_hand(self):
        r = run(RAW)
        self.assertEqual(r["tank"]["adopted_m3"], 151.40)  # 137.64 m3 -> 40,000 gal
        self.assertTrue(r["tank"]["ok"])
        self.assertAlmostEqual(r["filling"]["hours"], 137.64 * 1000 / 400 / 60)
        self.assertTrue(r["filling"]["ok"])

    def test_the_automatic_refill_counts_during_the_fire(self):
        r = run(dict(RAW, refill=dict(automatic_l_min=450, fill_l_min=450, source="mains")))
        self.assertAlmostEqual(r["tank"]["net_required_m3"], 137.64 - 27)  # 450 L/min for 60 min
        self.assertEqual(r["tank"]["adopted_m3"], 113.55)

    def test_the_standpipe_demand_governs_when_its_volume_is_greater(self):
        r = run(RAW, standpipe=dict(flow_l_min=5000, pressure_bar=8))
        self.assertEqual(r["reserve"]["governing"]["id"], "standpipes")
        self.assertEqual(r["reserve"]["governing"]["volume_m3"], 150)
        self.assertEqual(r["main"]["flow_l_min"], 5000)

    def test_a_declared_tank_too_small_a_slow_source_and_a_small_hydrant_main_are_found(self):
        r = run(dict(RAW, tank=dict(net_capacity_m3=100, source="x"), refill=dict(automatic_l_min=0, fill_l_min=200, source="x"),
                     private_main=dict(MAIN, nominal_mm=100, internal_diameter_mm=102)))
        self.assertFalse(r["tank"]["ok"])
        self.assertFalse(r["filling"]["ok"])  # 137.64 m3 at 200 L/min = 11.5 h
        self.assertFalse(r["main"]["size_ok"])

    def test_main_loss_by_hand(self):
        m = run(RAW)["main"]
        self.assertAlmostEqual(m["friction_bar"], friction_bar_per_m(2294, 140, 154.1, 605000) * 120)
        self.assertAlmostEqual(m["elevation_bar"], 2 * 0.0980665)

    def test_without_a_private_main_there_is_no_main_result(self):
        self.assertIsNone(run({k: v for k, v in RAW.items() if k != "private_main"})["main"])

    def test_invalid_inputs_are_refused(self):
        for change in (dict(refill=dict(automatic_l_min=500, fill_l_min=400, source="x")),
                       dict(private_main=dict(MAIN, supplies_hydrants="yes")), dict(tank=dict(net_capacity_m3=-1, source="x"))):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(dict(RAW, **change))
        with self.assertRaises(ParameterError):
            run(dict(RAW, private_main=dict(MAIN, pipe="bamboo")))


if __name__ == "__main__":
    unittest.main()
