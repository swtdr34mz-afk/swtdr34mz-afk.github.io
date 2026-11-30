#!/usr/bin/env python3
"""crop.py <shots dir> <out img dir> [crops.json]: full.webp, sec<i>.webp from sections.json, and named crops
(fractions of the full picture: {"name": [x, y, w, h]})"""
import json, os, sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
full = Image.open(src + '/full.png').convert('RGB')
W, H = full.size
def save(im, name, maxw=1800):
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(f'{out}/{name}.webp', 'WEBP', quality=84)
save(full, 'full')
sj = json.load(open(src + '/sections.json'))
for i, s in enumerate(sj['sections']):
    ax, ay, aw, ah = s['area']; tx, ty, tw, th = s['tab']
    x0, y0 = min(ax, tx) - 8, min(ay, ty) - 8
    x1, y1 = max(ax + aw, tx + tw) + 8, max(ay + ah, ty + th) + 8
    box = (max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1)))
    save(full.crop(box), f'sec{i}', 1100)
if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
    for name, (x, y, w, h) in json.load(open(sys.argv[3])).items():
        save(full.crop((int(x * W), int(y * H), int((x + w) * W), int((y + h) * H))), name, 1400)
print(W, H, len(sj['sections']), 'sections')
