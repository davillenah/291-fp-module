import unittest

from fireprotectionharness.core.errors import SelectionError
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.detector_layout import domain
from fireprotectionharness.modules.detector_layout.module import RULES, DetectorLayoutModule, reference

REFERENCE = reference(NormTables.load())
RULES_DATA = read_json(RULES)


def space(**changes):
    base = dict(id="L01/S01", floor="L01", space="S01", name="Room", use=None, length_m=24.0, width_m=12.0, ceiling_height_m=3.0,
                ceiling_type="flat", environment=[], zone="Z1", sleeping=False, detector=None, heat_class="other", coverage=None)
    return base | changes


class CoverageTest(unittest.TestCase):
    def test_nfpa_smoke_from_the_spacing_and_the_factor(self):
        rule = domain.coverage_rule("nfpa72", "smoke", 3.0, REFERENCE)
        self.assertEqual((rule["radius_m"], rule["area_m2"], rule["source"]), (6.37, 82.81, "reference"))

    def test_bs_smoke_and_heat_by_radius(self):
        self.assertEqual(domain.coverage_rule("bs5839_1", "smoke", 3.0, REFERENCE)["radius_m"], 7.5)
        heat = domain.coverage_rule("bs5839_1", "heat", 8.5, REFERENCE, heat_class="other")
        self.assertEqual((heat["radius_m"], heat["max_ceiling_height_m"], heat["height_ok"]), (5.3, 7.5, False))
        self.assertTrue(domain.coverage_rule("bs5839_1", "heat", 8.5, REFERENCE, heat_class="A1")["height_ok"])

    def test_a_combination_the_research_did_not_obtain_is_not_borrowed(self):
        self.assertIsNone(domain.coverage_rule("nfpa72", "heat", 3.0, REFERENCE))

    def test_the_listing_of_the_detector_replaces_the_reference(self):
        rule = domain.coverage_rule("nfpa72", "heat", 3.0, REFERENCE, override={"radius_m": 6.0, "area_m2": 50.0})
        self.assertEqual((rule["radius_m"], rule["area_m2"], rule["source"]), (6.0, 50.0, "override"))


class GridTest(unittest.TestCase):
    def test_the_grid_covers_every_point_of_the_room(self):
        for length, width, radius, area in ((24, 12, 7.5, None), (6, 5, 7.5, None), (5, 4, 5.3, None), (24, 12, 6.37, 82.81), (50, 30, 7.5, None)):
            grid = domain.room_grid(length, width, radius, area)
            with self.subTest(room=(length, width)):
                self.assertLessEqual(grid["max_distance_m"], radius + 1e-9)
                self.assertEqual(len(grid["positions"]), grid["count"])
                self.assertLessEqual(domain.max_distance_to_detector(grid["positions"], length, width, 0.5), radius + 1e-9)

    def test_it_matches_the_original_engine(self):
        """Values of the EPC-291 engine for the same rooms (BS 5839-1)."""
        self.assertEqual([domain.room_grid(*r)["count"] for r in ((24, 12, 7.5), (6, 5, 7.5), (5, 4, 5.3), (8, 6, 5.3))], [3, 1, 1, 1])
        self.assertEqual(domain.room_grid(24, 12, 7.5)["max_distance_m"], 7.2111)

    def test_the_area_limit_adds_detectors(self):
        grid = domain.room_grid(24, 12, 6.37, 20.0)
        self.assertLessEqual(grid["cell_area_m2"], 20.0)
        self.assertGreaterEqual(grid["count"], 15)  # 288 m2 in cells of at most 20 m2

    def test_a_room_that_no_grid_covers_is_refused(self):
        with self.assertRaises(SelectionError):
            domain.room_grid(10000, 10000, 1.0)


class SelectionTest(unittest.TestCase):
    def test_smoke_by_default_heat_by_environment_and_the_designer_prevails(self):
        self.assertEqual(domain.choose_detector(space(), RULES_DATA)["detector"], "smoke")
        self.assertEqual(domain.choose_detector(space(environment=["cooking"]), RULES_DATA), dict(detector="heat", reason="environment", tags=["cooking"]))
        self.assertEqual(domain.choose_detector(space(environment=["cooking"], detector="smoke"), RULES_DATA)["reason"], "designer")

    def test_special_spaces_are_not_designed(self):
        for changes in ({"ceiling_type": "beamed"}, {"environment": ["hazardous_area"]}, {"environment": ["corrosive"]}):
            with self.subTest(changes=changes):
                self.assertEqual(domain.design_space(space(**changes), "bs5839_1", REFERENCE, RULES_DATA)["excluded"], "special_space")

    def test_a_space_without_coverage_data_is_reported_not_borrowed(self):
        found = domain.design_space(space(environment=["cooking"]), "nfpa72", REFERENCE, RULES_DATA)
        self.assertEqual((found["excluded"], found["tags"]), ("no_coverage", ["heat"]))

    def test_the_rule_is_data_pending_review(self):
        self.assertEqual(RULES_DATA["status"], "pending review")


class ScheduleTest(unittest.TestCase):
    def setUp(self):
        self.rooms = [domain.design_space(space(), "bs5839_1", REFERENCE, RULES_DATA),
                      domain.design_space(space(id="L01/S02", space="S02", length_m=5.0, width_m=4.0, zone="Z2", environment=["steam"]), "bs5839_1", REFERENCE, RULES_DATA)]

    def test_devices_have_tags_by_floor_and_type(self):
        tags = [d["tag"] for d in domain.devices(self.rooms)]
        self.assertEqual(tags, ["L01-S001", "L01-S002", "L01-S003", "L01-H001"])

    def test_zones_and_totals(self):
        found = domain.devices(self.rooms)
        self.assertEqual(domain.zone_areas(self.rooms), {"Z1": 288.0, "Z2": 20.0})
        self.assertEqual(domain.zone_check(domain.zone_areas(self.rooms), 100)["ok"], False)
        self.assertEqual(domain.zone_schedule(found)[1], {"zone": "Z2", "devices": 1, "spaces": ["L01/S02"]})
        totals = domain.totals(self.rooms)
        self.assertEqual((totals["by_type"], totals["detectors"]), ({"smoke": 3, "heat": 1}, 4))
        self.assertEqual([b["quantity"] for b in domain.bill_of_quantities(totals["by_type"])], [1, 3])


class ModuleTest(unittest.TestCase):
    def test_the_published_names_match_the_manifest(self):
        module = DetectorLayoutModule()
        criteria = {"zones_max_area_m2": 2000}
        requirements = {"design.standard": "bs5839_1", "design.criteria": criteria, "spaces.list": [space()]}
        results = module.compute(module.parse({}), requirements)
        self.assertEqual({o.name for o in module.outputs(None, results)},
                         {"detectors.layout", "detectors.schedule", "detectors.totals", "detectors.boq", "zones.schedule", "zones.check"})
        self.assertEqual(module.blockers(None, results), [])

    def test_an_excluded_space_and_an_oversized_zone_are_open_matters(self):
        module = DetectorLayoutModule()
        requirements = {"design.standard": "bs5839_1", "design.criteria": {"zones_max_area_m2": 100},
                        "spaces.list": [space(), space(id="L01/S02", ceiling_type="sloped")]}
        blockers = module.blockers(None, module.compute(module.parse({}), requirements))
        self.assertEqual(len(blockers), 2)


if __name__ == "__main__":
    unittest.main()
