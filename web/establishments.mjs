import { normal, inspectionNumber } from './model.mjs?v=6';

export function matches(record, query) {
  const value = normal(query.trim());
  const number = inspectionNumber(query);
  if (number && normal(record.number) === normal(number)) return true;
  return [record.number, record.licensee, record.operator, record.city, record.province, record.address]
    .some(field => normal(String(field || '')).includes(value));
}

async function initialise() {
  const input = document.getElementById('est-query');
  const status = document.getElementById('est-count');
  const results = document.getElementById('est-results');
  if (!input || !status || !results) return;
  try {
    const response = await fetch(new URL('./data/establishments.json', import.meta.url));
    if (!response.ok) throw new Error('Data unavailable');
    const data = await response.json();
    const rows = [...data.records, ...(data.earlier || [])];
    const inline = results.hasAttribute('data-inline');
    const supplied = new URLSearchParams(location.hash.slice(1)).get('number');
    if (!inline && supplied && inspectionNumber(supplied)) input.value = inspectionNumber(supplied);
    function render() {
      if (inline && !input.value.trim()) {
        results.replaceChildren();
        status.textContent = 'Enter a number, including any leading zeroes, or try a company or city.';
        return;
      }
      const exact = normal(inspectionNumber(input.value) || input.value.trim());
      const hits = rows.filter(record => matches(record, input.value))
        .sort((a,b) => Number(normal(b.number) === exact) - Number(normal(a.number) === exact));
      status.textContent = hits.length === 0 ? 'No match in this snapshot. Try fewer letters or check the current CFIA list.'
        : hits.length > 40 ? `Showing the first 40 of ${hits.length} records. Type more to narrow the list.`
        : `${hits.length} matching record${hits.length === 1 ? '' : 's'}.`;
      results.replaceChildren();
      for (const record of hits.slice(0, 40)) {
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.href = new URL('./establishments/' + encodeURIComponent(record.slug) + '/', import.meta.url).href;
        link.textContent = `${record.number} · ${record.operator || record.licensee}`;
        const place = document.createElement('span');
        place.textContent = ` — ${[record.city, record.province].filter(Boolean).join(', ')}`;
        if (record.last_seen) place.textContent += ' (earlier listing only)';
        item.append(link, place);
        results.append(item);
      }
    }
    input.addEventListener('input', render);
    render();
  } catch {
    status.textContent = 'The establishment list could not be loaded. Reload the page to try again.';
  }
}
if (typeof document !== 'undefined') initialise();
