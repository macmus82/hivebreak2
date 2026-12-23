#!/bin/bash
# the whole test set, six at a time (N=4: four). all.sh [solo|guns|mech|storm|link|menus ...]   answers land in build/a_*.txt
cd "$(dirname "$0")/.."; P=build/venv/bin/python; mkdir -p build; want="${*:-solo guns mech storm link menus}"; rm -f build/a_*.txt; J=()
j() { J+=("timeout 170 nice $P test/${*:2} > build/a_$1.txt 2>&1"); }
for s in $want; do case $s in
solo) j walk_easy walk.py easy 9 build/a_walk_easy.png; j walk_hard walk.py hard 0 build/a_walk_hard.png; j walk_die walk.py easy 3 build/a_walk_die.png die dirty; j aim aim.py; j face face.py; j gates gates.py; j reload reload.py build/a_reload.png; j mara mara.py; for i in 0 1 2; do j save$i save.py $i 3; done
  j stand modes.py stand 3 5000 build/a_stand.png dirty; j rush modes.py rush 4 9000 build/a_rush.png god; j options modes.py options 1 0 build/a_options.png; j pause modes.py pause 1 0 build/a_pause.png;;
guns) for w in 0 1 2 3 4 5 6 7 8 9 10 11; do j gun$w guns.py $w 2 $((w+3)) 3600 $((w%9+1)); done;;
mech) for m in near dash sky nest; do j x_$m mech.py $m build/a_x_$m.png; done; for a in 1,2 3,4 5,6 7,8,9; do j x_cover${a%%,*} mech.py cover $a; done; for i in 0 1 2; do j x_cut$i mech.py cut $i/3; done; for a in 1 2 3 4 5 6 7 8 9; do j x_capt$a mech.py capt=$a build/a_x_capt$a.png; done;;
storm) for w in 0,1 2,3 4,5 6,7 8,9; do for d in easy hard; do j s_${w%%,*}_$d storm.py $w $d build/a_s_${w%%,*}_$d.png; done; done;;
link) j l_plain link.py 2 40 1800 build/a_l_plain.png watch; j l_rush link.py 12 -30 2500 build/a_l_rush.png rush god skip; j l_skip link.py 13 30 6000 build/a_l_skip.png skip god; j l_quick link.py 5 50 3000 build/a_l_quick.png quick god; j l_noise link.py 15 20 1500 build/a_l_noise.png noise=300
  j l_cut link.py 3 40 2500 build/a_l_cut.png cut=900; j l_down link.py 6 40 2600 build/a_l_down.png down; j l_swap link.py 8 80 1500 build/a_l_swap.png swap hard; j l_stand link.py 11 20 2000 build/a_l_stand.png stand god; j l_sky link.py 4 30 2500 build/a_l_sky.png area=4 charge god; j l_storm link.py 7 40 4000 build/a_l_storm.png area=3 depth=6 charge god hard; j l_storm2 link.py 9 -40 4000 build/a_l_storm2.png area=8 depth=6 god;;
menus) for m in flow cut-pause cut-story cut-armoury cut-over cut-menu; do j m_$m linkmenu.py $m build/a_m_$m.png; done;;
esac; done
printf '%s\n' "${J[@]}" | tr '\n' '\0' | xargs -0 -P ${N:-6} -I{} bash -c '{}'
for f in build/a_*.txt; do echo "$(basename $f .txt | cut -c3-): $(tail -${L:-2} $f | tr '\n' ' ' | cut -c1-${W:-330})"; done
