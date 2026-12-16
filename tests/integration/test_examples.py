"""Invented example projects: what the harness can do for each is stated here (rule 19)."""
import shutil
import tempfile
import unittest
from pathlib import Path

from fireprotectionharness.core.pipeline import Pipeline
from fireprotectionharness.core.project import Project
from fireprotectionharness.core.registry import Registry
from fireprotectionharness.core.simulation import simulate
from tests.support import EXAMPLES, MODULES

EXPECTED = {"office-building": set(MODULES) | {"sprinkler-hydraulics", "fire-pump", "extinguishers", "clean-agent", "standpipe", "water-supply", "acceptance-tests", "itm-plan", "technical-specification"}, "warehouse-nfpa72": set(MODULES)}  # example: modules calculated


def copy_example(name, directory):
    target = Path(directory) / name
    shutil.copytree(EXAMPLES / name, target, ignore=shutil.ignore_patterns(".fireprotectionharness", "simulations"))
    return target


def run(name, language, directory):
    pipeline = Pipeline(Project.load(copy_example(name, directory)), Registry.discover(), draw_figures=False, report_language=language)
    return pipeline, pipeline.run()


class ExampleTest(unittest.TestCase):
    def test_every_example_is_listed(self):
        self.assertEqual({p.name for p in EXAMPLES.iterdir() if p.is_dir()}, set(EXPECTED))

    def test_every_example_runs_the_whole_pipeline_in_both_languages(self):
        for name, modules in EXPECTED.items():
            for language in ("es", "en"):
                with self.subTest(example=name, language=language), tempfile.TemporaryDirectory() as temp:
                    _, reports = run(name, language, temp)
                    self.assertEqual({r.module_id for r in reports}, modules)

    def test_an_example_with_invented_data_is_marked_in_its_report(self):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, _ = run("office-building", "en", temp)
            self.assertIn("invented", (pipeline.build / "design-basis" / "report.md").read_text(encoding="utf-8").lower())

    def test_both_languages_publish_the_same_numbers(self):
        with tempfile.TemporaryDirectory() as temp:
            _, es = run("office-building", "es", temp + "/es")
            _, en = run("office-building", "en", temp + "/en")
            values = lambda reports: {o.name: o.value for r in reports for o in r.envelope.outputs if o.name.startswith(("battery.", "detectors.totals", "audibility.worst"))}  # noqa: E731
            self.assertEqual(values(es), values(en))
            self.assertEqual(values(es)["battery.capacity_ah"], 11.625)

    def test_the_chain_gives_the_numbers_of_the_original_engine(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("office-building", "es", temp)
            values = {o.name: o.value for r in reports for o in r.envelope.outputs}
            self.assertEqual(values["detectors.totals"]["by_type"], {"smoke": 7, "heat": 2})
            self.assertEqual(values["audibility.worst_margin_db"], 9.895)
            self.assertEqual([c["drop_v"] for c in values["notification.circuits"]], [1.68, 3.78])

    def test_no_report_shows_an_unfilled_word_or_a_raw_structure(self):
        for name in EXPECTED:
            for language in ("es", "en"):
                with self.subTest(example=name, language=language), tempfile.TemporaryDirectory() as temp:
                    pipeline, reports = run(name, language, temp)
                    for r in reports:
                        text = (pipeline.build / r.module_id / "report.md").read_text(encoding="utf-8")
                        self.assertNotIn("@@", text, r.module_id)
                        self.assertNotIn("{'", text, r.module_id)

    def test_the_warehouse_under_nfpa_72_is_sound_except_for_what_is_synthetic(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("warehouse-nfpa72", "es", temp)
            for r in reports:
                self.assertEqual([b for b in r.blockers if "inventados" not in b], [], r.module_id)

    def test_the_space_that_needs_a_designer_keeps_the_documents_in_draft(self):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, reports = run("office-building", "es", temp)
            blockers = {r.module_id: r.blockers for r in reports}
            self.assertTrue(any("L01/S04" in b for b in blockers["detector-layout"]))

    def test_a_simulation_gets_the_next_global_number_with_both_languages(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Project.load(copy_example("office-building", temp))
            done = simulate(project, Registry.discover(), draw_figures=False, root=Path(temp) / "simulations")
            self.assertEqual(done.directory.name, "sim-001")
            self.assertTrue((done.directory / "es" / "LEEME.md").is_file())
            self.assertTrue((done.directory / "en" / "README.md").is_file())


if __name__ == "__main__":
    unittest.main()
