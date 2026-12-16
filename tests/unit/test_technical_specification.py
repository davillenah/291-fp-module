"""Technical specification of the equipment: listing and design values (CHG-023)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.technical_specification import domain, parameters
from fireprotectionharness.modules.technical_specification.module import norm_inputs

PUMP = dict(tag="BI", kind="fire_pump", description="pump", listing="UL", rated_l_min=1136, rated_bar=6.0)
RAW = dict(site="site", warranty_months=12, equipment=[PUMP])
DESIGN = {"pump.selection": dict(rated_l_min=1136, rated_net_bar=5.79, jockey_min_l_min=3.8),
          "sprinklers.demand": dict(remote_l_min=73.2, k_factor=80), "supply.reserve": dict(net_required_m3=137.6),
          "clean_agent.quantities": {"Room": 120.0}}


def run(*equipment):
    raw = dict(RAW, equipment=list(equipment))
    return domain.run(parameters.parse(raw), DESIGN, norm_inputs(NormTables.load()))


class TechnicalSpecificationTest(unittest.TestCase):
    def test_the_listing_of_each_standard(self):
        listing = norm_inputs(NormTables.load())
        self.assertEqual((listing["fire_pump"]["standard"], listing["fire_pump"]["clause"]), ("NFPA 20", "4.7.1"))
        self.assertEqual(listing["hose_valve"]["requirement"], "listed to UL 668")
        self.assertEqual(listing["tank"]["standard"], "NFPA 22")

    def test_a_pump_that_meets_the_selection_passes(self):
        self.assertEqual(run(PUMP)["failing"], [])

    def test_an_unlisted_item_or_a_small_pump_fails(self):
        self.assertEqual(run(dict(PUMP, listing=""))["failing"], ["BI"])
        self.assertEqual(run(dict(PUMP, rated_bar=5.0))["failing"], ["BI"])

    def test_a_jockey_needs_no_listing_but_must_stay_below_one_sprinkler(self):
        jockey = dict(tag="BJ", kind="jockey_pump", description="j", listing="", rated_l_min=20)
        self.assertEqual(run(jockey)["failing"], [])
        self.assertEqual(run(dict(jockey, rated_l_min=80))["failing"], ["BJ"])

    def test_sprinkler_tank_and_agent_checks(self):
        ok = run(dict(tag="R", kind="sprinkler", description="s", listing="UL", k_factor=80),
                 dict(tag="T", kind="tank", description="t", listing="", capacity_m3=151.4),
                 dict(tag="A", kind="clean_agent_system", description="a", listing="UL", agent_kg=125, enclosure="Room"))
        self.assertEqual(ok["failing"], [])
        bad = run(dict(tag="R", kind="sprinkler", description="s", listing="UL", k_factor=115),
                  dict(tag="T", kind="tank", description="t", listing="", capacity_m3=100),
                  dict(tag="A", kind="clean_agent_system", description="a", listing="UL", agent_kg=125, enclosure="Other"))
        self.assertEqual(bad["failing"], ["R", "T", "A"])

    def test_an_unknown_kind_fails(self):
        self.assertEqual(run(dict(PUMP, kind="teleporter"))["failing"], ["BI"])

    def test_invalid_inputs_are_refused(self):
        for raw in (dict(RAW, equipment=[PUMP, PUMP]), dict(RAW, warranty_months=0), dict(RAW, equipment=[dict(PUMP, rated_bar=-1)])):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
