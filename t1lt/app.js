// T1LT - the same page on the computer (it shows the code and hands everything to D4WN) and on the phone (it plays).
// They find each other over tools/t1lt-link and then talk directly (WebRTC). The phone sends its whole state 40 times a
// second, so a lost packet does not matter; nothing is stored anywhere.
import { Motion } from './motion.js';
const $ = (id) => document.getElementById(id), q = new URLSearchParams(location.search), local = ['localhost', '127.0.0.1'].includes(location.hostname);
const ROOMS = (local && q.get('rooms')) || 'wss://t1lt-link.swtdr34mz.workers.dev/room/';
const ICE = { iceServers: [{ urls: ['stun:stun.cloudflare.com:3478', 'stun:stun.l.google.com:19302'] }] };
const MOVES = ['TILT', 'TURN', 'SPIN', 'SHAKE'], PORTS = [47861, 47862, 47863, 47864, 47865, 47866, 47867, 47868];
const bars = (box) => { box.innerHTML = MOVES.map((m) => `<div><span class="m">${m}<em></em></span><u><b></b></u></div>`).join(''); return [...box.children].map((d) => ({ bar: d.querySelector('b'), to: d.querySelector('em') })); };
const api = (window.t1lt = { got: null, sent: 0 });

// a line to the meeting point that comes back by itself
function room(code, role, onText, onOpen = () => {}) {
  let ws = null, wait = 500, gone = false;
  const open = () => { ws = new WebSocket(ROOMS + code + '?role=' + role); ws.onopen = () => { wait = 500; onOpen(); }; ws.onmessage = (m) => { try { onText(JSON.parse(m.data)); } catch (e) { console.warn(e); } }; ws.onclose = (e) => { if (!gone && e.code !== 4000) setTimeout(open, (wait = Math.min(15000, wait * 2))); }; };
  open();
  return { say: (o) => { if (ws?.readyState === 1) ws.send(JSON.stringify(o)); }, close: () => { gone = true; ws?.close(); } };
}
const code = location.hash.slice(1).toUpperCase();
if (/^[A-Z2-9]{8}$/.test(code)) phone(code); else computer();

