#!/usr/bin/env python3
"""T1LT as it is online: the published page as computer and as phone, the real meeting point, D4WN invented beside them."""
import json, os, threading
from playwright.sync_api import sync_playwright
import websockets.sync.server as wss
got = []
def d4wn(ws):
    ws.send(json.dumps({'type': 'hello', 'product': 'D4WN', 'tilt': {'notes': list('ACDEGACD'), 'moves': ['CUTOFF', '', '', ''], 'play': True}}))
    try:
        for m in ws: got.append(json.loads(m))
    except Exception: pass
ds = wss.serve(d4wn, '127.0.0.1', 47861); threading.Thread(target=ds.serve_forever, daemon=True).start()
url = 'https://swtdr34mz-afk.github.io/t1lt/'; bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
    a, c = b.new_context(), b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True, is_mobile=True)
    try: a.grant_permissions(['local-network-access'], origin='https://swtdr34mz-afk.github.io')
    except Exception as e: print('permission:', str(e)[:120])
    pc, ph = a.new_page(), c.new_page()
    for n, q in (('pc', pc), ('phone', ph)):
        q.on('console', lambda m, n=n: print(n, m.type, m.text[:200])); q.on('pageerror', lambda e, n=n: print(n, 'ERROR', e))
        q.on('websocket', lambda w, n=n: '127.0.0.1' in w.url or (print(n, 'ws', w.url), w.on('framereceived', lambda f: print(n, '<-', str(f)[:110])), w.on('close', lambda *_: print(n, 'ws closed'))))
    pc.goto(url); ph.goto(url + '#' + pc.evaluate('t1lt.code')); ph.click('#start')
    try: pc.wait_for_function('t1lt.phone && t1lt.got', timeout=25000); print('ok   the phone gets through')
    except Exception: bad = 1; print('FAIL no connection; phone says', ph.inner_text('#state'))
    try: pc.wait_for_function('t1lt.daw', timeout=8000); ph.wait_for_function('t1lt.words', timeout=5000); pc.wait_for_timeout(500); print('ok   D4WN hears it', [g for g in got if 'v' in g][-1])
    except Exception as e: bad = 1; print('FAIL D4WN', str(e)[:150])
os._exit(bad)
