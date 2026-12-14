import copy
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.spaces import domain, parameters
from fireprotectionharness.modules.spaces.module import SpacesModule
from tests.support import OFFICE_INPUTS

RAW = read_json(OFFICE_INPUTS / "spaces.json")


def with_space(**changes):
    raw = copy.deepcopy(RAW)
    raw["floors"][0]["spaces"][0].update(changes)
    return raw


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid_and_defaults_are_the_neutral_ones(self):
        p = parameters.parse(RAW)
        office = p.floors[0].spaces[0]
        self.assertEqual((len(p.floors), office.ceiling_type, office.environment, office.sleeping, office.detector), (2, "flat", (), False, None))

    def test_bad_values_are_refused_with_their_path(self):
        for changes in ({"length_m": 0}, {"ceiling_type": "domed"}, {"environment": ["lava"]}, {"detector": "flame"},
                        {"heat_class": "B"}, {"name": " "}, {"sleeping": "yes"}, {"coverage": {"radius_m": -1}}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ParameterError, "spaces.floors"):
                parameters.parse(with_space(**changes))

    def test_repeated_ids_are_refused(self):
        raw = copy.deepcopy(RAW)
        raw["floors"][0]["spaces"][1]["id"] = raw["floors"][0]["spaces"][0]["id"]
        with self.assertRaisesRegex(ParameterError, "used twice"):
            parameters.parse(raw)
        raw = copy.deepcopy(RAW)
        raw["floors"][1]["id"] = raw["floors"][0]["id"]
        with self.assertRaisesRegex(ParameterError, "used twice"):
            parameters.parse(raw)

    def test_the_same_space_id_may_repeat_on_another_floor(self):
        self.assertEqual({s["id"] for s in domain.flat_spaces(parameters.parse(RAW).floors)} >= {"L01/S01", "L02/S01"}, True)


class DomainTest(unittest.TestCase):
    def test_areas(self):
        records = domain.flat_spaces(parameters.parse(RAW).floors)
        self.assertEqual(domain.floor_area_m2(records), 24 * 12 * 2 + 30 + 20 + 80 + 48)
        self.assertEqual(domain.area_by_floor(records), {"L01": 418.0, "L02": 336.0})


class ModuleTest(unittest.TestCase):
    def test_it_publishes_the_flat_list(self):
        module = SpacesModule()
        p = module.parse(RAW)
        outputs = {o.name: o.value for o in module.outputs(p, module.compute(p, {}))}
        self.assertEqual(len(outputs["spaces.list"]), 6)
        self.assertEqual(outputs["spaces.floor_area_m2"], 754.0)


if __name__ == "__main__":
    unittest.main()
