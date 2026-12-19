#!/usr/bin/env python3
"""The community preset banks: the forum #presets on Discord -> one signed bank per instrument, for the plugins'
COMMUNITY browser (swtd-common/SwtdCommunity.h).

Nightly (.github/workflows/community-presets.yml). For every "<NAME> presets" post in the forum it reads the replies:
  - a preset file is never passed on: only its parameter values are read (ids the instrument knows, numbers, clamped
    to their range) and a brand-new file is written from them. Anything else is dropped and goes to the report.
  - too close to Init (fewer than MIN_CHANGED knobs moved) -> left out; nearly the same as an earlier community
    preset -> held back (the first uploader keeps it), until the server owner reacts with a check mark.
  - the owner's cross mark removes a preset; presets/community/blocklist.json removes a user's presets.
  - at most PER_WEEK presets per user and instrument a week.
  - category: the file's own (saved by SHARE), else #pad/#bass ... in the post, else guessed from the knobs ("?").
  - a short audio clip in the same post (wav/flac/ogg/mp3) becomes the preset's demo (ogg, 15 s, mono).
  - thumbs up counted; PATCH3R role for MIN_GOOD presets with GOOD_LIKES each (likes from other people).
Out: presets/community/index.json + <SLUG>.json, each with <file>.sig (RSA-2048, SHA-256, PKCS#1 v1.5 padding;
the public key is built into the plugins). Rejects of the run: a message in #preset-reports.

Env: DISCORD_BOT_PRESETS (the bot "swtd presets"), COMMUNITY_SIGN_KEY ("n_hex:d_hex"). --dry: no Discord writes, no signing needed.
Synths taking part: presets/community/synths/<SLUG>.json (ext, root tag, folder, params {id: [lo, hi, def]}, guess).
"""
import hashlib, json, math, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

GUILD, FORUM = "1575084208001523804", "1581083936598138941"
ROOT = "presets/community"
MIN_CHANGED, NEAR_SHARE = 3, 0.015       # knobs that must differ from Init; mean distance that counts as a copy
PER_WEEK, MAX_BYTES, MAX_AUDIO = 5, 256 * 1024, 20 * 1024 * 1024
GOOD_LIKES, MIN_GOOD, ROLE = 5, 3, "PATCH3R"
CATS = ["Pad", "Pluck", "Bass", "Lead", "Arp", "Keys", "FX", "Drone", "Drums"]
AUDIO = (".wav", ".flac", ".ogg", ".mp3", ".aif", ".aiff")
dry = "--dry" in sys.argv
TOKEN = os.environ.get("DISCORD_BOT_PRESETS") or os.environ.get("DISCORD_BOT_TOKEN", "")


def api(path, method="GET", body=None):
    for _ in range(5):
        req = urllib.request.Request("https://discord.com/api/v10" + path, method=method,
                                     data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": "Bot " + TOKEN, "User-Agent": "swtd-presets (1.0)",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                t = r.read()
                return json.loads(t) if t else None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.load(e).get("retry_after", 2)) + 0.3)
                continue
            raise
    raise RuntimeError("rate limited: " + path)


def fetch(url, limit):
    req = urllib.request.Request(url, headers={"User-Agent": "swtd-presets (1.0)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("too big")
    return data


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True).encode()
    with open(path, "wb") as f:
        f.write(data)
    if not dry:
        with open(path + ".sig", "w") as f:
            f.write(sign(data))


def sign(data):
    key = os.environ.get("COMMUNITY_SIGN_KEY", "")
    if ":" not in key:
        sys.exit("no COMMUNITY_SIGN_KEY (repository secret): the banks can't be signed, nothing published")
    n, d = (int(x, 16) for x in key.split(":"))
    k = (n.bit_length() + 7) // 8
    info = bytes.fromhex("3031300d060960864801650304020105000420") + hashlib.sha256(data).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(info) - 3) + b"\x00" + info
    return format(pow(int.from_bytes(em, "big"), d, n), "x")


# ------------------------------------------------------------------------------------------- the preset itself ---
def clean(raw, syn):
    """a brand-new preset from the values in raw, or (None, why)"""
    if len(raw) > MAX_BYTES:
        return None, "file too big"
    text = raw.decode("utf-8", "strict") if raw[:3] != b"\xef\xbb\xbf" else raw[3:].decode("utf-8")
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet|<script", text, re.I):
        return None, "XML with DTD/entities/scripts"
    root = ET.fromstring(text)
    if root.tag != syn["root"]:
        return None, f"not a {syn['name']} preset (root <{root.tag}>)"
    vals, cat = {}, None
    for el in root.iter("PARAM"):
        pid = el.get("id")
        if pid not in syn["params"] or pid in vals:   # (unknown ids dropped; the first of a doubled id counts)
            continue
        try:
            v = float(el.get("value", "nan"))
        except ValueError:
            v = float("nan")
        if not math.isfinite(v):   # (a knob an older version didn't save properly: its default, the preset stays)
            continue
        lo, hi, _ = syn["params"][pid]
        vals[pid] = min(hi, max(lo, v))
    c = root.get("swtdCategory", "")
    if c in CATS:
        cat = c
    if len(vals) < len(syn["params"]) // 2:
        return None, "too few known parameters"
    return {"vals": vals, "cat": cat}, None


