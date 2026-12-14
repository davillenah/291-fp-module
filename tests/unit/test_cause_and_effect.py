import copy
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.cause_and_effect import domain, parameters
from fireprotectionharness.modules.cause_and_effect.module import CauseAndEffectModule
from tests.support import OFFICE_INPUTS

RAW = read_json(OFFICE_INPUTS / "cause-and-effect.json")
ZONES = [{"zone": "Z1"}, {"zone": "Z2"}, {"zone": "Z3"}]


def cell(matrix, cause, effect):
    return next((c for c in matrix["cells"] if c["cause"] == cause and c["effect"] == effect), None)


def interface(**changes):
    return {"id": "X1", "system": "notification", "signal": "relay", "direction": "output", "owner": "o", "description": "d", "trigger": "any_alarm"} | changes


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid_and_single_is_the_only_default_confirmation(self):
        p = parameters.parse(RAW)
        self.assertEqual((len(p.interfaces), p.interfaces[0]["confirmation"], p.interfaces[0]["delay_s"]), (7, "single", None))

    def test_a_timed_confirmation_needs_the_delay_of_the_fire_strategy(self):
        for confirmation in parameters.TIMED:
            with self.subTest(confirmation=confirmation), self.assertRaisesRegex(ParameterError, "delay_s"):
                parameters.parse({"interfaces": [interface(confirmation=confirmation)]})

    def test_a_trigger_by_zones_needs_zones(self):
        with self.assertRaisesRegex(ParameterError, "zones"):
            parameters.parse({"interfaces": [interface(trigger="zones")]})

    def test_bad_choices_and_repeated_ids_are_refused(self):
        for changes in ({"system": "magic"}, {"signal": "radio"}, {"direction": "both"}, {"trigger": "never"}, {"owner": " "}):
            with self.subTest(changes=changes), self.assertRaises(ParameterError):
                parameters.parse({"interfaces": [interface(**changes)]})
        with self.assertRaisesRegex(ParameterError, "used twice"):
            parameters.parse({"interfaces": [interface(), interface()]})

    def test_no_interfaces_is_allowed(self):
        self.assertEqual(parameters.parse({"interfaces": []}).interfaces, ())


class DomainTest(unittest.TestCase):
    def setUp(self):
        self.interfaces = list(parameters.parse(RAW).interfaces)
        self.matrix, self.issues = domain.build_matrix(["Z1", "Z2", "Z3"], self.interfaces, "simultaneous")

    def test_any_alarm_acts_on_every_zone_and_the_manual_call_points(self):
        for cause in ("alarm/Z1", "alarm/Z2", "alarm/Z3", "manual_call_point"):
            self.assertEqual(cell(self.matrix, cause, "NAC1")["action"], "activate")
        self.assertIsNone(cell(self.matrix, "fault", "NAC1"))

    def test_a_zone_trigger_acts_only_on_its_zones_and_keeps_its_delay(self):
        self.assertEqual(cell(self.matrix, "alarm/Z1", "DOOR1")["delay_s"], 30)
        self.assertIsNone(cell(self.matrix, "alarm/Z2", "DOOR1"))
        self.assertIsNone(cell(self.matrix, "manual_call_point", "DOOR1"))

    def test_faults_and_inputs(self):
        self.assertEqual(cell(self.matrix, "fault", "FLT1")["action"], "activate")
        self.assertEqual(cell(self.matrix, "input/SPK1", "panel_indication")["action"], "indicate")
        self.assertNotIn("SPK1", [e["id"] for e in self.matrix["effects"]])

    def test_a_phased_evacuation_without_a_sequence_is_reported_not_guessed(self):
        _, issues = domain.build_matrix(["Z1"], self.interfaces, "phased")
        self.assertEqual([i["id"] for i in issues], ["NAC1"])
        self.assertEqual(self.issues, [])

    def test_an_unknown_zone_is_refused(self):
        with self.assertRaisesRegex(ParameterError, "Z9"):
            domain.check_zones([dict(id="X", zones=("Z9",))], ["Z1"])

    def test_the_interface_list_has_an_empty_test_record_per_line(self):
        self.assertTrue(all(i["test_record"] for i in domain.interface_list(self.interfaces)))


class ModuleTest(unittest.TestCase):
    def test_the_published_names(self):
        module = CauseAndEffectModule()
        p = module.parse(RAW)
        results = module.compute(p, {"design.evacuation_strategy": "simultaneous", "zones.schedule": ZONES})
        self.assertEqual({o.name for o in module.outputs(p, results)}, {"cause_effect.matrix", "cause_effect.interface_list", "cause_effect.issues"})
        self.assertEqual(module.blockers(p, results), [])

    def test_a_zone_the_building_does_not_have_is_refused(self):
        module = CauseAndEffectModule()
        with self.assertRaises(ParameterError):
            module.compute(module.parse(RAW), {"design.evacuation_strategy": "simultaneous", "zones.schedule": [{"zone": "Z1"}]})

    def test_a_staged_evacuation_is_an_open_matter(self):
        module = CauseAndEffectModule()
        p = module.parse(RAW)
        results = module.compute(p, {"design.evacuation_strategy": "staged", "zones.schedule": ZONES})
        self.assertEqual(len(module.blockers(p, results)), 1)


if __name__ == "__main__":
    unittest.main()
