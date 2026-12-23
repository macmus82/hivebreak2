#!/bin/bash
# wins of every weapon alone against the giants, first try: weapons.sh outdir "areas" "seeds" hard|easy     then prints the table
cd "$(dirname "$0")/.."; o=$1; mkdir -p $o
for a in $2; do for w in 0 1 2 3 4 5 6 7 8 9 10 11; do for s in $3; do echo "$a $s $4 boss once w=$w,$w m=2 max=20000"; done; done; done | O=$o xargs -P ${J:-6} -L 1 sh -c 'timeout 110 nice build/venv/bin/python test/area.py "$@" > $O/$1_$6_$2.txt 2>&1' x
build/venv/bin/python test/weapons.py $o
