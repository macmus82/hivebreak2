#!/bin/bash
# the same rooms and guns played three ways until the first defeat: good (bursts, dodges, swaps), run (fire held, running about), hold (fire held, standing). styles.sh seed easy|hard
cd "$(dirname "$0")/.."; s=$1; d=$2; w=${3:-0,1}
for a in 1 3 5 7 9; do for y in ${Y:-good quick runq run mash hold}; do echo "$a $s $d $y once w=$w max=20000"; done; done | xargs -P 6 -L 1 sh -c 'timeout 90 nice build/venv/bin/python test/area.py "$@" > build/y_$1$4$2.txt 2>&1' x
for y in ${Y:-good quick runq run mash hold}; do cat build/y_?$y$s.txt | python3 -c "
import sys, re
L = sys.stdin.read().split('\n')[:-1]; R = [re.findall(r'([CHNLEB])(\d+)s-(\d+)', l) for l in L]
n = sum(max(0, len([x for x in r if x[0] != 'E' or int(x[1])])-(': fell' in l)) for r, l in zip(R, L)); h = sum(int(x[2]) for r in R for x in r); t = sum(int(x[1]) for r in R for x in r)
print('$y: rooms cleared', n, 'of 35; areas finished', sum(': done' in l for l in L), 'of 5; hits per room', round(h/max(n, 1), 1), '; seconds per room', round(t/max(n, 1)))"; done
