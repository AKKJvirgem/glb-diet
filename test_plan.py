import itertools
import unittest
from memory import cost, smaller
from planner import plan


def inventory(sizes):
    rows = [dict(width=w, height=h, ids=[i], bytes=cost(w, h))
            for i, (w, h) in enumerate(sizes)]
    return dict(images=rows, unique_bytes=sum(r['bytes'] for r in rows))


class PlannerTests(unittest.TestCase):
    def test_rectangles(self):
        self.assertEqual(cost(5, 3), 72)
        self.assertEqual(cost(1, 8), 60)
        self.assertEqual(cost(1, 1), 4)

    def test_locked_duplicate(self):
        data = inventory([(1024, 1024)])
        data['images'][0]['ids'].append(1)
        self.assertFalse(plan(data, 100, protect=[1])['reachable'])
        self.assertEqual(plan(data, 100, floor=256)['steps'], 2)

    def test_minimum_against_exhaustive_search(self):
        sizes = [(13, 5), (9, 9), (1, 7)]
        data = inventory(sizes)
        choices = []
        for size in sizes:
            levels = [cost(*size)]
            while size != (1, 1):
                size = smaller(*size)
                levels.append(cost(*size))
            choices.append(list(enumerate(levels)))
        options = [(sum(i for i, _ in combo), sum(n for _, n in combo))
                   for combo in itertools.product(*choices)]
        for budget in range(12, data['unique_bytes'] + 1, 7):
            result = plan(data, budget, floor=1)
            expected = min(pair for pair in options if pair[1] <= budget)
            self.assertEqual((result['steps'], result['projected_bytes']), expected)
