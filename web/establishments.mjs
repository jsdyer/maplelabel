export function matches(record, query) {
  const value = query.trim().toLocaleLowerCase('en-CA');
  return [record.number, record.licensee, record.operator, record.city, record.province, record.address]
    .some(field => String(field || '').toLocaleLowerCase('en-CA').includes(value));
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
    function render() {
      const hits = data.records.filter(record => matches(record, input.value));
      status.textContent = `${hits.length} matching establishment records. Showing up to 40.`;
      results.replaceChildren();
      for (const record of hits.slice(0, 40)) {
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.href = `./${encodeURIComponent(record.slug)}/`;
        link.textContent = `${record.number} · ${record.operator || record.licensee}`;
        const place = document.createElement('span');
        place.textContent = ` — ${[record.city, record.province].filter(Boolean).join(', ')}`;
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
