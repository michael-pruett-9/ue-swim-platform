// Refresh status for every submission; schedules remain in the existing mock data.
export async function loadActiveSchedules(schedules, signal) {
  try {
    const response = await fetch('/api/swimmers?status=active', { signal, cache: 'no-store' });
    if (!response.ok) throw new Error('Status request failed');
    const swimmers = await response.json();
    if (!Array.isArray(swimmers) || swimmers.some((swimmer) =>
      !swimmer || typeof swimmer.id !== 'string' || swimmer.status !== 'active')) {
      throw new Error('Invalid status response');
    }
    const activeIds = new Set(swimmers.map((swimmer) => swimmer.id));
    const scheduleIds = new Set(schedules.map((swimmer) => swimmer.id));
    if (activeIds.size !== swimmers.length || swimmers.some((swimmer) => !scheduleIds.has(swimmer.id))) {
      throw new Error('Active roster does not match available schedules');
    }
    return schedules.filter((swimmer) => activeIds.has(swimmer.id));
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('Unable to load active swimmers and their prototype schedules. Check the backend/database and try again.');
  }
}
