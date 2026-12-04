"""Build a linked, script-optional quiz from reviewed product comparisons."""
from html import escape as e
from urllib.parse import urlencode
import re

SHAPES = {
    'carton': '<path d="M39 7h66v12l16 21v106H23V40l16-21z"/><path d="M39 19h66M23 40h98M95 40v106M95 40l10-21" fill="none"/>',
    'jar': '<rect x="20" y="35" width="104" height="111" rx="16"/><rect x="19" y="23" width="106" height="20" rx="4"/>',
    'bottle': '<path d="M54 9h36v26q0 12 13 20t13 23v57q0 11-11 11H39q-11 0-11-11V78q0-15 13-23t13-20z"/><rect x="52" y="5" width="40" height="18" rx="3"/>',
    'bag': '<path d="M22 12h100l-6 18v95l6 21H22l6-21V30z"/><path d="M28 30h88M28 125h88" fill="none"/>',
    'box': '<path d="M17 47l25-22h85v100l-25 21H17z"/><path d="M17 47h85l25-22M102 47v99" fill="none"/>',
}


def drawing(shape, label):
    """Generic package diagrams, with no reproduced brand artwork."""
    x = 59 if shape in ('carton', 'box') else 72
    return f'''<svg viewBox="0 0 144 154" aria-hidden="true">
    <g fill="var(--tint)" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round">{SHAPES[shape]}</g>
    <rect x="{x-34}" y="71" width="68" height="43" rx="3" fill="currentColor"/>
    <text x="{x}" y="99" fill="white" font-size="{min(18,100/len(label)):.1f}" font-weight="700" text-anchor="middle">{e(label)}</text></svg>'''


def quiz(questions, products, sources, reviewed):
    seen = set()
    tabs, rounds = [], []
    for n, q in enumerate(questions, 1):
        key = q['id']
        choices = q['choices']
        answer = q['answer']
        pair = q['pair']
        if (not re.fullmatch('[a-z0-9-]+',key) or key in seen or len(pair)!=2 or
            pair[0][0]==pair[1][0] or len(set(choices))!=len(choices) or
            len(choices)<2 or not 0<=answer<len(choices)):
            raise ValueError('Invalid label question '+key)
        seen.add(key)
        tabs.append(f'<a href="#{key}">{e(q["label"])}</a>')
        packs, paths, refs = [], [], []
        for product, label, shape, origin, process in pair:
            p = products[product]
            href = '../'+product+'/'
            packs.append(f'<div>{drawing(shape,label)}<strong>{e(p["brand"])}</strong><small>{e(p["name"])}</small></div>')
            paths.append(f'<div><strong>{e(label)}</strong><span>{e(origin)}</span><span>{e(process)}</span></div>')
            citations = ' · '.join(f'<a href="{e(sources[k]["url"])}">{e(sources[k]["name"])}</a>' for k in p['sources'])
            refs.append(f'<li><a href="{href}">{e(p["name"])} record</a> · reviewed {e(p.get("reviewed_at",reviewed))}<br>{citations}</li>')
        options=''.join(f'<button type="button">{e(c)}</button>' for c in choices)
        compare=e('../../?'+urlencode(dict(product=pair[0][0],compare=pair[1][0]))+'#comparison')
        following=questions[n%len(questions)]
        rounds.append(f'''<article class="round" id="{key}" data-answer="{answer}">
<p class="number">Question {n} of {len(questions)} · {e(q['label'])}</p>
<h2 tabindex="-1">{e(q['question'])}</h2>
<div class="packs">{''.join(packs)}</div>
<div class="choices" hidden>{options}</div>
<p role="status" class="feedback"></p>
<details><summary>Reveal the evidence</summary>
<div class="paths">{''.join(paths)}</div>
<p><strong>{e(choices[answer])}.</strong> {e(q['why'])}</p>
<a href="{compare}">Compare both product records</a>
<ul class="sources">{''.join(refs)}</ul></details>
<a class="next action" href="#{following['id']}">Next · {e(following['label'])} →</a></article>''')
    return ('<div class="round-links" aria-label="Choose a question" role="group">'+''.join(tabs)+'</div>'
            '<p class="date">The packages are illustrations. Each answer links to the specific products and sources.</p>'
            +''.join(rounds))
