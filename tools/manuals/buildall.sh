cd /home/claude/m
while read d t o; do
  [ -f /tmp/man/p/$d/full.png ] && continue
  echo "### $d"; bash /home/claude/tools/man/mkg.sh /home/claude/m/$d $t $o 2>&1 | tail -4
  mkdir -p /tmp/man/p/$d; (cd /tmp/man/p/$d && timeout 300 /tmp/mgb_$t/ManShot /tmp/man/p/$d 2>&1 | grep -v "Leak\|Assert" | tail -2)
  rm -rf /tmp/mgb_$t /tmp/mg_$t
done < /tmp/man/list.txt
echo ALLDONE
