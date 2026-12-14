import copy
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.audibility import domain, parameters
from fireprotectionharness.modules.audibility.module import AudibilityModule
from tests.support import OFFICE_INPUTS

RAW = read_json(OFFICE_INPUTS / "audibility.json")
CRITERIA = {"audibility": {"margin_above_ambient_db": 5, "minimum_db": 65}}


class DomainTest(unittest.TestCase):
    def test_six_decibels_per_doubling_of_the_distance(self):
        self.assertAlmostEqual(domain.level_at_distance(100, 2, 0) - domain.level_at_distance(100, 4, 0), 6.02, places=2)

    def test_closer_than_one_metre_is_not_extrapolated(self):
        self.assertEqual(domain.level_at_distance(100, 0.2, 0), 100.0)

    def test_the_distance_for_a_level_inverts_the_level(self):
        distance = domain.distance_for_level(100, 65, 0)
        self.assertAlmostEqual(domain.level_at_distance(100, distance, 0), 65.0, places=1)
        self.assertEqual(domain.distance_for_level(60, 65, 0), 0.0)

    def test_the_required_level_is_the_ambient_plus_the_margin_but_not_below_the_minimum(self):
        self.assertEqual(domain.required_level_db(50, 5, 65), 65.0)
        self.assertEqual(domain.required_level_db(70, 5, 65), 75.0)
        self.assertEqual(domain.required_level_db(50, 5, None), 55.0)

    def test_it_matches_the_original_engine(self):
        found = domain.area_check(RAW["areas"][0], CRITERIA["audibility"])
        self.assertEqual((found["level_db"], found["required_db"], found["max_distance_m"], found["ok"]), (74.895, 65.0, 56.234, True))


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        self.assertEqual(len(parameters.parse(RAW).areas), 2)

    def test_nothing_has_a_default(self):
        raw = copy.deepcopy(RAW)
        del raw["areas"][0]["extra_attenuation_db"]
        with self.assertRaisesRegex(ParameterError, "extra_attenuation_db"):
            parameters.parse(raw)

    def test_repeated_areas_are_refused(self):
        raw = copy.deepcopy(RAW)
        raw["areas"][1]["id"] = raw["areas"][0]["id"]
        with self.assertRaisesRegex(ParameterError, "used twice"):
            parameters.parse(raw)


class ModuleTest(unittest.TestCase):
    def test_the_worst_margin_and_the_open_matters(self):
        module = AudibilityModule()
        p = module.parse(RAW)
        results = module.compute(p, {"design.criteria": CRITERIA})
        self.assertEqual({o.name: o.value for o in module.outputs(p, results)}["audibility.worst_margin_db"], 9.895)
        self.assertEqual(module.blockers(p, results), [])

    def test_a_weak_sounder_is_an_open_matter(self):
        module = AudibilityModule()
        raw = copy.deepcopy(RAW)
        raw["areas"][0]["level_at_1m_db"] = 80
        p = module.parse(raw)
        self.assertEqual(len(module.blockers(p, module.compute(p, {"design.criteria": CRITERIA}))), 1)


if __name__ == "__main__":
    unittest.main()
