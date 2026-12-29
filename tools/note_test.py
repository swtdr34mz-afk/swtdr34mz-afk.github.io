"""Does a note ring on? Plays every released instrument (its Linux VST3) like a DAW and listens for silence after the last
key and the pedal are up. Run by .github/workflows/note-test.yml:  note_test.py [NAME,NAME ...|all] [shard] [shards]
Needs: pip install pedalboard, a display (xvfb-run). One line per plugin: ok / RINGS + the cases / drone (rings by itself).
By design, no bug: DIGGATONI (a channel is a track) and FR4NKY (channel 2 plays the touch plates)."""
import json, os, random, subprocess, sys, tarfile, urllib.request, zipfile

SR = 44100
KEYS = (48, 52, 55, 60, 64, 67)


def cc(c, v, ch=0): return bytes([0xB0 | ch, c, v])
def on(n, v=100, ch=0): return bytes([0x90 | ch, n, v])
def off(n, v=0, ch=0): return bytes([0x80 | ch, n, v])


def fuzz(seed, pedal, overlap, chans):
    """keys and the pedal at random, well formed: every note-on gets its note-off, the pedal ends up"""
    r = random.Random(seed); t = .05; ev = []; held = []; ped = False
    for _ in range(60):
        t += r.choice([.001, .004, .02, .05, .1]); x = r.random()
        if pedal and x < .15:
            ped = not ped; ev.append((cc(64, 127 if ped else 0), t))
        elif held and x < .55:
            n, c = held.pop(r.randrange(len(held))); ev.append((off(n, 0, c), t))
        elif len(held) < 6:
            n = r.choice(KEYS)
            if sum(h[0] == n for h in held) > (1 if overlap else 0):
                continue
            c = r.choice(chans); held.append((n, c)); ev.append((on(n, r.randint(40, 127), c), t))
    for n, c in held:
        t += .03; ev.append((off(n, 0, c), t))
    if ped:
        t += .05; ev.append((cc(64, 0), t))
    return ev


CASES = {
    'one note': [(on(60), .1), (off(60), 1.0)],
    'note-off on another channel': [(on(60, 100, 4), .1), (off(60), 1.0)],
    'note-on twice, one note-off': [(on(60), .1), (on(60), .1), (off(60), 1.0)],
    'on two channels, one note-off': [(on(60), .1), (on(60, 100, 1), .1), (off(60), 1.0)],
    'pedal down, then stop (CC 123)': [(cc(64, 127), .05), (on(60), .1), (off(60), .6), (cc(123, 0), 1.0)],
    'key held, then stop (CC 123)': [(on(60), .1), (cc(123, 0), 1.0)],
    'pedal down, the key again': [(cc(64, 127), .05), (on(60), .1), (off(60), .3), (on(60), .5), (off(60), .8), (cc(64, 0), 1.0)],
    'pedal down, CC 121': [(cc(64, 127), .05), (on(60), .1), (off(60), .6), (cc(121, 0), 1.0)],
}
for s in range(3):
    CASES[f'keys at random {s}'] = fuzz(s, 0, 0, [0])
    CASES[f'keys and pedal {s}'] = fuzz(10 + s, 1, 0, [0])
    CASES[f'overlaps and pedal {s}'] = fuzz(20 + s, 1, 1, [0])
    CASES[f'many channels {s}'] = fuzz(30 + s, 1, 0, [1, 2, 3, 4])


def play(path):
    import numpy as np, pedalboard
    p = pedalboard.load_plugin(path)
    if not p.is_instrument:
        return 'no instrument'
    level = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9)
    def run(ev, tail):
        p.reset()
        p([(cc(64, 0), 0.0), (cc(120, 0), .001)] + [(off(n), .002 + i * .0001) for i, n in enumerate(KEYS)], duration=.3,
          sample_rate=SR, num_channels=2, buffer_size=256, reset=False)
        p.reset()
        a = p(ev, duration=ev[-1][1] + tail, sample_rate=SR, num_channels=2, buffer_size=256, reset=False)
        return level(a[:, -int(.4 * SR):]), level(a[:, int(.1 * SR):int(1.0 * SR)])
    tail = 6.0
    end, heard = run(CASES['one note'], tail)
    if heard < -70:
        return f'silent on C4 ({heard:.0f} dB)'
    if end > -65:                                     # (a long release or echo: listen later)
        tail = 25.0; end, _ = run(CASES['one note'], tail)
        if end > -65:
            return f'drone ({end:.0f} dB after one note)'
    bad = []
    for k, ev in CASES.items():
        e = run(ev, tail)[0]
        if e > -60:                                   # (many keys fade longer than one: only what does not fade rings on)
            late = run(ev, tail + 10)[0]
            if late > e - 6:
                bad.append(f'{k} ({e:.0f} dB)')
    return 'RINGS: ' + ', '.join(bad) if bad else 'ok'


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--play':
        print(play(sys.argv[2]), flush=True); os._exit(0)      # (no plugin's own ending counts here)
    names = sys.argv[1] if len(sys.argv) > 1 else 'all'
    shard, shards = (int(x) for x in (sys.argv[2:4] + ['0', '1'][len(sys.argv[2:4]):]))
    repos = json.load(urllib.request.urlopen('https://swtdr34mz-afk.github.io/releases.json'))['repos']
    want = None if names == 'all' else {n.strip().upper() for n in names.split(',')}
    todo = sorted(r for r in repos if want is None or r.upper() in want)[shard::shards]
    rings = 0
    for r in todo:
        a = repos[r].get('assets', {})
        url = next((u for n, u in a.items() if 'linux' in n.lower() and n.endswith(('.tar.gz', '.zip'))), None)
        if not url:
            continue
        d = f'/tmp/nt/{r}'; os.makedirs(d, exist_ok=True)
        try:
            f, _ = urllib.request.urlretrieve(url, d + ('/a.zip' if url.endswith('.zip') else '/a.tar.gz'))
            (zipfile.ZipFile(f) if f.endswith('.zip') else tarfile.open(f)).extractall(d)
            v = next((os.path.join(b, x) for b, ds, _ in os.walk(d) for x in ds if x.endswith('.vst3')), None)
            if not v:
                continue
            q = subprocess.run([sys.executable, __file__, '--play', v], capture_output=True, text=True, timeout=420)
            res = q.stdout.strip().splitlines()[-1] if q.stdout.strip() else f'no result ({q.returncode})'
        except Exception as e:
            res = f'no result ({type(e).__name__})'
        if res == 'no instrument':
            continue
        rings += res.startswith('RINGS')
        print(f"{r} {repos[r].get('tag', '')}: {res}", flush=True)
        subprocess.run(['rm', '-rf', d])
    print(f'{rings} ring on')


main()
