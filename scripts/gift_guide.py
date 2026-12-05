"""A seasonal selection, with all claims and dates drawn from the catalogue."""
from html import escape
import json


def guide(groups, products, sources, reviewed, pending, base):
    cards = []
    items = []
    seen = set()
    for title, ids in groups.items():
        if not title.strip() or not isinstance(ids, list) or not ids:
            raise ValueError('Empty gift group')
        row = []
        for key in ids:
            if key in seen or key not in products:
                raise ValueError('Duplicate or unknown gift '+key)
            seen.add(key)
            p = products[key]
            name = escape(p['name'])
            src = sources[p['sources'][0]]
            warning = '<p class="notice">Source wording needs review.</p>' if set(p['sources']) & set(pending) else ''
            items.append({'@type':'ListItem', 'position':len(items)+1, 'name':p['name'], 'url':base+key+'/'})
            row.append(f'''<article class="gift" data-id="{key}">
<small>{escape(p['brand'])}</small>
<h3><a href="../{key}/">{name}</a></h3>
<p><strong>{escape(p['claim'])}</strong></p>
<p>{escape(p['summary'])}</p>{warning}
<p class="date">Reviewed {escape(p.get('reviewed_at', reviewed))} · <a href="{escape(src['url'])}">{escape(src['name'])}</a></p>
<label hidden><input type="checkbox" aria-label="Add {name} to my list"> <span>Add to my list</span></label>
</article>''')
        cards.append(f'<section class="gift-group"><h2>{escape(title)}</h2><div class="gift-grid">{"".join(row)}</div></section>')
    if not items:
        raise ValueError('Empty gift guide')
    schema = {'@context':'https://schema.org','@type':'ItemList','name':'Canadian gift ideas',
              'itemListElement':items}
    structured = json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
    return f'''<script type="application/ld+json">{structured}</script>
<div id="gifts">
<div class="gift-tools" hidden>
<h2>My gift list</h2>
<p>Choose items below. Copy the link to share your picks or print a shopping list. Your choices stay in the address and anyone with the link can see them.</p>
<p id="gift-count" role="status"></p>
<div class="gift-actions">
<button id="gift-only" aria-pressed="false">Show my picks only</button>
<button id="gift-copy">Copy list link</button>
<button id="gift-print">Print my list</button>
<button id="gift-clear">Clear list</button>
</div>
<label id="gift-url" hidden>Copy this link<input readonly></label>
<p id="gift-feedback" role="status"></p>
</div>
<p>Check the exact package before buying. Each product name opens the evidence on materials, processing and ownership. These examples have Canadian connections of different kinds. Prices and stock can change.</p>
{''.join(cards)}
<p><a href="../../#finder">Search all product records</a> · <a href="../label-guide/">What do Canadian origin labels mean?</a></p>
</div>'''
