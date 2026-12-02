"""Optional local fixture: protocol check or isolated Chromium with installed Playwright.
Never change browser policy, attach a personal profile or access a live provider.
"""
import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import json
from pathlib import Path
from threading import Event, Thread
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent


@contextmanager
def fixture_server():
    held, release = Event(), Event()
    observed = []
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def reply(self, status, kind, body):
            self.send_response(status); self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            u = urlsplit(self.path)
            if u.path in ('/baseline', '/candidate'):
                self.reply(200, 'text/html', (HERE/'fixture.html').read_bytes()); return
            if u.path == '/contract.js':
                self.reply(200, 'application/javascript', (HERE/'contract.js').read_bytes()); return
            if u.path == '/favicon.ico': self.reply(204, 'text/plain', b''); return
            if u.path != '/api': self.reply(404, 'text/plain', b''); return
            try:
                params = parse_qs(u.query, strict_parsing=True)
                if set(params) != {'build','scope','record','revision','generation'} or any(len(v)!=1 for v in params.values()):
                    raise ValueError('invalid fields')
                q = {k:v[0] for k,v in params.items()}
                q['revision'] = int(q['revision']); q['generation'] = int(q['generation'])
                if q['revision']<=0 or q['generation']<=0 or q['record'] not in ('001','002','003','004','005'):
                    raise ValueError('invalid fixture identity')
            except ValueError:
                self.reply(400, 'application/json', b'{}'); return
            observed.append(q.copy()); record = q['record']
            if record == '001':
                held.set()
                if not release.wait(10): self.reply(504, 'application/json', b'{}'); return
            if record == '005': self.reply(503, 'application/json', b'{}'); return
            if record == '003': q['build'] = 'wrong-build'
            payload = {'identity':q,'kind':'unknown' if record=='004' else 'ok',
                       'value':None if record=='004' else 99 if record=='001' else 0}
            self.reply(200, 'application/json', json.dumps(payload).encode())
    server = ThreadingHTTPServer(('127.0.0.1',0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True); thread.start()
    try: yield 'http://127.0.0.1:'+str(server.server_port), held, release, observed
    finally:
        release.set(); server.shutdown(); server.server_close(); thread.join(timeout=2)


def protocol_check():
    # Test the actual synthetic server without claiming browser rendering.
    with fixture_server() as (origin,held,release,observed):
        def get(record,gen):
            q = dict(build='fixture-v1',scope='alpha',record=record,revision=2,generation=gen)
            with urlopen(origin+'/api?'+urlencode(q),timeout=5) as response:
                return json.load(response)
        with urlopen(origin+'/candidate',timeout=5) as response:
            assert response.read()==(HERE/'fixture.html').read_bytes()
        with urlopen(origin+'/contract.js',timeout=5) as response:
            assert response.read()==(HERE/'contract.js').read_bytes()
        old=[]; t=Thread(target=lambda:old.append(get('001',1)),daemon=True);t.start()
        assert held.wait(3)
        assert get('002',2)['value']==0 and not old
        release.set();t.join(timeout=5);assert len(old)==1 and old[0]['value']==99
        assert get('003',3)['identity']['build']=='wrong-build'
        assert get('004',4)['kind']=='unknown'
        try: get('005',5); raise AssertionError('expected HTTP 503')
        except HTTPError as e: assert e.code==503
        try: urlopen(origin+'/api?record=002',timeout=5);raise AssertionError('expected HTTP 400')
        except HTTPError as e: assert e.code==400
        assert len(observed)==5
    return {'status':'PASS','scope':'local synthetic HTTP protocol only, not browser rendering','cases':7}


def run_browser(executable, output):
    from playwright.sync_api import sync_playwright
    result = {'scope':'isolated Chromium DOM/AX and synthetic loopback HTTP; no live provider',
              'fixture_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'fixture.html',HERE/'contract.js')},'variants':{}}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=executable,headless=True)
        result['browser_version']=browser.version
        try:
            for variant in ('baseline','candidate'):
                with fixture_server() as (origin,held,release,observed):
                    context=browser.new_context(viewport={'width':360,'height':720},service_workers='block')
                    try:
                        page=context.new_page();page.set_default_timeout(5000)
                        responses=[];errors=[];denied=[]
                        page.on('pageerror',lambda e:errors.append(str(e)))
                        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
                        page.on('response',lambda r:responses.append({'path':urlsplit(r.url).path,'status':r.status}))
                        def route(r):
                            if r.request.url.startswith(origin+'/'):r.continue_()
                            else:denied.append(r.request.url);r.abort()
                        context.route('**/*',route)
                        page.goto(origin+'/'+variant)
                        page.get_by_role('button',name='Record 001').click()
                        page.wait_for_function("document.querySelector('#result').dataset.status === 'PENDING'")
                        for _ in range(100):
                            if held.is_set():break
                            page.wait_for_timeout(10)
                        assert held.is_set()
                        page.get_by_role('button',name='Record 002').click()
                        page.wait_for_function("document.querySelector('#result').textContent === 'Record 002: READY 0'")
                        release.set()
                        page.wait_for_function("document.querySelector('#result').dataset.completed === '2'")
                        assert page.locator('#result').inner_text()=='Record 002: READY 0'
                        assert page.locator('#result').get_attribute('data-generation')=='2'
                        ax=context.new_cdp_session(page).send('Accessibility.getFullAXTree')
                        assert any(n.get('role',{}).get('value')=='status' and not n.get('ignored') for n in ax['nodes'])
                        page.screenshot(path=str(output/(variant+'-ready.png')))
                        for button,expected,count in [('Wrong response identity','Record 003: ERROR',3),('Unknown result','Record 004: UNKNOWN',4),('Request error','Record 005: ERROR',5)]:
                            page.get_by_role('button',name=button).click()
                            page.wait_for_function("n => document.querySelector('#result').dataset.completed === String(n)",arg=count)
                            assert page.locator('#result').inner_text()==expected
                        assert len(observed)==5 and not denied
                        assert not [x for x in errors if '503' not in x],errors
                        result['variants'][variant]={'request_identities':observed,'response_statuses':responses,'console_diagnostics':errors,'status_role_in_ax_tree':True,'late_old_response_preserved_current_zero':True,'wrong_response_rejected':True,'unknown_distinct':True,'request_failure_visible':True}
                    finally:
                        release.set();context.close()
        finally:browser.close()
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);m=p.add_mutually_exclusive_group(required=True);m.add_argument('--protocol-only',action='store_true');m.add_argument('--chromium');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    result=protocol_check() if a.protocol_only else run_browser(a.chromium,a.output)
    path=a.output/('protocol_evidence.json' if a.protocol_only else 'browser_evidence.json')
    path.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))
