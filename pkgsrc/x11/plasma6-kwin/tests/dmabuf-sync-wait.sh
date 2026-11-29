#!/bin/sh
# Check that the patched KWin source waits for client DMA-BUF fences
# on EmberBSD (Q_OS_NETBSD).
# Usage: dmabuf-sync-wait.sh KWIN_SOURCE_DIR
# The check fails on the unpatched 6.8 source, where the wait is Linux only.
set -eu

src=${1:?usage: dmabuf-sync-wait.sh KWIN_SOURCE_DIR}
fail=0

# Print the nearest preprocessor condition above the first line that matches $2.
guard() {
	awk -v pat="$2" '
	/^#(if|elif)/ { last = $0 }
	/^#endif/ { last = "" }
	index($0, pat) { print last; exit }' "$1"
}

check() {
	file=$src/$1
	line=$(guard "$file" "$2")
	case $line in
	*Q_OS_NETBSD*)
		echo "ok: $1: $2" ;;
	*)
		echo "FAIL: $1: '$2' is under '$line'" >&2
		fail=1 ;;
	esac
}

check src/wayland/transaction.cpp "static FileDescriptor exportWaitSyncFile"
check src/wayland/transaction.cpp "const DmaBufAttributes *attributes = entry->buffer->dmabufAttributes();"
for f in src/wayland/transaction.cpp; do
	if grep -q '^#include <sys/dmabuf.h>' "$src/$f"; then
		echo "ok: $f: includes <sys/dmabuf.h>"
	else
		echo "FAIL: $f: no <sys/dmabuf.h>" >&2
		fail=1
	fi
done
exit $fail
