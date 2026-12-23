#!/bin/bash
# every weapon alone against one giant. each.sh area seed easy|hard [mark]
cd "$(dirname "$0")/.."; i=0; rm -f build/ee_$1_*.txt
for w in 0 1 2 3 4 5 6 7 8 9 10 11; do timeout 60 nice build/venv/bin/python test/area.py $1 $2 $3 boss w=$w,$w m=${4:-1} max=9000 > build/ee_$1_$(printf %02d $w).txt 2>&1 & i=$((i+1)); [ $((i%6)) = 0 ] && wait; done; wait
for w in build/ee_$1_*.txt; do echo "$w $(cut -c1-150 $w | head -1)"; done
