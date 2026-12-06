"""Check exact product selection, published evidence and script-free navigation."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json, os, threading, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_):pass

def main():
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/'maplelabel').symlink_to(ROOT/'dist',target_is_directory=True)
        handler=partial(Quiet,directory=tmp);server=ThreadingHTTPServer(('127.0.0.1',0),handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        data=json.loads((ROOT/'dist/data/catalogue.json').read_text())
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
                for width in (320,390,1280):
                    context=browser.new_context(viewport={'width':width,'height':844})
                    page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
                    home=f'http://127.0.0.1:{server.server_port}/maplelabel/'
                    page.goto(home)
                    expect(page.locator('#count')).to_contain_text(str(len(data['products']))+' of')
                    assert page.locator('#query').bounding_box()['y'] < 844
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.locator('#more').click()
                    expect(page.locator('#matches li')).to_have_count(len(data['products']))
                    page.locator('#query').fill("French's")
                    page.locator('#category').select_option('Condiments')
                    page.locator('#matches button').first.click()
                    expect(page.locator('#product')).to_have_value('frenchs-ketchup')
                    expect(page.locator('#compare')).to_have_value('canada-sauce-ketchup')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.get_by_role('button',name='Clear filters').click()
                    page.locator('#query').fill('espresso')
                    page.locator('#province').select_option('Quebec')
                    expect(page.locator('#matches li')).to_have_count(1)
                    page.locator('#matches button').click()
                    expect(page.locator('#product')).to_have_value('balanced-espresso')
                    page.reload();expect(page.locator('#product')).to_have_value('balanced-espresso')
                    page.locator('#compare').select_option('oka-original')
                    expect(page.locator('#comparison-cards')).to_contain_text('Laval')
                    page.locator('#comparison-cards article').first.get_by_role('link',name='Sources and product record').click()
                    expect(page.locator('h1')).to_have_text('Balanced Espresso Coffee Beans')
                    page.get_by_role('link',name='Read both Québec labels side by side').click()
                    expect(page.locator('h1')).to_contain_text('cheese and coffee')
                    assert not errors,errors
                    out=ROOT/'browser-checks';out.mkdir(exist_ok=True)
                    page.screenshot(path=str(out/f'evidence-{width}.png'))
                    page.goto(home)
                    page.locator('#places a',has_text='Nunavut').click()
                    expect(page.locator('#province')).to_have_value('Nunavut')
                    expect(page.locator('#matches')).to_contain_text('Qiviut')
                    page.get_by_role('link',name='Label quiz',exact=True).click()
                    expect(page.locator('.round:visible')).to_have_count(1)
                    page.locator('#drinks button').first.click()
                    expect(page.locator('#drinks details')).to_have_attribute('open','')
                    expect(page.locator('#drinks .feedback')).to_contain_text('California almonds')
                    page.locator('#drinks button').nth(1).click()
                    expect(page.locator('#drinks .feedback')).to_contain_text('right')
                    page.locator('#drinks .next').click()
                    expect(page.locator('#ketchup')).to_be_visible()
                    page.reload()
                    expect(page.locator('#ketchup')).to_be_visible()
                    for tab in page.locator('.round-links a').all():
                        tab.click()
                        current=page.locator('.round:visible')
                        expect(current).to_have_attribute('id',tab.get_attribute('href')[1:])
                        current.locator('button').nth(int(current.get_attribute('data-answer'))).click()
                        expect(current.locator('.feedback')).to_contain_text('right')
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.locator('#ownership a',has_text='Compare both product records').click()
                    expect(page.locator('#product')).to_have_value('detli-soap')
                    page.locator('#another').click()
                    assert page.locator('#product').input_value()!='detli-soap'
                    assert '#comparison' in page.locator('#share-pair').get_attribute('href')
                    page.goto(home+'establishments/')
                    page.locator('#est-query').fill('710')
                    page.locator('#est-results a').first.click()
                    expect(page.locator('h1')).to_contain_text('710')
                    assert page.url.endswith('/establishments/710/')
                    assert page.locator('footer a[href$="data/establishments.json"]').count()==1
                    page.locator('#est-query').fill('051')
                    expect(page.locator('#est-results a').first).to_contain_text('051')
                    page.locator('#est-results a').first.click()
                    assert page.url.endswith('/establishments/051/')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    assert not errors,errors
                    page.goto(home)
                    page.get_by_role('link',name='Gift guide',exact=True).click()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.locator('[data-id="maple-leaf-bottle"] input').check()
                    page.locator('[data-id="stanfields-thermal-socks"] input').check()
                    assert page.url.endswith('#list=maple-leaf-bottle,stanfields-thermal-socks')
                    page.evaluate("Object.defineProperty(navigator, 'clipboard', {value:undefined})")
                    page.locator('#gift-copy').click()
                    expect(page.locator('#gift-url input')).to_have_value(page.url)
                    page.emulate_media(media='print')
                    expect(page.locator('.gift:visible')).to_have_count(2)
                    page.emulate_media(media='screen')
                    page.reload()
                    expect(page.locator('.gift:visible')).to_have_count(2)
                    page.locator('#gift-only').click()
                    assert page.locator('.gift:visible').count()==page.locator('.gift').count()>2
                    page.locator('#gift-clear').click()
                    assert '#' not in page.url
                    expect(page.locator('#gift-count')).to_contain_text('0 of')
                    assert not errors,errors
                    context.close()
                plain=browser.new_page(java_script_enabled=False,viewport={'width':390,'height':844})
                plain.goto(home);plain.get_by_role('link',name='Browse records',exact=True).click()
                plain.get_by_role('link',name='Fleur de Sel, 90 g',exact=True).click()
                expect(plain.locator('main')).to_contain_text('St. Margaret’s Bay')
                plain.get_by_role('link',name='Maple Syrup Leaf Bottle',exact=True).click()
                expect(plain.locator('main')).to_contain_text('Authentic Seacoast')
                assert plain.evaluate('document.documentElement.scrollWidth <= innerWidth')
                plain.goto(home+'records/label-quiz/#salt')
                plain.locator('#salt summary').click()
                expect(plain.locator('#salt .paths')).to_contain_text('Trinity Bay')
                plain.goto(home+'records/gift-guide/')
                plain.locator('a[href="../maple-leaf-bottle/"]').click()
                expect(plain.locator('h1')).to_contain_text('Maple Syrup')
                browser.close()
        finally:
            server.shutdown()
    print('Passed finder, filters, restored comparison, linked records, mobile and no-script browsing')

if __name__=='__main__':main()
