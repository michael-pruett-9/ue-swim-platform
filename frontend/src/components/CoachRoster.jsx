import { useEffect, useState } from 'react';
import { mockSchedules } from '../data/mockSchedules.js';

export default function CoachRoster({ renderSchedule }) {
  const [swimmers, setSwimmers] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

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

  const selected = swimmers.find((swimmer) => swimmer.id === selectedId);
  const schedule = selected && mockSchedules.find((swimmer) => swimmer.id === selected.id);

  return (
    <section aria-labelledby="roster-heading">
      <h2 id="roster-heading">Roster</h2>
      <p>Fictional prototype data. Swimmer identities and statuses come from the database; class schedules still use prototype data.</p>
      {loading && <p role="status">Loading swimmers...</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && (swimmers.length === 0 ? <p>No swimmers found in the database.</p> : (
        <div className="roster-layout">
          <ul className="roster-list" aria-label="Swimmers">
            {swimmers.map((swimmer) => (
              <li key={swimmer.id}>
                <button type="button" aria-pressed={selectedId === swimmer.id} onClick={() => setSelectedId(swimmer.id)}>
                  {swimmer.name}
                  <span className="roster-status">{swimmer.status === 'active' ? 'Active' : 'Historical'}</span>
                </button>
              </li>
            ))}
          </ul>
          {selected && <div className="panel" aria-live="polite">
            <p>Status: {selected.status === 'active' ? 'Active' : 'Historical'}</p>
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
