#!/bin/bash
# the link cases, six at a time
cd "$(dirname "$0")/.."
r() { n=$1; shift; timeout 110 nice build/venv/bin/python test/link.py "$@" > build/t_$n.txt 2>&1; }
A=( "rush 12 -30 2500 build/t_rush.png rush god skip" "skip 13 30 6000 build/t_skip.png skip god" "cut3 14 40 2500 build/t_cut3.png cut=1500 rush god" "noise 9 20 1500 build/t_noise.png noise=100" "noise2 15 20 1500 build/t_noise2.png noise=300" "cut2 4 -40 2500 build/t_cut2.png cut=4" "cut1 3 40 2500 build/t_cut1.png cut=900" "down 6 40 2600 build/t_down.png down" "swap 8 80 1500 build/t_swap.png swap hard" "stand 11 20 2000 build/t_stand.png stand god" "plain 2 40 1800 build/t_plain.png watch" "plain2 5 -60 1800 build/t_plain2.png watch" )
want="$*"; i=0; for x in "${A[@]}"; do set -- $x; [ -z "$want" ] || [[ " $want " == *" $1 "* ]] || continue; r $x & i=$((i+1)); [ $((i%6)) = 0 ] && wait; done; wait
for x in "${A[@]}"; do set -- $x; [ -z "$want" ] || [[ " $want " == *" $1 "* ]] || continue; echo "== $1: $(tail -1 build/t_$1.txt | cut -c1-120)"; grep "DIFF\|speed\|link ended\|frame use\|alone\|lifted\|Error" build/t_$1.txt | head -7 | cut -c1-230; done
