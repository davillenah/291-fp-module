"""Sprinkler hydraulics by the density/area method of NFPA 13 (EP-004)."""
import math
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.sprinkler_hydraulics import domain, parameters
from fireprotectionharness.modules.sprinkler_hydraulics.module import norm_inputs

SEGMENT = dict(id="S1", length_m=10, equivalent_length_m=0, internal_diameter_mm=50, pipe="black_steel_wet", rise_m=0,
               sprinklers=0)
RAW = dict(hazard="ordinary_1", design_area_280=False, supervised=True, inside_hose_l_min=190,
           sprinkler=dict(k_factor=80, coverage_m2=12, source="datasheet"), critical_path=[SEGMENT])


class SprinklerHydraulicsTest(unittest.TestCase):
    def test_hazen_williams_in_si_units_by_hand(self):
        loss = domain.friction_bar_per_m(100, 120, 50, 6.05e5)
        self.assertAlmostEqual(loss, 6.05e5 * 100 ** 1.85 / (120 ** 1.85 * 50 ** 4.87))
        self.assertAlmostEqual(loss * 100, 0.2298, places=3)  # 6.05e5 x 5012 / (7024 x 1.88e8)

    def test_the_remote_sprinkler_never_runs_below_the_minimum_pressure(self):
        light = domain.remote_sprinkler(4.1, 9, 80, 0.5)
        self.assertAlmostEqual(light["flow_l_min"], 80 * math.sqrt(0.5))
        self.assertAlmostEqual(light["pressure_bar"], 0.5)
        dense = domain.remote_sprinkler(12.2, 9, 80, 0.5)
        self.assertAlmostEqual(dense["flow_l_min"], 109.8)

    def test_upstream_sprinklers_discharge_at_the_pressure_of_their_node(self):
        p = parameters.parse(dict(RAW, critical_path=[dict(SEGMENT, sprinklers=1, rise_m=1)]))
        remote = domain.remote_sprinkler(6.1, 12, 80, 0.5)
        path = domain.critical_path(p.segments, remote, 80, {"black_steel_wet": 120}, 6.05e5)
        row = path["rows"][0]
        self.assertAlmostEqual(row["elevation_bar"], 0.0980665)
        self.assertAlmostEqual(path["flow_l_min"], 73.2 + 80 * math.sqrt(row["pressure_out_bar"]))
        self.assertEqual(path["operating"], 2)

    def test_the_norm_tables_give_density_area_hose_and_duration(self):
        criteria, allowance, c_values, constant, minimum = norm_inputs(parameters.parse(RAW), NormTables.load())
        self.assertEqual((criteria, allowance, minimum, constant), ((6.1, 140), (950, 60), 0.5, 605000.0))
        self.assertEqual(c_values["black_steel_dry"], 100)
        big = norm_inputs(parameters.parse(dict(RAW, hazard="extra_2", design_area_280=True, supervised=False)),
                          NormTables.load())
        self.assertEqual((big[0], big[1]), ((15.5, 280), (1900, 120)))

    def test_supply_curve_and_an_incomplete_path(self):
        raw = dict(RAW, supply=dict(static_bar=7, residual_bar=5.5, flow_l_min=2500, source="test"))
        p = parameters.parse(raw)
        result = domain.run(p, *norm_inputs(p, NormTables.load()))
        self.assertFalse(result["path_complete"])  # one sprinkler declared, twelve required
        self.assertAlmostEqual(result["supply"]["available_bar"], 7 - 1.5 * (result["demand_l_min"] / 2500) ** 1.85)

    def test_invalid_inputs_are_refused(self):
        for change in (dict(hazard="medium"), dict(critical_path=[]), dict(supervised="yes"),
                       dict(supply=dict(static_bar=3, residual_bar=4, flow_l_min=100, source="x"))):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(dict(RAW, **change))
        with self.assertRaises(ParameterError):
            norm_inputs(parameters.parse(dict(RAW, inside_hose_l_min=100)), NormTables.load())


if __name__ == "__main__":
    unittest.main()
