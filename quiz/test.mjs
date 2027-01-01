// Plays the quiz against worker.js with a key of its own: node quiz/test.mjs (run before every deploy)
import assert from "node:assert";
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const here = new URL(".", import.meta.url);
const Q = JSON.parse(readFileSync(new URL("questions.json", here)));
const src = readFileSync(new URL("worker.js", here), "utf8")
  .replace('import QUESTIONS from "./questions.json";', () => `const QUESTIONS = ${JSON.stringify(Q)};`);
const file = join(mkdtempSync(join(tmpdir(), "quiz-")), "worker.mjs");
writeFileSync(file, src);
const worker = (await import(pathToFileURL(file))).default;

const keys = await crypto.subtle.generateKey({ name: "Ed25519" }, true, ["sign", "verify"]);
const hex = (b) => Buffer.from(b).toString("hex");
const env = { PUBLIC_KEY: hex(await crypto.subtle.exportKey("raw", keys.publicKey)), ROLE_ID: "1", GUILD_ID: "2", DISCORD_BOT_TOKEN: "x" };
const given = [];
globalThis.fetch = async (url, o) => { given.push(o.method + " " + url); return { ok: true }; };

async function press(custom_id, roles = []) {
  const body = JSON.stringify({ type: 3, data: { custom_id }, member: { user: { id: "9" }, roles } });
  const sig = hex(await crypto.subtle.sign({ name: "Ed25519" }, keys.privateKey, new TextEncoder().encode("1" + body)));
  const r = await worker.fetch(new Request("https://x/", { method: "POST", body, headers: { "X-Signature-Ed25519": sig, "X-Signature-Timestamp": "1" } }), env);
  assert.equal(r.status, 200);
  const o = await r.json();
  const d = o.data;
  assert.ok(d.content.length <= 2000 && d.flags === 64);
  for (const row of d.components) {
    assert.ok(row.components.length <= 5);
    const ids = row.components.map((b) => b.custom_id).filter(Boolean);
    assert.equal(new Set(ids).size, ids.length);
    for (const b of row.components) assert.ok(b.label.length <= 80 && (b.style === 5 ? b.url : b.custom_id.length <= 100));
  }
  return { type: o.type, text: d.content, ids: d.components.flatMap((r) => r.components.map((b) => b.custom_id || b.url)) };
}

for (const q of Q) assert.ok(q.q && q.ok && q.why && q.a[q.right] && q.a.length <= 5, q.q);

// unsigned presses are refused
assert.equal((await worker.fetch(new Request("https://x/", { method: "POST", body: "{}" }), env)).status, 401);

// all right, pressing only buttons that are really there
let s = await press("quiz:start");
assert.equal(s.type, 4);
const log = process.argv.includes("-v") ? (t) => console.log(t + "\n----") : () => {};
let way = "";
for (const [i, q] of Q.entries()) {
  log(s.text);
  assert.ok(s.text.includes(`Question ${i + 1} of ${Q.length}`));
  assert.equal(s.ids.length, q.a.length);
  // every wrong answer: the rule, back to question 1, no role
  for (let k = 0; k < q.a.length; k++) {
    // the letter in front of an answer is the letter on its button
    const line = s.text.split("\n").findIndex((l) => l.endsWith("  " + q.a[k]));
    const first = s.text.split("\n").findIndex((l) => l.startsWith("**A**"));
    assert.equal(s.ids[line - first], `quiz:a:${way}${k}`);
    if (k === q.right) continue;
    const w = await press(`quiz:a:${way}${k}`);
    if (k === (q.right ? 0 : 1)) log(w.text);
    assert.ok(w.text.includes("Wrong") && w.text.includes(q.why));
    assert.ok(w.ids[0].startsWith("quiz:retry:"));
    assert.ok((await press(w.ids[0])).text.includes("Take a minute"));
  }
  way += q.right;
  s = await press(`quiz:a:${way}`);
  assert.equal(s.type, 7);
}
log(s.text);
assert.deepEqual(s.ids, [`quiz:in:${way}`]);
assert.equal(given.length, 0); // no role before the last button
s = await press(s.ids[0]);
log(s.text);
assert.ok(s.text.includes("You're in"));
assert.deepEqual(given, ["PUT https://discord.com/api/v10/guilds/2/members/9/roles/1"]);

// a wait that is over starts at question 1; members are told so; forged or old buttons open nothing
assert.ok((await press("quiz:retry:5")).text.includes("Question 1 of"));
assert.ok((await press("quiz:start", ["1"])).text.includes("already passed"));
for (const id of ["quiz:in:", "quiz:in:" + "0".repeat(Q.length), "quiz:a:" + "0".repeat(Q.length + 3), "quiz:a:", "old"]) {
  assert.ok((await press(id)).text.includes("outdated"), id);
}
assert.equal(given.length, 1);
console.log(`quiz ok: ${Q.length} questions`);
