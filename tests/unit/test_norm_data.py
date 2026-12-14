"""The data ported from EPC-291: every table is extracted, in English, pending review and read through NormTables."""
import unittest

from fireprotectionharness.core.errors import KnowledgeError
from fireprotectionharness.knowledge.norm import STANDARDS_ROOT, USED, NormTables
from fireprotectionharness.knowledge.standards import Standards


class NormDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.library = Standards(STANDARDS_ROOT)
        cls.norm = NormTables.load()

    def test_every_standard_used_exists_and_is_pending_review(self):
        for name in USED:
            with self.subTest(standard=name):
                self.assertIn(name, self.library.names())
                self.assertEqual(self.library.info(name)["status"], "pending review")

    def test_every_table_is_pending_review_and_says_what_is_missing(self):
        for name in USED:
            for table in self.library.tables(name):
                with self.subTest(table=table["id"]):
                    self.assertEqual(table["status"], "pending review")
                    self.assertTrue(table["notes"])
                    self.assertTrue(table["keywords"])

    def test_the_values_are_those_of_the_research(self):
        self.assertEqual(self.norm.mapping("nfpa72-smoke-coverage", "smoke"), {"spacing_m": 9.1, "max_distance_factor": 0.7})
        self.assertEqual(self.norm.mapping("bs5839-smoke-coverage", "smoke"), {"radius_m": 7.5})
        self.assertEqual(self.norm.mapping("bs5839-heat-coverage", "heat"), {"radius_m": 5.3})
        heights = {r["class"]: r["value"] for r in self.norm.rows("bs5839-heat-coverage", "max_ceiling_height_m")}
        self.assertEqual(heights, {"A1": 9.0, "other": 7.5})
        self.assertEqual(self.norm.mapping("nfpa72-power-durations", "durations")["standby_h"], 24.0)
        self.assertEqual(self.norm.mapping("bs5839-manual-call-points", "points")["max_travel_m"], 45.0)

    def test_unknown_tables_and_grids_are_refused(self):
        with self.assertRaises(KnowledgeError):
            self.norm.table("nothing")
        with self.assertRaises(KnowledgeError):
            self.norm.grid("nfpa72-smoke-coverage", "nothing")

    def test_a_source_names_the_clause_and_the_status(self):
        source = self.norm.source("bs5839-smoke-coverage")
        self.assertEqual(source["status"], "pending review")
        self.assertTrue(source["clause"])

    def test_the_tables_can_be_found_by_words(self):
        found = {table["id"] for _, table in self.library.search(["smoke", "coverage"])}
        self.assertEqual(found, {"nfpa72-smoke-coverage", "bs5839-smoke-coverage"})


if __name__ == "__main__":
    unittest.main()
