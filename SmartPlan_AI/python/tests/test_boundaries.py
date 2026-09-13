import unittest
from pathlib import Path
from smartplan.astar import astar_learning_path
from smartplan.catalog import Course, load_catalog
from smartplan.csp import StudyRequest, build_study_schedule
from smartplan.bayes import assess_risk

ROOT = Path(__file__).resolve().parents[1]

class BoundaryTests(unittest.TestCase):
    def test_recognized_course_stops_prerequisite_expansion(self):
        catalog = load_catalog(ROOT / 'data/courses.csv')
        result = astar_learning_path(catalog, {'ML301'}, 'CV401')
        self.assertEqual(result.ordered_courses, ('CV401',))
        self.assertEqual(result.required_courses, ('CV401',))

    def test_astar_matches_breadth_first_search(self):
        from collections import deque
        c = load_catalog(ROOT / 'data/courses.csv')
        for completed, target in [({'PRG101','MAT101','STA101'},'CAP401'), ({'ML301'},'CV401'), (set(),'AI201')]:
            queue=deque([(frozenset(completed),0)])
            seen={frozenset(completed)}
            while queue:
                state,cost=queue.popleft()
                if target in state:
                    self.assertEqual(astar_learning_path(c,completed,target).total_cost,cost)
                    break
                for code, course in c.items():
                    if code not in state and set(course.prerequisites)<=state:
                        child=state|{code}
                        if child not in seen:
                            seen.add(child);queue.append((child,cost+1))
            else:
                self.fail('Breadth-first search found no path')

    def test_unknown_target_is_rejected(self):
        with self.assertRaises(ValueError):
            astar_learning_path({}, set(), 'UNKNOWN')

    def test_prerequisite_cycle_is_rejected(self):
        c={'A':Course('A','A',3,1,1,('B',)), 'B':Course('B','B',3,1,1,('A',))}
        with self.assertRaises(ValueError):
            astar_learning_path(c,set(),'A')

    def test_empty_schedule(self):
        self.assertEqual(build_study_schedule([],[]).items,())

    def test_daily_capacity_is_checked(self):
        with self.assertRaises(ValueError):
            build_study_schedule([StudyRequest('A',2),StudyRequest('B',2),StudyRequest('C',1)],['T2@07:30','T2@09:30','T2@14:00','T3@07:30','T3@09:30'])

    def test_same_course_needs_distinct_days(self):
        with self.assertRaises(ValueError):
            build_study_schedule([StudyRequest('A',2)],['T2@07:30','T2@19:00'])

    def test_bayes_matches_cpt_enumeration(self):
        r=assess_risk(attendance_rate=.78,sleep_hours=6,missed_assignments=2,credits=21)
        self.assertAlmostEqual(r.probability,.82*.93+.18*.82)
        self.assertAlmostEqual(r.contributions['missed_high'],.9102-(.82*.70+.18*.45))

    def test_bayes_threshold_boundary(self):
        r=assess_risk(attendance_rate=.8,sleep_hours=6.5,missed_assignments=1,credits=19)
        self.assertAlmostEqual(r.probability,.068)
        self.assertFalse(any(r.evidence.values()))

if __name__ == '__main__':
    unittest.main()
