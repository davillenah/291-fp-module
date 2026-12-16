"""Portable extinguishers by NFPA 10 (EP-004)."""
import unittest

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.extinguishers import domain, parameters

RAW = dict(class_a=dict(hazard="ordinary", rating_a=2, source="datasheet"))


def rows():
    norm = NormTables.load()
    return {r["hazard"]: r for r in norm.rows("nfpa10-class-a", "class_a")}, norm.rows("nfpa10-class-b", "class_b")


class ExtinguishersTest(unittest.TestCase):
    def test_class_a_count_by_hand(self):
        a, _ = rows()
        self.assertEqual(domain.class_a(1000, 2, a["ordinary"])["count"], 4)  # 2 x 139 = 278 m2 -> 1000 / 278 = 3.6
        self.assertEqual(domain.class_a(1000, 10, a["light"])["per_extinguisher_m2"], 1045)  # capped by the table
        self.assertEqual(domain.class_a(20, 4, a["extra"])["count"], 1)
        self.assertFalse(domain.class_a(100, 2, a["extra"])["rating_ok"])  # extra hazard needs 4-A

    def test_class_b_rating_by_travel_distance(self):
        _, b = rows()
        self.assertTrue(domain.class_b(dict(id="x", hazard="extra", rating_b=40, travel_m=9), b)["ok"])
        self.assertFalse(domain.class_b(dict(id="x", hazard="extra", rating_b=40, travel_m=12), b)["ok"])
        self.assertIsNone(domain.class_b(dict(id="x", hazard="light", rating_b=80, travel_m=20), b)["needed_b"])

    def test_floor_areas_add_up_the_spaces(self):
        spaces = [dict(floor="L1", length_m=10, width_m=5), dict(floor="L1", length_m=2, width_m=2), dict(floor="L2", length_m=3, width_m=3)]
        self.assertEqual(domain.floor_areas(spaces), {"L1": 54, "L2": 9})

    def test_invalid_inputs_are_refused(self):
        for raw in (dict(class_a=dict(hazard="high", rating_a=2, source="x")), dict(RAW, floors=[dict(id="L1", hazard="mid")]),
                    dict(class_a=dict(hazard="light", rating_a=2, source=""))):
            with self.subTest(raw=raw), self.assertRaises(ParameterError):
                parameters.parse(raw)


if __name__ == "__main__":
    unittest.main()
