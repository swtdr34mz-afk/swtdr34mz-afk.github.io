#!/usr/bin/env python3
"""Card pictures: the newest GUI render of each plugin (the "<NAME>-panel" artifact of its last release build)
becomes its card picture in img/ (1200x600, cut from the top left like the hand-made ones).
img/cards.json remembers which artifact each picture came from, so only new releases are fetched.
Run by .github/workflows/cards.yml; needs GH_TOKEN."""
import io, json, os, re, subprocess, tempfile


OWNER = "swtdr34mz-afk"
# repo -> (card picture, file in the panel artifact)
CARDS = {
    "Konsequent-37": ("konsequent37.jpg", "panel.png"),
    "ULIS-DMNA": ("ulis-dmna.jpg", "panel.png"),
    "FIKH-ST": ("fikh-st.jpg", "panel.png"),
    "JD-NEIN": ("jd-nein.jpg", "panel.png"),
    "DR34MLESS": ("dr34mless.jpg", "panel.png"),
    "MF-FRANZB-R": ("franzbaer.jpg", "panel.png"),
    "SCHULTZ": ("schultz.jpg", "panel.png"),
    "UNFASSBAR-M": ("unfassbar-m.jpg", "panel.png"),
    "SUPER-GEMEIN": ("super-gemein.jpg", "panel.png"),
    "SUPERLOVA": ("superlova.jpg", "panel.png"),
    "KIRRE": ("kirre.jpg", "panel.png"),
    "YR-1998": ("yr-1998.jpg", "panel.png"),
    "OASE": ("oase.jpg", "panel.png"),
    "DAMPF": ("dampf.jpg", "panel.png"),
    "SCHALL-RAUM": ("schall-raum.jpg", "panel.png"),
    "TIMEZONE": ("timezone.jpg", "panel-0.png"),
    "RINDVIECH": ("rindviech.jpg", "struck1.png"),
    "NACHTEULE": ("nachteule.jpg", "swing.png"),
    "KLAPPERSCHLANGE": ("klapperschlange.jpg", "two.png"),
    "WUESTENWIND": ("wuestenwind.jpg", "play.png"),
    "BADUMTSSS": ("badumtsss.jpg", "play.png"),
    "LAPIDAR": ("lapidar.jpg", "s60_playing.png"),
    "GAENSEHAUT": ("gaensehaut.jpg", "play.png"),
    "MOLLOCH": ("molloch.jpg", "plays.png"),
    "BRUMMBAER": ("brummbaer.jpg", "play.png"),
    "WINDBEUTEL": ("windbeutel.jpg", "play.png"),
    "LUFTGITARRE": ("luftgitarre.jpg", "play.png"),
    "ENGELBERT": ("engelbert.jpg", "play.png"),
    "SAITENSPRUNG": ("saitensprung.jpg", "night.png"),
    "DOEDEL": ("doedel.jpg", "mist.png"),
    "DROEHNT": ("droehnt.jpg", "play.png"),
    "PETER-MAIER": ("peter-maier.jpg", "play.png"),
    "HATSCHI": ("hatschi.jpg", "panel.png"),
    "TRAUERKLOSS": ("trauerkloss.jpg", "panel.png"),
    "PEQUOD": ("pequod.jpg", "play.png"),
    "HEISSE-LUFT": ("heisse-luft.jpg", "panel.png"),
    "FLUEGELSCHLAG": ("fluegelschlag.jpg", "swing.png"),
    "PUSTEKUCHEN": ("pustekuchen.jpg", "play.png"),
    "HEILANDZACK": ("heilandzack.jpg", "play.png"),
    "HEILIGS-BLECHLE": ("heiligs-blechle.jpg", "ensemble.png"),
    "GRAIN-PIANO-VST": ("grain-piano-vst.jpg", "panel-lit.png"),
    "KORNKREIS": ("kornkreis.jpg", "panel0.png"),
}
# repo -> card picture: no render in their own build, so drawn here (cards.yml, job "shot") at each new release
RENDER = {
    "PROBLEM-6-VST": "prophet-67-vst.jpg", "CRUISE": "cruise.jpg", "ARIA": "aria.jpg", "SOLARIUM-23A": "solarium-23a.jpg",
    "SUEDPOL-1A": "nique-d0.jpg", "REEVES": "reeves.jpg", "FAKE5": "fake5.jpg", "PIPAPO": "pipapo.jpg",
    "GALA_SH-1T": "gala-sh-1t.jpg", "TREEGONE": "treegone.jpg", "HYDRATE": "durst.jpg",
    "HARTERMIST": "hartermist.jpg", "PROBLEM-12": "problem-12.jpg", "DRUMFRUIT": "drumfruit.jpg",
    "HEXENKESSEL": "hexenkessel.jpg", "HD-0815": "hd-0815.jpg", "PILSNER-23": "pilsner-23.jpg", "T000R": "t000r.jpg",
    "BRUTKASTEN": "brutkasten.jpg",
}
SHOTS = "shots"   # shot-<repo>.png from the "shot" job
W, H = 1200, 600
STATE = "img/cards.json"