/* --------------------------------------------------------------------------------------- the computer --- */
function computer() {
  $('pc').hidden = false;
  const abc = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  let mine = ''; try { mine = sessionStorage.getItem('t1lt') || ''; } catch {}
  if (!/^[A-Z2-9]{8}$/.test(mine)) { mine = [...crypto.getRandomValues(new Uint32Array(8))].map((x) => abc[x % abc.length]).join(''); try { sessionStorage.setItem('t1lt', mine); } catch {} }
  api.code = mine;
  const url = location.origin + location.pathname + '#' + mine, qr = window.qrcode(0, 'M');
  qr.addData(url); qr.make(); $('qr').innerHTML = qr.createSvgTag({ cellSize: 4, margin: 0, scalable: true });
  const show = bars($('pcBars'));
  let pc = null, words = null, back = null, seq = -1, last = 0, socks = new Map();

  const lamps = () => {
    const ph = back?.readyState === 'open', daw = [...socks.values()].some((s) => s.d4wn);
    for (const [id, on, yes, no] of [['lPhone', ph, 'Phone connected', 'No phone yet'], ['lDaw', daw, 'D4WN connected', 'Looking for D4WN: is T1LT on a track there?']]) { $(id).classList.toggle('on', on); $(id).lastElementChild.textContent = on ? yes : no; }
    $('qr').hidden = ph; $('pcBars').hidden = !ph; $('pcSay').textContent = ph ? 'Your phone plays.' : 'Scan the code with your phone. Both have to be in the same WiFi.';
    api.phone = ph; api.daw = daw;
  };
  const toDaw = (o) => { const m = JSON.stringify({ type: 'tilt', ...o }); for (const s of socks.values()) if (s.d4wn && s.ws.readyState === 1 && s.ws.bufferedAmount < 65536) s.ws.send(m); };
  const scan = () => { for (const port of PORTS) {
    if (socks.has(port)) continue;
    let ws; try { ws = new WebSocket(`ws://127.0.0.1:${port}/t1lt`); } catch { continue; }
    const s = { ws, d4wn: false }; socks.set(port, s);
    ws.onmessage = (m) => { let j; try { j = JSON.parse(m.data); } catch { return; } if (j.product !== 'D4WN') { ws.close(); return; } if (!s.d4wn) { s.d4wn = true; lamps(); } const w = JSON.stringify(j.tilt || null); if (w !== words) { words = w; tell(); } };
    ws.onclose = () => { socks.delete(port); if (s.d4wn) lamps(); }; ws.onerror = () => {};
  } };
  const tell = () => { if (back?.readyState === 'open') back.send(words || 'null'); };
  setInterval(scan, 2000); scan();
  setInterval(() => { if (Date.now() - last > 1500) toDaw({ on: false }); }, 1000);      // (the phone is away: D4WN lets go, and still knows this page is here)

  const r = room(mine, 'pc', async (j) => {
    if (j.hi) {                                              // a phone is here (or it is back): a new line to it
      pc?.close(); const me = (pc = new RTCPeerConnection(ICE)); seq = -1;
      const fast = pc.createDataChannel('move', { ordered: false, maxRetransmits: 0 }); back = pc.createDataChannel('words');
      fast.onmessage = (m) => { const s = JSON.parse(m.data); if (s.n <= seq) return; seq = s.n; last = Date.now(); api.got = s; toDaw({ v: s.v, pads: s.p, freeze: !!s.f }); if (!document.hidden) show.forEach((x, i) => (x.bar.style.transform = `scaleX(${s.v[i]})`)); };
      back.onopen = () => { lamps(); tell(); }; back.onclose = lamps;
      pc.onicecandidate = (e) => { if (e.candidate && me === pc) r.say({ ice: e.candidate }); };
      pc.onconnectionstatechange = () => { if (me === pc && ['failed', 'closed'].includes(me.connectionState)) { toDaw({ on: false }); lamps(); } };
      await pc.setLocalDescription(await pc.createOffer()); r.say({ sdp: pc.localDescription });
    } else if (j.sdp && pc) await pc.setRemoteDescription(j.sdp); else if (j.ice && pc) await pc.addIceCandidate(j.ice).catch(() => {});
  }, () => setTimeout(() => r.say({ pc: 1 })));
  addEventListener('pagehide', () => toDaw({ on: false }));
  lamps();
}

