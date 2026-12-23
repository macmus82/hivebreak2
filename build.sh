#!/bin/bash
# Builds HIVEBREAK 2. Usage: ./build.sh [release]     ("release" uses the slow, thorough optimiser and writes dist/)
set -e
cd "$(dirname "$0")"; mkdir -p build/obj build/gen dist
ln -sfn "${GBDK_HOME:-$HOME/Library/Application Support/modretro-chromatic/toolchain/.local/gbdk}" build/gbdk      # lcc dislikes spaces
PY="${PYTHON:-build/venv/bin/python}"; LCC=build/gbdk/bin/lcc
[ -n "$NOGEN" ] || $PY tools/gen.py
O=build/obj; N=250; [ -n "$PROF" ] && O=build/objp && mkdir -p $O; [ "$1" = release ] && { N=${ALLOCS:-3000}; O=build/objr; mkdir -p $O; }
cmp -s build/gen/assets.h build/gen/assets.old || { cp build/gen/assets.h build/gen/assets.old; rm -f build/obj/*.o build/objr/*.o build/objp/*.o; }
CF="-Wa-l -Wl-m -Wl-j -Isrc -Ibuild/gen -Wf--max-allocs-per-node$N -Wf--opt-code-speed${PROF:+ -DPROF}"; pids=()
for f in src/*.c build/gen/*.c; do o=$O/$(basename "${f%.c}").o
  if [ ! -f "$o" ] || [ "$f" -nt "$o" ] || [ src/hb.h -nt "$o" ] || [ src/snd.h -nt "$o" ]; then $LCC $CF -c -o "$o" "$f" & pids+=($!); fi; done
for p in "${pids[@]}"; do wait $p || exit 1; done
$LCC -Wl-m -Wl-j -Wm-yt0x1B -Wm-yo32 -Wm-ya1 -Wm-yC -Wm-yS -Wm-yn"HIVEBREAK2" -Wl-b_DATA=0xca00 -Wl-g.STACK=0xca00 -o build/code.gbc $O/*.o
# C's variables must end before 0xD000: from there on it is the giants' and the screens' memory
awk '$2=="s__HEAP" && $3 > "0xCFFF" { print "error: variables run over: " $3; exit 1 }' build/code.noi
$PY tools/pack.py build/code.gbc build/hivebreak2.gbc
if [ "$1" = release ]; then cp build/hivebreak2.gbc dist/Hivebreak2.gbc; fi
