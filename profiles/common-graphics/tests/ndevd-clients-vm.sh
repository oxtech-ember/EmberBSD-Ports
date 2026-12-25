#!/bin/sh
# Run ndevd-clients against one static ndevd binary in a disposable QEMU guest.
# Run on an EmberBSD/amd64 host with QEMU. Set ACCEL to override NVMM.
#
# Build both programs first:
#   clang -static -O2 -DDEVPUBD_RUN_HOOKS='"/libexec/devpubd-run-hooks"' \
#       devpubd.c -o ndevd -lprop -lpthread
#   clang -static -O2 ndevd-clients.c -o ndevd-clients
#
# usage: ndevd-clients-vm.sh ndevd ndevd-clients new-work-directory
set -eu
PATH=/sbin:/usr/sbin:/bin:/usr/bin:/usr/pkg/bin; export PATH
[ $# -eq 3 ] || { echo "usage: $0 ndevd ndevd-clients work-dir" >&2; exit 2; }
ndevd=$(realpath "$1"); test_program=$(realpath "$2")
[ ! -e "$3" ] || { echo "$3 exists" >&2; exit 2; }
mkdir -p "$3"; cd "$3"
mkdir -p root/dev root/etc root/sbin root/bin root/kern root/tmp root/var/run \
    root/libexec root/lib root/usr/lib root/test esp/EFI/BOOT
dir=$PWD
(cd / && pax -rw -pe rescue "$dir/root/")
ln -s ../rescue/init root/sbin/init
ln -s ../rescue/sh root/bin/sh
cp /dev/MAKEDEV root/dev/MAKEDEV
cp /netbsd root/netbsd
cp /usr/bin/fstat /sbin/drvctl root/bin/
cp /libexec/ld.elf_so root/libexec/
for l in $(ldd /usr/bin/fstat /sbin/drvctl | awk '/=>/ {print $3}'); do
	cp -L "$l" root/lib/
	cp -L "$l" root/usr/lib/
done
cp "$ndevd" root/test/ndevd
cp "$test_program" root/test/ndevd-clients
printf 'menu=go:consdev com0;boot netbsd\ndefault=1\ntimeout=0\n' > root/boot.cfg
cat > root/etc/rc <<'X'
PATH=/rescue
exec > /dev/console 2>&1
mount -u -w /dev/dk1 / || echo MOUNT-FAILED
mount -t tmpfs tmpfs /tmp
echo BEGINND
[ -c /dev/drvctl ] || (cd /dev && sh MAKEDEV std)
dd if=/dev/zero of=/tmp/disk bs=64k count=16 2>/dev/null
/test/ndevd -f &
pid=$!
sleep 3
/test/ndevd-clients $pid
echo rc=$?
kill $pid
echo ENDND
halt -p
X
cp /usr/mdec/bootx64.efi esp/EFI/BOOT/BOOTX64.EFI
makefs -t ffs -s 200m -o version=2 root.ffs root >/dev/null
makefs -t msdos -s 16m esp.fat esp >/dev/null
dd if=/dev/zero of=disk.img bs=1m count=0 seek=240 2>/dev/null
gpt create disk.img
gpt add -b 2048 -s 32768 -t efi -l ESP disk.img >/dev/null
gpt add -b 34816 -s 409600 -t ffs -l root disk.img >/dev/null
dd if=esp.fat of=disk.img bs=512 seek=2048 conv=notrunc 2>/dev/null
dd if=root.ffs of=disk.img bs=512 seek=34816 conv=notrunc 2>/dev/null
timeout 600 nice -n 10 qemu-system-x86_64 ${ACCEL:--accel nvmm} \
    -machine q35 -m 1G -smp 2 -nographic -no-reboot \
    -drive if=pflash,format=raw,readonly=on,file=/usr/pkg/share/qemu/edk2-x86_64-code.fd \
    -drive file=disk.img,format=raw,if=virtio -net none \
    </dev/null >console.log 2>&1 || echo "qemu failed" >&2
sed -n '/BEGINND/,/ENDND/p' console.log | tr -d '\r' |
    grep -E '^(PASS|FAIL|RESULT|fds|after|reconnect|exec|forked|all|  client|rc=)'
grep -q '^RESULT: 0 failures' console.log
