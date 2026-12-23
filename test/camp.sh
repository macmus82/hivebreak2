#!/bin/bash
# the nine areas side by side, six at a time, stopping each at 100 s. camp.sh seed easy|hard [more]
cd "$(dirname "$0")/.."; s=$1; d=$2; shift 2
printf '%s\n' 9 8 7 5 6 4 3 2 1 | xargs -P 6 -I{} sh -c "timeout 100 nice build/venv/bin/python test/area.py {} $s $d max=30000 $* > build/c_$d$s{}.txt 2>&1"
cat build/c_$d$s?.txt | cut -c1-330
