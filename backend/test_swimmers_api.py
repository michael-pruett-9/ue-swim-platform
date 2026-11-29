"""Real SQLite reads through ASGI, with no persistent development database access."""
import json
from pathlib import Path
import tempfile
import unittest

from database import connect_database, get_all_swimmers
from main import app, get_database_path
from seed_database import seed_database


class SwimmersApiTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'roster.sqlite3'
        seed_database(self.path)
        app.dependency_overrides[get_database_path] = lambda: self.path
        self.addCleanup(app.dependency_overrides.pop, get_database_path)

    async def request(self, query=''):
        messages = []

        async def receive():
            return {'type': 'http.request', 'body': b'', 'more_body': False}

        async def send(message):
            messages.append(message)

        await app({
            'type': 'http', 'asgi': {'version': '3.0'}, 'http_version': '1.1',
            'method': 'GET', 'scheme': 'http', 'path': '/api/swimmers',
            'raw_path': b'/api/swimmers', 'query_string': query.encode(),
            'root_path': '', 'headers': [], 'server': ('localhost', 8000),
            'client': ('localhost', 12345),
        }, receive, send)
        status = next(m['status'] for m in messages if m['type'] == 'http.response.start')
        body = b''.join(m.get('body', b'') for m in messages if m['type'] == 'http.response.body')
        return status, json.loads(body)

    async def test_seeded_roster_fields_and_order(self):
        status, rows = await self.request()
        self.assertEqual(status, 200)
        self.assertEqual(len(rows), 20)
        self.assertEqual([r['id'] for r in rows], [f'mock-{i:03d}' for i in range(1, 21)])
        for row in rows:
            self.assertEqual(set(row), {'id', 'name', 'status'})
            self.assertTrue(row['name'].startswith('Mock Swimmer '))
            self.assertEqual(row['status'], 'active')

    async def test_status_filters_and_unfiltered_roster(self):
        with connect_database(self.path) as db:
            db.execute("UPDATE swimmers SET status='historical', name='Mock Archived Swimmer' WHERE id='mock-002'")
        before = get_all_swimmers(self.path)
        status, active = await self.request('status=active')
        self.assertEqual(status, 200)
        self.assertEqual(len(active), 19)
        self.assertTrue(all(r['status'] == 'active' for r in active))
        status, historical = await self.request('status=historical')
        self.assertEqual(status, 200)
        self.assertEqual(historical, [{'id': 'mock-002', 'name': 'Mock Archived Swimmer', 'status': 'historical'}])
        self.assertEqual(len((await self.request())[1]), 20)
        self.assertEqual(get_all_swimmers(self.path), before)

    async def test_no_historical_matches(self):
        self.assertEqual(await self.request('status=historical'), (200, []))

    async def test_invalid_status(self):
        for value in ('invalid', 'ACTIVE', '', 'null'):
            with self.subTest(value=value):
                status, body = await self.request('status=' + value)
                self.assertEqual(status, 422)
                self.assertEqual(body['detail'][0]['loc'], ['query', 'status'])

    async def test_empty_roster(self):
        from database import initialize_database
        self.path = self.path.with_name('empty.sqlite3')
        initialize_database(self.path)
        self.assertEqual(await self.request(), (200, []))

    async def test_missing_database_not_created(self):
        self.path = self.path.with_name('missing.sqlite3')
        status, body = await self.request()
        self.assertEqual(status, 503)
        self.assertIn('Initialize', body['detail'])
        self.assertFalse(self.path.exists())


if __name__ == '__main__':
    unittest.main()
