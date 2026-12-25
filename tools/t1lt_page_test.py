#!/usr/bin/env python3
"""T1LT, both sides in Chrome: a computer, a phone, the meeting point and D4WN invented beside them. [pictures folder]"""
import functools, http.server, json, os, sys, threading, urllib.parse
from playwright.sync_api import sync_playwright
import websockets.sync.server as wss
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); pics = sys.argv[1] if len(sys.argv) > 1 else None
Q = type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None})
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=root)); threading.Thread(target=srv.serve_forever, daemon=True).start()
sides, got, fails = {}, [], []
def ok(c, n): print(('ok   ' if c else 'FAIL ') + n); c or fails.append(n)
def meet(ws):
    role = urllib.parse.parse_qs(urllib.parse.urlparse(ws.request.path).query)['role'][0]; sides[role] = ws
    for m in ws:
        o = sides.get('phone' if role == 'pc' else 'pc')
        try: o and o.send(m)
        except Exception: pass
def d4wn(ws):
    ws.send(json.dumps({'type': 'hello', 'product': 'D4WN', 'tilt': {'notes': ['A', 'C', 'D', 'E', 'G', 'A', 'C', 'D'], 'moves': ['CUTOFF', '', '', 'DRIVE'], 'play': True}}))
    try:
        for m in ws: got.append(json.loads(m))
    except Exception: pass
ms = wss.serve(meet, '127.0.0.1', 0); threading.Thread(target=ms.serve_forever, daemon=True).start(); ds = wss.serve(d4wn, '127.0.0.1', 47861); threading.Thread(target=ds.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/t1lt/?rooms=ws://127.0.0.1:{ms.socket.getsockname()[1]}/room/"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None); errs = []
    pc = b.new_context(viewport={'width': 1200, 'height': 800}).new_page(); ph = b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True, is_mobile=True, device_scale_factor=2).new_page()
    for q in (pc, ph): q.on('pageerror', lambda e: errs.append(str(e)))
    pc.goto(url); pc.wait_for_function('t1lt.daw', timeout=8000); ok(True, 'the computer finds D4WN'); pics and pc.screenshot(path=pics + '/t1lt-pc.png')
    code = pc.evaluate('t1lt.code'); ph.goto(url + '#' + code); pics and ph.screenshot(path=pics + '/t1lt-start.png'); ph.click('#start')
    pc.wait_for_function('t1lt.phone && t1lt.got', timeout=15000); ok(True, 'the phone gets through'); ph.wait_for_function("document.querySelector('.pad')&&t1lt.words", timeout=5000)
    ok('CUTOFF' in ph.inner_text('#moves') and ph.locator('.pad', has_text='A').count() == 2, "D4WN's words are on the phone")
    ph.evaluate("for (let i=0;i<30;i++) { dispatchEvent(new DeviceOrientationEvent('deviceorientation',{alpha:0,beta:60,gamma:0})); }"); ph.wait_for_timeout(200)
    ok(abs(got[-1]['v'][0] - .75) < .02 and got[-1]['type'] == 'tilt', f"tilt arrives: {got[-1]['v']}")
    box = ph.locator('.pad').nth(6).bounding_box(); ph.mouse.move(box['x'] + 40, box['y'] + 40); ph.mouse.down(); ph.wait_for_timeout(150); ok(got[-1]['pads'] == 1, 'the bottom left pad is the first note'); pics and ph.screenshot(path=pics + '/t1lt-play.png')
    b2 = ph.locator('.pad').nth(7).bounding_box(); ph.mouse.move(b2['x'] + 40, b2['y'] + 40); ph.wait_for_timeout(150); ok(got[-1]['pads'] == 2, 'a finger slides'); ph.mouse.up(); ph.wait_for_timeout(150); ok(got[-1]['pads'] == 0, 'and lets go')
    f = ph.locator('#freeze').bounding_box(); ph.mouse.move(f['x'] + 20, f['y'] + 20); ph.mouse.down(); ph.evaluate("for (let i=0;i<30;i++) dispatchEvent(new DeviceOrientationEvent('deviceorientation',{alpha:0,beta:0,gamma:0}))"); ph.wait_for_timeout(150); ok(got[-1]['freeze'] and abs(got[-1]['v'][0] - .75) < .02, 'FREEZE holds'); ph.mouse.up()
    n = len(got); ph.wait_for_timeout(1000); ok(30 < len(got) - n < 60, f'{len(got) - n} a second'); pics and pc.screenshot(path=pics + '/t1lt-pc2.png')
    ph.reload(); ph.click('#start'); ph.wait_for_function("document.querySelector('#state').textContent==='CONNECTED'", timeout=15000); ok(True, 'the phone comes back')
    ph.close(); pc.wait_for_timeout(2700); ok(got[-1].get('on') is False, 'phone gone: D4WN lets go'); ph3 = b.new_context(viewport={'width': 800, 'height': 380}).new_page(); ph3.goto(url + '#' + code); ph3.click('#start'); ph3.wait_for_timeout(600); pics and ph3.screenshot(path=pics + '/t1lt-wide.png')
    ok(errs == [], f'no errors {errs}'); b.close()
print('t1lt page:', 'FAILED ' + str(fails) if fails else 'ok'); os._exit(bool(fails))
