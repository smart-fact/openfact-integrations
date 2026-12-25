import json
from pathlib import Path
import unittest
from arrivals import arrivals
from replay import replay

ROOT = Path(__file__).with_name('examples')


class ConnectedTest(unittest.TestCase):
    def setUp(self):
        self.rows = (ROOT / 'factory.jsonl').read_text().splitlines()

    def test_exports_agree(self):
        result = replay(self.rows)
        self.assertEqual((result['events'], result['status'], result['rejected']), (15, 'REVIEW', 2))
        with (ROOT / 'connected.csv').open() as stream:
            self.assertEqual(result['arrivals'], list(arrivals(stream)))

    def test_inconsistent_records(self):
        for i, changes in [(0, {'packet':'D1 1 NONE'}), (1, {'parts':16}), (3, {'type':'station.arrival'}),
                           (6, {'stage':3}), (11, {'status':'REVIEW'}), (13, {'box_job':'JOB-14284'})]:
            rows = self.rows.copy()
            rows[i] = json.dumps({**json.loads(rows[i]), **changes})
            with self.assertRaises(ValueError):
                replay(rows)

    def test_missing_event(self):
        with self.assertRaises(ValueError):
            replay(self.rows[:3] + self.rows[4:])
