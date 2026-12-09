"""Offline Chromium smoke test. Run with:
PYTHONPATH=apps python tests/check_amazon_de_batch.py
Set BC_TEST_CHROMIUM to override the installed Playwright Chromium binary.
The test only contacts its loopback fixture; no real Amazon session is used.
"""
import os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from tempfile import TemporaryDirectory
import jsonschema,yaml
from playwright.sync_api import sync_playwright, Error
from billcollector.recipes import validate_recipe
from billcollector.collection import download_all

root=Path(__file__).resolve().parents[1] / 'apps' / 'recipes_playwright'
p=root/'recipe-pw__amazon_de.yaml'
ok,err,data=validate_recipe(p.read_text())
assert ok,err
jsonschema.Draft7Validator(yaml.safe_load((root/'recipe-pw-schema.yaml').read_text())).validate(data)
steps=data['services'][0]['steps']
expr=steps[2]['methods'][0]['arguments'][0]['expression']
history='/your-orders/orders'
menu='/your-orders/invoice/popover?orderId='
keys=['01234567-89ab-cdef-0123-456789abcdef','02834567-89ab-cdef-0123-456789abcdef']
paths=[f'/documents/download/{k}/invoice.pdf' for k in keys]
payloads={path:f'%PDF-1.4\n% synthetic {i}\n%%EOF\n'.encode() for i,path in enumerate(paths)}
def a(url,text):
    return f'<a href="{url}">{text}</a>'
def page(period,order_ids,next_page=None):
    return f'<select id="time-filter"><option selected value="{period}">{period}</option></select>'+''.join(a(menu+i,'Rechnung') for i in order_ids)+(a(next_page,'Weiter →') if next_page else '')
def doc_menu(*p):
    return a('/gp/css/summary/print.html','Druckbare Bestellübersicht')+''.join(a(x,'Rechnung') for x in p)
pages={
    history:page('month-selected',['a','b'],history+'?page=2'),
    history+'?page=2':page('month-selected',['a','c']),
    menu+'a':doc_menu(paths[0],paths[0]),
    menu+'b':doc_menu(),
    menu+'c':doc_menu(paths[1],paths[0],'https://other.invalid'+paths[1]),
}
hits=[]
class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        hits.append(self.path)
        if self.path in pages:
            content=pages[self.path].encode(); kind='text/html; charset=UTF-8'
        elif self.path in payloads:
            content=payloads[self.path]; kind='application/pdf'
        else:
            self.send_error(404); return
        self.send_response(200)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(content)))
        if kind=='application/pdf': self.send_header('Content-Disposition','inline; filename="invoice.pdf"')
        self.end_headers();self.wfile.write(content)
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),Fixture)
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
adapted=expr.replace('https://www.amazon.de',origin)
with sync_playwright() as pw, TemporaryDirectory() as output:
    browser=pw.chromium.launch(executable_path=os.environ.get('BC_TEST_CHROMIUM'))
    ctx=browser.new_context(accept_downloads=True)
    tab=ctx.new_page()
    selector=steps[3]['methods'][0]['arguments'][0]['selector']
    def prepare():
        tab.goto(origin+history)
        tab.evaluate(adapted)
    prepare()
    listing=tab.locator(selector)
    assert listing.count()==2,(listing.count(), tab.locator("a[data-bc-amazon-invoice]").count(), hits)
    saved=[]
    def save(d):
        target=Path(output)/d.suggested_filename
        assert not target.exists()
        d.save_as(str(target)); saved.append(target)
        return target.read_bytes()
    options=dict(steps[3]['methods'][1]['arguments'][0],event_window_ms=1000)
    assert download_all(tab,ctx,listing,save,options)==list(payloads.values())
    assert len(saved)==2
    assert hits.count(history+'?page=2')==1 and hits.count(menu+'a')==1
    assert all(hits.count(url)==1 for url in paths)
    assert not any('summary/print' in req for req in hits)
    for problem,expect in [('loop','Seitennavigation'),('period','Bestellzeitraum'),('error','erwarteten Inhalt'),('invalid_pdf','kein gültiger PDF-Download')]:
        pages[history+'?page=2']=page('other' if problem=='period' else 'month-selected',['c'],history+'?page=2' if problem=='loop' else None)
        if problem=='error': del pages[menu+'c']
        if problem=='invalid_pdf': payloads[paths[1]]=b'not a PDF'
        try:
            prepare()
            raise AssertionError(f'missed {problem}')
        except Error as e:
            assert expect in str(e),str(e)
            assert tab.locator(selector).count()==0
        pages[menu+'c']=doc_menu(paths[1],paths[0])
    browser.close()
server.shutdown()
print('PASS: 2 pages, 3 orders, 2 unique PDF downloads via BillCollector, no summary; loop, period change, HTTP error and invalid PDF rejected')
