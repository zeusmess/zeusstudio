cd /tmp/claude-0/s/983722786972/scratchpad
for e in ep07:8 ep08:8 ep09:8 ep10:8 planets-1:11 sky-1:11 sun-1:11 nile-2:11 sahara-1:11; do s=${e%:*}; n=${e#*:}
 until [ $(ls work/$s/part*.mp4 2>/dev/null | grep -vc tmp) -ge $n ]; do sleep 5; done
 src/page5/.venv/bin/python fin.py $s && echo "FIN $s" || echo "FAIL $s"; done; echo ALLFIN
