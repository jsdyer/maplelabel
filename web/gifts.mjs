const get = id => document.getElementById(id);
const cards = [...document.querySelectorAll('.gift')];
const selected = () => cards.filter(card => card.querySelector('input').checked);
let only = false;

function show() {
  const chosen = selected();
  if (!chosen.length) only = false;
  for (const card of cards) {
    const picked = chosen.includes(card);
    card.hidden = only && !picked;
    card.classList.toggle('picked', picked);
    card.querySelector('label span').textContent = picked ? 'On my list' : 'Add to my list';
  }
  for (const group of document.querySelectorAll('.gift-group')) {
    group.hidden = !group.querySelector('.gift:not([hidden])');
    group.classList.toggle('has-picks', Boolean(group.querySelector('.picked')));
  }
  get('gifts').classList.toggle('has-picks', chosen.length > 0);
  get('gift-count').textContent = chosen.length + ' of ' + cards.length + ' selected';
  get('gift-only').setAttribute('aria-pressed', String(only));
  get('gift-only').textContent = only ? 'Show all ideas' : 'Show my picks only';
  for (const button of document.querySelectorAll('.gift-actions button')) button.disabled = !chosen.length;
  get('gift-feedback').textContent = '';
  get('gift-url').hidden = true;
}

function restore() {
  const ids = new Set((new URLSearchParams(location.hash.slice(1)).get('list') || '').split(','));
  for (const card of cards) card.querySelector('input').checked = ids.has(card.dataset.id);
  only = selected().length > 0;
  show();
}

function save() {
  const ids = selected().map(card => card.dataset.id);
  const url = new URL(location.href);
  url.hash = ids.length ? 'list=' + ids.join(',') : '';
  history.replaceState(null, '', url);
  show();
}

for (const card of cards) {
  card.querySelector('label').hidden = false;
  card.querySelector('input').onchange = () => {
    const moveFocus = only;
    save();
    if (moveFocus) get('gift-count').focus();
  };
}
for (const group of document.querySelectorAll('.gift-group')) {
  const back = document.createElement('button');
  back.textContent = 'Back to my list ↑';
  back.onclick = () => get('gift-count').focus();
  group.append(back);
}
get('gift-count').tabIndex = -1;
get('gift-only').onclick = () => { only = !only; show(); };
get('gift-print').onclick = () => window.print();
get('gift-clear').onclick = () => {
  for (const card of cards) card.querySelector('input').checked = false;
  save();
  get('gift-count').focus();
};
get('gift-copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(location.href);
    get('gift-feedback').textContent = 'Gift list link copied.';
  } catch {
    get('gift-url').hidden = false;
    const input = get('gift-url').querySelector('input');
    input.value = location.href;
    input.focus();
    input.select();
  }
};
window.addEventListener('hashchange', restore);
window.addEventListener('pageshow', restore);
restore();
document.querySelector('.gift-tools').hidden = false;
