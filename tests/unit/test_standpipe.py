"""Class I standpipe hydraulics by NFPA 14 (EP-004)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.standpipe import domain, parameters
from fireprotectionharness.modules.standpipe.module import norm_inputs
from fireprotectionharness.shared.hydraulics import friction_bar_per_m

SEG = dict(id="S", length_m=10, equivalent_length_m=0, internal_diameter_mm=102.3, pipe="black_steel_wet", rise_m=0, adds="none")
RAW = dict(sprinklered=True, floor_area_m2=500, hose_valve=dict(loss_bar=0.3, source="maker"),
           critical_path=[dict(SEG, id="A", adds="second_outlet"), dict(SEG, id="B", adds="standpipe"), dict(SEG, id="C", adds="standpipe"), dict(SEG, id="D")])


def run(raw):
    p = parameters.parse(raw)
    return domain.run(p, *norm_inputs(p, NormTables.load()))


class StandpipeTest(unittest.TestCase):
    def test_flows_and_pressure_by_hand(self):
        r = run(dict(RAW, critical_path=[dict(SEG, id="A", adds="second_outlet", rise_m=3)]))
        self.assertAlmostEqual(r["rows"][0]["pressure_out_bar"], 6.9 + 0.3 + friction_bar_per_m(950, 120, 102.3, 605000) * 10 + 3 * 0.0980665)
        self.assertEqual(r["flow_l_min"], 1900)

    def test_the_total_is_capped_for_a_sprinklered_building(self):
        self.assertEqual(run(RAW)["flow_l_min"], 3800)  # 950 + 950 + 950 + 950
        self.assertEqual(run(dict(RAW, sprinklered=False))["flow_l_min"], 3800)

    def test_large_unsprinklered_floor_adds_1900_for_the_second_standpipe(self):
        r = run(dict(RAW, sprinklered=False, floor_area_m2=8000))
        self.assertEqual([x["flow_l_min"] for x in r["rows"]], [950, 1900, 3800, 4750])

    def test_invalid_inputs_are_refused(self):
        for change in (dict(critical_path=[SEG]), dict(sprinklered="yes"), dict(critical_path=[dict(SEG, adds="hydrant")])):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse(dict(RAW, **change))


if __name__ == "__main__":
    unittest.main()
