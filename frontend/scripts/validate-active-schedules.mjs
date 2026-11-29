import assert from 'node:assert/strict';
import { loadActiveSchedules } from '../src/utils/activeSchedules.js';
import { mockSchedules } from '../src/data/mockSchedules.js';

const originalFetch = globalThis.fetch;
const before = JSON.stringify(mockSchedules);
let active = mockSchedules.map(({ id }) => ({ id, status: 'active' }));
let calls = 0;
try {
  globalThis.fetch = async (url, options) => {
    assert.equal(url, '/api/swimmers?status=active');
    assert.equal(options.cache, 'no-store');
    calls++;
    return { ok: true, json: async () => active };
  };
  assert.deepEqual(await loadActiveSchedules(mockSchedules), mockSchedules);
  active = active.slice(1);
  assert.deepEqual(await loadActiveSchedules(mockSchedules), mockSchedules.slice(1));
  assert.equal(calls, 2, 'Status must be refreshed for each submission');
  active = [];
  assert.deepEqual(await loadActiveSchedules(mockSchedules), []);
  for (const invalid of [null, [{ id: 'missing', status: 'active' }],
    [{ id: mockSchedules[0].id, status: 'historical' }], [null]]) {
    active = invalid;
    await assert.rejects(loadActiveSchedules(mockSchedules), /Unable to load active swimmers/);
  }
  globalThis.fetch = async () => ({ ok: false });
  await assert.rejects(loadActiveSchedules(mockSchedules), /Unable to load active swimmers/);
  globalThis.fetch = async () => { throw new TypeError('Network unavailable'); };
  await assert.rejects(loadActiveSchedules(mockSchedules), /Unable to load active swimmers/);
  assert.equal(JSON.stringify(mockSchedules), before);
  console.log('Active schedule checks passed: fresh status, filtering, empty roster, failures, and unchanged mock data.');
} finally {
  globalThis.fetch = originalFetch;
}
