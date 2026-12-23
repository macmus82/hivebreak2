#!/bin/bash
# Builds the Chromatic's own Game Boy core as a library for sameboy.py, so that every check can run on the console's real logic.
# Usage: build.sh <oss-chromatic-console-fpga> <Gameboy_MiSTer> <oss-cad-suite> [output folder]
#   github.com/ModRetro/oss-chromatic-console-fpga (tried with a01aa37), github.com/MiSTer-devel/Gameboy_MiSTer (44f43d5),
#   github.com/YosysHQ/oss-cad-suite-build. About 5 frames a second, so give each check its own process.
set -e
C=$(cd "$1" && pwd); M=$(cd "$2" && pwd); B=$(cd "$3" && pwd); H=$(cd "$(dirname "$0")" && pwd); O=${4:-$H/../../build/chromatic}; mkdir -p "$O"; O=$(cd "$O" && pwd)
python3 -I "$H/prep.py" "$C" "$M" "$B" "$O"; cp "$H/tb.v" "$O/v/"; cd "$O"; export PATH="$B/bin:$PATH" VERILATOR_ROOT="$B/share/verilator"
verilator --cc -O3 --x-assign fast --x-initial unique --no-timing -Wno-fatal -Wno-lint -Wno-style -Wno-MULTITOP -Iv --top-module tb --prefix Vgb -Mdir obj v/tb.v v/emu_system_top.v v/cart.v v/gb.v v/video.v v/videoBypass.v v/sprites.v v/link.v v/cheatcodes.sv v/dpramV.v v/dpram_difV.v v/hdma.v v/timer.v v/stubs.v v/vhdl.v > verilator.log 2>&1 || { tail -20 verilator.log; exit 1; }
F=(-std=c++17 -O3 -fPIC $PG -DVERILATOR=1 -DVM_COVERAGE=0 -DVM_SC=0 -DVM_TRACE=0 -w "-I$VERILATOR_ROOT/include" "-I$VERILATOR_ROOT/include/vltstd" -Iobj); mkdir -p o; rm -f o/*.o; p=()
for f in obj/*.cpp "$VERILATOR_ROOT/include/verilated.cpp" "$VERILATOR_ROOT/include/verilated_threads.cpp" "$H/wrap.cpp"; do c++ "${F[@]}" -c "$f" -o "o/$(basename "$f" .cpp).o" & p+=($!); done
for i in "${p[@]}"; do wait $i || exit 1; done
c++ $PG -shared -o libchroma.dylib o/*.o
echo "export SAMEBOY_LIB='$O/libchroma.dylib' SAMEBOY_BOOT= CHROMA_DIR='$O/v'"
