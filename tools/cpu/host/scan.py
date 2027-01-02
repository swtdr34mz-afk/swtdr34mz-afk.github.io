#!/usr/bin/env python3
"""scan.py <host binary> <list file> <shard> <shards> [rounds]
Each line of the list: REPO (its latest release), REPO@v1.2 (that release) or REPO#123456 (the artifacts of that build run).
Several on one line are measured in turn, round by round (before and after on the same machine). One JSON line each."""
import glob, io, json, os, re, subprocess, sys, tarfile, time, urllib.request, zipfile
HOST, LIST, SHARD, SHARDS = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
ROUNDS = int(sys.argv[5]) if len(sys.argv) > 5 else 1
OS = {'win32': 'Windows', 'darwin': 'macOS'}.get(sys.platform, 'Linux')
TOKEN = os.environ.get('GH_TOKEN', '')

class NoAuth(urllib.request.HTTPRedirectHandler):   # the storage behind GitHub refuses our token
    def redirect_request(self, *a):
        r = super().redirect_request(*a)
        if r: r.headers.pop('Authorization', None)
        return r

def get(url, accept='application/vnd.github+json'):
    for i in range(5):
        try:
            q = urllib.request.Request(url, headers={'Accept': accept, 'Authorization': 'Bearer ' + TOKEN, 'User-Agent': 'cpu-scan'})
            return urllib.request.build_opener(NoAuth).open(q, timeout=120).read()
        except Exception as e:
            if i == 4: raise
            time.sleep(5 * (i + 1))

def unpack(data, name, to):
    os.makedirs(to, exist_ok=True)
    if name.endswith('.tar.gz'): tarfile.open(fileobj=io.BytesIO(data)).extractall(to)
    elif OS == 'macOS':
        open(to + '/a.zip', 'wb').write(data); subprocess.run(['ditto', '-x', '-k', to + '/a.zip', to], check=True)
    else: zipfile.ZipFile(io.BytesIO(data)).extractall(to)

def want(n): return OS in n and 'mpc' not in n.lower() and (n.endswith('.tar.gz') if OS == 'Linux' else n.endswith('.zip'))

def fetch(spec):
    to = 'x/' + re.sub(r'[^\w.-]', '_', spec)
    if not os.path.isdir(to):
        repo = re.split('[@#]', spec)[0]; api = 'https://api.github.com/repos/swtdr34mz-afk/' + repo
        if '#' in spec:
            arts = json.loads(get(f"{api}/actions/runs/{spec.split('#')[1]}/artifacts?per_page=100"))['artifacts']
            a = [a for a in arts if a['name'].endswith(OS)][0]
            unpack(get(a['archive_download_url']), 'a.zip', to + '/art')
            f = [f for f in sorted(glob.glob(to + '/art/**/*', recursive=True)) if want(os.path.basename(f))][0]
            unpack(open(f, 'rb').read(), f, to + '/in')
        else:
            rel = json.loads(get(api + '/releases/' + ('tags/' + spec.split('@')[1] if '@' in spec else 'latest')))
            a = [a for a in rel['assets'] if want(a['name'])][0]
            unpack(get(a['browser_download_url'], '*/*'), a['name'], to)
    return sorted(p for p in glob.glob(to + '/**/*.vst3', recursive=True) if '.vst3' + os.sep not in p[:-5])[0]

def run(path, label, mode, extra=()):
    try:
        r = subprocess.run([HOST, path, label, mode, *extra], capture_output=True, text=True, timeout=420, encoding='utf-8', errors='replace')
        l = [l for l in r.stdout.splitlines() if l.startswith('{')]
        return l[-1] if l else json.dumps({'label': label, 'error': f'exit {r.returncode} {r.stderr[-120:]}'})
    except subprocess.TimeoutExpired: return json.dumps({'label': label, 'error': 'timeout'})

bad = 0
def say(l):                             # (an error makes the job red at the end: a green run that measured nothing went unseen)
    global bad
    bad += '"error"' in l; print(l, flush=True)

def deep(path, label, part):             # one part of DeepHost; a crash says which part it was
    t = time.time()
    try:
        r = subprocess.run([os.environ['DEEP'], path, label, part], capture_output=True, text=True, timeout=600, encoding='utf-8', errors='replace')
        l = [l for l in r.stdout.splitlines() if l.startswith('{')]
        why = ' '.join((r.stderr or '').split())[-200:].replace('\\', '/').replace('"', "'")
        if l and not r.returncode: return l[-1]
        return json.dumps({'label': label, 'part': part, 'error': f'exit {r.returncode}' + (' after the result' if l else ''), 'why': why, 's': round(time.time() - t)})
    except subprocess.TimeoutExpired: return json.dumps({'label': label, 'part': part, 'error': 'timeout'})

def size(p): return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs) if os.path.isdir(p) else os.path.getsize(p)

os.makedirs('pics', exist_ok=True)      # (before and after on one line: also a picture of each)
for i, line in enumerate(l.split() for l in open(LIST) if l.strip()):
    if i % SHARDS != SHARD: continue
    ready = []
    for spec in line:
        try: p = fetch(spec); run(p, spec, 'warm'); ready.append((spec, p))
        except Exception as e: say(json.dumps({'label': spec, 'error': f'{type(e).__name__} {e}'[:160]}))
    if os.environ.get('DEEP'):
        for spec, p in ready:
            say(json.dumps({'label': spec, 'part': 'size', 'vst3_mb': round(size(p) / 1048576, 1)}))
            for part in os.environ.get('PARTS', 'memory sound wild state race unload').split(): say(deep(p, spec, part))
        if not os.environ.get('CPU_TOO'): continue
    for n in range(ROUNDS):
        for spec, p in ready:
            pic = [os.path.abspath('pics/' + re.sub(r'[^\w.-]', '_', spec) + '.png')] if not n and OS != 'Linux' and len(ready) > 1 else []
            say(run(p, spec, 'full', pic))
sys.exit(1 if bad else 0)
