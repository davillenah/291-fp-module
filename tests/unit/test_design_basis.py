import copy
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.design_basis import domain, parameters
from fireprotectionharness.modules.design_basis.module import DesignBasisModule
from tests.support import OFFICE_INPUTS

RAW = read_json(OFFICE_INPUTS / "design-basis.json")


def changed(path, value):
    raw = copy.deepcopy(RAW)
    target = raw
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return raw


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        p = parameters.parse(RAW)
        self.assertEqual((p.standard, p.evacuation_strategy, p.zone_max_area_m2, p.battery.ageing_factor), ("bs5839_1", "simultaneous", 2000, 1.25))

    def test_nothing_has_a_default(self):
        for key in ("standard", "evacuation_strategy", "zones", "battery", "notification", "audibility"):
            with self.subTest(missing=key), self.assertRaisesRegex(ParameterError, key):
                parameters.parse({k: v for k, v in RAW.items() if k != key})

    def test_unknown_options_are_refused(self):
        for path, value in ((("standard",), "en54"), (("evacuation_strategy",), "random")):
            with self.subTest(path=path), self.assertRaises(ParameterError):
                parameters.parse(changed(path, value))

    def test_physical_limits(self):
        for path, value in ((("battery", "ageing_factor"), 0.9), (("battery", "standby_h"), 0), (("zones", "max_area_m2"), -1),
                            (("notification", "appliance_min_voltage_v"), 24), (("audibility", "margin_above_ambient_db"), -1)):
            with self.subTest(path=path), self.assertRaises(ParameterError):
                parameters.parse(changed(path, value))

    def test_the_minimum_level_is_optional(self):
        raw = copy.deepcopy(RAW)
        del raw["audibility"]["minimum_db"]
        self.assertIsNone(parameters.parse(raw).audibility.minimum_db)


class ModuleTest(unittest.TestCase):
    def test_it_publishes_the_criteria_other_studies_read(self):
        module = DesignBasisModule()
        p = module.parse(RAW)
        outputs = {o.name: o.value for o in module.outputs(p, module.compute(p, {}))}
        self.assertEqual(outputs["design.standard"], "bs5839_1")
        self.assertEqual(outputs["design.criteria"]["notification"]["allowable_drop_pct"], 25.0)
        self.assertEqual(outputs["design.criteria"]["zones_max_area_m2"], 2000)

    def test_the_allowable_drop_is_the_gap_between_panel_and_appliance(self):
        self.assertEqual(domain.appliance_voltage_gap_v(24, 18), 6)
        self.assertEqual(domain.allowable_drop_pct(24, 18), 25.0)


if __name__ == "__main__":
    unittest.main()
