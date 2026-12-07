#!/usr/bin/env python3
"""Card pictures: the newest GUI render of each plugin (the "<NAME>-panel" artifact of its last release build)
becomes its card picture in img/ (1200x600, cut from the top left like the hand-made ones).
img/cards.json remembers which artifact each picture came from, so only new releases are fetched.
Run by .github/workflows/cards.yml; needs GH_TOKEN."""
import io, json, os, re, subprocess, tempfile

from PIL import Image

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
}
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


def card(png):
    im = Image.open(io.BytesIO(png)).convert("RGB")
    s = max(W / im.width, H / im.height)   # fill 1200x600, then the top left
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im.crop((0, 0, W, H))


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
        card(png).save(f"img/{pic}", quality=86, optimize=True, progressive=True)
        tag = a["workflow_run"]["head_branch"]
        # a new ?v= so browsers fetch the new picture
        html = re.sub(r'src="img/' + re.escape(pic) + r'(\?v=[^"]*)?"', f'src="img/{pic}?v={tag}"', html)
        state[repo] = a["id"]
        changed.append(f"{repo} {tag}")
        print(f"{repo}: new picture from {tag}")
    if changed:
        open("index.html", "w", encoding="utf-8").write(html)
        json.dump(state, open(STATE, "w"), indent=1, sort_keys=True)
        open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write("changed=" + ", ".join(changed) + "\n")


if __name__ == "__main__":
    main()