def write_xml(p, syn):
    el = ET.Element(syn["root"])
    if p.get("cat"):
        el.set("swtdCategory", p["cat"])
    for pid in sorted(syn["params"]):
        lo, hi, d = syn["params"][pid]
        ET.SubElement(el, "PARAM", id=pid, value=repr(round(p["vals"].get(pid, d), 6)))
    return ET.tostring(el, encoding="unicode")


def norm(vals, syn):
    return {k: (vals.get(k, d) - lo) / ((hi - lo) or 1) for k, (lo, hi, d) in syn["params"].items()}


def changed(a, b):
    return sum(1 for k in a if abs(a[k] - b[k]) > 0.02)


def distance(a, b):
    return sum(abs(a[k] - b[k]) for k in a) / max(1, len(a))


def guess(vals, syn):
    g = syn.get("guess", {})
    v = lambda k: (vals.get(g[k], syn["params"][g[k]][2]) - syn["params"][g[k]][0]) / \
        ((syn["params"][g[k]][1] - syn["params"][g[k]][0]) or 1) if k in g else None
    if v("arp") is not None and v("arp") > 0.5:
        return "Arp"
    if v("fx") is not None and v("fx") > 0.7:
        return "FX"
    a, d, s, r = v("attack"), v("decay"), v("sustain"), v("release")
    if None not in (a, r) and a > 0.3 and r > 0.3:
        return "Pad"
    if None not in (d, s) and s < 0.1 and d < 0.4:
        return "Pluck"
    if v("mono") is not None and v("mono") > 0.5 or v("octave") is not None and v("octave") < 0.35:
        return "Bass"
    return "Lead" if a is not None and a < 0.1 else "Keys"


def demo(raw, name):
    """an audio clip -> 15 s mono ogg in presets/community/audio, or None"""
    h = hashlib.sha256(raw).hexdigest()[:20]
    out = f"{ROOT}/audio/{h}.ogg"
    if os.path.exists(out):
        return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=os.path.splitext(name)[1].lower()) as t:
        t.write(raw)
        t.flush()
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t.name, "-t", "15", "-ac", "1", "-ar", "32000",
                            "-c:a", "libvorbis", "-q:a", "2", "-map_metadata", "-1", "-vn", out], capture_output=True)
    return out if r.returncode == 0 and os.path.exists(out) else None


# ------------------------------------------------------------------------------------------------------ the run ---
def threads():
    act = api(f"/guilds/{GUILD}/threads/active")["threads"]
    arch = api(f"/channels/{FORUM}/threads/archived/public?limit=100")["threads"]
    return [t for t in act + arch if t.get("parent_id") == FORUM]


def messages(tid):
    out, before = [], None
    while True:
        page = api(f"/channels/{tid}/messages?limit=100" + (f"&before={before}" if before else ""))
        out += page
        if len(page) < 100:
            return out[::-1]
        before = page[-1]["id"]


def reacted(tid, mid, emoji, who):
    users = api(f"/channels/{tid}/messages/{mid}/reactions/{urllib.parse.quote(emoji)}?limit=100")
    return any(u["id"] == who for u in users)


