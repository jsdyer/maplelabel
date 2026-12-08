import json
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build import BASE, ROOT, build, validate
from check_sources import checked, inspect
from refresh_establishments import earlier_listings


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.urls, self.canonicals, self.descriptions = [], [], []
        self.feed(path.read_text())

    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=='a' and 'href' in a:self.urls.append(a['href'])
        if t=='link' and a.get('rel')=='canonical':self.canonicals.append(a['href'])
        if t=='meta' and a.get('name')=='description':self.descriptions.append(a['content'])


class Records(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        shutil.copytree(ROOT/'web',self.root/'web')
        shutil.copyfile(ROOT/'tool.json',self.root/'tool.json')
        self.data=json.loads((self.root/'web/data/catalogue.json').read_text())
        self.status=json.loads((self.root/'web/data/status.json').read_text())

    def test_full_build_has_one_canonical_and_discoverable_sources(self):
        build(self.root)
        site=self.root/'dist';urls={e[0].text for e in ET.parse(site/'sitemap.xml').getroot()}
        self.assertIn(BASE+'records/',urls)
        directory = json.loads((self.root/'web/data/establishments.json').read_text())
        establishments = directory['records'] + directory.get('earlier', [])
        self.assertEqual(len(urls), len(self.data['products']) + 6 + 15 + len({r['slug'] for r in establishments}))
        visited=set();queue=[BASE+'records/']
        while queue:
            u=queue.pop()
            if u in visited:continue
            page=Page(site/u[len(BASE):]/'index.html');visited.add(u)
            self.assertEqual(page.canonicals,[u]);self.assertEqual(len(page.descriptions),1)
            for href in page.urls:
                parsed=urlsplit(urljoin(u,href))
                clean=parsed._replace(query='',fragment='').geturl()
                if clean in urls:queue.append(clean)
                if clean.startswith(BASE):
                    target=site/clean[len(BASE):]
                    self.assertTrue(target.exists(),(u,href))
        self.assertEqual(visited,urls)
        self.assertEqual(Page(site/'index.html').canonicals,[BASE])
        comparison=(site/'records/quebec-cheese-and-coffee/index.html').read_text()
        self.assertIn('Aliments préparés au Québec',comparison)
        self.assertIn('roast',comparison.lower())
        self.assertIn('https://alimentsduquebec.com/',comparison)

    def test_local_shelves_include_regions_food_and_sources(self):
        from local_shelves import is_honey
        build(self.root)
        root=self.root/'dist/records/local-shelves'
        config=json.loads((self.root/'web/data/local-shelves.json').read_text())
        self.assertEqual(len(config['regions']),13)
        for region in config['regions']:
            page=root/region['slug']/'index.html'
            self.assertTrue(page.exists())
            self.assertIn(region['links'][0]['url'],Page(page).urls)
        ns=(root/'nova-scotia/index.html').read_text()
        self.assertIn('Stingin’ Hot Chili Garlic Sauce',ns)
        self.assertIn('Summer Savory, 28 g',ns)
        self.assertIn('Buying guide',ns)
        honey=root/'honey/index.html'
        for p in self.data['products']:
            if is_honey(p):
                self.assertIn('../../../records/'+p['id']+'/',Page(honey).urls)
        self.assertNotIn('Maple Syrup Leaf Bottle',honey.read_text())

    def test_earlier_number_survives_refresh_until_it_returns(self):
        row = {"slug":"051"}
        earlier = earlier_listings({"retrieved":"2026-11-29","records":[row]},[])
        self.assertEqual(earlier,[dict(row,last_seen="2026-11-29")])
        self.assertEqual(earlier_listings({"earlier":earlier},[]),earlier)
        self.assertEqual(earlier_listings({"earlier":earlier},[row]),[])

    def test_new_product_flows_into_live_choices_and_static_records(self):
        new=deepcopy(self.data['products'][0])
        new.update(id='future-item',name='Future <item>',related=['oka-original'])
        self.data['products'].append(new)
        self.status['product_count']+=1
        for filename,data in [('catalogue.json',self.data),('status.json',self.status)]:
            (self.root/'web/data'/filename).write_text(json.dumps(data))
        build(self.root)
        self.assertIn('Future &lt;item&gt;', (self.root/'dist/records/future-item/index.html').read_text())
        self.assertIn('future-item/', (self.root/'dist/sitemap.xml').read_text())

    def test_gift_sources_and_config(self):
        path=self.root/'web/data/gifts.json'
        groups=json.loads(path.read_text())
        groups['More ideas']=['oka-original']
        path.write_text(json.dumps(groups))
        build(self.root)
        page=self.root/'dist/records/gift-guide/index.html'
        self.assertEqual(Page(page).canonicals,[BASE+'records/gift-guide/'])
        self.assertIn('../oka-original/',Page(page).urls)
        source=next(s for s in self.data['sources'] if s['id']=='oka')
        self.assertIn(source['url'],Page(page).urls)
        for key in ('oka-original','unknown-gift'):
            path.write_text(json.dumps({**groups,'Another group':[key]}))
            with self.assertRaisesRegex(ValueError,'Duplicate or unknown gift'):
                build(self.root)

    def test_editorial_counts_and_shelf_links(self):
        from shelf import PAIRS, shelf
        products = {p['id']: p for p in self.data['products']}
        for mode in ('scheduled', 'editorial'):
            self.assertEqual(self.status[mode+'_sources'],
                             sum(s['mode'] == mode for s in self.data['sources']))
        markup = shelf(products)
        for _, _, _, left, right in PAIRS:
            self.assertIn(f'product={left}&amp;compare={right}#comparison', markup)
        with self.assertRaisesRegex(ValueError, 'Invalid shelf pair'):
            shelf({})

    def test_question_sources_and_invalid_answer(self):
        path=self.root/'web/data/questions.json'
        questions=json.loads(path.read_text())
        build(self.root)
        page=(self.root/'dist/records/label-quiz/index.html').read_text()
        products={p['id']:p for p in self.data['products']}
        sources={s['id']:s for s in self.data['sources']}
        for q in questions:
            self.assertIn('id="'+q['id']+'"',page)
            for key,*_ in q['pair']:
                self.assertIn(sources[products[key]['sources'][0]]['url'],Page(self.root/'dist/records/label-quiz/index.html').urls)
        questions[0]['answer']=99
        path.write_text(json.dumps(questions))
        with self.assertRaisesRegex(ValueError,'Invalid label question'):
            build(self.root)

    def test_bad_related_link_and_untrusted_url_rejected(self):
        self.data['products'][0]['related']=['not-a-real-product']
        with self.assertRaises(ValueError):validate(self.data,self.status)
        self.data['sources'][0]['url']='javascript:alert(1)'
        with self.assertRaisesRegex(ValueError,'source'):validate(self.data,self.status)


class SourceChecks(unittest.TestCase):
    def test_failed_or_changed_source_never_advances_success_date(self):
        data={'reviewed_at':'2026-10-01','products':[{}],'sources':[
            {'id':'site','mode':'scheduled','url':'A','anchors':['grown in Québec']},
            {'id':'manual','mode':'editorial','url':'B','anchors':['ignored']}]}
        def failed(url):raise OSError('offline')
        for getter in [failed,lambda u:'<script>grown in Québec</script>']:
            status=checked(data,{'checked_at':'2026-10-09'},'2026-11-10',get=getter)
            self.assertEqual(status['checked_at'],'2026-10-09')
            self.assertEqual(status['needs_review'],['site'])
        restored=checked(data,status,'2026-11-12',get=lambda u:'<p>Grown in <b>Québec</b></p>')
        self.assertEqual(restored['checked_at'],'2026-11-12')
        self.assertEqual(restored['reviewed_at'],'2026-10-01')
        self.assertEqual(restored['editorial_sources'],1)
        self.assertTrue(inspect({'url':'A','anchors':['Made in Canada']},lambda u:'<img alt="Made in Canada">'))
