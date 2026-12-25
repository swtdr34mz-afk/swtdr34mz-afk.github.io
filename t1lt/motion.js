// T1LT - how the phone is held -> four movements, 0..1. No page in here, so it can be tested (tools/t1lt_test.mjs).
const D = Math.PI / 180, clip = (x) => Math.min(1, Math.max(0, x));

// alpha, beta, gamma as the browser gives them (degrees). tilt: 0 flat on a table, 90 upright; lean: the right side down is +;
// heading: where it points, clockwise is +. Smooth on the whole way from flat to upright, where beta and gamma themselves jump.
export function pose(alpha, beta, gamma) {
  const ca = Math.cos(alpha * D), sa = Math.sin(alpha * D), cb = Math.cos(beta * D), sb = Math.sin(beta * D), cg = Math.cos(gamma * D), sg = Math.sin(gamma * D);
  const up = [-cb * sg, sb, cb * cg], tilt = Math.atan2(up[1], Math.hypot(up[0], up[2])), lean = Math.asin(Math.max(-1, Math.min(1, -up[0])));
  // the phone's own direction that lies level: its top edge when flat, its back when upright
  const y = Math.cos(tilt), z = -Math.sin(tilt), wx = -sa * cb * y + (ca * sg + cg * sa * sb) * z, wy = ca * cb * y + (sa * sg - ca * cg * sb) * z;
  return { tilt: tilt / D, lean: lean / D, heading: Math.atan2(wx, wy) / D, back: up[2] < 0 };
}
export const wrap = (a) => ((((a + 180) % 360) + 360) % 360) - 180;

export class Motion {
  constructor() { this.zero = null; this.v = [0, 0.5, 0.5, 0]; this.shake = 0; this.at = 0; }
  centre() { this.zero = null; }
  turned(a, b, g) {
    if (b === null || g === null) return;
    const p = pose(a || 0, b, g);
    if (this.zero === null) this.zero = p.heading;
    const to = [clip(p.tilt / 80), clip(0.5 + p.lean / 100), clip(0.5 + wrap(p.heading - this.zero) / 120)];
    for (let i = 0; i < 3; i++) this.v[i] += (to[i] - this.v[i]) * 0.55;
  }
  moved(x, y, z, t, withGravity) {            // m/s2, t in ms
    const g = Math.abs(Math.hypot(x, y, z) - (withGravity ? 9.81 : 0)), dt = Math.min(200, Math.max(0, t - this.at));
    this.at = t;
    this.shake = Math.max(this.shake * Math.exp(-dt / 280), clip((g - 1.5) / 16));
    this.v[3] = this.shake;
  }
}