def api(path):
    return json.loads(subprocess.run(["gh", "api", path], capture_output=True, check=True).stdout)


def newest_panel(repo):
    """the panel artifact of the newest release (tag) build, or None"""
    arts = api(f"repos/{OWNER}/{repo}/actions/artifacts?per_page=100").get("artifacts", [])
    for a in arts:   # newest first
        if a["name"].endswith("-panel") and not a["expired"] and re.match(r"^v\d", a["workflow_run"].get("head_branch") or ""):
            return a
    return None


# the whole panel, not its top left: long racks whose name stands at the far right, and fronts of nearly 16:9
WHOLE = {"rindviech.jpg", "badumtsss.jpg", "lapidar.jpg", "gaensehaut.jpg", "molloch.jpg", "brummbaer.jpg", "windbeutel.jpg", "luftgitarre.jpg", "engelbert.jpg", "saitensprung.jpg", "doedel.jpg", "droehnt.jpg", "peter-maier.jpg", "hatschi.jpg", "trauerkloss.jpg", "klapperschlange.jpg", "wuestenwind.jpg", "pequod.jpg", "heisse-luft.jpg", "durst.jpg", "superlova.jpg", "yr-1998.jpg", "oase.jpg", "pilsner-23.jpg", "unfassbar-m.jpg", "nachteule.jpg", "pustekuchen.jpg", "heilandzack.jpg", "heiligs-blechle.jpg", "fluegelschlag.jpg", "grain-piano-vst.jpg", "kornkreis.jpg"}


def card(png, whole=False):
    from PIL import Image   # (not needed for --plan)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if whole:
        im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
        if im.height >= H:   # (nearly 16:9: as it is)
            return im
        out = Image.new("RGB", (W, H), (10, 10, 11))
        out.paste(im, (0, (H - im.height) // 2))
        return out
    s = max(W / im.width, H / im.height)   # fill 1200x600, then the top left
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im.crop((0, 0, W, H))


def put(html, pic, png, tag):
    card(png, pic in WHOLE).save(f"img/{pic}", quality=86, optimize=True, progressive=True)
    # a new ?v= so browsers fetch the new picture
    return re.sub(r'src="img/' + re.escape(pic) + r'(\?v=[^"]*)?"', f'src="img/{pic}?v={tag}"', html)


def plan(state):
    """the RENDER repos with a release newer than their picture: [{repo, tag}]"""
    todo = []
    for repo in RENDER:
        try:
            tag = api(f"repos/{OWNER}/{repo}/releases/latest")["tag_name"]
        except subprocess.CalledProcessError:
            continue
        if state.get(repo) != tag:
            todo.append({"repo": repo, "tag": tag})
    return todo


def main():
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    html = open("index.html", encoding="utf-8").read()
    changed = []
    for repo, (pic, member) in CARDS.items():
        try:
            a = newest_panel(repo)
        except subprocess.CalledProcessError as e:
            print(f"{repo}: no answer ({e.stderr.decode()[:80].strip()})")
            continue
        if not a:
            print(f"{repo}: no panel render yet")
            continue
        if state.get(repo) == a["id"]:
            continue
        with tempfile.TemporaryDirectory() as d:
            got = subprocess.run(["gh", "run", "download", str(a["workflow_run"]["id"]), "-R", f"{OWNER}/{repo}",
                                  "-n", a["name"], "-D", d], capture_output=True)
            f = os.path.join(d, member)
            if got.returncode or not os.path.exists(f):
                print(f"{repo}: {member} not downloadable from {a['name']}")
                continue
            png = open(f, "rb").read()
        tag = a["workflow_run"]["head_branch"]
        html = put(html, pic, png, tag)
        state[repo] = a["id"]
        changed.append(f"{repo} {tag}")
        print(f"{repo}: new picture from {tag}")
    for t in json.loads(os.environ.get("RENDERED") or "[]"):
        f = os.path.join(SHOTS, f"shot-{t['repo']}.png")
        if not os.path.exists(f):
            print(f"{t['repo']}: no picture drawn for {t['tag']}")
            continue
        html = put(html, RENDER[t["repo"]], open(f, "rb").read(), t["tag"])
        state[t["repo"]] = t["tag"]
        changed.append(f"{t['repo']} {t['tag']}")
        print(f"{t['repo']}: new picture from {t['tag']}")
    if changed:
        open("index.html", "w", encoding="utf-8").write(html)
        json.dump(state, open(STATE, "w"), indent=1, sort_keys=True)
        open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write("changed=" + ", ".join(changed) + "\n")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--plan"]:
        st = json.load(open(STATE)) if os.path.exists(STATE) else {}
        print(json.dumps(plan(st)))
    else:
        main()
