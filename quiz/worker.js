// Rules quiz for the Discord server (Cloudflare worker "rules-quiz"). Discord sends every button press here.
// The answers so far travel in the buttons' custom_id, so the worker keeps no data.
// Vars: PUBLIC_KEY, ROLE_ID, GUILD_ID. Secret: DISCORD_BOT_TOKEN. Questions: questions.json.
import QUESTIONS from "./questions.json";

const EPHEMERAL = 64;
const RETRY_WAIT = 60; // seconds before a failed quiz can be retried

function hex(s) {
  return new Uint8Array(s.match(/../g).map((b) => parseInt(b, 16)));
}

async function verified(req, body, key) {
  const sig = req.headers.get("X-Signature-Ed25519");
  const ts = req.headers.get("X-Signature-Timestamp");
  if (!sig || !ts) return false;
  try {
    let alg = { name: "Ed25519" };
    let k;
    try {
      k = await crypto.subtle.importKey("raw", hex(key), alg, false, ["verify"]);
    } catch {
      alg = { name: "NODE-ED25519", namedCurve: "NODE-ED25519" };
      k = await crypto.subtle.importKey("raw", hex(key), alg, false, ["verify"]);
    }
    return await crypto.subtle.verify(alg, k, hex(sig), new TextEncoder().encode(ts + body));
  } catch {
    return false;
  }
}

const json = (o) => new Response(JSON.stringify(o), { headers: { "Content-Type": "application/json" } });

function question(i, given) {
  const q = QUESTIONS[i];
  return {
    content: `**Question ${i + 1} of ${QUESTIONS.length}**\n${q.q}`, embeds: [],
    components: [{
      type: 1,
      components: q.a.map((text, k) => ({
        type: 2, style: 2, label: text.slice(0, 80), custom_id: `quiz:a:${given}${k}`,
      })),
    }],
    flags: EPHEMERAL,
  };
}

function done(text, buttons = []) {
  return {
    content: text, embeds: [],
    components: buttons.length ? [{ type: 1, components: buttons }] : [],
    flags: EPHEMERAL,
  };
}

async function giveRole(env, user) {
  const r = await fetch(
    `https://discord.com/api/v10/guilds/${env.GUILD_ID}/members/${user}/roles/${env.ROLE_ID}`,
    { method: "PUT", headers: { Authorization: "Bot " + env.DISCORD_BOT_TOKEN, "X-Audit-Log-Reason": "rules quiz passed" } },
  );
  return r.ok;
}

export default {
  async fetch(req, env) {
    if (req.method !== "POST") return new Response("rules quiz ok");
    const body = await req.text();
    if (!(await verified(req, body, env.PUBLIC_KEY))) return new Response("bad signature", { status: 401 });
    const it = JSON.parse(body);
    if (it.type === 1) return json({ type: 1 }); // PING
    if (it.type !== 3) return json({ type: 4, data: { content: "–", flags: EPHEMERAL } });

    const id = it.data.custom_id || "";
    const member = it.member || {};
    const user = member.user?.id;
    const now = Math.floor(Date.now() / 1000);

    if (id === "quiz:start" || id.startsWith("quiz:retry:")) {
      if ((member.roles || []).includes(env.ROLE_ID)) {
        return json({ type: 4, data: done("You already passed – the whole server is open for you. Have fun!") });
      }
      const until = id.startsWith("quiz:retry:") ? parseInt(id.split(":")[2], 10) : 0;
      if (until > now) {
        return json({ type: 4, data: done(`Take a minute and read the rules again. You can retry <t:${until}:R>.`) });
      }
      return json({ type: id === "quiz:start" ? 4 : 7, data: question(0, "") });
    }

    if (id.startsWith("quiz:a:")) {
      const given = id.slice(7);
      if (given.length < QUESTIONS.length) return json({ type: 7, data: question(given.length, given) });
      const right = QUESTIONS.every((q, i) => String(q.right) === given[i]);
      if (!right) {
        const until = now + RETRY_WAIT;
        return json({ type: 7, data: done(
          "Not quite – at least one answer was wrong. Read the rules above once more, then try again.",
          [{ type: 2, style: 1, label: "Try again", custom_id: `quiz:retry:${until}` }],
        ) });
      }
      const ok = await giveRole(env, user);
      return json({ type: 7, data: done(ok
        ? "All correct – welcome in! The channels are open now (it can take a second to show up)."
        : "All correct, but I couldn't open the server for you. Please ping a mod.") });
    }
    return json({ type: 4, data: done("This button is outdated – press Start quiz in #rules again.") });
  },
};
