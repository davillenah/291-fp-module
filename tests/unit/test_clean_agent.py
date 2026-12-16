"""Halocarbon clean agent total flooding by NFPA 2001 (EP-004)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.clean_agent import domain, parameters
from fireprotectionharness.modules.clean_agent.module import norm_inputs

AGENT = dict(name="a", k1=0.0664, k2=0.000274, class_a_ec_pct=4.5, heptane_mec_pct=4.5, noael_pct=10, source="listing")
ROOM = dict(id="R", volume_m3=150, min_temp_c=18, max_temp_c=30, altitude_m=0, hazard="class_a", actuation="automatic", tees=0, occupied=True)


def run(**change):
    p = parameters.parse(dict(agent=AGENT, enclosures=[dict(ROOM, **change)]))
    design, tees, altitudes = norm_inputs(NormTables.load())
    return domain.enclosure(p.agent, p.enclosures[0], design, tees, [(m / 1000, f) for m, f in altitudes])


class CleanAgentTest(unittest.TestCase):
    def test_quantity_and_concentration_by_hand(self):
        r = run()
        s = 0.0664 + 0.000274 * 18
        self.assertAlmostEqual(r["design_pct"], 5.4)
        self.assertAlmostEqual(r["weight_kg"], 150 / s * 5.4 / 94.6)
        s30 = 0.0664 + 0.000274 * 30
        self.assertAlmostEqual(r["max_pct"], 100 * r["weight_kg"] * s30 / (150 + r["weight_kg"] * s30))
        self.assertAlmostEqual(domain.concentration(r["weight_kg"], s, 150), 5.4)  # the two equations are inverse

    def test_manual_actuation_tees_and_altitude(self):
        self.assertAlmostEqual(run(actuation="manual")["design_pct"], 4.5 * 1.3)
        self.assertAlmostEqual(run(tees=10)["tee_factor"], 0.06)
        self.assertEqual(run(altitude_m=500)["altitude_factor"], 1.0)  # within 11 percent of sea level
        self.assertAlmostEqual(run(altitude_m=2130)["altitude_factor"], 0.75)

    def test_exposure_in_an_occupied_room(self):
        agent = parameters.parse(dict(agent=dict(AGENT, noael_pct=5.5), enclosures=[ROOM])).agent
        design, tees, altitudes = norm_inputs(NormTables.load())
        r = domain.enclosure(agent, parameters.parse(dict(agent=AGENT, enclosures=[ROOM])).enclosures[0], design, tees, [(m / 1000, f) for m, f in altitudes])
        self.assertFalse(r["exposure_ok"])  # 5.63 % at 30 C above a NOAEL of 5.5 %

    def test_invalid_inputs_are_refused(self):
        for raw in (dict(agent=AGENT, enclosures=[]), dict(agent=AGENT, enclosures=[dict(ROOM, hazard="class_b")]),
                    dict(agent=AGENT, enclosures=[dict(ROOM, max_temp_c=10)]), dict(agent=AGENT, enclosures=[dict(ROOM, occupied="no")])):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