/* ------------------------------------------------------------------------------------------ the phone --- */
function phone(id) {
  $('phone').hidden = false;
  const mo = new Motion(), show = bars($('moves')), pads = [], down = new Map();
  let fast = null, pc = null, n = 0, freeze = false, held = [0, 0.5, 0.5, 0], sensor = 0;
  for (let i = 0; i < 8; i++) { const b = document.createElement('button'); b.className = 'pad'; b.textContent = '·'; pads.push(b); }
  const lay = () => { const wide = innerWidth > innerHeight; $('pads').replaceChildren(...(wide ? [4, 5, 6, 7, 0, 1, 2, 3] : [6, 7, 4, 5, 2, 3, 0, 1]).map((i) => pads[i])); };      // the lowest note at the bottom left
  lay(); addEventListener('resize', lay);
  const mask = () => [...down.values()].reduce((m, i) => m | (1 << i), 0);
  const light = () => pads.forEach((b, i) => b.classList.toggle('on', !!(mask() & (1 << i))));
  const send = () => { const v = freeze ? held : mo.v; show.forEach((x, i) => (x.bar.style.transform = `scaleX(${v[i]})`)); if (fast?.readyState === 'open' && fast.bufferedAmount < 4096) { fast.send(JSON.stringify({ n: n++, v: v.map((x) => +x.toFixed(3)), p: mask(), f: freeze ? 1 : 0 })); api.sent++; } };
  $('pads').addEventListener('pointerdown', (e) => { const i = pads.indexOf(e.target); if (i < 0) return; e.target.releasePointerCapture?.(e.pointerId); down.set(e.pointerId, i); light(); send(); navigator.vibrate?.(12); });
  addEventListener('pointermove', (e) => { if (!down.has(e.pointerId)) return; const i = pads.indexOf(document.elementFromPoint(e.clientX, e.clientY)); if (i >= 0 && i !== down.get(e.pointerId)) { down.set(e.pointerId, i); light(); send(); } });      // a finger slides from pad to pad
  for (const k of ['pointerup', 'pointercancel']) addEventListener(k, (e) => { if (down.delete(e.pointerId)) { light(); send(); } });
  $('freeze').onpointerdown = (e) => { $('freeze').setPointerCapture(e.pointerId); held = [...mo.v]; freeze = true; $('freeze').classList.add('on'); send(); };
  $('freeze').onpointerup = $('freeze').onpointercancel = () => { freeze = false; $('freeze').classList.remove('on'); send(); };
  $('centre').onclick = () => mo.centre();
  addEventListener('contextmenu', (e) => e.preventDefault());
  const state = (t) => ($('state').textContent = t);
  const words = (w) => { api.words = w; $('pads').classList.toggle('off', !!w && !w.play); pads.forEach((b, i) => (b.textContent = w?.notes?.[i] || '·')); show.forEach((x, i) => (x.to.textContent = w?.moves?.[i] || '')); };

  function join() {
    state('CONNECTING ...');
    const r = room(id, 'phone', async (j) => {
      if (j.pc) r.say({ hi: 1 });
      else if (j.sdp) {
        pc?.close(); const me = (pc = new RTCPeerConnection(ICE));
        pc.ondatachannel = ({ channel: c }) => { if (c.label === 'move') { fast = c; c.onopen = () => state('CONNECTED'); if (c.readyState === 'open') state('CONNECTED'); } else c.onmessage = (m) => words(JSON.parse(m.data)); };
        pc.onicecandidate = (e) => { if (e.candidate && me === pc) r.say({ ice: e.candidate }); };
        pc.onconnectionstatechange = () => { if (me !== pc) return; if (me.connectionState === 'failed') { state('NOT THE SAME WIFI?'); setTimeout(() => r.say({ hi: 1 }), 3000); } else if (me.connectionState === 'disconnected') state('LOST, WAIT ...'); else if (me.connectionState === 'connected') state('CONNECTED'); };
        await pc.setRemoteDescription(j.sdp); await pc.setLocalDescription(await pc.createAnswer()); r.say({ sdp: pc.localDescription });
      } else if (j.ice && pc) await pc.addIceCandidate(j.ice).catch(() => {});
    }, () => setTimeout(() => r.say({ hi: 1 })));
  }
  $('start').onclick = async () => {
    try { for (const E of [window.DeviceMotionEvent, window.DeviceOrientationEvent]) if (E?.requestPermission && (await E.requestPermission()) !== 'granted') { $('goSay').textContent = 'Your phone did not allow the motion sensors. The pads work without them. Close this tab and scan again to be asked once more.'; break; } } catch (e) { console.warn(e); }
    addEventListener('deviceorientation', (e) => { if (e.beta === null) return; sensor++; mo.turned(e.alpha, e.beta, e.gamma); });
    addEventListener('devicemotion', (e) => { const a = e.acceleration, g = e.accelerationIncludingGravity, own = a && a.x !== null, m = own ? a : g; if (m && m.x !== null) mo.moved(m.x, m.y, m.z, performance.now(), !own); });
    const awake = () => navigator.wakeLock?.request('screen').catch(() => {}); awake(); document.addEventListener('visibilitychange', () => { if (!document.hidden) awake(); else { down.clear(); light(); send(); } });
    document.documentElement.requestFullscreen?.().then(() => screen.orientation?.lock?.('portrait')).catch(() => {});
    $('go').hidden = true; join(); setInterval(send, 25);
    setTimeout(() => { if (!sensor) state('NO MOTION SENSOR'); }, 4000);
  };
}