def main():
    synths = {}
    for fn in sorted(os.listdir(f"{ROOT}/synths")):
        s = load(f"{ROOT}/synths/{fn}", None)
        if s:
            s["slug"] = fn[:-5]
            synths[s["name"].lower()] = s
    owner = api(f"/guilds/{GUILD}")["owner_id"]
    blocked = set(load(f"{ROOT}/blocklist.json", []))
    reported = set(load(f"{ROOT}/reported.json", []))
    report, good, index = [], {}, []
    now = datetime.now(timezone.utc)
    for t in threads():
        name = re.sub(r"\s+presets$", "", t["name"], flags=re.I).strip().lower()
        syn = synths.get(name)
        if not syn:
            continue
        init = norm({}, syn)
        kept, weekly = [], {}
        for m in messages(t["id"]):
            a = m["author"]
            if a.get("bot") or m.get("webhook_id") or a["id"] in blocked:
                continue
            files = [x for x in m.get("attachments", []) if x["filename"].lower().endswith("." + syn["ext"])]
            if not files:
                continue
            emo = {r["emoji"].get("name"): r["count"] for r in m.get("reactions", [])}
            if emo.get("❌") and reacted(t["id"], m["id"], "❌", owner):
                continue
            approved = bool(emo.get("✅")) and reacted(t["id"], m["id"], "✅", owner)
            likes = emo.get("👍", 0)
            when = datetime.fromisoformat(m["timestamp"])
            tags = re.findall(r"#(\w+)", m.get("content", ""))
            tagcat = next((c for c in CATS for x in tags if x.lower() in (c.lower(), c.lower() + "s")), None)
            desc = re.sub(r"#\w+", "", m.get("content", "")).strip().splitlines()
            clip = next((x for x in m.get("attachments", []) if x["filename"].lower().endswith(AUDIO)), None)
            for f in files:
                key = f"{m['id']}/{f['id']}"
                why = None
                try:
                    p, why = clean(fetch(f["url"], MAX_BYTES), syn)
                except Exception as e:   # (not text, not XML, too big ...)
                    p, why = None, "unreadable: " + type(e).__name__
                if p:
                    nv = norm(p["vals"], syn)
                    if changed(nv, init) < MIN_CHANGED:
                        p, why = None, "same as Init"
                    else:
                        twin = next((k for k in kept if distance(nv, k["_n"]) < NEAR_SHARE), None)
                        if twin and not approved:
                            p, why = None, f"near copy of \"{twin['name']}\" by {twin['by']} (check mark to let it in)"
                wk = (a["id"], when.isocalendar()[:2])
                if p and weekly.get(wk, 0) >= PER_WEEK and not approved:
                    p, why = None, f"more than {PER_WEEK} this week"
                if not p:
                    if key not in reported:
                        report.append(f"**{syn['name']}** · {a.get('global_name') or a['username']} · "
                                      f"{f['filename']}: {why} · https://discord.com/channels/{GUILD}/{t['id']}/{m['id']}")
                        reported.add(key)
                    continue
                weekly[wk] = weekly.get(wk, 0) + 1
                cat, guessed = p["cat"] or tagcat, False
                if not cat:
                    cat, guessed = guess(p["vals"], syn), True
                d = None
                if clip:
                    try:
                        d = demo(fetch(clip["url"], MAX_AUDIO), clip["filename"])
                    except Exception:
                        d = None
                pname = re.sub(r"[^\w \-+().!&']", "", os.path.splitext(f["filename"])[0])[:40].strip() or "Untitled"
                kept.append({"id": hashlib.sha256(key.encode()).hexdigest()[:16], "name": pname,
                             "by": a.get("global_name") or a["username"], "byId": a["id"],
                             "desc": (desc[0] if desc else "")[:120], "cat": cat, "guessed": guessed,
                             "likes": likes, "time": m["timestamp"][:10], "xml": write_xml(p, syn),
                             "demo": ("https://swtdr34mz-afk.github.io/" + d) if d else "",
                             "link": f"https://discord.com/channels/{GUILD}/{t['id']}/{m['id']}", "_n": nv})
                if likes >= GOOD_LIKES:
                    good[a["id"]] = good.get(a["id"], 0) + 1
        for k in kept:
            del k["_n"]
        save(f"{ROOT}/{syn['slug']}.json", {"synth": syn["name"], "slug": syn["slug"], "presets": kept})
        index.append({"slug": syn["slug"], "name": syn["name"], "ext": syn["ext"], "folder": syn["folder"],
                      "count": len(kept), "thread": f"https://discord.com/channels/{GUILD}/{t['id']}", "page": syn.get("page", "https://swtdr34mz-afk.github.io")})
    index.sort(key=lambda x: x["name"].lower())
    save(f"{ROOT}/index.json", {"updated": now.strftime("%Y-%m-%d %H:%M UTC"), "synths": index})
    with open(f"{ROOT}/reported.json", "w") as f:
        json.dump(sorted(reported), f, indent=0)
    print(f"{sum(s['count'] for s in index)} presets in {len(index)} banks, {len(report)} new rejects")
    if dry:
        print("\n".join(report))
        return
    chans = api(f"/guilds/{GUILD}/channels")
    rep = next((c for c in chans if c["name"].endswith("preset-reports")), None)
    me = api("/users/@me")["id"]
    if rep is None:   # (made private on the first run: the owner and this bot only; without the right: DMs)
        try:
            rep = api(f"/guilds/{GUILD}/channels", "POST", {"name": "preset-reports", "type": 0, "permission_overwrites": [
                {"id": GUILD, "type": 0, "deny": "1024"}, {"id": me, "type": 1, "allow": "3072"},
                {"id": owner, "type": 1, "allow": "1024"}]})
        except urllib.error.HTTPError as e:
            print("no #preset-reports and can't make it:", e.code)
    if report:
        to = rep["id"] if rep else api("/users/@me/channels", "POST", {"recipient_id": owner})["id"]
        for i in range(0, len(report), 15):
            api(f"/channels/{to}/messages", "POST", {"content": "\n".join(report[i:i + 15])[:1990],
                                                     "allowed_mentions": {"parse": []}})
    roles = api(f"/guilds/{GUILD}/roles")
    role = next((r for r in roles if r["name"] == ROLE), None)
    if role is None and any(n >= MIN_GOOD for n in good.values()):   # (made below the bot's own role)
        try:
            role = api(f"/guilds/{GUILD}/roles", "POST", {"name": ROLE, "hoist": False, "mentionable": False})
        except urllib.error.HTTPError as e:
            print("can't make the role:", e.code)
    if role:
        for uid, n in good.items():
            if n >= MIN_GOOD:
                try:
                    api(f"/guilds/{GUILD}/members/{uid}/roles/{role['id']}", "PUT")
                except urllib.error.HTTPError as e:
                    print("role:", uid, e.code)


if __name__ == "__main__":
    main()
