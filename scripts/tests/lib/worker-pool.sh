# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Test controllers that bypass the supervisor must own its worker pool.
# Keep descriptor 7 open until the supervised command has stopped.
test_worker_pool()
{
    CROSS_BULK_HOST_FIFO=$1/test-host.fifo
    rm -f "$CROSS_BULK_HOST_FIFO"
    mkfifo -m 600 "$CROSS_BULK_HOST_FIFO"
    exec 7<> "$CROSS_BULK_HOST_FIFO"
    while [ "$2" -gt 0 ]; do
        printf + >&7
        set -- "$1" "$(($2 - 1))"
    done
    export CROSS_BULK_HOST_FIFO
}
