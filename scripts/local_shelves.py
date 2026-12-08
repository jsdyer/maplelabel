"""Publish a regional grocery-shelf view from the same curated product records."""
from html import escape
from urllib.parse import urlsplit
from datetime import date
from collections import defaultdict

ROOT_PATH = 'records/local-shelves/'
REGION_NAMES = {
    'British Columbia','Alberta','Saskatchewan','Manitoba','Ontario','Quebec',
    'New Brunswick','Nova Scotia','Prince Edward Island','Newfoundland and Labrador',
    'Yukon','Northwest Territories','Nunavut'
}
FOOD = {'Pantry','Condiments','Bakery','Dairy','Drinks','Fruit','Meat','Seafood','Snacks'}
HONEY = 'Honey & sweeteners'
ORDER = [HONEY, 'Sauces & seasonings', 'Baking & grains', 'Fresh & preserved foods', 'Dairy', 'Drinks', 'Snacks', 'Meat & seafood', 'Other pantry foods', 'Other local goods']
MARKS = {HONEY:'jar','Sauces & seasonings':'bottle','Baking & grains':'bag','Fresh & preserved foods':'jar','Dairy':'carton','Drinks':'bottle','Snacks':'bag','Meat & seafood':'box','Other pantry foods':'jar','Other local goods':'box'}

def e(v): return escape(str(v), quote=True)
def a(url,label,cls=''): return f'<a href="{e(url)}" class="{e(cls)}">{e(label)}</a>'

def group(row):
    if row.get('shelf_group') in ORDER:
        return row['shelf_group']
    cat = row['category']
    if cat == 'Condiments': return 'Sauces & seasonings'
    if cat == 'Bakery': return 'Baking & grains'
    if cat == 'Fruit': return 'Fresh & preserved foods'
    if cat in ('Meat','Seafood'): return 'Meat & seafood'
    if cat in ('Dairy','Drinks','Snacks'): return cat
    if cat == 'Pantry': return 'Other pantry foods'
    return 'Other local goods'

def is_honey(row):
    return group(row) == HONEY and 'honey' in row['name'].casefold()

def validate_shelves(cfg,products,sources):
    regions = cfg['regions']
    if {r['province'] for r in regions} != REGION_NAMES or len(regions)!=len(REGION_NAMES):
        raise ValueError('Local shelves require one record per Canadian province and territory')
    if len({r['slug'] for r in regions})!=len(regions) or any(r['slug'] != r['province'].lower().replace(' ','-') for r in regions):
        raise ValueError('Invalid local shelf route')
    for r in regions:
        date.fromisoformat(r['reviewed_at'])
        if not r['program'] or not r['links']: raise ValueError('Missing local directory')
        for l in r['links']:
            u=urlsplit(l['url'])
            if u.scheme!='https' or not u.hostname or u.username or not l['label']: raise ValueError('Invalid local directory link')
    for p in products.values():
        if p.get('shelf_group') and p['shelf_group'] not in ORDER:
            raise ValueError('Unknown shelf group')
        if not set(p.get('where_to_buy',[])).issubset(p['sources']):
            raise ValueError('Buying guide must be linked as a dated source on the product')

def shelf_card(p,sources,status,edition,root):
    # Generic packaging illustrations are category markers, not photographs or official marks.
    g=group(p)
    review=p.get('reviewed_at',edition)
    warning=' · source needs review' if set(p['sources']) & set(status['needs_review']) else ''
    text=p['summary']
    links=a(root+'records/'+p['id']+'/','Product origin & sources','action')
    for k in p.get('where_to_buy',[]):
        links+=' '+a(sources[k]['url'],'Buying guide ↗','buy-guide')
    return (f'<article class="local-item"><div class="local-pack pack-{MARKS[g]}" aria-hidden="true"><span></span></div>'
            f'<div class="local-item-text"><p class="card-meta">{e(p["brand"])} · {e(p["province"] or "Canada · region unspecified")}</p>'
            f'<h3>{a(root+"records/"+p["id"]+"/",p["name"])}</h3><p><strong>{e(p["claim"])}</strong></p>'
            f'<p>{e(text)}</p><small>Reviewed {e(review+warning)}</small><div class="local-item-links">{links}</div></div></article>')

