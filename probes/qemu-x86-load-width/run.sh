#!/bin/sh
# Usage: run.sh [qemu-system-x86_64].  Needs clang and ld.lld on an x86_64 host.
# Exit 0 only when this CPU, and the given QEMU, pass every case.
set -e
cd "$(dirname "$0")"
CC=${CC:-clang}
$CC -O1 -mavx2 -mfma -o edge-user user.c
echo "== this CPU"
./edge-user
[ -n "${1:-}" ] || exit 0
$CC --target=i386-unknown-elf -c boot.S -o boot.o
$CC --target=i386-unknown-elf -ffreestanding -fno-builtin -fno-stack-protector -fno-pic -O1 -mavx2 -mfma -c kernel.c -o kernel.o
${LD:-ld.lld} -m elf_i386 -n --image-base=0x100000 -e _start -T link.ld boot.o kernel.o -o edge.elf
echo "== $1"
# isa-debug-exit makes the exit status non-zero on success too: read the result.
timeout 120 "$1" -machine pc -accel tcg -cpu max -smp 1 -m 64 -display none -monitor none -no-reboot \
	-serial stdio -device isa-debug-exit,iobase=0xf4,iosize=4 -kernel edge.elf </dev/null >edge.log || true
cat edge.log
grep -q '^failed 0$' edge.log
