#!/bin/bash
# every giant against pairs of weapons. giants.sh easy|hard
cd "$(dirname "$0")/.."; d=$1; A="${2:-1 2 3 4 5 6 7 8 9}"; i=0; rm -f build/gg_*.txt
for a in $A; do for w in 0,7 1,2 5,10 4,9; do timeout 60 nice build/venv/bin/python test/area.py $a 7 $d boss w=$w max=14000 > build/gg_$a$w.txt 2>&1 & i=$((i+1)); [ $((i%6)) = 0 ] && wait; done; done; wait
cat build/gg_*.txt | cut -c1-200
