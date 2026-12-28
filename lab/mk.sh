#!/bin/sh
cd /home/claude/w/plant
D=$(ls /usr/bin/llvm-dlltool* | head -1); $D -k -m i386 -d k32.def -l k32.lib; $D -k -m i386 -d u32.def -l u32.lib
clang --target=i686-pc-windows-msvc -O2 -march=i686 -mno-sse -mno-mmx -ffreestanding -fno-builtin -fno-stack-protector -fno-asynchronous-unwind-tables -fno-strict-aliasing -mstack-probe-size=1000000 -c plant.c -o plant.obj || exit 1
lld-link /subsystem:console /entry:start /nodefaultlib /out:plant.exe plant.obj k32.lib u32.lib d3d8.lib || exit 1
rm -f $1; zip -q $1 plant.exe
