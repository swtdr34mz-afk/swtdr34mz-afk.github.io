# (local tool) the FM-1 with a mod's screen on it, as a PNG: panel.py <screen.png> <out.png>
import base64, subprocess, sys, os, re
js = open('/home/claude/fm/fm1-base-src/web/fm1panel.js').read()
js = re.sub(r'^export ', '', js, flags=re.M)
scr = base64.b64encode(open(sys.argv[1], 'rb').read()).decode()
html = f'''<!doctype html><html><body style="margin:0;background:transparent">
<svg id="s" viewBox="0 0 1000 640" width="2000" height="1280" xmlns="http://www.w3.org/2000/svg"></svg>
<script>{js}
const svg=document.getElementById('s'); const P=fm1Panel(svg);
const im=document.createElementNS('http://www.w3.org/2000/svg','image');
im.setAttribute('href','data:image/png;base64,{scr}');im.setAttribute('x',318);im.setAttribute('y',62);
im.setAttribute('width',200);im.setAttribute('height',200);im.setAttribute('style','image-rendering:pixelated');svg.appendChild(im);
</script></body></html>'''
tmp = '/tmp/fm/_panel.html'
open(tmp, 'w').write(html)
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars', '--default-background-color=00000000',
                '--window-size=2000,1280', f'--screenshot={os.path.abspath(sys.argv[2])}', 'file://' + tmp],
               stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
