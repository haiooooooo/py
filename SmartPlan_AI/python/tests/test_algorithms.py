from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from smartplan.astar import astar_learning_path
from smartplan.bayes import assess_risk
from smartplan.catalog import Course, load_catalog
from smartplan.csp import StudyRequest, build_study_schedule
from smartplan.ml import generate_student_history, train_and_export


ROOT = Path(__file__).resolve().parents[1]


class AStarTests(unittest.TestCase):
    def test_path_respects_all_prerequisites(self) -> None:
        catalog = load_catalog(ROOT / "data" / "courses.csv")
        completed = {"PRG101", "MAT101", "STA101"}
        plan = astar_learning_path(catalog, completed, "CAP401")
        state = set(completed)
        for code in plan.ordered_courses:
            self.assertTrue(set(catalog[code].prerequisites).issubset(state))
            state.add(code)
        self.assertIn("CAP401", state)
        self.assertEqual(plan.total_cost, len(plan.ordered_courses))

    def test_completed_target_needs_no_action(self) -> None:
        catalog = {"A": Course("A", "A", 3, 1, 1)}
        self.assertEqual(astar_learning_path(catalog, {"A"}, "A").ordered_courses, ())


class BayesTests(unittest.TestCase):
    def test_high_risk_profile_scores_above_stable_profile(self) -> None:
        high = assess_risk(attendance_rate=0.62, sleep_hours=5.1, missed_assignments=4, credits=23)
        low = assess_risk(attendance_rate=0.96, sleep_hours=7.4, missed_assignments=0, credits=16)
        self.assertGreater(high.probability, low.probability)
        self.assertEqual(high.level, "Cao")
        self.assertEqual(low.level, "Thấp")


class CSPTests(unittest.TestCase):
    def test_schedule_has_no_collision_and_spreads_courses(self) -> None:
        result = build_study_schedule(
            [StudyRequest("AI201", 2, 5), StudyRequest("STA101", 2, 3)],
            ["T2@07:30", "T2@19:00", "T3@07:30", "T3@19:00", "T4@07:30", "T4@19:00"],
            preferred_period="evening",
        )
        slots = {(item.day, item.time) for item in result.items}
        self.assertEqual(len(slots), len(result.items))
        for code in {item.course_code for item in result.items}:
            days = [item.day for item in result.items if item.course_code == code]
            self.assertEqual(len(days), len(set(days)))


class MLTests(unittest.TestCase):
    def test_training_is_reproducible_and_exports_browser_model(self) -> None:
        data = generate_student_history(rows=500, seed=7)
        with tempfile.TemporaryDirectory() as directory:
            output = train_and_export(data, directory, random_state=7)
            self.assertGreater(output.metrics["Logistic Regression"]["roc_auc"], 0.70)
            browser = json.loads((Path(directory) / "browser_model.json").read_text())
            self.assertEqual(len(browser["features"]), len(browser["coefficient"]))


if __name__ == "__main__":
    unittest.main()
