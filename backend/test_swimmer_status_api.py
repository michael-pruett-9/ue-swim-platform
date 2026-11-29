"""Status-only writes and scheduling integration in disposable databases."""
import unittest

from database import TABLES, connect_database
import test_scheduling_api
import test_active_scheduling_api


class SwimmerStatusApiTests(unittest.IsolatedAsyncioTestCase):
    setUp = test_scheduling_api.SchedulingApiTests.setUp
    request = test_scheduling_api.SchedulingApiTests.request
    payloads = test_active_scheduling_api.ActiveSchedulingApiTests.payloads

    async def update(self, status, swimmer_id='mock-001'):
        return await self.request(f'/api/swimmers/{swimmer_id}/status', {'status': status}, method='PATCH')

    def snapshot(self):
        with connect_database(self.database_path) as db:
            return {table: [dict(row) for row in db.execute(f'SELECT * FROM {table} ORDER BY id')]
                    for table in TABLES}

    async def test_archive_restore_persist_and_preserve_all_records(self):
        original = self.snapshot()
        for status in ('historical', 'active'):
            code, swimmer = await self.update(status)
            self.assertEqual(code, 200)
            self.assertEqual(swimmer, {'id': 'mock-001', 'name': 'Mock Swimmer Alpha', 'status': status})
            code, roster = await self.request('/api/swimmers')
            self.assertEqual(code, 200)
            self.assertEqual(roster[0], swimmer)
            expected = self.snapshot()
            self.assertEqual(expected['swimmers'][0]['status'], status)
            expected['swimmers'][0]['status'] = 'active'
            self.assertEqual(expected, original)

    async def test_unknown_id_returns_404_without_creating_swimmer(self):
        before = self.snapshot()
        for swimmer_id in ('missing', "mock-001' OR '1'='1"):
            code, body = await self.update('historical', swimmer_id)
            self.assertEqual(code, 404)
            self.assertEqual(body['detail'], 'Swimmer not found.')
        self.assertEqual(self.snapshot(), before)

    async def test_invalid_status_rejected_without_changes(self):
        before = self.snapshot()
        for status in ('archived', 'ACTIVE', '', None, 1):
            self.assertEqual((await self.update(status))[0], 422)
        self.assertEqual((await self.request('/api/swimmers/mock-001/status', {}, method='PATCH'))[0], 422)
        self.assertEqual(self.snapshot(), before)

    async def test_archive_restore_changes_existing_scheduling(self):
        for status, count in [('active', 2), ('historical', 1), ('active', 2)]:
            self.assertEqual((await self.update(status))[0], 200)
            for path, payload in self.payloads():
                with self.subTest(status=status, path=path):
                    code, result = await self.request(path, payload)
                    self.assertEqual(code, 200)
                    rows = [result] if isinstance(result, dict) else result
                    self.assertEqual(max(row['conflict_count'] for row in rows), count)
                    if status == 'historical':
                        self.assertTrue(all(swimmer['id'] != 'mock-001'
                                            for row in rows for swimmer in row['conflicting_swimmers']))

    async def test_unavailable_database_returns_503(self):
        self.database_path = self.database_path / 'missing.sqlite3'
        code, body = await self.update('historical')
        self.assertEqual(code, 503)
        self.assertIn('Unable to update', body['detail'])


if __name__ == '__main__':
    unittest.main()
