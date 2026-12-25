import assert from 'node:assert/strict';
import { pose, wrap, Motion } from '../t1lt/motion.js';
const near = (a, b, e = 1e-6) => assert.ok(Math.abs(a - b) < e, `${a} is not ${b}`);
near(pose(0, 0, 0).tilt, 0); near(pose(0, 45, 0).tilt, 45); near(pose(0, 90, 0).tilt, 90, 1e-4); near(pose(0, 0, 30).lean, 30); near(pose(0, 0, -30).lean, -30);
for (const b of [0, 30, 60, 89]) { near(pose(0, b, 0).heading, 0); near(pose(-40, b, 0).heading, 40, 1e-6); near(pose(40, b, 0).heading, -40, 1e-6); }     // alpha grows to the left
near(wrap(350), -10); near(wrap(-190), 170);
{ // from flat through upright and a little over, in small steps: nothing jumps (the browser flips gamma and alpha there)
  let last = null;
  for (let k = 0; k <= 110; k++) { const b = k, q = pose(20, b, 0); if (last) { assert.ok(Math.abs(q.lean - last.lean) < 3 && Math.abs(wrap(q.heading - last.heading)) < 3, `jump at ${b}`); } last = q; if (k > 95) break; }
}
{ const m = new Motion(); for (let i = 0; i < 40; i++) m.turned(100, 40, 25); near(m.v[0], 0.5, 1e-3); near(m.v[1], 0.689, 1e-3); near(m.v[2], 0.5, 1e-3); for (let i = 0; i < 40; i++) m.turned(70, 40, 25); assert.ok(m.v[2] > 0.7, 'clockwise is more'); m.centre(); for (let i = 0; i < 40; i++) m.turned(70, 40, 25); near(m.v[2], 0.5, 1e-3); m.turned(null, null, null); }
{ const m = new Motion(); m.moved(0, 0, 9.81, 10, true); near(m.v[3], 0); m.moved(20, 0, 0, 20, false); assert.equal(m.v[3], 1); for (let t = 40; t < 1500; t += 20) m.moved(0, 0, 0, t, false); assert.ok(m.v[3] < 0.01); }
console.log('t1lt: ok');
