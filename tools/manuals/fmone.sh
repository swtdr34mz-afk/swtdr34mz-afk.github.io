# fmone.sh <slug> <REPO>
o=/tmp/man/site/$1; mkdir -p $o/img
python3 /home/claude/tools/man/fmshots.py $2 $o/img && python3 /home/claude/tools/man/fmcontent.py $1 >/dev/null && python3 /home/claude/tools/man/gen2.py /tmp/man/json/$1.json $o
