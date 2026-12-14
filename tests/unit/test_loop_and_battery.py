import copy
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.loop_and_battery import domain, parameters
from fireprotectionharness.modules.loop_and_battery.module import LoopAndBatteryModule
from tests.support import OFFICE_INPUTS

RAW = read_json(OFFICE_INPUTS / "loop-and-battery.json")
CRITERIA = {"battery": {"standby_h": 24, "alarm_h": 0.5, "ageing_factor": 1.25},
            "notification": {"panel_voltage_v": 24, "appliance_min_voltage_v": 18, "allowable_drop_pct": 25.0}}


class DomainTest(unittest.TestCase):
    def test_the_battery_matches_the_original_engine(self):
        found = domain.battery_capacity_ah(0.35, 24, 1.8, 0.5, 1.25)
        self.assertEqual((found["standby_ah"], found["alarm_ah"], found["capacity_ah"]), (8.4, 0.9, 11.625))

    def test_the_voltage_drop_matches_the_original_engine(self):
        found = domain.voltage_drop(0.6, 120, 1.5, 24, 25.0)
        self.assertEqual((found["drop_v"], found["drop_pct"], found["end_voltage_v"], found["ok"]), (1.68, 7.0, 22.32, True))
        self.assertEqual(domain.voltage_drop(0.9, 180, 1.5, 24, 25.0)["drop_v"], 3.78)

    def test_the_maximum_length_is_where_the_drop_reaches_the_limit(self):
        length = domain.max_length_m(0.6, 1.5, 24, 25.0)
        self.assertAlmostEqual(domain.voltage_drop(0.6, length, 1.5, 24, 25.0)["drop_pct"], 25.0, places=2)
        self.assertIsNone(domain.max_length_m(0, 1.5, 24, 25.0))

    def test_a_long_circuit_fails(self):
        self.assertFalse(domain.voltage_drop(0.9, 400, 1.5, 24, 25.0)["ok"])

    def test_a_loop_is_checked_against_each_limit_of_the_manufacturer(self):
        loop = dict(id="L", devices=100, length_m=900, resistance_ohm=60, max_devices=127, max_length_m=2000, max_resistance_ohm=50)
        found = domain.loop_check(loop)
        self.assertEqual((found["ok"], found["checks"]["resistance_ohm"]["ok"], found["checks"]["devices"]["ok"]), (False, False, True))


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        p = parameters.parse(RAW)
        self.assertEqual((len(p.circuits), len(p.loops), p.resistivity_ohm_mm2_m), (2, 1, None))

    def test_circuits_and_loops_are_optional_lists(self):
        raw = {"loads": RAW["loads"]}
        p = parameters.parse(raw)
        self.assertEqual((p.circuits, p.loops), ((), ()))

    def test_bad_values_are_refused(self):
        for path, value in ((("loads", "standby_a"), -1), (("notification_circuits", 0, "section_mm2"), 0), (("loops", 0, "max_devices"), 0)):
            raw = copy.deepcopy(RAW)
            target = raw
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_the_loads_have_no_default(self):
        with self.assertRaisesRegex(ParameterError, "loads"):
            parameters.parse({})


class ModuleTest(unittest.TestCase):
    def test_the_published_values(self):
        module = LoopAndBatteryModule()
        p = module.parse(RAW)
        results = module.compute(p, {"design.criteria": CRITERIA})
        outputs = {o.name: o for o in module.outputs(p, results)}
        self.assertEqual((outputs["battery.capacity_ah"].value, outputs["battery.capacity_ah"].unit), (11.625, "Ah"))
        self.assertEqual(len(outputs["notification.circuits"].value), 2)
        self.assertEqual(module.blockers(p, results), [])

    def test_a_failing_circuit_is_an_open_matter(self):
        module = LoopAndBatteryModule()
        raw = copy.deepcopy(RAW)
        raw["notification_circuits"][0]["length_m"] = 900
        p = module.parse(raw)
        self.assertEqual(len(module.blockers(p, module.compute(p, {"design.criteria": CRITERIA}))), 1)


if __name__ == "__main__":
    unittest.main()
