#!/bin/bash
# all areas and giants on the Chromatic's core, six at a time (about ten minutes). chroma.sh [frames]
cd "$(dirname "$0")/.."; n=${1:-240}
for w in ${WHAT:-room boss storm}; do for a in 1 2 3 4 5 6 7 8 9; do echo "$a $w $n build/ch_$w$a.png"; done; done | xargs -P ${J:-6} -L 1 sh -c 'nice build/venv/bin/python test/chroma.py "$@" > build/ch_$2$1.txt 2>&1' x; tail -qn 1 build/ch_*.txt | cut -c1-260
