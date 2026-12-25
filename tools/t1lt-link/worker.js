// T1LT's meeting point (Cloudflare Worker): the page on the computer and the phone that scanned its code find each other here,
// swap a few lines (WebRTC's offer and answer) and then talk directly, in the same WiFi. No motion and no notes pass through,
// nothing is kept. One room per code; a room is a Durable Object that sleeps while nobody says anything.
const SITE = /^https:\/\/swtdr34mz-afk\.github\.io$/;
export default {
  async fetch(req, env) {
    const u = new URL(req.url), code = (u.pathname.match(/^\/room\/([A-Z2-9]{8})$/) || [])[1];
    if (!code) return new Response('T1LT', { status: u.pathname === '/' ? 200 : 404 });
    if (req.headers.get('Upgrade') !== 'websocket') return new Response('websocket only', { status: 426 });
    if (!SITE.test(req.headers.get('Origin') || '')) return new Response('not from here', { status: 403 });
    return env.ROOMS.get(env.ROOMS.idFromName(code)).fetch(req);
  },
};
export class Room {
  constructor(state) { this.state = state; }
  async fetch(req) {
    const role = new URL(req.url).searchParams.get('role') === 'pc' ? 'pc' : 'phone';
    for (const old of this.state.getWebSockets(role)) old.close(4000, 'another one took over');      // one computer, one phone
    const [mine, yours] = Object.values(new WebSocketPair());
    this.state.acceptWebSocket(yours, [role]);
    yours.serializeAttachment({ role, left: 200 });
    return new Response(null, { status: 101, webSocket: mine });
  }
  webSocketMessage(ws, m) {
    const a = ws.deserializeAttachment();
    if (typeof m !== 'string' || m.length > 12000 || --a.left < 0) { ws.close(4001, 'too much'); return; }
    ws.serializeAttachment(a);
    for (const o of this.state.getWebSockets(a.role === 'pc' ? 'phone' : 'pc')) o.send(m);
  }
  webSocketClose(ws) { try { ws.close(); } catch {} }
}
