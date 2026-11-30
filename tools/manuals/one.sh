# one.sh <slug> <shots dir name>
s=$1; d=${2:-$1}; o=/tmp/man/site/$s
mkdir -p $o/img
python3 /home/claude/tools/man/crop.py /tmp/man/p/$d $o/img /tmp/man/crops/$s.json >/dev/null && python3 /home/claude/tools/man/content.py $s >/dev/null && python3 /home/claude/tools/man/gen2.py /tmp/man/json/$s.json $o
python3 - $o <<'PY'
import re,sys,os
o=sys.argv[1]; h=open(o+'/index.html').read()
miss=[m for m in re.findall(r'src="img/([^"]+)\.webp"',h) if not os.path.exists(f'{o}/img/{m}.webp')]
print('missing images:',miss) if miss else None
PY
