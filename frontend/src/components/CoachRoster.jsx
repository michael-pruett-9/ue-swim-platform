import { useEffect, useState } from 'react';
import { mockSchedules } from '../data/mockSchedules.js';

export default function CoachRoster({ renderSchedule }) {
  const [swimmers, setSwimmers] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('active');
  const [saving, setSaving] = useState(false);
  const [updateError, setUpdateError] = useState('');
  const [message, setMessage] = useState('');

  useEffect(() => {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 10000);
    let active = true;

    async function loadSwimmers() {
      try {
        const response = await fetch('/api/swimmers', { signal: controller.signal });
        if (!response.ok) throw new Error('Roster request failed');
        const data = await response.json();
        if (!Array.isArray(data) || data.some((swimmer) => !swimmer
          || typeof swimmer.id !== 'string' || typeof swimmer.name !== 'string'
          || !['active', 'historical'].includes(swimmer.status))) {
          throw new Error('Invalid roster response');
        }
        if (active) {
          setSwimmers(data);
          setSelectedId(data[0]?.id ?? null);
        }
      } catch {
        if (active) setError('Unable to load swimmers from the database. Check that the backend and database are available, then reopen Roster to retry.');
      } finally {
        clearTimeout(timeout);
        if (active) setLoading(false);
      }
    }

    loadSwimmers();
    return () => {
      active = false;
      clearTimeout(timeout);
      controller.abort();
    };
  }, []);

  const visibleSwimmers = swimmers.filter((swimmer) => filter === 'all' || swimmer.status === filter);
  const selected = visibleSwimmers.find((swimmer) => swimmer.id === selectedId) ?? visibleSwimmers[0];
  const schedule = selected && mockSchedules.find((swimmer) => swimmer.id === selected.id);

  async function changeStatus() {
    const swimmer = selected;
    const nextStatus = swimmer.status === 'active' ? 'historical' : 'active';
    const confirmation = nextStatus === 'historical'
      ? `Archive ${swimmer.name}? They will become historical. All records will be preserved, and they will no longer participate in current scheduling calculations.`
      : `Restore ${swimmer.name} to Active? All records will be preserved, and they will participate in current scheduling calculations again.`;
    if (!window.confirm(confirmation)) return;
    setSaving(true);
    setUpdateError('');
    setMessage('');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 10000);
    try {
      const response = await fetch(`/api/swimmers/${encodeURIComponent(swimmer.id)}/status`, {
        method: 'PATCH', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: nextStatus }), signal: controller.signal,
      });
      if (!response.ok) throw new Error('Status update failed');
      const updated = await response.json();
      if (updated.id !== swimmer.id || typeof updated.name !== 'string' || updated.status !== nextStatus) {
        throw new Error('Invalid status response');
      }
      setSwimmers((current) => current.map((entry) => entry.id === updated.id ? updated : entry));
      setMessage(`${updated.name} is now ${nextStatus === 'active' ? 'Active' : 'Historical'}. Records have been preserved.`);
    } catch {
      setUpdateError('Unable to confirm the status update. Reopen Roster to check the saved status before trying again.');
    } finally {
      clearTimeout(timeout);
      setSaving(false);
    }
  }

  return (
    <section aria-labelledby="roster-heading">
      <h2 id="roster-heading">Roster</h2>
      <p>Fictional prototype data. Swimmer identities and statuses come from the database; class schedules still use prototype data.</p>
      {loading && <p role="status">Loading swimmers...</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && <p>
        <label htmlFor="roster-filter">Show swimmers: </label>
        <select id="roster-filter" value={filter} disabled={saving} onChange={(event) => {
          setFilter(event.target.value);
          setSelectedId(null);
        }}>
          <option value="active">Active</option>
          <option value="historical">Historical</option>
          <option value="all">All</option>
        </select>
      </p>}
      {updateError && <p role="alert">{updateError}</p>}
      {message && <p role="status">{message}</p>}
      {!loading && !error && (visibleSwimmers.length === 0 ? <p>No swimmers match this filter.</p> : (
        <div className="roster-layout">
          <ul className="roster-list" aria-label="Swimmers">
            {visibleSwimmers.map((swimmer) => (
              <li key={swimmer.id}>
                <button type="button" disabled={saving} aria-pressed={selected?.id === swimmer.id} onClick={() => setSelectedId(swimmer.id)}>
                  {swimmer.name}
                  <span className="roster-status">{swimmer.status === 'active' ? 'Active' : 'Historical'}</span>
                </button>
              </li>
            ))}
          </ul>
          {selected && <div className="panel" aria-live="polite">
            <p>Status: {selected.status === 'active' ? 'Active' : 'Historical'}</p>
            <button type="button" disabled={saving} onClick={changeStatus}>
              {saving ? 'Saving status...' : selected.status === 'active' ? 'Archive Swimmer' : 'Restore to Active'}
            </button>
            {schedule ? renderSchedule({ ...schedule, name: selected.name }) : <>
              <h3>{selected.name}</h3>
              <p>No matching prototype class schedule is available for this swimmer.</p>
            </>}
          </div>}
        </div>
      ))}
    </section>
  );
}
