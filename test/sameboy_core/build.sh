#!/bin/bash
# Builds the SameBoy core as a library for sameboy.py.
# Usage: build.sh <folder with a checkout of github.com/libretro/SameBoy> [output folder]
set -e
C=$(cd "$1" && pwd); H=$(cd "$(dirname "$0")" && pwd); O=${2:-$H/../../build/sameboy}; mkdir -p "$O"; cd "$O"; echo '#define GB_VERSION "x"' > ver.h; rm -f ./*.o
D=(-std=gnu11 -O2 -fPIC -w -include ver.h -DGB_INTERNAL -DGB_DISABLE_TIMEKEEPING -DGB_DISABLE_REWIND -DGB_DISABLE_DEBUGGER -DGB_DISABLE_CHEATS -DNDEBUG "-I$C/Core" "-I$C")
# the copier writes without telling anyone: count the bytes that come while the screen is being drawn
sed 's/gb->vram\[vram_base + addr\] = byte;/& { extern void m_dma(GB_gameboy_t *, uint16_t); m_dma(gb, addr); }/' "$C/Core/memory.c" > memory.c; [ "$(grep -c 'm_dma(gb' memory.c)" = 2 ]
for f in gb sgb apu mbc timing display symbol_hash camera sm83_cpu joypad save_state random rumble printer workboy; do cc "${D[@]}" -c "$C/Core/$f.c" -o $f.o; done
cc "${D[@]}" -c memory.c -o memory.o; cc "${D[@]}" -c "$H/wrap.c" -o wrap.o
cc -shared -o libsb.dylib ./*.o
echo "export SAMEBOY_LIB='$(pwd)/libsb.dylib' SAMEBOY_BOOT='$C/BootROMs/prebuilt/cgb_boot.bin'"
