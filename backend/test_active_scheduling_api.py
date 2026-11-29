"""Status filtering through real API calls against isolated seeded databases."""
import unittest

from database import connect_database, get_all_swimmers
from conflict_detection import find_conflicts
from practice_ranking import recommend_practice_windows, rank_practice_windows
import test_scheduling_api


class ActiveSchedulingApiTests(unittest.IsolatedAsyncioTestCase):
    setUp = test_scheduling_api.SchedulingApiTests.setUp
    request = test_scheduling_api.SchedulingApiTests.request

    def payloads(self):
        swimmers = [
            {'id': f'mock-{index:03d}', 'name': name, 'classes': [
                {'day': 'Monday', 'startTime': '09:00', 'endTime': '10:00'},
            ]}
            for index, name in [(1, 'Mock Swimmer Alpha'), (2, 'Mock Swimmer Beta')]
        ]
        base = {'swimmers': swimmers, 'day': 'Monday', 'transitionMinutes': 15}
        return [
            ('/api/conflicts', dict(base, practiceStartTime='09:00', practiceEndTime='09:30')),
            ('/api/recommend-practice-windows', dict(base, earliestStartTime='09:00', latestEndTime='11:00', practiceDurationMinutes=30)),
            ('/api/rank-practice-windows', dict(base, candidateWindows=[
                {'startTime': '09:00', 'endTime': '09:30'}, {'startTime': '10:15', 'endTime': '10:45'}])),
        ]

    async def test_all_active_matches_existing_algorithms(self):
        for path, payload in self.payloads():
            with self.subTest(path=path):
                swimmers = payload['swimmers']
                if path == '/api/conflicts':
                    expected = find_conflicts(swimmers, 'Monday', '09:00', '09:30', 15)
                elif path == '/api/recommend-practice-windows':
                    expected = recommend_practice_windows(swimmers, 'Monday', '09:00', '11:00', 30, 15)
                else:
                    expected = rank_practice_windows(swimmers, 'Monday', payload['candidateWindows'], 15)
                self.assertEqual(await self.request(path, payload), (200, expected))

    async def test_status_change_excludes_same_swimmer_from_all_scheduling(self):
        for path, payload in self.payloads():
            status, result = await self.request(path, payload)
            self.assertEqual(status, 200)
            rows = [result] if isinstance(result, dict) else result
            self.assertEqual(max(row['conflict_count'] for row in rows), 2)
        with connect_database(self.database_path) as db:
            db.execute("UPDATE swimmers SET status='historical' WHERE id='mock-001'")
        for path, payload in self.payloads():
            with self.subTest(path=path):
                status, result = await self.request(path, payload)
                self.assertEqual(status, 200)
                rows = [result] if isinstance(result, dict) else result
                self.assertEqual(max(row['conflict_count'] for row in rows), 1)
                for row in rows:
                    self.assertNotIn('mock-001', [s['id'] for s in row['conflicting_swimmers']])
                    if row['conflict_count']:
                        self.assertEqual(row['conflicting_swimmers'], [payload['swimmers'][1]])
        # Status filtering never removes the historical roster record.
        self.assertEqual(len(get_all_swimmers(self.database_path)), 20)
        self.assertEqual(get_all_swimmers(self.database_path, status='historical')[0]['id'], 'mock-001')

    async def test_no_active_swimmers_has_no_conflicts(self):
        with connect_database(self.database_path) as db:
            db.execute("UPDATE swimmers SET status='historical'")
        for path, payload in self.payloads():
            status, result = await self.request(path, payload)
            self.assertEqual(status, 200)
            for row in ([result] if isinstance(result, dict) else result):
                self.assertEqual(row['conflict_count'], 0)
                self.assertEqual(row['conflicting_swimmers'], [])

    async def test_database_unavailable_stops_scheduling(self):
        self.database_path = self.database_path.with_name('missing.sqlite3')
        for path, payload in self.payloads():
            status, result = await self.request(path, payload)
            self.assertEqual(status, 503)
            self.assertIn('Unable to verify active swimmers', result['detail'])
        self.assertFalse(self.database_path.exists())


if __name__ == '__main__':
    unittest.main()