def publish_local_shelves(cfg,products,sources,status,edition,publish):
    validate_shelves(cfg,products,sources)
    regions=cfg['regions']
    rows=list(products.values())
    counts={r['province']:sum(p['province']==r['province'] for p in rows) for r in regions}
    food={r['province']:sum(p['province']==r['province'] and p['category'] in FOOD for p in rows) for r in regions}
    def regional_links(root, active=None):
        return '<div class="local-region-grid">'+''.join(
            f'<a class="local-region" href="{e(root+r["slug"]+"/")}"'+(' aria-current="page"' if r['province']==active else '')+
            f'><span class="local-code">{e(r["code"])}</span><strong>{e(r["province"])}</strong><small>{food[r["province"]]} food · {counts[r["province"]]} total records</small></a>' for r in regions)+'</div>'
    caveat=('<p class="notice">These are independently curated examples, not a complete inventory or certification list. A provincial connection can be a farm, ingredient, processor or maker; it does not certify every ingredient or the company’s ownership. Check packages and the original source. Buying guides are publisher listings, not live stock or price checks.</p>')
    guide='<p>'+a(cfg['guide'],'CFIA guide to Canadian food labels ↗')+' · '+a('../../?','Search and compare the complete catalogue')+'</p>'
    body=('<div class="local-hero"><div><strong>Find something from your province.</strong><p>Pick a shelf, browse pantry favourites and follow the evidence or local buying guides.</p></div>'+a('honey/','Explore honey across Canada','action')+'</div>'
          +regional_links('./')+caveat+'<section><h2>Find more local products</h2><p>These publisher directories extend far beyond Maple Label’s sample. Their coverage and eligibility differ.</p><div class="cards">'+''.join(
          f'<article class="card"><h3>{e(r["province"])}</h3><p><strong>{e(r["program"])}</strong></p><ul>'+''.join(f'<li>{a(l["url"],l["label"]+" ↗")}</li>' for l in r['links'])+f'</ul><small>Directory reviewed {e(r["reviewed_at"])}</small></article>' for r in regions)+'</div></section>'+guide)
    publish(ROOT_PATH,'Local Canadian groceries by province and territory','Local shelves across Canada',
            f'Browse {sum(food.values())} regional food records, plus other Canadian products, and explore local food directories in all 13 provinces and territories.',body)
    for r in regions:
        province=r['province']
        regional=[p for p in rows if p['province']==province]
        buckets=defaultdict(list)
        for p in regional: buckets[group(p)].append(p)
        ordered=[g for g in ORDER if buckets[g]]
        root='../../../'
        body=f'<p class="opening-links">{a("../","← All local shelves")}{a("../honey/","Compare honey across Canada")}{a(root+"?province="+__import__("urllib.parse",fromlist=["quote"]).quote(province)+"#finder","Search and compare these products")}</p>'
        body+=f'<div class="local-hero"><div><strong>{e(r["program"])}</strong><p>Explore more regional products in the original directories.</p><div class="opening-links">'+''.join(a(l['url'],l['label']+' ↗') for l in r['links'])+f'</div><small>Directory reviewed {e(r["reviewed_at"])}</small></div></div>'
        body+=caveat
        body+='<div class="shortcuts">'+''.join(a('#group-'+str(ORDER.index(g)),g+' · '+str(len(buckets[g]))) for g in ordered)+'</div>'
        for g in ordered:
            body+=f'<section class="regional-shelf" id="group-{ORDER.index(g)}"><h2>{e(g)} <small>{len(buckets[g])} records</small></h2><div class="local-items">'+''.join(shelf_card(p,sources,status,edition,root) for p in sorted(buckets[g],key=lambda p:(p['brand'].casefold(),p['name'].casefold())))+'</div></section>'
        if not regional: body+='<p>No reviewed product records for this region yet. Explore the directories above.</p>'
        body+='<section><h2>Explore another province or territory</h2>'+regional_links('../',province)+'</section>'
        publish(ROOT_PATH+r['slug']+'/',f'Local food and products from {province}',f'{province} local shelf',f'{food[province]} curated regional food records and {counts[province]-food[province]} other goods, with producer evidence and links to local-food resources.',body)
    honey=[p for p in rows if is_honey(p)]
    body=f'<p class="opening-links">{a("../","← All local shelves")}{a("../../../?q=honey#finder","Search and compare honey")}</p>'+caveat
    body+='<p>Raw, liquid, creamed and flavoured honey have different production stories. A honey blend may include other ingredients; a producer’s provincial address does not locate every hive. Maple and birch syrups appear on their regional shelves, not in this honey-only view.</p>'
    regions_honey=[r for r in regions if any(p['province']==r['province'] for p in honey)]
    body+='<div class="shortcuts">'+''.join(a('#'+r['slug'],r['province']) for r in regions_honey)+'</div>'
    for r in regions_honey:
        local=[p for p in honey if p['province']==r['province']]
        body+=f'<section class="regional-shelf" id="{e(r["slug"])}"><h2>{e(r["province"])}</h2><p>{a("../"+r["slug"]+"/","Full local shelf")}</p><div class="local-items">'+''.join(shelf_card(p,sources,status,edition,'../../../') for p in sorted(local,key=lambda p:p['name'].casefold()))+'</div></section>'
    other=[p for p in honey if not p['province']]
    if other: body+='<section><h2>Canadian honey · region unspecified</h2><div class="local-items">'+''.join(shelf_card(p,sources,status,edition,'../../../') for p in other)+'</div></section>'
    missing=[r['province'] for r in regions if r not in regions_honey]
    if missing: body+='<p class="date">No honey record currently selected for '+e(', '.join(missing))+'. This is a catalogue gap, not evidence of no honey producers.</p>'
    publish(ROOT_PATH+'honey/','Canadian honey by province · local honey producers','Honey across Canada',f'Explore {len(honey)} honey products or clearly labelled ranges from {len(regions_honey)} provinces and territories, with links to the original evidence.',body)
