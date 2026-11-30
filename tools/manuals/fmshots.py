# (local tool) the FM-1 mods' pictures: fmshots.py <REPO> <outdir>
# the screens (/tmp/fm/<REPO>/*.png, 240 x 240) as crisp 480 x 480 webp, the FM-1 with the mod on it as panel.webp
import glob, os, sys
from PIL import Image
repo, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for f in glob.glob(f'/tmp/fm/{repo}/*.png'):
    n = os.path.basename(f)[:-4]
    im = Image.open(f).convert('RGB')
    if n == 'panel':
        im.thumbnail((1400, 1400), Image.LANCZOS)
    else:
        im = im.resize((480, 480), Image.NEAREST)
    im.save(f'{out}/{n}.webp', 'WEBP', quality=88)
im = Image.open(f'{out}/panel.webp'); im.save(f'{out}/full.webp', 'WEBP', quality=88)
