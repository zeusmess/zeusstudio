export WORK=/tmp/claude-0/s/983722786972/scratchpad/work NODE_PATH=/tmp/claude-0/s/983722786972/scratchpad/work/node_modules:/opt/node-tools/node_modules
cd /tmp/claude-0/s/983722786972/scratchpad/src
for e in ep06 ep07 ep08 ep09 ep10; do for a in 0 20 40 60; do echo "$e $a,$((a+20))"; done; done | xargs -P4 -L1 bash -c 'PART=$1 node page5/tools/film.cjs $0 || echo FAIL $0 $1'
echo HARA DONE; date
rm -f $WORK/*/*.lock
for s in planets-1 sky-1 sun-1 nile-2 sahara-1; do node geo-videos/web3d/batch/render.cjs $s test; cp $WORK/$s/check.jpg $WORK/$s/check-$s.jpg; done
for s in planets-1 sky-1 sun-1 nile-2 sahara-1; do for w in 1 2 3; do (sleep $w; node geo-videos/web3d/batch/render.cjs $s || echo FAIL $s) & done; wait; done
echo GEO DONE; date
